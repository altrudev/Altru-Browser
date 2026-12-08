# Altru Live

A USB stick that starts a laptop straight into Altru Session. Debian 13 underneath,
Altru Session on top, with a home screen, one app at a time, Firefox, files, and an
"Is everything working?" page (Sound button in the top bar).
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

## Speed (8 Dec 2026)

`bench.py`: emulator with 2 cores, 2 GB memory, software graphics, 25 MB/s stick. One run each.

| | 7 Dec | 8 Dec |
| --- | --- | --- |
| Kernel start to usable screen | 19 s | 12 s |
| Memory used, home screen | 361 MB | 368 MB |
| Memory used, Firefox on Wikipedia | 907 MB | 906 MB |
| Processor busy, home screen | 0.3% | 0.6% |
| Processor busy, Firefox on Wikipedia | 7% | 18% |

`ui_test.py` clicks through the interface at 1366x768 and 1024x600. Not tested yet: joining
a Wi-Fi network, brightness and volume keys, touchpad tapping, sleep.
