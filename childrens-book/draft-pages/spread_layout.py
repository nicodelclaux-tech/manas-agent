"""Lay bilingual story text onto a 16:9 spread illustration.
Usage: python3 spread_layout.py <art.png> <spread_number> <out.jpg>
Reads the EN/ES text for that spread from ../STORY.md.
English goes on the left page (navy), Spanish on the right page (red italics)."""
import re, sys, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

art, num, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
story = (Path(__file__).parent.parent / "STORY.md").read_text()
m = re.search(r"## Spread %d · (.*?)\n(.*?)\n---" % num, story, re.S)
title, body = m.group(1), m.group(2)
def section(tag):
    t = re.search(r"\*\*%s\*\*[^\n]*\n(.*?)(?=\n\n\*\*)" % tag, body, re.S).group(1)
    return [re.sub(r"[*]", "", l).strip() for l in t.strip().split("\n")]
en, es = section("EN"), section("ES")

W, H = 3200, 1800
im = Image.open(art).convert("RGB").resize((W, H), Image.LANCZOS)
d = ImageDraw.Draw(im, "RGBA")
DV = "/usr/share/fonts/truetype/dejavu/"
fen = ImageFont.truetype(DV + "DejaVuSerif.ttf", 32)
fes = fen  # Spanish is slanted below (no italic font installed)
NAVY, RED = (31, 42, 68), (176, 30, 40)

def panel(lines, x0, font, col, slant=False):
    wrapped = []
    for l in lines:
        wrapped += textwrap.wrap(l, 66) or [""]
    lh = 42
    h = len(wrapped) * lh + 50
    wmax = max(d.textlength(l, font=font) for l in wrapped)
    d.rounded_rectangle((x0, 40, x0 + wmax + 70, 40 + h), radius=30, fill=(255, 253, 245, 215))
    y = 65
    for l in wrapped:
        tw = int(d.textlength(l, font=font)) + 40
        line = Image.new("RGBA", (tw, lh), (0, 0, 0, 0))
        ImageDraw.Draw(line).text((10, 0), l, font=font, fill=col)
        if slant:  # fake italic, sheared about each line's own baseline
            k = 0.2
            line = line.transform(line.size, Image.AFFINE, (1, k, -k * lh, 0, 1, 0), Image.BICUBIC)
        im.paste(line, (x0 + 25, y), line)
        y += lh

panel(en, 70, fen, NAVY)
panel(es, W // 2 + 70, fes, RED, slant=True)
d.line((W // 2, 0, W // 2, H), fill=(0, 0, 0, 28), width=4)  # gutter
im.save(out, quality=88)
print("ok", title)
