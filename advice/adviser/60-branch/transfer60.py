"""Cross-year diagnostic at supplied word boundaries. Aggregate output only."""

import json
from pathlib import Path

import cv2
import numpy as np

from cloze60 import cloze
from sheet60 import EXPECTED, PAIR, both, main_sign, sources

CUT = {"right": 0.1385, "left": 0.107, "1927": 0.0, "other_pages": 0.0}


def silhouette(mask):
    h, w = mask.shape
    r = 56 / max(h, w)
    w, h = max(1, round(w * r)), max(1, round(h * r))
    a = np.zeros((64, 64), np.float32)
    y, x = (64 - h) // 2, (64 - w) // 2
    a[y : y + h, x : x + w] = cv2.resize(
        mask.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA
    )
    a = cv2.GaussianBlur(a, (0, 0), 1.5).ravel().astype(float)
    return a / np.linalg.norm(a)


def difference(query, examples):
    return float(
        np.mean([query @ a for w, a in examples if w == PAIR[1]])
        - np.mean([query @ a for w, a in examples if w == PAIR[0]])
    )


def measurements(items, level):
    ref = [(word, silhouette(main_sign(ink, level)[0])) for word, ink in sources()]
    parts = [main_sign(ink, level) for _, _, ink in items]
    desc = [None if part is None else silhouette(part[0]) for part in parts]
    data = []
    for (p, w, _), part, a in zip(items, parts, desc, strict=True):
        if part is None:
            scores = dict.fromkeys([*CUT, "aspect"], -np.inf)
        else:
            mask, right, left = part
            scores = {
                "right": right,
                "left": left,
                "aspect": mask.shape[1] / mask.shape[0],
                "1927": difference(a, ref),
                "other_pages": difference(
                    a,
                    [
                        (word, b)
                        for (q, word, _), b in zip(items, desc, strict=True)
                        if word in PAIR and p != q and b is not None
                    ],
                ),
            }
        data.append((p, w, scores))
    return data


def rank(data, method):
    per = []
    for page, w, a in data:
        if w != PAIR[1]:
            continue
        margins = [
            (a[method], b[method]) for q, v, b in data if v == PAIR[0] and page != q
        ]
        points = sum(int(x > y) + 0.5 * int(x == y) for x, y in margins)
        per.append((points, len(margins)))
    total = sum(n for _, n in per)
    earned = sum(x for x, _ in per)
    leave = [(earned - x) / (total - n) for x, n in per]
    return {
        "pairs": total,
        "points": earned,
        "auc": round(earned / total, 4),
        "individual": sorted(round(x / n, 4) for x, n in per),
        "omit_one_positive": [round(op(leave), 4) for op in (min, max)],
    }


def evaluate(data):
    out = {"missing": sum(not np.isfinite(s["right"]) for _, _, s in data)}
    for k in (*CUT, "aspect"):
        d = rank(data, k)
        if k in CUT:
            d["calls"] = {
                w: sum(int(s[k] > CUT[k]) for _, v, s in data if v == w)
                for w in EXPECTED
            }
        out[k] = d
    return out


def visual(items, decisions):
    choices = {int(i): kind for kind, ids in decisions.items() for i in ids}
    if set(choices) != set(range(1, len(items) + 1)) or sum(
        map(len, decisions.values())
    ) != len(items):
        raise ValueError("Need exactly one decision per sign")
    return {
        w: {
            kind: sum(
                choices[i] == kind for i, (_, v, _) in enumerate(items, 1) if v == w
            )
            for kind in decisions
        }
        for w in EXPECTED
    }


def report():
    cv2.setNumThreads(1)
    items, masks = both()
    context = list(cloze())
    assert sorted(i for i, _, _ in context) == list(range(1, len(items) + 1))
    assert all(items[i - 1][1] == w for i, w, _ in context)

    def decisions(stem):
        return json.loads(Path(__file__).with_name(stem + ".json").read_text())

    return {
        "visual": visual(items, decisions("choices")),
        "components_visual": visual(masks, decisions("components")),
        "context": visual(context, decisions("context")),
        "combined": visual(context, decisions("combined")),
        "components": evaluate(measurements(masks, 50)),
        "pages": len({p for p, _, _ in items}),
        "outlines": {
            w: [n, len({p for p, v, _ in items if v == w})] for w, n in EXPECTED.items()
        },
        "scores": {t: evaluate(measurements(items, t)) for t in (35, 50, 65)},
    }


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, ensure_ascii=False, indent=2))
