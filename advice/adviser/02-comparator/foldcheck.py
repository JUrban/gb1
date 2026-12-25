"""Audit b2930 provenance in a fold lexicon, or report potential stale tags.
No GPU, images or editing. Run against the checkout that supplied the LM.
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

from sheets import SKIP


def check(repo, hold=None, lex=None):
    sys.path.insert(0, str(repo.resolve() / "src"))
    from lm.ngram import tokenize
    from lmtext import toks_to_text
    from texparse import parse

    rows = []
    for b in parse(str(repo / "PB-MathLog27-30.tex")):
        words = Counter(
            w
            for w in tokenize(toks_to_text(b["tokens"]))
            if re.fullmatch(r"[a-zäöü]+", w)
        )
        rows.append((set(b["pages"]), words))

    def counts(skip):
        return sum((c for pp, c in rows if pp.isdisjoint(skip)), Counter())

    if hold is None:
        orig = counts(SKIP)
        out = []
        for start in range(1, 126, 25):
            off = SKIP | set(range(start, start + 25))
            stale = orig.keys() - counts(off).keys()
            out.append(
                {
                    "first_page": start,
                    "last_page": start + 24,
                    "potential_stale_b2930_tags": len(stale),
                    "occurrences": sum(orig[w] for w in stale),
                }
            )
        return {
            "source": "1929/30 training blocks only",
            "word_types": len(orig),
            "tokens": sum(orig.values()),
            "groups": out,
        }
    if lex is None:
        raise ValueError("supply the path to the fold's lexicon.json")
    voc = json.loads(lex.read_text(encoding="utf-8"))
    tagged = {w for w, sources in voc.items() if "b2930" in sources}
    expected = set(counts(hold))
    stale = tagged - expected
    return {
        "stale_b2930": sorted(stale),
        "b2930_only_stale": sorted(w for w in stale if set(voc[w]) == {"b2930"}),
        "missing_b2930": sorted(expected - tagged),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("repo", type=Path)
    ap.add_argument(
        "--heldout",
        type=lambda s: set(map(int, s.split(","))),
        help="complete list including standard exclusions",
    )
    ap.add_argument("--lexicon", type=Path)
    args = ap.parse_args()
    if (args.heldout is None) != (args.lexicon is None):
        ap.error("use both --heldout and --lexicon, or neither")
    result = check(args.repo, args.heldout, args.lexicon)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result.get("stale_b2930"):
        raise SystemExit(1)
