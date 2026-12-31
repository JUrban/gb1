"""Inventory and photographic checks for handwritten 10 and 11."""

import json
import re
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "159-slip"))
import controls159 as c

r = c.r
ink = r.digits.l.a.ink
f = ink.f
PAGES = (35, 38, 39, 40, 83, 86)
# Already boxed in 159, in order of lines 15, 16, 19 and 22.
REUSED = {15: 9, 16: 10, 19: 15, 22: 24}


def inventory():
    """Search the T/M formula layer for indexed 0, 1, 10 and 11."""
    result = []
    for (p, n), (_, line) in f.rows(f.pages()).items():
        for raw in line.split("$")[1::2]:
            for value in re.findall(r"_\s*\{?\s*(10|11|0|1)\b", raw):
                result.append((p, n, int(value)))
    return result


def marks():
    rows = [
        tuple(map(int, line.split()))
        for line in (HERE / "marks.tsv").read_text().splitlines()
    ]
    old = r.boxes()
    rows.extend(
        (35, n, 10 if n in (15, 19) else 11, *old[i]) for n, i in REUSED.items()
    )
    rows.sort(key=lambda a: a[:2])  # preserve reading order within the line
    # 39.09 has dots at the putative a_1 (also flagged by the editor).
    expected = [
        (p, n, v)
        for p, n, v in inventory()
        if (p in (38, 39, 40) or v >= 10) and (p, n, v) != (39, 9, 1)
    ]
    if [row[:3] for row in rows] != expected:
        raise ValueError("recheck subscript inventory")
    return rows


def masks():
    cv2.setNumThreads(1)
    allowed = f.pages()
    manifest = json.loads((f.ROOT / "annotations/pages_manifest.json").read_text())
    out = {}
    for record in manifest:
        page = record["page"]
        if page in PAGES:
            if record["photo"] != allowed[page]:
                raise ValueError("development split changed")
            out[page] = ink.ink_mask(ink.darkness(ink.from_original(record)))
    return out


def tight(im, box, shift):
    x, y, u, v = box
    dx, dy = shift
    patch = im[y + dy : v + dy, x + dx : u + dx]
    if patch.shape != (v - y, u - x) or not patch.any():
        raise ValueError("missing subscript ink")
    i, j = np.nonzero(patch)
    return patch[i.min() : i.max() + 1, j.min() : j.max() + 1]


def loop(patch, right=True):
    """Return the last digit vote. Ignore exterior white and tiny cavities."""
    white = (np.pad(patch, 1) == 0).astype(np.uint8)
    _, regions, stats, centers = cv2.connectedComponentsWithStats(white, connectivity=4)
    for k in range(1, len(stats)):
        if k == regions[0, 0] or stats[k, cv2.CC_STAT_AREA] < 4:
            continue
        if not right or centers[k, 0] >= 1 + (patch.shape[1] - 1) / 2:
            return 0
    return 1


def feature(patch, keep, right=False):
    h, w = patch.shape
    return r.digits.feature(patch, (w // 2 if right else 0, 0, w, h), preserve=keep)


def vote(a, b):
    if abs(a - b) < 1e-10:
        raise ValueError("tied digit scores")
    return int(b > a)


def contrast(vecs, labels):
    """Class mean of unit vectors, giving mean cosine by dot product."""
    return np.stack([vecs[labels == k].mean(axis=0) for k in (0, 1)])


def order(s, votes):
    out = s.copy()
    for i, v in enumerate(votes):
        pair = np.sort(s[i, 9:11])
        out[i, 9:11] = pair if v else pair[::-1]
    return out


def evaluate(images, rows, photos, shift, keep):
    singles = [m for m in rows if m[2] < 10]
    doubles = [m for m in rows if m[2] >= 10]
    labels = np.array([m[2] for m in singles])
    by_photo = np.array([photos[m[0]] for m in singles])
    patches = [tight(images[p], box, shift) for p, n, v, *box in singles]
    vecs = np.stack([feature(a, keep) for a in patches])
    galleries = {}
    for photo in sorted(set(by_photo)):
        use = by_photo != photo
        galleries[photo] = contrast(vecs[use], labels[use])
    results = []
    for m, a, z, photo in zip(singles, patches, vecs, by_photo, strict=True):
        results.append(
            (
                m[:3],
                {
                    "loop": loop(a, False),
                    "cos": vote(*(galleries[photo] @ z)),
                    "loop-right": loop(a),
                },
            )
        )

    gallery = contrast(vecs, labels)

    def cues(a):
        return {"loop": loop(a), "cos": vote(*(gallery @ feature(a, keep, True)))}

    # Score novel donor crops against only the eleven original examples.
    definitions = np.stack(
        [r.digits.feature(images[35], box, shift, keep) for box in r.boxes()[:11]]
    )
    donors = []
    anchors = {}
    for p, n, v, *box in doubles:
        a = tight(images[p], box, shift)
        z = feature(a, keep)
        if p == 35:
            anchors[n] = z
        if p != 35 or n in (17, 23):
            scores = (definitions @ z)[None, :]
            versions = {"base": scores[0]}
            for name, d in cues(a).items():
                versions[name] = order(scores, [d])[0]
            donors.append(((p, n, box[0]), versions))
        if p != 35 or n not in (15, 16):
            results.append(
                (
                    (p, n, v),
                    {"whole": vote(anchors[15] @ z, anchors[16] @ z), **cues(a)},
                )
            )

    # All 14 targets, even when there is only one digit in the photograph.
    targets = [tight(images[35], box, shift) for box in r.boxes()[11:]]
    s = r.scores(images[35], keep, shift)
    methods = {"base": s}
    targets_vec = np.stack([feature(a, keep) for a in targets])
    for extra in ((17,), (23,), (17, 23)):
        sims = np.stack([s[:, 10]] + [targets_vec @ anchors[n] for n in extra])
        for op in (np.max, np.mean):
            t = s.copy()
            t[:, 10] = op(sims, axis=0)
            methods[op.__name__ + "+" + "+".join(map(str, extra))] = t
    decisions = [cues(a) for a in targets]
    for name in ("loop", "cos"):
        methods[name] = order(s, [d[name] for d in decisions])
    return results, methods, donors


def report(results):
    counts = Counter()
    for shift, records in results.items():
        for (p, n, v), preds in records:
            for method, d in preds.items():
                group = f"{p}.{v}" if v < 10 else f"{p}.{n}.{v}"
                counts[group, method] += int(d == v % 10)
            if shift == (0, 0):
                print(p, n, v, preds)
    print("correct over shifts by page and digit (doubles also by line)")
    for group in sorted({k for k, m in counts}):
        print(group, {m: hits for (k, m), hits in counts.items() if k == group})
