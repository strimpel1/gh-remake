"""thumbnail.png for episode 12 (1920x1080), same look as the earlier episodes: a darkened real game frame, big white and
orange words, a badge. The title says what (a real trainer: hotkeys, toggles, a clean exit); the thumbnail says the other
half: close the trainer's window and the game's bytes go back, shown as the trainer's real log from the live game run
(assets/shots/g_trainer.log: the window's X, then +C73EF back to FF 08).
   Run: python make_thumb.py"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

D = Path(__file__).resolve().parent
BLACK, MONO = r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\consolab.ttf"
INK, ORANGE = (11, 42, 48), (255, 90, 31)
CON = (12, 12, 12)


def font(path, size):
    return ImageFont.truetype(path, size)


bg = Image.open(D / "assets/shots/g_firing.png").convert("RGB")     # the game firing with the patch on (prep_clips.py)
bg = bg.crop((0, 38, bg.width, bg.height))                           # without the window's title bar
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


big = font(BLACK, 170)
for text in ("CLOSE IT.", "BYTES GO BACK."):
    assert d.textlength(text, font=big) < 1760, text
d.text((80, 70), "CLOSE IT.", font=big, fill=(255, 255, 255))
d.text((80, 260), "BYTES GO BACK.", font=big, fill=ORANGE)

# A console panel with three real lines of the trainer's log from the live game run (assets/shots/g_trainer.log).
log = (D / "assets/shots/g_trainer.log").read_text(encoding="utf-8").splitlines()
lines = ("the window is closing", "  +C73EF: original bytes back, reads FF 08", "handle closed. Bye.")
assert all(l in log for l in lines)
x, y, w, h = 90, 530, 1500, 300
d.rectangle([x + 14, y + 14, x + w + 14, y + h + 14], fill=INK)
d.rectangle([x, y, x + w, y + h], fill=CON, outline=INK, width=10)
mono = font(MONO, 58)
for i, line in enumerate(lines):
    d.text((x + 40, y + 34 + i * 84), line, font=mono, fill=ORANGE if i == 1 else (230, 230, 230))
assert max(d.textlength(l, font=mono) for l in lines) < w - 60
d.text((95, 880), "the X, Ctrl+C or End", font=font(BLACK, 62), fill=(255, 255, 255))
box(1200, 890, 670, 110, ORANGE, "GAME HACKING #12", font(BLACK, 52), (255, 255, 255), shadow=10)
bg.save(D / "thumbnail.png")
print("thumbnail.png", bg.size)
