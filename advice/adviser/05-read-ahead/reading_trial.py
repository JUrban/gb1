"""Generate separated, blinded case folders and score complete responses with a private key.
No model, uploads or inference. Run once for each fold to keep support galleries separate."""

import argparse
import json
import random
import re
import shutil
from collections import Counter
from pathlib import Path

from gap_replay import distance


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def load(path):
    return json.loads(path.read_text())


def make(root, readings, k, out, n, seed):
    cfg = load(root / "config/folds.json")
    fold = next(f for f in cfg["folds"] if f["fold"] == k)
    test = set(cfg["test_pages_excluded"])
    held = set(fold["pages"])
    assert held.isdisjoint(test)
    meta = load(readings / f"fold_{k}.json")
    if meta["pages"] != fold["pages"] or not meta["blind"]:
        raise ValueError("not a complete blind fold")
    rng = random.Random(seed)
    pool = []
    total = 0
    ntok = 0
    for p in fold["pages"]:
        obj = load(readings / f"p{p:03d}.json")
        if (
            obj["page"] != f"p{p:03d}"
            or obj["model"] != meta["model"]
            or not obj["blind"]
            or not (test | held) <= set(obj["heldout"])
        ):
            raise ValueError(f"unverified page {p}")
        rows = obj["lines"]
        if len({r["line"] for r in rows}) != len(rows):
            raise ValueError("duplicate line")
        eligible = []
        for i, row in enumerate(rows):
            nb = row["nbest"]
            if (
                row["lm_text"] != (nb[0]["text"] if nb else "")
                or "lm_text_ngram" in row
                or any("score0" in x for x in nb)
            ):
                raise ValueError("use original readings")
            if not row.get("text") or row.get("approx"):
                continue
            total += 1
            ntok += len(row["text"].split())
            # Selection requires two following images and a non-approximate reference, never a particular answer, uncertainty or error.
            if i + 2 < len(rows):
                eligible.append(i)
        if eligible:
            pool.append((p, rows, rng.choice(eligible)))
    if (total, ntok) != (fold["scored_lines"], fold["scored_tokens"]):
        raise ValueError("incomplete coverage")
    rng.shuffle(pool)
    if n < 1 or n > len(pool):
        raise ValueError(f"choose 1..{len(pool)} cases for this fold")
    cases = pool[:n]

    def image(p, r):
        a = root / f"data/linecrops/p{p:03d}/l{r['line']:02d}.jpg"
        b = root / f"data/lines/p{p:03d}/l{r['line']:02d}.png"
        if a.is_file():
            return a
        if b.is_file():
            return b
        raise FileNotFoundError(a)

    out.mkdir(parents=True, exist_ok=False)
    key = {}
    for ix, (p, rows, i) in enumerate(cases, 1):
        case = f"C{ix:03d}"
        target = rows[i]
        key[case] = {
            "page": p,
            "line": target["line"],
            "ref": target["text"],
            "baseline": target["lm_text"],
            "nb": [x["text"] for x in target["nbest"][:20]],
        }
        # For a matched time control, reveal a different page's genuine continuation in place of the real one.
        other = rng.choice([z for z in pool if z[0] != p])
        for stage, source, jpage, j in [
            ("before", rows, p, i),
            ("later", rows, p, i),
            ("control", other[1], other[0], other[2]),
            ("revisit", rows, p, i),
        ]:
            folder = out / stage / case
            folder.mkdir(parents=True)
            data = []
            if stage == "revisit":
                data = [
                    {
                        "alternatives": [
                            {f: h[f] for f in ("text", "am", "lm", "score") if f in h}
                            for h in target["nbest"][:20]
                        ],
                        "raw": target["greedy"],
                    }
                ]
            else:
                offsets = range(max(-2, -j), 1) if stage == "before" else (1, 2)
                for off in offsets:
                    r = source[j + off]
                    path = image(jpage, r)
                    name = f"row{off:+d}" + path.suffix
                    shutil.copyfile(path, folder / name)
                    # Explicit allowlist. No source file paths, gold spans, evidence or crop IDs.
                    data.append(
                        {
                            "offset": off,
                            "image": name,
                            "first": r["lm_text"],
                            "raw": r["greedy"],
                        }
                    )
            save(folder / "input.json", data)
    save(out / "PRIVATE.json", {"fold": k, "seed": seed, "cases": key})
    save(
        out / "template.json",
        {c: {"text": None, "evidence": [], "uncertain": []} for c in key},
    )
    return key


def pairs(ref, hyp):
    """Minimum unit edit alignment. Break ties by most exact matches, then diagonal, delete, insert."""
    m, n = len(ref), len(hyp)
    step = [[None] * (n + 1) for _ in range(m + 1)]
    prev = [(j, 0) for j in range(n + 1)]
    for i, x in enumerate(ref, 1):
        curr = [(i, 0)]
        for j, y in enumerate(hyp, 1):
            eq = x == y
            cost, neg, op = min(
                (prev[j - 1][0] + (not eq), prev[j - 1][1] - eq, 0),
                (prev[j][0] + 1, prev[j][1], 1),
                (curr[-1][0] + 1, curr[-1][1], 2),
            )
            curr.append((cost, neg))
            step[i][j] = op
        prev = curr
    i, j = m, n
    path = []
    while i or j:
        op = step[i][j] if i and j else (1 if i else 2)
        path.append((i - 1 if op != 2 else None, j - 1 if op != 1 else None))
        i -= op != 2
        j -= op != 1
    return path[::-1]


def cores(tokens):
    return [c for t in tokens if (c := re.sub(r"[^\wäöüß¤]", "", t.lower()))]


def measure_words(ref, prior, hyp, menu):
    gold = cores(ref)
    known = {w for line in menu for w in cores(line.split())} | set(cores(prior))

    def isword(w):
        return bool(re.fullmatch(r"[a-zäöüß]+", w))

    def aligned(words):
        return {
            i
            for i, j in pairs(gold, words)
            if i is not None
            and j is not None
            and words[j] == gold[i]
            and isword(gold[i])
        }

    old = aligned(cores(prior))
    words = cores(hyp)
    new = aligned(words)
    return {
        "gained_words": len(new - old),
        "lost_words": len(old - new),
        "outside_spellings_proposed": sum(isword(w) and w not in known for w in words),
        "outside_spellings_correct": sum(gold[i] not in known for i in new - old),
        "outside_spellings_available": sum(isword(w) and w not in known for w in gold),
    }


def score(keyfile, answers):
    key = load(keyfile)["cases"]
    response = load(answers)
    if response.keys() != key.keys():
        raise ValueError("all case IDs required")
    base = count = errors = fix = worse = diff = outside = off_gain = (
        changed_without_evidence
    ) = 0
    details = {}
    words = Counter()
    for name, item in key.items():
        ref = item["ref"].split()
        prior = item["baseline"].split()
        t = response[name]["text"]
        if not isinstance(t, str):
            raise TypeError(f"missing response: {name}")
        hyp = t.split()
        b = distance(prior, ref)
        h = distance(hyp, ref)
        base += b
        count += len(ref)
        errors += h
        fix += h < b
        worse += h > b
        diff += hyp != prior
        novel = hyp != prior and all(hyp != x.split() for x in item["nb"])
        outside += novel
        off_gain += (b - h) * novel
        changed_without_evidence += bool(
            hyp != prior and not response[name].get("evidence")
        )
        diag = measure_words(ref, prior, hyp, item["nb"])
        words.update(diag)
        details[name] = {
            **diag,
            "baseline": b,
            "reader": h,
            "delta": h - b,
            "outside_20": novel,
        }
    return {
        "lines": len(key),
        "reference_tokens": count,
        "errors_baseline": base,
        "errors_reader": errors,
        "delta_wer_points": round(100 * (errors - base) / count, 3),
        "changed": diff,
        "better": fix,
        "worse": worse,
        "new_whole_lines": outside,
        "net_edits_saved_on_new_whole_lines": off_gain,
        "changes_without_evidence": changed_without_evidence,
        "alphabetic_tokens": dict(words),
        "by_case": details,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    modes = ap.add_subparsers(dest="mode", required=True)
    pack = modes.add_parser("make")
    pack.add_argument("repo", type=Path)
    pack.add_argument("readings", type=Path)
    pack.add_argument("out", type=Path)
    pack.add_argument("--fold", type=int, required=True)
    pack.add_argument("--n", type=int, default=10)
    pack.add_argument("--seed", type=int, default=964)
    check = modes.add_parser("score")
    check.add_argument("private", type=Path)
    check.add_argument("answers", type=Path)
    args = ap.parse_args()
    if args.mode == "make":
        make(args.repo, args.readings, args.fold, args.out, args.n, args.seed)
    else:
        print(json.dumps(score(args.private, args.answers), indent=2))


if __name__ == "__main__":
    main()
