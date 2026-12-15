"""Crops the raw capture session (lab/shots/ep10v2) into this episode's assets.   Run: python prep_clips.py [names]

- Visual Studio takes (lab/ep10_vs.py take <name>): the VS window, cut above its status bar -> assets/clips/vs_<name>.mp4
- runs (lab/ep10_session.py rec <name>): each window of the run cropped to its client area (its rectangle saved at
  recording time in <name>.rects.json) -> assets/clips/<name>_tg.mp4 (Target), _wt.mp4 (the trainer's terminal),
  _game.mp4 (AssaultCube), _con.mp4 (a console), _dev.mp4 (the developer command prompt)
- the docs search (lab/ep10_docs_hl.py search): one PNG per key, shown for its logged time -> assets/clips/search.mp4
- stills: copied to assets/shots/

Nothing is sped up here; build.py cuts the clips to the narration (typing may be sped up there, never a run). The one
change: the Visual Studio account picture at the top right of the title bar is painted over with the title bar's colour
(AVATAR) in every VS take and VS still, as episode 9 did. The recording hive shows the GitHub account signed in to Visual
Studio on this PC (the account lives in HKCU\Software\Microsoft\VSCommon\ConnectedUser, shared by every hive).
The steps logs (<name>.steps.txt) are copied next to the clips: build.py places the narration on them.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1] / "lab" / "shots" / "ep10v2"
CLIPS, SHOTS = HERE / "assets" / "clips", HERE / "assets" / "shots"
CLIPS.mkdir(parents=True, exist_ok=True)
SHOTS.mkdir(parents=True, exist_ok=True)
VS_STATUS = 34          # Visual Studio's status bar at the bottom of its window (physical pixels at 125 %)
# the account picture in a VS take (raw pixels of the 1920-wide window: x 1711-1736, y 7-32, the same in every take and
# still, measured with a scan of every take), covered with a margin; the title bar is #1B1B1B there
AVATAR = (1704, 2, 40, 38)
MASK = "drawbox=x=%d:y=%d:w=%d:h=%d:color=0x1B1B1B:t=fill" % AVATAR
SUFFIX = {"target": "tg", "wt": "wt", "game": "game", "con": "con", "dev": "dev"}


def ff(src, out, vf):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vf", vf + ",fps=30", "-c:v", "libx264", "-crf", "15",
                    "-pix_fmt", "yuv420p", "-g", "30", "-an", str(out)], check=True)
    print(out.name)


def even(v):
    return v // 2 * 2


def vs_take(name):
    src = RAW / f"{name}.mp4"
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of",
                                    "csv=p=0", str(src)], capture_output=True, text=True).stdout.strip().split(","))
    ff(src, CLIPS / f"vs_{name}.mp4", f"crop={even(w)}:{even(h - VS_STATUS)}:0:0,{MASK}")
    shutil.copy(RAW / f"{name}.steps.txt", CLIPS / f"vs_{name}.steps.txt")


def run(name, wins=None):
    meta = json.loads((RAW / f"{name}.rects.json").read_text())
    rx, ry, _, _ = meta["rec"]
    for win, (x, y, w, h) in meta["windows"].items():
        if win not in SUFFIX or (wins and win not in wins):
            continue
        ff(RAW / f"{name}.mp4", CLIPS / f"{name}_{SUFFIX[win]}.mp4", f"crop={even(w)}:{even(h)}:{x - rx}:{y - ry}")
    shutil.copy(RAW / f"{name}.steps.txt", CLIPS / f"{name}.steps.txt")


def search():
    steps = json.loads((RAW / "docs" / "search.steps.json").read_text())
    lst = RAW / "docs" / "search.ffconcat"
    with open(lst, "w") as f:
        f.write("ffconcat version 1.0\n")
        for s in steps:
            f.write(f"file '{s['png']}'\nduration {s['hold']}\n")
        f.write(f"file '{steps[-1]['png']}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf", "fps=30,format=yuv420p",
                    "-c:v", "libx264", "-crf", "15", "-g", "30", str(CLIPS / "search.mp4")], check=True)
    t, log = 0.0, []
    for s in steps:
        log.append(f"{t:7.2f} {s['what']}")
        t += s["hold"]
    (CLIPS / "search.steps.txt").write_text("\n".join(log) + "\n")
    print("search.mp4", round(t, 1), "s")


if __name__ == "__main__":
    only = set(sys.argv[1:])
    for st in sorted(RAW.glob("*.steps.txt")):
        name = st.name[:-len(".steps.txt")]
        if only and name not in only or not (RAW / f"{name}.mp4").exists():
            continue
        if (RAW / f"{name}.rects.json").exists():
            # only the windows each kind of run is about (the others may be covered or outside the recorded area)
            run(name, {"t": ("target", "wt"), "g": ("game", "con"), "dev": ("dev",)}[name.split("_")[0]])
        else:
            vs_take(name)
    if not only or "search" in only:
        search()
    for p in RAW.glob("*.png"):
        if not p.name.startswith("_"):
            shutil.copy(p, SHOTS / p.name)
            if p.name.startswith("vs_"):           # a Visual Studio still: the same account picture
                from PIL import Image, ImageDraw
                im = Image.open(SHOTS / p.name).convert("RGB")
                x, y, w, h = AVATAR
                ImageDraw.Draw(im).rectangle((x, y, x + w - 1, y + h - 1), fill=(0x1B, 0x1B, 0x1B))
                im.save(SHOTS / p.name)
    for old in (CLIPS / "cut").glob("*.mp4") if (CLIPS / "cut").exists() else []:
        old.unlink()            # cuts of clips that may have changed
