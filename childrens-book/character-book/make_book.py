"""Build the Summer at Manás character book PDF from the character sheets."""
import os
from reportlab.lib.pagesizes import landscape, A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor

D = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("Sans", D + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("SansB", D + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Serif", D + "DejaVuSerif.ttf"))
pdfmetrics.registerFont(TTFont("SerifB", D + "DejaVuSerif-Bold.ttf"))

HERE = os.path.dirname(os.path.abspath(__file__))
SHEETS = os.path.join(HERE, "..", "character-sheets")
DRAFT = os.path.join(HERE, "..", "draft-pages")
RED, NAVY, CREAM, SAGE, INK = (HexColor(c) for c in ("#C41E28", "#1F2A44", "#FBF7EE", "#8FA393", "#2B2B2B"))
W, H = landscape(A4)
M = 34

# (section, file, name, role, look, appears, placeholder)
CAST = [
 ("The cousins", "01-eldest-cousin.png", "Margarita", "The eldest cousin, about 11. The responsible helper and the one who knows how everything works.",
  ["Long straight light-brown hair pulled back in a low ponytail, sun-tanned, calm knowing smile", "Silver horseshoe necklace, bracelets and a watch", "Red Manás polo, grey jodhpurs, tall brown leather boots, black helmet"],
  "Every spread. She rides the first loop of the Pony Raid on Elvis.", False),
 ("The cousins", "02-brave-cousin.png", "Jimena", "About 9. Brave, always first to the pony field, the biggest grin at Manás.",
  ["Light-brown hair pulled back with wispy strands, round rosy cheeks", "Red Manás polo, grey jodhpurs, green friendship bracelet", "Black wellies, black helmet"],
  "Learns to trot on the lunge (\u201cHeels down! Smile!\u201d), pony games.", False),
 ("The cousins", "03-boy-cousin.png", "Juan", "Age 5. Gentle, loves kissing the ponies on the nose.",
  ["Short messy dark-brown hair", "Red Manás polo, beige jodhpurs, red wellies", "Outdoors: dark grey padded gilet, black velvet helmet"],
  "Kisses Elvis to cheer Carla up; the pony bath.", False),
 ("The cousins", "04-littlest-cousin.png", "Carla", "About 5. The littlest, who wants to do everything \u201cby myself\u201d.",
  ["Straight, wispy dark-blonde hair in a little ponytail, freckles, serious then a big smile", "Red long-sleeved Manás polo, beige jodhpurs, pink spotty wellies", "Winter: navy starry puffer and black velvet riding hat"],
  "Her story: \u201ctoo little\u201d to ride, then rides Sandy in the basket saddle at the end.", False),
 ("The grown-ups", "05-tia-elsa.png", "Tía Elsa", "Runs Manás de la Hoz and teaches the cousins to ride. Mum of Nico, Bea and Felipe. Kind, energetic, a little bossy, laughs a lot.",
  ["Smooth, softly wavy dark-brown shoulder-length hair with silver strands", "Red sunglasses pushed up on her head", "Red zip jacket with the emblem, navy top, jeans, brown ankle boots",
   "Belt buckle: the Manás de la Hoz Ω-cross logo", "Navy helmet when riding"],
  "Every spread. Gives the lessons, introduces the ponies, runs the Pony Raid.", False),
 ("The grown-ups", "14-dahlia.png", "Dahlia", "The owner of the ponies, about 30. Cool, relaxed and funny; the ponies adore her.",
  ["Long, dark chocolate-brown hair worn down and loose", "Thin gold necklace with a little outline of Lebanon", "Fitted cream knit sweater, blue jeans with a brown belt, dark green wellies"],
  "Pony bath day: she showers Elvis with the hosepipe. Brings the ponies in from the field.", False),
 ("The grown-ups", "12-tio-jorge.png", "Tío Jorge", "Tía Elsa's husband, and Nico, Bea and Felipe's dad. Runs the business side; always around and always helps.",
  ["Short dark hair with a little grey at the temples, round friendly face, huge laughing smile", "Blue-and-white striped shirt, beige chinos, cream Panama hat with a brown band", "Usually holding a phone or a clipboard"],
  "Feed buckets on morning jobs, fixes the feed-bowl \u201cuh-oh\u201d, holds the stopwatch at the vet gate.", False),
 ("The grown-ups", "13-gus.png", "Gus", "The cousins' grandmother, Tío Jorge's older sister. Brings them to ride, watches every lesson, cheers loudest.",
  ["Shoulder-length soft wavy dark-blonde hair, sun-tanned, smile lines", "Straw sun hat with a red ribbon; white flower earrings, chunky yellow bead necklace", "Sage-and-white striped shirt-dress with an orange belt, grey ballet flats",
   "Folding chair, picnic basket, phone for photos"],
  "Arrival, lessons, pony games, the Pony Raid, and Carla's big ride.", False),
 ("The grown-ups", "10-fin.png", "Fin", "The ranch hand. Drives the tractor, mends fences, fixes anything.",
  ["Texan look: tan cowboy hat, stubble", "Red-checked flannel shirt, rolled sleeves", "Faded jeans, big belt buckle, brown cowboy boots, gloves in his back pocket"],
  "Hay on the tractor, waving from a fence on the hack, the hosepipe \u201caccident\u201d.", False),
 ("The grown-ups", "11-dani.png", "Dani", "Mid-20s. The Manás de la Hoz endurance team rider, who competes internationally on the big Arabians. The cousins' hero.",
  ["Short dark hair faded at the sides, light stubble", "Red Manás puffer jacket, black athletic trousers, trail shoes", "Racing: black helmet, green race bib; horse in red bridle and leg wraps"],
  "Gallops past on the hack, explains vet gates and heads the crew at the Pony Raid.", False),
 ("Nico, Bea & Felipe", "16-nico.png", "Nico", "Early 30s. The eldest son of Tía Elsa and Tío Jorge. Fun and a bit cheeky; the cousins' favourite grown-up to play with.",
  ["Short, neat dark-brown hair with a side part; clean-shaven", "Blue-grey eyes, strong eyebrows, broad confident grin", "Light-blue button-down shirt under a green quilted vest, relaxed straight-leg jeans, brown boots"],
  "Piggyback rides, leaning on the fence cheering, helping lead Elvis.", False),
 ("Nico, Bea & Felipe", "17-felipe.png", "Felipe", "Nico's younger brother, son of Tía Elsa and Tío Jorge. A forward deployed engineer who takes care of everything tech at Manás.",
  ["Slim and lean; long, messy dark-brown wavy hair to his chin; thick full beard", "Heavy eyebrows, hazel-green eyes, calm sleepy deadpan look", "Oversized black hoodie over a grey tee, light-blue jeans, white sneakers; no necklace"],
  "Flies the drone for the race-day photos, times the loops, fixes the stable Wi-Fi and cameras, laptop on a hay bale.", False),
 ("Nico, Bea & Felipe", "18-bea.png", "Bea", "Nico and Felipe's sister (the middle one), daughter of Tía Elsa and Tío Jorge. Loves riding, is super organized, and helps Tío Jorge with the finances and management.",
  ["Long light-brown hair with a soft wave, strong dark eyebrows, light freckles", "White Manás polo, navy gilet, beige jodhpurs, tall brown boots, navy helmet", "Clipboard, checklist and a pen behind her ear"],
  "Rides a grey Arabian; runs the race-day checklist with Tío Jorge.", False),
 ("Nico, Bea & Felipe", "19-charles.png", "Charles", "Bea's husband. A laid-back French surfer, a little nervous around ponies.",
  ["Tall and lanky; loose, soft dark waves swept back; round tortoiseshell glasses always on", "Navy-and-white Breton stripe tee or dusty-pink tee, open navy shirt, beige shorts", "Black wetsuit and a white surfboard"],
  "Arrives with his surfboard on the roof; Elvis sniffs the surfboard.", False),
 ("The ponies & horses", "06-hero-black-pony.png", "Elvis", "The hero pony. Cheeky and greedy, but gentle.",
  ["Small, round, chubby black pony with a shaggy mane", "Long forelock over his eyes", "White socks and feathers on the hind legs only", "Blue head-collar, red lead rope; red quilted saddle pad"],
  "Every spread. The cousins get him ready for the August Manás Pony Raid.", False),
 ("The ponies & horses", "07-dun-pony.png", "Sandy", "The kind, patient dun pony who carries the littlest riders.",
  ["Golden-tan body; black mane, tail and lower legs", "Long dark forelock, soft pale muzzle", "Spanish basket saddle with sheepskin and leather bag, or black saddle on a red pad"],
  "Carries Carla in the basket saddle in the finale.", False),
 ("The ponies & horses", "09-white-pony-arabians.png", "Nube & the Arabians", "Nube is the fluffy white winter pony. The Arabians are the stud's horses.",
  ["Nube: cream Shetland, huge pale mane, red tasselled mosquero collar", "Dappled grey Arabian mare with a red bridle", "Chestnut Arabian with a white blaze; bay foal"],
  "Arabians over the gate, on the hill and in the herd; Nube waits at Christmas.", True),
 ("The ponies & horses", "20-ceni-peter-pan.png", "Ceni & Peter Pan", "The old ponies. Nico rode them as a boy; now they are retired and just graze, doze and chill in the fields.",
  ["Ceni (from Cenicienta): small and round like Elvis, gold coat, long flaxen mane over one eye, white blaze", "Peter Pan: bigger, like Sandy; mouse-grey coat, shaggy grey-black mane, a little white around the eyes", "Never ridden in the story: always grazing in the background"],
  "Background cameos in the fields on the arrival, the hack and the goodbye pages; Carla gives them a carrot.", False),
 ("The dogs & the farm", "08-zippy-zape-chippy.png", "Zipi, Zape & Chippy", "Two border collies and a wire-haired dachshund. Find both collies on every page!",
  ["Zipi: mostly black face, both ears up, red collar", "Zape: wide white blaze, one floppy ear, blue collar (the cone thief)", "Chippy: scruffy sandy-grey wire-haired dachshund girl, bushy brows, pink collar",
   "Plus the hens and the cow"],
  "Race the car on arrival; Zape steals a cone at the pony games.", False),
 ("The dogs & the farm", "15-canela-trote-galope.png", "Canela, Trote & Galope", "A little rabbit, and two sheep who live with the horses and are quite sure they ARE horses.",
  ["Canela: small fluffy cinnamon-brown bunny, one ear up and one floppy, white tail", "Trote: big round sheep with a curly woolly fringe", "Galope: smaller, skinnier sheep with a red head-collar; loves wearing a tiny navy rug",
   "Both: cream wool, black faces and legs"],
  "Trote and Galope trot behind the Arabians, eat from the hay nets and try to neigh. Canela hides somewhere in the stables.", False),
]

def bg(c, color=CREAM):
    c.setFillColor(color); c.rect(0, 0, W, H, stroke=0, fill=1)

def footer(c, n):
    c.setFont("Sans", 8); c.setFillColor(SAGE)
    c.drawString(M, 16, "Summer at Manás \u00b7 Character book v0.8 \u00b7 draft")
    c.drawRightString(W - M, 16, str(n))

def img_fit(c, path, x, y, w, h):
    from PIL import Image as _I; import io
    im = _I.open(path).convert("RGB"); buf = io.BytesIO(); im.save(buf, "JPEG", quality=88); buf.seek(0)
    ir = ImageReader(buf); iw, ih = ir.getSize(); s = min(w / iw, h / ih)
    dw, dh = iw * s, ih * s; dx, dy = x + (w - dw) / 2, y + (h - dh) / 2
    c.drawImage(ir, dx, dy, dw, dh); return dx, dy, dw, dh

def wrap(c, text, font, size, maxw):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if c.stringWidth(t, font, size) <= maxw: cur = t
        else: lines.append(cur); cur = wd
    if cur: lines.append(cur)
    return lines

def para(c, text, x, y, maxw, font="Sans", size=10.5, lead=14, color=INK):
    c.setFont(font, size); c.setFillColor(color)
    for ln in wrap(c, text, font, size, maxw):
        c.drawString(x, y, ln); y -= lead
    return y

c = canvas.Canvas(os.path.join(HERE, "Summer-at-Manas-Character-Book.pdf"), pagesize=(W, H))
c.setTitle("Summer at Manás – Character Book"); page = 1

# Cover
bg(c)
img_fit(c, os.path.join(DRAFT, "00-cover.png"), W / 2 + 25, 40, W / 2 - 55, H - 80)
c.setFillColor(RED); c.setFont("SerifB", 36); c.drawString(M + 10, H - 150, "Summer at Manás")
c.setFillColor(NAVY); c.setFont("Serif", 24); c.drawString(M + 10, H - 190, "Character Book")
para(c, "The cast of the picture book: the cousins, the grown-ups, the ponies, the horses and the dogs of Manás de la Hoz. Use these sheets so everyone looks the same on every page.",
     M + 10, H - 240, W / 2 - 80, size=12, lead=17)
c.setFont("Sans", 10); c.setFillColor(SAGE); c.drawString(M + 10, 70, "Valle de Manás, Liendo, Cantabria")
c.drawString(M + 10, 55, "Version 0.8 \u00b7 draft \u00b7 Nube's name is a placeholder")
c.showPage(); page += 1

# Cast at a glance
bg(c)
c.setFillColor(RED); c.setFont("SerifB", 26); c.drawString(M, H - 55, "The cast at a glance")
x0, y0, dw, dh = img_fit(c, os.path.join(SHEETS, "00-lineup.png"), M, H - 330, W - 2 * M, 260)
c.setFont("Sans", 9); c.setFillColor(INK)
c.drawCentredString(W / 2, H - 345, "The whole cast, to scale")
cols = [("Cousins & family", ["Margarita", "Jimena", "Juan", "Carla", "Nico", "Felipe", "Bea & Charles"]),
        ("The grown-ups", ["Tía Elsa", "Tío Jorge", "Gus (Grandma)", "Dahlia (pony owner)", "Fin (ranch hand)", "Dani (endurance rider)"]),
        ("Ponies & horses", ["Elvis (hero pony)", "Sandy (dun pony)", "Nube (winter pony)*", "Ceni & Peter Pan (old ponies)", "The Arabians"]),
        ("Dogs & farm", ["Zipi (collie)", "Zape (collie)", "Chippy (dachshund)", "Canela (rabbit)", "Trote & Galope (sheep)", "Hens & the cow"])]
cw = (W - 2 * M) / 4
for i, (h, items) in enumerate(cols):
    x = M + i * cw; y = H - 385
    c.setFillColor(NAVY); c.setFont("SansB", 13); c.drawString(x, y, h); y -= 20
    c.setFont("Sans", 11); c.setFillColor(INK)
    for it in items: c.drawString(x, y, "\u2022 " + it); y -= 16
c.setFont("Sans", 9); c.setFillColor(SAGE); c.drawString(M, 40, "* placeholder name, to be confirmed · ages are approximate")
footer(c, page); c.showPage(); page += 1

# Style & world page
bg(c)
c.setFillColor(RED); c.setFont("SerifB", 26); c.drawString(M, H - 55, "The look of Manás")
img_fit(c, os.path.join(DRAFT, "12-open-day.png"), W / 2, 50, W / 2 - M, H - 130)
y = H - 95
for head, body in [
    ("Style", "Chunky, cute cartoon: big heads and eyes, soft rounded shapes, warm sunny colours, clean outlines."),
    ("The emblem", "An omega-shaped horseshoe (\u03a9) with a small cross on top, in Manás red. It goes on polos, jackets, rugs, tents and Tía Elsa's belt buckle."),
    ("Team colours", "Manás red, with navy rugs trimmed in red. The cousins always ride in red polos and beige jodhpurs."),
    ("The place", "White stables with terracotta roofs and sage grey-green chevron doors with glass panes. Stone walls with ivy, post-and-rail fences, oak lanes, green hills and the cliffs above the valley."),
    ("Rules for every page", "Find both collies on every spread. Each cousin keeps their boots: Margarita brown tall boots, Jimena black wellies, Juan red wellies, Carla pink spotty wellies. Elvis's white socks are on his back legs only. Tía Elsa always has her red sunglasses.")]:
    c.setFillColor(NAVY); c.setFont("SansB", 13); c.drawString(M, y, head); y -= 17
    y = para(c, body, M, y, W / 2 - M - 20, size=11, lead=15) - 12
footer(c, page); c.showPage(); page += 1

# Character pages
section = None
for sec, f, name, role, look, appears, ph in CAST:
    if sec != section:
        section = sec
        bg(c, NAVY); c.setFillColor(CREAM); c.setFont("SerifB", 40); c.drawCentredString(W / 2, H / 2, sec)
        footer(c, page); c.showPage(); page += 1
    bg(c)
    c.setFillColor(RED); c.rect(0, H - 70, W, 70, stroke=0, fill=1)
    c.setFillColor(CREAM); c.setFont("SerifB", 30); c.drawString(M, H - 48, name)
    if ph:
        c.setFont("Sans", 10); c.drawRightString(W - M, H - 44, "placeholder name \u2013 to be confirmed")
    sw = W * 0.66
    img_fit(c, os.path.join(SHEETS, f), M - 10, 40, sw, H - 125)
    x = M + sw + 5; tw = W - x - M; y = H - 100
    y = para(c, role, x, y, tw, font="Serif", size=12, lead=16, color=NAVY) - 10
    c.setFillColor(RED); c.setFont("SansB", 11); c.drawString(x, y, "LOOK"); y -= 15
    for l in look:
        lines = wrap(c, l, "Sans", 10, tw - 10); c.setFont("Sans", 10); c.setFillColor(INK)
        c.drawString(x, y, "\u2022"); 
        for ln in lines: c.drawString(x + 10, y, ln); y -= 13
        y -= 3
    y -= 8
    c.setFillColor(RED); c.setFont("SansB", 11); c.drawString(x, y, "IN THE STORY"); y -= 15
    para(c, appears, x, y, tw, size=10, lead=13)
    footer(c, page); c.showPage(); page += 1

c.save(); print("pages:", page - 1)
