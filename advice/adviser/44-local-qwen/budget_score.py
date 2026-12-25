"""Recompute paired budget results, keeping the raw and spacing-restored scores separate."""
from argparse import ArgumentParser
import json
from pathlib import Path

import score
from spacing import sensitivity
from summary import compare, performance


def report(run):
    arms = ("page", "b512", "b2048")
    inputs = [Path("pages") / f"p{p:03d}.txt" for p in score.PAGES] + [Path("INSTRUCTIONS.md")]
    for name in inputs:
        if len({(run / arm / "passes/text" / name).read_bytes() for arm in arms}) != 1:
            raise ValueError(f"Unmatched input {name}")
    tables = {}
    paired = {}
    for arm in arms:
        folder = run / arm / "passes/text"
        usage = performance(folder, score.PAGES)
        if usage["calls"] != 17 or usage["images"]:
            raise ValueError("Unexpected call count or task")
        result = score.evaluate(run / "readings", folder / "answers")
        for stage in ("first", "strict"):
            by_row = {(r["page"], r["row"]): r["stages"][stage]["word_errors"]["total"]
                      for r in result["rows"]}
            key = "first" if stage == "first" else arm
            if key in paired and paired[key] != by_row:
                raise ValueError("Different initial readings")
            paired[key] = by_row
        strict = result["overall"]["stages"]["strict"]
        tables[arm] = dict(errors=strict["word_errors"], formula_errors=strict["formula_errors"],
                           by_page=[sum(v for (p, _), v in paired[arm].items() if p == page)
                                    for page in score.PAGES],
                           vs_first=compare(paired["first"], paired[arm]),
                           vs_page=compare(paired["page"], paired[arm]), inference=usage)
    spacing = sensitivity(run, arms)
    for arm in arms:
        if spacing[arm]["before"] != tables[arm]["errors"]["total"]:
            raise ValueError("Strict totals disagree")
    return dict(pages=list(score.PAGES), rows=len(paired["first"]), tokens=score.TOKENS,
                first=sum(paired["first"].values()), strict=tables, spacing=spacing)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    print(json.dumps(report(parser.parse_args().out), indent=2))
