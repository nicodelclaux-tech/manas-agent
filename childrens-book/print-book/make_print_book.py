"""Build the print-ready edition of Summer at Manás · Verano en Manás.

    python3 make_print_book.py            # writes everything into out/

Specs (match Amazon KDP / IngramSpark picture-book paperback rules):
- Trim 8 x 10 in, portrait. Full bleed 0.125 in. 300 dpi. RGB.
- Interior: 44 pages, each page 8.125 x 10.25 in (bleed on the outside edge,
  top and bottom; none at the gutter). Spreads are laid out as one 16.25 x
  10.25 in canvas and split into a left and a right page.
- Safe area: body text 0.6 in inside the trim and 0.6 in from the gutter;
  shouts and sound effects at least 0.5 in inside the trim and never across
  the gutter.
- Cover: a full wrap (back + spine + front) for 44 pages of colour paper,
  plus the front and back on their own for proofing.

Outputs (out/):
  Summer-at-Manas-interior.pdf      the 44 interior pages, for the printer
  Summer-at-Manas-cover-wrap.pdf    back, spine and front in one sheet, for the printer
  Summer-at-Manas-reading-copy.pdf  front cover, interior and back cover in reading
                                    order, trimmed, for reading on screen and sharing
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
from reportlab.pdfgen import canvas as pdfcanvas
from reportlab.lib.utils import ImageReader

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "draft-pages"))
from spread_layout import render_spread, NAVY, RED, CREAM  # noqa: E402

ART, SHEETS, FONTS, OUT = HERE / "art", ROOT / "character-sheets", ROOT / "fonts", HERE / "out"
OUT.mkdir(exist_ok=True)

DPI = 300
IN = lambda x: round(x * DPI)
TRIM_W, TRIM_H, BLEED = 8.0, 10.0, 0.125
PW, PH = IN(TRIM_W + BLEED), IN(TRIM_H + 2 * BLEED)   # 2438 x 3075 px
SW = IN(2 * TRIM_W + 2 * BLEED)                         # 4875 px spread
B = IN(BLEED)
MARGIN = IN(0.6)
PAGES = 44
SPINE = round(PAGES * 0.002347, 3)                      # in, KDP premium colour paper

PAPER = (255, 250, 238)
GOLD = (196, 150, 60)
GREEN = (62, 110, 70)

def F(name, px):
    files = {"title": "luckiest-guy-latin-400-normal.woff2", "body": "andika-latin-400-normal.woff2",
             "bold": "andika-latin-700-normal.woff2", "italic": "andika-latin-400-italic.woff2",
             "bolditalic": "andika-latin-700-italic.woff2"}
    return ImageFont.truetype(str(FONTS / files[name]), px)

PT = lambda pt: round(pt / 72 * DPI)   # type size in points -> px

# ---------------------------------------------------------------- page helpers

class Page:
    """One interior page at full bleed. side is 'L' (even page) or 'R' (odd)."""
    def __init__(self, side, bg=PAPER, img=None):
        self.side = side
        self.im = img if img is not None else Image.new("RGB", (PW, PH), bg)
        self.d = ImageDraw.Draw(self.im)
        # content box (trim + margins), in page pixels
        if side == "L":
            self.x0, self.x1 = B + MARGIN, PW - MARGIN
        else:
            self.x0, self.x1 = MARGIN, PW - B - MARGIN
        self.y0, self.y1 = B + MARGIN, PH - B - MARGIN
        self.cx = (self.x0 + self.x1) // 2
        self.w = self.x1 - self.x0

    def text(self, xy, s, f, fill, anchor="la", **kw):
        self.d.text(xy, s, font=f, fill=fill, anchor=anchor, **kw)

    def centred(self, y, s, f, fill, **kw):
        self.d.text((self.cx, y), s, font=f, fill=fill, anchor="ma", **kw)
        return y + f.size

    def para(self, y, s, f, fill, width=None, x=None, lh=1.5, align="left"):
        """Wrap s into width; returns the y after the paragraph."""
        width = width or self.w
        x = self.x0 if x is None else x
        for row in wrap(s, f, width):
            if align == "center":
                self.d.text((x + width // 2, y), row, font=f, fill=fill, anchor="ma")
            else:
                self.d.text((x, y), row, font=f, fill=fill)
            y += round(f.size * lh)
        return y

    def emblem(self, cx, cy, r, colour=RED, width=None):
        emblem(self.d, cx, cy, r, colour, width)

def wrap(s, f, width):
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    rows, cur = [], ""
    for word in s.split():
        t = (cur + " " + word).strip()
        if probe.textlength(t, font=f) <= width:
            cur = t
        else:
            rows.append(cur); cur = word
    rows.append(cur)
    return rows

def emblem(d, cx, cy, r, colour=RED, width=None):
    """The Manás mark: a horseshoe topped with a cross."""
    width = width or max(6, r // 4)
    d.arc((cx - r, cy - r, cx + r, cy + r), 140, 400, fill=colour, width=width)
    for a in (140, 400):  # little heel calkins
        import math
        t = math.radians(a)
        x, y = cx + (r - width / 2) * math.cos(t), cy + (r - width / 2) * math.sin(t)
        d.ellipse((x - width * 0.7, y - width * 0.7, x + width * 0.7, y + width * 0.7), fill=colour)
    top = cy - r - width // 2
    d.line((cx, top, cx, top - r * 0.9), fill=colour, width=width)
    d.line((cx - r * 0.38, top - r * 0.55, cx + r * 0.38, top - r * 0.55), fill=colour, width=width)

def outlined(d, xy, s, f, fill, stroke_fill=(255, 255, 255), stroke=None, anchor="ma", shadow=True):
    stroke = stroke or max(6, f.size // 9)
    if shadow:
        o = max(4, f.size // 22)
        d.text((xy[0] + o, xy[1] + o), s, font=f, fill=(0, 0, 0, 70) if False else (90, 60, 40),
               anchor=anchor, stroke_width=stroke, stroke_fill=(90, 60, 40))
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill)

def fit(name, text, maxw, pt):
    """The largest font up to pt points whose rendering of text fits in maxw px."""
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    px = PT(pt)
    while px > 20 and probe.textlength(text, font=F(name, px)) + px // 4 > maxw:
        px -= 4
    return F(name, px)

def glow(im, draw_fn, colour=CREAM, spread=18, strength=0.95):
    """Draw ink on its own layer and put a soft glow behind it (as on the spreads)."""
    base = im.convert("RGBA")
    ink = Image.new("RGBA", im.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(ink))
    a = ink.split()[3].filter(ImageFilter.MaxFilter(spread | 1)).filter(ImageFilter.GaussianBlur(spread))
    halo = Image.new("RGBA", im.size, colour + (0,))
    halo.putalpha(a.point(lambda v: min(255, int(v * strength))))
    base.alpha_composite(halo); base.alpha_composite(ink)
    return base.convert("RGB")

def cover_fit(path, w, h, focus=(0.5, 0.5), zoom=1.0):
    """Scale and crop art to fill w x h around a focus point (fractions); zoom > 1 crops closer."""
    im = Image.open(path).convert("RGB")
    s = max(w / im.width, h / im.height) * zoom
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = min(max(0, round(im.width * focus[0] - w / 2)), im.width - w)
    y = min(max(0, round(im.height * focus[1] - h / 2)), im.height - h)
    return im.crop((x, y, x + w, y + h))

def round_vignette(path, box, d, focus, ring=RED, zoom=2.2):
    """A circular picture cut from an illustration, with a white and coloured ring."""
    art = cover_fit(path, d, d, focus, zoom)
    mask = Image.new("L", (d, d), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, d - 1, d - 1), fill=255)
    canvas = Image.new("RGBA", (d + 60, d + 60), (0, 0, 0, 0))
    cd = ImageDraw.Draw(canvas)
    cd.ellipse((0, 0, d + 59, d + 59), fill=ring)
    cd.ellipse((14, 14, d + 45, d + 45), fill=(255, 255, 255))
    canvas.paste(art, (30, 30), mask)
    return canvas

def paste_rgba(page_im, layer, xy):
    base = page_im.convert("RGBA")
    base.alpha_composite(layer, (int(xy[0]), int(xy[1])))
    return base.convert("RGB")

def rule(p, y, colour=GOLD):
    p.d.line((p.cx - IN(0.9), y, p.cx + IN(0.9), y), fill=colour, width=6)
    p.emblem(p.cx, y - 2, 22, colour, 6) if False else None

# --------------------------------------------------------------------- content

TITLE_EN, TITLE_ES = "Summer at Manás", "Verano en Manás"

FOREWORD_EN = [
    "Manás de la Hoz is a real place: a green valley in Liendo, Cantabria, in the north of Spain, between limestone cliffs, holm-oak woods and the sea. Grey Arabian horses are bred there and trained for endurance riding, and every summer and every Christmas the cousins come back to help.",
    "In an endurance race, horse and rider cover long distances in loops. After each loop comes a vet gate: the crew cools the horse down with water, and a vet listens to its heart. Only when the heart is calm can they carry on. The fastest horse doesn't always win. A calm horse and a good team do. That's why Spanish riders say acabar es ganar: to finish is to win.",
    "This is a story about a greedy little pony, a cousin who is told she's too little, and a family where everyone helps. It's written in English and Spanish on every page, so you can read it in either language, or in both.",
    "Look out for Zipi and Zape, the two border collies, on every spread. Canela the rabbit is hiding in lots of pictures too.",
]
FOREWORD_ES = [
    "Manás de la Hoz es un lugar de verdad: un valle verde en Liendo, Cantabria, entre acantilados de piedra caliza, bosques de encinas y el mar. Allí se crían caballos árabes tordos y se entrenan para raids de resistencia, y cada verano y cada Navidad los primos vuelven para echar una mano.",
    "En un raid, caballo y jinete recorren largas distancias en varias vueltas. Después de cada vuelta hay un control veterinario: el equipo refresca al caballo con agua y el veterinario le escucha el corazón. Solo cuando el corazón está tranquilo pueden seguir. No siempre gana el caballo más rápido, sino el caballo tranquilo con un buen equipo. Por eso en los raids se dice: acabar es ganar.",
    "Este es un cuento sobre un poni muy glotón, una prima a la que le dicen que es demasiado pequeña, y una familia en la que todos ayudan. Está escrito en inglés y en español en cada página, para leerlo en un idioma, o en los dos.",
    "Busca a Zipi y Zape, los dos border collies, en cada página doble. Y Canela, la conejita, se esconde en muchos dibujos.",
]

DEDICATION_EN = "For the cousins, and for every pony who ever stole an apple."
DEDICATION_ES = "Para los primos, y para todos los ponis que alguna vez robaron una manzana."

# (sheet, name, kicker EN · ES, EN line, ES line)
CAST = [
    ("01-eldest-cousin", "Margarita", "THE COUSINS · LOS PRIMOS",
     "The eldest cousin. She knows how everything works, and rides the first loop of the Pony Raid.",
     "La prima mayor. Sabe cómo funciona todo y monta la primera vuelta del Raid."),
    ("02-brave-cousin", "Jimena", "THE COUSINS · LOS PRIMOS",
     "Brave, always first to the pony field, with the biggest grin at Manás.",
     "Valiente, siempre la primera en el prado de los ponis, con la sonrisa más grande de Manás."),
    ("03-boy-cousin", "Juan", "THE COUSINS · LOS PRIMOS",
     "Gentle and kind. He loves kissing the ponies on the nose.",
     "Tranquilo y cariñoso. Le encanta besar a los ponis en el hocico."),
    ("04-littlest-cousin", "Carla", "THE COUSINS · LOS PRIMOS",
     "The littlest cousin, who wants to do everything by herself.",
     "La prima más pequeña, que lo quiere hacer todo ella sola."),
    ("05-tia-elsa", "Tía Elsa", "THE FAMILY · LA FAMILIA",
     "She runs Manás and teaches the cousins to ride. Kind, busy, and a little bit bossy.",
     "Lleva Manás y enseña a montar a los primos. Cariñosa, muy ocupada y un poquito mandona."),
    ("12-tio-jorge", "Tío Jorge", "THE FAMILY · LA FAMILIA",
     "Tía Elsa's husband. Always on the phone, always ready to help, always with a wink.",
     "El marido de tía Elsa. Siempre al teléfono, siempre dispuesto a ayudar, siempre guiñando un ojo."),
    ("13-gus", "Gus", "THE FAMILY · LA FAMILIA",
     "The cousins' grandmother and Tío Jorge's big sister. She claps the loudest and never forgets the picnic.",
     "La abuela de los primos y hermana mayor de tío Jorge. Es la que más aplaude y nunca se olvida del picnic."),
    ("16-nico", "Nico", "THE FAMILY · LA FAMILIA",
     "Tía Elsa's eldest son. His shoulders are the tallest ride at Manás.",
     "El hijo mayor de tía Elsa. Sus hombros son el paseo más alto de Manás."),
    ("18-bea", "Bea", "THE FAMILY · LA FAMILIA",
     "The middle one, and the organiser. With Bea, nobody gets left behind.",
     "La mediana, y la que lo organiza todo. Con Bea, aquí no se queda nadie atrás."),
    ("19-charles", "Charles", "THE FAMILY · LA FAMILIA",
     "Bea's husband, a French surfer. He only came to watch bath day… and got soaked.",
     "El marido de Bea, un surfista francés. Solo venía a mirar el día de baño… y acabó empapado."),
    ("17-felipe", "Felipe", "THE FAMILY · LA FAMILIA",
     "The youngest of Tía Elsa's children. If it has a screen, a battery or propellers, Felipe can fix it.",
     "El pequeño de los hijos de tía Elsa. Si tiene pantalla, batería o hélices, Felipe lo arregla."),
    ("14-dahlia", "Dahlia", "FRIENDS · AMIGOS",
     "The ponies belong to Dahlia, and she loves every one of them, even on bath day.",
     "Los ponis son de Dahlia, y los quiere a todos, incluso el día de baño."),
    ("10-fin", "Fin", "FRIENDS · AMIGOS",
     "He drives the tractor, mends the fences and waves to everyone who goes by.",
     "Conduce el tractor, arregla las vallas y saluda a todo el que pasa."),
    ("11-dani", "Dani", "FRIENDS · AMIGOS",
     "He races the big Arabians in real endurance rides, over mountains and through rivers.",
     "Corre raids de verdad con los grandes árabes, por montañas y a través de ríos."),
    ("06-hero-black-pony", "Elvis", "THE PONIES · LOS PONIS",
     "Small, round, shaggy and VERY greedy. The hero of the Manás Pony Raid.",
     "Pequeño, redondo, peludo y MUY glotón. El héroe del Raid de Ponis de Manás."),
    ("07-dun-pony", "Sandy", "THE PONIES · LOS PONIS",
     "Kind and patient. She never hurries, and she always looks after the littlest riders.",
     "Buena y paciente. Nunca tiene prisa, y siempre cuida de los jinetes más pequeños."),
    ("09-white-pony-arabians", "Nube & the Arabians", "THE PONIES · LOS PONIS",
     "Nube is the fluffy winter pony who waits for Christmas. The grey Arabians are the stars of Manás.",
     "Nube es la poni blanca y peluda que espera la Navidad. Los árabes tordos son las estrellas de Manás."),
    ("20-ceni-peter-pan", "Ceni & Peter Pan", "THE PONIES · LOS PONIS",
     "Two old ponies, retired now. Nico rode them when he was little. Today they just graze.",
     "Dos ponis mayores, ya jubilados. Nico los montaba de pequeño. Ahora solo pastan."),
    ("08-zippy-zape-chippy", "Zipi, Zape & Chippy", "THE ANIMALS · LOS ANIMALES",
     "Zipi and Zape, the border collies, are in every picture. Chippy the dachshund chases the hens.",
     "Zipi y Zape, los border collies, salen en cada dibujo. Chippy, la perrita salchicha, persigue a las gallinas."),
    ("15-canela-trote-galope", "Canela, Trote & Galope", "THE ANIMALS · LOS ANIMALES",
     "Canela the rabbit hides in lots of pictures. Trote and Galope are sheep who think they're horses.",
     "Canela, la conejita, se esconde en muchos dibujos. Trote y Galope son ovejas que se creen caballos."),
]

SPOT = [("Zipi & Zape on every spread", "Zipi y Zape en cada página doble"),
        ("Canela the rabbit", "Canela, la conejita"),
        ("Chippy chasing a hen", "Chippy persiguiendo a una gallina"),
        ("Felipe's drone", "el dron de Felipe"),
        ("Trote & Galope in a race", "Trote y Galope en una carrera"),
        ("the four new foals", "los cuatro potros nuevos")]

RAID = [("Loop", "Vuelta", "A marked ride out and back. A raid has several.",
         "Un recorrido señalizado que sale y vuelve. Un raid tiene varias."),
        ("Vet gate", "Control veterinario", "The stop after every loop, where the vet checks the pony.",
         "La parada después de cada vuelta, donde el veterinario revisa al poni."),
        ("Crew", "Equipo", "The helpers with buckets and sponges who cool the pony down.",
         "Los ayudantes con cubos y esponjas que refrescan al poni."),
        ("Heart rate", "Pulso", "How fast the heart beats. It has to slow down before the pony can go on.",
         "Lo rápido que late el corazón. Tiene que bajar antes de poder seguir."),
        ("Pass!", "¡Apto!", "What the vet says when the pony is fit to carry on.",
         "Lo que dice el veterinario cuando el poni puede seguir."),
        ("To finish is to win", "Acabar es ganar", "The motto of endurance riders: getting home safe and sound is what counts.",
         "El lema de los raids: lo que cuenta es llegar sanos y salvos.")]

BLURB_EN = ("Every summer, the cousins come back to Manás. This year there's a pony race in August, "
            "and Elvis, who is small, round, shaggy and VERY greedy, wants to run it. "
            "But first he has to get fit… and little Carla has to show she isn't too little.")
BLURB_ES = ("Cada verano, los primos vuelven a Manás. Este año hay una carrera de ponis en agosto, "
            "y Elvis, pequeño, redondo, peludo y MUY glotón, quiere correrla. "
            "Pero antes tiene que ponerse en forma… y la pequeña Carla tiene que demostrar que no es tan pequeña.")

# ------------------------------------------------------------------- the pages

def page_half_title():
    p = Page("R")
    y = p.y0 + IN(2.2)
    outlined(p.d, (p.cx, y), TITLE_EN, fit("title", TITLE_EN, p.w, 54), RED)
    outlined(p.d, (p.cx, y + PT(70)), TITLE_ES, fit("title", TITLE_ES, p.w, 40), NAVY)
    v = round_vignette(ART / "cover-front.png", None, IN(3.4), (0.50, 0.55), zoom=1.5)
    p.im = paste_rgba(p.im, v, (p.cx - v.width // 2, y + PT(150)))
    return p

def page_copyright():
    p = Page("L")
    y = p.y0 + IN(2.0)
    p.emblem(p.cx, y, 40, GOLD)
    y += IN(0.5)
    y = p.para(y, DEDICATION_EN, F("italic", PT(16)), NAVY, align="center", lh=1.45)
    y = p.para(y + PT(10), DEDICATION_ES, F("italic", PT(16)), RED, align="center", lh=1.45)
    small, smi = F("body", PT(9)), F("italic", PT(9))
    lines = [
        (f"{TITLE_EN} · {TITLE_ES}", F("bold", PT(9.5)), NAVY),
        ("First edition, 2027. · Primera edición, 2027.", small, NAVY),
        ("Text and illustrations © 2027 the authors. All rights reserved.", small, NAVY),
        ("Texto e ilustraciones © 2027 los autores. Todos los derechos reservados.", smi, RED),
        ("No part of this book may be reproduced without permission.", small, NAVY),
        ("Prohibida la reproducción total o parcial sin permiso.", smi, RED),
        ("Set in Andika and Luckiest Guy (SIL Open Font License).", small, NAVY),
        ("Manás de la Hoz · Valle de Manás · Liendo · Cantabria · España", small, NAVY),
    ]
    yy = p.y1 - len(lines) * round(PT(9) * 1.7)
    for s, f, c in lines:
        p.centred(yy, s, f, c); yy += round(PT(9) * 1.7)
    return p

def page_title():
    p = Page("R")
    band = IN(4.6)
    art = cover_fit(ART / "spread-10-hires.jpg", PW, band, (0.45, 0.62))
    p.im.paste(art, (0, PH - band))
    fade = Image.new("L", (PW, IN(1.2)))
    for yy in range(fade.height):
        ImageDraw.Draw(fade).line((0, yy, PW, yy), fill=int(255 * (1 - yy / fade.height)))
    p.im.paste(Image.new("RGB", (PW, fade.height), PAPER), (0, PH - band), fade)
    p.d = ImageDraw.Draw(p.im)
    y = p.y0 + IN(0.9)
    p.emblem(p.cx, y, 46, RED)
    y += IN(0.55)
    outlined(p.d, (p.cx, y), TITLE_EN, fit("title", TITLE_EN, p.w, 64), RED)
    outlined(p.d, (p.cx, y + PT(82)), TITLE_ES, fit("title", TITLE_ES, p.w, 46), NAVY)
    y += PT(82) + PT(70)
    p.centred(y, "A story in English and Spanish", F("italic", PT(16)), NAVY)
    p.centred(y + PT(26), "Un cuento en inglés y en español", F("italic", PT(16)), RED)
    return p

def page_foreword(side, head, sub, paras, colour, italic):
    p = Page(side)
    y = p.y0 + IN(0.4)
    outlined(p.d, (p.cx, y), head, F("title", PT(36)), colour)
    y += PT(52)
    p.centred(y, sub, F("italic", PT(13)), colour)
    y += PT(40)
    f = F("italic" if italic else "body", PT(13.5))
    for para in paras:
        y = p.para(y, para, f, colour, lh=1.55) + PT(12)
    room = p.y1 - y - PT(10)
    dia = min(IN(2.4), room - 60)
    if dia > IN(1.2):
        v = round_vignette(ART / ("spread-09-hires.jpg" if side == "L" else "spread-13-hires.jpg"), None, dia,
                           (0.12, 0.70) if side == "L" else (0.26, 0.62), ring=colour)
        p.im = paste_rgba(p.im, v, (p.cx - v.width // 2, y + (room - v.height) // 2 + PT(10)))
    return p

def spread_pages(n):
    sp = render_spread(ART / f"spread-{n:02d}-hires.jpg", n, W=SW, H=PH, size=52,
                       top=B + IN(0.55), outer=B + MARGIN, gutter=MARGIN, gap=IN(0.3),
                       k=1.52, safe=B + IN(0.5), sky_stretch=(0.30, None))
    return [Page("L", img=sp.crop((0, 0, PW, PH))), Page("R", img=sp.crop((SW - PW, 0, SW, PH)))]

def page_meet():
    p = Page("L")
    y = p.y0 + IN(0.2)
    outlined(p.d, (p.cx, y), "Meet the family", F("title", PT(40)), RED)
    outlined(p.d, (p.cx, y + PT(52)), "Conoce a la familia", F("title", PT(30)), NAVY)
    y += PT(52) + PT(60)
    y = p.para(y, "Everyone at Manás has a job, from the littlest cousin to the oldest pony. Here's who's who.",
               F("body", PT(13)), NAVY, align="center")
    y = p.para(y + PT(4), "En Manás todos tienen una tarea, desde la prima más pequeña hasta el poni más viejo. Aquí están todos.",
               F("italic", PT(13)), RED, align="center")
    lineup = HERE / "art" / "lineup-hires.jpg"
    src = lineup if lineup.exists() else SHEETS / "00-lineup.png"
    im = Image.open(src).convert("RGB")
    w = PW - 2 * B + 0  # lineup runs edge to edge across the trim
    w = PW
    h = round(im.height * w / im.width)
    from PIL import ImageChops
    ly = p.y1 - h + IN(0.3)
    region = p.im.crop((0, ly, w, ly + h))
    p.im.paste(ImageChops.multiply(region, im.resize((w, h), Image.LANCZOS)), (0, ly))  # white -> paper
    p.d = ImageDraw.Draw(p.im)
    tree = [("Tía Elsa + Tío Jorge → Nico · Bea (+ Charles) · Felipe", NAVY),
            ("Gus: Tío Jorge's big sister, and the cousins' grandmother", NAVY),
            ("Gus: la hermana mayor de tío Jorge, y la abuela de los primos", RED)]
    yy = y + PT(26)
    for s, c in tree:
        p.centred(yy, s, F("bold" if c == NAVY and "→" in s else ("italic" if c == RED else "body"), PT(12)), c)
        yy += PT(22)
    return p

def cast_pages():
    pages, per = [], 3
    entries = CAST + [None]  # last slot: seek and find
    for i in range(0, len(entries), per):
        side = "R" if (len(pages) % 2 == 0) else "L"
        p = Page(side)
        rowh = (p.y1 - p.y0) // per
        for j, e in enumerate(entries[i:i + per]):
            top = p.y0 + j * rowh
            if e is None:
                spot_box(p, top, rowh)
                continue
            sheet, name, kicker, en, es = e
            img = Image.open(SHEETS / f"{sheet}.png").convert("RGB")
            iw = round(p.w * 0.60)
            ih = round(img.height * iw / img.width)
            img = img.resize((iw, ih), Image.LANCZOS)
            # soft rounded card behind the sheet
            card = Image.new("L", (iw, ih), 0)
            ImageDraw.Draw(card).rounded_rectangle((0, 0, iw - 1, ih - 1), radius=40, fill=255)
            left = (j % 2 == 0)
            ix = p.x0 if left else p.x1 - iw
            iy = top + (rowh - ih) // 2
            p.im.paste(img, (ix, iy), card)
            p.d = ImageDraw.Draw(p.im)
            p.d.rounded_rectangle((ix, iy, ix + iw, iy + ih), radius=40, outline=(230, 214, 186), width=5)
            tx = ix + iw + IN(0.25) if left else p.x0
            tw = p.w - iw - IN(0.25)
            y = iy + IN(0.05)
            p.text((tx, y), kicker, F("bold", PT(8)), GOLD); y += PT(16)
            ft = F("title", PT(24) if len(name) < 14 else PT(18))
            for row in wrap(name, ft, tw):
                p.d.text((tx, y), row, font=ft, fill=RED); y += round(ft.size * 1.05)
            y += PT(8)
            y = p.para(y, en, F("body", PT(11)), NAVY, width=tw, x=tx, lh=1.4) + PT(6)
            p.para(y, es, F("italic", PT(11)), RED, width=tw, x=tx, lh=1.4)
        pages.append(p)
    return pages

def spot_box(p, top, rowh):
    pad = IN(0.15)
    box = (p.x0, top + pad, p.x1, top + rowh - pad)
    p.d.rounded_rectangle(box, radius=50, fill=(250, 236, 205), outline=GOLD, width=6)
    y = box[1] + IN(0.25)
    outlined(p.d, (p.cx, y), "Can you find…?", F("title", PT(26)), RED)
    outlined(p.d, (p.cx, y + PT(34)), "¿Puedes encontrar…?", F("title", PT(20)), NAVY)
    y += PT(34) + PT(40)
    colw = (box[2] - box[0] - IN(0.8)) // 2
    for k, (en, es) in enumerate(SPOT):
        cx = box[0] + IN(0.4) + (k % 2) * colw
        cy = y + (k // 2) * PT(42)
        p.d.ellipse((cx, cy + 8, cx + PT(12), cy + 8 + PT(12)), outline=RED, width=5)
        p.text((cx + PT(20), cy), en, F("bold", PT(11)), NAVY)
        p.text((cx + PT(20), cy + PT(15)), es, F("italic", PT(10.5)), RED)

def page_raid():
    p = Page("L")
    y = p.y0 + IN(0.2)
    outlined(p.d, (p.cx, y), "How a Pony Raid works", F("title", PT(32)), RED)
    outlined(p.d, (p.cx, y + PT(44)), "Cómo funciona un raid", F("title", PT(26)), NAVY)
    y += PT(44) + PT(56)
    y += PT(10)
    for en_t, es_t, en, es in RAID:
        p.text((p.x0, y), en_t, F("title", PT(16)), RED)
        p.text((p.x0 + p.d.textlength(en_t, font=F("title", PT(16))) + PT(10), y + PT(3)),
               "· " + es_t, F("bolditalic", PT(13)), NAVY)
        y += PT(26)
        y = p.para(y, en, F("body", PT(12)), NAVY, lh=1.4)
        y = p.para(y, es, F("italic", PT(12)), RED, lh=1.4) + PT(16)
    assert y < p.y1, "raid page overflows"
    v = round_vignette(ART / "spread-13-hires.jpg", None, min(IN(2.0), p.y1 - y - 60), (0.24, 0.62), ring=NAVY)
    if v.height > IN(1.3):
        p.im = paste_rgba(p.im, v, (p.cx - v.width // 2, y + (p.y1 - y - v.height) // 2))
    return p

def page_about():
    p = Page("R")
    band = IN(3.6)
    p.im.paste(cover_fit(ART / "spread-11-hires.jpg", PW, band, (0.55, 0.62)), (0, PH - band))
    p.d = ImageDraw.Draw(p.im)
    y = p.y0 + IN(0.2)
    outlined(p.d, (p.cx, y), "About Manás", F("title", PT(34)), RED)
    outlined(p.d, (p.cx, y + PT(46)), "Sobre Manás", F("title", PT(26)), NAVY)
    y += PT(46) + PT(56)
    en = ["Manás de la Hoz sits in the Valle de Manás, a protected green valley in Liendo, Cantabria, a few minutes from the sea. Pale limestone cliffs rise above holm-oak woods, meadows full of daisies and dry-stone walls.",
          "The stud breeds grey Arabian horses for endurance riding. Every year about four foals are born there. Ponies, dogs, hens, sheep and one rabbit complete the family, and the cousins wear the red Manás polo with the horseshoe-and-cross on the chest."]
    es = ["Manás de la Hoz está en el Valle de Manás, un valle verde y protegido de Liendo, en Cantabria, a pocos minutos del mar. Los acantilados de caliza se alzan sobre encinares, prados llenos de margaritas y muros de piedra.",
          "La yeguada cría caballos árabes tordos para raids de resistencia. Cada año nacen allí unos cuatro potros. Ponis, perros, gallinas, ovejas y una conejita completan la familia, y los primos llevan el polo rojo de Manás con la herradura y la cruz en el pecho."]
    for a in en:
        y = p.para(y, a, F("body", PT(12)), NAVY, lh=1.5) + PT(8)
    y += PT(6)
    for a in es:
        y = p.para(y, a, F("italic", PT(12)), RED, lh=1.5) + PT(8)
    return p

def page_end():
    p = Page("L")
    y = p.y0 + IN(1.1)
    outlined(p.d, (p.cx, y), "The End", F("title", PT(66)), RED)
    outlined(p.d, (p.cx, y + PT(84)), "Fin", F("title", PT(54)), NAVY)
    v = round_vignette(ART / "spread-13-hires.jpg", None, IN(3.6), (0.75, 0.62), ring=RED, zoom=2.6)
    vy = y + PT(84) + PT(90)
    p.im = paste_rgba(p.im, v, (p.cx - v.width // 2, vy)); p.d = ImageDraw.Draw(p.im)
    yy = vy + v.height + PT(30)
    p.centred(yy, "To finish is to win!", F("bolditalic", PT(20)), NAVY)
    p.centred(yy + PT(32), "¡Acabar es ganar!", F("bolditalic", PT(20)), RED)
    p.centred(yy + PT(80), "See you at Christmas · ¡Hasta Navidad!", F("italic", PT(13)), NAVY)
    return p

# -------------------------------------------------------------------- the cover

def front_cover(w, h, bleed_right=True):
    """Front cover art + title. w,h include bleed on the outer edges."""
    im = cover_fit(ART / "cover-front.png", w, h, (0.5, 0.55))
    def ink(d):
        cx = (w - (B if bleed_right else 0)) // 2
        y = B + IN(0.55)
        maxw = IN(TRIM_W) - 2 * IN(0.55)
        f1 = fit("title", TITLE_EN, maxw, 66)
        f2 = fit("title", TITLE_ES, maxw * 0.82, 48)
        outlined(d, (cx, y), TITLE_EN, f1, RED, stroke=f1.size // 9)
        outlined(d, (cx, y + round(f1.size * 1.22)), TITLE_ES, f2, NAVY, stroke=f2.size // 9)
    im = glow(im, ink, spread=40, strength=0.55)
    d = ImageDraw.Draw(im)
    # bilingual ribbon at the foot of the cover
    cx = (w - (B if bleed_right else 0)) // 2
    rw, rh = IN(5.0), IN(0.62)
    ry = h - B - IN(0.55) - rh
    d.rounded_rectangle((cx - rw // 2, ry, cx + rw // 2, ry + rh), radius=rh // 2, fill=RED, outline=(255, 255, 255), width=8)
    d.text((cx, ry + rh // 2), "English · Español", font=F("title", PT(20)), fill=(255, 255, 255), anchor="mm")
    return im

def back_cover(w, h):
    im = cover_fit(ART / "cover-back.png", w, h, (0.5, 0.55))
    x0, x1 = B + MARGIN, w - MARGIN
    def ink(d):
        cx = (x0 + x1) // 2
        y = B + IN(0.75)
        outlined(d, (cx, y), "Can Elvis finish the race?", F("title", PT(26)), RED, stroke=9)
        outlined(d, (cx, y + PT(36)), "¿Podrá Elvis acabar la carrera?", F("title", PT(21)), NAVY, stroke=8)
        yy = y + PT(36) + PT(48)
        for s, f, c in ((BLURB_EN, F("body", PT(13.5)), NAVY), (BLURB_ES, F("italic", PT(13.5)), RED)):
            for row in wrap(s, f, x1 - x0):
                d.text((cx, yy), row, font=f, fill=c + (255,), anchor="ma"); yy += round(f.size * 1.5)
            yy += PT(14)
        d.text((cx, yy + PT(4)), "At Manás, everyone helps. · En Manás, todos ayudan.",
               font=F("bolditalic", PT(13)), fill=NAVY + (255,), anchor="ma")
    im = glow(im, ink, spread=26, strength=0.92)
    d = ImageDraw.Draw(im)
    # space for the ISBN barcode (printers put it bottom right: 2 x 1.2 in, white)
    bw, bh = IN(2.0), IN(1.2)
    bx, by = w - MARGIN - bw, h - B - IN(0.4) - bh
    d.rectangle((bx, by, bx + bw, by + bh), fill=(255, 255, 255))
    d.text((x0, h - B - IN(0.4) - PT(12)), "Ages 3–7 · De 3 a 7 años", font=F("bold", PT(11)), fill=(255, 255, 255),
           anchor="ls", stroke_width=4, stroke_fill=NAVY)
    return im

def cover_wrap():
    spine = IN(SPINE)
    w = IN(BLEED) + IN(TRIM_W) + spine + IN(TRIM_W) + IN(BLEED)
    back = back_cover(IN(TRIM_W + BLEED), PH)
    front = front_cover(IN(TRIM_W + BLEED), PH)
    wrap_im = Image.new("RGB", (w, PH), RED)
    wrap_im.paste(back, (0, 0))
    wrap_im.paste(front, (back.width + spine, 0))
    return wrap_im, back, front, spine

# ------------------------------------------------------------------------ build

def save_pdf(path, images, size_in):
    c = pdfcanvas.Canvas(str(path), pagesize=(size_in[0] * 72, size_in[1] * 72))
    c.setTitle(f"{TITLE_EN} · {TITLE_ES}"); c.setAuthor("Manás de la Hoz")
    for im in images:
        ir = ImageReader(im)
        if isinstance(im, tuple):
            pass
        c.drawImage(ir, 0, 0, width=size_in[0] * 72, height=size_in[1] * 72)
        c.showPage()
    c.save()

def to_jpeg_reader(im):
    import io
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=92, subsampling=0, dpi=(DPI, DPI)); buf.seek(0)
    return buf

def main():
    pages = [page_half_title(), page_copyright(), page_title(),
             page_foreword("L", "Before we begin", "A note for grown-ups", FOREWORD_EN, NAVY, False),
             page_foreword("R", "Antes de empezar", "Una nota para los mayores", FOREWORD_ES, RED, True)]
    for n in range(1, 15):
        pages += spread_pages(n)
        print("spread", n, flush=True)
    pages += [page_meet()] + cast_pages() + [page_raid(), page_about(), page_end()]
    assert len(pages) == PAGES, len(pages)
    for i, p in enumerate(pages, 1):
        assert p.side == ("R" if i % 2 else "L"), (i, p.side)

    size = ((TRIM_W + BLEED), (TRIM_H + 2 * BLEED))
    save_pdf(OUT / "Summer-at-Manas-interior.pdf", [to_jpeg_reader(p.im) for p in pages], size)

    wrap_im, back, front, spine = cover_wrap()
    save_pdf(OUT / "Summer-at-Manas-cover-wrap.pdf", [to_jpeg_reader(wrap_im)],
             (wrap_im.width / DPI, wrap_im.height / DPI))

    # reading copy: trimmed pages (no bleed), covers first and last
    def trim(im, side):
        x = B if side == "L" else 0
        return im.crop((x, B, x + IN(TRIM_W), B + IN(TRIM_H)))
    reading = [trim(front, "R")] + [trim(p.im, p.side) for p in pages] + [trim(back, "L")]
    reading = [r.resize((r.width // 2, r.height // 2), Image.LANCZOS) for r in reading]  # 150 dpi for screens
    save_pdf(OUT / "Summer-at-Manas-reading-copy.pdf",
             [to_jpeg_reader(r) for r in reading], (TRIM_W, TRIM_H))

    # contact sheet for checking
    th = [r.resize((300, 375)) for r in reading]
    cols = 8
    sheet = Image.new("RGB", (cols * 310 + 10, ((len(th) + cols - 1) // cols) * 385 + 10), (60, 60, 60))
    for i, t in enumerate(th):
        sheet.paste(t, (10 + (i % cols) * 310, 10 + (i // cols) * 385))
    sheet.save(OUT / "contact-sheet.jpg", quality=85)
    print("spine", SPINE, "in; wrap", wrap_im.size, "px")

if __name__ == "__main__":
    main()
