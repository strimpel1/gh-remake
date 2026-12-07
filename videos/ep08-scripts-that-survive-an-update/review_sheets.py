"""Frames for checking, with ffmpeg.
    python review_sheets.py tile <video> <fps> <crop w:h:x:y or -> <cols>x<rows> <out.png> [start] [dur]
    python review_sheets.py at <video> <out_dir> <t1,t2,...>          # full frames at those seconds
    python review_sheets.py vol <video>                                 # mean / max volume
"""
import subprocess
import sys
from pathlib import Path

a = sys.argv
if a[1] == "tile":
    video, fps, crop, grid, out = a[2:7]
    vf = f"fps={fps}" + (f",crop={crop}" if crop != "-" else "") + f",tile={grid}"
    pre = ["-ss", a[7]] if len(a) > 7 else []
    dur = ["-t", a[8]] if len(a) > 8 else []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *pre, *dur, "-i", video, "-vf", vf, "-frames:v", "1", out], check=True)
    print(out)
elif a[1] == "at":
    video, out = a[2], Path(a[3])
    out.mkdir(parents=True, exist_ok=True)
    for t in a[4].split(","):
        p = out / f"f_{float(t):07.2f}.png"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", t, "-i", video, "-frames:v", "1", str(p)], check=True)
        print(p)
elif a[1] == "vol":
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", a[2], "-af", "volumedetect", "-vn", "-f", "null", "-"],
                       capture_output=True, text=True)
    print("\n".join(l for l in r.stderr.splitlines() if "volume" in l or "Duration" in l))
