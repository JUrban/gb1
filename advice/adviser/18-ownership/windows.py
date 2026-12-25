"""Descriptive replay on three selected 1929/30 passages with hand-checked boundaries."""

import json
from pathlib import Path

from echoes import ROOT, audit, tokens

# page, inclusive rows, paragraphs (zero based, into transcription/de)
WINDOWS = [(26, 3, 4, [3]), (42, 2, 3, [1]), (43, 1, 5, [0, 1])]


def distance(ref, hyp):
    prev = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        col = [i]
        for j, t in enumerate(hyp, 1):
            col.append(min(prev[j] + 1, col[j - 1] + 1, prev[j - 1] + int(t != r)))
        prev = col
    return prev[-1]


def remove(a, review, mode):
    """Diagnostic counterfactual only. Preserve original answers."""
    drop = set()
    for pair in review:
        if not pair["entire"] or mode == "original":
            continue
        if mode == "overlap" and pair["owned"] is None:
            continue
        i, j = pair["rows"]
        x, y = pair["lengths"]
        drop.add(i if x < y else j)
    return [w for i in sorted(a) if i not in drop for w in tokens(a[i])]


def main():
    report = {}
    layout = json.loads(Path(__file__).with_name("controls.json").read_text())
    js = json.loads((ROOT / "reports/witnesses_eye_readings.json").read_text())
    for p, start, end, paras in WINDOWS:
        doc = (
            (ROOT / "transcription/de" / f"p{p:03d}.md")
            .read_text(encoding="utf-8")
            .strip()
            .split("\n\n")
        )
        ref = tokens(" ".join(doc[i] for i in paras))
        key = str(p)
        readers = {}
        # Use the same geometrical relation for every reader of this page.
        pairs = [{"rows": a["rows"], "owned": a["owned"]} for a in layout[key]["pairs"]]
        for reader in js["readers"]:
            a = {
                r["row"]: r["reading"]
                for r in js["rows"]
                if r["reader"] == reader and r["page"] == p and start <= r["row"] <= end
            }
            if set(a) != set(range(start, end + 1)):
                continue
            review = list(audit(a, {"pairs": pairs}))
            readers[reader] = [
                distance(ref, remove(a, review, mode))
                for mode in ("original", "text", "overlap")
            ]
        report[key] = {
            "rows": [start, end],
            "words": len(ref),
            "errors_original_text_overlap": readers,
        }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
