"""Cuts the raw capture session (lab/shots/ep08) into the episode's assets: each recording cropped to one window,
and the screenshots copied.   Run: python prep_clips.py

Waiting time inside a recording (nothing on screen changes while the capture script moves on) is cut out, so each
event is on screen when the narration says it: a clip is a list of (start, end) pieces of the raw recording, joined.
Nothing is sped up and no frame is altered. "hold" repeats the first frame before the clip starts.
"""
import shutil
import subprocess
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1] / "lab" / "shots" / "ep08"
CLIPS, SHOTS = HERE / "assets" / "clips", HERE / "assets" / "shots"
CLIPS.mkdir(parents=True, exist_ok=True)
SHOTS.mkdir(parents=True, exist_ok=True)

CON = (936, 326, 8, 0)             # the practice program's console (its bottom edge was under another window)
CE = (942, 1064, 1608, 0)          # Cheat Engine, narrow layout
CEW = (1602, 1064, 958, 0)         # Cheat Engine, wide layout (array-of-bytes scans)
GAME = (1582, 930, 0, 0)

# raw recording -> pieces in raw seconds, windows to crop out of it, seconds of first-frame hold
CUTS = {
    # 100 on screen, H: 75 (raw 3.8), armor typed as 0.5 (raw ~10.8), H: 62.5 (raw 12.3). Ends before the third hit.
    "mult": ("m_mult", [(2.8, 14.0)], {"con": CON, "ce": CE}, 4.0),
    # tick (raw 4.5), H: hits 4 (6.8), H: hits 5 (8.7), untick (11.9), H: health 25 (14.2)
    "fixed": ("t_fixed", [(3.8, 7.1), (8.3, 9.4), (10.1, 17.6)], {"con": CON, "ce": CE}, 0),
    # tick (raw 7.1), H, H (9.6, 11.2), untick (14.3), H: health 50 (17.0)
    "aob": ("t_aob", [(5.6, 14.9), (16.5, 20.7)], {"con": CON, "ce": CEW}, 0),
    # H: 50 -> 25 (raw 3.8), E: the program dies (raw 6.7)
    "break": ("t_break", [(1.0, 11.3)], {"con": CON}, 0),
    # tick (raw 4.2), then the firing with the script on (raw 9 to 16)
    "gon": ("g_toggle", [(3.7, 4.9), (8.8, 18.0)], {"game": GAME, "ce": CE}, 0),
    # untick (raw 24.5), then the firing with the script off (raw 31 to 37)
    "goff": ("g_toggle", [(24.0, 25.4), (30.4, 38.8)], {"game": GAME, "ce": CE}, 0),
}

for name, (raw, pieces, wins, hold) in CUTS.items():
    for win, (w, h, x, y) in wins.items():
        parts = "".join(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[p{i}];" for i, (a, b) in enumerate(pieces))
        chain = parts + "".join(f"[p{i}]" for i in range(len(pieces))) + f"concat=n={len(pieces)}:v=1[c];[c]crop={w}:{h}:{x}:{y}"
        if hold:
            chain += f",tpad=start_mode=clone:start_duration={hold}"
        chain += ",fps=30[o]"
        out = CLIPS / f"{name}_{win}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(RAW / f"{raw}.mp4"), "-filter_complex", chain, "-map", "[o]",
                        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-g", "30", "-an", str(out)], check=True)
        print(out.name)
for old in CLIPS.glob("*_fit*.mp4"):
    old.unlink()

for p in RAW.glob("*.png"):
    if p.name.startswith("_") or p.name.startswith("tm_"):
        continue
    shutil.copy(p, SHOTS / p.name)
# The template's header comment holds the Windows user name: keep only the script below it (from line 10 on).
t = Image.open(RAW / "tm_template.png")
t.crop((0, 242, t.width, 650)).save(SHOTS / "tm_template.png")
for p in RAW.glob("*.txt"):
    shutil.copy(p, SHOTS / p.name)
(SHOTS / "tm_template.txt").unlink(missing_ok=True)
print(len(list(SHOTS.glob("*.png"))), "shots")
