#!/usr/bin/env bash
set -euo pipefail
python -m pip install 'Pillow==12.2.0' 'piper-tts==1.9.0'
python -m piper_tts.download_voices en_US-lessac-medium
command -v ffmpeg
command -v ffprobe
