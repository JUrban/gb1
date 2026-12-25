"""H10: the chain on photographs of 1929/30 pages that have a finished transcription.
usage: scripts/rehearsal_score.py RUN [--applied DIR] [-v]
Words of each page's transcribed rows against the reading of those rows (word edit distance over the page),
for the first chain (RUN/readings_corrected), with the layout record applied, and after the second pass."""
import argparse, collections, json, os, re, sys
sys.path[:0] = ["/project/scripts/ms1927", "/project/scripts", "/project/src"]
import editdistance
import collate as C
import alignfmt
from formulas import macros_of, expand
from lmtext import toks_to_text
S = C.S
NAMES = {"P3060481_L": 30, "P3060481_R": 31, "P3060492_L": 52, "P3060492_R": 53, "P3060510_L": 88, "P3060510_R": 89, "P3060525_L": 118, "P3060525_R": 119}
DEV = {30, 53, 89, 118}
M = macros_of(open("/project/PB-MathLog27-30.tex", encoding="utf-8").read())

def key_rows(page):
    """{row: (tokens of the transcription, approximate alignment)} for rows that have transcribed text."""
    al = alignfmt.load(page); blk = alignfmt.block_of(page); out = {}
    for lid, rec in sorted(al.items()):
        if not isinstance(rec["spec"], list):
            continue
        toks = [blk["tokens"][i] for i in rec["spec"] if i < len(blk["tokens"])]
        toks = [t for t in toks if not (t.get("ed") or t["k"] in ("gap", "note") or t.get("cancelled"))]
        if toks:
            out[lid] = (toks, bool(rec.get("approx")), [i for i in rec["spec"] if i < len(blk["tokens"])])
    return out

def in_order(page, kr):
    """Tokens of the kept rows in the order of the transcription (which is the editor's reading order, not always the rows')."""
    blk = alignfmt.block_of(page); idx = sorted({i for v in kr.values() for i in v[2]})
    return [t for t in (blk["tokens"][i] for i in idx) if not (t.get("ed") or t["k"] in ("gap", "note") or t.get("cancelled"))]

def text_of(l):
    c = l.get("corrected")
    if c is not None:
        return "" if c.get("emptied") is not None else (c.get("text") if c.get("text") is not None else l.get("lm_text", ""))
    return l.get("lm_text", l.get("greedy", ""))

def matched(ref, hyp):
    R = [("w", w, w) for w in ref]; H = [("w", w, w, True) for w in hyp]
    return {i for i, j in C.align_mixed(R, H) if i is not None and j is not None and ref[i] == hyp[j]}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("run"); ap.add_argument("--applied"); ap.add_argument("-v", action="store_true"); ap.add_argument("--all-rows", action="store_true", help="also rows whose alignment is marked approximate")
    a = ap.parse_args(); C.a.run = a.run; C.a.names = list(NAMES); C.a.mapping = dict(NAMES); C.a.nums = sorted(NAMES.values()); C.a.fkey = {}
    have_layout = os.path.isdir(f"{a.run}/readings_corrected_layout_marked"); lists = C.run_lists() if have_layout else {}
    T = collections.defaultdict(collections.Counter); F = collections.defaultdict(collections.Counter)
    for name, page in NAMES.items():
        g = "unseen pages (30, 53, 89, 118)" if page in DEV else "facing pages (in the recogniser's training)"
        kr = {r: v for r, v in key_rows(page).items() if a.all_rows or not v[1]}; rows = set(kr)
        kt = in_order(page, kr); ref = S.words(toks_to_text(kt)); T[g]["words"] += len(ref); T[g]["rows"] += len(rows)
        roworder = S.words(" ".join(toks_to_text(v[0]) for r, v in sorted(kr.items()))); T[g]["pages where the transcription's order is not the rows'"] += roworder != ref
        C.a.fkey[str(page)] = [["m", expand(t["t"], M)] if t["k"] == "m" else ["w", t["t"]] for t in kt]
        R0 = {l["line"]: l for l in json.load(open(f"{a.run}/readings_corrected/{name}.json", encoding="utf-8"))["lines"]}
        hyp = {"first chain": S.words(" ".join(text_of(R0[r]) for r in sorted(rows) if r in R0))}; toks = {}
        if name in lists:
            toks["layout"] = [t for t in lists[name] if t["row"] in rows and (t.get("pg") or name) == name]
            hyp["with the layout record"] = C.wordlist(toks["layout"])
        if a.applied and os.path.exists(f"{a.applied}/{name}.json"):
            toks["collated"] = [t for t in json.load(open(f"{a.applied}/{name}.json", encoding="utf-8"))["tokens"] if t["row"] in rows and (t.get("pg") or name) == name]
            hyp["after the second pass"] = C.wordlist(toks["collated"])
        m0 = None
        for k, h in hyp.items():
            e = editdistance.eval(ref, h); T[g][k] += e; mt = matched(ref, h)
            if k == "first chain": m0 = mt
            if k == "after the second pass":
                base = matched(ref, hyp.get("with the layout record", hyp["first chain"]))
                T[g]["repaired by the second pass"] += len(mt - base); T[g]["broken by the second pass"] += len(base - mt)
                if a.v:
                    print(f"  p{page:03d} repaired: {[ref[i] for i in sorted(mt - base)]}"); print(f"  p{page:03d} broken:   {[ref[i] for i in sorted(base - mt)]}")
            if a.v: print(f"  p{page:03d} {k:24s} {e:3d} / {len(ref)}")
        for k, tk in toks.items():
            st, notes = C.formulas(page, {name: tk}, {name})
            for kk, vv in st.items(): F[(g, k)][kk] += vv
            if a.v and k == "collated":
                print("\n".join(notes))
    for g in sorted(T, reverse=True):
        c = T[g]; print(f"\n{g}: {c['words']} words in {c['rows']} rows")
        for k in ("first chain", "with the layout record", "after the second pass"):
            if k in c or k == "first chain": print(f"   {k:24s} {c[k]:3d} = {100 * c[k] / max(c['words'], 1):.1f} %")
        print(f"   pages where the transcription's order is not the rows': {c[chr(112) + 'ages where the transcription' + chr(39) + 's order is not the rows' + chr(39)]}")
        if "repaired by the second pass" in c or "broken by the second pass" in c: print(f"   words repaired by the second pass {c['repaired by the second pass']}, broken {c['broken by the second pass']}")
        for (gg, k), st in sorted(F.items()):
            if gg == g and st["n"]: print(f"   formulas ({k}): {st['n']} in the transcription; symbol for symbol {st['exact']}, off {st['off']} (alphabet only {st['alphabet']}), unread {st['unread']}; read where the transcription has none {st['extra']}; symbols wrong {st['wrong']} of {st['symbols']}")
main()
