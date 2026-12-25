"""Reel kit. On a Mac, Homebrew's plain ffmpeg can't draw text, so the full build is used when it is installed."""
import os

for _d in ("/usr/local/opt/ffmpeg-full/bin", "/opt/homebrew/opt/ffmpeg-full/bin"):
    if os.path.isdir(_d):
        os.environ["PATH"] = _d + os.pathsep + os.environ.get("PATH", "")
