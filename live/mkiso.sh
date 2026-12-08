#!/bin/bash
# Runs inside the tools container. stdin: rootfs tar. Output: /out/$1
set -euo pipefail
W=/work; mkdir -p $W/root $W/iso/{live,.disk,boot/grub/i386-pc,EFI/BOOT}
tar -C $W/root --numeric-owner --exclude='dev/*' --exclude='proc/*' --exclude='sys/*' -xpf -
R=$W/root; I=$W/iso
rm -f $R/.dockerenv $R/run/.containerenv $R/etc/resolv.conf
echo altru > $R/etc/hostname; printf '127.0.0.1 localhost altru\n::1 localhost\n' > $R/etc/hosts
cp $R/boot/vmlinuz-* $I/live/vmlinuz; cp $R/boot/initrd.img-* $I/live/initrd.img
# Everything is up to date: skip systemd's first-boot rebuild jobs (3 s on an old laptop).
touch $R/usr; touch -r $R/usr $R/etc/.updated $R/var/.updated
mksquashfs $R $I/live/filesystem.squashfs -comp zstd -Xcompression-level 19 -b 1M -noappend -quiet -no-progress -e boot
echo "Altru Live $(date -u +%F)" > $I/.disk/info
cp /in/grub.cfg $I/boot/grub/grub.cfg
cp /usr/lib/grub/i386-pc/*.{mod,lst} $I/boot/grub/i386-pc/
printf 'search --file --set=root /.disk/info\nset prefix=($root)/boot/grub\n' > $W/early.cfg
grub-mkimage -O i386-pc-eltorito -c $W/early.cfg -p /boot/grub -o $I/boot/grub/i386-pc/eltorito.img \
  biosdisk iso9660 part_msdos part_gpt search search_fs_file normal configfile
# UEFI: Debian's signed shim and GRUB, so Secure Boot can stay on.
cp /usr/lib/shim/shimx64.efi.signed $I/EFI/BOOT/BOOTX64.EFI
cp /usr/lib/shim/mmx64.efi.signed $I/EFI/BOOT/mmx64.efi
cp /usr/lib/grub/x86_64-efi-signed/gcdx64.efi.signed $I/EFI/BOOT/grubx64.efi
truncate -s 12M $W/efi.img; mkfs.vfat -n ALTRU_EFI $W/efi.img >/dev/null
mcopy -s -i $W/efi.img $I/EFI ::/
(cd $I && find live -type f -exec sha256sum {} + > SHA256SUMS)
xorriso -as mkisofs -quiet -r -V ALTRU_LIVE -J -joliet-long -iso-level 3 -o "/out/$1" \
  --grub2-mbr /usr/lib/grub/i386-pc/boot_hybrid.img -partition_offset 16 --mbr-force-bootable \
  -append_partition 2 28732ac11ff8d211ba4b00a0c93ec93b $W/efi.img -appended_part_as_gpt \
  -iso_mbr_part_type a2a0d0ebe5b9334487c068b6b72699c7 \
  -c /boot.catalog -b /boot/grub/i386-pc/eltorito.img -no-emul-boot -boot-load-size 4 \
  -boot-info-table --grub2-boot-info -eltorito-alt-boot \
  -e '--interval:appended_partition_2:all::' -no-emul-boot $I
