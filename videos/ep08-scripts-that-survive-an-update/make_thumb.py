"""thumbnail.png for episode 8 (1920x1080), same look as the earlier episodes: a darkened real game frame, big white and
orange words, the real bytes in tiles. The title asks why the script breaks; the thumbnail shows the fix.
   Run: python make_thumb.py"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

D = Path(__file__).resolve().parent
BLACK, MONO = r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\consolab.ttf"
INK, ORANGE, PAPER = (11, 42, 48), (255, 90, 31), (207, 233, 223)


def font(path, size):
    return ImageFont.truetype(path, size)


bg = Image.open(D / "assets/shots/g_game.png").convert("RGB")
bg = bg.crop((0, 39, bg.width, bg.height))                       # drop the window's title bar
s = max(1920 / bg.width, 1080 / bg.height)
bg = bg.resize((round(bg.width * s), round(bg.height * s)), Image.LANCZOS)
bg = bg.crop(((bg.width - 1920) // 2, bg.height - 1080, (bg.width - 1920) // 2 + 1920, bg.height))
bg = ImageEnhance.Brightness(bg).enhance(0.62)
bg = Image.blend(bg, Image.new("RGB", bg.size, (12, 44, 50)), 0.52)
d = ImageDraw.Draw(bg)


def box(x, y, w, h, fill, text, f, color, shadow=14):
    d.rectangle([x + shadow, y + shadow, x + w + shadow, y + h + shadow], fill=INK)
    d.rectangle([x, y, x + w, y + h], fill=fill, outline=INK, width=10)
    tw = d.textlength(text, font=f)
    b = f.getbbox(text)
    d.text((x + (w - tw) / 2, y + (h - (b[3] - b[1])) / 2 - b[1]), text, font=f, fill=color)


d.text((80, 70), "FIND IT BY", font=font(BLACK, 170), fill=(255, 255, 255))
d.text((80, 260), "ITS BYTES", font=font(BLACK, 170), fill=ORANGE)

# The episode's real 23-byte signature, shortened: its first four bytes (subss xmm1,xmm0, the same in both builds),
# an ellipsis for the 15 in between, and its last four, the wildcards. Four bytes alone would match twice (scene 23).
mono = font(MONO, 96)
x = 90
for t in ("F3", "0F", "5C", "C8"):
    box(x, 570, 165, 140, PAPER, t, mono, INK, shadow=12)
    x += 185
d.text((x - 6, 585), "…", font=font(BLACK, 96), fill=(255, 255, 255))
x += 115
for t in ("??", "??", "??", "??"):
    box(x, 570, 165, 140, ORANGE, t, mono, (255, 255, 255), shadow=12)
    x += 185
d.text((95, 790), "not by its address", font=font(BLACK, 62), fill=(255, 255, 255))
box(1240, 890, 590, 110, ORANGE, "GAME HACKING #8", font(BLACK, 52), (255, 255, 255), shadow=10)
bg.save(D / "thumbnail.png")
print("thumbnail.png", bg.size)
