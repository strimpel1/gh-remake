"""thumbnail.png for episode 11 (1920x1080), same look as the earlier episodes: a darkened real game frame, big white and
orange words, a badge. The title says what (find code by its bytes, from your own program); the thumbnail says the
other half: there is no address in the trainer, only bytes, shown as the trainer's real output from the live game run
(lab/trainer.out.txt, run 6: the six bytes, then exactly one result at ac_client.exe+C73EF).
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

# A console panel with three real lines of the trainer's output from the live game run (lab/trainer.out.txt, run 6).
x, y, w, h = 90, 530, 1340, 300
d.rectangle([x + 14, y + 14, x + w + 14, y + h + 14], fill=INK)
d.rectangle([x, y, x + w, y + h], fill=CON, outline=INK, width=10)
mono = font(MONO, 58)
lines = ("4. signature, 6 bytes, 0 of them ??:", "   FF 08 8D 44 24 1C", "6. exactly one: ac_client.exe+C73EF")
for i, line in enumerate(lines):
    d.text((x + 40, y + 34 + i * 84), line, font=mono, fill=ORANGE if i == 1 else (230, 230, 230))
assert max(d.textlength(l, font=mono) for l in lines) < w - 60
d.text((95, 880), "found by the trainer itself", font=font(BLACK, 62), fill=(255, 255, 255))
box(1200, 890, 670, 110, ORANGE, "GAME HACKING #11", font(BLACK, 52), (255, 255, 255), shadow=10)
bg.save(D / "thumbnail.png")
print("thumbnail.png", bg.size)
