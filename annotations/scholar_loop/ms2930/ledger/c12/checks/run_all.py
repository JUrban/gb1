import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import L
def run():
    for c in L:
        if c[6] is None: yield c, "not checkable", c[11]
        else:
            ok, t = c[6](); yield c, "PASS" if ok else "FAIL", t
if __name__ == "__main__":
    led = [] 
    for c, v, t in run():
        print(f"{c[0]}\t{v}\t{t}"); led.append((c, v))
    if "--ledger" in sys.argv:
        with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ledger.tsv"), "w", encoding="utf8") as f:
            for c, v in led:
                row = [c[0], f"{c[1]:03d}", c[2], c[3], c[4], c[5], v, *c[7:]]
                assert len(row) == 12 and not any("\t" in x or "\n" in x or not x for x in row), row
                f.write("\t".join(row) + "\n")
