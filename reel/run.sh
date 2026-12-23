#!/bin/bash
# Baut Reel 10 in der Cloud Shell und legt es unter https://ja-wort-hochzeitsplaner.web.app/r/ ab
set -e
rm -rf ~/reelsrc && cp -r ~/jw/reel ~/reelsrc && cd ~/reelsrc
python3 -c "import cv2, PIL, numpy, imageio_ffmpeg" 2>/dev/null || pip3 install --user -q opencv-python-headless pillow numpy imageio-ffmpeg
python3 ${2:-reel11.py} ${1:-all}
