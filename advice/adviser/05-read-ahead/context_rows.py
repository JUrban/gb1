"""Public exposure counts. No test pages, images or predicted labels used to infer truth."""

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path


def build(repo):
    sys.path.insert(0, str(repo.resolve() / "src"))
    from alignfmt import line_text, load
    from htr.charset import normalize
    from lm.ngram import tokenize
    from texparse import parse

    cfg = json.loads((repo / "config/folds.json").read_text())
    pages = {p for f in cfg["folds"] for p in f["pages"]}
    assert pages.isdisjoint(cfg["test_pages_excluded"])
    blocks = {
        p: b
        for b in parse(str(repo / "PB-MathLog27-30.tex"))
        for p in b["pages"]
        if p in pages
    }
    pred = {}
    with (repo / "transcription/machine_readings.tsv").open() as fp:
        for r in csv.DictReader(fp, delimiter="\t"):
            p = int(r["page"])
            if p in pages:
                pred[p, int(r["line"])] = sum(
                    map(int, re.findall(r":([0-9]+)", r["classes"]))
                )
    stats = defaultdict(Counter)
    for f in cfg["folds"]:
        for p in f["pages"]:
            rows = []
            for i, x in sorted(load(p).items()):
                if isinstance(x["spec"], list):
                    t = normalize(line_text(blocks[p], x["spec"]))
                    rows.append(
                        ("A" if x["approx"] else "T", t, i) if t else ("E", "", i)
                    )
                else:
                    rows.append((x["spec"], "", i))
            for j, (k, t, i) in enumerate(rows):
                if k not in ("U", "T"):
                    continue
                prev = rows[j - 1] if j else ("start", "", None)
                nxt = rows[j + 1] if j < len(rows) - 1 else ("end", "", None)
                left = bool(prev[1])
                right = bool(nxt[1])
                for name in ["all", f"fold{f['fold']}"] + (
                    ["first_two"] if f["fold"] < 2 else []
                ):
                    z = stats[name + "_" + k]
                    z["rows"] += 1
                    z["prev_" + prev[0]] += 1
                    z["left"] += left
                    z["right"] += right
                    z["both"] += left and right
                    z["neither"] += not (left or right)
                    z["left_has_letters"] += any(c.isalpha() for c in prev[1])
                    z["left_final_two_have_letter_word_without_reset"] += (
                        any(w.isalpha() for w in tokenize(prev[1])[-2:])
                        and prev[1][-1] not in ".!?:;"
                    )
                    if k == "U":
                        z["edition_rows"] += (p, i) in pred
                        z["edition_words"] += pred.get((p, i), 0)
                        z["edition_words_left"] += pred.get((p, i), 0) * left
                    else:
                        z["tokens"] += len(t.split())
                        z["tokens_left"] += len(t.split()) * left
                        z["rows_with_letters"] += any(c.isalpha() for c in t)
                        c = Counter(
                            re.sub(r"[^\wäöüß¤]", "", w)
                            for w in t.split()
                            if re.search("[a-zäöüß]", w)
                        )
                        z["letter_tokens"] += sum(c.values())
                        z["rows_with_repeat"] += int(any(n > 1 for n in c.values()))
                        z["occurrences_of_repeated_words"] += sum(
                            n for n in c.values() if n > 1
                        )
                        z["extra_copies"] += sum(n - 1 for n in c.values())
        assert stats[f"fold{f['fold']}_T"]["rows"] == f["scored_lines"]
        assert stats[f"fold{f['fold']}_T"]["tokens"] == f["scored_tokens"]
    return dict(stats)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("repo", type=Path)
    print(json.dumps(build(ap.parse_args().repo), indent=2, sort_keys=True))
