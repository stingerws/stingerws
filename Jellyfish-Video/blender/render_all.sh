#!/usr/bin/env bash
# Full production render of every Blender scene -> PNG sequences -> renders/sNN.mp4 (ProRes-quality H.264 intermediates).
# usage: render_all.sh <blender-binary | python-with-bpy> [W H SAMPLES DEVICE]
#   1080p:  ./render_all.sh blender 1920 1080 128 GPU
#   4K:     ./render_all.sh blender 3840 2160 128 GPU      (Remotion then downscales or uses it for --scale=2)
set -e
BL="${1:-blender}"; W="${2:-1920}"; H="${3:-1080}"; S="${4:-128}"; DEV="${5:-GPU}"
cd "$(dirname "$0")"; mkdir -p ../renders
declare -A SCENES=( [s01]=s01_spark [s02]=s02_problem [s03]=s03_converge [s04]=s04_layers [s05]=s05_lux [s07]=s07_logo )
for id in s01 s02 s03 s04 s05 s07; do
  name="${SCENES[$id]}"; out="../renders/$id/f_"; rm -rf "../renders/$id"; mkdir -p "../renders/$id"
  echo "== $id ($name) ${W}x${H} @${S} samples on $DEV"
  if [[ "$BL" == *blender* ]]; then "$BL" -b -P "scenes/$name.py" -- --res $W $H --samples $S --device $DEV --glow --out "$out"
  else "$BL" "scenes/$name.py" --res $W $H --samples $S --device $DEV --out "$out"; fi
  ffmpeg -y -v error -framerate 30 -i "../renders/$id/f_%04d.png" -c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p "../renders/$id.mp4"
done
echo "done -> ../renders/s0*.mp4"
