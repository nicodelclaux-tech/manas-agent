"""Lay out one coloring page: the line art plus a two-line caption (EN / ES).

    python3 coloring_page.py <lineart.png> "<English caption>" "<Spanish caption>" <out.png>

Page: 8.5 x 11 in at 300 dpi (2550 x 3300 px), no bleed, 0.5 in margins.
Everything is pure black on white, so it prints well in black-and-white.
The art is cleaned up: greys pushed to white or black, so crayons and
markers get crisp lines and no muddy tones.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "fonts"
DPI = 300
PW, PH = 2550, 3300
M = 150                      # 0.5 in
CAPTION_H = 300              # bottom band for the caption

def clean_lineart(im, threshold=170):
    """Greyscale, then pure black/white with a little softening at the edges."""
    g = ImageOps.grayscale(im)
    g = ImageOps.autocontrast(g, cutoff=1)
    # keep anti-aliasing: map below-threshold to black ramp, above to white
    lut = [0 if v < threshold - 40 else 255 if v > threshold + 40 else int((v - (threshold - 40)) * 255 / 80)
           for v in range(256)]
    return g.point(lut)

def make_page(art_path, en, es, out=None):
    page = Image.new("L", (PW, PH), 255)
    art = clean_lineart(Image.open(art_path))
    box_w, box_h = PW - 2 * M, PH - 2 * M - CAPTION_H
    s = min(box_w / art.width, box_h / art.height)
    art = art.resize((round(art.width * s), round(art.height * s)), Image.LANCZOS)
    page.paste(art, ((PW - art.width) // 2, M + (box_h - art.height) // 2))
    d = ImageDraw.Draw(page)
    fe = ImageFont.truetype(str(FONTS / "andika-latin-700-normal.woff2"), 64)
    fs = ImageFont.truetype(str(FONTS / "andika-latin-400-italic.woff2"), 60)
    y = PH - M - CAPTION_H + 70
    d.text((PW // 2, y), en, font=fe, fill=0, anchor="ma")
    d.text((PW // 2, y + 95), es, font=fs, fill=0, anchor="ma")
    if out:
        page.save(out, dpi=(DPI, DPI))
    return page

if __name__ == "__main__":
    make_page(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
    print("ok", sys.argv[4])
