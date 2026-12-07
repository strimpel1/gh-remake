"""Cuts the raw capture session (lab/shots/ep09) into the episode's assets: each recording cropped to one window's
client area (no title bar), and the screenshots copied.   Run: python prep_clips.py

A clip is a list of (start, end) pieces of the raw recording, joined, so each event is on screen when the narration
says it. Nothing is sped up and no frame is altered.
"""
import shutil
import subprocess
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1] / "lab" / "shots" / "ep09"
CLIPS, SHOTS = HERE / "assets" / "clips", HERE / "assets" / "shots"
CLIPS.mkdir(parents=True, exist_ok=True)
SHOTS.mkdir(parents=True, exist_ok=True)

# client areas inside the raw recordings: (w, h, x, y)
GAME = (1580, 890, 1, 39)          # g_live: AssaultCube without its title bar
GCON = (736, 864, 1591, 38)        # g_live: the reader's console
TCON = (768, 432, 1, 38)           # t_live: target.exe's console
RCON = (736, 864, 821, 38)         # t_live: the reader's console

M = 20                              # a margin in the console's own background colour: its text starts at column 0
CONSOLES = ("con", "target")

# raw recording -> pieces in raw seconds, windows to crop out of it
CUTS = {
    # g_live: the reader starts at raw 5.2; one click = two rounds, lines at 14.5 (19, 18), 17.4, 20.4, 23.4, 26.3 ...
    "cold": ("g_live", [(12.4, 28.6)], {"game": GAME, "con": GCON}),
    # later in the same run: magazine 0 at about raw 39, the reload to 20 at about raw 41.0 ("Empty" ... "twenty" at 7.4 / 10.3)
    "live": ("g_live", [(31.0, 47.0)], {"game": GAME, "con": GCON}),
    # t_live: the reader's output at 4.9; H at about 9.4 (health 90), F at 12.1 (29), F at 14.5 (28):
    # from raw 5.0 they fall at 4.4, 7.1, 9.5, under "ninety" 5.8, "twenty-nine" 8.6, "twenty-eight" 9.7
    "tlive": ("t_live", [(5.0, 17.5)], {"target": TCON, "con": RCON}),
}

if __name__ == "__main__":
    for name, (raw, pieces, wins) in CUTS.items():
        for win, (w, h, x, y) in wins.items():
            parts = "".join(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[p{i}];" for i, (a, b) in enumerate(pieces))
            chain = parts + "".join(f"[p{i}]" for i in range(len(pieces))) + f"concat=n={len(pieces)}:v=1[c];[c]crop={w}:{h}:{x}:{y}"
            if win in CONSOLES:
                chain += f",pad={w + M}:{h}:{M}:0:color=0x0C0C0C"
            chain += ",fps=30[o]"
            out = CLIPS / f"{name}_{win}.mp4"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(RAW / f"{raw}.mp4"), "-filter_complex", chain, "-map", "[o]",
                            "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-g", "30", "-an", str(out)], check=True)
            print(out.name)
    for old in CLIPS.glob("*_fit*.mp4"):
        old.unlink()

    for p in RAW.glob("*.png"):
        if p.name.startswith("_"):
            continue
        im = Image.open(p).convert("RGB")
        if p.name.split("_")[0] in ("e", "g", "r", "t", "p") and p.name != "r_title.png":
            out = Image.new("RGB", (im.width + M, im.height), (12, 12, 12))   # console shots: the same margin
            out.paste(im, (M, 0))
            im = out
        im.save(SHOTS / p.name)
    for p in ("g_mistake_bytes.txt", "g_live_log.txt"):
        shutil.copy(RAW / p, SHOTS / p)
    # the game at the moment of the reader's game shots: bots added, health 100, magazine 20 (raw _g7.png)
    Image.open(RAW / "_g7.png").convert("RGB").save(SHOTS / "g_hud.png")
    # one still of the game from the live run (bots on the map, rifle, magazine 18), for the two-targets scene and the thumbnail
    w, h, x, y = GAME
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "15.5", "-i", str(RAW / "g_live.mp4"), "-frames:v", "1",
                    "-vf", f"crop={w}:{h}:{x}:{y}", str(SHOTS / "g_frame.png")], check=True)
    print(len(list(SHOTS.glob("*.png"))), "shots")
