"""Look up a disputed sign against the word index and explicit symbols."""

import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "16-headings"))
sys.path.insert(0, str(HERE.parent / "14-reread"))
sys.path.insert(0, str(HERE.parents[2] / "src"))
from geometry import from_original
from segment import segment_page
from wider import ROOT, describe

LINES = {
    "49.19": [179, 185, 189, 180, 177, 178, 188, 182, 183],
    "49.20": [196, 192, 205, 195, 197, 193, 199, 203, 194, 207, 206, 204, 202],
    "49.21": [214, 213],
    "49.24": [232, 235, 231, 240, 230, 239, 234, 244, 233, 238],
    "49.27": [265, 267, 254, 261, 263, 256],
    "49.28": [281, 282, 272, 278, 276],
    "50.12": [121, 117, 118, 128],
    "7.08": [132],
    "62.16": [183, 184, 187, 190],
}
Q = {
    f"{line}/{i}": (int(line.split(".")[0]), i)
    for line, cc in LINES.items()
    for i in cc
}
COMPARE = {
    "verb": [(49, 177), (49, 278)],
    "noun": [(49, 192), (49, 230), (50, 118)],
    "ersetzt": [(81, 298), (82, 235), (104, 317)],
}
CONTROLS = {
    "OR": {
        7: [61, 60, 58, 77, 75, 94, 110, 126],
        73: [130, 131, 170, 163],
        86: [27, 30, 43, 44, 64, 65],
    },
    "AND": {7: [56, 44, 47, 52, 55, 74, 92, 103, 122, 123], 86: [9, 10, 25, 40, 62]},
}
WORDS = [
    "und",
    "oder",
    "mit",
    "gegen",
    "zwischen",
    "von",
    "die",
    "nicht",
    "vertauschung",
    "ersetzung",
    "ersetzen",
    "durch",
]


def load():
    cv2.setNumThreads(1)
    result = {}
    keys = set(Q.values()) | {
        (p, j) for g in CONTROLS.values() for p, ids in g.items() for j in ids
    }
    keys.update(item for cc in COMPARE.values() for item in cc)
    for r in json.loads((ROOT / "annotations/pages_manifest.json").read_text()):
        page = r["page"]
        if page not in {k for k, _ in keys}:
            continue
        seg = segment_page(from_original(r))
        for p, i in sorted(keys):
            if p == page:
                x, y, w, h, _n = seg["stats"][i].tolist()
                v = seg["lab"][y : y + h, x : x + w] == i
                result[(p, i)] = (
                    v,
                    float(seg["scale"]),
                    describe(v, float(seg["scale"])),
                )
    return result


def rank(q, ids, words, features):
    out = {}
    for i in np.argsort(-(features @ q), kind="stable"):
        w = str(words[i])
        if w in out:
            continue
        out[w] = [
            len(out) + 1,
            ".".join(str(j) for j in ids[i]),
            round(float(features[i] @ q) / 2, 4),
        ]
    return out


def run(path):
    loaded = load()
    evidence = {}
    with np.load(path) as raw:
        mask = ~np.isin(raw["keys"][:, 0], [49, 50])
        ids = raw["keys"][mask]
        words = raw["names"][mask]
        fs = raw["x"][mask]
    out = {}
    for key, source in Q.items():
        p, _i = source
        v, scale, q = loaded[source]
        ok = ids[:, 0] != p
        ranks = rank(q, ids[ok], words[ok], fs[ok])
        out[key] = [[w, *data[1:]] for w, data in list(ranks.items())[:5]]
        if source in [(49, 195), (49, 234), (49, 272), (49, 261), (7, 132)]:
            symbols = {}
            for name, group in CONTROLS.items():
                scores = [
                    (round(float(q @ loaded[(k, j)][2]) / 2, 4), k, j)
                    for k, cc in group.items()
                    if k != p
                    for j in cc
                ]
                symbols[name] = max(scores)
            evidence[key] = {
                "height": round(v.shape[0] / scale, 3),
                "width": round(v.shape[1] / scale, 3),
                "words": {w: ranks.get(w) for w in WORDS},
                "symbols": symbols,
            }

    def sim(u, v):
        return round(float(loaded[u][2] @ loaded[v][2]) / 2, 4)

    transfer = {
        name: {
            f"{p}/{i}": sim((49, 263) if name == "ersetzt" else (62, 187), (p, i))
            for p, i in refs
        }
        for name, refs in COMPARE.items()
    }
    heights = [
        loaded[(p, i)][0].shape[0] / loaded[(p, i)][1]
        for p, cc in CONTROLS["OR"].items()
        for i in cc
    ]
    return {
        "words": out,
        "checks": evidence,
        "transfer": transfer,
        "or_height": [len(heights), round(min(heights), 3), round(max(heights), 3)],
        "gallery": calibrate(ids, words, fs),
    }


def calibrate(ids, words, fs):
    score = fs @ fs.T / 2
    score[ids[:, 0, None] == ids[:, 0]] = -np.inf
    best = words[score.argmax(axis=1)]
    return {
        w: [
            int(np.sum(words == w)),
            int(np.sum(best == w)),
            int(np.sum((words == w) & (best == w))),
        ]
        for w in [
            "mit",
            "von",
            "vertauschung",
            "ersetzt",
            "hier",
            "kann",
            "ferner",
            "wir",
            "werden",
            "wird",
            "nur",
            "oder",
            "durch",
        ]
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("index", type=Path)
    result = run(ap.parse_args().index)
    print(json.dumps(result, ensure_ascii=False, indent=2))
