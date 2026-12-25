"""Cross-fit fixed sign features and calibrate a support threshold by spelling group."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
import json
from math import log
from pathlib import Path

import cv2
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from gallery_score import vector
from sign_preference import N, body, design, match, render

cv2.setNumThreads(1)
HOG = cv2.HOGDescriptor((64, 32), (16, 16), (8, 8), (8, 8), 9) if hasattr(cv2, "HOGDescriptor") else None


def describe(image):
    if HOG is None:
        raise RuntimeError("Scoring requires OpenCV with HOGDescriptor. See confidence-plan.md for the pinned build.")
    small = cv2.resize(np.asarray(image), (64, 32), interpolation=cv2.INTER_AREA)
    h = HOG.compute(small).ravel().astype(float)
    if not np.linalg.norm(h):
        raise ValueError("Empty gradient descriptor")
    return image.width, vector(image), h / np.linalg.norm(h)


def features(root):
    gallery, dest = root / "gallery", root / "preference"
    answers = match.decode((dest / "frozen.json").read_bytes())
    cases = match.decode((dest / "private-key.json").read_bytes())
    if len(answers) != N or len({a["sha256"] for a in answers}) != N:
        raise ValueError("Incomplete freeze")
    labels = {file: w for w, names in match.decode((gallery / "index.json").read_bytes()).items() for file in names}
    words = defaultdict(set)
    scores = defaultdict(dict)
    for case, answer, expected in zip(cases, answers, design(gallery), strict=True):
        if case != dict(expected, digest=answer["digest"]):
            raise ValueError("Key mismatch")
        data = render(gallery, case)
        if sha256(data).hexdigest() != case["digest"] or sha256(body(data)).hexdigest() != answer["sha256"]:
            raise ValueError("Changed sheet or request")
        q, e = case["query"], case["example"]
        if (labels[q] == labels[e]) != (case["offset"] == 0):
            raise ValueError("Unexpected spelling assignment")
        words[case["part"]].update((labels[q], labels[e]))
        key = case["part"], case["group"], q, case["offset"], e
        scores[key][case["swap"]] = answer["preference"]
    if words["cal"] & words["eval"] or len(words["cal"]) != 256 or len(words["eval"]) != 144:
        raise ValueError("Spelling overlap or missing group")
    desc = {}
    rows = defaultdict(list)
    for (part, group, q, j, e), directions in sorted(scores.items()):
        for name in (q, e):
            if name not in desc:
                desc[name] = describe(match.crop(gallery, name))
        w, pixels, hog = desc[q]
        v, pix2, hog2 = desc[e]
        preference = (directions[False] + directions[True]) / 2
        rows[part].append((group, j, abs(log(w/v)), pixels @ pix2, hog @ hog2, preference))
    return np.array(rows["cal"]), np.array(rows["eval"]), sum(a["censored"] for a in answers)


def fitted(cal, test, cols):
    x, y = cal[:, cols], cal[:, 1] == 0
    z = test[:, cols]
    predicted = np.zeros(len(x))
    group = cal[:, 0].astype(int) % 8
    for fold in range(8):
        mask = group == fold
        model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
        model.fit(x[~mask], y[~mask])
        predicted[mask] = model.decision_function(x[mask])
    model.fit(x, y)
    return predicted, model.decision_function(z)


def decisions(matrix):
    counts = {}
    for status, columns in (("present", (0, 1)), ("absent", (2, 1))):
        left, right = matrix[:, columns].T
        unique = left ^ right
        count = int((unique & left).sum()) if status == "present" else 0
        counts[status] = dict(correct=count, wrong=int(unique.sum()) - count,
                              neither=int((~(left | right)).sum()), competing=int((left & right).sum()))
    return counts


def evaluate(cal, test):
    if (cal.shape != (512, 6) or test.shape != (432, 6) or
            not np.isfinite(cal).all() or not np.isfinite(test).all() or
            not np.all(cal[:, 1].reshape(-1, 2) == [0, 1]) or
            not np.all(test[:, 1].reshape(-1, 3) == [0, 1, 2])):
        raise ValueError("Unexpected comparison design")
    scores = {"qwen": (cal[:, -1], test[:, -1]),
              "writer": fitted(cal, test, slice(2, 5)), "combined": fitted(cal, test, slice(2, 6))}
    result = {}
    for method, (dev, evaluation) in scores.items():
        threshold = sorted(dev[cal[:, 1] != 0], reverse=True)[6]
        allowed = evaluation > threshold
        table = decisions(allowed.reshape(-1, 3))
        passed = (table["present"]["correct"] >= 100 and table["present"]["wrong"] <= 7
                  and table["absent"]["wrong"] <= 7)
        result[method] = dict(threshold=round(float(threshold), 6),
                              calibration_true=int(sum(dev[cal[:, 1] == 0] > threshold)),
                              calibration_false=int(sum(dev[cal[:, 1] != 0] > threshold)),
                              support_true=int(sum(allowed[test[:, 1] == 0])),
                              support_false=int(sum(allowed[test[:, 1] != 0])),
                              qualified=passed, **table)
    return result


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    cal, test, censored = features(parser.parse_args().out)
    print(json.dumps(dict(censored=censored, results=evaluate(cal, test)), indent=2))
