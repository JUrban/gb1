"""Inventory of the Gabelsberger book collection (gbres1): per PDF, pages, size of the embedded text
layer per page, and a first guess which pages are shorthand plates (little or no recognised text).

    python -I src/gb_inventory.py            -> data/gb/inventory.json, table on stdout
"""
import glob, json, os, re, sys
import fitz

ROOT = "/project"
out = {}
for f in sorted(glob.glob(f"{ROOT}/data/gb/pdf/*/*.pdf")):
    d = fitz.open(f)
    pages = []
    for p in d:
        t = p.get_text("text")
        words = re.findall(r"[A-Za-zÄÖÜäöüß]{2,}", t)
        ims = p.get_images(full=True)
        pages.append(dict(chars=len(t.strip()), words=len(words), w=round(p.rect.width), h=round(p.rect.height),
                          img=(ims[0][2], ims[0][3]) if ims else None))
    name = os.path.basename(f)[:-4]
    out[name] = dict(group=os.path.basename(os.path.dirname(f)).replace("Gabelsberger-", ""), n=len(pages), pages=pages)
    low = sum(1 for p in pages if p["words"] < 15)
    med = sorted(p["words"] for p in pages)[len(pages) // 2]
    im = next((p["img"] for p in pages[len(pages) // 2:] if p["img"]), None)
    print(f"{name[:58]:58s} {len(pages):4d} pages  few-word pages {low:4d}  median words {med:4d}  image {im}")
json.dump(out, open(f"{ROOT}/data/gb/inventory.json", "w"))
