"""Checks for item v02. Run from the top of the folder."""
import os, sys
top = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(top, "tools"))
from logic import taut
from PIL import Image

imp = lambda p, q: (not p) or q


def noind(L):
    """Ledger's proof of 0=0 without induction, quantifiers over the list L.
    Starting formulas: below the obstacle, and above it for each a in L."""
    X = all(x == 0 for x in L); A = all(a + 1 == 0 for a in L)
    return [imp(A, 0 + 1 == 0), True], [imp(X, a + 1 == 0) for a in L]


# Proof of 0=0 with one induction, K(t) := (Ex)(x=t).
# below: 1 0=0 | 2 0=0->K0 | 3 K0 | 11 0=0->(K0->(K2->0=0)) | 12,13,14 detachments
# above: 4 a'=a' | 5 a'=a'->Ka' | 6 Ka' | 7 Ka'->(Ka->Ka') | 8 Ka->Ka' ; 9 Ka by induction from 3 and 8 ; 10 K2 = Ka[a:=2]
ATOMS = {1: "E", 2: "E -> K0", 3: "K0", 4: "Ea", 5: "Ea -> Ka1", 6: "Ka1", 7: "Ka1 -> (Ka -> Ka1)",
         8: "Ka -> Ka1", 10: "K2", 11: "E -> (K0 -> (K2 -> E))", 12: "K0 -> (K2 -> E)", 13: "K2 -> E", 14: "E"}
MP = [(1, 2, 3), (4, 5, 6), (6, 7, 8), (1, 11, 12), (3, 12, 13), (10, 13, 14)]


def K(t, L): return any(x == t for x in L)


def k01():
    strip = lambda s: s[1:-1] if s.startswith("(") else s
    det = all(ATOMS[j].split(" -> ", 1)[0] == ATOMS[i] and strip(ATOMS[j].split(" -> ", 1)[1]) == ATOMS[k] for i, j, k in MP)
    return det and taut(ATOMS[7]) and taut(ATOMS[11])


def below(L): return [True, imp(True, K(0, L)), imp(True, imp(K(0, L), imp(K(2, L), True)))]
def above(L): return [imp(True, K(a + 1, L)) for a in (0, 1)]   # induction unwound to 2: a = 0, 1


def comps(T):
    im = Image.open(os.path.join(top, "units/n18/page092/rows/r19_a.png")).convert("L").crop((0, 0, 215, 265))
    W, H = im.size; p = im.load(); seen = set(); out = []
    for y in range(H):
        for x in range(W):
            if p[x, y] < T and (x, y) not in seen:
                st = [(x, y)]; seen.add((x, y)); c = []
                while st:
                    a, b = st.pop(); c.append((a, b))
                    for i in (-1, 0, 1):
                        for j in (-1, 0, 1):
                            q = (a + i, b + j)
                            if 0 <= q[0] < W and 0 <= q[1] < H and q not in seen and p[q] < T:
                                seen.add(q); st.append(q)
                if len(c) > 40:
                    xs = [a for a, _ in c]; ys = [b for _, b in c]
                    out.append((min(xs), min(ys), max(xs), max(ys)))
    return out


def ink(test): return all(test(comps(T)) for T in (90, 110, 130, 150))


CH = [
 ("proof without induction: list {0} from the end piece keeps the formulas below right, one above is false",
  lambda: all(noind([0])[0]) and not all(noind([0])[1])),
 ("proof with one induction: detachments sign for sign, both logical formulas are identities", k01),
 ("same proof: list {0} keeps the formulas below right, one above the induction is false",
  lambda: all(below([0])) and not all(above([0]))),
 ("same proof: with the functionals from above added (list {0,1,2}) all are right", lambda: all(below([0, 1, 2])) and all(above([0, 1, 2]))),
 ("ink r19.1: long slanting stroke and its thick foot are one piece at 4 thresholds (no gap, no separate dot)",
  lambda: ink(lambda c: any(60 < a < 75 and b < 75 and e > 210 and d < 140 for a, b, d, e in c))),
 ("ink r19.1: the last sign is two pieces, short stroke and separate dot below, at 4 thresholds",
  lambda: ink(lambda c: any(115 < a < 125 and 105 < b < 115 and e < 178 for a, b, d, e in c)
              and any(100 < a < 108 and 188 < b < 198 and d < 124 for a, b, d, e in c))),
]
if __name__ == "__main__":
    for n, (w, f) in enumerate(CH, 1):
        try: r = "PASS" if f() is True else "FAIL"
        except Exception as e: r = "FAIL " + repr(e)[:80]
        print(f"K{n:02d} {r} {w}")
