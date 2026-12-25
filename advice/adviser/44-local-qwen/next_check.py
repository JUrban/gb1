"""Cross-check the frozen scores via the repository's paired scorer and answer loader."""
from argparse import ArgumentParser
import json
from pathlib import Path

from next_pages import TARGETS, ARMS
from correct import load_answers
from htr.charset import normalize
from htr.paired import lines_of, counts


def check(root, data):
    if not (root / "frozen.json").is_file():
        raise ValueError("Missing freeze")
    expected = json.loads((root / "counts.json").read_bytes())
    inputs = lines_of(data / "cv/a1_lmb", TARGETS)
    predictions = {}
    for arm in ARMS:
        outputs, bad = load_answers([root / arm / "passes/text/answers"])
        if bad:
            raise ValueError("Unreadable answers")
        predictions[arm] = outputs
    totals = {}
    for p in TARGETS:
        values = {k: 0 for k in ("rows", "tokens", "first", "near_strict", "near_best", "far_strict", "far_best")}
        for key, row in inputs.items():
            if key[0] != p:
                continue
            ref, first = row["text"], row.get("lm_text") or ""
            values["rows"] += 1
            _, _, errors, tokens = counts(ref, first)
            values["tokens"] += tokens
            values["first"] += errors
            for arm in ARMS:
                response = predictions[arm].get(key, {})
                for stage in ("strict", "best"):
                    reading = normalize(response.get(stage) or response.get("strict") or first)
                    values[f"{arm}_{stage}"] += counts(ref, reading)[2]
        saved = expected["pages"][str(p)]
        for field, value in values.items():
            if saved.get(field, 0) != value:
                raise ValueError(f"{field} mismatch on {p}")
            totals[field] = totals.get(field, 0) + value
    if totals != expected["total"]:
        raise ValueError("Overall mismatch")
    print(json.dumps(totals, sort_keys=True))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    args = parser.parse_args()
    check(args.out, args.data)
