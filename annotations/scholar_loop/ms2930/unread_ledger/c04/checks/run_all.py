import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import claims
def results():
    for i, c in enumerate(claims.C, 1):
        if c[-1] is None: yield f"L{i:02d}", c, "not checkable", c[-2]; continue
        ok, what = c[-1](); yield f"L{i:02d}", c, "PASS" if ok else "FAIL", what
if __name__ == "__main__":
    write = "--ledger" in sys.argv; out = []
    for n, c, res, what in results():
        pg, place, kind, says, given, rep, ink, status, earlier, note, f = c
        if f is not None: print(n, res, what, sep="\t")
        st = status or ("holds as read" if res == "PASS" else "open")
        out.append("\t".join(x.replace("\t", " ") for x in (n, str(pg), place, kind, says, given, res, rep, ink, st, earlier, note)))
    if write: open(os.path.join(claims.H, "ledger.tsv"), "w", encoding="utf-8").write("\n".join(out) + "\n")
