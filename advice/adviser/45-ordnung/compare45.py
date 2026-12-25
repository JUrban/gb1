"""Physical component checks and leave-one-page-out short-word comparisons."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

import cv2
import numpy as np

KITS = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(KITS / n) for n in ("14-reread", "44-local-qwen")]
from geometry import ROOT, from_original, segment_page
from gallery_match import page, crop, decode

cv2.setNumThreads(1)
HOG = cv2.HOGDescriptor((64, 64), (16, 16), (8, 8), (8, 8), 9)
SHORT = ("auf", "der", "die", "für")
OTHERS = ("bez", "bezüglich", "für die", "ordnung", "schnitt")
DIGEST = "cd3480c3bfce74699e8064ae9d9c4da53999d4792018a01ba77da7d2b5009479"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def masks(path):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == DIGEST, "wrong target strip")
    strip = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
    grey = cv2.cvtColor(strip, cv2.COLOR_BGR2GRAY)
    _, lab, stats, _ = cv2.connectedComponentsWithStats((grey < 100).astype(np.uint8))
    def select(box):
        i, = [j for j, st in enumerate(stats) if tuple(st[:4]) == box]
        return lab == i
    jpeg = select((772, 94, 56, 85))
    anchor = select((652, 31, 181, 131))
    rec, = [r for r in json.loads((ROOT / "annotations/pages_manifest.json").read_bytes()) if r["page"] == 124]
    rgb = from_original(rec)
    mae = np.abs(strip.astype(float)-rgb[335:578, 800:2008, ::-1]).mean()
    require(mae < 2, "wrong JPEG offset")
    seg = segment_page(rgb)
    owners = {k: i for i, l in enumerate(seg["lines"]) for k in l.cc}
    pinned = {39: (459, 27, 76, 98, 2126), 47: (585, 57, 69, 19, 623),
              40: (651, 30, 182, 132, 3901), 55: (772, 93, 56, 86, 1352),
              54: (876, 89, 103, 93, 2075)}
    for k, expected in pinned.items():
        x, y, w, h, a = map(int, seg["stats"][k])
        require((x-800, y-335, w, h, a) == expected, "moved component")
        require(owners.get(k) == (None if k in (39, 47) else 3), "changed assignment")
    base = seg["lab"][335:578, 800:2008]
    return jpeg, base == 55, anchor, base == 40


def describe(mask):
    y, x = np.where(mask)
    require(len(x) > 0, "empty sign")
    ink = mask[y.min():y.max()+1, x.min():x.max()+1].astype(np.uint8) * 255
    h, w = [max(1, round(48*n/max(ink.shape))) for n in ink.shape]
    canvas = np.zeros((64, 64), np.uint8)
    x0, y0 = (64-w)//2, (64-h)//2
    canvas[y0:y0+h, x0:x0+w] = cv2.resize(ink, (w, h), interpolation=cv2.INTER_AREA)
    def unit(v):
        v = v.ravel().astype(float)
        require(np.linalg.norm(v) > 0, "empty feature")
        return v / np.linalg.norm(v)
    return np.concatenate([unit(canvas), unit(HOG.compute(canvas))]) / np.sqrt(2)


def library(folder):
    bank = decode((folder / "index.json").read_bytes())
    examples = {k: [] for k in SHORT + OTHERS}
    for key, names in bank.items():
        for name in names:
            p = page(name)
            if p == 124 or key.casefold() not in examples:
                continue
            image = np.asarray(crop(folder, name))
            require(image.max() > 0, "blank example")
            examples[key.casefold()].append((p, describe(image >= 0.4 * image.max())))
    require(all(len(examples[k]) == len({p for p, _ in examples[k]}) == 4 for k in SHORT)
            and [len(examples[k]) for k in OTHERS] == [0, 0, 0, 0, 1], "gallery changed")
    return examples


def scores(bank, query, omit):
    result = {}
    for key in SHORT:
        sims = sorted((float(query @ v) for p, v in bank[key] if p != omit), reverse=True)
        require(len(sims) >= 2, "insufficient references")
        result[key] = sum(sims[:2])/2
    return result


def winner(s):
    return min(s, key=lambda k: (-s[k], k))


def evaluate(folder, strip):
    bank = library(folder)
    a, b, sa, sb = masks(strip)
    counts, adverse = {}, []
    for truth in SHORT:
        counts[truth] = Counter()
        for p, q in bank[truth]:
            similarities = scores(bank, q, p)
            counts[truth][winner(similarities)] += 1
            adverse.append(max(v for k, v in similarities.items() if k != truth))
    correct = [counts[k][k] for k in SHORT]
    cases = {}
    for name, mask, neighbor in [("jpeg", a, sa), ("original", b, sb)]:
        s = scores(bank, describe(mask), 124)
        top = winner(s)
        cases[name] = dict(scores={k: round(v, 5) for k, v in s.items()}, winner=top,
                           false_matches=sum(x >= s[top] for x in adverse),
                           anchor=round(float(describe(neighbor) @ bank["schnitt"][0][1]), 5))
    accept = (sum(correct) >= 12 and min(correct) >= 2 and
              len({r["winner"] for r in cases.values()}) == 1 and
              max(r["false_matches"] for r in cases.values()) <= 1)
    return dict(correct=sum(correct), confusion=counts, cases=cases, qualified=accept)


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--gallery", type=Path, required=True)
    opt = ap.parse_args()
    print(json.dumps(evaluate(opt.gallery, opt.data / "linecrops/p124/l03.jpg"), indent=2, ensure_ascii=False))
