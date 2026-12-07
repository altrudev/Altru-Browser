# Altru Live

A USB stick that starts a laptop straight into Altru Session. Debian 13 underneath,
Altru Session on top, with a simple top bar, Firefox, files and a "Check laptop" page.
It doesn't install anything. Saved files are gone after power off.

```bash
live/build.sh             # needs only podman, no root; image lands in target/live/
live/test-boot.sh bios    # also: uefi, safe, memory, report; needs /dev/kvm
```

Tested in an emulator only (7 Dec 2026): BIOS, UEFI with Secure Boot on, "without the
Nvidia chip", load into memory then stick removed, and the text report page. Real
graphics chips, touchpad, Wi-Fi, sound output and battery still need a real laptop.

Known gaps:
- Broadcom BCM43142 Wi-Fi (Lenovo G700) has no free driver; use a cable or phone tethering.
- Debian's kernel has no simpledrm, so Altru can't draw without a real graphics driver.
- 64-bit laptops only. No saved files, no installer.
- Time zone is fixed to Vancouver, keyboard to US.

Before giving the image to other people: it contains GPL software and vendor firmware,
so publish it together with the matching source packages and licence notes.
