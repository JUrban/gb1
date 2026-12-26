"""Replay both actual shift directions on public development words."""

import json
import sys
from collections import Counter, defaultdict

from links63 import HERE, M, page, require, worker
from public63 import tokens


def make_pair(rows):
    common = {"page": "B001", "image_size": [100, 4000], "geometry_sha256": "synthetic"}
    local = dict(**common, lines=[], layers=list(worker.LAYERS))
    dip = dict(**common, stage="diplomatic", lines=[])
    for n, r in enumerate(sorted(rows, key=lambda z: z.line), 1):
        box = [0, n * 10, 100, n * 10 + 10]
        first, strict, ink, ref = (
            " ".join(tokens(t)) for t in (r.initial, r.strict, r.final, r.ref)
        )
        local["lines"].append(
            {
                "line": r.line,
                "bbox": box,
                "layout": None,
                "first": first,
                "text_pass": strict,
                "image_pass": ink,
                "final_ink": ink,
                "final": ink,
                "tokens": [
                    {"text": w, "formula": False, "struck": False, "cls": "H"}
                    for w in ink.split()
                ],
            }
        )
        dip["lines"].append(
            {
                "id": n,
                "rows": [r.line],
                "bbox": box,
                "role": "body",
                "text": ref,
                "confidence": "high",
            }
        )
    return local, dip


def check(rows, dip):
    from visible_eval import measurements

    actual = page(rows, dip)
    ids, geometry, content = worker.bind(rows, dip, M)
    lines = {r["line"]: r for r in rows["lines"]}
    for k in ("first", "text_pass", "image_pass"):
        chunks = []
        for g in M.R.link(ids, geometry):
            reading = M.V.retain(content[i] for i in g.regions)
            local = tuple(
                tuple(
                    w for j in g.rows for w in M.C.project(lines[j][field], False).words
                )
                for field in ("first", k)
            )
            chunks.append((g, False, {"first": reading, "context": reading}, local))
        counts = measurements(chunks)
        table = actual["visible:" + k]
        require(
            counts["first"]["strict_matched"] == table["matched"], "original positions"
        )
        if len(chunks) > 1:
            old = counts["first_shifted"]
            require(
                old["astra"] == table["control_retained"]
                and old["strict_matched"] == table["next_local"],
                "baseline shift",
            )
    return actual


def replay():
    sys.path.insert(0, str(HERE.parent / "62-neighbours"))
    from source62 import load

    pages = defaultdict(list)
    for r in load():
        pages[r.page].append(r)
    result = defaultdict(Counter)
    for rows in pages.values():
        tables = check(*make_pair(rows))
        if len(rows) == 1:
            result["omitted"].update(
                pages=1, retained=tables["visible:first"]["retained"]
            )
            continue
        for stage in ("first", "text_pass", "image_pass"):
            c = tables["visible:" + stage]
            a, b = c["next_local"], c["next_region"]
            result[stage].update(
                pages=1,
                components=c["control_components"],
                retained=c["control_retained"],
                matched=c["matched"],
                next_local=a,
                next_region=b,
                equal=int(a == b),
                higher_next_local=int(a > b),
                higher_next_region=int(b > a),
                absolute_difference=abs(a - b),
            )
    return result


if __name__ == "__main__":
    print(json.dumps(replay(), sort_keys=True, indent=2))
