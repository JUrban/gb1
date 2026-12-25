"""Score paired continuation answers only after freezing and offline request replay."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from fold1 import bootstrap, prepared, require
from next_pages import ARMS, RUNS, TARGETS, contents, eligible, records
from next_read import Client, read
from qwen_local import decode
from score import formula_edits, load_page, parse_answers, word_edits
from summary import compare, performance


def verify(root, data):
    frozen = decode((root / "frozen.json").read_bytes())
    require(len(frozen) == len(TARGETS) * len(ARMS), "Incomplete freeze")
    read(root, Client(replay=True))
    raw, hashes = {}, {}
    for p, rows, digest in records(data):
        raw[p], hashes[str(p)] = rows, digest
    require(hashes == decode((root / "sources.json").read_bytes()), "Changed recogniser sources")
    for path, body in contents(raw):
        require((root / path).read_bytes() == body, "Different study input")
    answers, usage = {}, {}
    for arm in ARMS:
        folder = root / arm / "passes/text"
        usage[arm] = performance(folder, TARGETS)
        usage[arm]["retries"] = len(list((folder / "local/retries").glob("*.json")))
        pages = {}
        for p in TARGETS:
            name = f"p{p:03d}"
            obj = decode((folder / f"answers/{name}.json").read_bytes())
            pages[p] = load_page(obj, p, arm), frozen[f"{arm}/{name}"]
        valid = {(p, i) for p in TARGETS for i in eligible(prepared(p, raw[p]), p)}
        answers[arm] = parse_answers(pages, "text", valid)[0]
    return raw, answers, usage


def paired(first, far, near, ends):
    totals = {}
    deltas, sizes = [], []
    for group in RUNS:
        keys = [k for k in first if k[0] in group]
        deltas.append(sum(far[k] - near[k] for k in keys))
        sizes.append(sum(ends[k][0] for k in keys))
    for k in (False, True):
        base, result = ({key: v for key, v in table.items() if ends[key][1] == k} for table in (far, near))
        totals["last_five" if k else "earlier"] = dict(rows=len(base), far=sum(base.values()),
                                                      near=sum(result.values()), **compare(base, result))
    diff = compare(far, near)
    vs_first = compare(first, near)
    return dict(near_vs_far=diff, near_vs_first=vs_first, far_vs_first=compare(first, far),
                by_position=totals, saved_by_run=deltas, tokens_by_run=sizes,
                ci95_wer_points=bootstrap(deltas, sizes),
                qualified=(diff["saved"] >= 5 and vs_first["saved"] >= 10 and
                           sum(d > 0 for d in deltas) > sum(d < 0 for d in deltas)))


def report(raw, answers):
    pages, errors, ends, formulas = {}, {}, {}, Counter()
    for p in TARGETS:
        counts = Counter()
        tail = eligible(prepared(p, raw[p]), p)[-5:]
        for line in raw[p]:
            ref = line.get("text") or ""
            if not ref.strip() or line.get("approx"):
                continue
            key = p, line["line"]
            first = line.get("lm_text") or ""
            ends[key] = (len(ref.split()), line["line"] in tail)
            counts.update(rows=1, tokens=len(ref.split()))
            readings = {"first": first}
            for arm in ARMS:
                for stage in ("strict", "best"):
                    name = f"{arm}_{stage}"
                    hyp = answers[arm].get(key, {}).get(stage, first)
                    readings[name] = hyp
                    edits = formula_edits(first, hyp)
                    formulas.update({name + "_" + k: v for k, v in edits.items()})
            for name, value in readings.items():
                n = word_edits(ref, value)["total"]
                counts[name] += n
                errors.setdefault(name, {})[key] = n
        pages[p] = counts
    contrasts = {stage: paired(errors["first"], errors[f"far_{stage}"], errors[f"near_{stage}"], ends)
                 for stage in ("strict", "best")}
    return dict(total=sum(pages.values(), Counter()), pages=pages, formula_edits=formulas, comparisons=contrasts)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    args = parser.parse_args()
    raw, answers, usage = verify(args.out, args.data)
    results = dict(**report(raw, answers), usage=usage)
    from qwen_local import save_new
    save_new(args.out / "counts.json", results)
    print(json.dumps(results["total"], indent=2))
