#!/usr/bin/env bash
set -e
python3 -m pip install -r requirements.txt
command -v ffmpeg >/dev/null || { echo "Installing ffmpeg"; (sudo apt-get install -y ffmpeg || brew install ffmpeg); }
python3 run.py init && python3 run.py doctor
