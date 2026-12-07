# STATE - Altru platform (branch altru-metal)
Updated: 2026-12-07

## Now
Altru Session v0.3 boots from a USB image (live/). Passed in an emulator, not yet on a laptop.

## Next
1. Boot the stick on the Lenovo G700 and photograph the "Check laptop" page.
2. Fix what that shows, then: saved files on the stick, Broadcom Wi-Fi, installer.

## Gotchas
- Build and test run in rootless podman; nothing is installed on the VPS.
- nomodeset means no display for Altru (no simpledrm); that boot entry is the report page.
