#!/bin/bash
# Build the Altru USB image. Needs only podman (no root). Output: target/live/
set -euo pipefail
cd "$(dirname "$0")/.."
out="$PWD/target/live"; mkdir -p "$out"
name="altru-live-$(date -u +%Y%m%d).iso"
podman build -t altru-live-tools --ignorefile live/Containerfile.tools.dockerignore -f live/Containerfile.tools .
podman build -t altru-live --ignorefile live/Containerfile.dockerignore -f live/Containerfile .
id=$(podman create altru-live /bin/true); trap 'podman rm -f "$id" >/dev/null' EXIT
podman export "$id" | podman run --rm -i -v "$PWD/live:/in:ro" -v "$out:/out" altru-live-tools bash /in/mkiso.sh "$name"
(cd "$out" && sha256sum "$name" > "$name.sha256" && ls -lh "$name" && cat "$name.sha256")
