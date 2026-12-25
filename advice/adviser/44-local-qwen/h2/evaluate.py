"""Verify the frozen row manifest and score the explicitly named formula controls."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re

from read import PAGES, decode, names, image, restore
from symbols import compare, tokens

ROOT = Path(__file__).resolve().parents[4]


def spans(text):
    """Split at unescaped math shifts only. Never repair truncated reference markup."""
    parts = re.split(r"(?<!\\)\$", text)
    if len(parts) % 2 == 0:
        raise ValueError("Unpaired dollar sign")
    return parts[1::2]


def clean_boundary(text, kind):
    """No other visible material beyond shorthand and separator punctuation."""
    outside = re.split(r"(?<!\\)\$", text)[::2]
    return (not any(x.strip(" ~,.;:!?-—\t") for x in outside)
            and (kind not in ("F", "M") or bool(spans(text))))


def references(root, pages=PAGES):
    records = {}
    for p in pages:
        if p not in PAGES:
            raise ValueError("Page outside formula development set")
        source = root / f"p{p:03d}.tsv"
        for n, line in enumerate(source.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip() or line.startswith(("#", "line\t")):
                continue
            index, kind, value, conf, *_ = line.split("\t")
            key = p, int(index)
            if (key in records or key[1] not in range(PAGES[p]) or kind not in {"F", "S", "M", "X"}
                    or conf not in {"H", "M", "L"}):
                raise ValueError(f"Unexpected reference at {p} line {n}")
            try:
                records[key] = (kind, conf, spans(value), clean_boundary(value, kind))
            except ValueError as exc:
                raise ValueError(f"{p} line {n}: {exc}") from exc
    return records


def verify(data, run):
    raw = (run / "frozen.json").read_bytes()
    if sha256(raw).hexdigest() != (run / "answers.sha256").read_text().split()[0]:
        raise ValueError("Frozen answer digest mismatch")
    rows = decode(raw)
    arms = {r.get("arm", "original") for r in rows}
    if len(arms) != 1 or not arms <= {"original", "at", "large"}:
        raise ValueError("Mixed or unknown presentation arms")
    arm, = arms
    for result, key in zip(rows, names(), strict=True):
        if (result["page"], result["row"]) != key or result["digest"] != sha256(image(data, *key)).hexdigest():
            raise ValueError("Row or image mismatch")
        if result.get("failure") == "truncated_twice":
            digest = result["digest"]
            failure = decode((run / f"failures/{digest}.json").read_bytes())
            if (result["call"] is not None or result["expressions"] != [] or
                    failure != {"digest": digest, "arm": arm, "limit": 2048} or
                    not (run / f"retries/{digest}.json").is_file()):
                raise ValueError("Unexpected missing reply")
            continue
        digest = result["call"]["sha256"]
        record = decode((run / f"requests/{digest}.json").read_bytes())
        if record["sha256"] != digest or restore(record["answer"]["expressions"], arm) != result["expressions"]:
            raise ValueError("Mismatched cache record")
    return rows


def summary(rows, refs):
    tables = defaultdict(Counter)
    unlabelled = 0
    for row in rows:
        key = row["page"], row["row"]
        if key not in refs:
            unlabelled += 1
            continue
        kind, conf, expected, clean = refs[key]
        measured = compare(expected, row["expressions"], count_invalid=True)
        labels = ["all", "kind_" + kind, "confidence_" + conf, "page_" + str(key[0])]
        labels.append("clean_boundary" if clean else "unclear_boundary")
        if kind == "F" and conf == "H":
            labels.append("formula_high")
        if not expected:
            labels.append("empty_reference")
        for label in labels:
            tables[label].update(measured)
    return dict(strips=len(rows), unlabelled=unlabelled, totals=dict(tables))


def evaluate(data, run):
    rows = verify(data, run)
    refs = references(ROOT / "annotations/formulas")
    result = summary(rows, refs)
    result["invalid_expressions"] = sum(not tokens(s) for r in rows for s in r["expressions"])
    result["invalid_on_scored_rows"] = sum(not tokens(s) for r in rows
                                           if (r["page"], r["row"]) in refs for s in r["expressions"])
    result["nonprinting_expressions"] = sum(not s.isprintable() for r in rows
                                           if (r["page"], r["row"]) in refs for s in r["expressions"])
    result["retries"] = len(list((run / "retries").glob("*.json")))
    result["failures"] = sum("failure" in r for r in rows)
    result["output_tokens"] = sum(row["call"]["usage"]["completion_tokens"] for row in rows if row["call"])
    return result


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(evaluate(args.data, args.out), indent=2, sort_keys=True))
