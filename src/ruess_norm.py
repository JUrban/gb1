"""Normalise Ruess dictionary outlines to the geometry of Bernays line images
(ink bright on black, text scale 30 px, canvas height 96, ink mass centred)
and write the training list data/ruess/train.jsonl.

Each record: img, text, grade, kind (ol = full Verkehrsschrift outline,
ab = abbreviated Redeschrift form from the third column), dy = vertical offset
of the outline's ink centre from the row centre (normalised px; used when
composing synthetic lines), w.
"""
import json, os, sys
from collections import defaultdict
from multiprocessing import Pool

import cv2
import numpy as np

ROOT = "/project"
LINE_H, NORM_SCALE = 96, 30.0


def page_scale(args):
    page, ids = args
    hs = []
    for e in ids:
        im = cv2.imread(f"{ROOT}/data/ruess/entries/{e}_ol.png", 0)
        if im is None:
            continue
        n, lab, st, _ = cv2.connectedComponentsWithStats((im > 40).astype(np.uint8), connectivity=8)
        hs += [int(st[i, 3]) for i in range(1, n) if st[i, 4] > 16]
    return page, (float(np.median(hs)) if len(hs) > 20 else None)


def norm_one(args):
    e, kind, scale, row_c = args
    im = cv2.imread(f"{ROOT}/data/ruess/entries/{e['id']}_{kind}.png", 0)
    if im is None:
        return None
    box = list(e[kind]["box"])
    # --- clean: drop rule residues and isolated specks, recrop
    n, lab, st, _ = cv2.connectedComponentsWithStats((im > 40).astype(np.uint8), connectivity=8)
    H0 = im.shape[0]
    rule = [i for i in range(1, n) if st[i, 2] <= 5 and (st[i, 3] >= 0.8 * H0 or st[i, 3] > 45)]
    main = [i for i in range(1, n) if i not in rule and st[i, 4] >= 12]
    if not main:
        return None
    keep = set(main)
    for i in range(1, n):
        if i in rule or i in keep:
            continue
        gap = min(max(st[j, 0] - (st[i, 0] + st[i, 2]), st[i, 0] - (st[j, 0] + st[j, 2]), 0) for j in main)
        if gap <= 14 and st[i, 4] >= 3:
            keep.add(i)
    m = np.isin(lab, list(keep))
    ys, xs = np.nonzero(m)
    y0, y1, x0, x1 = max(0, ys.min() - 2), min(H0, ys.max() + 3), max(0, xs.min() - 2), min(im.shape[1], xs.max() + 3)
    md = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8))
    im = (im * md)[y0:y1, x0:x1]
    box[0] += int(x0); box[1] += int(y0)
    f = NORM_SCALE / scale
    h, w = im.shape
    nw, nh = max(4, int(round(w * f))), max(4, int(round(h * f)))
    r = cv2.resize(im, (nw, nh), interpolation=cv2.INTER_CUBIC if f > 1 else cv2.INTER_AREA)
    prof = r.astype(np.float64).sum(1)
    if prof.sum() <= 0:
        return None
    cy = float((np.arange(nh) * prof).sum() / prof.sum())
    # contrast: Ruess darkness maps are fainter than the manuscript's; stretch to full range
    hi = np.percentile(r[r > 20], 95) if (r > 20).sum() > 10 else 255
    r = np.clip(r.astype(np.float32) * (235.0 / max(hi, 60)), 0, 255).astype(np.uint8)
    top = int(round(cy - LINE_H / 2))
    canvas = np.zeros((LINE_H, nw + 8), np.uint8)
    a, b = max(0, top), min(nh, top + LINE_H)
    if b <= a:
        return None
    canvas[a - top:b - top, 4:4 + nw] = r[a:b]
    out = f"{ROOT}/data/ruess/norm/{e['id']}_{kind}.png"
    cv2.imwrite(out, canvas)
    dy = (box[1] + cy / f - row_c) * f          # ink centre relative to row centre, normalised px
    return dict(id=e["id"], kind=kind, img=out, w=int(canvas.shape[1]), dy=round(float(dy), 1))


def main():
    idx = {e["id"]: e for e in json.load(open(f"{ROOT}/data/ruess/entries.json"))}
    lay = {(l["scan"], l["side"]): l for l in json.load(open(f"{ROOT}/data/ruess/layout.json"))}
    pairs = [json.loads(l) for l in open(f"{ROOT}/data/ruess/pairs.jsonl", encoding="utf-8")]
    os.makedirs(f"{ROOT}/data/ruess/norm", exist_ok=True)
    by_page = defaultdict(list)
    for e in idx.values():
        by_page[(e["scan"], e["side"])].append(e["id"])
    with Pool(16) as pool:
        scales = dict(pool.map(page_scale, list(by_page.items())))
    vals = [v for v in scales.values() if v]
    med = float(np.median(vals))
    print("page text scale: median %.1f  range %.1f-%.1f" % (med, min(vals), max(vals)))
    jobs, meta = [], {}
    for p in pairs:
        if p.get("grade") not in ("A", "B", "C") or not p.get("word"):
            continue
        e = idx[p["id"]]
        l = lay[(e["scan"], e["side"])]
        row = next((r for r in l["groups"][e["group"]]["rows"] if r["r"] == e["row"]), None)
        if row is None:
            continue
        sc = scales.get((e["scan"], e["side"])) or med
        sc = float(np.clip(sc, 0.8 * med, 1.25 * med))
        rc = (row["ya"] + row["yb"]) / 2
        text = p.get("phrase") or p["word"]
        meta[p["id"]] = (text, p["grade"])
        jobs.append((e, "ol", sc, rc))
        if "ab" in e:
            jobs.append((e, "ab", sc, rc))
    with Pool(16) as pool:
        res = [r for r in pool.map(norm_one, jobs, chunksize=64) if r]
    n = {"ol": 0, "ab": 0}
    with open(f"{ROOT}/data/ruess/train.jsonl", "w", encoding="utf-8") as f:
        for r in res:
            text, g = meta[r["id"]]
            r.update(text=text, grade=g)
            n[r["kind"]] += 1
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("written", n, "widths median", np.median([r["w"] for r in res]))


if __name__ == "__main__":
    main()
