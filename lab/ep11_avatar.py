"""Find the Visual Studio account picture in recordings or stills (episode 11; the rule in videos/EPISODES.md > Captures).

    python ep11_avatar.py raw                    # every raw VS take/still in lab/shots/ep11v2 (unmasked): should FIND it
    python ep11_avatar.py assets                 # the masked copies in the episode's assets: should find nothing
    python ep11_avatar.py render <mp4> <t0> <t1> [x y w h]   # a rendered stretch, 2 frames a second, in an area

The picture is a coloured identicon on the dark grey title bar (#1B1B1B): a pixel counts when one colour channel is
30 or more above another and it is brighter than 60. The title-bar icons are grey, so they never count.
"""
import glob
import os
import subprocess
import sys

from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(D, "shots", "ep11v2")
EP = os.path.join(D, "..", "videos", "ep11-signature-scan-in-cpp")
CORNER = (1660, 0, 1780, 45)          # raw VS window pixels around the picture (x 1712-1735, y 13-31)


def coloured(im, box):
    im = im.convert("RGB").crop(box)
    n = 0
    for r, g, b in list(im.getdata()):
        if max(r, g, b) > 60 and max(r, g, b) - min(r, g, b) >= 30:
            n += 1
    return n


def frames(mp4, fps="0.5", t0=None, t1=None, vf=""):
    tmp = os.path.join(os.environ["TEMP"], "ep11_avatar")
    os.makedirs(tmp, exist_ok=True)
    for f in glob.glob(os.path.join(tmp, "*.png")):
        os.remove(f)
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    if t0 is not None:
        cmd += ["-ss", str(t0), "-to", str(t1)]
    cmd += ["-i", mp4, "-vf", f"fps={fps}" + vf, os.path.join(tmp, "f%05d.png")]
    subprocess.run(cmd, check=True)
    return sorted(glob.glob(os.path.join(tmp, "*.png")))


def scan(paths):
    hits = 0
    for p in paths:
        if p.endswith(".mp4"):
            worst = max((coloured(Image.open(f), CORNER) for f in frames(p)), default=0)
        else:
            worst = coloured(Image.open(p), CORNER)
        hits += worst > 0
        print(f"{os.path.basename(p):24s} coloured pixels in the corner: {worst}")
    print(f"{hits} of {len(paths)} have the picture")


def main():
    what = sys.argv[1]
    if what == "raw":
        scan(sorted(glob.glob(os.path.join(RAW, "c_*.mp4")) + glob.glob(os.path.join(RAW, "b_err.mp4")) + glob.glob(os.path.join(RAW, "b_err.png"))
                    + glob.glob(os.path.join(RAW, "v_noaddr.png"))))
    elif what == "assets":
        scan(sorted(glob.glob(os.path.join(EP, "assets", "clips", "c_*.mp4")) + glob.glob(os.path.join(EP, "assets", "clips", "b_err.mp4"))
                    + glob.glob(os.path.join(EP, "assets", "shots", "b_err.png")) + glob.glob(os.path.join(EP, "assets", "shots", "v_noaddr.png"))))
    elif what == "render":
        mp4, t0, t1 = sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
        box = tuple(int(v) for v in sys.argv[5:9]) if len(sys.argv) > 8 else (0, 0, 1920, 1080)
        worst = 0
        for f in frames(mp4, "2", t0, t1):
            im = Image.open(f).convert("RGB").crop((box[0], box[1], box[0] + box[2], box[1] + box[3]))
            worst = max(worst, coloured(im, (0, 0, box[2], box[3])))
        print(f"{t0}-{t1}: coloured pixels {worst}")


if __name__ == "__main__":
    main()
