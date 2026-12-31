# Summer at Manás · Verano en Manás — print edition

Rebuild everything with `python3 make_print_book.py` (about 8 minutes). The files land in `out/`.

| File | What it's for |
|---|---|
| `out/Summer-at-Manas-interior.pdf` | Upload to the printer as the **interior**: 44 pages, 8.125 × 10.25 in each (8 × 10 in trim plus bleed), 300 dpi |
| `out/Summer-at-Manas-cover-wrap.pdf` | Upload to the printer as the **cover**: back + 0.103 in spine + front, 16.357 × 10.25 in |
| `out/Summer-at-Manas-reading-copy.pdf` | For reading on screen and sharing: covers and pages in order, trimmed, 150 dpi |

## Specs
- Trim **8 × 10 in** portrait (a standard KDP and IngramSpark picture-book size), **full bleed 0.125 in**, **300 dpi**, RGB.
- Body text sits 0.6 in inside the trim and 0.6 in from the gutter. Sound effects stay 0.5 in inside the trim and never cross the gutter.
- The spine width is set for **44 pages on premium colour paper** (0.002347 in per page). If you print on different paper, change `SPINE` in `make_print_book.py` and rebuild. Under 79 pages there is no spine text, so the spine is plain Manás red.
- The art is AI illustration, upscaled 4× (Topaz) to about 315 dpi at print size.

## Still to fill in before printing
- **Author line**: the copyright page says "© 2027 the authors". Put in real names, and add them to the cover if you want.
- **ISBN**: the white box on the back is the space for the barcode. KDP and IngramSpark can add it for you.
- **AI disclosure**: KDP asks at upload whether the content is AI-generated. The illustrations are.

## Page plan
1 half title · 2 copyright & dedication · 3 title · 4–5 foreword (EN / ES) · 6–33 the 14 spreads ·
34 Meet the family · 35–41 characters (3 per page, plus "Can you find…?") · 42 How a Pony Raid works ·
43 About Manás · 44 The End
