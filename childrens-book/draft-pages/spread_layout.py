"""Lay bilingual story text onto a 16:9 spread illustration, picture-book style.

Usage: python3 spread_layout.py <art.png> <spread_number> <out.jpg>
   or: from spread_layout import render_spread  (used by ../print-book/make_print_book.py)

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


font = lambda name, size: ImageFont.truetype(str(FONTS / name), size)
probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
NIGHT = {11}          # spreads with a dark sky: dark glow, no mist

def story_text(num):
    story = (ROOT / "STORY.md").read_text()
    body = re.search(r"## Spread %d · .*?\n(.*?)\n---" % num, story, re.S).group(1)
    def section(tag):
        t = re.search(r"\*\*%s\*\*[^\n]*\n(.*?)(?=\n\n\*\*)" % tag, body, re.S).group(1)
        return [re.sub(r"\*", "", l).strip() for l in t.strip().split("\n")]
    return section("EN"), section("ES")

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

def render_spread(art, num, W=3200, H=1800, size=34, top=50, outer=110, gutter=80,
                  gap=70, k=1.0, safe=0, sky_stretch=None):
    """Return the laid-out spread as an RGB image.

    W, H     canvas size in pixels (for print: trim + bleed at 300 dpi)
    size     body text size in px; top/outer/gutter/gap are margins in px
    k        scale for lettering sizes and glow (1.0 = the 3200 px mockup)
    safe     px from every edge (and from the gutter) that lettering must stay inside
    sky_stretch  (fraction of art height, new canvas aspect): fit the art to a taller
                 page by stretching only the plain sky band at the top
    """
    night = num in NIGHT
    src = Image.open(art).convert("RGB")
    if sky_stretch:
        band, _ = sky_stretch
        # scale so the art (after stretching the sky band) covers W x H; trim the sides
        base_h = src.height
        # we want width >= W and total height == H, with band stretch factor <= 1.25
        scale = max(W / src.width, H / (base_h * (1 + band * 0.25)))
        sw, sh = round(src.width * scale), round(base_h * scale)
        src = src.resize((sw, sh), Image.LANCZOS)
        need = H - sh
        if need > 0:
            b = round(sh * band)
            sky = src.crop((0, 0, sw, b)).resize((sw, b + need), Image.LANCZOS)
            canvas = Image.new("RGB", (sw, H))
            canvas.paste(sky, (0, 0)); canvas.paste(src.crop((0, b, sw, sh)), (0, b + need))
            src = canvas
        left = (src.width - W) // 2
        top_crop = (src.height - H) // 2
        im = src.crop((left, top_crop, left + W, top_crop + H)).convert("RGBA")
    else:
        im = src.resize((W, H), Image.LANCZOS).convert("RGBA")

    def glow_text(draw_fn):
        ink = Image.new("RGBA", im.size, (0, 0, 0, 0))
        draw_fn(ImageDraw.Draw(ink))
        r = max(3, round(17 * k)) | 1
        a = ink.split()[3].filter(ImageFilter.MaxFilter(r)).filter(ImageFilter.GaussianBlur(16 * k))
        halo = Image.new("RGBA", im.size, ((10, 18, 45) if night else CREAM) + (0,))
        halo.putalpha(a.point(lambda v: min(255, int(v * (0.6 if night else 0.95)))))
        im.alpha_composite(halo)
        im.alpha_composite(ink)

    def text_block(lines, x0, maxw, f, colour, columns=2):
        colw = (maxw - gap * (columns - 1)) // columns
        lh = int(f.size * 1.55)
        def starts_sentence(i):
            first = lines[i].lstrip("¡¿")[:1]
            prev = lines[i - 1].rstrip()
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
                for i, row in enumerate(wrap(part, f, colw)):
                    d.text((x0 + c * (colw + gap), top + i * lh), row, font=f, fill=colour + (255,))
        glow_text(draw)

    def lettering(text, fx, fy, lsize, rot, colour):
        lsize = round(lsize * k)
        f = font("luckiest-guy-latin-400-normal.woff2", lsize)
        stroke = max(6, lsize // 8)
        w = int(probe.textlength(text, font=f)) + 4 * stroke + 20
        h = int(lsize * 1.5) + 4 * stroke
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        o = 2 * stroke
        sh = round(8 * k)
        d.text((o + sh, o + sh), text, font=f, fill=(0, 0, 0, 80), stroke_width=stroke, stroke_fill=(0, 0, 0, 80))
        d.text((o, o), text, font=f, fill=colour + (255,), stroke_width=stroke, stroke_fill=(255, 255, 255, 255))
        layer = layer.rotate(rot, expand=True, resample=Image.BICUBIC)
        x, y = int(fx * W - layer.width / 2), int(fy * H - layer.height / 2)
        if safe:
            # keep inside the safe area, and wholly on one page (never across the gutter)
            x = min(max(x, safe), W - safe - layer.width)
            y = min(max(y, safe), H - safe - layer.height)
            mid = W // 2
            if x < mid + safe and x + layer.width > mid - safe:
                x = mid - safe - layer.width if fx < 0.5 else mid + safe
        im.alpha_composite(layer, (x, y))

    def sky_wash(depth):
        mask = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(mask)
        for y in range(depth):
            md.line((0, y, W, y), fill=int(175 * (1 - y / depth) ** 1.6))
        mist = Image.new("RGBA", (W, H), CREAM + (0,))
        mist.putalpha(mask.filter(ImageFilter.GaussianBlur(30 * k)))
        im.alpha_composite(mist)

    en, es = story_text(num)
    if not night:
        sky_wash(int(H * 0.40))
    en_col, es_col = ((250, 246, 225), (255, 196, 170)) if night else (NAVY, RED)
    pagew = W // 2 - outer - gutter
    text_block(en, outer, pagew, font("andika-latin-400-normal.woff2", size), en_col)
    text_block(es, W // 2 + gutter, pagew, font("andika-latin-400-italic.woff2", size), es_col)
    for spec in LETTERING.get(num, []):
        lettering(*spec)
    return im.convert("RGB")

if __name__ == "__main__":
    art, num, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    render_spread(art, num).save(out, quality=90)
    print("ok", out)
