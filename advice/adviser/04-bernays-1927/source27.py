"""Inventory of the 1927 TeX and a fold-safe text overlap audit for gb1, no images needed."""

import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

PUNCT = ".,:;!?()„“"
HEADERS = [
    1,
    *range(2, 15),
    16,
    20,
    21,
    28,
    73,
    77,
    78,
    79,
    80,
    81,
    84,
    85,
    90,
    91,
    100,
    101,
    104,
    105,
]
SPLIT = r"\\[nN]par\b"


def words(text):
    return [s for w in text.split() if (s := re.sub("[^a-zäöü]", "", w))]


def stems(w):
    # A deliberately crude spelling probe, not a morphological analyzer.
    return {
        w[: len(w) - len(t)]
        for t in ("e", "en", "n", "s", "es", "er", "em", "")
        if w.endswith(t) and len(w) - len(t) >= 4
    }


def families(cfg, donors):
    per_fold = {}
    for f in cfg["folds"]:
        held = set(f["pages"])
        by_stem = {}
        for (_, w), lines in donors.items():
            if any(p not in held for p, i in lines):
                for stem in stems(w):
                    by_stem.setdefault(stem, set()).add(w)
        per_fold[f["fold"]] = by_stem
    return per_fold


def has_relative(w, by_stem):
    return any(by_stem.get(t, set()) - {w} for t in stems(w))


def bucket(x):
    return 0 if x == 0 else 1 if x <= 2 else 2 if x <= 9 else 3


def extract(src):
    from lmtext import toks_to_text
    from texparse import tokenize_block

    lines = src.read_text().splitlines()
    lo = lines.index(r"\section*{Mathematische Logik 1927?}") + 1
    hi = lines.index(r"\section*{Mathematische Logik 1929/30}")
    # Reconstruct the text used by lmtext.py to check the original token count.
    orig = re.sub(r"\\Npar\s*\n\s*\(?\d{1,3}\.?\)?\s*\n", "\n", "\n".join(lines[lo:hi]))
    s27 = "\n".join(
        toks_to_text(tokenize_block(part)) for part in re.split(SPLIT, orig)
    )
    # Page 1 is inferred. Other boundaries require a marker, never a numbered item in prose.
    starts = {1: lo}
    for i in range(lo, hi):
        m = re.fullmatch(
            r"(?:\\hfill\s*)?(\d+)\.?(?:\\footnote\{.*\})?", lines[i].strip()
        )
        if m and (
            lines[i - 1].strip() == r"\Npar" or lines[i].strip().startswith(r"\hfill")
        ):
            starts[int(m[1])] = i + 1
    if list(starts) != HEADERS:
        raise ValueError(f"review TeX boundaries: {starts}")
    manifest = []
    for (p, start), stop in zip(starts.items(), [*list(starts.values())[1:], hi + 1]):
        raw = "\n".join(lines[start : stop - 1])
        raw = re.sub(r"\\(?:begin|end)\{center\}", "", raw)
        # Keep TBC as a hard separator. Record flags and original source locations for review.
        paragraphs = []
        for part in re.split(SPLIT, raw):
            toks = tokenize_block(part)
            if not toks:
                continue
            paragraphs.append({"text": toks_to_text(toks), "tokens": toks})
        tokens = [t for part in paragraphs for t in part["tokens"]]
        text = "\n".join(part["text"] for part in paragraphs if part["text"])
        clean = [
            t
            for t in tokens
            if t["k"] == "w"
            and not any(t.get(flag) for flag in ("added", "cancelled", "unc", "ed"))
        ]
        clean_forms = words(toks_to_text(clean))
        route = {
            1: "1 inferred",
            11: "11 lower, check with 12 and 15",
            12: "12 then 11 upper then 15 then back to 12, verify",
            79: "no text",
        }.get(p, str(p))
        manifest.append(
            {
                "marker": p,
                "photo_hint": route,
                "start_line": start + 1,
                "end_line": stop - 1,
                "gaps": sum(t["k"] == "gap" for t in tokens),
                "formula_spans": sum(t["k"] == "m" for t in tokens),
                "uncertain": sum(bool(t.get("unc")) for t in tokens),
                "added_or_cancelled": sum(
                    bool(t.get("added") or t.get("cancelled")) for t in tokens
                ),
                "letter_tokens": len(words(text)),
                "unflagged_letter_tokens": len(clean_forms),
                "unflagged_types": len(set(clean_forms)),
                "clean_forms": clean_forms,
                "text": text,
                "paragraphs": paragraphs,
            }
        )
    assert "center" not in words(" ".join(m["text"] for m in manifest))
    return manifest, s27


def queries(src, cfg, donors=None):
    from alignfmt import line_text, load
    from htr.charset import fix_typos, normalize
    from texparse import parse

    pages = {p for f in cfg["folds"] for p in f["pages"]}
    assert not pages.intersection(cfg["test_pages_excluded"])
    blocks = {p: b for b in parse(str(src)) for p in b["pages"] if p in pages}
    rows = {}
    for p in sorted(pages):
        for i, row in load(p).items():
            if isinstance(row["spec"], list):
                raw = normalize(line_text(blocks[p], row["spec"]))
                if raw:
                    rows[p, i] = (row["approx"], raw, fix_typos(raw))
    if donors is not None:
        chunk = {p: i for i, group in enumerate(cfg["chunks"]) for p in group}
        for (p, i), (_, raw, _) in rows.items():
            for w in words(raw):
                donors.setdefault((chunk[p], w), set()).add((p, i))
    result = []
    for f in cfg["folds"]:
        held = set(f["pages"])
        train = Counter(
            w.strip(PUNCT)
            for (p, i), (_, _, t) in rows.items()
            if p not in held
            for w in t.split()
        )
        refs = [(p, i, t) for (p, i), (a, t, _) in rows.items() if not a and p in held]
        assert (len(refs), sum(len(t.split()) for p, i, t in refs)) == (
            f["scored_lines"],
            f["scored_tokens"],
        )
        result.extend(
            (f["fold"], p, i, w, train[w]) for p, i, t in refs for w in words(t)
        )
    return result


def analyze(query, extra):
    # Observed recalls from the two-fold error notebook. Treat the bucket change as a scenario only.
    recalls = [131 / 304, 195 / 278, 317 / 379, 834 / 919]
    mat = [[0] * 4 for _ in range(4)]
    for _, _, _, w, n in query:
        mat[bucket(n)][bucket(n + extra[w])] += 1
    shift = sum(
        mat[i][j] * (recalls[j] - recalls[i]) for i in range(4) for j in range(4)
    )
    z = [w for _, _, _, w, n in query if n == 0]
    return {
        "letters": len(query),
        "buckets": [sum(r) for r in mat],
        "newly_covered": sum(mat[0][1:]),
        "unseen_types": len(set(z)),
        "newly_covered_types": len(set(z) & set(extra)),
        "transitions": mat,
        "illustrative_net_hits": round(shift, 2),
        "illustrative_recall_points": round(100 * shift / len(query), 3),
    }


def run(repo, out):
    sys.path.insert(0, str(repo.resolve() / "src"))
    src = repo / "PB-MathLog27-30.tex"
    cfg = json.loads((repo / "config/folds.json").read_text())
    manifest, s27 = extract(src)
    donors = {}
    q = queries(src, cfg, donors)
    first = [x for x in q if x[0] < 2]
    pages = {m["marker"]: m for m in manifest}
    out.mkdir(exist_ok=True, parents=True)
    (out / "blocks27.jsonl").write_text(
        "".join(json.dumps(m, ensure_ascii=False) + "\n" for m in manifest)
    )
    with (out / "inventory27.csv").open("w") as file:
        fields = [
            k for k in manifest[0] if k not in ("text", "clean_forms", "paragraphs")
        ]
        w = csv.DictWriter(file, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(manifest)

    def extra(ps, strict=False):
        return Counter(
            w
            for p in ps
            for w in (pages[p]["clean_forms"] if strict else words(pages[p]["text"]))
        )

    # Do not assume one source block per scan. Check PB-MathLog27-30.tex lines 910,961,971,974.
    # Prose pilot is chosen from the source alone (long sections without a formula span or a gap).
    prose = [
        p
        for p, m in pages.items()
        if m["gaps"] == 0
        and m["formula_spans"] == 0
        and m["unflagged_letter_tokens"] >= 150
    ]
    groups = {
        "prose_pilot": prose,
        "first_ten": list(range(1, 11)),
        "first_ten_plus_20": [*range(1, 11), 20],
        "early14": list(range(1, 15)),
        "late": [p for p in pages if p >= 73],
        "all": list(pages),
    }

    family_index = families(cfg, donors)

    def union(samples):
        chunk = {p: i for i, group in enumerate(cfg["chunks"]) for p in group}
        full = extra(pages)
        c = Counter()
        for k, p, i, w, n in samples:
            if n:
                continue
            local = donors[chunk[p], w] - {(p, i)}
            c["unknown"] += 1
            c["local"] += bool(local)
            c["both"] += bool(local and full[w])
            c["only_local"] += bool(local and not full[w])
            c["only_1927"] += bool(not local and full[w])
            c["neither"] += not (local or full[w])
            if not (local or full[w]):
                c["neither_has_spelling_relative"] += has_relative(w, family_index[k])
        assert c["unknown"] == sum(
            c[key] for key in ["both", "only_local", "only_1927", "neither"]
        )
        return dict(c)

    stats = {
        "local_or_1927": {"two": union(first), "five": union(q)},
        "lm_whitespace_tokens": len(s27.split()),
        "lm_letter_tokens": len(words(s27)),
        "center_artifacts": words(s27).count("center"),
        "blocks": len(pages),
        "blocks_with_letters": sum(bool(m["letter_tokens"]) for m in manifest),
        "gap_markers": sum(m["gaps"] for m in manifest),
        "folds": [analyze([x for x in q if x[0] == k], extra(pages)) for k in range(5)],
        "source_groups": {},
    }
    for name, ids in groups.items():
        cnt = extra(ids)
        strict = extra(ids, True)
        stats["source_groups"][name] = {
            "markers": ids,
            "letters": sum(cnt.values()),
            "unflagged": sum(strict.values()),
            "two": analyze(first, cnt),
            "five": analyze(q, cnt),
            "two_unflagged": analyze(first, strict),
            "five_unflagged": analyze(q, strict),
        }
    assert stats["source_groups"]["all"]["two"]["buckets"] == [304, 278, 379, 919]
    (out / "overlap.json").write_text(
        json.dumps(stats, indent=2, ensure_ascii=False) + "\n"
    )
    return stats


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("repo", type=Path)
    ap.add_argument("out", type=Path)
    args = ap.parse_args()
    res = run(args.repo, args.out)
    print({k: v for k, v in res.items() if k not in ("folds", "source_groups")})
    for name, s in res["source_groups"].items():
        print(
            name,
            s["markers"],
            s["letters"],
            s["unflagged"],
            *(
                s[k]["newly_covered"]
                for k in ("two", "five", "two_unflagged", "five_unflagged")
            ),
        )
    print(res["source_groups"]["all"])
