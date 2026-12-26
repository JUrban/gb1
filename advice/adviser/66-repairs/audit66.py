"""Public panel and aggregate-only scoring of the worker's H41 intervention."""

import argparse
import json
import re
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

from inverse66 import ROOT, analyze, editable, evaluate, inverse, logic, sl

RESERVED = {25, 45, 64, 85, 91, 113}


def sources():
    assert RESERVED == set(sl.TEST2930)
    for p in range(1, 126):
        if p in RESERVED:
            continue
        for row, layer, text, _ in sl.edition_rows(p)[0]:
            if layer == "–":
                continue
            for token, tex in enumerate(re.findall(r"\$[^$]*\$[.,;:)]*|\S+", text), 1):
                if "$" in tex:
                    yield (p, row, token), layer, tex


def trials(tex):
    """Reconcile each breaking multiset and attach the conditional probabilities."""
    changes = editable(tex)
    by = Counter((e.kind, e.text) for e in changes if not analyze(e.text)[1])
    assert by == Counter(sl.plant_variants(tex))
    kinds = Counter()
    for (k, _), n in by.items():
        kinds[k] += n
    for (k, damage), count in by.items():
        yield k, damage, count, Fraction(count, len(kinds) * kinds[k])


def rounded(d):
    return {
        key: round(float(v), 6) if isinstance(v, Fraction) else v
        for key, v in d.items()
    }


def summarize(samples):
    raw = Counter()
    weighted = Counter()
    for k, w, m in samples:
        raw["trials"] += k
        weighted["mass"] += w
        for label, value in m.items():
            raw[label] += k * value
            weighted[label] += w * value
    if not weighted:
        return {}
    mass = weighted.pop("mass")
    return {
        "raw": rounded(raw),
        "mass": round(float(mass), 6),
        "mean": rounded({k: v / mass for k, v in weighted.items()}),
    }


def natural():
    records = json.loads(
        (ROOT / "annotations/gaps2930/transcription_formulas.json").read_text()
    )["places"]
    types = defaultdict(Counter)
    for rec in records:
        assert int(rec["page"]) not in RESERVED
        reading = rec["first"]
        expert = rec["transcription"]
        a, b = (analyze(t) for t in (expert, reading))
        if a[0] is None or b[0] is None:
            status = "unparsed"
        elif a[1] and b[1]:
            status = "both true"
        elif a[1]:
            status = "only transcription true"
        elif b[1]:
            status = "only first reader true"
        else:
            status = "neither true"
        out = types[rec["kind"]]
        out[status] += 1
        out["total"] += 1
        if all((a[0], b[0])):
            out["same Boolean function"] += logic.equiv(a[0], b[0])
            out["same tree"] += a[0] == b[0]
        # Can this exact dispute be produced by H41 in either direction?
        for x, y, name in [
            (a, b, "reader as original"),
            (b, a, "transcription as original"),
        ]:
            if x[0] and not x[1] and y[1]:
                t = (
                    reading
                    if name == "reader as original"
                    else "$" + expert.strip("$") + "$"
                )
                out[name] += any(analyze(z)[0] == x[0] for k, z in sl.plant_variants(t))
    return types


def public():
    data = defaultdict(list)
    stats = Counter()
    edits = defaultdict(Counter)
    pages = set()
    distinct = set()
    locations = set()
    for address, layer, tex in sources():
        stats["tokens"] += 1
        tree, valid, eligible = analyze(tex)
        if tree is None:
            continue
        stats["parsed"] += 1
        if not eligible:
            continue
        stats["large"] += 1
        if not valid:
            continue
        stats["tautology"] += 1
        legal = editable(tex)
        if legal:
            stats["editable"] += 1
        for e in legal:
            for k in (e.kind, "all"):
                edits[k]["legal"] += 1
                edits[k]["still_true" if analyze(e.text)[1] else "fails"] += 1
        batch = list(trials(tex))
        if not batch:
            continue
        assert sum(w for _, _, _, w in batch) == 1
        stats["plantable"] += 1
        stats["plantable " + layer] += 1
        pages.add(address[0])
        distinct.add(tree)
        locations.add(address[:2])
        for kind, damage, n, mass in batch:
            result = evaluate(damage, tex, kind)
            for label in ("all", layer, kind):
                data[label].append((n, mass, result))
    assert sum(x for x, _, _ in data["all"]) == edits["all"]["fails"]
    stats.update(pages=len(pages), distinct_trees=len(distinct), rows=len(locations))
    return {
        "coverage": stats,
        "edits": edits,
        "inverse": {k: summarize(v) for k, v in data.items()},
        "disputes": natural(),
    }


def worker(records):
    """Emit no formulas, paths, page numbers or individual decisions."""
    data = defaultdict(list)
    chosen = Counter()
    seen = set()
    for rec in records:
        p = int(rec["page"].removeprefix("p"))
        if not 1 <= p <= 125 or p in RESERVED:
            raise ValueError("outside development pages")
        pc = (p, rec["token"])
        assert pc not in seen
        seen.add(pc)
        kind = rec["kind"]
        old, new = rec["original"], rec["planted"]
        assert (kind, new) in sl.plant_variants(old)
        scores = evaluate(new, old, kind)
        restored = rec["result"] == "restored"
        scores["restored"] = int(restored)
        for group in (
            "all",
            rec["layer"],
            kind,
            "ambiguous"
            if scores.get("trees", 0) > 1
            else "unique"
            if scores.get("trees", 0) == 1
            else "uncovered",
        ):
            data[group].append((1, Fraction(1), scores))
        chosen["covered_by_inverse"] += bool(inverse(new))
    return {
        "checks": chosen,
        "groups": {k: summarize(v)["raw"] for k, v in data.items()},
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--ledgerscore", type=Path, help="optional 1929/30 control ledgerscore.json"
    )
    args = ap.parse_args()
    out = (
        worker(json.loads(args.ledgerscore.read_text())["each"])
        if args.ledgerscore
        else public()
    )
    print(json.dumps(out, indent=2, sort_keys=True))
