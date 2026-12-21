#!/bin/bash
# Denoise an sRGB render, preserving the original. CPU OIDN uses float PFM.
set -euo pipefail
src="${1:?Specify source JPEG or PNG}"
dest="${2:?Specify destination JPEG or PNG}"
[[ "$(realpath -m "$src")" != "$(realpath -m "$dest")" ]] || { echo 'Use a different output path' >&2; exit 1; }
work=$(mktemp -d)
trap 'rm -f "$work/in.pfm" "$work/out.pfm" "$work/albedo.pfm" "$work/normal.pfm"; rmdir "$work"' EXIT
oidn="${OIDN_BIN:-/tmp/champion-denoise/oidn-2.5.1.x86_64.linux/bin/oidnDenoise}"
[[ -x "$oidn" ]] || { echo 'Set OIDN_BIN to an oidnDenoise executable' >&2; exit 1; }
magick "$src" -strip -alpha off -endian LSB -define quantum:format=floating-point -depth 32 "$work/in.pfm"
features=()
if [[ "${3:-}" == --guides ]]; then
  stem=$(basename "${src%.*}")
  aux="${4:-$(dirname "$src")/aux}"
  for pass in albedo normal; do
    file="$aux/${stem}_${pass}_${FRAME:-0001}.exr"
    [[ -f "$file" ]] || { echo "Missing guide $file" >&2; exit 1; }
    # Preserve linear floating-point values, including signed normal components.
    ffmpeg -nostdin -v error -threads 2 -i "$file" -frames:v 1 -pix_fmt gbrpf32le -c:v pfm -update 1 "$work/$pass.pfm"
  done
  features=(--alb "$work/albedo.pfm" --nrm "$work/normal.pfm")
fi
"$oidn" -d cpu -f RT --ldr "$work/in.pfm" --srgb "${features[@]}" -q high --threads "${OIDN_THREADS:-4}" --affinity 0 -o "$work/out.pfm"
magick "$work/out.pfm" -set colorspace sRGB -strip -depth 8 -sampling-factor 4:4:4 -quality 96 "$dest"
