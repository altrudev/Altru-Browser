# STATE - Altru platform (branch altru-metal)
Updated: 2026-12-08

## Now
USB image starts into a home screen (altru-home) with one app at a time. Passed in an
emulator, not yet on a laptop. Installed on the laptop is the main goal; the stick is an option.

## Next
1. Boot the stick on the Lenovo G700; photograph the "Is everything working?" page.
2. Fix what that shows.
3. Installer (clear disk choice, big warning), then Broadcom Wi-Fi.
4. Small: hide Firefox's weather box, move altru-session.log out of the home folder,
   find why altru-session and Firefox use more processor and memory than on 7 Dec.

## Gotchas
- Build and test run in rootless podman; nothing is installed on the VPS.
- nomodeset means no display for Altru (no simpledrm); that boot entry is the report page.
- altru-home talks to altru-session through $XDG_RUNTIME_DIR/altru-session.sock (session/src/control.rs).
