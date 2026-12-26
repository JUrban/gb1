import sys; sys.path[:0] = ["tools", "checks"]
from claims import C
if __name__ == "__main__":
    out = []
    for i, (place, kind, says, given, repair, ink, status, note, f) in enumerate(C, 1):
        ok, what = f(); res = "not checkable" if ok is None else "PASS" if ok else "FAIL"
        what = " ".join(str(what).split()); print(f"L{i:02d}\t{res}\t{what}")
        page, pl = place.split(" ", 1)
        out.append([f"L{i:02d}", page[1:], pl.replace("-", "–"), kind, says, given, res, repair, ink, status, "-", ("" if note == "-" else note + "; ") + "computed: " + what])
        assert (res == "FAIL") == (status in ("holds with a change the ink shows", "fails on the paper")) or "r01.2" in repair, (i, res, status)
    if "--ledger" in sys.argv:
        assert all(len(r) == 12 and not any("\t" in c or not c for c in r) for r in out)
        open("ledger.tsv", "w").write("".join("\t".join(r) + "\n" for r in out))
