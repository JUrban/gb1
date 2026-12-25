"""Where the word errors of fold readings are: kind of error, recall by how often the word occurs in the fold's
training pages, whether the decoder's lexicon holds the word, whether the right word is among the 20 readings;
and the figure with punctuation ignored and with the longhand reading list of page 4 (rows 0-13) set apart.

  rocm-venv/bin/python scripts/cv_errors.py NAME [--lm-prefix models/cv/lmb_f] [--out file.json]

NAME is a folder under data/cv (readings of `cv.py read`). Raw error types use minimum word edits.
Letter recall and candidate availability share a separate punctuation-insensitive alignment.
"""
import argparse, collections, json, re, sys

sys.path.insert(0, "/project/src"); sys.path.insert(0, "/project/scripts")
import cv  # noqa: E402
from htr.calibrate import train_counts  # noqa: E402
from htr.data import TEST_PAGES  # noqa: E402
from htr.decode import lexicon_words  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("name"); ap.add_argument("--lm-prefix", default="/project/models/cv/lmb_f")
ap.add_argument("--general-top", type=int, default=20000); ap.add_argument("--out", default=None)
a = ap.parse_args()

core = lambda w: re.sub(r"[^\wäöüß¤]", "", w.lower())


def lev(x, y):
    d = list(range(len(y) + 1))
    for i, cx in enumerate(x, 1):
        p, d[0] = d[0], i
        for j, cy in enumerate(y, 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (cx != cy))
    return d[-1]


def pairs(ref, hyp):
    """Minimum unit edit alignment. Break ties by most exact matches, then diagonal, delete, insert."""
    m, n = len(ref), len(hyp)
    step = [[None] * (n + 1) for _ in range(m + 1)]
    prev = [(j, 0) for j in range(n + 1)]
    for i, x in enumerate(ref, 1):
        curr = [(i, 0)]
        for j, y in enumerate(hyp, 1):
            eq = x == y
            cost, neg, op = min((prev[j-1][0] + (not eq), prev[j-1][1] - eq, 0),
                                (prev[j][0] + 1, prev[j][1], 1),
                                (curr[-1][0] + 1, curr[-1][1], 2))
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


def hits(ref, hyp):
    """Positions in the original reference, after matching nonempty cores one-to-one."""
    ids = [idx for idx, w in enumerate(ref) if core(w)]
    rc = [core(ref[idx]) for idx in ids]
    hc = [c for c in map(core, hyp) if c]
    return {ids[i] for i, j in pairs(rc, hc) if i is not None and j is not None and rc[i] == hc[j]}


A = cv.arm_lines(a.name)
kinds = collections.Counter(); byfreq = collections.defaultdict(lambda: [0, 0]); inlex = collections.defaultdict(lambda: [0, 0])
offered = collections.Counter(); ex = collections.defaultdict(list); ntok = 0; perpage = collections.defaultdict(lambda: [0, 0])
diagnostics = collections.Counter()
for k, (m, L) in sorted(A.items()):
    held = sorted(set(cv.fold(k)) | set(TEST_PAGES))
    cnt = train_counts(held)
    lex = lexicon_words(f"{a.lm_prefix}{k}", a.general_top)
    lexc = {core(w) for w in lex}
    for key, r in sorted(L.items()):
        ref, hyp = r["text"].split(), (r.get("lm_text") or "").split()
        ntok += len(ref)
        nbest = [nb["text"].split() for nb in (r.get("nbest") or [])[:20]]
        if (nbest[0] if nbest else []) != hyp:
            raise ValueError(f"{key}: 1-best differs from the first proposal")
        ok = hits(ref, hyp)
        reachable = set().union(*(hits(ref, h) for h in nbest))
        first_any = {core(w) for w in hyp}
        all_any = {core(w) for h in nbest for w in h}
        for ri, hi in pairs(ref, hyp):
            rw = ref[ri] if ri is not None else None
            hw = hyp[hi] if hi is not None else None
            if rw == hw:
                continue
            perpage[key[0]][0] += 1
            if rw is None:
                kd = "inserted word" if re.search(r"[a-zäöüß]", core(hw)) else "inserted mark or number"
            elif hw is None:
                kd = "missed word" if re.search(r"[a-zäöüß]", core(rw)) else "missed mark or number"
            elif core(rw) == core(hw):
                kd = "punctuation or case only"
            elif not re.search(r"[a-zäöüß]", core(rw)):
                kd = "mark or number misread"
            else:
                d = lev(core(rw), core(hw))
                kd = "near miss (1-2 letters)" if d <= 2 and len(core(rw)) >= 4 else "other word"
            kinds[kd] += 1
            if len(ex[kd]) < 400:
                ex[kd].append((rw, hw, key))
        for i, rw in enumerate(ref):
            c = core(rw)
            if not c or not re.search(r"[a-zäöüß]", c):
                continue
            n = cnt.get(c, cnt.get(rw.lower(), 0)) if hasattr(cnt, "get") else 0
            b = "never" if n == 0 else "1-2" if n <= 2 else "3-9" if n <= 9 else "10+"
            good = i in ok
            if not good:
                offered["aligned hit in 20" if i in reachable else "no aligned hit in 20"] += 1
                diagnostics["old anywhere credit lost"] += c in first_any
                diagnostics["spelling present in 20 but unaligned"] += c in all_any and i not in reachable
            byfreq[b][0] += good; byfreq[b][1] += 1
            il = "in the decoder's lexicon" if c in lexc else "not in the lexicon"
            inlex[il][0] += good; inlex[il][1] += 1
        perpage[key[0]][1] += len(ref)

tot = sum(kinds.values())
print(f"{ntok} tokens, {tot} word errors = {100 * tot / ntok:.2f} %\n")
print("kind of error")
for kd, n in kinds.most_common():
    print(f"  {kd:28s} {n:4d}  {100 * n / tot:5.1f} %")
print("\nletter words: read right (punctuation ignored) by how often the word is in that fold's training pages")
for b in ("never", "1-2", "3-9", "10+"):
    g, n = byfreq[b]
    print(f"  {b:6s} {g:5d} of {n:5d} = {100 * g / max(n, 1):5.1f} %   wrong: {n - g}")
print("\nby whether the decoder could have written the word")
for b, (g, n) in inlex.items():
    print(f"  {b:26s} {g:5d} of {n:5d} = {100 * g / max(n, 1):5.1f} %   wrong: {n - g}")
print("\nmissed reference letter tokens:", dict(offered), dict(diagnostics))
assert sum(offered.values()) == sum(n - g for g, n in byfreq.values())
print("\nworst pages:", sorted(((round(100 * e / max(n, 1), 1), p, e, n) for p, (e, n) in perpage.items()), reverse=True)[:12])
for kd in ("near miss (1-2 letters)", "other word", "missed word"):
    c = collections.Counter((r, h) for r, h, _ in ex[kd])
    print(f"\n{kd}: most frequent", [(r, h, n) for (r, h), n in c.most_common(25)])
# punctuation ignored; the reading list of page 4 apart
import editdistance  # noqa: E402
tot2 = collections.defaultdict(lambda: [0, 0, 0, 0])
for k, (m, L) in sorted(A.items()):
    for key, r in L.items():
        ref, hyp = r["text"].split(), (r.get("lm_text") or "").split()
        rc, hc = [c for c in map(core, ref) if c], [c for c in map(core, hyp) if c]
        part = "reading list of page 4 (rows 0-13)" if int(key[0]) == 4 and int(key[1]) <= 13 else "all other lines"
        for name in (part, "all lines"):
            t = tot2[name]; t[0] += editdistance.eval(hyp, ref); t[1] += len(ref); t[2] += editdistance.eval(hc, rc); t[3] += len(rc)
print()
for name, t in tot2.items():
    print(f"{name:36s} word errors {t[0]:4d} / {t[1]:4d} = {100 * t[0] / max(t[1], 1):5.2f} %    punctuation ignored {t[2]:4d} / {t[3]:4d} = {100 * t[2] / max(t[3], 1):5.2f} %")
assert tot == tot2["all lines"][0], "raw alignment disagrees with edit distance"
if a.out:
    json.dump(dict(kinds=dict(kinds), by_frequency={b: byfreq[b] for b in byfreq}, in_lexicon={b: v for b, v in inlex.items()}, offered=dict(offered), diagnostics=dict(diagnostics),
                   parts={n: t for n, t in tot2.items()}, examples={k: [(r, h, list(key)) for r, h, key in v] for k, v in ex.items()}),
              open(a.out, "w"), ensure_ascii=False, indent=1)
