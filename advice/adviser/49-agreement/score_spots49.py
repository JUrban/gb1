"""Score pairs of physical rows and spellings, then examine where the signs fall."""

import argparse
import csv
import json
import tarfile
from collections import defaultdict
from pathlib import Path

from diagonal49 import PAIR
from search49 import ROOT, keep, metadata, words
from spot49 import freeze


def index(pg):
    rows = defaultdict(list)
    with (ROOT / "transcription/occurrences.tsv").open() as fp:
        for rec in csv.DictReader(fp, delimiter="\t"):
            p, r, i = (int(rec[k]) for k in ("page", "line", "word"))
            if pg.get(p, -1) < 2 or not keep((p, r)) or rec["alignment"] != "hand":
                continue
            x, _, u, _ = map(int, rec["bbox"].split(","))
            rows[p, r].append((i, rec["norm"], x, u))
    if len(rows) != 560:
        raise ValueError("index size")
    return rows


def archive2(pg):
    with (
        tarfile.open(ROOT / "reports/correct_a1_lmb_text_v1.tar.gz") as a,
        tarfile.open(ROOT / "reports/correct_a1_lmb_look_v1.tar.gz") as c,
    ):
        text = json.load(a.extractfile("a1_lmb/score_opus_f2.json"))["rows"]
        look = json.load(c.extractfile("score_look_opus_f2.json"))["rows"]
    out = {}
    for t, l in zip(text, look, strict=True):
        k = tuple(t["key"])
        if (
            pg.get(k[0]) != 2
            or k in out
            or any(t[j] != l[j] for j in ("key", "ref", "first"))
        ):
            raise ValueError("unpaired fold 2")
        if keep(k):
            out[k] = {
                tag: words(s)
                for tag, s in (
                    ("ref", t["ref"]),
                    ("first", t["first"]),
                    ("text", t["strict"]),
                    ("image", l["strict"]),
                )
            }
    return out


def hits(rows, offers, method, threshold):
    pairs = set()
    targets = {(k, w) for k in rows for _, w, _, _ in rows[k] if w in PAIR}
    occ = {(k, i) for k in rows for i, w, _, _ in rows[k] if w in PAIR}
    found = set()
    unplaced = blank = roman = rival = 0
    n = 0
    multi = 0
    for d in offers:
        k = tuple(d["key"])
        if k not in rows or d["cosine"] < threshold:
            continue
        n += 1
        w = d[method]
        pairs.add((k, w))
        positions = {(k, i) for i, t, x, u in rows[k] if x <= d["x"] < u and t == w}
        if not positions:
            unplaced += 1
            inside = [t for _, t, x, u in rows[k] if x <= d["x"] < u]
            blank += int(inside == [""])
            roman += int(len(inside) == 1 and inside[0] in {"i", "ii", "iii", "iv"})
            rival += int(bool(set(inside) & set(PAIR)))
        if len(positions) > 1:
            multi += 1
        found |= positions
    return {
        "rows": len(rows),
        "target": len(targets),
        "predicted": len(pairs),
        "correct": len(targets & pairs),
        "positions": len(occ),
        "positions_covered": len(found),
        "components": n,
        "outside": unplaced,
        "outside_empty_norm": blank,
        "outside_i_to_iv": roman,
        "outside_other_label_of_pair": rival,
        "ambiguous": multi,
    }


def comparison(data, readings, rows):
    keys = set(readings) & set(rows)

    def pairs(tag):
        return {(k, w) for k in keys for w in readings[k][tag] if w in PAIR}

    ref = pairs("ref")
    indexed = {(k, w) for k in keys for _, w, _, _ in rows[k] if w in PAIR}
    pred = {
        (tuple(d["key"]), d["local"]) for d in data["offers"] if tuple(d["key"]) in keys
    }
    out = {
        "rows": len(keys),
        "ref": len(ref),
        "index_difference": len(ref ^ indexed),
        "predicted": len(pred),
        "correct": len(pred & ref),
    }
    for tag in ("first", "text", "image"):
        current = pairs(tag)
        out[tag] = {
            "reader_pairs": len(current),
            "reader_correct": len(ref & current),
            "new_hits": len((pred - current) & ref),
            "new_false": len(pred - current - ref),
            "new_in_neither": len(
                {
                    k
                    for k, w in pred - current - ref
                    if not (set(readings[k]["ref"]) & set(PAIR))
                }
            ),
        }
    return out


def score(data):
    pg = metadata()
    rows = index(pg)
    offers = data["offers"]
    if any(pg[d["key"][0]] < 2 or not keep(tuple(d["key"])) for d in offers):
        raise ValueError("ineligible query")
    parts = {"all": rows}
    for f in (2, 3, 4):
        parts[str(f)] = {k: v for k, v in rows.items() if pg[k[0]] == f}
    return {
        "component_count": data["components"],
        "with_context": data["with_context"],
        "detected": len(offers),
        "by_fold": {
            tag: {
                str(t): {
                    m: hits(sample, offers, m, t) for m in ("local", "zero", "shape")
                }
                for t in (0.98, 0.99)
            }
            for tag, sample in parts.items()
        },
        "archive": comparison(data, archive2(pg), rows),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("census", type=Path)
    ap.add_argument("frozen", type=Path)
    opt = ap.parse_args()
    s = opt.frozen.read_text(encoding="utf8")
    if s != freeze(opt.census):
        raise ValueError("detector replay failed")
    print(json.dumps(score(json.loads(s)), indent=2))
