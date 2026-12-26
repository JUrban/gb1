#!/usr/bin/env python
"""The recogniser's frames as proposer of a second word and as judge of an ending (notebook H31; CPU only).

    GB_NO_1927=1 python scripts/frames_second_word.py score FOLD THREADS      -> data/cv/frames_second_word/f{FOLD}.json
    GB_NO_1927=1 python scripts/frames_second_word.py report [--top 30]

`score`: for every scored row of a fold page, the finished blind reading's own text is aligned to the stored frame
outputs of the fold's recogniser (so the word limits are the reading's, nothing of the transcription goes in), and
every letter word gets the optically best lexicon words on its frames (no language model).  The transcription's
word is stored beside it for `report` only.
`report`: (a) at the wrong words, is the transcription's word among the best 5, 10, 30?  (b) the rule "put the
best-scoring other form of the same stem where its score is R times the reading's word's", R fitted on one fold
and applied to the other."""
import argparse, collections, json, os, pickle, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "scripts"), os.path.join(HERE, "src"), HERE]
OUT = os.path.join(HERE, "data/cv/frames_second_word")
core = lambda w: re.sub(r"[^a-zäöü]", "", (w or "").lower().replace("ß", "ss"))
ENDINGS = {"", "e", "en", "er", "es", "em", "n", "s", "t", "te", "ten", "et", "st", "ern", "nen", "ens", "ete", "eten", "end", "ende", "enden", "est", "tes", "ter", "tem"}


def same_stem(a, b):
    """Two forms of one word: a common beginning of at least three letters, and what is left of each is an ending."""
    if a == b:
        return False
    n = 0
    while n < min(len(a), len(b)) and a[n] == b[n]:
        n += 1
    return any(m >= 3 and a[m:] in ENDINGS and b[m:] in ENDINGS for m in range(max(3, n - 2), n + 1))


def cmd_score(a):
    import numpy as np, torch
    torch.set_num_threads(a.threads)
    import scholar_words as SW, cv
    from correct import pairs
    from htr.decode import decoder_settings, lexicon_words
    from htr.evidence import WordScorer
    k = a.fold; lm_dir = f"{HERE}/models/cv/lmb_f{k}"; kw = decoder_settings(lm_dir); top = kw.pop("general_top", None)
    lex = sorted({w for w in lexicon_words(lm_dir, top) if re.fullmatch(r"[a-zäöü]+", w)})
    sc = WordScorer({w: "lex" for w in lex}, dev="cpu"); print(f"fold {k}: lexicon {len(lex)} letter words", flush=True)
    d = pickle.load(open(f"{HERE}/data/cv/_lp/a1_f{k}.full-v1.pkl", "rb")); LP = {(r["page"], int(r["line"])): r["lp"] for r in d["rows"]}
    res = []; T = collections.Counter()
    for p in sorted(cv.load_folds()["folds"][k]["pages"]):
        try:
            rows = SW.page_reading(p)
        except FileNotFoundError:
            continue
        for r in rows:
            if r["ref"] is None or (p, r["row"]) not in LP or not r["toks"]:
                continue
            T["rows"] += 1
            try:
                ev = sc.evidence(torch.from_numpy(np.asarray(LP[(p, r["row"])])), " ".join(r["toks"]), topk=a.top)
            except Exception as e:                                   # a token the alignment cannot spell
                T[f"rows not aligned ({type(e).__name__})"] += 1; continue
            if ev is None or len(ev) != len(r["toks"]):
                T["rows not aligned"] += 1; continue
            m = {j: i for i, j in pairs([core(t) for t in r["ref"]], [core(t) for t in r["toks"]]) if i is not None and j is not None}
            for j, e in enumerate(ev):
                if e.get("kind") != "word":
                    continue
                res.append(dict(page=p, row=r["row"], j=j, y=e["word"], in_lex=e["in_vocab"], support=e["support"], rank=e["rank"], alts=e["alts"],
                                x=core(r["ref"][m[j]]) if j in m else None, p=r["ps"][j] if j < len(r["ps"]) else None))
        print(p, len(res), flush=True)
    os.makedirs(OUT, exist_ok=True); json.dump(dict(counts=dict(T), words=res), open(f"{OUT}/f{k}.json", "w"), ensure_ascii=False)
    print(dict(T), "words", len(res))


def best_form(q):
    """(the best-scoring other form of the reading's word among the stored best words, its score over the reading's word's) or None."""
    if not q["in_lex"] or q["support"] <= 0:
        return None
    for w, pr in q["alts"]:
        if same_stem(w, q["y"]):
            return w, pr / q["support"]
    return None


def rule(words, R):
    T = collections.Counter()
    for q in words:
        if q["x"] is None:
            continue
        b = best_form(q)
        if b is None or b[1] < R:
            continue
        T["changed"] += 1
        T["mended" if q["y"] != q["x"] and b[0] == q["x"] else "broken" if q["y"] == q["x"] else "wrong before and after"] += 1
    return T


def cmd_report(a):
    F = {k: json.load(open(f"{OUT}/f{k}.json", encoding="utf-8")) for k in (0, 1) if os.path.exists(f"{OUT}/f{k}.json")}
    grid = [1, 2, 5, 10, 30, 100, 300, 1000, 10000]
    for k, d in F.items():
        W = [q for q in d["words"] if q["x"] is not None]; T = collections.Counter()
        print(f"fold {k}: {d['counts']} | letter words of the reading with a partner in the transcription: {len(W)}")
        for q in W:
            if q["x"] == q["y"]:
                T["right"] += 1; T["right: the reading's word is the optically best"] += q["rank"] == 1; continue
            tag = "another form" if same_stem(q["x"], q["y"]) else "another word"; al = [w for w, _ in q["alts"]]
            T[f"{tag}"] += 1
            for n in (1, 5, 10, 30):
                T[f"{tag}: the transcription's word among the best {n}"] += q["x"] in al[:n]
            T[f"{tag}: the reading's word not in the lexicon"] += not q["in_lex"]
        for key, v in T.items():
            print(f"   {key}: {v}")
        for R in grid:
            t = rule(W, R); print(f"   ending rule at R = {R}: changed {t['changed']}, mended {t['mended']}, broken {t['broken']}, wrong before and after {t['wrong before and after']}")
    if len(F) == 2:
        tot = collections.Counter()
        for k in (0, 1):
            o = 1 - k; Wo = [q for q in F[o]["words"] if q["x"] is not None]
            R = max(grid, key=lambda R: (rule(Wo, R)["mended"] - rule(Wo, R)["broken"], R))
            t = rule([q for q in F[k]["words"] if q["x"] is not None], R); tot.update(t)
            print(f"fold {k} at the R fitted on fold {o} (R = {R}): mended {t['mended']}, broken {t['broken']}, wrong before and after {t['wrong before and after']}")
        print(f"both folds, each at the other's R: mended {tot['mended']}, broken {tot['broken']}")


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("score"); p.add_argument("fold", type=int); p.add_argument("threads", type=int); p.add_argument("--top", type=int, default=30); p.set_defaults(f=cmd_score)
    p = sub.add_parser("report"); p.set_defaults(f=cmd_report)
    a = ap.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
