#!/usr/bin/env bash
set -euo pipefail
sudo apt-get -o Acquire::Retries=2 -o Acquire::http::Timeout=20 -o Acquire::https::Timeout=20 update -qq
sudo apt-get -o Acquire::Retries=2 -o Acquire::http::Timeout=20 -o Acquire::https::Timeout=20 install -y --no-install-recommends ffmpeg fonts-dejavu-core
python -m pip install 'Pillow==12.2.0' 'piper-tts==1.9.0'
python -m piper_tts.download_voices en_US-lessac-medium
command -v ffmpeg
command -v ffprobe
