"""Counts after freezing. The context comparison cannot open insertion predictions."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json

import editdistance

from optical import proposals, WEIGHTS
from next_pages import RUNS, require
from next_score import verify
from qwen_local import decode, encoded
from summary import compare


def frozen(dest, name, source):
    content = (dest / name).read_bytes()
    checks = [(Path(p).name, h) for h, p in (r.split(maxsplit=1) for r in
              (dest / "answers.sha256").read_text().splitlines())]
    require([h for p, h in checks if p == name] == [sha256(content).hexdigest()], "Bad freeze")
    data = decode(content)
    require(data["checkpoint"] == WEIGHTS and data["source_sha256"] ==
            sha256((source / "frozen.json").read_bytes()).hexdigest(), "Changed optical source")
    rows = {(r["page"], r["row"]): r for r in data["rows"]}
    require(len(rows) == len(data["rows"]) == 213, "Unexpected optical rows")
    return rows


def validated(source, data, dest):
    rows = frozen(dest, "context.json", source)
    choices, rotated = proposals(source)
    require(rows.keys() == rotated.keys(), "Different rotation")
    for (p, i), row in rows.items():
        fp = data / f"lines/p{p:03d}/l{i:02d}.png"
        require(sha256(fp.read_bytes()).hexdigest() == row["image_sha256"] and
                row["control"] == rotated[p, i][1], "Different optical input")
        near, far = choices[p, i]
        require(sha256(encoded((near, far))).hexdigest() == row["input_sha256"], "Changed answers")
        for arm in ("actual", "rotated"):
            require((near == far and arm not in row) or
                    (near != far and row[arm] in ("near", "far")), "Missing or unexpected decision")
    raw, answers, _ = verify(source, data)
    refs, baseline = {}, {}
    for p, lines in raw.items():
        for r in lines:
            k = p, r["line"]
            if k not in choices:
                continue
            first = (r.get("lm_text") or "").split()
            text = [" ".join(answers[a].get(k, {}).get("strict", " ".join(first)).split())
                    for a in ("near", "far")]
            require(choices[k] == tuple(text), "Mismatch with offline replay")
            if (r.get("text") or "").strip() and not r.get("approx"):
                refs[k] = r["text"].split()
                baseline[k] = first
    require((len(refs), sum(map(len, refs.values()))) == (97, 545), "Unexpected reference support")
    return rows, choices, refs, baseline


def context_report(rows, choices, refs, baseline):
    methods = ["first", "near", "far", "actual", "rotated", "fallback", "oracle"]
    errors = {m: {} for m in methods}
    for k, ref in refs.items():
        pair = dict(zip(("near", "far"), choices[k]))
        row = rows.get(k, {})
        pair["first"] = " ".join(baseline[k])
        for arm in ("actual", "rotated"):
            pair[arm] = pair[row.get(arm, "near")]
        pair["fallback"] = pair["first"] if "actual" in row else pair["near"]
        for m, text in pair.items():
            errors[m][k] = editdistance.eval(ref, text.split())
        errors["oracle"][k] = min(errors["near"][k], errors["far"][k])
    totals = {m: sum(d.values()) for m, d in errors.items()}
    require([totals[m] for m in methods[:3]] == [201, 188, 184], "Wrong baseline")
    rivals = ["near", "far", "rotated", "fallback", "first"]
    paired = {m: compare(errors[m], errors["actual"]) for m in rivals}
    return dict(word_errors=totals, eligible=len(rows), scored=len(refs), tokens=sum(map(len, refs.values())),
                differences_all=sum("actual" in r for r in rows.values()),
                differences_scored=sum(k in refs and "actual" in r for k, r in rows.items()),
                actual_vs=paired, qualified=min(paired[m]["saved"] for m in ("far", "rotated")) >= 2,
                run_errors=[dict(pages=list(g), errors={m: sum(v for (p, _), v in e.items() if p in g)
                            for m, e in errors.items()}) for g in RUNS])


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for key in ("source", "data", "out"):
        parser.add_argument("--"+key, type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(context_report(*validated(args.source, args.data, args.out)), indent=2))
