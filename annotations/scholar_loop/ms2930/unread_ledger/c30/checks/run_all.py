"""Checks for pages 123-125.  Run in the folder:  python -I -B checks/run_all.py
Second-order formulas are evaluated over full finite domains: predicates are bit masks / tuples of booleans."""
import sys, itertools
sys.path.insert(0, "tools")
import logic
from logic import valid_upto, equiv

# ---------- first-order texts, written for tools/logic.py ----------
EIND = "(all x. all y. all z. (A(x,y) & A(x,z) -> y = z))"            # page 121 (uniqueness clause)
EINDC = "(all x. all y. all z. (A(y,x) & A(z,x) -> y = z))"           # Eind_{x,y} A(y,x): z the second value of y
TOT = "(all x. ex y. A(x,y))"
IRR = "(all x. ~A(x,x))"
TRANS = "(all x. all y. all z. (A(x,y) & A(y,z) -> A(x,z)))"
CONN = "(all x. all y. (x = y | A(x,y) | A(y,x)))"
FIRSTEL = "(ex y. all x. ~A(x,y))"
R17 = "(all x. all y. all u. all v. (A(x,u) & A(y,u) & A(v,x) -> A(v,y)))"
CUT3 = "((ex x. B(x)) & (ex x. C(x)) & (all x. (B(x) <-> ~C(x))) & (all x. all y. (B(x) & C(y) -> A(x,y))))"
CUT4 = "(all x. all y. (C(x) & A(x,y) -> C(y)))"


def rels(n):
    """every binary relation on n things, as a list of successor sets (bit masks)"""
    return itertools.product(range(1 << n), repeat=n)


def irr(r): return not any(r[x] >> x & 1 for x in range(len(r)))
def trans(r): return all(r[y] & ~r[x] == 0 for x in range(len(r)) for y in range(len(r)) if r[x] >> y & 1)
def conn(r): n = len(r); return all(x == y or r[x] >> y & 1 or r[y] >> x & 1 for x in range(n) for y in range(n))
def tot(r): return all(r)
def eind(r): return all(s & (s - 1) == 0 for s in r)


def conv(r):
    n = len(r); return [sum(1 << x for x in range(n) if r[x] >> y & 1) for y in range(n)]


def first(r): return 0 in conv(r)
def r17(r):
    p = conv(r); n = len(r)
    return all(p[x] & ~p[y] == 0 for x in range(n) for y in range(n) if r[x] & r[y])


def nonequiv(s, t, n): return valid_upto(f"({s}) <-> ({t})", n) is not None


def none_finite(cond, n): return not any(cond(r) for k in range(1, n + 1) for r in rels(k))


def L01():
    # which second-order relations of a and b built from X(a), X(b) by one connective are the identity? n <= 4
    con = {"->": lambda p, q: (not p) or q, "&": lambda p, q: p and q, "v": lambda p, q: p or q, "~": lambda p, q: p == q}
    ok = []
    for quant, Q in (("(X)", all), ("(EX)", any)):
        for l, r in (("a", "b"), ("b", "a")):
            for c, f in con.items():
                if all(Q(f(X >> {"a": a, "b": b}[l] & 1, X >> {"a": a, "b": b}[r] & 1) for X in range(1 << n)) == (a == b)
                       for n in range(1, 5) for a in range(n) for b in range(n)):
                    ok.append(f"{quant}(X({l}){c}X({r}))")
    return "(X)(X(a)->X(b))" in ok, "define a=b for n<=4: " + ", ".join(ok)


def contingent(s):
    return valid_upto(s, 2) is not None and valid_upto(f"~({s})", 2) is not None


def L02():
    fam = ["A(x) -> B(x)", "B(x) -> A(x)", "A(x) <-> B(x)", "A(x) & B(x)", "A(x) | B(x)", "~(A(x) & B(x))"]
    k = [f for f in fam if contingent(f"all x. ({f})")]
    return fam[0] in k, f"contingent relation of A and B; {len(k)} of {len(fam)} forms are: no choice by calculation"


def L03():
    t = "all x. all y. (A(x,y) <-> B(x,y))"; i = "all x. all y. (A(x,y) <-> B(y,x))"
    return contingent(t), f"as read contingent; B(y,x) contingent too: {contingent(i)}; the two differ: {nonequiv(t, i, 2)}"


def L04():
    fam = ["B(x,y) <-> A(x)", "B(x,y) <-> A(y)", "B(x,y) -> A(x)", "A(x) -> B(x,y)", "B(y,x) <-> A(x)"]
    k = [f for f in fam if contingent(f"all x. all y. ({f})")]
    ind = valid_upto("(all x. all y. (B(x,y) <-> A(x))) -> all x. all y. all z. (B(x,y) <-> B(x,z))", 3) is None
    return fam[0] in k and ind, f"contingent, B independent of y (n<=3): {ind}; {len(k)} of {len(fam)} forms contingent"


def L05():
    direct = "(all x. all y. all u. all v. (A(x,y) & A(u,v) -> (x = u <-> y = v)))"
    return valid_upto(f"({EIND} & {EINDC}) <-> {direct}", 3) is None, "equals 'x=u iff y=v for pairs in A', n<=3"


F121 = f"({TOT} & {EIND})"


def L06():
    e = {"Eind A(x,y)": EIND, "Eind A(y,x)": EINDC}
    q = {"(x)(Ey)A(x,y)": TOT, "(y)(Ex)A(x,y)": "(all y. ex x. A(x,y))", "(Ey)(x)A(x,y)": "(ex y. all x. A(x,y))",
         "(Ex)(y)A(x,y)": "(ex x. all y. A(x,y))", "(Ex)(Ey)A(x,y)": "(ex x. ex y. A(x,y))", "(x)(y)A(x,y)": "(all x. all y. A(x,y))"}
    ok = [f"{a} & {b}" for a in e for b in q if valid_upto(f"({e[a]} & {q[b]}) <-> {F121}", 3) is None]
    return ok == ["Eind A(x,y) & (x)(Ey)A(x,y)"], f"{len(ok)} of 12 candidates equals the F of page 121: " + "; ".join(ok)


def L07():
    one = "(all x. ex y. (A(x,y) & all z. (A(x,z) -> z = y)))"
    return valid_upto(f"({EIND} & {TOT}) <-> {one}", 3) is None, "same as 'to every x exactly one y', n<=3"


ORD122 = lambda r: irr(r) and trans(r) and conn(r)


def L09():
    bad = next(r for n in (1, 2, 3) for r in rels(n) if (irr(r) and trans(r)) != ORD122(r))
    return False, f"r01 alone differs from the order of page 122: relation {bad} on {len(bad)} things"


def L10():
    c = [sum(irr(r) and trans(r) and conn(r) for r in rels(n)) for n in (1, 2, 3, 4)]
    return c == [1, 2, 6, 24], f"r01 with r05: {c} relations on 1..4 things = n!, exactly the linear orders"


def L11():
    c = []
    for n in range(1, 5):
        orders = [r for r in rels(n) if ORD122(r)]
        full = (1 << n) - 1; got = set()
        for r in orders:
            k = 0
            for B in range(1 << n):
                C = full ^ B
                if B and C and all(C & ~r[x] == 0 for x in range(n) if B >> x & 1) and \
                        all(r[x] & ~C == 0 for x in range(n) if C >> x & 1): k += 1
            got.add(k)
        c.append(got)
    return c == [{0}, {1}, {2}, {3}], f"cuts of a linear order of 1..4 things: {[min(g) for g in c]} (should be n-1)"


def L12():
    v = valid_upto(f"({IRR} & {TRANS} & {CUT3}) -> {CUT4}", 3)
    return v is None, "last clause (r07-r08) follows from the others, n<=3 (short proof in proofs.md)"


def L13():
    a = none_finite(lambda r: ORD122(r) and tot(r), 4); b = none_finite(lambda r: irr(r) and trans(r) and tot(r), 4)
    return a and b, "no finite domain n<=4 satisfies it (nor without r05)"


def L14():
    full = none_finite(lambda r: eind(r) and eind(conv(r)) and tot(r) and first(r), 4)
    drop = [not none_finite(c, 3) for c in (lambda r: eind(r) and eind(conv(r)) and tot(r),
                                            lambda r: eind(r) and eind(conv(r)) and first(r), lambda r: tot(r) and first(r))]
    return full and all(drop), "no finite domain n<=4; every one of the three conjuncts is needed"


def L15():
    a = valid_upto(f"({EIND} & {EINDC}) -> {R17}", 3) is None
    b = valid_upto(f"({R17} & {TOT}) -> ({EIND} & {EINDC})", 2) is not None
    c = none_finite(lambda r: tot(r) and first(r) and r17(r), 4)
    return a and b and c, f"Umkeind gives r17: {a}; r17 is weaker: {b}; with r12-r13 no finite domain n<=4: {c}"


def L16():
    # the matrix Y(x,u) & Y(y,u) & Y(v,x) -> Y(v,y): change one of the eight letters; keep what does the job of L15
    base = "xuyuvxvy"; ok = []
    def good(w):
        def holds(r):
            n = len(r); R = lambda e, i: r[e[w[i]]] >> e[w[i + 1]] & 1
            for t in itertools.product(range(n), repeat=4):
                e = dict(zip("xyuv", t))
                if R(e, 0) and R(e, 2) and R(e, 4) and not R(e, 6): return False
            return True
        um = [r for n in (1, 2, 3) for r in rels(n) if eind(r) and eind(conv(r))]
        return all(holds(r) for r in um) and not any(tot(r) and first(r) and holds(r) for n in (1, 2, 3) for r in rels(n))
    for i in range(8):
        for ch in "xyuv":
            if ch != base[i]:
                w = base[:i] + ch + base[i + 1:]
                if good(w): ok.append(w)
    return good(base), f"as read passes; of the 24 one-letter changes {len(ok)} pass (n<=3)" + (": " + ", ".join(ok) if ok else "")


def closure(r, a):
    s = 1 << a
    while True:
        t = s
        for x in range(len(r)):
            if s >> x & 1: t |= r[x]
        if t == s: return s
        s = t


def chain(r, a):
    """the b with (X){X(a) & (u)(v)(X(u) & A(u,v) -> X(v)) -> X(b)}, computed from the formula"""
    n = len(r); out = (1 << n) - 1
    for X in range(1 << n):
        if X >> a & 1 and all(r[u] & ~X == 0 for u in range(n) if X >> u & 1): out &= X
    return out


def L19():
    return all(chain(r, a) == closure(r, a) for n in (1, 2, 3, 4) for r in rels(n) for a in range(n)), \
        "for every relation on n<=4 things: exactly what is reached from a in 0,1,2,... steps"


def L20():
    def sat(n, need): return any((not need or eind(r)) and any(chain(r, x) == (1 << n) - 1 for x in range(n)) for r in rels(n))
    allpairs = all(chain([(1 << n) - 1] * n, 0) == (1 << n) - 1 for n in (1, 2, 3, 4))
    return all(sat(n, True) for n in (1, 2, 3, 4)) and allpairs, "every domain of 1..4 things satisfies it; without Eind the relation 'all pairs' would do in any domain"


def leib(n):
    """pairs (A,B) of predicates with F(A) -> F(B) for every property F of predicates"""
    P = range(1 << n)
    return {(A, B) for A in P for B in P if all((not F >> A & 1) or F >> B & 1 for F in range(1 << (1 << n)))}


def L21():
    ok = all(all((not A >> a & 1 or B >> a & 1) and (A >> a & 1 or not B >> a & 1) for a in range(n)) for n in (1, 2, 3) for A, B in leib(n))
    return ok, "both formulas of r14 follow from r12 (F(A) := A(a), F(A) := not A(a)), n<=3"


def L22():
    one = valid_upto("(all x. (A(x) -> B(x))) -> all x. (A(x) <-> B(x))", 2) is not None
    return equiv("(A -> B) & (~A -> ~B)", "A <-> B") and one, "the two implications together are A(a)~B(a), generalised over a; the first alone is not enough: " + str(one)


def L23():
    return all(leib(n) == {(A, A) for A in range(1 << n)} for n in (1, 2, 3)), "the struck formula holds exactly if A and B coincide, n<=3; so r15 also gives r12"


CLAIMS = [L01, L02, L03, L04, L05, L06, L07, L09, L10, L11, L12, L13, L14, L15, L16, L19, L20, L21, L22, L23]
if __name__ == "__main__":
    for f in CLAIMS:
        ok, what = f()
        print(f"{f.__name__}\t{'PASS' if ok else 'FAIL'}\t{what}")
