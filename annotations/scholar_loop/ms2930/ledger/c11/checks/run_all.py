import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base, p42, p43, p44, p46
def results():
    for n, c in enumerate(base.REG, 1):
        if c["fn"].__name__.startswith("nc"):
            yield n, c, "not checkable", c["fn"]()
        else:
            ok, what = c["fn"]()
            yield n, c, "PASS" if ok else "FAIL", what
if __name__ == "__main__":
    for n, c, r, what in results():
        print(f"L{n:02d}\t{r}\t{what}")
