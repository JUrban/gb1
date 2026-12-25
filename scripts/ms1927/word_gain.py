#!/usr/bin/env python3
"""Which reference words one 1927 reading gains against another, by where its recogniser could have seen the word written.

    word_gain.py [--sub readings] [--blocks 12,13,14,16,20,21,78,90,91,104] [--base C] [--old] [--stems]
                 RUN[@SUB][:ROWS.jsonl] [RUN[@SUB][:ROWS.jsonl] ...]

RUN is a folder under data/ms1927 (X1, X1p, ...), SUB its folder of readings when it is not --sub (also for --base, so
that two stages of one run can be compared), ROWS the file of training rows its recogniser was given on top of the
common recipe (one JSON object with "text" per line).  --old adds the 1929/30 training text as one more place where a word
may stand.  Every reference word of the blocks falls into one class by the places that hold it; per class the table gives
the words matched by the base and by every run, and for every pair of readings the words only one of the two matched.
A word is matched when the scorer's alignment (best window of the reading, with a backtrace: error_kinds.trace) pairs it
with an equal word, so the matched words and the error counts printed above the table are one alignment's two sides:
errors = wrong + missing + extra, matched = reference words - wrong - missing.  --stems splits the words that stand in
none of the places by whether a word that differs only in a simple ending stands in one (a rough rule: common beginning
of four letters or more, both endings in ENDINGS).

Evaluator only: opens data/ms1927/reference.json.  Nothing that reads the 1927 photographs may use its output.
"""
import argparse, collections, itertools, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, "scripts"), os.path.join(ROOT, "scripts", "ms1927"), os.path.join(ROOT, "src")]
from score1927 import words, page_words  # noqa: E402
from error_kinds import trace  # noqa: E402

P = f"{ROOT}/data/ms1927"
LATER = "12,13,14,16,20,21,78,90,91,104"
ENDINGS = {"", "e", "n", "en", "er", "es", "em", "s", "t", "et", "ung", "ungen"}


def rows_vocab(path):
    """Words of a file of training rows, counted."""
    return collections.Counter(w for l in open(path, encoding="utf-8") if l.strip() for w in words(json.loads(l)["text"]))


def old_vocab():
    """Words of the 1929/30 transcription the recognisers were trained on (the six test pages left out)."""
    from htr.calibrate import train_counts
    c = collections.Counter()
    for w, n in train_counts([25, 45, 64, 85, 91, 113]).items():
        for x in words(w):
            c[x] += n
    return c


def related(word, vocab):
    """Does `vocab` hold another word that differs from `word` only in a simple ending?"""
    for k in range(4, len(word) + 1):
        if word[k:] not in ENDINGS:
            continue
        stem = word[:k]
        if any(stem + e in vocab for e in ENDINGS if stem + e != word):
            return True
    return False


def where(word, sources):
    """Class of a word: the names of the places that hold it."""
    return tuple(name for name, v in sources if v.get(word))


def matched(ref, hyp):
    """(flag per reference word, counts of the alignment) from the scorer's alignment."""
    if not hyp:
        return [False] * len(ref), collections.Counter(d=len(ref))
    ops, _ = trace(ref, hyp)
    f = [False] * len(ref)
    for kind, i, _j in ops:
        if kind == "=":
            f[i] = True
    return f, collections.Counter(o[0] for o in ops)


def tally(blocks, sources, stems=False):
    """blocks: [(reference words, {reading name: words})].  -> (table {class: Counter}, totals {reading: Counter})"""
    T = collections.defaultdict(collections.Counter); tot = collections.defaultdict(collections.Counter)
    union = set().union(*(set(v) for _, v in sources)) if sources else set()
    for ref, hyps in blocks:
        F = {}
        for name, hyp in hyps.items():
            F[name], c = matched(ref, hyp)
            tot[name].update(c); tot[name]["words"] += len(ref)
        for i, w in enumerate(ref):
            cls = where(w, sources)
            if stems and not cls:
                cls = ("-", "short" if len(w) < 5 else ("related word seen" if related(w, union) else "new stem"))
            T[cls]["n"] += 1
            for name in hyps:
                T[cls][name] += F[name][i]
            for a, b in itertools.combinations(hyps, 2):
                T[cls][a, b] += F[a][i] and not F[b][i]; T[cls][b, a] += F[b][i] and not F[a][i]
    return T, tot


def load_blocks(runs, sub, want):
    """runs: names as given, RUN or RUN@SUB.  -> [(block, reference words, {name: words of the reading})]"""
    at = {r: (r.split("@") + [sub])[:2] for r in runs}
    m = json.load(open(f"{ROOT}/annotations/ms1927/mapping.json")); m = m.get("pages", m)
    ref = json.load(open(f"{P}/reference.json", encoding="utf-8")); nums = [b["page"] for b in ref]
    names = [x["name"] for x in json.load(open(f"{P}/{at[runs[0]][0]}/pages.json"))]
    out = []
    for k, b in enumerate(ref):
        if b["page"] not in want:
            continue
        nxt = nums[k + 1] if k + 1 < len(nums) else b["page"] + 2
        pages = sorted((n for n in names if m.get(n) is not None and b["page"] <= m[n] < max(nxt, b["page"] + 1)), key=lambda n: m[n])
        hyps = {}
        for r in runs:
            ws = [page_words(f"{P}/{at[r][0]}", at[r][1], n) for n in pages]
            if any(w is None for w in ws):
                sys.exit(f"{'/'.join(at[r])}: no reading for a page of block {b['page']}")
            hyps[r] = [w for page in ws for w in page]
        out.append((b["page"], words(b["text"]), hyps))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+"); ap.add_argument("--sub", default="readings"); ap.add_argument("--blocks", default=LATER)
    ap.add_argument("--base", default="C"); ap.add_argument("--old", action="store_true"); ap.add_argument("--stems", action="store_true")
    a = ap.parse_args()
    runs, sources = [a.base], []
    if a.old:
        sources.append(("1929/30", old_vocab()))
    for r in a.runs:
        name, _, rows = r.partition(":")
        runs.append(name)
        if rows:
            sources.append((f"rows of {name}", rows_vocab(rows)))
    B = load_blocks(runs, a.sub, {int(x) for x in a.blocks.split(",")})
    T, tot = tally([(r, h) for _, r, h in B], sources, a.stems)
    print(f"{a.sub}, blocks {a.blocks}: {tot[runs[0]]['words']} reference words")
    for r in runs:
        c = tot[r]
        print(f"  {r:8s} errors {c['s'] + c['d'] + c['x']:4d} = {c['s']} wrong + {c['d']} missing + {c['x']} extra; matched {c['=']}")
    print("  per block, matched: " + "; ".join(f"{p}: " + " ".join(str(sum(matched(r, h[x])[0])) for x in runs) for p, r, h in B))
    pairs = list(itertools.combinations(runs, 2))
    print("\n| the word stands in | words | " + " | ".join(f"{r} matches" for r in runs) + " | "
          + " | ".join(f"only {x} / only {y}" for x, y in pairs) + " |")
    print("|---|---|" + "---|" * (len(runs) + len(pairs)))
    for cls in sorted(T, key=lambda c: (-len([x for x in c if x != "-"]) if c[:1] != ("-",) else 1, c)):
        t = T[cls]; n = t["n"]
        label = " and ".join(cls) if cls and cls[0] != "-" else ("none of them" + (f": {cls[1]}" if cls else ""))
        print(f"| {label} | {n} | " + " | ".join(f"{t[r]} = {100 * t[r] / n:.1f} %" for r in runs) + " | "
              + " | ".join(f"{t[x, y]} / {t[y, x]}" for x, y in pairs) + " |")


if __name__ == "__main__":
    main()
