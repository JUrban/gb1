"""How firmly a claim fixes the letters: change every single argument (or bound) variable of a formula to another
letter of the formula and count the variants for which the claim still holds."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from claims import *
D = [1, 2, 3, 4, 5]
def allv(f, I, dom):
    fr = sorted(free(f)); return all(holds(f, dom, I, dict(zip(fr, v))) for v in itertools.product(dom, repeat=len(fr)))
def ind(f):
    return free(f) == {"one"} and all(holds(f, d, {"P": P, "Seq": SUC(d)}, {"one": 1}) for n in (1, 2, 3, 4) for d in [list(range(1, n+1))] for P in subsets(d)) and valid_upto(f, 2) is not None
def succ(f):   # numbers: window 1..6 for the outer, 1..7 for the inner variable
    q = re.match(r"(all|ex) (\w)\. (all|ex) (\w)\. (~?)S\((\w),(\w)\)", f).groups()
    if free(f): return False
    def b(u, v): e = {q[1]: u}; e[q[3]] = v; r = e[q[6]] == e[q[5]] + 1; return r != bool(q[4])
    A = {"all": all, "ex": any}; return A[q[0]](A[q[2]](b(u, v) for v in range(1, 8)) for u in range(1, 7))
def ext(f): return not free(f) and all(holds(f, d, {"P": P, "Q": Q}, {}) == (P == Q) for d in ([1], [1, 2], [1, 2, 3]) for P in subsets(d) for Q in subsets(d))
def one(f): return not free(f) and all(holds(f, d, {"P": P}, {}) == (len(P) == 1) for d in ([1], [1, 2], [1, 2, 3]) for P in subsets(d))
def uni(f): return not free(f) and all(holds(f, d, {"A": P}, {}) == (len(P) <= 1) for d in ([1], [1, 2], [1, 2, 3]) for P in subsets(d))
T = [("46.r10", TR, lambda f: allv(f, {"Lt": LT(D)}, D), "xyz"), ("46.r14", TRC, lambda f: not free(f) and allv(f, {"Lt": LT(D)}, D), "xyz"),
     ("46.r21 a", S1, succ, "xy"), ("46.r21 b", S2, succ, "xy"), ("47.r03", PY, lambda f: free(f) == {"y"}, "xy"),
     ("47.r03 (p51 r21)", IND, ind, "xy"), ("47 (p52 r03)", COEXT, ext, "xy"), ("47 (p52 r06)", ONE, one, "xy"), ("47.r16", UNI, uni, "xy")]
for name, f, test, letters in T:
    assert test(f), name
    tot = 0; keep = []
    for m in re.finditer(r"(?<=[(,])[xyz](?=[,)])|(?<== )[xyz]\b|\b[xyz](?= =)", f):
        for c in letters:
            if c != m.group():
                g = f[:m.start()] + c + f[m.end():]; tot += 1
                if test(g): keep.append(g)
    print(name, f"{tot} variants with one letter changed, {len(keep)} still pass", "; ".join(keep[:3]), sep="\t")
