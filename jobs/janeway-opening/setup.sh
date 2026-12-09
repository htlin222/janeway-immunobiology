#!/usr/bin/env bash
set -euo pipefail
sudo apt-get update -qq
sudo apt-get install -y --no-install-recommends ffmpeg fonts-dejavu-core
python -m pip install 'Pillow==12.2.0' 'piper-tts==1.9.0'
python -m piper_tts.download_voices en_US-lessac-medium
command -v ffmpeg
command -v ffprobe
