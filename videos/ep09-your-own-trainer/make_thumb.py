"""thumbnail.png for episode 9 (1920x1080), same look as the earlier episodes: a darkened real game frame, big white and
orange words, a badge. The title says what (read a game's memory in C++, from an empty project); the thumbnail says the
other half: every line typed, with the Microsoft docs, and three real lines of the reader's output from the live run
(lab/reader.out.txt, run 3).
   Run: python make_thumb.py"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

D = Path(__file__).resolve().parent
BLACK, MONO = r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\consolab.ttf"
INK, ORANGE, PAPER = (11, 42, 48), (255, 90, 31), (207, 233, 223)
CON = (12, 12, 12)


def font(path, size):
    return ImageFont.truetype(path, size)


bg = Image.open(D / "assets/v2/game_frame.png").convert("RGB")      # the game's client area, the fixed run (raw gfixed.mp4 at 10 s, HUD 100 and 20)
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


d.text((80, 70), "EVERY LINE", font=font(BLACK, 170), fill=(255, 255, 255))
d.text((80, 260), "TYPED.", font=font(BLACK, 170), fill=ORANGE)

# A console panel with three real lines of the reader's output from the live run (the magazine counting down).
x, y, w, h = 90, 540, 1050, 300
d.rectangle([x + 14, y + 14, x + w + 14, y + h + 14], fill=INK)
d.rectangle([x, y, x + w, y + h], fill=CON, outline=INK, width=10)
mono = font(MONO, 64)
for i, line in enumerate(("player 835708", "weapon 824328", "health 100   ammo 20")):
    d.text((x + 40, y + 30 + i * 84), line, font=mono, fill=ORANGE if i == 2 else (230, 230, 230))
d.text((95, 880), "+ every docs page, read", font=font(BLACK, 62), fill=(255, 255, 255))
box(1240, 890, 590, 110, ORANGE, "GAME HACKING #9", font(BLACK, 52), (255, 255, 255), shadow=10)
bg.save(D / "thumbnail.png")
print("thumbnail.png", bg.size)
