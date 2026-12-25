#!/usr/bin/env python
"""The row boxes of the 1929/30 pages as the edition numbers them, kept in the repository.

Page and row numbers ("41.03") are the identifiers of every reading, alignment and doubt.  They come from the row
segmentation, and that can give other rows on another installation (the reviewer found pages 24, 36 and 44 with
one row more or fewer under another OpenCV build).  This file pins the canonical rows.

    scripts/row_boxes.py write            data/lines -> annotations/row_boxes.json
    scripts/row_boxes.py check [DIR]      compare a lines folder (default data/lines) with the pinned boxes;
                                          prints every page that differs, exit status 1 if any does"""
import glob, json, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PIN = f"{ROOT}/annotations/row_boxes.json"


def read(folder):
    out = {}
    for f in sorted(glob.glob(f"{folder}/p[0-9][0-9][0-9].json")):
        j = json.load(open(f))
        out[f"{int(j['page']):03d}"] = dict(size=list(j["size"]), rows=[[int(v) for v in l["bbox"]] for l in sorted(j["lines"], key=lambda l: l["line"])])
    return out


def differences(folder=f"{ROOT}/data/lines"):
    """[(page, what)] for every pinned page whose rows in the folder are not the pinned ones."""
    pin, got, out = json.load(open(PIN))["pages"], read(folder), []
    for p in sorted(pin):
        if p not in got:
            out.append((p, "page missing")); continue
        a, b = pin[p]["rows"], got[p]["rows"]
        if len(a) != len(b):
            out.append((p, f"{len(b)} rows, pinned {len(a)}"))
        elif a != b:
            k = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
            out.append((p, f"{len(k)} of {len(a)} boxes differ, first at row {k[0]}: {b[k[0]]}, pinned {a[k[0]]}"))
        elif pin[p]["size"] != got[p]["size"]:
            out.append((p, f"page image {got[p]['size']}, pinned {pin[p]['size']}"))
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "write":
        import cv2, numpy
        pages = read(f"{ROOT}/data/lines")
        with open(PIN, "w") as f:
            f.write('{"made_with": ' + json.dumps(dict(opencv=cv2.__version__, numpy=numpy.__version__)) + ',\n "pages": {\n')
            f.write(",\n".join(f'  "{p}": {json.dumps(v, separators=(",", ":"))}' for p, v in sorted(pages.items())))
            f.write("\n }}\n")
        print(len(pages), "pages,", sum(len(v["rows"]) for v in pages.values()), "rows ->", os.path.relpath(PIN, ROOT))
    elif cmd == "check":
        d = differences(sys.argv[2] if len(sys.argv) > 2 else f"{ROOT}/data/lines")
        for p, what in d:
            print(f"p{p}: {what}")
        print(f"{len(d)} page(s) differ from the pinned rows" if d else "all pages have the pinned rows")
        sys.exit(1 if d else 0)
    else:
        sys.exit(__doc__)
