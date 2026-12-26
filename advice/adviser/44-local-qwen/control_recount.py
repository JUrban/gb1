"""Cross-check image-control edits using only sealed picks, data rows and a second distance implementation."""
from argparse import ArgumentParser
from collections import Counter
import hashlib
import json
from pathlib import Path

RUNS = ((3, 4), (26, 27, 28), (55, 56), (60,), (103, 104, 105, 106, 107, 108), (114, 115))


def distance(a, b):
    row = list(range(len(b)+1))
    for i, x in enumerate(a):
        prev, row = row, [i+1]
        for j, y in enumerate(b):
            row.append(min(row[j]+1, prev[j+1]+1, prev[j]+(x != y)))
    return row[-1]


def accepted(picks):
    if len(picks) != 2 or set(picks) != {False, True}:
        raise ValueError("Both orders required")
    return picks[False] == "B" and picks[True] == "A"


def sealed(folder):
    raw = (folder/"frozen.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != (folder/"answers.sha256").read_text().split()[0]:
        raise ValueError("Unsealed answers")
    return json.loads(raw)


def recount(packet, out, data):
    raw = (packet/"contests.json").read_bytes()
    if json.loads((packet/"sealed.json").read_bytes()) != {"sha256":hashlib.sha256(raw).hexdigest()}:
        raise ValueError("Unsealed rows")
    items = json.loads(raw)
    rows = {(r["page"], r["row"]): r for r in items}
    replies = sealed(out)
    by_row = {}
    for r in replies:
        key = r["page"], r["row"]
        arm, order = r["condition"], r["reverse"]
        if type(order) is not bool or arm not in ("image", "rotated"):
            raise ValueError("Unexpected arm")
        c = rows[key]["contests"][0]
        if r["index"] != c["i"] or (r["source"] == key[1]) != (arm == "image"):
            raise ValueError("Changed source")
        pair = by_row.setdefault((key, arm), {})
        if order in pair:
            raise ValueError("Duplicate pick")
        if not r["call"]:
            pick = None
        else:
            rec = json.loads((out/"requests"/(r["call"]["sha256"]+".json")).read_bytes())
            pick = rec["answer"]["pick"]
            if pick not in ("A", "B", "X"):
                raise ValueError("Invalid pick")
        pair[order] = pick
    if len(by_row) != 340 or len(replies) != 680 or len(items) != len(rows):
        raise ValueError("Wrong length")
    stats = Counter()
    by_run = []
    for group in RUNS:
        saved = 0
        for p in group:
            page = json.loads((data/f"cv/a1_lmb/p{p:03d}.json").read_bytes())
            for line in page["lines"]:
                ref = (line.get("text") or "").split()
                if not ref or line.get("approx"):
                    continue
                key = p, line["line"]
                base = rows[key]["words"]
                first = distance(ref, base)
                stats.update(scored=1, tokens=len(ref), baseline=first)
                for arm in ("image", "rotated"):
                    text = base.copy()
                    if rows[key]["contests"] and accepted(by_row[key, arm]):
                        c = rows[key]["contests"][0]
                        text[c["i"]] = c["rival"]
                        stats[arm+"_changes"] += 1
                    errors = distance(ref, text)
                    stats[arm] += errors
                    saved += -errors if arm == "image" else errors
        by_run.append(saved)
    report = json.loads((out/"counts.json").read_bytes())
    for arm in ("image", "rotated"):
        if (stats[arm],stats[arm+"_changes"]) != (report["scores"][arm]["errors"],report["scores"][arm]["changed"]):
            raise ValueError("Different scores")
    if [stats[x] for x in ("scored","tokens","baseline")] != [97, 545, 188] or by_run != report["decision"]["savings_by_run"]:
        raise ValueError("Different runs or baseline")
    return dict(stats, savings_by_run=by_run)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for key in ("packet", "out", "data"):
        p.add_argument("--"+key, type=Path, required=True)
    print(json.dumps(recount(**vars(p.parse_args())), indent=2))
