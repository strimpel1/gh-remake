"""Cuts the raw capture session (lab/shots/ep11, made with lab/ep11_cap.py) into the episode's assets: each recording
cropped to one window's client area (no title bar), and the screenshots copied.   Run: python prep_clips.py [names]

A clip is one (start, end) piece of a raw recording, so each event is on screen when the narration says it. Nothing is
sped up and no frame is altered: where the run is ahead of the voice, one frame is held (a pause, tagged on screen).
Raw times below were measured from the recordings (pixel changes per 0.1 s of the trainer's rows and Find Me's numbers).
"""
import shutil
import subprocess
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1] / "lab" / "shots" / "ep11"
CLIPS, SHOTS = HERE / "assets" / "clips", HERE / "assets" / "shots"
CLIPS.mkdir(parents=True, exist_ok=True)
SHOTS.mkdir(parents=True, exist_ok=True)

ROWS, COLS = 22, 48                 # the trainer's console in the clips: rows 1..22 (row 0 is empty), 48 columns
# client areas inside the raw recordings: (w, h, x, y)
FM = (832, 288, 1, 38)                          # f_*: findme.exe's console
FCON = (16 * COLS, 36 * ROWS, 902, 38 + 36)     # f_*: the trainer's console
GAME = (1580, 890, 1, 39)                       # g_*: AssaultCube without its title bar
GCON = (16 * COLS, 36 * ROWS, 1592, 38 + 36)    # g_*: the trainer's console

M = 20                              # a margin in the console's own background colour: its text starts at column 0
CONSOLES = ("con",)

CUTS = {
    # f_b1: F8 at raw 3.7 (trainer prints 90 90 90 90); H at 7.0 and 10.0 (hits 1, 2; health stays 100);
    # End at 12.9 (F3 0F 5C C8 back); H at 16.2 (75.00, hits 3). Held while both consoles wait for a key, so each key
    # lands on its word: F8 on "F eight", the first H on "I press H".
    "fb1": ("f_b1", (2.0, 12.4), {"findme": FM, "con": FCON}, [(3.5, 7.9), (6.6, 0.9)]),
    "fb1e": ("f_b1", (12.5, 17.8), {"findme": FM, "con": FCON}, [(15.6, 4.2)]),
    # f_b2: the same steps in build 2: F8 3.8, H 7.1 and 10.1, End 13.0, H 16.2
    "fb2": ("f_b2", (2.0, 12.4), {"findme": FM, "con": FCON}, [(3.6, 11.2)]),
    "fb2e": ("f_b2", (12.6, 17.8), {"findme": FM, "con": FCON}, [(15.7, 2.0)]),
    # g_patch: F8 at raw 3.0; trigger held 4.8-7.6, the HUD stays 20; End at 9.2; firing 10.9-12.3: 20 down to 10
    "cold": ("g_patch", (1.9, 9.1), {"game": GAME, "con": GCON}, []),
    # held 3.6 s at raw 4.5 (before the trigger, the game idle) so the firing starts on "I hold the trigger"
    "gpatch": ("g_patch", (2.5, 9.1), {"game": GAME, "con": GCON}, [(4.5, 3.6)]),
    # held 3.6 s at raw 10.6 (after End, before the firing) so the firing starts on "I fire again"
    "gend": ("g_patch", (8.7, 13.8), {"game": GAME, "con": GCON}, [(10.6, 3.6)]),
}


def chain(a, b, look, holds):
    """trim a..b, holding one frame for `secs` at each raw time t of holds [(t, secs), ...]."""
    if not holds:
        return f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,{look}[o]"
    cuts = [a] + [t for t, _ in holds] + [b]
    n = len(cuts) - 1
    parts = [f"[0:v]split={n}" + "".join(f"[i{k}]" for k in range(n))]
    for k in range(n):
        pad = f",tpad=stop_mode=clone:stop_duration={holds[k][1]}" if k < len(holds) else ""
        parts.append(f"[i{k}]trim={cuts[k]}:{cuts[k + 1]},setpts=PTS-STARTPTS,{look}{pad}[p{k}]")
    return ";".join(parts) + ";" + "".join(f"[p{k}]" for k in range(n)) + f"concat=n={n}:v=1[o]"


if __name__ == "__main__":
    import sys
    only = sys.argv[1:]
    for name, (raw, (a, b), wins, holds) in CUTS.items():
        if only and name not in only:
            continue
        for win, (w, h, x, y) in wins.items():
            look = f"crop={w}:{h}:{x}:{y}" + (f",pad={w + M}:{h}:{M}:0:color=0x0C0C0C" if win in CONSOLES else "") + ",fps=30"
            out = CLIPS / f"{name}_{win}.mp4"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(RAW / f"{raw}.mp4"), "-filter_complex",
                            chain(a, b, look, holds), "-map", "[o]", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                            "-g", "30", "-an", str(out)], check=True)
            print(out.name)
    for old in CLIPS.glob("*_fit*.mp4"):  # stale fits of changed clips
        old.unlink()

    # console screenshots (client areas) with the same margin as the clips; findme.exe's own screen as it is
    for p in RAW.glob("*.png"):
        if p.name.startswith("_"):
            continue
        im = Image.open(p).convert("RGB")
        if not p.name.startswith("f_findme") and "findme_end" not in p.name:
            out = Image.new("RGB", (im.width + M, im.height), (12, 12, 12))
            out.paste(im, (M, 0))
            im = out
        im.save(SHOTS / p.name)
    # the game firing with the patch on (raw g_patch at 6.0 s: HUD 20), for the thumbnail
    w, h, x, y = GAME
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "6.0", "-i", str(RAW / "g_patch.mp4"), "-frames:v", "1",
                    "-vf", f"crop={w}:{h}:{x}:{y}", str(SHOTS / "g_firing.png")], check=True)
    for p in RAW.glob("*.steps.txt"):
        shutil.copy(p, SHOTS / p.name)
    print(len(list(SHOTS.glob("*.png"))), "shots")
