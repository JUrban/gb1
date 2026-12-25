"""One fixed development row. Write all five readings before scoring any."""
from argparse import ArgumentParser
from dataclasses import replace
from hashlib import sha256
import json
import os
from pathlib import Path
import re

import cv2
import numpy as np

from audit import EXCLUDED, from_original, manifest, require, segment_page
from lines import line_image

BOXES = {39: [1259, 362, 76, 98, 2126], 47: [1385, 392, 69, 19, 623]}
ARMS = {"original": [], "c39": [39], "c47": [47], "both": [39, 47], "rotated": [39, 47]}
WORDS = ("bestimmen", "liefern", "einen", "Schnitt", "für", "auf", "Ordnung")
PINS = {
    "a1_f2/last.pt": "1879f7e513fbef92da01df1e46d3e1266e2a38b235d31684ed60a1763b56ee08",
    "lmb_f2/info.json": "edbb5fd10c3be2bbeb0ad2d00192b92fc91d68f5c15eb8bdd88fd71c16d40774",
    "lmb_f2/cv.json": "176288b62ee6f560ba06d22f907daed85237d509e103a2ec9b58a9355c69fe0e",
    "lmb_f2/decoder.json": "58ceffdc680d223d1fefa6d37218976304c8e930569576c3621fa5c348f4abe0",
    "lmb_f2/lexicon.json": "c9c5883a4d3bc84f519d1d57bcece85cecfe8b19cd4ee51efe1281557176743e",
    "lmb_f2/lm.pkl": "e41100bfadeabf770974f9e709fea0334cbacfbc4a039baa7f2b3b3e8e9ab1ea",
}


def turn(seg, boxes):
    """Rotate isolated masks and the 2 px darkness halo used by line_image."""
    out = dict(seg, lab=seg["lab"].copy(), darkness=seg["darkness"].copy())
    seen = np.zeros_like(seg["lab"], dtype=bool)
    for k, (x, y, w, h, area) in boxes.items():
        window = np.s_[y-2:y+h+2, x-2:x+w+2]
        src = seg["lab"][window]
        require(src.shape == (h+4, w+4) and x >= 2 and y >= 2, "truncated halo")
        require(not seen[window].any(), "overlapping halos")
        seen[window] = True
        require(set(np.unique(src)) <= {0, k} and (src == k).sum() == area, "other ink or wrong area")
        ys, xs = np.nonzero(src == k)
        require((xs.min(), ys.min(), xs.max(), ys.max()) == (2, 2, w+1, h+1), "changed bounds")
        for field in ("lab", "darkness"):
            out[field][window] = seg[field][window][::-1, ::-1]
    return out


def render(data, out):
    cv2.setNumThreads(1)
    item, = [r for r in manifest() if r["page"] == 124]
    seg = segment_page(from_original(item))
    row = seg["lines"][3]
    require([row.x0, row.y0, row.x1, row.y1] == [840, 365, 1978, 548], "changed row")
    require(all(set(BOXES).isdisjoint(r.cc) for r in seg["lines"]), "already assigned")
    require(all(seg["stats"][k].tolist() == v for k, v in BOXES.items()), "changed components")
    original = cv2.imread(str(data / "lines/p124/l03.png"), cv2.IMREAD_GRAYSCALE)
    moved = turn(seg, BOXES)
    require(np.array_equal(original, line_image(moved, row)[0]), "rotation affects existing ink")
    geo, hashes = {}, set()
    for arm, extra in ARMS.items():
        page = moved if arm == "rotated" else seg
        img, geo[arm] = line_image(page, replace(row, cc=row.cc + extra))
        if arm == "original":
            require(img.shape == (96, 679) and np.array_equal(img, original), "original differs")
        geo[arm]["width"] = int(img.shape[1])
        hashes.add(sha256(img.tobytes()).hexdigest())
        require(cv2.imwrite(str(out / f"{arm}.png"), img), "save failed")
    require(len(hashes) == len(ARMS), "duplicated strips")
    (out / "geometry.json").write_text(json.dumps(geo, sort_keys=True))
    return geo


def sealed(out):
    files = ["geometry.json"] + [f"{k}.png" for k in ARMS] + [f"drafts/{k}.json" for k in ARMS]
    return {f: sha256((out / f).read_bytes()).hexdigest() for f in files}


def decode(root, out):
    require(os.getenv("GB_NO_1927") == "1" and not os.getenv("GB_1927_PART"), "check source switches")
    import torch
    from htr.read_pages import model_heldout, read
    torch.set_num_threads(2)
    require(not torch.cuda.is_available(), "hide the GPU for this check")
    cv = root / "models/cv"
    ckpt, lm = cv / "a1_f2/last.pt", cv / "lmb_f2"
    for file, pin in PINS.items():
        with (cv / file).open("rb") as stream:
            h = sha256()
            for chunk in iter(lambda: stream.read(1 << 20), b""):
                h.update(chunk)
        require(h.hexdigest() == pin, f"changed {file}")
    split = json.loads((lm / "cv.json").read_bytes())
    held = set(json.loads((lm / "info.json").read_bytes())["heldout"])
    require(split["fold"] == 2 and 124 in split["pages"], "wrong fold")
    require(held == set(split["pages"]) | EXCLUDED == set(model_heldout(str(ckpt))), "wrong exclusion")
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    geo = render(root / "data", out)
    read(list(ARMS), lambda _: str(ckpt), str(lm), {}, str(out / "drafts"), nbest=20,
         workers=2, with_evidence=False, blind=True, name_of=lambda k: k,
         lines_of=lambda k: [dict(line=3, img=str(out / f"{k}.png"), w=geo[k]["width"])])
    with (out / "seal.json").open("x") as f:
        json.dump(sealed(out), f, sort_keys=True)


def ranks(texts):
    hits = [{w for w in WORDS if re.search(r"(?<!\w)" + re.escape(w.lower()) + r"(?!\w)", s.lower())} for s in texts]
    return {w: next((i for i, words in enumerate(hits, 1) if w in words), None) for w in WORDS}, next(
        (i for i, words in enumerate(hits, 1) if {"bestimmen", "einen"} <= words), None)


def report(out):
    require(json.loads((out / "seal.json").read_bytes()) == sealed(out), "changed output")
    geo = json.loads((out / "geometry.json").read_bytes())
    result = {}
    for arm in ARMS:
        draft = json.loads((out / f"drafts/{arm}.json").read_bytes())
        require(draft["page"] == arm and draft["blind"] and 124 in draft["heldout"], "wrong draft")
        row, = draft["lines"]
        require(row["line"] == 3 and row["text"] is None, "reference")
        readings = [b["text"] for b in row["nbest"]]
        require(len(readings) == 20 and readings[0] == row["lm_text"], "unexpected beam")
        rank, joint = ranks(readings)
        result[arm] = dict(greedy=row["greedy"], first=readings[0], rank=rank, joint=joint,
                           angle=geo[arm]["angle"], top=geo[arm]["top"], width=geo[arm]["width"])
    return result


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("step", choices=("decode", "report"))
    p.add_argument("--root", type=Path, default=Path("/project"))
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    if args.step == "decode":
        decode(args.root.resolve(), args.out.resolve())
    else:
        print(json.dumps(report(args.out), indent=2, ensure_ascii=False))
