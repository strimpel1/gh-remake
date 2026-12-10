"""Cuts the raw capture session (lab/shots/ep12, made with lab/ep12_cap.py) into the episode's assets: each recording
cropped to one window (title bar included, so the X that closes the trainer is on screen), and the screenshots copied.
   Run: python prep_clips.py [names]

A clip is one (start, end) piece of a raw recording, so each event is on screen when the narration says it. Nothing is
sped up and no frame is altered: where the run is ahead of the voice, one frame is held (a pause, tagged on screen).
A trainer console clip ends just before the frame where its window closed (after that the raw recording shows the
desktop); build.py fades the panel out at that moment (CLOSE below).
Raw times were measured from the recordings (pixel changes per 0.1 s of the trainer's rows, Target's rows, the HUD).
"""
import shutil
import subprocess
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1] / "lab" / "shots" / "ep12"
CLIPS, SHOTS = HERE / "assets" / "clips", HERE / "assets" / "shots"

# window rectangles inside the raw recordings (x, y, w, h), even sizes for H.264
TGT = (0, 0, 770, 614)            # t_*: target.exe's console window
TCON = (790, 0, 962, 650)         # t_*: the trainer's console window, title bar and rows 0..16
GAME = (0, 0, 1582, 930)          # g_*: AssaultCube's window
GCON = (1598, 0, 834, 560)        # g_*: the trainer's console window, 52 columns, title bar and rows 0..13
PEEK = (1598, 860, 834, 182)      # g_*: the second console (52 columns), where peek.exe runs

# Raw event times (s). t_ep10: F8 3.5, the window gone 7.9 (click about 7.3), F pressed at about 10.6, 11.8, 13.0.
# t_nf: F8 3.6, F6 5.9, H 8.4 and 9.6, End 11.9, H 14.7 (health 90). t_main: F7 3.6, F 6.2 and 7.4, F7 off 9.1, F8 11.0,
# F 14.1 and 15.3, the window gone 19.2 (click 19.0), F: 29 at 23.0, 28 at 24.0, 27 at 25.0.
# g_main: F7 9.9, trigger 11.4-14.2 (HUD 19/20), F7 off 15.3, F8 16.9, trigger 18.7-21.5 (HUD 20), click 24.55,
# window gone 24.7, peek typed 27.4-29.0, its answer 29.5, trigger 33.0-36.6 (20 down to 4).
CLOSE_RAW = {"t_ep10": 7.85, "t_main": 19.15, "g_main": 24.65}

# name: (raw file, (start, end), {window: rect}, [(raw time, hold seconds), ...])
CUTS = {
    "cold": ("g_main", (16.4, 37.0), {"game": GAME, "con": GCON, "peek": PEEK}, [(16.7, 2.0), (18.5, 2.4)]),
    "tep10": ("t_ep10", (2.4, 11.0), {"tgt": TGT, "con": TCON}, [(3.3, 6.0), (6.0, 4.0)]),
    "tnf": ("t_nf", (2.4, 15.6), {"tgt": TGT, "con": TCON}, [(5.7, 2.4), (11.0, 0.5)]),
    "tmain1": ("t_main", (2.4, 16.4), {"tgt": TGT, "con": TCON}, [(3.4, 7.0), (8.5, 0.8)]),
    "tmain2": ("t_main", (16.4, 26.4), {"tgt": TGT, "con": TCON}, [(22.0, 1.6)]),
    "gfreeze": ("g_main", (9.2, 15.8), {"game": GAME, "con": GCON}, [(11.2, 1.5), (14.6, 6.5)]),
    "gpatch": ("g_main", (16.0, 22.4), {"game": GAME, "con": GCON}, [(18.5, 6.3)]),
    "gclose": ("g_main", (22.4, 37.0), {"game": GAME, "con": GCON, "peek": PEEK}, [(32.0, 4.2)]),
}
CONSOLES = ("con",)


def out_time(name, raw_t):
    """Where raw time raw_t of a recording lands in clip `name` (holds before it pushed it later)."""
    _, (a, b), _, holds = CUTS[name]
    return round(raw_t - a + sum(s for t, s in holds if t <= raw_t), 2)


def pauses(name):
    """(clip time, seconds) of each held frame of clip `name`."""
    return [(round(out_time(name, t) - s, 2), s) for t, s in CUTS[name][3]]


def close_at(name):
    """Clip time at which the trainer's window closed, or None if this clip has no close."""
    raw = CUTS[name][0]
    t = CLOSE_RAW.get(raw)
    a, b = CUTS[name][1]
    return out_time(name, t) if t is not None and a <= t <= b else None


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
    CLIPS.mkdir(parents=True, exist_ok=True)
    SHOTS.mkdir(parents=True, exist_ok=True)
    only = sys.argv[1:]
    for name, (raw, (a, b), wins, holds) in CUTS.items():
        if only and name not in only:
            continue
        for win, (x, y, w, h) in wins.items():
            end = b
            close = CLOSE_RAW.get(raw)
            if win == "con" and close is not None and a < close < b:
                end = close                      # the trainer's console: stop before its window is gone
            hs = [(t, s) for t, s in holds if t < end]
            look = f"crop={w}:{h}:{x}:{y},fps=30"
            out = CLIPS / f"{name}_{win}.mp4"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(RAW / f"{raw}.mp4"), "-filter_complex",
                            chain(a, end, look, hs), "-map", "[o]", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                            "-g", "30", "-an", str(out)], check=True)
            print(out.name, close_at(name) if win == "con" else "")
    for old in CLIPS.glob("*_fit*.mp4"):       # stale fits of changed clips
        old.unlink()

    # console screenshots (client areas) with a 20 px margin in the console's colour, as in episode 11
    keep = ("t2_end", "t4_log", "t5_ctrlc", "t6_qfirst", "g_start", "g_peek", "p_build", "t3_start", "t1_target_end",
            "t3_target_end")
    for n in keep:
        im = Image.open(RAW / f"{n}.png").convert("RGB")
        if "target" not in n:
            out = Image.new("RGB", (im.width + 20, im.height), (12, 12, 12))
            out.paste(im, (20, 0))
            im = out
        im.save(SHOTS / f"{n}.png")
    # the game firing with the patch on (raw g_main at 20.0 s: HUD 20), for the thumbnail
    x, y, w, h = GAME
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "20.0", "-i", str(RAW / "g_main.mp4"), "-frames:v", "1",
                    "-vf", f"crop={w}:{h}:{x}:{y}", str(SHOTS / "g_firing.png")], check=True)
    for p in RAW.glob("[tg]_*.steps.txt"):
        shutil.copy(p, SHOTS / p.name)
    for p in RAW.glob("*_trainer.log"):
        shutil.copy(p, SHOTS / p.name)
    print(len(list(SHOTS.glob("*.png"))), "shots")
