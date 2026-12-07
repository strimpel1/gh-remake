"""Cuts the raw capture session (lab/shots/ep10, made with lab/ep10_cap.py) into the episode's assets: each recording
cropped to one window's client area (no title bar), and the screenshots copied.   Run: python prep_clips.py

A clip is one (start, end) piece of the raw recording, so each event is on screen when the narration says it. Nothing is
sped up and no frame is altered. Raw times below were measured from the recordings (pixel changes per 0.1 s): the
recorder starts about 1.5 s before the first step in <name>.steps.txt.
"""
import shutil
import subprocess
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1] / "lab" / "shots" / "ep10"
CLIPS, SHOTS = HERE / "assets" / "clips", HERE / "assets" / "shots"
CLIPS.mkdir(parents=True, exist_ok=True)
SHOTS.mkdir(parents=True, exist_ok=True)

# client areas inside the raw recordings: (w, h, x, y)
GAME = (1580, 890, 1, 39)          # g_*: AssaultCube without its title bar
GCON = (958, 864, 1592, 38)        # g_*: the trainer's console
TCON = (768, 576, 1, 38)           # t_*: target.exe's console
RCON = (958, 864, 792, 38)         # t_*: the trainer's console

M = 20                              # a margin in the console's own background colour: its text starts at column 0
CONSOLES = ("con", "target")

CUTS = {
    # g_patch: F8 at raw 3.1 (console), trigger held 4.8-8.1 and 9.1-11.4, the HUD stays 20 throughout
    "patch": ("g_patch", (1.5, 13.9), {"game": GAME, "con": GCON}),
    # g_fresh: 2 (pistol) at raw 4.6, the trainer prints 9359F4 at 4.7; 1 (rifle) at 8.1, 935A08 at 8.3
    "fresh": ("g_fresh", (0.5, 11.9), {"game": GAME, "con": GCON}),
    # g_freeze: F7 at 2.5; trigger held 3.8-6.4 (HUD 19/20 flicker, "19 -> wrote 20" lines); F7 off 8.1; firing 9.4-10.1 to 13
    # held 3.8 s at raw 7.0 (trigger released, freeze still on) so F7 off lands on "off" and 13 on "thirteen" (review, attempt 1)
    "gfreeze": ("g_freeze", (1.5, 12.9), {"game": GAME, "con": GCON}, (7.0, 3.8)),
    # g_end: End at 3.0 (FF 08 read back, bye); firing 5.3-6.0: 20 down to 13
    # held 1.6 s at raw 5.0 (before the firing) so the drop to 13 follows "I fire" (review, attempt 1)
    "gend": ("g_end", (1.5, 9.2), {"game": GAME, "con": GCON}, (5.0, 1.6)),
    # t_freeze: F7 at 3.6; three "29 -> wrote 30" lines at 6.1, 7.1, 8.1 (target.exe keeps showing 30); F7 off 10.6;
    # 29 at 13.0, 28 at 14.0 on both screens
    "tfreeze": ("t_freeze", (2.5, 17.5), {"target": TCON, "con": RCON}),
    # t_patch: F8 at 3.5 (target.exe shows 90 90 from 3.6); F, F (stays 28); End at 10.1 (FF C8 from 10.2); F: 27 at 13.4
    "tpatch": ("t_patch", (2.0, 9.6), {"target": TCON, "con": RCON}),
    "tend": ("t_patch", (9.4, 17.0), {"target": TCON, "con": RCON}),
    # t_noprot: F8 at 3.0 (90 90, clip 2.7); F (stays 27); cut before End (8.0): the narration does not cover it
    "noprot": ("t_noprot", (0.3, 7.9), {"target": TCON, "con": RCON}),
}

if __name__ == "__main__":
    import sys
    only = sys.argv[1:]
    for name, (raw, (a, b), wins, *hold) in CUTS.items():
        if only and name not in only:
            continue
        for win, (w, h, x, y) in wins.items():
            look = f"crop={w}:{h}:{x}:{y}" + (f",pad={w + M}:{h}:{M}:0:color=0x0C0C0C" if win in CONSOLES else "") + ",fps=30"
            if hold:    # one frame held for `secs` at raw time `t`: nothing is sped up or altered, the run just pauses
                t, secs = hold[0]
                chain = (f"[0:v]split=2[x][y];[x]trim={a}:{t},setpts=PTS-STARTPTS,{look},tpad=stop_mode=clone:stop_duration={secs}[p];"
                         f"[y]trim={t}:{b},setpts=PTS-STARTPTS,{look}[q];[p][q]concat=n=2:v=1[o]")
            else:
                chain = f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,{look}[o]"
            out = CLIPS / f"{name}_{win}.mp4"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(RAW / f"{raw}.mp4"), "-filter_complex", chain, "-map", "[o]",
                            "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-g", "30", "-an", str(out)], check=True)
            print(out.name)
    for old in CLIPS.glob("*_fit*.mp4"):  # stale fits of changed clips
        old.unlink()

    # console screenshots: the same margin as the clips
    for p in RAW.glob("*.png"):
        if p.name.startswith("_"):
            continue
        im = Image.open(p).convert("RGB")
        if p.name.split("_")[0] in ("r", "t", "p") or p.name.startswith(("g_start", "g_fresh_con", "g_freeze_con", "g_patch_con",
                                                                          "g_end_con", "g_forgot", "g_closed")):
            out = Image.new("RGB", (im.width + M, im.height), (12, 12, 12))
            out.paste(im, (M, 0))
            im = out
        im.save(SHOTS / p.name)
    # the game as the session began (lab/shots/ep10/_g1.png: health 100, magazine 20, reserve 60), client area only
    w, h, x, y = GAME
    Image.open(RAW / "_g1.png").convert("RGB").crop((x, y, x + w, y + h)).save(SHOTS / "g_frame.png")
    # one still of the game firing with the patch on (raw g_patch at 5.0 s: muzzle flash, HUD 20), for the thumbnail
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "5.0", "-i", str(RAW / "g_patch.mp4"), "-frames:v", "1",
                    "-vf", f"crop={w}:{h}:{x}:{y}", str(SHOTS / "g_firing.png")], check=True)
    for p in ("g_patch.steps.txt", "g_freeze.steps.txt", "t_freeze.steps.txt", "t_patch.steps.txt"):
        shutil.copy(RAW / p, SHOTS / p)
    print(len(list(SHOTS.glob("*.png"))), "shots")
