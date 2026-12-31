"""Lay bilingual story text onto a 16:9 spread illustration, picture-book style.

Usage: python3 spread_layout.py <art.png> <spread_number> <out.jpg>

- Body text comes from ../STORY.md: English on the left page in navy, Spanish on
  the right page in red italics. It sits straight on the sky with a soft glow,
  with no boxes. The font is Andika, a typeface made for early readers.
- Shouts and sound effects ("lettering") are drawn into the scene as big,
  tilted, outlined words (Luckiest Guy) next to who says or makes them.
  Their positions are set per spread in LETTERING, as fractions of the
  spread, centred on the word.
"""
import re, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "fonts"
NAVY, RED, CREAM, WATER = (28, 40, 72), (170, 28, 38), (255, 252, 240), (25, 105, 170)

# (text, centre x, centre y, size, rotation in degrees, fill colour)
LETTERING = {
    1: [("WOOF! WOOF!", 0.30, 0.62, 66, -8, NAVY), ("¡GUAU, GUAU!", 0.31, 0.92, 60, 6, RED)],
    2: [("CRUNCH!", 0.71, 0.42, 70, -8, RED), ("¡ÑAM!", 0.80, 0.50, 62, 8, NAVY)],
    3: [("BRRRM!", 0.24, 0.44, 64, -6, RED), ("¡BRRRUM!", 0.30, 0.52, 54, 6, NAVY),
        ("CLUCK!", 0.08, 0.68, 52, -8, NAVY), ("¡COC-COC!", 0.12, 0.92, 48, 6, RED)],
    4: [("CLANG!", 0.82, 0.62, 74, 8, RED), ("¡CLONC!", 0.90, 0.95, 64, -6, NAVY),
        ("CRUNCH, CRUNCH", 0.56, 0.95, 46, -4, NAVY), ("ÑAM, ÑAM", 0.40, 0.88, 44, 4, RED)],
    5: [("BRAVO!", 0.17, 0.44, 74, -10, RED), ("¡OLÉ!", 0.28, 0.40, 70, 10, NAVY)],
    6: [("WHEE!", 0.73, 0.40, 76, -8, RED), ("¡AÚPA!", 0.95, 0.40, 70, 8, NAVY)],
    7: [("SPLOOOSH!", 0.35, 0.95, 72, -5, WATER), ("¡CHAAAPLÁS!", 0.70, 0.95, 64, 5, WATER)],
    8: [("BA-DUM-BA-DUM!", 0.72, 0.95, 60, -4, RED), ("¡PUM-PUM-PUM!", 0.42, 0.95, 54, 4, NAVY),
        ("SLOSH!", 0.80, 0.44, 56, 10, WATER), ("¡CHOF!", 0.86, 0.52, 50, -8, WATER)],
    9: [("GO! GO! GO!", 0.13, 0.42, 58, -8, RED), ("¡VAMOS!", 0.30, 0.42, 54, 8, NAVY),
        ("BAA!", 0.05, 0.62, 52, -10, NAVY), ("¡BEEE!", 0.20, 0.95, 50, 8, RED)],
    10: [("clip-clop, clip-clop", 0.30, 0.93, 44, -3, NAVY), ("cloc, cloc, cloc", 0.70, 0.95, 44, 3, RED)],
    11: [("shhh…", 0.20, 0.50, 44, -4, NAVY), ("chsss…", 0.26, 0.56, 40, 4, RED)],
    14: [("BYE! SEE YOU SOON!", 0.86, 0.38, 50, 6, RED), ("¡ADIÓS! ¡HASTA PRONTO!", 0.80, 0.44, 44, 4, NAVY)],
    12: [("BY MYSELF!", 0.33, 0.40, 104, 7, RED),
         ("¡YO SOLA!", 0.585, 0.40, 92, -7, RED),
         ("PASS!", 0.93, 0.40, 80, 6, NAVY),
         ("ba-dum… ba-dum", 0.79, 0.53, 46, 4, NAVY),
         ("pum… pum", 0.80, 0.585, 42, 4, RED)],
    13: [("BA-DUM-BA-DUM!", 0.20, 0.83, 74, 5, RED),
         ("¡PUM-PUM-PUM!", 0.22, 0.915, 62, 5, NAVY),
         ("SLOSH!", 0.07, 0.40, 60, -12, WATER),
         ("¡CHOF!", 0.15, 0.585, 56, 10, WATER),
         ("SLURP!", 0.40, 0.62, 58, -8, WATER),
         ("¡GLU-GLU!", 0.41, 0.68, 50, -8, WATER),
         ("PASS!", 0.585, 0.40, 96, -6, RED),
         ("¡APTO!", 0.90, 0.40, 96, 6, RED)],
}

art, num, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
story = (ROOT / "STORY.md").read_text()
body = re.search(r"## Spread %d · .*?\n(.*?)\n---" % num, story, re.S).group(1)

def section(tag):
    t = re.search(r"\*\*%s\*\*[^\n]*\n(.*?)(?=\n\n\*\*)" % tag, body, re.S).group(1)
    return [re.sub(r"\*", "", l).strip() for l in t.strip().split("\n")]

W, H = 3200, 1800
im = Image.open(art).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
font = lambda name, size: ImageFont.truetype(str(FONTS / name), size)
probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))

def wrap(lines, f, maxw):
    rows = []
    for line in lines:
        cur = ""
        for word in line.split():
            trial = (cur + " " + word).strip()
            if probe.textlength(trial, font=f) <= maxw:
                cur = trial
            else:
                rows.append(cur)
                cur = word
        rows.append(cur)
    return rows

NIGHT = {11}          # spreads with a dark sky: pale text, dark glow, no mist
night = int(sys.argv[2]) in NIGHT

def glow_text(draw_fn):
    """Draw ink on its own layer, then put a soft cream glow behind it."""
    ink = Image.new("RGBA", im.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(ink))
    a = ink.split()[3].filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(16))
    halo = Image.new("RGBA", im.size, ((10, 18, 45) if night else CREAM) + (0,))
    halo.putalpha(a.point(lambda v: min(255, int(v * (0.6 if night else 0.95)))))
    im.alpha_composite(halo)
    im.alpha_composite(ink)

def text_block(lines, x0, top, maxw, f, colour, columns=2, gap=70):
    """Set the page text in short columns with generous line spacing, so it
    stays easy to read without spreading down over the characters."""
    colw = (maxw - gap * (columns - 1)) // columns
    lh = int(f.size * 1.55)
    # Break into columns only where a new sentence starts (never mid-dialogue),
    # as close to the middle as possible.
    def starts_sentence(i):
        first = lines[i].lstrip("¡¿")[:1]
        prev = lines[i - 1].rstrip()
        # "—dice la veterinaria—." means the speaker carries on in the next line
        return first.isupper() and prev.endswith((".", "!", "?", "…")) and not prev.endswith(("—.", "—,"))
    mid = len(lines) / 2
    cut = min((i for i in range(1, len(lines)) if starts_sentence(i)), key=lambda i: abs(i - mid), default=round(mid))
    if "" in lines:  # a blank line in STORY.md marks the column break
        cut = lines.index("")
        parts = [lines[:cut], lines[cut + 1:]]
    else:
        parts = [lines[:cut], lines[cut:]] if columns == 2 else [lines]
    def draw(d):
        for c, part in enumerate(parts):
            rows = wrap(part, f, colw)
            for i, r in enumerate(rows):
                d.text((x0 + c * (colw + gap), top + i * lh), r, font=f, fill=colour + (255,))
    glow_text(draw)

def lettering(text, fx, fy, size, rot, colour):
    f = font("luckiest-guy-latin-400-normal.woff2", size)
    stroke = max(6, size // 8)
    w = int(probe.textlength(text, font=f)) + 4 * stroke + 20
    h = int(size * 1.5) + 4 * stroke
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    o = 2 * stroke
    d.text((o + 7, o + 9), text, font=f, fill=(0, 0, 0, 80), stroke_width=stroke, stroke_fill=(0, 0, 0, 80))
    d.text((o, o), text, font=f, fill=colour + (255,), stroke_width=stroke, stroke_fill=(255, 255, 255, 255))
    layer = layer.rotate(rot, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(layer, (int(fx * W - layer.width / 2), int(fy * H - layer.height / 2)))

def sky_wash(depth):
    """Soft cream mist across the top of the spread that fades into the art,
    so the words sit in the sky rather than in a box."""
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for y in range(depth):
        t = y / depth
        md.line((0, y, W, y), fill=int(175 * (1 - t) ** 1.6))
    mist = Image.new("RGBA", (W, H), CREAM + (0,))
    mist.putalpha(mask.filter(ImageFilter.GaussianBlur(30)))
    im.alpha_composite(mist)

en, es = section("EN"), section("ES")
if not night:
    sky_wash(int(H * 0.40))
size = 34
en_col, es_col = ((250, 246, 225), (255, 196, 170)) if night else (NAVY, RED)
text_block(en, 110, 50, W // 2 - 190, font("andika-latin-400-normal.woff2", size), en_col)
text_block(es, W // 2 + 110, 50, W // 2 - 190, font("andika-latin-400-italic.woff2", size), es_col)
for spec in LETTERING.get(num, []):
    lettering(*spec)
im.convert("RGB").save(out, quality=90)
print("ok", out)
