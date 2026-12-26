"""Put a piece of a row beside cuttings of candidate words.

    python -I -B tools/compare.py OUT.png IMAGE X0 X1 word [word ...]

IMAGE is an image of your folder (a row, a sheet); X0 and X1 are fractions of its width (0 0.5 = the left half).
OUT.png gets the piece, enlarged, and under it for every word all cuttings the folder has of it (`gallery`, and
`gallery2` if there is one; a `*` marks cuttings from the other manuscript).  A word without cuttings is listed so.
"""
import json, os, re, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out, image, x0, x1, words = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5:]
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
core = lambda w: re.sub(r"[^a-zäöüß]", "", w.lower())
im = Image.open(image).convert("L"); piece = im.crop((int(x0 * im.width), 0, int(x1 * im.width), im.height))
s = min(3.0, 1500 / piece.width); piece = piece.resize((round(piece.width * s), round(piece.height * s)), Image.LANCZOS)
rows = []
for w in words:
    cuts = []
    for g, star in (("gallery", ""), ("gallery2", "*")):
        ix = f"{HERE}/{g}/index.json"
        if os.path.exists(ix):
            for f in json.load(open(ix, encoding="utf-8")).get(core(w), [])[:6]:
                c = Image.open(f"{HERE}/{g}/{f}").convert("L")
                if sum(c.resize((8, 8)).getdata()) / 64 < 110:
                    c = ImageOps.invert(c)
                cuts.append(c.resize((max(1, round(c.width * 110 / c.height)), 110), Image.LANCZOS))
    rows.append((w + ("" if cuts else "  (no cutting)"), cuts[:8]))
W = max([piece.width] + [220 + sum(c.width + 12 for c in cs) for _, cs in rows]); H = piece.height + 20 + 122 * len(rows)
sheet = Image.new("L", (W, H), 255); sheet.paste(piece, (0, 0)); d = ImageDraw.Draw(sheet); y = piece.height + 20
for label, cs in rows:
    d.text((4, y + 40), label, fill=0, font=font); x = 220
    for c in cs:
        sheet.paste(c, (x, y)); x += c.width + 12
    y += 122
sheet.save(out); print(out, sheet.size)
