"""A reader with knowledge of the language and the subject corrects the recogniser's page readings.

The recogniser's raw (letter-level) reading carries most of what is on the paper; its decoder, with a word list
and a trigram model, cannot use that for words it does not know.  A large language model can: given, for every
row of a page, the raw reading, the first reading and the other readings, it restores the text (folds 0-2 of arm
a1, Opus from text alone: word error 29.3 % -> 19.4 %, never-seen words read right 43 % -> 73 %;
notes/NOTEBOOK.md, 25 Dec 2026).

    correct.py make ARM FOLD OUT_DIR [--alts 8]           page files for the corrector (nothing of the transcription)
    correct.py score ARM FOLD LABEL ANSWERS... [--out F]  word errors of the answers, optical gate, unseen words
    correct.py changes SCORE.json ANSWERS...              how often each declared kind of change was right

The corrector itself is outside this script: any reader that follows config/corrector.md and writes one
pNNN.json per page (only rows it changes, each as "strict" and "best", with the changes declared).  In the
experiments the readers were Claude agents (Opus, Sonnet), each given only its page files and the instructions.
ARM is a folder of blind fold readings under data/cv (cv.py read).
"""
import argparse, collections, glob, json, os, pickle, re, sys

sys.path.insert(0, "/project/src"); sys.path.insert(0, "/project/scripts")


def pairs(a, b):
    """Minimum-edit alignment of two token lists: [(i or None, j or None)]."""
    m, n = len(a), len(b)
    D = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        D[i][0] = i
    for j in range(n + 1):
        D[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            D[i][j] = min(D[i - 1][j - 1] + (a[i - 1] != b[j - 1]), D[i - 1][j] + 1, D[i][j - 1] + 1)
    i, j, o = m, n, []
    while i or j:
        if i and j and D[i][j] == D[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            o.append((i - 1, j - 1)); i -= 1; j -= 1
        elif i and D[i][j] == D[i - 1][j] + 1:
            o.append((i - 1, None)); i -= 1
        else:
            o.append((None, j - 1)); j -= 1
    return o[::-1]


def load_answers(dirs):
    ans, bad = {}, 0
    for d in dirs:
        for f in sorted(glob.glob(f"{d}/p*.json")):
            try:
                j = json.load(open(f, encoding="utf-8"))
            except Exception as e:
                print("unreadable", f, e); bad += 1
                continue
            p = int(re.search(r"p(\d+)\.json", f).group(1))
            for row, v in (j.get("rows") or {}).items():
                ans[(p, int(row))] = v
    return ans, bad


def make(a):
    """One file per page of the fold: every row the recogniser read, in order, with its raw reading, first reading
    and the other distinct readings among its 20."""
    import cv
    os.makedirs(a.out, exist_ok=True)
    squeeze = lambda t: re.sub(r"\s+([.,;:!?)])", r"\1", t).strip()
    n_rows = n_pages = 0
    for p in cv.fold(a.fold):
        d = json.load(open(f"/project/data/cv/{a.arm}/p{p:03d}.json"))
        assert d["blind"], f"page {p} was not read blind"
        out = [f"PAGE {p:03d}", ""]
        for l in d["lines"]:
            first = l.get("lm_text")
            if first is None or not (l.get("nbest") or first.strip()):
                out += [f"row {int(l['line']):02d}   [not read by the recogniser: no text line]", ""]
                continue
            alts, seen = [], {squeeze(first)}
            for nb in l.get("nbest") or []:
                t = squeeze(nb["text"])
                if t not in seen:
                    seen.add(t); alts.append(nb["text"])
            out.append(f"row {int(l['line']):02d}")
            out.append(f"  raw   : {l.get('greedy', '')}")
            out.append(f"  first : {first}")
            for k, t in enumerate(alts[: a.alts], 2):
                out.append(f"  alt {k:<2d}: {t}")
            out.append("")
            n_rows += 1
        open(f"{a.out}/p{p:03d}.txt", "w", encoding="utf-8").write("\n".join(out))
        n_pages += 1
    print(f"fold {a.fold}: {n_pages} pages, {n_rows} rows with readings ->", a.out)


def score(a):
    """Word errors on the fold's scored lines: first reading, the corrector's strict and best rows, and both behind
    an optical gate (a changed row is taken only if the fold model's own CTC score of the new row is not lower than
    that of the first reading by more than T nats).  Recall of letter words by aligned position."""
    import editdistance
    import numpy as np
    import torch
    import torch.nn.functional as F

    import cv
    from htr.calibrate import train_counts
    from htr.charset import encode, normalize
    from htr.data import TEST_PAGES

    torch.set_num_threads(2)
    core = lambda w: re.sub(r"[^a-zäöü]", "", w.lower())
    L = cv.arm_lines(a.arm)[a.fold][1]
    cnt = train_counts(sorted(set(cv.fold(a.fold)) | set(TEST_PAGES)))
    lpf = f"/project/data/cv/_lp/{a.arm.split('_')[0]}_f{a.fold}.full-v1.pkl"        # written by cv_tune.py
    lp = {(r["page"], int(r["line"])): r["lp"] for r in pickle.load(open(lpf, "rb"))["rows"]} if os.path.exists(lpf) else {}
    ans, bad = load_answers(a.dirs)

    def am(key, text):
        x = torch.from_numpy(np.asarray(lp[key])).float()
        y = encode(normalize(text))
        if not y or len(y) > x.shape[0]:
            return -1e9
        return -float(F.ctc_loss(x[:, None, :], torch.tensor([y]), torch.tensor([x.shape[0]]), torch.tensor([len(y)]),
                                 blank=0, reduction="sum", zero_infinity=False))

    clean = lambda t: " ".join(normalize(t).split())
    rows = []
    for key, r in sorted(L.items()):
        k2 = (key[0], int(key[1]))
        first = r.get("lm_text") or ""
        v = ans.get(k2) or {}
        st, be = clean(v.get("strict") or first), clean(v.get("best") or v.get("strict") or first)
        rec = dict(key=k2, ref=r["text"], first=first, strict=st, best=be, kinds=[c.get("kind") for c in v.get("changes") or []])
        if k2 in lp and (st != first or be != first):
            a0 = am(k2, first)
            rec["d_strict"] = am(k2, st) - a0 if st != first else 0.0
            rec["d_best"] = am(k2, be) - a0 if be != first else 0.0
        rows.append(rec)
    err = lambda ref, hyp: editdistance.eval(hyp.split(), ref.split())
    N = sum(len(r["ref"].split()) for r in rows)
    print(f"{a.label}: fold {a.fold}, {len(rows)} scored lines, {N} tokens; answer rows {len(ans)} "
          f"(on scored lines: {sum((r['key'] in ans) for r in rows)}); unreadable files {bad}")

    def report(name, pick):
        e = [err(r["ref"], pick(r)) for r in rows]
        e0 = [err(r["ref"], r["first"]) for r in rows]
        pg = collections.defaultdict(lambda: [0, 0, 0])
        for r, x, y in zip(rows, e, e0):
            t = pg[r["key"][0]]; t[0] += x; t[1] += y; t[2] += len(r["ref"].split())
        P = np.array(list(pg.values()), float)
        ii = np.random.RandomState(0).randint(0, len(P), (10000, len(P)))       # paired bootstrap over pages
        dd = 100 * (P[ii, 0].sum(1) - P[ii, 1].sum(1)) / P[ii, 2].sum(1)
        rec = collections.defaultdict(lambda: [0, 0])
        for r in rows:
            ref, hyp = r["ref"].split(), pick(r).split()
            al = dict(p for p in pairs([core(w) for w in ref], [core(w) for w in hyp]) if p[0] is not None)
            for i, w in enumerate(ref):
                c = core(w)
                if not c:
                    continue
                n = cnt.get(c, 0)
                b = "never" if n == 0 else "1-9" if n <= 9 else "10+"
                j = al.get(i)
                rec[b][1] += 1; rec[b][0] += j is not None and core(hyp[j]) == c
        s = "  ".join(f"{b} {100 * rec[b][0] / max(rec[b][1], 1):.1f}%" for b in ("never", "1-9", "10+"))
        print(f"  {name:34s} {sum(e):4d} errors = {100 * sum(e) / N:5.2f} %  ({100 * (sum(e) - sum(e0)) / N:+.2f}; 95 % "
              f"{np.percentile(dd, 2.5):+.2f}..{np.percentile(dd, 97.5):+.2f})  lines better {sum(x < y for x, y in zip(e, e0))} "
              f"worse {sum(x > y for x, y in zip(e, e0))}   recall: {s}")
        return sum(e)

    res = {"first": report("recogniser, first reading", lambda r: r["first"]),
           "strict": report("corrector, strict", lambda r: r["strict"]),
           "best": report("corrector, best", lambda r: r["best"])}
    for T in (0, 5, 20) if lp else ():
        res[f"strict_gate{T}"] = report(f"strict, optical gate {T} nats", lambda r, T=T: r["strict"] if r.get("d_strict", 0.0) >= -T else r["first"])
    kinds = collections.Counter(k for r in rows for k in r["kinds"])
    print("  kinds of change as declared (scored lines):", dict(kinds))
    if a.out:
        json.dump(dict(label=a.label, fold=a.fold, tokens=N, errors=res, rows=[{k: (list(v) if k == "key" else v) for k, v in r.items()} for r in rows]),
                  open(a.out, "w"), ensure_ascii=False, indent=1)


def changes(a):
    """Every token the corrector changed: right, spoiled (the first reading was right) or still wrong, by the kind
    and the certainty it declared."""
    from htr.charset import normalize
    d = json.load(open(a.score))
    ans, _ = load_answers(a.dirs)
    T = collections.defaultdict(lambda: [0, 0, 0, 0])
    for r in d["rows"]:
        v = ans.get(tuple(r["key"]))
        if not v:
            continue
        first, best, ref = r["first"].split(), r["best"].split(), r["ref"].split()
        f2r = {i: j for i, j in pairs(first, ref) if i is not None}
        b2r = {i: j for i, j in pairs(best, ref) if i is not None}
        decl = [(normalize(str(c.get("to") or "")).split(), c.get("kind") or "?", c.get("sure")) for c in v.get("changes") or []]
        for i, j in pairs(first, best):
            ft, bt = (first[i] if i is not None else None), (best[j] if j is not None else None)
            if ft == bt:
                continue
            kind, sure = "undeclared", None
            for to, k, s in decl:
                if (bt is not None and bt in to) or (bt is None and not to):
                    kind, sure = k, s
                    break
            f_ok = i is not None and f2r.get(i) is not None and ref[f2r[i]] == ft
            b_ok = j is not None and b2r.get(j) is not None and ref[b2r[j]] == bt
            if bt is None:                       # a deletion is right if the deleted token had no partner in the reference
                b_ok = not f_ok and f2r.get(i) is None
            sb = ("?" if not isinstance(sure, (int, float)) else "sure 90+" if sure >= 90 else "sure 75-89" if sure >= 75
                  else "sure 50-74" if sure >= 50 else "sure <50")
            for g in (("kind", kind), ("certainty", sb), ("all", "all")):
                t = T[g]; t[0] += 1; t[1] += b_ok; t[2] += f_ok and not b_ok; t[3] += (not b_ok and not f_ok)
    print(f"{'':10s} {'':12s} {'changed tokens':>14s} {'right':>12s} {'spoiled':>8s} {'still wrong':>12s}")
    for g in sorted(T):
        t = T[g]
        print(f"{g[0]:10s} {g[1]:12s} {t[0]:14d} {t[1]:6d} {100 * t[1] / t[0]:4.0f}% {t[2]:8d} {t[3]:12d}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("make"); s.add_argument("arm"); s.add_argument("fold", type=int); s.add_argument("out"); s.add_argument("--alts", type=int, default=8)
    s = sub.add_parser("score"); s.add_argument("arm"); s.add_argument("fold", type=int); s.add_argument("label"); s.add_argument("dirs", nargs="+"); s.add_argument("--out")
    s = sub.add_parser("changes"); s.add_argument("score"); s.add_argument("dirs", nargs="+")
    a = ap.parse_args()
    dict(make=make, score=score, changes=changes)[a.cmd](a)
