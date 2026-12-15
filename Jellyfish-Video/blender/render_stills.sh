#!/usr/bin/env bash
# Renders one representative still per scene (fast proof / fallback frames for Remotion).
# usage: render_stills.sh <python-with-bpy | blender-binary> [W H SAMPLES]
set -e
PY="${1:-python3}"; W="${2:-1920}"; H="${3:-1080}"; S="${4:-64}"
cd "$(dirname "$0")"
run() { if [[ "$PY" == *blender* ]]; then "$PY" -b -P "scenes/$1.py" -- --res $W $H --samples $S --still $2 --out "../renders/stills/$1"; else "$PY" "scenes/$1.py" --res $W $H --samples $S --still $2 --out "../renders/stills/$1"; fi; }
run s01_spark 120; run s02_problem 135; run s03_converge 150; run s04_layers 280; run s05_lux 250; run s07_logo 200
