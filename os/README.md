# os

**Status: Prototype (alpha).** A live ISO builds, boots and installs itself on a disk in a virtual machine. It has never been
tried on a real computer: do not install it on a computer whose data you need.

Based on Ubuntu 26.04 LTS packages, with KDE Plasma 6 on Wayland and the Apna theme, login screen, boot screen and dashboard.

## Build it

Needs Ubuntu 26.04 or a similar system, about 15 GB of free space, and root.

```bash
sudo apt install mmdebstrap squashfs-tools xorriso mtools dosfstools librsvg2-bin
```

```bash
sudo os/build-base.sh /var/tmp/apna
```

```bash
sudo os/build-iso.sh /var/tmp/apna
```

The first script downloads the packages. After a change to the theme, an app or the installer, only the second one is
needed; remove the `root` and `iso` folders in the work folder first. `APNA_ZSTD=3` makes a slightly larger ISO much faster.

| File | Purpose |
|---|---|
| `build-base.sh` | Stage 1: Ubuntu packages into a folder |
| `build-debs.sh` | Stage 2: our theme, dashboard and installer settings as three Debian packages (run by stage 3) |
| `build-iso.sh` | Stage 3: settings, clean-up, and the bootable ISO with its SHA-256 file |
| `config/` | Package list, boot menu, login and desktop defaults |
| `installer/` | Settings, look and clean-up script for the Calamares installer |
| `tests/vm.py` | Starts the ISO in QEMU, takes screenshots, sends clicks and runs commands |

## Try it

Write the ISO to a USB stick with any ISO writer (this erases the stick) and start the computer from it, or use a virtual
machine with 6 GB of memory (the size it was tested with). "Try APNAMACROSASS" runs from the stick and does not change the disk.
The live user is `apna`, and its password is empty.

## Install it

Open "Install Apna OS" on the live desktop. **"Erase disk" deletes everything on the selected disk**, and nothing is written
before the last "Install Now" button. No internet is needed.

- "Encrypt system" protects the disk with a passphrase (LUKS2). `/boot` stays unencrypted. A lost passphrase cannot be
  recovered.
- The user gets a password of at least 8 characters and administrator rights through `sudo`. The root account is locked.
- The live user and the installer are removed. The log is kept in `/var/log/apna-install.log`, without passwords.

## Security defaults

- Inbound connections are blocked (ufw). No service listens on the network.
- Boots with Secure Boot on, through Ubuntu's signed boot loader and kernel.
- AppArmor: Ubuntu does not load its profiles on a live system. Browsers then crash, so
  `config/apna-live-apparmor.sh` loads only the profiles that let browsers build their sandbox. The other profiles
  are not active in the live session.

## Known limits

- Never tried on a real computer. Wi-Fi, sound, graphics cards, sleep and printers are untested.
- No update channel for the Apna parts, rollback or recovery yet. Ubuntu's own updates are configured.
- Installer: only "Erase disk" with ext4 was tested. Manual partitioning, btrfs, installing next to Windows and
  automatic login were not.
- The signed GRUB reads its settings from `EFI/ubuntu`, so do not install next to Ubuntu: both would use that folder.
- No AI model is included; Apna AI needs Ollama and a downloaded model.
- The ISO is not signed, and two builds are not byte-for-byte identical.
- The Apna packages are not in an update repository, so they do not update by themselves.
- In QEMU without KVM, use a CPU type without AVX (`vm.py` does this); software graphics crash otherwise.

Specification: [03-module-specifications.md](../documentation/03-module-specifications.md)
