"""Cut the raw recordings of episode 7 (lab/shots/ep07) into one clip per window, copy the screenshots the episode uses,
and print when things change in each recording (to place narration against the real events).   Run once: python prep_clips.py"""
import shutil
import subprocess
from pathlib import Path

import numpy as np

RAW = Path(__file__).resolve().parents[2] / "lab" / "shots" / "ep07"
A = Path(__file__).resolve().parent / "assets"
GAME, MV, LIST = (0, 0, 1582, 930), (1608, 0, 942, 584), (1608, 1204, 942, 92)
CUTS = {  # name: (source, rectangle)
    "nop_game": ("n_fire", GAME),
    "rest_game": ("r_fire", GAME),
    "tog_game": ("t_toggle", GAME), "tog_mv": ("t_toggle", MV), "tog_list": ("t_toggle", LIST),
    "v2_game": ("v2_fire", GAME),
}
SHOTS = ["s_game", "n_before", "n_menu_mv", "n_dlg", "n_after", "r_list", "r_menu", "r_after", "a_empty", "a_tmenu_win", "a_frame", "a_dlg",
         "a_template", "a_v1", "a_v2", "t_off", "t_on", "t2_on", "j_jmp", "j_newmem", "j_off", "j_newmem2", "j_newmem2_dec", "b_score",
         "c_many", "c_reg_me", "c_reg_bot", "c_v2", "c_game", "d_top", "d_fields", "d_two_top", "d_two_fields", "d_new"]
REG = {"hud": (476, 856, 200, 62), "mv row": (1608 + 160, 288, 400, 22), "tick": (1608 + 10, 1260, 40, 22)}

for name, (src, (x, y, w, h)) in CUTS.items():
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(RAW / f"{src}.mp4"), "-vf", f"crop={w}:{h}:{x}:{y}", "-r", "30",
                    "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-g", "30", "-an", str(A / "clips" / f"{name}.mp4")], check=True)
SEG = {"on": [(1.5, 7.0), (10.2, 22.0)], "off": [(25.6, 28.6), (31.6, 42.5)]}   # the waits between the actions are cut out
for part, segs in SEG.items():
    sel = "+".join(f"between(t,{a},{b})" for a, b in segs)
    for win in ("game", "mv", "list"):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(A / "clips" / f"tog_{win}.mp4"), "-vf", f"select='{sel}',setpts=N/30/TB",
                        "-r", "30", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-g", "30", "-an", str(A / "clips" / f"tog_{part}_{win}.mp4")],
                       check=True)
# the restore recording starts 2.2 s later in the scene (its first frame is held), so each drop lands on its spoken number
src = A / "clips" / "rest_game.mp4"
tmp = A / "clips" / "rest_tmp.mp4"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vf", "tpad=start_mode=clone:start_duration=2.2", "-r", "30", "-c:v", "libx264",
                "-crf", "16", "-pix_fmt", "yuv420p", "-g", "30", "-an", str(tmp)], check=True)
tmp.replace(src)
for s in SHOTS:
    shutil.copy(RAW / f"{s}.png", A / "shots" / f"{s}.png")

for src in sorted({s for s, _ in CUTS.values()}):
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(RAW / f"{src}.mp4"), "-vf", "fps=10", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                       capture_output=True)
    fr = np.frombuffer(p.stdout, np.uint8).reshape(-1, 1360, 2552).astype(np.int16)
    print(f"== {src}: {len(fr) / 10:.1f}s")
    for r, (x, y, w, h) in REG.items():
        ts = [i / 10 for i in range(1, len(fr)) if (np.abs(fr[i, y:y + h, x:x + w] - fr[i - 1, y:y + h, x:x + w]) > 40).mean() > 0.004]
        runs = []
        for t in ts:
            if runs and t - runs[-1][1] < 0.35:
                runs[-1][1] = t
            else:
                runs.append([t, t])
        print(f"  {r:8s}", " ".join(f"{a:.1f}" if a == b else f"{a:.1f}-{b:.1f}" for a, b in runs))
