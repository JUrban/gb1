"""Reconstruct the clean evaluation sets and the two scoring routes from public files."""

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from itertools import groupby
from pathlib import Path

DEV = {30, 53, 89, 118}
PUNCT = ".,:;!?()„“"


def analyze(repo, readings=None, read_folds=None):
    sys.path.insert(0, str(repo.resolve() / "src"))
    from alignfmt import line_text, load
    from htr.charset import fix_typos, normalize
    from lm.ngram import tokenize
    from lmtext import toks_to_text
    from texparse import parse, tokenize_block

    cfg = json.loads((repo / "config/folds.json").read_text())
    pages = {p for f in cfg["folds"] for p in f["pages"]}
    assert pages.isdisjoint(cfg["test_pages_excluded"])
    src = repo / "PB-MathLog27-30.tex"
    blocks = {p: b for b in parse(str(src)) for p in b["pages"] if p in pages}
    chunks = {p: i for i, chunk in enumerate(cfg["chunks"]) for p in chunk}
    early = (
        src.read_text()
        .split(r"\section*{Mathematische Logik 1927?}")[1]
        .split(r"\section*{Mathematische Logik 1929/30}")[0]
    )
    early = re.sub(r"\\Npar\s*\n\s*\(?\d{1,3}\.?\)?\s*\n", "\n", early)
    earlier = {
        w
        for part in re.split(r"\\[nN]par\b", early)
        for w in tokenize(toks_to_text(tokenize_block(part)))
        if w.isalpha()
    }
    # As in the project, a training word is stripped of attached punctuation,
    # whereas a bucket query has to be alphabetic before stripping.
    gap = Counter()
    runs = Counter()
    repeated = defaultdict(list)
    rows = {}
    for p in sorted(pages):
        prev = None
        aligned = sorted(load(p).items())
        kinds = ["T" if isinstance(r["spec"], list) else r["spec"] for _, r in aligned]
        for kind, g in groupby(kinds):
            if kind == "U":
                runs[len(list(g))] += 1
        for ix, kind in enumerate(kinds):
            if kind != "U":
                continue
            before, after = "T" in kinds[:ix], "T" in kinds[ix + 1 :]
            gap["untranscribed"] += 1
            gap["any_T"] += before or after
            gap["earlier_T_only"] += before and not after
            gap["later_T_only"] += after and not before
            gap["both"] += before and after
            gap["neither"] += not before and not after
            gap["within_three"] += "T" in kinds[max(0, ix - 3) : ix + 4]
        for i, row in aligned:
            s = row["spec"]
            if isinstance(s, list):
                t = normalize(line_text(blocks[p], s))
                if t:
                    rows[p, i] = (row["approx"], t, fix_typos(t), prev)
                    prev = "text"
                    continue
                s = "empty"
            prev = s
    loc = {}
    for k, (_, _, fixed, _) in rows.items():
        for w in fixed.split():
            loc.setdefault(w.strip(PUNCT), set()).add(k)

    # The donor indexes use only blind first-pass predictions. No transcription,
    # approximation flag, or line type is used to select a donor.
    donor = {kind: defaultdict(set) for kind in ("first", "best20")}
    guesses = {}
    if readings:
        for f in cfg["folds"]:
            if read_folds is not None and f["fold"] not in read_folds:
                continue
            for p in f["pages"]:
                data = json.loads((readings / f"p{p:03d}.json").read_text())
                if (
                    data["page"] != f"p{p:03d}"
                    or not data["blind"]
                    or not set(f["pages"] + cfg["test_pages_excluded"])
                    <= set(data["heldout"])
                ):
                    raise ValueError(f"unverified blind fold, page {p}")
                for r in data["lines"]:
                    key = p, r["line"]
                    nb = [x["text"] for x in r["nbest"][:20]]
                    if key in guesses or (nb[0] if nb else "") != r["lm_text"]:
                        raise ValueError(key)
                    guesses[key] = nb
                    for rank, h in enumerate(nb):
                        for w in h.split():
                            w = w.strip(PUNCT)
                            if rank == 0:
                                donor["first"][w].add(key)
                            donor["best20"][w].add(key)

    def evaluate(held, selected=None, empirical=False):
        # selected = optional subset of (page,line) keys within the same split.
        held = set(held)
        train = Counter(
            w.strip(PUNCT)
            for (p, i), (_, _, t, _) in rows.items()
            if p not in held
            for w in t.split()
        )
        v = Counter()
        for (p, i), (a, raw, fixed, prev) in rows.items():
            if a or p not in held or (selected is not None and (p, i) not in selected):
                continue
            v["lines"] += 1
            v["original_tokens"] += len(raw.split())
            v["corrected_tokens"] += len(fixed.split())
            v["changed_references"] += raw != fixed
            v["follows_skipped_row"] += prev in ("F", "U", "X", "empty")
            if prev in ("F", "U", "X"):
                v["follows_" + prev] += 1
            if empirical:
                # Match buckets.hits separately for each hypothesis.
                hits = []
                for h in guesses[p, i]:
                    sm = SequenceMatcher(None, fixed.split(), h.split(), autojunk=False)
                    hits.append(
                        {
                            ix
                            for start, _, n in sm.get_matching_blocks()
                            for ix in range(start, start + n)
                        }
                    )
            for wi, w in enumerate(fixed.split()):
                v["formulas"] += w == "¤"
                if not w.isalpha():
                    continue
                v["letters"] += 1
                freq = train[w]
                key = (
                    "zero"
                    if not freq
                    else "one_two"
                    if freq < 3
                    else "three_nine"
                    if freq < 10
                    else "ten_plus"
                )
                v[key] += 1
                if freq:
                    continue
                other = loc[w] - {(p, i)}
                nearby = any(chunks[q] == chunks[p] for q, j in other)
                near = [k for k in other if chunks[k[0]] == chunks[p]]
                if nearby and not empirical and selected is None and held != DEV:
                    repeated[w].append([p, i])
                v["novel_near_clean"] += any(not rows[k][0] for k in near)
                v["novel_near_earlier"] += any(k < (p, i) for k in near)
                v["novel_near_two_donors"] += len(near) >= 2
                v["novel_near_also_1927"] += bool(near) and w in earlier
                v["novel_page_clean"] += any(
                    q == p and not rows[q, j][0] for q, j in near
                )
                if empirical:
                    ok = bool(hits) and wi in hits[0]
                    avail = any(wi in h for h in hits)
                    v["unseen_first_hit"] += ok
                    v["unseen_other_top20_hit"] += avail and not ok
                    v["unseen_missed_by_20"] += not avail
                    if not ok:
                        status = "in_own_20" if avail else "outside_own_20"
                        for kind, idx in donor.items():
                            found = [
                                (q, j)
                                for q, j in idx[w]
                                if (q, j) != (p, i) and chunks[q] == chunks[p]
                            ]
                            v[f"{status}_found_in_chunk_{kind}"] += bool(found)
                            v[f"{status}_found_on_page_{kind}"] += any(
                                q == p for q, j in found
                            )
                v["novel_same_page_other_line"] += any(p == q for q, j in other)
                v["novel_same_chunk_other_line"] += nearby
                v["novel_1927"] += w in earlier
                v["novel_either"] += nearby or w in earlier
                v["novel_even_one_page_held"] += not any(q != p for q, j in other)
        return v

    def summary(v):
        assert v["letters"] == sum(
            v[s] for s in ("zero", "one_two", "three_nine", "ten_plus")
        )
        return dict(sorted(v.items())) | {
            "novel_pct": round(v["zero"] * 100 / v["letters"], 2),
            "dev_mix_miss_pct": round(
                sum(
                    v[s] * pct
                    for s, pct in zip(
                        ("zero", "one_two", "three_nine", "ten_plus"), (59, 23, 14, 6)
                    )
                )
                / v["letters"],
                2,
            ),
        }

    folds = [evaluate(f["pages"]) for f in cfg["folds"]]
    for f, stats in zip(cfg["folds"], folds):
        assert (f["scored_tokens"], f["scored_lines"]) == (
            stats["original_tokens"],
            stats["lines"],
        )
    fold0 = cfg["folds"][0]["pages"]

    def select(fn):
        return {k for k in rows if fn(*k)}

    dv = select(lambda p, i: p in DEV)
    return {
        **(
            {
                "blind_donor_diagnostic": {
                    f["fold"]: summary(evaluate(f["pages"], empirical=True))
                    for f in cfg["folds"]
                    if read_folds is None or f["fold"] in read_folds
                }
            }
            if readings
            else {}
        ),
        "gaps_on_fold_pages": {
            "rows": dict(gap),
            "consecutive_U_run_counts": dict(sorted(runs.items())),
        },
        "recurring_unseen_types": len(repeated),
        "repeat_examples": dict(
            sorted(repeated.items(), key=lambda x: (-len(x[1]), x[0]))[:10]
        ),
        "development": summary(evaluate(DEV)),
        "development_with_fold_exclusions": summary(
            sum((evaluate(f["pages"], dv) for f in cfg["folds"]), Counter())
        ),
        "folds": [summary(x) for x in folds],
        "all_folds": summary(sum(folds, Counter())),
        "fold0_without_page4": summary(evaluate(fold0, select(lambda p, i: p != 4))),
        "fold0_without_opening": summary(
            evaluate(fold0, select(lambda p, i: p not in {3, 4, 5}))
        ),
        "fold0_page89": summary(evaluate(fold0, select(lambda p, i: p == 89))),
        "page4_reference_list": summary(
            evaluate(fold0, select(lambda p, i: p == 4 and i <= 13))
        ),
        "page4_lower": summary(
            evaluate(fold0, select(lambda p, i: p == 4 and i >= 14))
        ),
        "changed_lines": [
            [p, i, raw, fixed]
            for (p, i), (approx, raw, fixed, _) in rows.items()
            if not approx and raw != fixed
        ],
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("repo", type=Path)
    ap.add_argument("--readings", type=Path, help="Folder of blind cv.py read outputs")
    ap.add_argument(
        "--folds",
        default="0,1,2,3,4",
        help="Folds for the optional blind donor diagnostic",
    )
    a = ap.parse_args()
    print(
        json.dumps(
            analyze(a.repo, a.readings, set(map(int, a.folds.split(",")))),
            indent=2,
            ensure_ascii=False,
        )
    )
