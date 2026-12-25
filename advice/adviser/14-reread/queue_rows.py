"""List uncertain text-pass changes, for use AFTER the planned read only.

No answer key, ground truth, extra packages, images or previous reviews.
The output contains row identifiers without any proposed reading.
"""

import argparse
import json
from pathlib import Path


def eligible(rows, limit):
    found = []
    for page, i, answer in rows:
        scores = [
            float(c["sure"])
            for c in answer.get("changes") or []
            if c.get("sure") is not None
        ]
        if any(not 0 <= s <= 100 for s in scores):
            raise ValueError(f"invalid certainty on {page}.{i}")
        if scores and min(scores) <= limit:
            found.append((min(scores), page, i))
    return [(p, i) for s, p, i in sorted(found)]


def read(src):
    seen = set()
    files = sorted(src.glob("p*.json"))
    if not files:
        raise ValueError("no text answers")
    for p in files:
        page = int(p.stem[1:])
        data = json.loads(p.read_text(encoding="utf-8"))
        if int(data["page"]) != page:
            raise ValueError("page mismatch")
        for k, r in data["rows"].items():
            key = (page, int(k))
            if key in seen:
                raise ValueError("duplicate row")
            seen.add(key)
            yield (*key, r)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument(
        "--limit", type=int, choices=range(101), metavar="0..100", default=70
    )
    args = parser.parse_args()
    print(json.dumps(eligible(read(args.folder), args.limit)))


if __name__ == "__main__":
    main()
