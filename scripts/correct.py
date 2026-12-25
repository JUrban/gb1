"""A reader with knowledge of the language and the subject corrects the recogniser's page readings.

The recogniser's raw (letter-level) reading carries most of what is on the paper; its decoder, with a word list
and a trigram model, cannot use that for words it does not know.  A large language model can: given, for every
row of a page, the raw reading, the first reading and the other readings, it restores the text (folds 0-2 of arm
a1, Opus from text alone: word error 29.3 % -> 19.4 %, never-seen words read right 43 % -> 73 %;
notes/NOTEBOOK.md, 25 Dec 2026).

    correct.py make ARM FOLD OUT_DIR [--alts 8] [--fields raw,first,alts]   page files for the corrector (nothing of the transcription)
    correct.py examples ARM FOLD OUT.md [--n 120]         worked examples from the other folds (raw, first, true)
    correct.py score ARM FOLD LABEL ANSWERS... [--out F]  word errors of the answers, optical gate, unseen words
    correct.py changes SCORE.json ANSWERS...              how often each declared kind of change was right
    correct.py calibrate ARM ANSWERS/f{fold} [--out F]    probability that a word of the corrected text is right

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


def raw_with_alternatives(lp, lo=0.6, alt=0.15, ins=0.35):
    """The letter-by-letter reading with the network's hesitations: [a|b] where the letter a was weak and b its
    rival, a? where a weak letter has no rival (it may not be there), (b) where no letter was written but b nearly was."""
    import numpy as np
    from htr.charset import ITOS
    sym = lambda j: "_" if ITOS[j] == " " else ITOS[j]
    P = np.exp(np.asarray(lp)); am = P.argmax(1); T = len(am)
    runs, t = [], 0
    while t < T:
        t0 = t
        while t < T and am[t] == am[t0]:
            t += 1
        runs.append((int(am[t0]), t0, t))
    letters = [c for c, _, _ in runs if c]
    out, k = [], 0
    for c, t0, t1 in runs:
        seg = P[t0:t1]
        if c == 0:
            q = seg[:, 1:].max(0); j = int(q.argmax()) + 1
            prev, nxt = (letters[k - 1] if k else 0), (letters[k] if k < len(letters) else 0)
            if q.max() > ins and j not in (prev, nxt) and ITOS[j] != " ":
                out.append(f"({sym(j)})")
            continue
        k += 1
        q = seg.max(0).copy(); conf = q[c]; q[c] = 0; q[0] = 0; j = int(q.argmax())
        if conf < lo and q[j] > alt:
            out.append(f"[{sym(c)}|{sym(j)}]")
        elif conf < lo and ITOS[c] != " ":
            out.append(ITOS[c] + "?")
        else:
            out.append(ITOS[c])
    return "".join(out)


ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
squeeze = lambda t: re.sub(r"\s+([.,;:!?)])", r"\1", t).strip()


def row_block(l, fields=("raw", "first", "alts"), n_alts=8, raw_alt=None):
    """Lines of a page file for one row: its raw reading, first reading and the other distinct readings among
    its 20; or the note that the recogniser has no reading.  Returns (lines, row was read)."""
    first, row = l.get("lm_text"), int(l["line"])
    if first is None or not (l.get("nbest") or first.strip()):
        return [f"row {row:02d}   [not read by the recogniser: no text line]", ""], False
    alts, seen = [], {squeeze(first)}
    for nb in l.get("nbest") or []:
        t = squeeze(nb["text"])
        if t not in seen:
            seen.add(t); alts.append(nb["text"])
    out = [f"row {row:02d}"]
    if "raw" in fields:
        out.append(f"  raw   : {l.get('greedy', '')}")
    if raw_alt is not None and raw_alt != l.get("greedy", ""):
        out.append(f"  raw*  : {raw_alt}")
    if "first" in fields:
        out.append(f"  first : {first}")
    out += [f"  alt {k:<2d}: {t}" for k, t in enumerate(alts[:n_alts] if "alts" in fields else [], 2)]
    return out + [""], True


def make(a):
    """One file per page of the fold: every row the recogniser read, in order, with its raw reading, first reading
    and the other distinct readings among its 20."""
    import cv
    os.makedirs(a.out, exist_ok=True)
    fields = set(a.fields.split(","))            # ablations: what the corrector is shown
    lp = {}
    if "rawalt" in fields:
        lpf = f"/project/data/cv/_lp/{a.arm.split('_')[0]}_f{a.fold}.full-v1.pkl"
        lp = {(r["page"], int(r["line"])): r["lp"] for r in pickle.load(open(lpf, "rb"))["rows"]}
    n_rows = n_pages = 0
    known, gaps = {}, []
    if a.replay:                                 # replay of the real situation: most rows of a page are transcribed
        m, K = (int(x) for x in a.replay.split("/"))
        for n, (key, r) in enumerate(sorted(cv.arm_lines(a.arm)[a.fold][1].items(), key=lambda x: (x[0][0], int(x[0][1])))):
            if n % K == m:
                gaps.append([key[0], int(key[1])])
            else:
                known[(key[0], int(key[1]))] = r["text"]
    for p in cv.fold(a.fold):
        d = json.load(open(f"/project/data/cv/{a.arm}/p{p:03d}.json"))
        assert d["blind"], f"page {p} was not read blind"
        out = [f"PAGE {p:03d}", ""]
        for l in d["lines"]:
            if (p, int(l["line"])) in known:
                out += [f"row {int(l['line']):02d}", f"  known : {known[(p, int(l['line']))]}", ""]
                continue
            ra = raw_with_alternatives(lp[(p, int(l["line"]))]) if "rawalt" in fields and (p, int(l["line"])) in lp else None
            block, read = row_block(l, fields, a.alts, ra)
            out += block
            n_rows += read
        open(f"{a.out}/p{p:03d}.txt", "w", encoding="utf-8").write("\n".join(out))
        n_pages += 1
    if a.replay:
        json.dump(gaps, open(f"{a.out.rstrip('/')}.gaps.json", "w"))
        print(f"replay {a.replay}: {len(known)} rows shown with their transcription, {len(gaps)} scored rows left to read")
    print(f"fold {a.fold}: {n_pages} pages, {n_rows} rows with readings ->", a.out)


def reading_pages(folder, pages="all"):
    """[(page number, reading file)] of a readings folder"""
    want = None if pages == "all" else {int(x) for x in pages.split(",")}
    got = [(int(re.search(r"p(\d+)\.json", f).group(1)), f) for f in sorted(glob.glob(f"{folder}/p*.json"))]
    return [(p, f) for p, f in got if want is None or p in want]


CONTEXT_ONLY = {"F": "formula", "X": "other  "}     # line kinds (src/edition/build.py) that the production pass does not read


def page_file(d, page, known=False, n_alts=8):
    """Text of the page file of a reading (src/htr/read_pages.py).  With `known`, the rows the editors transcribed
    are shown with their transcription instead of the recogniser's reading; that needs a reading that is not blind
    (a blind reading is the test of the method: its transcription must not reach the corrector).  Rows that are
    only a formula or are not text (page numbers, rules) are then shown as one line of context and not read.
    Returns (text, rows to read, rows known)."""
    assert not (known and d.get("blind")), "a blind reading must not show transcribed rows"
    out, n, k = [f"PAGE {page:03d}", ""], 0, 0
    for l in d["lines"]:
        if known and l.get("spec") == "T" and (l.get("text") or "").strip():
            out += [f"row {int(l['line']):02d}", f"  known : {l['text']}", ""]
            k += 1
            continue
        if known and l.get("spec") in CONTEXT_ONLY:           # a formula row or a row that is not text: context only
            out += [f"row {int(l['line']):02d}", f"  {CONTEXT_ONLY[l['spec']]} : {(l.get('lm_text') or '').strip() or '¤'}", ""]
            continue
        block, read = row_block(l, n_alts=n_alts)
        out += block
        n += read
    return "\n".join(out), n, k


def pages(a):
    """Page files for the corrector from a readings folder (any model, any pages)."""
    os.makedirs(a.out, exist_ok=True)
    n = k = 0
    got = reading_pages(a.readings, a.pages)
    for p, f in got:
        text, dn, dk = page_file(json.load(open(f, encoding="utf-8")), p, a.known, a.alts)
        open(f"{a.out}/p{p:03d}.txt", "w", encoding="utf-8").write(text)
        n += dn; k += dk
    print(f"{len(got)} pages, {n} rows to read, {k} rows shown with their transcription ->", a.out)


def category_p(cal, cat):
    """Probability that a token of this category is right: its smoothed cell, else its kind, else the average."""
    c = cal["categories"].get(cat)
    return float(c["p"] if c else cal["kinds"].get(cat.split()[0], cal["overall"]))


def corrected_line(l, v, cal, page_seen=True):
    """The `corrected` entry of a reading line: the corrector's text with, per token, where it comes from and the
    calibrated probability that it is right (config/corrector_calibration.json).
    l: line of a reading; v: the corrector's answer for the row (None: it left the row as it was).
    Returns None for a line without reading."""
    from htr.charset import normalize
    first = (l.get("lm_text") or "").split()
    if not first:
        return None
    clean = lambda t: " ".join(normalize(t).split())
    v = v or {}
    cf = l.get("confusion") or []
    aligned = len(cf) == len(first)
    conf = [c[1] for c in cf] if aligned else None
    decl = declarations(v)

    def words(field, table):
        final = clean(v.get(field) or v.get("strict") or " ".join(first)).split()
        marks = word_marks(first, conf, final, decl)
        f2i = {j: i for i, j in pairs(first, final) if j is not None}
        out = []
        for j, (tok, cat, was) in enumerate(marks):
            w = dict(tok=tok, cat=cat, p=round(category_p(table, cat), 4))
            if cat.startswith("kept"):
                i = f2i.get(j)
                if aligned and i is not None:
                    w["alts"] = [[x, round(float(q), 4)] for x, q in (cf[i][2] or [])[:4]]
            elif was is not None:
                w["first"] = was
            out.append(w)
        return final, out

    final, ws = words("strict", cal["strict"])
    out = dict(text=" ".join(final), words=ws, changed=bool(v.get("changes")) or final != first)
    best, wb = words("best", cal.get("best") or cal["strict"])
    if best != final:                              # conjectures: offered as guesses, never as the reading
        out["best"] = " ".join(best)
        s2b = {i: j for i, j in pairs(final, best) if i is not None}
        for i, w in enumerate(ws):
            j = s2b.get(i)
            if j is not None and best[j] != w["tok"]:
                w["guess"] = [best[j], wb[j]["p"]]
    return out


def apply(a):
    """Readings with the corrector's result: a copy of the readings folder in which every line of a page the
    corrector has answered carries `corrected` (see corrected_line).  src/edition/machine.py reads it."""
    cal = json.load(open(a.cal))
    ans, bad = load_answers(a.dirs)
    assert not bad, "unreadable answer files"
    seen = {int(re.search(r"p(\d+)\.json", f).group(1)) for d in a.dirs for f in glob.glob(f"{d}/p*.json")}
    os.makedirs(a.out, exist_ok=True)
    n_pages = n_lines = n_changed = 0
    for p, f in reading_pages(a.readings, a.pages):
        d = json.load(open(f, encoding="utf-8"))
        if p in seen:
            for l in d["lines"]:
                c = corrected_line(l, ans.get((p, int(l["line"]))), cal)
                if c is not None:
                    l["corrected"] = c
                    n_lines += 1; n_changed += c["changed"]
            d["corrector"] = dict(answers=[os.path.relpath(x, ROOT) if x.startswith(ROOT) else x for x in a.dirs], calibration=os.path.relpath(a.cal, ROOT) if a.cal.startswith(ROOT) else a.cal)
            n_pages += 1
        json.dump(d, open(f"{a.out}/p{p:03d}.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(f"{n_pages} pages with answers, {n_lines} lines carry the corrector's reading, {n_changed} of them changed ->", a.out)


def examples(a):
    """Worked examples for the corrector: rows of OTHER pages (the other folds, read blind by their own fold models)
    with the recogniser's readings and what the transcription has.  Nothing of the fold itself."""
    import random
    import cv
    L = cv.arm_lines(a.arm)
    rows = []
    for k, (_, lines) in L.items():
        if k == a.fold:
            continue
        for key, r in sorted(lines.items()):
            assert key[0] not in cv.fold(a.fold)
            if r.get("lm_text") is not None and r.get("greedy") is not None:
                rows.append((key, r))
    random.Random(a.seed).shuffle(rows)
    rows = sorted(rows[: a.n], key=lambda x: (x[0][0], int(x[0][1])))
    out = ["# Examples from other pages of the same manuscript", "",
           "Each example is one row: the recogniser's `raw` and `first` reading, and `true`: what the editors'",
           "transcription has for that row.  The rows are a random sample; they are not consecutive.", ""]
    for key, r in rows:
        out += [f"  raw   : {r['greedy']}", f"  first : {r['lm_text']}", f"  true  : {r['text']}", ""]
    open(a.out, "w", encoding="utf-8").write("\n".join(out))
    print(f"{len(rows)} example rows from folds {sorted(k for k in L if k != a.fold)} ->", a.out)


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
    if getattr(a, "readings", None):             # any blind reading: its transcribed lines, selected as in the folds
        from htr.paired import lines_of
        pages = [int(x) for x in a.pages.split(",")]
        heads = [json.load(open(f"{a.readings}/p{p:03d}.json")) for p in pages]
        assert all(h["blind"] for h in heads), "only a blind reading can be scored"
        L = lines_of(a.readings, pages)
        from htr.data import DEV_PAGES
        held = sorted({q for h in heads for q in (h.get("heldout") or [])}) or sorted(DEV_PAGES + TEST_PAGES)   # older files do not record it
        assert set(pages) <= set(held), "the reading model has seen some of these pages"
        a.arm, a.fold, a.only = "-", "-", None
    else:
        L = cv.arm_lines(a.arm)[a.fold][1]
        held = sorted(set(cv.fold(a.fold)) | set(TEST_PAGES))
    if a.only:                                   # e.g. the rows a replay left to read
        keep = {tuple(k) for k in json.load(open(a.only))}
        L = {k: v for k, v in L.items() if (k[0], int(k[1])) in keep}
    cnt = train_counts(held)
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
        decl = [(normalize(str(c.get("to") or "")).split(), c.get("kind") or "?", c.get("sure"), normalize(str(c.get("from") or "")).split())
                for c in v.get("changes") or []]
        for i, j in pairs(first, best):
            ft, bt = (first[i] if i is not None else None), (best[j] if j is not None else None)
            if ft == bt:
                continue
            # the declaration this token belongs to: one that names the new word and the word it replaced; if
            # none names both (the reader quoted a longer or shorter stretch), the first that names the new word
            fit = [(k, s, ft is not None and ft in frm) for to, k, s, frm in decl if (bt is not None and bt in to) or (bt is None and not to)]
            kind, sure = next(((k, s) for k, s, both in fit if both), fit[0][:2] if fit else ("undeclared", None))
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


def declarations(v):
    """[(tokens of the new wording, kind, certainty, tokens of the old wording)] of a corrector's answer for a row."""
    from htr.charset import normalize
    return [(normalize(str(c.get("to") or "")).split(), c.get("kind") or "?", c.get("sure"), normalize(str(c.get("from") or "")).split())
            for c in (v or {}).get("changes") or []]


def word_marks(first, conf, final, declared):
    """Every token of the corrected row with where it comes from: [(token, category, word of the first reading)].
    category: 'kept <bucket of the recogniser's posterior>' or '<kind> <bucket of the stated certainty>'.
    first, final: token lists; conf: the recogniser's posterior per token of first (or None);
    declared: [(tokens of the new wording, kind, certainty, tokens of the old wording)] from the corrector's answer
    (the old wording may be left out).  A changed word takes the kind and certainty of the declaration whose new
    wording holds it and whose old wording holds the word it replaces; only when no declaration fits both does the
    first one whose new wording holds it count.  (Before 25 Dec 2026 the first such declaration always won, so that
    of two different words corrected to the same word the second carried the certainty of the first.)"""
    out = []
    for i, j in pairs(first, final):
        if j is None:
            continue
        ft, bt = (first[i] if i is not None else None), final[j]
        if ft == bt:
            p = conf[i] if conf and i < len(conf) and conf[i] is not None else None
            b = "p?" if p is None else "p95+" if p >= 0.95 else "p80-95" if p >= 0.8 else "p50-80" if p >= 0.5 else "p<50"
            out.append((bt, "kept " + b, ft))
            continue
        kind, sure = "undeclared", None
        hold = [d for d in declared if bt in d[0]]
        both = [d for d in hold if ft is not None and len(d) > 3 and ft in d[3]]
        if both or hold:
            kind, sure = (both or hold)[0][1:3]
        b = ("s?" if not isinstance(sure, (int, float)) else "s90+" if sure >= 90 else "s75-89" if sure >= 75
             else "s50-74" if sure >= 50 else "s<50")
        out.append((bt, f"{kind} {b}", ft))
    return out


def fold_marks(arm, k, dirs, field="strict"):
    """word_marks of every scored line of a fold with whether the token is right: [(category, right, page)]"""
    import cv
    from htr.charset import normalize
    L = cv.arm_lines(arm)[k][1]
    ans, _ = load_answers(dirs)
    clean = lambda t: " ".join(normalize(t).split())
    rows = []
    for key, r in sorted(L.items()):
        first = (r.get("lm_text") or "").split()
        cf = r.get("confusion") or []
        conf = [c[1] for c in cf] if len(cf) == len(first) else None
        v = ans.get((key[0], int(key[1]))) or {}
        final = clean(v.get(field) or v.get("strict") or " ".join(first)).split()
        decl = declarations(v)
        ref = r["text"].split()
        f2r = {j: i for i, j in pairs(ref, final) if j is not None}
        for j, (tok, cat, _) in enumerate(word_marks(first, conf, final, decl)):
            i = f2r.get(j)
            rows.append((cat, i is not None and ref[i] == tok, key[0]))
    return rows


def calibrate(a):
    """Probability that a word of the corrected text is right, by where it comes from; fitted on fold readings.
    Reports the table of all folds and a leave-one-fold-out check, writes the table of all folds."""
    folds = [int(x) for x in a.folds.split(",")]
    data = {k: fold_marks(a.arm, k, [d.replace("{fold}", str(k)) for d in a.dirs], a.field) for k in folds}

    def table(ks):
        t = collections.defaultdict(lambda: [0, 0])
        for k in ks:
            for cat, ok, _ in data[k]:
                t[cat][0] += 1; t[cat][1] += ok
        g = collections.defaultdict(lambda: [0, 0])          # pooled over buckets, as prior for small cells
        for cat, (n, r) in t.items():
            g[cat.split()[0]][0] += n; g[cat.split()[0]][1] += r
        allp = sum(v[1] for v in t.values()) / max(sum(v[0] for v in t.values()), 1)
        P = {}
        for cat, (n, r) in t.items():
            gn, gr = g[cat.split()[0]]
            prior = (gr + 4 * allp) / (gn + 4)
            P[cat] = (r + 8 * prior) / (n + 8)
        return t, P, {c: (gr + 4 * allp) / (gn + 4) for c, (gn, gr) in g.items()}, allp

    t, P, G, allp = table(folds)
    print(f"{'category':22s} {'tokens':>7s} {'right':>7s} {'smoothed':>9s}")
    for cat in sorted(t):
        n, r = t[cat]
        print(f"{cat:22s} {n:7d} {100 * r / n:6.1f}% {100 * P[cat]:8.1f}%")
    cls = lambda p: "H" if p >= 0.90 else "M" if p >= 0.60 else "L" if p >= 0.30 else "U"
    if len(folds) > 1:
        acc = collections.defaultdict(lambda: [0, 0, 0.0])
        for k in folds:
            _, Pk, Gk, ak = table([x for x in folds if x != k])
            for cat, ok, _ in data[k]:
                p = Pk.get(cat, Gk.get(cat.split()[0], ak))
                c = acc[cls(p)]; c[0] += 1; c[1] += ok; c[2] += p
        print("leave one fold out, by confidence class (H >= 0.90, M >= 0.60, L >= 0.30, U below):")
        for c in "HMLU":
            n, r, sp = acc[c]
            if n:
                print(f"   {c}: {n:5d} tokens, predicted {100 * sp / n:5.1f} %, right {100 * r / n:5.1f} %")
    if a.out:
        json.dump(dict(arm=a.arm, field=a.field, folds=folds, tokens=sum(v[0] for v in t.values()), overall=allp,
                       categories={c: dict(n=t[c][0], right=t[c][1], p=round(P[c], 4)) for c in sorted(t)},
                       kinds={c: round(v, 4) for c, v in sorted(G.items())}), open(a.out, "w"), indent=1)
        print("written", a.out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("make"); s.add_argument("arm"); s.add_argument("fold", type=int); s.add_argument("out"); s.add_argument("--alts", type=int, default=8)
    s.add_argument("--fields", default="raw,first,alts", help="what each row shows : any of raw,rawalt,first,alts")
    s.add_argument("--replay", help="M/K: every K-th scored row (offset M) is left to read, the other scored rows are shown with their transcription")
    s = sub.add_parser("examples"); s.add_argument("arm"); s.add_argument("fold", type=int); s.add_argument("out")
    s.add_argument("--n", type=int, default=120); s.add_argument("--seed", type=int, default=0)
    s = sub.add_parser("score"); s.add_argument("arm"); s.add_argument("fold", type=int); s.add_argument("label"); s.add_argument("dirs", nargs="+"); s.add_argument("--out")
    s.add_argument("--only", help="JSON list of [page, row]: score these rows only")
    s = sub.add_parser("score-pages"); s.add_argument("readings"); s.add_argument("label"); s.add_argument("dirs", nargs="+"); s.add_argument("--pages", required=True); s.add_argument("--out")
    s = sub.add_parser("changes"); s.add_argument("score"); s.add_argument("dirs", nargs="+")
    s = sub.add_parser("pages"); s.add_argument("readings"); s.add_argument("out"); s.add_argument("--pages", default="all"); s.add_argument("--alts", type=int, default=8)
    s.add_argument("--known", action="store_true", help="show transcribed rows with their transcription (never for a blind reading)")
    s = sub.add_parser("apply"); s.add_argument("readings"); s.add_argument("out"); s.add_argument("dirs", nargs="+"); s.add_argument("--pages", default="all")
    s.add_argument("--cal", default=f"{ROOT}/config/corrector_calibration.json")
    s = sub.add_parser("calibrate"); s.add_argument("arm"); s.add_argument("dirs", nargs="+", help="answer folders; {fold} is replaced by the fold number")
    s.add_argument("--folds", default="0,1,2"); s.add_argument("--field", default="strict"); s.add_argument("--out")
    a = ap.parse_args()
    {"make": make, "examples": examples, "score": score, "score-pages": score, "changes": changes, "calibrate": calibrate, "pages": pages, "apply": apply}[a.cmd](a)
