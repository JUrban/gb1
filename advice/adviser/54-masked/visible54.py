"""Check caption counts against the archived builder inputs, including related examples."""

import json
from collections import Counter, defaultdict
from io import BytesIO

import numpy as np
from PIL import Image

from cut54 import SHEETS, ac, b, extract, git, require
from ink54 import decide
from score54 import count, first, rank, second


def captions(panel, kinds, gap):
    y = 46
    result = []
    for k in kinds:
        if k == "absent":
            result.append(0)
            y += 72
            continue
        band = np.asarray(panel)[y + 213 : y + 239]
        columns = np.flatnonzero(band.min(axis=0) < 255)
        result.append(
            0 if not len(columns) else int(1 + np.count_nonzero(np.diff(columns) > gap))
        )
        y += 273
    return result


def run():
    keys = {it["id"]: it for it in json.loads(first.source("KEY_set_a.json"))}
    labels = first.truth() | second.truth()[0]
    division = set(json.loads(second.source("set_b_word_division.json")))
    totals = Counter()
    planned = Counter()
    losses = Counter()
    rows = defaultdict(list)
    for source in (ac, b):
        manifest = json.loads(git("show", source.REV + ":" + SHEETS + "/MANIFEST.json"))
        for path, words in source.resources().items():
            group, folder, _, number = path.split("/")
            item = folder[-2:] + "-" + number[:2]
            require(group in {"set_a", "set_b", "set_c"}, "unknown source")
            planned[group] = manifest[group]["gallery_crops"]
            raw = git(
                "show",
                source.REV + ":" + SHEETS + "/" + path.replace("/items/", "/gallery/"),
            )
            with Image.open(BytesIO(raw)) as panel:
                kinds, sides = extract(panel, words)
                sizes = captions(panel, kinds, 20)
                require(
                    sizes == captions(panel, kinds, 12) == captions(panel, kinds, 30),
                    "caption gap matters",
                )
            for n, k, side in zip(sizes, kinds, sides, strict=True):
                require(
                    n <= 4 and (k != "exact" or len(side) == n),
                    "caption count discrepancy",
                )
            totals[group] += sum(sizes)
            if group == "set_a":
                for letter, num in zip("AB", sizes, strict=True):
                    loss = len(keys[item]["ex"][letter]) - num
                    require(loss >= 0, "additional example")
                    losses[loss] += 1
            kind, primary = labels[path]
            if item in division or item == "r1-19":
                continue
            bucket = (
                "control"
                if kind == "control"
                else "plant"
                if group == "set_c"
                else "dispute"
            )
            rows[bucket].append(rank(decide(sizes[1] - sizes[0]), primary))
    return {
        "planned": dict(planned),
        "visible": dict(totals),
        "losses_per_side_a": dict(losses),
        "fewer_including_related": {k: count(v) for k, v in rows.items()},
    }


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
