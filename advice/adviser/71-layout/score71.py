"""Evaluate geometry-only predictions on consecutive rows of the public development pages."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from geometry71 import HERE, ROOT, exclusive, folds, jobs, pairs, plain, predict

sys.path[:0] = [str(HERE.parent / "70-context")]
import alignfmt
import texparse
from htr.charset import fix_typos, normalize
from panel70 import load, tokens
from score70 import distance

KNOWN = {26, 42, 51}


def lexical(seq):
    return tuple(w for w in seq if w.isalpha())


def key(page, block, folder="align"):
    alignment = alignfmt.load(page, folder)
    if alignment is None:
        return {}
    out = {}
    for line, entry in alignment.items():
        spec = entry["spec"]
        if not isinstance(spec, list):
            continue
        words = {}
        for i in spec:
            t = block["tokens"][i]
            if t["k"] == "w" and not t.get("ed"):
                seq = lexical(tokens(fix_typos(normalize(t["t"]))))
                for j, word in enumerate(seq):
                    assert (i, j) not in words
                    words[i, j] = word
        if words:
            out[line] = words, entry["approx"]
    return out


def material():
    parsed = texparse.parse(ROOT / "PB-MathLog27-30.tex")
    pages = folds()
    blocks = {p: b for b in parsed for p in b["pages"] if p in pages}
    rows, refs = load()
    panel = {(r.page, r.line): r for r in rows}
    assert len(panel) == len(rows)
    return blocks, panel, refs


def crossings(order):
    """Indices of all first-row, second-row pairs placed second before first."""
    seen = set()
    out = set()
    for side, j in order:
        if side:
            seen.add(j)
        else:
            out.update((j, k) for k in seen)
    return out


def target(a, b):
    assert not a.keys() & b.keys()
    return {(i, j) for i, x in enumerate(a) for j, y in enumerate(b) if y < x}


def placement(profiles, a, b):
    gold = target(a, b)
    n, m = len(a), len(b)
    c = Counter(
        boundaries=1, comparisons=n * m, physical=len(gold), displaced=int(bool(gold))
    )
    if profiles is not None:
        c.update(overlap=1, overlap_displaced=int(bool(gold)))
        if exclusive(*profiles[:2]):
            c.update(exclusive=1, exclusive_displaced=int(bool(gold)))
    for name, args in (
        ("merge", {}),
        ("no_gaps", {"gaps": False}),
        ("no_guard", {"guard": False}),
    ):
        pred = crossings(predict(profiles, n, m, **args))
        err = len(pred ^ gold)
        c[name] = err
        if name == "merge":
            c.update(
                moved=int(bool(pred)),
                fixed=int(bool(pred) and pred == gold),
                damaged_ordinary=int(bool(pred) and not gold),
                improved=int(err < len(gold)),
                worsened=int(err > len(gold)),
                recovered=len(pred & gold),
                introduced=len(pred - gold),
                best_gate=min(err, len(gold)),
                best_overlap_gate=0 if profiles is not None else len(gold),
            )
    return c


def readings(profiles, words, ref):
    out = Counter(boundaries=1, words=len(ref))
    for name, seq in words.items():
        n, m = map(len, seq)
        old = plain(n, m)
        new = predict(profiles, n, m)

        v, w = [distance(ref, [seq[s][i] for s, i in order]) for order in (old, new)]
        out[name + "_before"] = v
        out[name + "_after"] = w
        out[name + "_moves"] = int(old != new)
        out[name + "_better"] = int(w < v)
        out[name + "_worse"] = int(w > v)
    return out


def validate(panel, refs, all_keys):
    mismatch = []
    for (p, i), row in panel.items():
        source = tuple(all_keys[p].get(i, ({}, None))[0].values())
        archived = lexical(refs[row.address])
        if len(source) != len(archived):
            raise ValueError(f"word count changed at {p}.{i}")
        if source != archived:
            mismatch.append([p, i])
    return sorted(mismatch)


def groups(p, fold, approx):
    if p in KNOWN:
        yield "known"
    else:
        yield "other"
        yield "other_approx" if approx else "other_clean"
        yield "other_f34" if fold >= 3 else "other_f012"


def report(data):
    blocks, panel, refs = material()
    pages = folds()
    keys = {p: key(p, blocks[p]) for p in pages}
    mismatch = validate(panel, refs, keys)
    metrics = defaultdict(Counter)
    bypage = defaultdict(Counter)
    replay = defaultdict(Counter)
    details = {}
    changes = {}
    pins = {rec["page"]: boxes for rec, boxes in jobs()}

    checked, warned = 0, 0
    for p, fold in sorted(pages.items()):
        use = pairs(pins[p])
        assert use == data[f"{p}.pairs"].tolist()
        if use:
            checked += 1
            warned += int(data[f"{p}.warning"])
        k = keys[p]
        alt = key(p, blocks[p], "align2")
        for i in sorted(k):
            if i + 1 not in k:
                continue
            tag = f"{p}.{i:02}"
            assert 0 <= i < i + 1 < len(pins[p])
            prof = None
            if i in use:
                prof = (data[f"{p}.{i}"], data[f"{p}.{i + 1}"], int(data[f"{p}.scale"]))
            (a, u), (b, v) = k[i], k[i + 1]
            c = placement(prof, a, b)
            for g in groups(p, fold, u or v):
                metrics[g].update(c)
            if p not in KNOWN:
                bypage[p].update(c)
            if c["moved"] or c["displaced"]:
                match = (
                    None
                    if not alt
                    else all(
                        j in alt and list(alt[j][0]) == list(k[j][0])
                        for j in (i, i + 1)
                    )
                )
                details[tag] = [
                    int(u or v),
                    len(a),
                    len(b),
                    int(prof is not None),
                    c["physical"],
                    c["merge"],
                    c["no_gaps"],
                    c["no_guard"],
                    match,
                ]
            if not all((p, j) in panel for j in (i, i + 1)):
                continue
            rr = [panel[p, j] for j in (i, i + 1)]
            # The archived key predates a few spelling fixes. Keep its spellings.
            keyed = [
                (idx, w)
                for line, r in zip((a, b), rr)
                for idx, w in zip(line, lexical(refs[r.address]), strict=True)
            ]
            ref = [w for _, w in sorted(keyed)]
            words = {
                name: [lexical(getattr(r, name)) for r in rr]
                for name in ("first", "text", "final")
            }
            result = readings(prof, words, ref)
            replay["known" if p in KNOWN else "other"].update(result)
            if any(result[name + "_moves"] for name in words):
                changes[tag] = {
                    name: [result[name + "_before"], result[name + "_after"]]
                    for name in words
                    if result[name + "_moves"]
                }
    deltas = [v["physical"] - v["merge"] for v in bypage.values()]
    return {
        "pages": len(pages),
        "pages_with_overlap": checked,
        "warning_pages": warned,
        "archived_spellings_differ": mismatch,
        "archived_rows": len(panel),
        "order": metrics,
        "replay": replay,
        "replay_changes": changes,
        "primary_pages": {
            "pages": len(deltas),
            "better": sum(d > 0 for d in deltas),
            "worse": sum(d < 0 for d in deltas),
            "omit_one_net": [sum(deltas) - max(deltas), sum(deltas) - min(deltas)],
        },
        "detail_columns": [
            "approx",
            "first_count",
            "second_count",
            "overlap",
            "physical",
            "merge",
            "no_gaps",
            "no_guard",
            "align2_same_ids",
        ],
        "moved_or_displaced": details,
    }


if __name__ == "__main__":
    with np.load(Path(sys.argv[1]), allow_pickle=False) as data:
        print(json.dumps(report(data), indent=2, sort_keys=True))
