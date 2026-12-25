"""One development footnote. Keep the two original rows and generate alternative views privately."""

import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
from ink import ink_mask
from lines import line_image
from segment import Line, components, segment_page

# Manually marked before scoring, component numbering BEFORE clean_mask.
FIRST = [139, 140, 141, 142, 144, 145, 146, 147, 149, 150, 152, 153, 155, 158]
SECOND = [159, 161, 162, 163, 164, 166, 167, 168, 169]
# Conservative cores visibly above the rule. Don't score uncertain intersections.
CORES = [(1670, 1343, 1780, 1375), (2075, 1350, 2140, 1418)]
REGION = (1020, 1210, 2174, 1480)


def marks(lab):
    a = {str(j): lab == j for j in FIRST}
    b = {str(j): lab == j for j in SECOND}
    for i, (x, y, u, v) in enumerate(CORES):
        box = np.zeros_like(lab, dtype=bool)
        box[y:v, x:u] = lab[y:v, x:u] == 165
        b[f"touch{i + 1}"] = box
    return a, b


def cluster(z):
    """Minimum squared error partition of 1D data, independent of area."""
    z = np.asarray(z, dtype=float)
    a = np.sort(z)
    if len(a) < 2 or a[0] == a[-1]:
        raise ValueError("two levels required")

    def err(b):
        return np.sum((b - np.mean(b)) ** 2)

    _, i = min(
        (err(a[:i]) + err(a[i:]), i) for i in range(1, len(a)) if a[i - 1] < a[i]
    )
    return float((a[i - 1] + a[i]) / 2)


def curve(mask):
    """Fit the thin line of a long component while downweighting junctions."""
    y, x = np.nonzero(mask)
    count = np.bincount(x)
    use = count[x] <= 10
    for limit in [10, 7, 6]:
        if len(np.unique(x[use])) < 3:
            raise ValueError("too few thin columns")
        coef = np.polyfit(x[use], y[use], 2)
        use = abs(y - np.polyval(coef, x)) < limit
    return np.polyval(coef, np.arange(mask.shape[1]))


def split(lab, ids, base, top=None):
    cy = np.array([np.nonzero(lab == i)[0].mean() for i in ids])
    cx = np.array([np.nonzero(lab == i)[1].mean() for i in ids]).round().astype(int)
    z = base[cx] - cy
    if top is not None:
        gap = base[cx] - top[cx]
        if np.any(gap <= 0):
            raise ValueError("curves cross")
        z = z / gap
    cut = cluster(z)
    upper = np.isin(lab, np.asarray(ids)[z > cut])
    lower = np.isin(lab, np.asarray(ids)[z <= cut])
    return upper, lower, round(cut, 2)


def horizontal(mask):
    rows = np.flatnonzero(mask.any(axis=1))
    top, last = int(rows[0]), int(rows[-1])
    d = (last - top) // 4
    y = top + d + int(np.argmin(mask.sum(1)[top + d : last - d + 1]))
    above = np.arange(len(mask))[:, None] < y
    return mask & above, mask & ~above, y


def evaluate(ref, pair):
    summary = []
    for d, assigned in zip(ref, pair):
        all_counts = {k: int(np.sum(m)) for k, m in d.items()}
        selected = {k: int(np.sum(m & assigned)) for k, m in d.items()}
        fractions = {k: selected[k] / n for k, n in all_counts.items()}
        total = sum(all_counts.values())
        summary.append(
            {
                "pixels": total,
                "retained": sum(selected.values()),
                "marks": len(d),
                "complete": sum(x == 1 for x in fractions.values()),
                "worst": round(min(fractions.values()), 4),
                "incomplete": {k: round(x, 4) for k, x in fractions.items() if x < 1},
                "unscored_ink": int(assigned.sum()) - sum(selected.values()),
            }
        )
    return summary


def band(seg, mask):
    lab, st, _, ids = components(mask.astype("uint8"), min_area=1)
    y, x = np.nonzero(mask)
    line = Line(
        int(x.min()),
        int(y.min()),
        int(x.max()) + 1,
        int(y.max()) + 1,
        float(y.mean()),
        ids,
        [],
    )
    im, g = line_image(dict(seg, lab=lab, stats=st), line)
    # Exact same deskew and normalisation as line_image, checked at source pixel centres.
    M = np.array(g["M"])
    xy = np.stack([x - g["x0"], y - g["y0"], np.ones_like(x)])
    u, v = M @ xy
    inside = (
        (u >= g["c0"])
        & (u < g["c0"] + im.shape[1])
        & (v >= g["top"])
        & (v < g["top"] + im.shape[0])
    )
    kept = np.zeros_like(mask)
    kept[y[inside], x[inside]] = True
    return im, kept


def run(path, folder=None):
    cv2.setNumThreads(1)
    pic = Image.open(path).convert("RGB")
    if pic.size != (2174, 2800):
        raise ValueError("check page registration")
    seg = segment_page(np.asarray(pic))
    raw, st, _, _ = components(ink_mask(seg["darkness"]))
    if (
        st[165].tolist() != [1130, 1347, 1043, 201, 10534]
        or seg["mask"][raw == 165].any()
    ):
        raise ValueError("edge component changed")
    row = [np.isin(seg["lab"], seg["lines"][i].cc) for i in [10, 12]]
    truth = marks(raw)
    ids = np.unique(raw[row[0] | row[1]]).tolist()
    bodies = [j for j in ids if st[j, 2] < 250 and st[j, 3] < 110]
    base = curve(raw == 165)
    high, low, cut = split(raw, bodies, base)
    parts = (raw == 165) & (np.arange(len(raw))[:, None] < base[None, :] - 5)
    lab, stats, _, valid = components(parts.astype("uint8"), min_area=60)
    bonus = np.isin(lab, valid)
    plain = np.isin(raw, bodies)
    results = {
        "selected_raw_ids": bodies,
        "extra": [stats[i].tolist() for i in valid],
        "methods": {},
    }
    upper, lower, level = split(raw, bodies, base, curve(raw == 137))
    proposed = (upper, lower | bonus)
    images, inside = zip(*(band(seg, m) for m in proposed))
    for k, data in [
        ("row10", horizontal(row[0])),
        ("both", horizontal(row[0] | row[1])),
        ("bodies", horizontal(plain)),
        ("flat", split(raw, bodies, np.full(len(base), 1400.0))),
        ("rule", (high, low, cut)),
        ("restore", (high, low | bonus, cut)),
        ("both_rules", (upper, lower, level)),
        ("both_restored", (*proposed, level)),
        ("to_reader", (*inside, None)),
    ]:
        results["methods"][k] = {"cut": data[2], "lines": evaluate(truth, data[:2])}
    if folder:
        folder.mkdir(parents=True, mode=0o700, exist_ok=False)
        pic.crop(REGION).save(folder / "overview.png")
        for i, mask, im in zip((1, 2), proposed, images):
            Image.fromarray(im).save(folder / f"line{i}.png")
            Image.fromarray(255 - im).save(folder / f"positive{i}.png")
            expanded = cv2.dilate(mask.astype("uint8"), np.ones((5, 5), np.uint8))
            vis = np.where(expanded[:, :, None], np.asarray(pic), 255)
            Image.fromarray(vis).crop(REGION).save(folder / f"mask{i}.png")
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("page", type=Path)
    ap.add_argument("--private", type=Path)
    args = ap.parse_args()
    print(json.dumps(run(args.page, args.private), indent=2))
