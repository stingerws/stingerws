@echo off
python -m pip install -r requirements.txt
where ffmpeg >nul 2>nul || winget install --id Gyan.FFmpeg -e
python run.py init
python run.py doctor
