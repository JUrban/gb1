"""Checks for item g01 (three consistency claims). Finite instances only; no line here proves a consistency."""
import itertools, math, os, random, sys
from fractions import Fraction as F
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import logic
random.seed(1927)
RES = []


def check(name, text):
    def deco(f):
        try:
            ok = f()
        except Exception as e:
            ok, t = False, f"{text} [{type(e).__name__}: {e}]"
            print(name, "FAIL", t); RES.append(False); return f
        print(name, "PASS" if ok else "FAIL", text); RES.append(bool(ok))
        return f
    return deco


# ---------------------------------------------------------------- R040: normal sets, page 14
# a + b*sqrt2 (a, b rational) exactly
def sign(a, b):
    if b == 0: return (a > 0) - (a < 0)
    if a == 0: return (b > 0) - (b < 0)
    if (a > 0) == (b > 0): return 1 if a > 0 else -1
    d = a * a - 2 * b * b                       # opposite signs: compare |a| with |b|sqrt2
    return (1 if a > 0 else -1) if d > 0 else (1 if b > 0 else -1)


POS = [(F(1), F(0)), (F(3, 5), F(0)), (F(7, 2), F(0)), (F(0), F(1)), (F(-1), F(1)), (F(3), F(-2)), (F(1, 3), F(1, 2))]
less = lambda x, m: sign(m[0] - x, m[1]) > 0       # rational x below the real m, i.e. x in the normal set of m
QS = sorted({F(p, q) for p in range(1, 60) for q in range(1, 14)})


def below(m, eps):        # a rational of the normal set of m, nearer than eps to m
    lo, hi = F(0), F(100)
    while hi - lo > eps:
        mid = (lo + hi) / 2
        if less(mid, m): lo = mid
        else: hi = mid
    return lo, hi


@check("K01", "sum and product of normal sets are the normal sets of sum and product: the splittings used in the proof, 7 values, exact")
def k01():
    for m, n in itertools.product(POS, repeat=2):
        s = (m[0] + n[0], m[1] + n[1]); p = (m[0] * n[0] + 2 * m[1] * n[1], m[0] * n[1] + m[1] * n[0])
        for z in random.sample(QS, 40):
            if less(z, s):          # z = x + y with x in M, y in N
                e = F(1, 10)
                while True:
                    x, y = below(m, e)[0], below(n, e)[0]
                    if x > 0 and y > 0 and x + y > z: break
                    e /= 10
                a, b = z * x / (x + y), z * y / (x + y)
                if not (a + b == z and a > 0 and b > 0 and less(a, m) and less(b, n)): return False
            if less(z, p):
                e = F(1, 10)
                while True:
                    x, y = below(m, e)[0], below(n, e)[0]
                    if x > 0 and y > 0 and x * y > z: break
                    e /= 10
                a = z / y
                if not (a * y == z and less(a, m) and less(y, n)): return False
    return True


@check("K02", "solution of M+X=N and of M.X=1 by normal sets: u-v (u in N, v not in M), 1/y (y not in M); witnesses of the proof exist, exact")
def k02():
    for m, n in itertools.product(POS, repeat=2):
        if sign(n[0] - m[0], n[1] - m[1]) <= 0: continue
        for w in random.sample(QS, 60):
            if less(w, n) and not less(w, m):       # the hard inclusion N <= M+X for w not in M
                w1 = next(w + F(1, 10 ** k) for k in range(1, 40) if less(w + F(1, 10 ** k), n)); d = w1 - w
                x = below(m, d / 2)[0]; v = x + d
                if not (x > 0 and less(x, m) and not less(v, m) and v < w1 and x + (w1 - v) == w): return False
    for m in POS:
        for e in [F(1, 7), F(1, 2), F(9, 10), F(99, 100)]:
            e1 = (e + 1) / 2; k = F(1, 10)
            while True:
                x = below(m, k)[0]
                if x > 0 and not less(x / e1, m): break
                k /= 10
            y = x / e1                               # x in M, y not in M, y < x/e, so e/x < 1/y and e = x.(e/x)
            if not (less(x, m) and not less(y, m) and e / x < 1 / y): return False
    return True


# ---------------------------------------------------------------- R106: sets, page 52
@check("K03", "each assumed total set is refuted once the set is formed only inside a set: Russell, the set of all things, and all sets united")
def k03():
    none = lambda s: logic.satisfiable_upto(s, 3) is None
    a = none("ex y. all x. (El(x,y) <-> ~El(x,x))")
    b = logic.valid_upto("(ex b. all x. (El(x,b) <-> (El(x,a) & ~El(x,x)))) -> ~(all x. El(x,a))", 3) is None
    c = none("ex s. ((all x. El(x,s)) & (ex b. all x. (El(x,b) <-> (El(x,s) & ~El(x,x)))))")
    return a and b and c


@check("K04", "Cantor without the total set: for every map f of a into sets, d={x in a: x not in f(x)} is no value (|a| up to 3, all maps)")
def k04():
    for n in range(4):
        subs = [frozenset(c) for r in range(n + 1) for c in itertools.combinations(range(n), r)]
        for f in itertools.product(subs, repeat=n):
            if frozenset(x for x in range(n) if x not in f[x]) in f: return False
    return True


@check("K05", "the two restrictions read as permissions, with 1a and uniqueness, hold in the world of the null set alone")
def k05():
    D = [0]; El = lambda x, y: False
    ext = all(a == b for a in D for b in D if all(El(z, a) == El(z, b) for z in D))
    sep = all(any(all(El(x, b) == (El(x, a) and p[x]) for x in D) for b in D) for a in D for p in itertools.product([0, 1], repeat=1))
    uni = all(any(all(El(x, u) == any(El(x, y) and El(y, a) for y in D) for x in D) for u in D) for a in D)
    return ext and sep and uni


bit = lambda x, y: (y >> x) & 1


@check("K06", "x El y := digit x of y in the scale of 2: uniqueness, 1a, 1b, 2 (all cuts), 3, 4, choice hold for the numbers below 256; 5 has no number")
def k06():
    N = range(256); els = lambda y: [i for i in range(y.bit_length()) if bit(i, y)]
    mk = lambda s: sum(1 << i for i in set(s))
    for a in N:
        E = els(a)
        if mk(E) != a: return False
        if any(mk(E + [x]) != a + (1 << x) for x in range(10) if x not in E): return False
        subs = [mk(c) for r in range(len(E) + 1) for c in itertools.combinations(E, r)]
        if any(s & ~a for s in subs) or len(set(subs)) != 2 ** len(E): return False
        P = mk(subs)                                       # power set as one number
        if any(bool(bit(z, P)) != (z & ~a == 0) for z in range(256)): return False
        U = mk([i for y in E for i in els(y)])
        if any(bool(bit(z, U)) != any(bit(z, y) for y in E) for z in range(9)): return False
        if 0 not in E and all(x & y == 0 for x, y in itertools.combinations(E, 2)):
            c = mk([els(y)[0] for y in E])
            if any(len(set(els(c)) & set(els(y))) != 1 for y in E): return False
        if a in E: return False                            # no a El a
        if 0 in E and all((x | 1 << x) in E for x in E): return False   # closed under x+(x): impossible
    return True


# ---------------------------------------------------------------- R225: page 116
def kappa(A, D):   # the a with K_A(a) in the finite segment D
    frakA = lambda a: a in A and all(c not in A for c in D if c < a)
    K = lambda a: (not A or frakA(a)) and (bool(A) or a == 0)
    return [a for a in D if K(a)]


@check("K07", "K_A is true of exactly one number; Ab -> A(kappa); equal for equal extent; A(kappa_a Aa)<->(Ea)Aa, A(kappa_a ~Aa)<->(a)Aa; all sets below 9")
def k07():
    D = range(9)
    for bits in range(512):
        A = {i for i in D if bits >> i & 1}; C = set(D) - A
        k, kc = kappa(A, D), kappa(C, D)
        if len(k) != 1 or len(kc) != 1: return False
        if any(b in A and k[0] not in A for b in D): return False
        if (k[0] in A) != bool(A) or (kc[0] in A) != (A == set(D)): return False
    return True


SOL = "(ex a. D(a)) & (all b. all c. (D(b) & D(c) -> b = c))"


@check("K08", "with Sol(D), B(eps):=(Ea)(Da&Ba): starting formula, detachment, induction step, rule of all carry over (up to 3 things)")
def k08():
    v = lambda s: logic.valid_upto(s, 3) is None
    return all([
        v(f"({SOL}) & (all a. S(a)) -> (ex a. (D(a) & S(a)))"),
        v(f"({SOL}) & (ex a. (D(a) & S(a))) & (ex a. (D(a) & (S(a) -> T(a)))) -> (ex a. (D(a) & T(a)))"),
        v(f"({SOL}) -> (ex a. (D(a) & D(a)))"),
        v(f"({SOL}) & (ex a. (D(a) & (S(a) -> T(a)))) -> ((ex a. (D(a) & S(a))) -> (ex a. (D(a) & T(a))))"),
        logic.valid_upto(f"({SOL}) & (all v. (ex a. (D(a) & (S(a) -> T(a,v))))) -> (ex a. (D(a) & (S(a) -> (all v. T(a,v)))))", 2) is None])


@check("K09", "without the uniqueness in Sol(D) the detachment fails: the method does not reach a free choice directly, kappa is needed")
def k09():
    return logic.valid_upto("(ex a. D(a)) & (ex a. (D(a) & S(a))) & (ex a. (D(a) & (S(a) -> T(a)))) -> (ex a. (D(a) & T(a)))", 3) is not None


@check("K10", "own example against page 92: end piece with the one term 0; above the obstacle a true starting formula becomes 0=0 -> 0'=0")
def k10():
    # Proof of 0=0, no induction:
    #  1 (x)(x=0) -> a'=0            axiom (a)Ka->Kb, b := a'       ABOVE the obstacle
    #  2 (x)(x=0) -> (y)(y'=0)       rule of all                    the obstacle
    #  3 (y)(y'=0) -> 0'=0           axiom, term 0                  the only quantifier axiom of the end piece
    #  4 0=0 -> (2 -> (3 -> 0=0))    propositional;   0=0;  then three detachments give 0=0
    end_terms = [0]
    allx = lambda T: all(x == 0 for x in T); ally = lambda T: all(y + 1 == 0 for y in T)
    line3 = (not ally(end_terms)) or (1 == 0)             # in order after the expansion
    taut = logic.taut("A -> (B -> (C -> A))")
    inst = [(not allx(end_terms)) or (z + 1 == 0) for z in end_terms]   # line 1 with a := the reduced terms of the end piece
    return line3 and taut and inst == [False]


@check("K11", "no list 0..n repairs it in general: from a'=a' -> (Ey)(y=a') comes (x)(Ey)(y=x'); with the list 0..n the case a:=n is false (n<60)")
def k11():
    return all(not any(y == n + 1 for y in range(n + 1)) for n in range(60))


@check("K12", "order facts used by kappa: d(a+c,b+c)=d(a,b); not (a<b & b<a); a<b or b<a or a=b (numbers below 14)")
def k12():
    def d(a, b): return a if b == 0 else max(d(a, b - 1) - 1, 0)
    R = range(14); lt = lambda a, b: d(b, a) != 0
    return all((lt(a, b) + lt(b, a) + (a == b)) == 1 for a in R for b in R) and all(d(a + c, b + c) == d(a, b) for a in R for b in R for c in range(6))


@check("K13", "the least-number formula alone has no Sol for a predicate true of nothing: the clause '= 0 if there is none' is needed")
def k13():
    D = range(5); return [a for a in D if a in set()] == [] and kappa(set(), D) == [0]


if __name__ == "__main__":
    sys.exit(0 if all(RES) else 1)
