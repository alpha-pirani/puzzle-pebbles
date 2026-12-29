#!/bin/sh
# One-time setup on a fresh machine: Python packages, the Fredoka font, and a check that ffmpeg exists.
set -e
cd "$(dirname "$0")"
pip install --quiet --break-system-packages cairocffi numpy scipy opencv-python-headless 2>/dev/null \
  || pip install --quiet cairocffi numpy scipy opencv-python-headless
mkdir -p "$HOME/.fonts"
for f in Fredoka-600.ttf Fredoka-700.ttf; do if [ -f "fonts/$f" ]; then cp "fonts/$f" "$HOME/.fonts/"; else cp "$f" "$HOME/.fonts/"; fi; done
fc-cache -f "$HOME/.fonts" >/dev/null 2>&1 || true
command -v ffmpeg >/dev/null || { echo "ffmpeg is missing"; exit 1; }
fc-list | grep -q "Fredoka Light" || { echo "Fredoka font not found"; exit 1; }
python3 pics.py
echo "setup ok"
