"""H19: sheets that show ONE outline cut out of its row (no sentence, no neighbours' text) and gallery outlines of the two
candidate words.  The place is found by forced alignment of the row's text with each candidate (the recogniser is used to
find the place, not to choose).  Same places, same A/B sides and same ids as the earlier key.
usage: outline_sheets.py 2930|1927|run KEY.json OUT [--margin 16] [--parts] [--masked]\n(run: a key written by scripts/two_readings.py, whose items name their own run folder; labelled outlines from the 1929/30 gallery)
--masked: a sheet without any word (26 Dec 2026, for places whose candidate words must not be shown): the outline and, for
A and for B, unlabelled outlines of the candidate word itself from other pages (none where the writer has it nowhere
else; no outlines of merely similar words); items.tsv then holds the numbers only.
Research script as run on 25 Dec 2026 (notebook H19).  The fold galleries (S/h2/gal_fK) and the keys are local
scratch files; the sheets it wrote are in annotations/outline_judge/."""
import json, os, re, sys, collections
sys.path[:0] = ["/project/scripts", "/project/src", "/project/src/htr"]
import numpy as np, torch
torch.set_num_threads(4)
from PIL import Image, ImageDraw, ImageFont, ImageOps
from autoalign import line_logprobs, load_model
from htr.forced import word_spans
S = "/tmp/claude-1001/s/330651796628/scratchpad"
PARTS = "--parts" in sys.argv; MASKED = "--masked" in sys.argv; FILES = {}; SHOWN = {}
mode, keyfile, out = sys.argv[1:4]; MARGIN = int(sys.argv[sys.argv.index("--margin") + 1]) if "--margin" in sys.argv else 16
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"; font = lambda n: ImageFont.truetype(FONT, n)
core = lambda t: re.sub(r"[^a-zäöü]", "", t.lower())
K = json.load(open(keyfile, encoding="utf-8")); GIX = {}; MODELS = {}

def gallery(it):
    d = f"{S}/h2/gal_f{it['fold']}" if mode == "2930" else "/project/data/ms1927/gallery"
    if d not in GIX: GIX[d] = json.load(open(f"{d}/index.json", encoding="utf-8"))
    return d, GIX[d]

def exemplars(it, w, n=3):
    d, G = gallery(it); w = core(w)
    if G.get(w): return d, [(w, f) for f in G[w][:n]], "same word"
    bp = [g for g in sorted(G, key=lambda g: -len(os.path.commonprefix([g, w])))[:40] if len(os.path.commonprefix([g, w])) >= 4][:2]
    bs = [g for g in sorted(G, key=lambda g: -len(os.path.commonprefix([g[::-1], w[::-1]])))[:40] if len(os.path.commonprefix([g[::-1], w[::-1]])) >= 3 and g not in bp][:2]
    return d, [(g, G[g][0]) for g in bp + bs if G[g]], "words that begin or end alike"

def row_image(it):
    if it.get("run_dir"): return f"{it['run_dir']}/lines/{it['addr'][0]}/l{it['addr'][1]:02d}.png"      # a key of scripts/two_readings.py: any run of pipeline.py
    if mode == "2930": return f"/project/data/lines/p{it['page']:03d}/l{it['row']:02d}.png"
    return f"/project/data/ms1927/{it['run']}/lines/{it['addr'][0]}/l{it['addr'][1]:02d}.png"

def model_of(it):
    p = f"/project/models/cv/a1_f{it['fold']}/last.pt" if mode == "2930" else "/project/models/f2_joint_a1c_p1r6z_s1/last.pt"
    if p not in MODELS:
        m = load_model(p); MODELS[p] = m[0] if isinstance(m, tuple) else m
    return MODELS[p]

def place(it, lp, width):
    """x-range of the outline at ____: union of the spans the two candidates get in a forced alignment of the row"""
    toks = it["sent"].split(); j = toks.index("____"); xs = []
    for w in ([it["place_word"]] if it.get("place_word") else it["cand"].values()):   # place_word: the outline shown is another word's (a planted "neither")
        sp, _ = word_spans(lp, it["sent"].replace("____", w))
        if sp is None or len(sp) != len(toks): continue
        pxf = width / max(1, lp.shape[0]); xs.append((sp[j]["f0"] * pxf, sp[j]["f1"] * pxf))
    if not xs: return None
    return max(0, int(min(a for a, _ in xs)) - MARGIN), min(width, int(max(b for _, b in xs)) + MARGIN)

def compose(it, crop, out_png):
    W = 1100; f1, f2 = font(22), font(18); big = ImageOps.autocontrast(ImageOps.invert(crop).resize((crop.width * 3, crop.height * 3), Image.LANCZOS), cutoff=1)
    blocks = []
    for lab in ("A", "B"):
        d, ex, how = exemplars(it, it["cand"][lab]); ims = []
        if MASKED and how != "same word": ex = []
        for g, f in ex:
            e = ImageOps.invert(Image.open(f"{d}/{f}").convert("L")); ims.append((g, e.resize((max(1, int(e.width * 2.2)), max(1, int(e.height * 2.2))), Image.LANCZOS)))
        blocks.append((lab, it["cand"][lab], how, ims, [f for _, f in ex]))
    H = 40 + big.height + 30 + sum(34 + max([e.height for _, e in ims] + [10]) + 28 for _, _, _, ims, _ in blocks) + 20
    can = Image.new("L", (max(W, big.width + 60), H), 255); d = ImageDraw.Draw(can); y = 6
    d.text((6, y), "THE OUTLINE (cut out of its row; strokes at the edges may belong to neighbours):", fill=0, font=f1); y += 34
    can.paste(big, (30, y)); d.rectangle((26, y - 3, 30 + big.width + 3, y + big.height + 2), outline=0, width=2); y += big.height + 30
    split = y - 12
    for lab, word, how, ims, files in blocks:
        if MASKED: d.text((6, y), f"{lab}:   outlines of one word, by this hand, from other pages:" if ims else f"{lab}:   (no example)", fill=0, font=f1)
        else: d.text((6, y), f"{lab}: \"{word}\"   outlines of this hand from other pages ({how}):" if ims else f"{lab}: \"{word}\"   (no labelled outline of this word or of words like it)", fill=0, font=f1)
        y += 34; x = 20; h = max([e.height for _, e in ims] + [10]); shown = 0
        for g, e in ims:
            if x + e.width > can.width - 10: break
            can.paste(e, (x, y)); x += (e.width if MASKED else max(e.width, 12 * len(g))) + 40; shown += 1
            if not MASKED: d.text((x - (max(e.width, 12 * len(g)) + 40), y + e.height + 2), g, fill=0, font=f2)
        SHOWN.setdefault(it["id"], {})[lab] = shown; FILES.setdefault(it["id"], []).extend(files[:shown])    # what is on the sheet, not what was found (an outline that would cross the right edge is left off)
        y += h + 28
    can.save(out_png)
    if PARTS:                                            # the same sheet in two pieces: the outline alone, the labelled outlines alone
        for name, box in (("target", (0, 0, can.width, split)), ("gallery", (0, split, can.width, can.height))):
            q = out_png.replace("/items/", f"/{name}/"); os.makedirs(os.path.dirname(q), exist_ok=True); can.crop(box).save(q)

if os.path.exists(out): sys.exit(f"{out} exists: this script writes into a new folder and removes nothing")
T = collections.Counter(); widths = []
for it in K:
    j, n = it["id"].split("-"); jd = f"{out}/judge_{j}"; os.makedirs(f"{jd}/items", exist_ok=True)
    p = row_image(it)
    if not os.path.exists(p): T["no row image"] += 1; continue
    im = Image.open(p).convert("L"); lp = line_logprobs(model_of(it), [p])[0].float().cpu().numpy()
    xr = place(it, lp, im.width)
    if xr is None: T["place not found"] += 1; continue
    widths.append(xr[1] - xr[0]); compose(it, im.crop((xr[0], 0, xr[1], im.height)), f"{jd}/items/{n}.png"); T["sheets"] += 1
    with open(f"{jd}/items.tsv", "a", encoding="utf-8") as f:
        f.write(f"{n}\n" if MASKED else f"{n}\t{it['cand']['A']}\t{it['cand']['B']}\n")
json.dump(FILES, open(f"{out}/gallery_files.json", "w"), indent=0); json.dump(SHOWN, open(f"{out}/examples_shown.json", "w"), indent=0)
print(dict(T), "| width of the cut, px: median", sorted(widths)[len(widths) // 2] if widths else None, "min", min(widths) if widths else None, "max", max(widths) if widths else None)
