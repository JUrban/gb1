"""One retrospective page check, using only hand-boxed examples from that page."""

import json
import sys
from itertools import product
from pathlib import Path

import cv2

from audit66 import sources
from inverse66 import ROOT, analyze, edits, inverse, logic, select

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "64-replacement"))
from signs64 import chamfer, from_original, points

# Rectified p.22, measured relative to (145, 861), upper limits exclusive.
# Four A and four B from .07-.12. All four C are from .09.
BOX = {
    "A07": (277, 77, 375, 152),
    "A08": (258, 179, 348, 237),
    "A10": (841, 451, 929, 511),
    "A12": (382, 631, 474, 688),
    "B07": (440, 75, 501, 141),
    "B08": (1566, 170, 1630, 238),
    "B10": (602, 442, 660, 512),
    "B11": (830, 548, 891, 611),
    "C09a": (540, 262, 588, 325),
    "C09b": (905, 256, 956, 322),
    "C09c": (1398, 276, 1457, 339),
    "C09d": (1711, 279, 1761, 351),
    "?": (1392, 632, 1452, 698),
}


def observe():
    records = json.loads((ROOT / "annotations/pages_manifest.json").read_text())
    rec = next(r for r in records if r["page"] == 22)
    gray = cv2.cvtColor(from_original(rec), cv2.COLOR_RGB2GRAY)[861:, 145:]
    patches = {k: gray[t:b, l:r] for k, (l, t, r, b) in BOX.items()}
    results = {}
    for frac in (0.35, 0.5, 0.65):
        xy = {k: points(v, frac) for k, v in patches.items()}
        gallery = [i for i in xy if i != "?"]

        def compare(i, gallery=gallery, xy=xy):
            return {
                c: min(
                    (round(chamfer(xy[i], xy[j]), 6), j)
                    for j in gallery
                    if j[0] == c and i != j
                )
                for c in "ABC"
            }

        errors = {}
        for i in gallery:
            distances = compare(i)
            if any(
                v[0] <= distances[i[0]][0] for k, v in distances.items() if k != i[0]
            ):
                errors[i] = distances
        results[str(frac)] = {"nearest": compare("?"), "control_errors_or_ties": errors}
    return results


def recover(tex):
    # Also allow a transcription that introduced a previously unseen letter.
    broad = [
        e
        for e in edits(tex, True)
        if analyze(e.text)[1:] == (True, True)
        and (e.kind == "letter" or e in inverse(tex))
    ]

    def show(options):
        return {
            e.site: sorted(x.answer for x in options if x.site == e.site)
            for e in options
        }

    return {
        "replant": show(inverse(tex)),
        "broader": show(broad),
        "inspect": select(broad),
    }


def role():
    # Which interpretations of the equivalence sign survive each IV.3?
    # IV.1 and IV.2 require both implications when the sign holds.
    # Other connectives classical, no prior truth table for this sign.
    bits = (0, 1)
    ok = {k: [] for k in ("IV.1+2", "AA", "CC", "AB", "AC")}
    for row in product(bits, repeat=4):
        rel = dict(zip(product(bits, repeat=2), row, strict=True))
        if any(rel[a, b] and a != b for a, b in rel):
            continue
        name = "".join(map(str, row))
        ok["IV.1+2"].append(name)
        for x, y in ("AA", "CC", "AB", "AC"):
            if all(
                a != b or rel[d[x], d[y]]
                for a, b, c in product(bits, repeat=3)
                for d in [{"A": a, "B": b, "C": c}]
            ):
                ok[x + y].append(name)
    return ok


def separate():
    # Two distinct designated values. Arrow sees only designation,
    # but equivalence requires equality. Modus ponens preserves designation.
    values = (0, 1, 2)
    pairs = list(product(values, repeat=2))
    mat = {
        "imp": {(a, b): int(not a or bool(b)) for a, b in pairs},
        "iff": {(a, b): int(a == b) for a, b in pairs},
    }
    assert all(not (a and mat["imp"][a, b]) or b for a, b in pairs)
    rules = {"IV.1": "(A <-> B) -> (A -> B)", "IV.2": "(A <-> B) -> (B -> A)"}
    for x, y in ("AA", "CC", "AB"):
        rules[x + y] = f"(A -> B) -> ((B -> A) -> ({x} <-> {y}))"
    return {
        k: logic.matrix_taut(text, mat, {1, 2}, values) for k, text in rules.items()
    }


if __name__ == "__main__":
    (tex,) = (t for addr, _, t in sources() if addr[:2] == (22, 12))
    print(
        json.dumps(
            {
                "repairs": recover(tex),
                "scan": observe(),
                "tables": role(),
                "three_valued_failures": separate(),
            },
            sort_keys=True,
            indent=2,
        )
    )
