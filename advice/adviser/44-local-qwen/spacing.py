"""Retrospective punctuation sensitivity of the frozen strict outputs. No files rewritten."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
import tarfile

import score

DETACHED = re.compile(r"(?<!\S)¤ ([.,;:!?])(?=\s|$)")
JOINED = re.compile(r"(?<!\S)¤([.,;:!?])(?=\s|$)")


def restore(first, value):
    if first.count("¤") != value.count("¤"):
        return value
    marks = {first.count("¤", 0, m.start()): m[1] for m in DETACHED.finditer(first)}

    def separated(m):
        idx = value.count("¤", 0, m.start())
        return "¤ " + m[1] if marks.get(idx) == m[1] else m[0]
    return JOINED.sub(separated, value)


def sensitivity(run):
    with tarfile.open(score.ARCHIVE) as ar:
        refs, _, _ = score.snapshot(ar, "text")
    result = {}
    for arm in ("page", "group", "ink"):
        answers, _ = score.parse_answers(score.read_pages(run / arm / "passes/text/answers", "text"), "text")
        before = after = changed = 0
        for key, row in refs.items():
            value = answers.get(key, {}).get("strict", row["first"])
            other = restore(row["first"], value)
            changed += value != other
            before += score.word_edits(row["ref"], value)["total"]
            after += score.word_edits(row["ref"], other)["total"]
        result[arm] = dict(before=before, after=after, changed_rows=changed)
    return result


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    print(json.dumps(sensitivity(parser.parse_args().out), indent=2))
