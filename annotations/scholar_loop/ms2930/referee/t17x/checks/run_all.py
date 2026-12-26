"""Referee's checks (own code, nothing from proof/). A formula is a flat prefix string:
S, Pt, Rst atoms; ~F; >FG |FG &FG; AvF EvF. Free letters a-e, bound letters v-z. Substitution is str.replace."""
import sys, random, itertools
FR, BD = "abcde", "vwxyz"
bad = 0; VAC = False
def J(n, ok, t):
    global bad; bad += not ok; print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {t}")
class No(Exception): pass
def end(s, i):
    c = s[i]
    if c == "S": return i + 1
    if c == "P": return i + 2
    if c == "R": return i + 3
    if c == "~": return end(s, i + 1)
    if c in ">|&": return end(s, end(s, i + 1))
    return end(s, i + 2)
def wf(s):
    """63 r21; vacuous quantifiers refused too (strict reading)"""
    def go(i, ins):
        c = s[i]
        if c in "SPR":
            n = "SPR".index(c)
            if any(t not in FR and t not in ins for t in s[i+1:i+1+n]): raise No("free x")
            return i + 1 + n
        if c == "~": return go(i + 1, ins)
        if c in ">|&": return go(go(i + 1, ins), ins)
        v = s[i+1]; e = go(i + 2, ins + v)
        if v in ins or (not VAC and v not in s[i+2:e]): raise No("double or vacuous")
        return e
    try: return go(0, "") == len(s)
    except No: return False
def parts(L): m = end(L, 1); return L[1:m], L[m:]
def subst(L, s, t): return L.replace(s, t)
def ren(L, i, w):
    e = end(L, i); v = L[i+1]
    if L[i] not in "AE" or w in L[i:e]: raise No("collision")
    r = L[:i] + L[i:e].replace(v, w) + L[e:]
    if not wf(r): raise No("no formula")
    return r
def schema(L, dual):
    P, Q = parts(L); M, N = (Q, P) if dual else (P, Q)   # M side member, N gets the quantifier
    if "a" in M: raise No("a in side member")
    if "a" not in N or "x" in N: raise No("x")
    N = ("E" if dual else "A") + "x" + N.replace("a", "x")
    r = ">" + (N + M if dual else M + N)
    if not wf(r): raise No("no formula")
    return r
def allren(L, lo, hi, v, w, order=None):
    pos = [i for i in range(lo, hi) if L[i] in "AE" and L[i+1] == v]
    for i in (order(pos) if order else pos): L = ren(L, i, w)
    return L
def prove(A, B, u, v, dual, literal):
    """answer.md steps 1-6; literal: step 1 only if a is in B(b); mended: if a is anywhere in the line"""
    L = ">" + (B + A if dual else A + B)
    span = (1, 1 + len(B)) if dual else (1 + len(A), 1 + len(A) + len(B))
    c = None
    if u != "a":
        if "a" in (B if literal else L):
            c = next(t for t in "cde" if t not in L); L = subst(L, "a", c)
        L = subst(L, u, "a")
    if v != "x": L = allren(L, *span, "x", v)
    L = schema(L, dual)
    if c: L = subst(L, c, "a")
    if v != "x":
        lo, hi = span[0], span[1] + 2
        z = next(t for t in "zwv" if t not in L)
        L = ren(L, lo, z); L = allren(L, lo + 2, hi, v, "x"); L = ren(L, lo, v)
    return L
def goal(A, B, u, v, dual):
    N = ("E" if dual else "A") + v + B.replace(u, v); return ">" + (N + A if dual else A + N)
def forms(q, k, free, bnd, ins=""):
    L = free + ins
    if q == k == 0:
        for s in L: yield "P" + s
        for s in L:
            for t in L: yield "R" + s + t
    if q:
        for w in bnd:
            if w not in ins:
                for f in forms(q-1, k, free, bnd, ins + w):
                    if w in f: yield "A" + w + f; yield "E" + w + f
    if k:
        for f in forms(q, k-1, free, bnd, ins): yield "~" + f
        for i in range(q+1):
            for j in range(k):
                R = list(forms(q-i, k-1-j, free, bnd, ins))
                for f in forms(i, j, free, bnd, ins):
                    for g in R:
                        for o in ">|&": yield o + f + g
As = ["S", "Pa", "Pc", "AxRxa", "EyRay", "AxEyRxy", ">PaAyPy"]
SM = [B for q, k in ((0,0),(1,0),(2,0),(0,1),(1,1)) for B in forms(q, k, "ab", "xz") if "b" in B]
def run(As, Bs, u, v, literal):
    n = good = 0; ref = []
    for B in Bs:
        for A in As:
            for d in (False, True):
                n += 1
                try: good += prove(A, B, u, v, d, literal) == goal(A, B, u, v, d)
                except No as e: ref.append((A, B, str(e)))
    return n, good, ref
n, g, r = run(As, SM, "b", "y", False)
J(1, n == g, f"mended step 1: goal reached in {g} of {n} cases (all B without vacuous quantifiers up to (2,0),(1,1), connectives > | & ~, both quantifiers, 7 A, both schemata)")
n2, g2, r2 = run(As, SM, "b", "y", True)
J(2, bool(r2) and all("a" in A and "a" not in B and e == "a in side member" for A, B, e in r2) and g2 + len(r2) == n2
     and len(r2) == sum(2 for A in As for B in SM if "a" in A and "a" not in B),
  f"step 1 as answer.md words it: refused at step 4 in {len(r2)} of {n2}, exactly when a is in A and not in B(b)")
try: prove("Pa", "|Pb~Pb", "b", "y", False, True); ok = False
except No as e: ok = str(e) == "a in side member"
J(3, ok and prove("Pa", "|Pb~Pb", "b", "y", False, False) == ">PaAy|Py~Py", "smallest witness: P(a) -> P(b)v~P(b); literal steps stop at the schema, mended steps end at P(a) -> (y)(P(y)v~P(y))")
big = [B for B in forms(2, 1, "ab", "xz") if "b" in B and "x" in B]
n, g, r = run(["EyRay"], big, "b", "y", False)
J(4, n == g, f"mended steps, all {len(big)} B with two quantifiers, one connective, x in B: {g} of {n}")
ok = True; n = 0
for u, v in itertools.product("ab", "xy"):
    fa = [A for A in As if u not in A]; o = "ab"; bs = [B for B in forms(1, 1, o, "xyz") if u in B and v not in B][::3]
    m, g, r = run(fa, bs, u, v, False); n += m; ok &= m == g
J(5, ok, f"all four cases of (u,v), mended: {n} derivations")
# Lemma 2: outermost first, innermost first; and it needs its hypothesis
ok = True; n = 0
for F in big + [B for B in SM if "x" in B]:
    for o in (None, lambda p: p[::-1]):
        ok &= allren(F, 0, len(F), "x", "y", o) == F.replace("x", "y"); n += 1
try: allren("AxEyRxy", 0, 7, "x", "y"); ok = False
except No: pass
J(6, ok, f"Lemma 2: {n} renamings, both orders, end in F[x->y]; refused for (x)(Ey)R(x,y), where y is in F")
ok = all(wf(F.replace(s, t)) for F in SM + big[::5] for s, t in (("a","b"),("b","a"),("a","c")))
J(7, ok, "Lemma 1: free letter for free letter leaves a formula")
# the statement itself, by truth in all structures with 2 things
STR = [(bool(s), [p & 1, p >> 1], [(r >> i) & 1 for i in range(4)]) for s in (0, 1) for p in range(4) for r in range(16)]
def comp(s):
    def go(i):
        c = s[i]
        if c == "S": return "S", i+1
        if c == "P": return f"P[{s[i+1]}]", i+2
        if c == "R": return f"R[2*{s[i+1]}+{s[i+2]}]", i+3
        if c == "~": f, j = go(i+1); return f"(not {f})", j
        if c in ">|&":
            f, j = go(i+1); g, k = go(j)
            return (f"((not {f}) or {g})" if c == ">" else f"({f} {'or' if c == '|' else 'and'} {g})"), k
        f, j = go(i+2); return f"{'all' if c == 'A' else 'any'}([{f} for {s[i+1]} in (0,1)])", j
    return eval("lambda S,P,R,a,b,c: " + go(0)[0])
def hold(L, st):
    f = comp(L); return [all(f(*M, *t) for t in itertools.product((0, 1), repeat=3)) for M in st]
rnd = random.Random(7); viol = prem = 0; smp = rnd.sample(SM, 700)
for B in smp:
    for A in ("S", "Pa", "AxRxa", "EyRay"):
        for d in (False, True):
            p = hold(">" + (B + A if d else A + B), STR); q = hold(goal(A, B, "b", "y", d), STR)
            prem += sum(p); viol += sum(x and not y for x, y in zip(p, q))
J(8, viol == 0 and prem > 1000, f"the statement by truth in all 128 structures on 2 things: {len(smp)} B x 4 A x 2 schemata, premise true {prem} times, conclusion false {viol} times")
bad8 = [B for B in ("Pb", "Rbb") if not all(hold(goal("Pb", B, "b", "y", False), STR)) and all(hold(">Pb" + B, STR))]
J(9, bad8 == ["Pb"], "control: with b also in A the same test does find the false result")
VAC = True   # 63 r21 read so that a quantifier may bind nothing: K03 has such B at two quantifiers, my list above has not
sub = [p + v + q + w + t for v, w in ("xz", "zx") for p in "AE" for q in "AE" for t in ["Pb"] + ["R" + s + t for s in "ab" + v + w for t in "ab" + v + w if "b" in s + t]]
n, g, r = run(As, sub, "b", "y", False); inner = sum(B[2] == "A" for B in sub)
J(10, n == g and inner == 32, f"two nested quantifiers, b inside: {len(sub)} B, {g} of {n} reached; K03 tries only the {len(sub) - inner} with inner (Ex), though it prints 'every B(b)'")
sys.exit(bad > 0)
