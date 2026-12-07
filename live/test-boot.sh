#!/bin/bash
# Test-boot the newest image in an emulator. usage: live/test-boot.sh bios|uefi|safe|memory|report
set -uo pipefail
cd "$(dirname "$0")/.."; mode=${1:-bios}; iso=$(ls -t target/live/*.iso | head -1)
podman run --rm --name "altru-test-$mode" --device /dev/kvm --group-add keep-groups \
  -v "$PWD/live:/in:ro" -v "$PWD/target/live:/out" altru-live-tools python3 /in/test_boot.py "$mode" "/out/${iso##*/}"
