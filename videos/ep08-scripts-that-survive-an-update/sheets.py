"""Review sheets: python sheets.py <snapshot dir>  -> _sheets/sNN.png, four frames per sheet (2x2, half size)."""
import sys
from pathlib import Path
from PIL import Image
d = Path(sys.argv[1]); out = Path(__file__).parent / "_sheets"; out.mkdir(exist_ok=True)
for f in out.glob("*.png"): f.unlink()
fr = sorted(d.glob("frame-*.png"), key=lambda p: int(p.name.split("-")[1]))
for i in range(0, len(fr), 4):
    im = Image.new("RGB", (1920, 1080))
    for k, f in enumerate(fr[i:i + 4]):
        im.paste(Image.open(f).convert("RGB").resize((960, 540), Image.LANCZOS), (960 * (k % 2), 540 * (k // 2)))
    im.save(out / f"s{i // 4 + 1:02d}.png")
print(len(fr), "frames")
