"""H101 A, follow-up on development material: where a blind reader's formula contains the key's as a run, what is the rest?
The neighbouring formula of the key's row (ink that is there, divided otherwise by the editor), or something not in the key's row?"""
import sys, json, collections
sys.path[:0] = ["/project/scripts", "/project/scripts/ms1927", "/project/src", "/project/src/edition", __import__("os").path.dirname(__import__("os").path.abspath(__file__))]
sys.argv = sys.argv[:1]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import ends2930 as E
T = collections.Counter(); show = []
def rest(reader, key):
    for s in range(len(reader) - len(key) + 1):
        if reader[s:s + len(key)] == key:
            return reader[:s], reader[s + len(key):]
for who, R in (("first blind reader", E.R3), ("second blind reader", E.R4)):
    for (name, lid), r in sorted(R.items()):
        if r["kind"] != "transcribed" and who == "first blind reader": continue
        base = E.R3.get((name, lid))
        if base is None or base["kind"] != "transcribed": continue
        al = E.alignfmt.load(r["page"]); blk = E.alignfmt.block_of(r["page"])
        toks = [blk["tokens"][i] for i in al[lid]["spec"] if isinstance(i, int) and i < len(blk["tokens"])]
        key = [E.expand(t["t"], E.M) for t in toks if t["k"] == "m" and not t.get("cancelled")]
        marks = [k for k, w in enumerate(base["given"].split(), 1) if "¤" in w]
        if len(marks) != len(key): continue
        keys = [E.bar(tuple(E.fnorm(x) or ())) for x in key]
        for n, (k, sym) in enumerate(zip(marks, keys)):
            if len(sym) < 4: continue
            f, j = E.bar(r["at"].get(k)), E.bar(r["joined"].get(k))
            if f is None or f == sym or j == sym: continue
            form = f if E.inside(sym, f) else j if j is not None and E.inside(sym, j) else None
            if form is None: continue
            left, right = rest(form, sym); T[(who, "places")] += 1
            prev, nxt = (keys[n - 1] if n > 0 else ()), (keys[n + 1] if n + 1 < len(keys) else ())
            in_row = lambda run: bool(run) and any(E.inside(tuple(run), kk) or tuple(run) == kk for kk in keys if kk is not sym)
            kinds = []
            for side, run, nb in (("left", left, prev), ("right", right, nxt)):
                if not run: continue
                kind = "is the neighbouring formula of the key's row, or its near end" if nb and (tuple(run) == nb or (side == "right" and nb[:len(run)] == tuple(run)) or (side == "left" and nb[len(nb) - len(run):] == tuple(run))) else \
                       "stands in another formula of the key's row" if in_row(run) else "is one or two signs" if len(run) <= 2 else "is not in the key's formulas of the row"
                kinds.append(kind); T[(who, "extra run " + kind)] += 1
            show.append((who, r["page"], lid, k, " ".join(sym), "|", " ".join(left), "<key>", " ".join(right), kinds))
for k_, v in sorted(T.items(), key=str): print(" | ".join(k_), v)
for x in show: print(x)
