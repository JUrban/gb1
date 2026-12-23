"""Word recall by how often the word occurs in the training text: does a model read, or recognise?

    python src/htr/buckets.py --model M [--pages dev|test|all] [--lm models/lm] [--out file.json]

For every transcribed word (letters only) of the chosen pages: was it read correctly by the
recogniser alone, and after decoding?  Grouped by the number of times the word occurs in the
manuscript's training pages (0, 1-2, 3-9, 10+).  A sign-level model's raw reading is compared with
the sign-level form of the word.
"""
import argparse, difflib, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from htr import evaluate as E  # noqa: E402
from htr.calibrate import train_counts  # noqa: E402
from htr.data import DEV_PAGES, TEST_PAGES  # noqa: E402

BUCKETS = [("never", 0, 0), ("1-2", 1, 2), ("3-9", 3, 9), ("10+", 10, 10 ** 9)]


def hits(ref_words, hyp_words):
    """For each reference word: is it matched by an equal word in the alignment of the two sequences?"""
    ok = [False] * len(ref_words)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ref_words, hyp_words, autojunk=False).get_opcodes():
        if tag == "equal":
            for i in range(i1, i2):
                ok[i] = True
    return ok


def table(model, pages, lm=None, dec_kw=None):
    res, items = E.run(model, pages, lm, dec_kw)
    from htr.charset import signs_on
    from htr.signs import reduce_word
    rr = reduce_word if signs_on() else (lambda w: w)
    counts = train_counts(DEV_PAGES + TEST_PAGES)
    rows = {b[0]: dict(n=0, raw=0, dec=0) for b in BUCKETS}
    for it in items:
        if it["approx"]:
            continue
        ref = it["text"].split()
        raw = hits([rr(w) if w.isalpha() else w for w in ref], it["greedy"].split())
        dec = hits(ref, it.get("lm_text", "").split()) if lm else [False] * len(ref)
        for w, a, b in zip(ref, raw, dec):
            if not w.isalpha():
                continue
            c = counts.get(w, 0)
            name = next(n for n, lo, hi in BUCKETS if lo <= c <= hi)
            rows[name]["n"] += 1; rows[name]["raw"] += a; rows[name]["dec"] += b
    tot = dict(n=sum(r["n"] for r in rows.values()), raw=sum(r["raw"] for r in rows.values()), dec=sum(r["dec"] for r in rows.values()))
    rows["all"] = tot
    for r in rows.values():
        r["raw_recall"] = round(r["raw"] / max(1, r["n"]), 3); r["dec_recall"] = round(r["dec"] / max(1, r["n"]), 3)
    return dict(scores={k: (round(v, 4) if isinstance(v, float) else v) for k, v in res.items()}, buckets=rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True); ap.add_argument("--pages", default="dev"); ap.add_argument("--lm", default=None)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    pages = dict(dev=DEV_PAGES, test=TEST_PAGES, all=DEV_PAGES + TEST_PAGES)[a.pages]
    kw = json.load(open(f"{a.lm}/decoder.json")) if a.lm and os.path.exists(f"{a.lm}/decoder.json") else None
    t = table(a.model, pages, a.lm, kw)
    print(json.dumps(t["scores"]))
    print(f"{'occurrences':12s} {'words':>6s} {'raw':>6s} {'decoded':>8s}")
    for k, r in t["buckets"].items():
        print(f"{k:12s} {r['n']:6d} {r['raw_recall']:6.3f} {r['dec_recall']:8.3f}")
    if a.out:
        json.dump(t, open(a.out, "w"), indent=1)
