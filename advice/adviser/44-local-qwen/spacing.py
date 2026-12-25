"""Retrospective punctuation sensitivity of the frozen strict outputs. No files rewritten."""
from argparse import ArgumentParser
import json
from pathlib import Path
import tarfile

import score

from qwen_text import restore_spacing as restore


def sensitivity(run, arms=("page", "group", "ink")):
    with tarfile.open(score.ARCHIVE) as ar:
        refs, _, _ = score.snapshot(ar, "text")
    result = {}
    for arm in arms:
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
