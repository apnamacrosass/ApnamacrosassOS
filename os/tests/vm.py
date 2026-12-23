"""Boot an ISO in QEMU and control it. Needs qemu-system-x86, and ovmf for UEFI.

python3 os/tests/vm.py start ISO DIR [--bios] [--append "kernel options"] [--disk FILE]
python3 os/tests/vm.py start none DIR [--bios] --disk FILE     start the system installed on FILE
python3 os/tests/vm.py shot DIR NAME.png     take a screenshot
python3 os/tests/vm.py key DIR ret           press a key, or a combination such as alt-f1
python3 os/tests/vm.py type DIR "text"       type simple text
python3 os/tests/vm.py click DIR X Y         click, as a fraction of the screen (0 to 1)
python3 os/tests/vm.py sh DIR "command"      run as root; needs --append "systemd.debug_shell=ttyS0"
python3 os/tests/vm.py stop DIR
"""

import argparse
import json
import os
import shutil
import socket
import subprocess
import time
from pathlib import Path

OVMF = Path("/usr/share/OVMF")
KEYS = {" ": "spc", "\n": "ret", "-": "minus", "=": "equal", ".": "dot", "/": "slash", ",": "comma"}
KEYS |= {";": "semicolon", "'": "apostrophe"}
SHIFTED = {"_": "minus", ":": "semicolon", "?": "slash", "|": "backslash", ">": "dot", '"': "apostrophe"}
SHIFTED |= {"<": "comma", "&": "7", "$": "4", "*": "8", "(": "9", ")": "0", "~": "grave_accent", "+": "equal"}


class Qmp:
    def __init__(self, folder: Path):
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.settimeout(30)
        self.sock.connect(str(folder / "qmp.sock"))
        self.file = self.sock.makefile("rw")
        self.file.readline()
        self("qmp_capabilities")

    def __call__(self, command: str, **arguments):
        self.file.write(json.dumps({"execute": command, "arguments": arguments}) + "\n")
        self.file.flush()
        while True:
            answer = json.loads(self.file.readline())
            if "error" in answer:
                raise SystemExit(answer["error"]["desc"])
            if "return" in answer:
                return answer["return"]

    def key(self, combination: str) -> None:
        keys = [{"type": "qcode", "data": k} for k in combination.split("-")]
        self("send-key", keys=keys)
        time.sleep(0.15)


def start(iso: Path | None, folder: Path, bios: bool, append: str, disk: Path | None) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    kvm = os.access("/dev/kvm", os.W_OK)
    command = [
        "qemu-system-x86_64", "-m", "6144", "-smp", "4", "-machine", "q35,smm=on",
        # The emulated AVX of "-cpu max" makes software graphics (llvmpipe) crash, so use a CPU without it.
        "-accel", "kvm" if kvm else "tcg,thread=multi", "-cpu", "host" if kvm else "Nehalem-v2",
        "-device", "virtio-vga,xres=1280,yres=800", "-display", "none",
        "-device", "qemu-xhci", "-device", "usb-tablet", "-nic", "user,model=virtio-net-pci",
        "-serial", "chardev:serial",
        "-chardev",
        f"socket,id=serial,path={folder}/serial.sock,server=on,wait=off,logfile={folder}/serial.log",
        "-qmp", f"unix:{folder}/qmp.sock,server=on,wait=off",
        "-daemonize", "-pidfile", f"{folder}/pid",
    ]  # fmt: skip
    if iso:
        command += ["-drive", f"file={iso},media=cdrom,readonly=on,if=none,id=cd"]
        command += ["-device", "ide-cd,drive=cd,bootindex=1"]
    if disk:
        if not disk.exists():
            subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", disk, "25G"], check=True)
        command += [
            "-drive",
            f"file={disk},if=none,id=hd,cache=unsafe",
            "-device",
            "virtio-blk,drive=hd,bootindex=2",
        ]
    if append:  # start the kernel directly to add options; this skips the boot loader
        for name in ("vmlinuz", "initrd"):
            subprocess.run(
                ["xorriso", "-osirrox", "on", "-indev", iso,
                 "-extract", f"/casper/{name}", folder / name],
                check=True, capture_output=True,
            )  # fmt: skip
        command += ["-kernel", f"{folder}/vmlinuz", "-initrd", f"{folder}/initrd"]
        command += ["-append", f"boot=casper {append}"]
    if not bios:  # UEFI with Microsoft keys, so Secure Boot is checked for real
        if iso:  # an installed system keeps the boot entries that its installation made
            shutil.copy(OVMF / "OVMF_VARS_4M.ms.fd", folder / "vars.fd")
        command += [
            "-global", "driver=cfi.pflash01,property=secure,value=on",
            "-drive", f"if=pflash,format=raw,readonly=on,file={OVMF}/OVMF_CODE_4M.secboot.fd",
            "-drive", f"if=pflash,format=raw,file={folder}/vars.fd",
        ]  # fmt: skip
    subprocess.run(command, check=True)
    print("started with", "KVM" if kvm else "software emulation (slow)")


def shell(folder: Path, command: str) -> int:
    """Run a command in the debug shell on the serial port and print its output."""
    with socket.socket(socket.AF_UNIX) as sock:
        sock.settimeout(50)
        sock.connect(str(folder / "serial.sock"))
        mark = f"END{time.time_ns()}"
        # The marker is split in the command, so its echo is not mistaken for the result.
        sock.sendall(f"stty -echo cols 200; {command}\necho {mark[:3]}''{mark[3:]} $?\n".encode())
        data = ""
        while f"{mark} " not in data or not data.endswith("\n"):
            data += sock.recv(65536).decode(errors="replace").replace("\r", "")
    body, _, code = data.rpartition(f"{mark} ")
    print(body)
    return int(code.split()[0])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("action", choices=["start", "shot", "key", "type", "click", "sh", "stop"])
    ap.add_argument("args", nargs="+")
    ap.add_argument("--bios", action="store_true")
    ap.add_argument("--append", default="")
    ap.add_argument("--disk", type=Path)
    o = ap.parse_args()
    if o.action == "start":
        iso = None if o.args[0] == "none" else Path(o.args[0]).resolve()
        disk = o.disk.resolve() if o.disk else None
        return start(iso, Path(o.args[1]).resolve(), o.bios, o.append, disk)
    if o.action == "sh":
        raise SystemExit(shell(Path(o.args[0]), o.args[1]))
    qmp = Qmp(Path(o.args[0]))
    if o.action == "shot":
        qmp("screendump", filename=str(Path(o.args[1]).resolve()), format="png")
    elif o.action == "key":
        for k in o.args[1:]:
            qmp.key(k)
    elif o.action == "type":
        for c in o.args[1]:
            key = SHIFTED.get(c) or KEYS.get(c, c.lower())
            qmp.key(f"shift-{key}" if c in SHIFTED or c.isupper() else key)
    elif o.action == "click":
        x, y = (int(float(v) * 32767) for v in o.args[1:3])
        move = [{"type": "abs", "data": {"axis": a, "value": v}} for a, v in (("x", x), ("y", y))]
        qmp("input-send-event", events=move)
        for down in (True, False):
            time.sleep(0.3)
            qmp("input-send-event", events=[{"type": "btn", "data": {"down": down, "button": "left"}}])
    else:
        qmp("quit")
    return None


if __name__ == "__main__":
    main()
