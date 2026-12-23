#!/usr/bin/env bash
# Stage 3: put the Apna packages on the base system and make a bootable live ISO.
# Usage: sudo os/build-iso.sh WORK_DIR   (run os/build-base.sh WORK_DIR first)
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
work=$(realpath "${1:?Usage: build-iso.sh WORK_DIR}")
version=0.2-alpha
name=APNAMACROSASS
root=${work:?}/root
iso=${work:?}/iso
[ "$(id -u)" = 0 ] || { echo "Run as root." >&2; exit 1; }
[ -d "$work/base" ] || { echo "Run build-base.sh first." >&2; exit 1; }
for old in "$root" "$iso"; do
  [ ! -e "$old" ] || { echo "Remove the folder from the last build first: $old" >&2; exit 1; }
done

cleanup() { for m in dev sys proc; do mountpoint -q "$root/$m" && umount -l "$root/$m"; done; true; }
trap cleanup EXIT
cp -a --reflink=auto "$work/base" "$root"
"$here/build-debs.sh" "$work/debs"

# --- Configure the system ---
mount -t proc proc "$root/proc"
mount -t sysfs -o ro sysfs "$root/sys"
mount -t tmpfs tmpfs "$root/dev"
for n in "null 3" "zero 5" "full 7" "random 8" "urandom 9"; do
  mknod -m 666 "$root/dev/${n% *}" c 1 "${n#* }"
done
in_root() { chroot "$root" env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin HOME=/root LANG=C.UTF-8 DEBIAN_FRONTEND=noninteractive "$@"; }

mkdir -p "$root/opt/apna-debs"
cp "$work"/debs/*.deb "$root/opt/apna-debs/"
in_root sh -c 'dpkg -i /opt/apna-debs/*.deb'
# Our launcher replaces the one of Calamares, which would start without the needed settings.
in_root dpkg-divert --quiet --local --rename --divert /usr/share/applications/calamares.desktop.off \
  --add /usr/share/applications/calamares.desktop

cat > "$root/usr/lib/os-release" <<EOF
NAME="$name"
PRETTY_NAME="$name $version"
VERSION="$version"
VERSION_ID="0.2"
ID=apnamacrosass
ID_LIKE="ubuntu debian"
UBUNTU_CODENAME=resolute
HOME_URL="https://github.com/apnamacrosass/ApnamacrosassOS"
LOGO=apna-logo
EOF
ln -sfn ../usr/lib/os-release "$root/etc/os-release"
printf '%s %s \\n \\l\n\n' "$name" "$version" > "$root/etc/issue"
echo apna > "$root/etc/hostname"
printf '127.0.0.1 localhost\n127.0.1.1 apna\n::1 localhost ip6-localhost ip6-loopback\n' > "$root/etc/hosts"
install -Dm644 "$here/config/sddm/apna.conf" "$root/etc/sddm.conf.d/10-apna.conf"
install -Dm644 "$here/config/xdg/kdeglobals" "$root/etc/xdg/kdeglobals"
printf 'export USERNAME="apna"\nexport USERFULLNAME="Apna live user"\nexport HOST="apna"\nexport BUILD_SYSTEM="Ubuntu"\nexport FLAVOUR="Apna"\n' \
  > "$root/etc/casper.conf"
printf 'network:\n  version: 2\n  renderer: NetworkManager\n' | install -Dm600 /dev/stdin "$root/etc/netplan/01-network-manager.yaml"
printf 'en_US.UTF-8 UTF-8\nen_IN UTF-8\nhi_IN UTF-8\n' > "$root/etc/locale.gen"
in_root locale-gen
echo 'LANG=en_US.UTF-8' > "$root/etc/default/locale"

ln -sfn /usr/share/zoneinfo/Asia/Kolkata "$root/etc/localtime"
echo Asia/Kolkata > "$root/etc/timezone"
install -Dm755 "$here/config/apna-live-apparmor.sh" "$root/usr/lib/apna/live-apparmor"
install -Dm644 "$here/config/apna-live-apparmor.service" "$root/usr/lib/systemd/system/apna-live-apparmor.service"

# Inbound connections are closed by default.
sed -i 's/^ENABLED=.*/ENABLED=yes/' "$root/etc/ufw/ufw.conf"
in_root systemctl enable sddm NetworkManager ufw bluetooth apna-live-apparmor
in_root systemctl set-default graphical.target
in_root update-alternatives --install /usr/share/plymouth/themes/default.plymouth default.plymouth \
  /usr/share/plymouth/themes/apna/apna.plymouth 200
in_root update-alternatives --set default.plymouth /usr/share/plymouth/themes/apna/apna.plymouth
in_root update-initramfs -u -k all

# --- Remove things that must be unique on each computer ---
in_root apt-get clean
: > "$root/etc/machine-id"
rm -f "$root/var/lib/dbus/machine-id" "$root/var/lib/systemd/random-seed"
cleanup

# --- Make the ISO tree ---
mkdir -p "$iso"/{casper,.disk,boot/grub/i386-pc,EFI/boot}
kernel=$(basename "$(find "$root/boot" -name 'vmlinuz-*' | sort -V | tail -1)")
cp "$root/boot/$kernel" "$iso/casper/vmlinuz"
cp "$root/boot/initrd.img-${kernel#vmlinuz-}" "$iso/casper/initrd"
chroot "$root" dpkg-query -W --showformat='${Package}\t${Version}\n' > "$iso/casper/filesystem.manifest"
du -sx --block-size=1 "$root" | cut -f1 > "$iso/casper/filesystem.size"
echo "$name $version \"alpha\" - amd64 ($(date -u +%Y%m%d))" > "$iso/.disk/info"
mksquashfs "$root" "$iso/casper/filesystem.squashfs" -noappend -quiet -no-progress -comp zstd \
  -Xcompression-level "${APNA_ZSTD:-15}" -wildcards \
  -e 'boot/initrd*' 'proc/*' 'sys/*' 'dev/*' 'run/*' 'tmp/*' 'opt/apna-debs' 'var/lib/apt/lists/*' 'var/log/*.log'
cp "$here/config/grub.cfg" "$root/usr/share/grub/unicode.pf2" "$iso/boot/grub/"

# UEFI: Ubuntu's signed boot files, so Secure Boot can stay on.
cp "$root/usr/lib/shim/shimx64.efi.signed.latest" "$iso/EFI/boot/bootx64.efi"
cp "$root/usr/lib/shim/mmx64.efi" "$iso/EFI/boot/mmx64.efi"
cp "$root/usr/lib/grub/x86_64-efi-signed/gcdx64.efi.signed" "$iso/EFI/boot/grubx64.efi"
esp=$work/efi.img
rm -f "$esp"
mkfs.vfat -C "$esp" 12288 > /dev/null
mmd -i "$esp" ::/EFI ::/EFI/boot
mcopy -i "$esp" "$iso"/EFI/boot/*.efi ::/EFI/boot/

# Legacy BIOS
pc=$root/usr/lib/grub/i386-pc
cp "$pc"/*.mod "$pc"/*.lst "$iso/boot/grub/i386-pc/"
chroot "$root" grub-mkimage -O i386-pc-eltorito -p /boot/grub biosdisk iso9660 > "$iso/boot/grub/i386-pc/eltorito.img"

(cd "$iso" && find . -type f ! -name eltorito.img ! -name md5sum.txt -print0 | sort -z | xargs -0 md5sum > md5sum.txt)
out=$work/apnamacrosass-$version-amd64.iso
xorriso -as mkisofs -quiet -r -V APNAMACROSASS -J -joliet-long -iso-level 3 -o "$out" \
  --grub2-mbr "$pc/boot_hybrid.img" --protective-msdos-label -partition_offset 16 \
  --mbr-force-bootable -append_partition 2 28732ac11ff8d211ba4b00a0c93ec93b "$esp" \
  -appended_part_as_gpt -iso_mbr_part_type a2a0d0ebe5b9334487c068b6b72699c7 \
  -c /boot.catalog -b /boot/grub/i386-pc/eltorito.img -no-emul-boot -boot-load-size 4 -boot-info-table --grub2-boot-info \
  -eltorito-alt-boot -e --interval:appended_partition_2::: -no-emul-boot "$iso"
(cd "$work" && sha256sum "$(basename "$out")" > "$(basename "$out").sha256")
ls -lh "$out"
