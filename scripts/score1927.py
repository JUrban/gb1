#!/usr/bin/env python
"""Score a pipeline run on photographs against a transcription that is given by page block, not by row.

    scripts/score1927.py OUT [--sub readings|readings_corrected] [--map data/ms1927/mapping.json] [--min-words 30]
                         [--cuts K [--gap G]]
    scripts/score1927.py --control OUT_OF_1929_30_RUN     the same measure on pages whose rows are known

Measure.  The words of a reference block (lower case, punctuation removed, formula marks and tokens without a
letter dropped) are aligned as an INFIX against the words of the pages the block can stand on, in reading order
(rows top to bottom, pages in order): words of the reading before and after the block are free, everything
inside counts.  Errors of a block = the smallest edit distance (substitutions, missing words, extra words) over
all such windows; the rate is errors / reference words.  Rows that the editors did not transcribe at the edge of a
block cost nothing; untranscribed rows in the middle of a block count as extra words (so the measure errs
against the reading).

Which pages a block can stand on: `mapping.json` gives for each photographed page (name in OUT/pages.json) its
manuscript page number or null; a block with page number N is searched in the pages numbered N up to (not
including) the number of the next block.  The mapping is made from the order of the photographs and the page
numbers on the sheets and is fixed before anything is scored.

Blocks that are excerpts (`--cuts K`).  The one-window measure takes a block for one unbroken passage.  On the
formula pages of the notebook the editors transcribed the prose and left out what stands between (rows of
formulas, in one case three pages), and the file gives the passages as one block; the one window then has to throw
a passage away whole (25 December: 246 errors in nine blocks, of which 161 were passages the reading had).  With
`--cuts K` a block may be cut in up to K places; each piece is searched as its own window, the pieces in order,
and the words of the reading between two pieces are free if at least `--gap` words (default 15) are skipped.  A
shorter stretch cannot be skipped and counts as extra words, as before, so struck text or an insertion inside a
passage is still charged.  K = 0 is the measure above.  Figures made with cuts must say so."""
import argparse, json, os, re, sys

ROOT = "/project"
sys.path.insert(0, f"{ROOT}/src")
from htr.charset import normalize          # noqa: E402

LETTER = re.compile(r"[a-zäöü]")


def words(text):
    out = []
    for t in " ".join(normalize(x) for x in text.split("\n")).split():      # line by line: normalize() drops the line break itself
        t = re.sub(r"[^a-zäöü0-9]", "", t)
        if LETTER.search(t):
            out.append(t)
    return out


def infix(ref, hyp):
    """(errors, end) of the best window of hyp for ref: Sellers' algorithm, free start and end in hyp."""
    prev = [0] * (len(hyp) + 1)
    for i, r in enumerate(ref, 1):
        cur = [i] + [0] * len(hyp)
        for j, h in enumerate(hyp, 1):
            cur[j] = min(prev[j - 1] + (r != h), prev[j] + 1, cur[j - 1] + 1)
        prev = cur
    e = min(prev)
    return e, prev.index(e)


def pieces(ref, hyp, cuts=0, gap=15):
    """(errors, pieces) of the best way to find ref in hyp as up to cuts + 1 windows in order.
    pieces = [(ref_from, ref_to, hyp_from, hyp_to, errors)]: ref[ref_from:ref_to] was matched in
    hyp[hyp_from:hyp_to].  Between two pieces at least `gap` words of hyp are skipped, at no cost.
    With cuts = 0 the errors are those of `infix`."""
    INF = 10 ** 9
    n, m = len(ref), len(hyp)
    D = [[[0] * (m + 1)] if k == 0 else [[INF] * (m + 1)] for k in range(cuts + 1)]      # D[k][i][j], k cuts used
    B = [[[None] * (m + 1)] for _ in range(cuts + 1)]
    for i in range(1, n + 1):
        for k in range(cuts + 1):
            pd, cd, cb = D[k][i - 1], [INF] * (m + 1), [None] * (m + 1)
            cd[0], cb[0] = min(pd[0] + 1, INF), ("-", k, 0)
            for j in range(1, m + 1):
                a, b = pd[j - 1] + (ref[i - 1] != hyp[j - 1]), pd[j] + 1
                cd[j], cb[j] = (a, ("s", k, j - 1)) if a <= b else (b, ("-", k, j))
            D[k].append(cd); B[k].append(cb)
        for k in range(cuts + 1):
            cd, cb = D[k][i], B[k][i]
            if k > 0 and i < n:                                  # a cut after reference word i: go on `gap` or more words later
                low, best, arg = D[k - 1][i], INF, None
                for j in range(gap, m + 1):
                    if low[j - gap] < best:
                        best, arg = low[j - gap], j - gap
                    if best < cd[j]:
                        cd[j], cb[j] = best, ("J", k - 1, arg)
            for j in range(1, m + 1):                            # extra words of the reading
                if cd[j - 1] + 1 < cd[j]:
                    cd[j], cb[j] = cd[j - 1] + 1, ("+", k, j - 1)
    e, k, j = min((D[k][n][j], k, j) for k in range(cuts + 1) for j in range(m + 1))
    i, out, end_i, end_j, at_end = n, [], n, j, e
    while i > 0:
        op, k2, j2 = B[k][i][j]
        if op == "J":
            out.append((i, end_i, j, end_j, at_end - D[k][i][j]))
            end_i, end_j, at_end, k, j = i, j2, D[k2][i][j2], k2, j2
        elif op == "s":
            i, j = i - 1, j2
        elif op == "-":
            i -= 1
        else:
            j = j2
    out.append((0, end_i, j, end_j, at_end))
    return e, out[::-1]


def not_found(ref, hyp):
    """Reference words that do not occur in the reading in order: len(ref) minus the longest common subsequence.
    Unlike the error count it is not raised by words the reading has and the transcription leaves out (struck-out ink,
    marginal notes, ink shown in two row strips)."""
    prev = [0] * (len(hyp) + 1)
    for x in ref:
        cur = [0]
        for j, y in enumerate(hyp, 1):
            cur.append(prev[j - 1] + 1 if x == y else max(prev[j], cur[j - 1]))
        prev = cur
    return len(ref) - prev[-1]


def row_text(l):
    c = l.get("corrected")
    if c is not None:
        return "" if c.get("emptied") is not None else (c["text"] if c.get("text") is not None else l.get("lm_text", ""))
    return l.get("lm_text", l.get("greedy", ""))


def page_words(out, sub, name):
    p = f"{out}/{sub}/{name}.json"
    if not os.path.exists(p):
        return None
    return [w for l in json.load(open(p, encoding="utf-8"))["lines"] for w in words(row_text(l))]


def control(out):
    """1929/30 pages read by the pipeline: the infix measure with the page's transcribed rows as one block, next to
    the row-by-row count (the two should agree if the measure is sound)."""
    import editdistance
    man = json.load(open(f"{ROOT}/annotations/pages_manifest.json"))
    by = {(m["photo"], m["side"]): m["page"] for m in man}
    for sub in ("readings", "readings_corrected"):
        if not os.path.isdir(f"{out}/{sub}"):
            continue
        tot = [0, 0, 0]
        for m in json.load(open(f"{out}/pages.json")):
            page = by[(m["photo"], m["side"])]
            R = json.load(open(f"{ROOT}/data/readings_ngram_a1/p{page:03d}.json"))
            if page not in (R.get("heldout") or []):
                continue                                              # only pages the recogniser has not seen
            ref_rows = {l["line"]: l["text"] for l in R["lines"] if l.get("text")}       # every row with text, as a page block has it
            H = {l["line"]: row_text(l) for l in json.load(open(f"{out}/{sub}/{m['name']}.json"))["lines"]}
            rows = sum(editdistance.eval(words(H.get(k, "")), words(t)) for k, t in ref_rows.items())
            ref = [w for k in sorted(ref_rows) for w in words(ref_rows[k])]
            e, _ = infix(ref, page_words(out, sub, m["name"]))
            other = sum(len(words(H[k])) for k in H if k not in ref_rows)
            print(f"  {sub:19s} p{page:03d}: {len(ref):3d} words; row by row {rows:3d}; page block as infix {e:3d}; words read on rows without transcription {other}")
            tot[0] += len(ref); tot[1] += rows; tot[2] += e
        print(f"{sub}: {tot[0]} words; row by row {tot[1]} = {100 * tot[1] / tot[0]:.1f} %; infix {tot[2]} = {100 * tot[2] / tot[0]:.1f} %")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("--sub", default="readings"); ap.add_argument("--map", default=f"{ROOT}/annotations/ms1927/mapping.json")
    ap.add_argument("--min-words", type=int, default=30); ap.add_argument("--control", action="store_true")
    ap.add_argument("--blocks", help="only these block numbers, e.g. 1-10"); ap.add_argument("--json")
    ap.add_argument("--cuts", type=int, default=0, help="a block may be cut in up to this many places (blocks that are excerpts); 0 = one window")
    ap.add_argument("--gap", type=int, default=15, help="with --cuts: the fewest words of the reading that may be skipped between two pieces")
    a = ap.parse_args()
    if a.control:
        return control(a.out)
    ref = json.load(open(f"{ROOT}/data/ms1927/reference.json", encoding="utf-8"))
    mapping = json.load(open(a.map))                                   # {page name: manuscript page number or null}
    mapping = mapping.get("pages", mapping)
    names = [m["name"] for m in json.load(open(f"{a.out}/pages.json"))]
    nums = [b["page"] for b in ref]
    keep = None
    if a.blocks:
        lo, hi = map(int, a.blocks.split("-")); keep = set(range(lo, hi + 1))
    rows, E, N, M = [], 0, 0, 0
    for k, b in enumerate(ref):
        r = words(b["text"])
        nxt = nums[k + 1] if k + 1 < len(nums) else b["page"] + 2
        pages = sorted((n for n in names if mapping.get(n) is not None and b["page"] <= mapping[n] < max(nxt, b["page"] + 1)), key=lambda n: mapping[n])
        hyp, miss = [], []
        for n in pages:
            w = page_words(a.out, a.sub, n)
            (miss if w is None else hyp).extend([n] if w is None else w)
        own = any(mapping.get(n) == b["page"] for n in pages)        # the page that carries the block's number was found
        counted = len(r) >= a.min_words and own and not miss and (keep is None or b["page"] in keep)
        e, cut = (infix(r, hyp)[0], None) if (own and not miss) else (None, None)
        if e is not None and a.cuts:
            e, cut = pieces(r, hyp, a.cuts, a.gap)
        nf = not_found(r, hyp) if e is not None else None
        rows.append(dict(block=b["page"], words=len(r), pages=pages, hyp_words=len(hyp), errors=e, not_found=nf, counted=bool(counted)))
        if cut:
            rows[-1]["pieces"] = [dict(ref=[i0 + 1, i1], reading=[j0, j1 - 1], errors=pe) for i0, i1, j0, j1, pe in cut]
        if counted:
            E += e; N += len(r); M += nf
        print(f"  block {b['page']:3d}: {len(r):3d} words; pages {','.join(pages) or '-':40s} reading {len(hyp):4d} words; errors "
              + (f"{e:3d} = {100 * e / max(len(r), 1):5.1f} %; not found {nf:3d} = {100 * nf / max(len(r), 1):5.1f} %" if e is not None else "  -") + ("" if counted else "   (not counted)")
              + (f"   pieces: " + ", ".join(f"words {i0 + 1}-{i1} ({pe} errors)" for i0, i1, _, _, pe in cut) if cut and len(cut) > 1 else ""))
    print(f"{a.sub}: {sum(x['counted'] for x in rows)} blocks counted, {N} reference words, {E} errors = {100 * E / max(N, 1):.1f} %; "
          f"reference words not found {M} = {100 * M / max(N, 1):.1f} %"
          + (f"   [blocks cut in up to {a.cuts} places, gap {a.gap}]" if a.cuts else ""))
    if a.json:
        json.dump(dict(sub=a.sub, blocks=rows, words=N, errors=E, not_found=M, cuts=a.cuts, gap=a.gap), open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
