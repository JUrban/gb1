"""Evaluate the frozen whole-row choices and an oracle on the same row lists."""
from argparse import ArgumentParser
import json
import re
from pathlib import Path
import tarfile

import score
import select_row as select


def evaluate(run):
    with tarfile.open(score.ARCHIVE) as archive:
        historical, _, _ = score.snapshot(archive, "text")
    rows = score.evaluate(run / "readings", run / "select/answers")
    total = 0
    by_page = {}
    for page in select.PAGES:
        source = run / f"page/passes/text/pages/p{page:03d}.txt"
        blocks = select.page_rows(source.read_text(), page)
        choices = select.decode((run / f"select/pages/p{page:03d}.json").read_bytes())["selections"]
        answers = select.decode((run / f"select/answers/p{page:03d}.json").read_bytes())["rows"]
        floor = selected = changes = 0
        for (p, r), row in historical.items():
            if p != page:
                continue
            key = f"{r:02d}"
            opts = select.options(blocks[key])
            if opts[1] != row["first"]:
                raise ValueError("First reading mismatch")
            pick = choices.get(key, 1)
            if key not in choices and re.search("[a-zäöü]", opts[1], re.I):
                raise ValueError("Eligible row omitted")
            if opts[pick] != answers.get(key, {}).get("strict", opts[1]):
                raise ValueError("Choice and reading differ")
            errors = {i: score.word_edits(row["ref"], v)["total"] for i, v in opts.items()}
            floor += min(errors.values())
            changes += pick != 1
            selected += errors[pick]
        if selected != rows["per_page"][page]["stages"]["strict"]["word_errors"]["total"]:
            raise ValueError("Replay changed the selected text")
        by_page[page] = dict(floor=floor, selected=selected, changed=changes)
        total += floor
    print(json.dumps(dict(floor=total, by_page=by_page,
                          score=rows["overall"]["stages"]["strict"],
                          comparison=rows["overall"]["comparisons"]["strict_vs_first"]), indent=2))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    evaluate(parser.parse_args().out)
