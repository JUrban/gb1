"""Freeze cross-fold optical proposals on the 1929/30 development archive."""

import argparse
import json
import sys
import tarfile
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
from score1927 import words

RESERVED = {25, 45, 64, 85, 91, 113}


def keep(row):
    return row[0] not in {32, 33, 58, 59} and row != (22, 20)


def metadata():
    info = json.loads((ROOT / "config/folds.json").read_text())
    pg = {p: f["fold"] for f in info["folds"] for p in f["pages"]}
    if (
        set(info["test_pages_excluded"]) != RESERVED
        or set(pg) & RESERVED
        or len(pg) != 113
    ):
        raise ValueError("fold membership")
    return pg


def archive(*, scoring=False):
    pg = metadata()
    cases, refs = {}, {}
    with (
        tarfile.open(ROOT / "reports/correct_a1_lmb_text_v1.tar.gz") as text,
        tarfile.open(ROOT / "reports/correct_a1_lmb_look_v1.tar.gz") as look,
    ):
        for f, n in enumerate((186, 165)):

            def rows(arc, filename, n=n):
                data = json.load(arc.extractfile(filename))["rows"]
                if len(data) != n:
                    raise ValueError("archive row count")
                return data

            a = rows(text, f"a1_lmb/score_opus_f{f}.json")
            b = rows(text, f"a1_lmb/score_sonnet_f{f}.json")
            c = rows(look, f"score_look_opus_f{f}.json")
            for left, right, last in zip(a, b, c, strict=True):
                key = tuple(left["key"])
                if (
                    pg[key[0]] != f
                    or key in cases
                    or any(
                        left[k] != right[k] or left[k] != last[k]
                        for k in ("key", "first")
                    )
                ):
                    raise ValueError("unpaired readings")
                if not keep(key):
                    continue
                cases[key] = {
                    "fold": f,
                    "first": words(left["first"]),
                    "text": words(left["strict"]),
                    "sonnet": words(right["strict"]),
                    "image": words(last["strict"]),
                }
                if scoring:
                    if not left["ref"] == right["ref"] == last["ref"]:
                        raise ValueError("unpaired references")
                    refs[key] = words(left["ref"])
    return cases, refs


def eligible(w):
    return len(w) >= 3 and w.isalpha()


def vote(ranks):
    """Descending (page, row, word, spelling, cosine) on all donor cuts."""
    pages = set()
    votes = []
    for hit in ranks:
        p = hit[0]
        if p in pages:
            continue
        votes.append(hit)
        pages.add(p)
        if len(votes) == 3:
            break
    if len(votes) != 3:
        raise ValueError("too few pages")
    word, count = Counter(v[3] for v in votes).most_common(1)[0]
    if count < 2 or not eligible(word):
        return None
    return {
        "word": word,
        "strength": round([v[4] for v in votes if v[3] == word][1], 10),
        "donors": votes,
    }


def units(x):
    size = np.linalg.norm(x, axis=1)
    if not np.isfinite(size).all() or (size <= 0).any():
        raise ValueError("bad features")
    return x / size[:, None]


def rotate(cases, sizes):
    targets = {}
    for f in sorted({r["fold"] for r in cases.values()}):
        ids = sorted(
            (k for k, v in cases.items() if v["fold"] == f), key=lambda k: (sizes[k], k)
        )
        if len(ids) < 2:
            raise ValueError("singleton rotation")
        targets.update(zip(ids, ids[1:] + ids[:1], strict=True))
    return targets


def offer(votes, left, right):
    taken = set(left) | set(right)
    valid = [v for v in votes if v["word"] not in taken]
    return min(valid, key=lambda v: (-v["strength"], v["component"]), default=None)


def optical(cases, gallery, census):
    pg = metadata()
    with np.load(gallery) as a:
        g = a["keys"].tolist()
        names = a["names"].tolist()
        x = units(a["x"].astype(float))
    if (
        len(g) != 4670
        or sorted(set(map(tuple, g))) != list(map(tuple, g))
        or any(p not in pg for p, _, _ in g)
    ):
        raise ValueError("gallery keys")
    if any(words(w) != [w] for w in names):
        raise ValueError("word spelling")
    with np.load(census) as a:
        k = a["keys"]
        if len(k) != 50148 or len(set(k[:, 0])) != 119 or set(k[:, 0]) & RESERVED:
            raise ValueError("photo inventory")
        take = [i for i, (p, r, t, *_) in enumerate(k) if t == 1 and (p, r) in cases]
        keys = k[take, :4].tolist()
        query = units(a["x"][take].astype(float))
    if len(set(map(tuple, keys))) != len(keys):
        raise ValueError("duplicate component")
    sizes = Counter((p, r) for p, r, _, _ in keys)
    decoy = rotate(cases, sizes)
    votes = {k: [] for k in cases}
    coverage = {}
    for f in (0, 1):
        selected = [i for i, (p, r, w) in enumerate(g) if keep((p, r)) and pg[p] != f]
        pages_per_word = Counter(w for w, _ in {(names[i], g[i][0]) for i in selected})
        coverage[f] = sorted(
            w for w, count in pages_per_word.items() if count >= 2 and eligible(w)
        )
        donors = x[selected]
        rows = [i for i, (p, *_) in enumerate(keys) if pg[p] == f]
        for start in range(0, len(rows), 64):
            js = rows[start : start + 64]
            for j, s in zip(js, query[js] @ donors.T, strict=True):
                p, r, _, cc = keys[j]
                ranks = (
                    [*g[selected[i]], names[selected[i]], float(s[i])]
                    for i in np.argsort(-s, kind="stable")
                )
                v = vote(ranks)
                if v:
                    votes[p, r].append(dict(component=cc, **v))
    out = []
    for k, d in sorted(cases.items()):
        rec = dict(
            key=list(k), **d, components=sizes[k], decoy=list(decoy[k]), votes=votes[k]
        )
        for method, source in (("ink", k), ("control", decoy[k])):
            rec[method] = {
                side: offer(votes[source], d[side], d["sonnet"])
                for side in ("text", "image")
            }
        out.append(rec)
    return {"records": out, "coverage": coverage}


def snapshot(cases, gallery, census):
    return (
        json.dumps(
            optical(cases, gallery, census),
            sort_keys=True,
            ensure_ascii=False,
            allow_nan=False,
        )
        + "\n"
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("gallery", type=Path)
    ap.add_argument("census", type=Path)
    ap.add_argument("out", type=Path)
    opt = ap.parse_args()
    if opt.out.resolve().is_relative_to(ROOT):
        raise ValueError("use a private location outside the checkout")
    data, _ = archive()
    blob = snapshot(data, opt.gallery, opt.census)
    with opt.out.open("x", encoding="utf8") as fp:
        fp.write(blob)
    print(len(data), "development rows frozen")
