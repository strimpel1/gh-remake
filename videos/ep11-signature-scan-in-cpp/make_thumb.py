"""thumbnail.png for episode 11 (1920x1080), same look as the earlier episodes: a darkened real game frame, big white and
orange words, a badge. The title says what (find code by its bytes, from your own program); the thumbnail says the
other half: there is no address in the trainer, only bytes, shown as the trainer's real output from the live game run
(the gscan console still: the six bytes, then exactly one result at +C73EF).
   Run: python make_thumb.py"""
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

D = Path(__file__).resolve().parent
BLACK, MONO = r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\consolab.ttf"
INK, ORANGE = (11, 42, 48), (255, 90, 31)
CON = (12, 12, 12)


def font(path, size):
    return ImageFont.truetype(path, size)


RAW = D.parents[1] / "lab" / "shots" / "ep11v2"
# The game firing with the patch on: a frame of the game take, 2.5 s after F8 (gplay.steps.txt), the game's crop only.
import json
st = [ln.split() for ln in (RAW / "gplay.steps.txt").read_text().splitlines()]
t = float(next(a for a, b in st if b == "hot:F8")) + 2.5
R = json.load(open(RAW / "gplay.rects.json"))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", str(RAW / "gplay.mp4"), "-frames:v", "1",
                str(D / "assets/shots/g_firing.png")], check=True)
bg = Image.open(D / "assets/shots/g_firing.png").convert("RGB")
gx, gy, gw, gh = R["game"]
bg = bg.crop((gx - R["rec"][0], gy - R["rec"][1], gx - R["rec"][0] + gw, gy - R["rec"][1] + gh))
s = max(1920 / bg.width, 1080 / bg.height)
bg = bg.resize((round(bg.width * s), round(bg.height * s)), Image.LANCZOS)
bg = bg.crop(((bg.width - 1920) // 2, (bg.height - 1080) // 2, (bg.width - 1920) // 2 + 1920, (bg.height - 1080) // 2 + 1080))
bg = ImageEnhance.Brightness(bg).enhance(0.62)
bg = Image.blend(bg, Image.new("RGB", bg.size, (12, 44, 50)), 0.52)
d = ImageDraw.Draw(bg)


def box(x, y, w, h, fill, text, f, color, shadow=14):
    d.rectangle([x + shadow, y + shadow, x + w + shadow, y + h + shadow], fill=INK)
    d.rectangle([x, y, x + w, y + h], fill=fill, outline=INK, width=10)
    tw = d.textlength(text, font=f)
    b = f.getbbox(text)
    d.text((x + (w - tw) / 2, y + (h - (b[3] - b[1])) / 2 - b[1]), text, font=f, fill=color)


d.text((80, 70), "NO ADDRESS.", font=font(BLACK, 170), fill=(255, 255, 255))
d.text((80, 260), "JUST BYTES.", font=font(BLACK, 170), fill=ORANGE)

# A console panel with real lines of the trainer's output from the live game run (the gscan still's text).
x, y, w, h = 90, 530, 1340, 300
d.rectangle([x + 14, y + 14, x + w + 14, y + h + 14], fill=INK)
d.rectangle([x, y, x + w, y + h], fill=CON, outline=INK, width=10)
mono = font(MONO, 58)
con = (RAW / "g6_1.txt").read_text(encoding="utf-8").splitlines()
lines = (next(ln for ln in con if ln.startswith("mask ")).strip(),
         next(ln for ln in con if ln.startswith("FF 08 8D 44 24 1C")).strip(),
         next(ln for ln in con if ln.startswith("exactly one")).strip())
for i, line in enumerate(lines):
    d.text((x + 40, y + 34 + i * 84), line, font=mono, fill=ORANGE if i == 1 else (230, 230, 230))
assert max(d.textlength(l, font=mono) for l in lines) < w - 60
d.text((95, 880), "found by the trainer itself", font=font(BLACK, 62), fill=(255, 255, 255))
box(1200, 890, 670, 110, ORANGE, "GAME HACKING #11", font(BLACK, 52), (255, 255, 255), shadow=10)
bg.save(D / "thumbnail.png")
print("thumbnail.png", bg.size)
