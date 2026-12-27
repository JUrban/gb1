"""Audit H84 and prepare an optional, separate set of paired text prompts."""

import argparse
import json
import re
import subprocess
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PACKET = ROOT / "annotations/gaps2930/unread_marks_h84/rows.md"
BASE = "b32e1ca9361d7a98f3144f259359315091fcb81b"  # Immediately before H84 publication
RESERVED = {25, 45, 64, 85, 91, 113}


def historical(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT).decode(
        "utf8"
    )


@lru_cache(maxsize=None)
def page_rows(p):
    if p in RESERVED:
        raise ValueError("reserved page")
    doc = historical(f"edition/pages/p{p:03}.md")
    printed = doc.split("## E.")[1].split("## F.")[0]
    proposals = {
        int(k): v.replace("<sup>?</sup>", "(?)")
        for k, v in re.findall(r"^- l(\d+): (.+)$", printed, re.M)
    }
    second = {
        int(k)
        for k in json.loads(historical(f"annotations/gaps2930/p{p:03}.json"))["rows"]
    }
    return proposals, second


def blocks():
    return dict(
        part.strip().split("\n", 1) for part in PACKET.read_text().split("\n## ")[1:]
    )


def typed(part):
    rows = re.findall(r"^    l(\d+): (.+)$", part, re.M)
    out = {int(k): v for k, v in rows}
    if len(rows) != len(out):
        raise ValueError("duplicate row")
    return out


def supplement(block, q, missing):
    """Preserve all typed lines incl. neighbouring masked controls, target and picture text."""
    known = typed(block)
    if known.keys() & missing.keys():
        raise ValueError("would replace existing row")
    if not missing:
        return block
    merged = known | missing

    def side(direction, cond):
        lines = [f"    l{k:02}: {merged[k]}" for k in sorted(merged) if cond(k)]
        return [f"The rows {direction}, as typed:", "", *lines, ""] if lines else []

    target = (
        block[block.index("The row asked about") :]
        .split("Pictures:")[0]
        .split("The rows below")[0]
        .strip()
    )
    pictures = block[block.index("Pictures:") :]
    out = "\n".join(
        [
            *side("above", lambda k: k < q),
            target,
            "",
            *side("below", lambda k: k > q),
            pictures,
        ]
    )
    if typed(out) != merged:
        raise ValueError("line lost")
    return out


def audit():
    parts = blocks()
    for item, block in parts.items():
        p, q = map(int, re.fullmatch(r"p(\d+)_l(\d+)", item).groups())
        seen = set(typed(block))
        if q not in seen or any(abs(r - q) > 2 for r in seen):
            raise ValueError("wrong context radius")
        proposals, second = page_rows(p)
        eligible = {r for r in proposals if 0 < abs(r - q) <= 2}
        missing = {r: proposals[r] for r in sorted(eligible - seen)}
        for r, text in missing.items():
            if (
                f"p{p:03}_l{r:02}" in parts
                or r in second
                or any(mark in text for mark in ("¤", "$"))
            ):
                raise ValueError("unexpected row or potential answer")
        yield (
            item,
            seen - {q},
            eligible,
            missing,
            block.strip(),
            supplement(block.strip(), q, missing),
        )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--pairs", action="store_true", help="print text only, no pictures or key"
    )
    args = ap.parse_args()
    data = list(audit())
    if args.pairs:
        print(
            json.dumps(
                {i: {"near": old, "extended": new} for i, _, _, _, old, new in data},
                ensure_ascii=False,
                indent=2,
            )
        )
        return
    print(
        "H84 places, with any neighbours, with missing E rows",
        len(data),
        sum(bool(s) for _, s, *_ in data),
        sum(bool(m) for _, _, _, m, *_ in data),
    )
    print(
        "neighbour slots seen, E slots, E missing, distinct rows missing",
        sum(len(s) for _, s, *_ in data),
        sum(len(e) for _, _, e, *_ in data),
        sum(len(m) for _, _, _, m, *_ in data),
        len({(i[:4], r) for i, _, _, m, *_ in data for r in m}),
    )
    for item, _, _, missing, *_ in data:
        if missing:
            print(item, "add", *(f"l{r:02}" for r in missing))


if __name__ == "__main__":
    main()
