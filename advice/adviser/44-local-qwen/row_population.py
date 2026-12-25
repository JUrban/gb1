"""Cross-tabulate text targets and tokens eligible for calibration on a raw first pass."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import re

from transfer import decode, require
from edition.machine import FORMULA, PUNCT

LETTER = re.compile("[a-zäöü]", re.I)


def kind(token):
    """Describe the exact token boundaries consumed by machine.words_of."""
    if token == FORMULA or not token.strip(PUNCT):
        return "fixed"
    if LETTER.search(token):
        return "target_letter"
    if all(c in PUNCT + FORMULA for c in token):
        return "formula_punctuation" if token.count(FORMULA) == 1 else "multiple_formulas"
    if any(c.isdigit() for c in token):
        return "digits"
    return "other"


def table(rows):
    c = Counter()
    for r in rows:
        require(not r.get("corrected"), "requires an uncorrected first pass")
        best = r.get("nbest") or []
        text = (r.get("lm_text") or "").strip()
        require(text == (best[0]["text"].strip() if best else ""), "different first and top beam")
        target = bool(LETTER.search(text))
        tokens = [kind(t) for t in text.split()]
        scored = [k for k in tokens if k != "fixed"]
        c.update(proposals=1, targets=int(target), eligible_rows=int(bool(scored)),
                 eligible_tokens=len(scored), fixed_tokens=len(tokens)-len(scored))
        c.update("tokens_"+k for k in scored)
        if not target:
            group = ("empty" if not tokens else "fixed" if not scored else
                     scored[0] if len(set(scored)) == 1 else "mixed")
            c["context_"+group] += 1
            if scored:
                c["eligible_context_rows"] += 1
                c["eligible_context_tokens"] += len(scored)
    require(c["eligible_rows"] == c["targets"] + c["eligible_context_rows"], "lost target")
    require(c["proposals"] == c["targets"]+sum(v for k, v in c.items() if k.startswith("context_")),
            "lost context row")
    return c


def fold0(data, check=False):
    from next_pages import records, TARGETS
    rows = [r for p, items, _ in records(data) if p in TARGETS for r in items]
    result = table(rows)
    if check:
        from edition import machine
        from transfer import ROOT
        from unittest.mock import patch
        cal = decode((ROOT/"config/calibration_a1.json").read_bytes())
        require(cal["method"] == "logistic", "unexpected calibration")
        # Only check membership. No lookup of training transcripts and no probability claims.
        for n in (0, 10**9):
            counts = {t.strip(PUNCT): n for r in rows for t in (r["lm_text"] or "").split()}
            with patch.object(machine, "train_counts", return_value=counts):
                for r in rows:
                    sample = [w for w in machine.words_of(r, cal) if w["p"] < 1]
                    require([w["tok"] for w in sample] == [
                        t for t in (r["lm_text"] or "").split() if kind(t) != "fixed"],
                        "different eligible population")
    return result


def notebook(run):
    from notebook_panels import positions, geometry
    from reader_ledger import checked
    expected = decode(Path(__file__).with_name("notebook-panels.json").read_bytes())
    require(geometry(run) == expected, "different 1934 geometry")
    pages = decode((run/"pages.json").read_bytes())
    require(len(pages) == 63, "need original 1934 manifest")
    names = [entry["name"] for entry in pages]
    require(len(set(names)) == len(names) and all(n and Path(n).name == n for n in names),
            "invalid position mapping")
    def read(i):
        record = decode(checked(run, Path("readings")/(names[i-1]+".json")).read_bytes())
        proposals = decode(checked(run, Path("lines")/(names[i-1]+".json")).read_bytes())["lines"]
        require([r["line"] for r in record["lines"]] == [r["line"] for r in proposals],
                "different proposal order")
        return record["lines"]
    by_pos = {i: read(i) for i in positions(())}
    def report(indices):
        return table(row for i in indices for row in by_pos[i])
    return dict(all=report(positions(())), first_41=report(range(1, 42)), alice_61=report(positions({24, 42})))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument("--fold0", type=Path, help="1929/30 development data directory")
    source.add_argument("--run", type=Path, help="1934 directory containing pages.json and readings/")
    args = p.parse_args()
    print(json.dumps(fold0(args.fold0, check=True) if args.fold0 else notebook(args.run), sort_keys=True, indent=2))
