"""Score a frozen training-gallery comparison against both image-only baselines."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from math import log
from pathlib import Path

import numpy as np
from PIL import Image

from gallery_match import N, crop, decode, design, sheet


def vector(im):
    x = np.asarray(im.resize((32, 32), Image.Resampling.BICUBIC), dtype=np.float64).ravel()
    x -= x.mean()
    if not np.linalg.norm(x):
        raise ValueError("Constant crop")
    return x / np.linalg.norm(x)


def point(a, b):
    return 0.5 if a == b else int(a > b)


def score(gallery, dest, count=N):
    answers = decode((dest / "frozen.json").read_bytes())
    cases = decode((dest / "private-key.json").read_bytes())
    if len(answers) != count * 4 or len(cases) != count * 4:
        raise ValueError("Incomplete trial")
    choices = Counter()
    by_probe = Counter()
    by_pair = {name: Counter() for name in ("model", "width", "pixels")}
    for case, answer, expected in zip(cases, answers, design(gallery, count)):
        if case != dict(expected, digest=answer["digest"]):
            raise ValueError("Key mismatch")
        imgs = [crop(gallery, case[k]) for k in ("query", "left", "right")]
        if sha256(sheet(*imgs)).hexdigest() != case["digest"]:
            raise ValueError("Sheet mismatch")
        choice = answer["choice"]
        if choice not in ("left", "right"):
            raise ValueError("Invalid choice")
        choices[choice] += 1
        pair, probe = case["pair"], case["probe"]
        gold = ("left", "right")[probe ^ case["swap"]]
        correct = int(choice == gold)
        by_probe[pair, probe] += correct
        by_pair["model"][pair] += correct / 2
        if case["swap"] == 0:
            q, same, other = (imgs if gold == "left" else (imgs[0], imgs[2], imgs[1]))
            by_pair["width"][pair] += point(-abs(log(q.width / same.width)), -abs(log(q.width / other.width)))
            v = vector(q)
            by_pair["pixels"][pair] += point(v @ vector(same), v @ vector(other))
    wins = {}
    for baseline in ("width", "pixels"):
        delta = [by_pair["model"][i] - by_pair[baseline][i] for i in range(count)]
        wins[baseline] = dict(won=sum(d > 0 for d in delta), lost=sum(d < 0 for d in delta),
                              tied=delta.count(0))
    credits = {k: sum(v.values()) for k, v in by_pair.items()}
    orders = Counter(by_probe.values())
    passes = (credits["model"] >= 0.65 * count * 2 and orders[1] <= 0.30 * count * 2
              and credits["model"] - credits["pixels"] >= 0.05 * count * 2)
    return dict(pairs=count, probes=2 * count, decisions=len(answers),
                left=choices["left"], right=choices["right"], correct=sum(by_probe.values()),
                both_right=orders[2], both_wrong=orders[0], inconsistent=orders[1],
                credit_per_method=credits, model_vs_baseline_by_pair=wins, qualified=passes,
                tokens=sum(item["call"]["usage"]["completion_tokens"] for item in answers))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    root = parser.parse_args().out
    print(json.dumps(score(root / "gallery", root / "matching"), indent=2))
