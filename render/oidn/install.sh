#!/bin/bash
# Optional offline-render dependency for Linux x86_64. No root or system install.
set -euo pipefail
dest=/tmp/champion-denoise
release=oidn-2.5.1.x86_64.linux
archive="$dest/oidn.tar.gz"
checksum=743c3e2aff8c220d5d70fe6cb970fb3d36f2702d2693c61d1d148e404cf37cd6
mkdir -p "$dest"
if [[ ! -f "$archive" ]]; then
  curl --fail --location --retry 2 "https://github.com/RenderKit/oidn/releases/download/v2.5.1/$release.tar.gz" --output "$archive"
fi
printf '%s  %s\n' "$checksum" "$archive" | sha256sum --check
if [[ ! -x "$dest/$release/bin/oidnDenoise" ]]; then
  tar -xzf "$archive" -C "$dest"
fi
"$dest/$release/bin/oidnDenoise" --list-devices
