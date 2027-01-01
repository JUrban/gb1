"""Use the initial digit of 256 on 47.03 as an example of 2."""

import json

import equation184 as e

# Rectified half-open bounds. The component spans [811,858) x [462,514).
# Leave three pixels around it. The 5 begins at x=878.
BOX = (808, 459, 861, 517)


def result():
    t = e.c.t
    ink = t.ink
    manifest = ink.f.ROOT / "annotations/pages_manifest.json"
    (rec,) = [r for r in json.loads(manifest.read_text()) if r["page"] == 47]
    if ink.f.pages()[47] != rec["photo"]:
        raise ValueError("check photo for 47.03")
    mask = ink.ink_mask(ink.darkness(ink.from_original(rec)))
    mark = t.a.Mark(47, "03result", BOX, 2)
    return list(t.crops([mark], {47: mask}))
