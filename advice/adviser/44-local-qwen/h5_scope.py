"""Small H5 alignment and address controls. All tokens invented in memory."""
from itertools import product
from pathlib import Path
import json
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts/ms1927"))
import collate as c


def tokens(*values):
    return [dict(row=1, k=i, struck=False, text=v) for i, v in enumerate(values, 1)]


def score(key, pages, read):
    with patch.object(c, "a", c.Ctx()), patch.object(c, "block_pages", return_value=list(pages)):
        c.a.fkey = {"1": key}
        result, _ = c.formulas(1, pages, set(read))
        return {k: result[k] for k in ("n", "exact", "off", "unread", "extra")}


def sweep():
    # Fixed word boundaries make missing edge formulas distinguishable from an excerpt.
    def words(alphabet, lo):
        return [s for n in range(lo, 4) for s in product(alphabet, repeat=n)]
    total = full_errors = partial_divergences = 0
    for r, h in product(words("AB", 1), words("AB¤", 0)):
        key = [("w", "alpha"), *(("m", x) for x in r), ("w", "omega")]
        line = tokens("alpha", *(f"${x}$" if x != "¤" else x for x in h), "omega")
        pages = {"one": line}
        full = score(key, pages, ["one"])
        outside = score(key, pages, [])
        total += 1
        full_errors += int(full["n"] != len(r) or full["n"] != sum(full[k] for k in ("exact", "off", "unread")))
        partial_divergences += int(outside["n"] != 0)
    return dict(cases=total, full_count_failures=full_errors,
                nonzero_counts_with_no_collated_pages=partial_divergences)


def examples():
    key = [("w", "alpha"), ("m", "A"), ("w", "omega")]
    duplicate = tokens("alpha", "$A$", "omega")
    exposed = dict(one=duplicate, two=duplicate)
    removed = dict(one=tokens("removed"), two=duplicate)
    swapped = [("m", "A"), ("m", "B")]
    pair = score(swapped, {"one": tokens("$B$", "$A$")}, ["one"])
    repeated = {}
    for first, last in ("AB", "BA"):
        line = tokens("alpha", f"${first}$", "omega", "alpha", f"${last}$", "omega")
        repeated[first+last] = score(key, {"one": line}, ["one"])
    row = tokens("alpha", "beta")
    edits = [dict(row=1, op="formula", where="2", text="$A$")]
    new, skipped = c.apply(row, edits)
    return dict(partial_scope=[score(key, x, ["one"]) for x in (exposed, removed)],
                full_scope=[score(key, x, ["one", "two"]) for x in (exposed, removed)],
                swapped=pair, repeated=repeated, lost_words=len(c.wordlist(row))-len(c.wordlist(new)),
                skipped_nonmarker_formula=len(skipped))


if __name__ == "__main__":
    print(json.dumps(dict(sweep=sweep(), examples=examples()), indent=2))
