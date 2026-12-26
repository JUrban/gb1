"""Referee's own checks; nothing imported from proof/ except in J09, J10, which test the first reader's program.
A formula is a string in prefix notation: S, Pt, Rtt atoms; N not; I K D implies/and/or; Av.. Ev.. quantifiers.
Lower-case letters: a-h free, u-z bound.  A letter-for-letter replacement is str.replace."""
import sys, os, itertools, random, re
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
FREE, BOUND = "abcdefgh", "uvwxyz"
bad = 0
def J(n, ok, t):
    global bad; bad += not ok; print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {t}")

def end(s, i=0):
    """index behind the expression that starts at i"""
    c = s[i]
    if c in "SPR": return i + 1 + "SPR".index(c)
    if c == "N": return end(s, i + 1)
    if c in "IKD": return end(s, end(s, i + 1))
    return end(s, i + 2)

memo = {}
def formula(s):
    """page 63 r21, word for word: Qv G(v) is a formula if G(e) is one (e new) and does not contain v"""
    if s in memo: return memo[s]
    c = s[0]
    if c in "SPR": r = len(s) == end(s) and all(t in FREE for t in s[1:])
    elif c == "N": r = formula(s[1:])
    elif c in "IKD": m = end(s, 1); r = formula(s[1:m]) and formula(s[m:])
    else:
        v, G = s[1], s[2:]
        e = next(t for t in FREE if t not in s)
        r = "A" + v not in G and "E" + v not in G and formula(G.replace(v, e))
    memo[s] = r
    return r

class No(Exception): pass
def rename(s, i, w):
    """rename the quantifier at index i to w; only inside its scope"""
    j = end(s, i); v = s[i + 1]
    if s[i] not in "AE" or w in s[i + 2:j]: raise No("collision")
    t = s[:i] + s[i:j].replace(v, w) + s[j:]
    if not formula(t): raise No("no formula")
    return t
def put(s, u, t):
    r = s.replace(u, t)
    if not formula(r): raise No("no formula")
    return r
def schema(s, dual):
    m = end(s, 1); L, R = s[1:m], s[m:]
    side, B = (R, L) if dual else (L, R)
    if "a" in side: raise No("a in the other member")
    if "x" in B: raise No("x in B(a)")
    q = ("E" if dual else "A") + "x" + B.replace("a", "x")
    r = "I" + (q + R if dual else L + q)
    if not formula(r): raise No("no formula")
    return r
def quants(s, v, lo, hi): return [i for i in range(lo, hi) if s[i] in "AE" and s[i + 1] == v]
def part(s, dual): m = end(s, 1); return (1, m) if dual else (m, len(s))
def allren(s, v, w, dual, order=1):
    for i in quants(s, v, *part(s, dual))[::order]: s = rename(s, i, w)
    return s

def proof(A, B, dual, skip3=False):
    """answer.md, steps 1-6, literally; every line goes through the rules"""
    s = "I" + (B + A if dual else A + B)
    c = next(t for t in "cdefgh" if t not in s) if "a" in s else None
    if c: s = put(s, "a", c)
    s = put(s, "b", "a")
    if not skip3: s = allren(s, "x", "y", dual)
    s = schema(s, dual)
    if c: s = put(s, c, "a")
    z = next(t for t in "zwvu" if t not in s)
    s = rename(s, part(s, dual)[0], z)
    s = allren(s, "y", "x", dual, -1)
    return rename(s, part(s, dual)[0], "y")
def goal(A, B, dual):
    q = ("E" if dual else "A") + "y" + B.replace("b", "y")
    return "I" + (q + A if dual else A + q)

def atoms(L): return ["P" + s for s in L] + ["R" + s + t for s in L for t in L]
def forms(q, k, L, bnd):
    if q == k == 0: return atoms(L)
    out = []
    if q:
        for v in bnd:
            for f in forms(q - 1, k, L + v, bnd.replace(v, "")): out += ["A" + v + f, "E" + v + f]
    if k:
        out += ["N" + f for f in forms(q, k - 1, L, bnd)]
        for i in range(q + 1):
            for j in range(k):
                R = forms(q - i, k - 1 - j, L, bnd)
                out += [o + f + g for f in forms(i, j, L, bnd) for g in R for o in "IKD"]
    return out

# J01: the theorem, by the six steps, on ALL formulas B within the bounds
Bs = []
for q, k in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1)): Bs += forms(q, k, "ab", "xz")
assert all(formula(B) for B in Bs) and len(set(Bs)) == len(Bs)
As = ["S", "Pa", "Rac", "AxRxa", "EyRay", "AxEyRxy", "KAyPyAxPx"]
n = 0; ok = True
Bb = [B for B in Bs if "b" in B]
for B in Bb:
    for A in As:
        for d in (0, 1): ok &= proof(A, B, d) == goal(A, B, d); n += 1
J(1, ok, f"steps 1-6 by my own rules, all {len(Bb)} B(b) with P,R,a,b,x,z, both quantifiers, not/and/or/implies, up to (2 quantifiers,0),(1,1); 7 A; both schemata: {n} derivations end in the goal")

# J02: random deeper pairs
rnd = random.Random(1717)
def gen(d, L, bnd):
    r = rnd.random()
    if d == 0 or r < .1: return rnd.choice(["P" + rnd.choice(L), "R" + rnd.choice(L) + rnd.choice(L)])
    if r < .6 and bnd: v = rnd.choice(bnd); return rnd.choice("AE") + v + gen(d - 1, L + v + v, bnd.replace(v, ""))
    if r < .67: return "N" + gen(d - 1, L, bnd)
    return rnd.choice("IKD") + gen(d - 1, L, bnd) + gen(d - 1, L, bnd)
ok = True; hx = n = 0
while n < 4000:
    A, B = gen(4, "acd", "xyzw"), gen(6, "abcd", "xzw")
    if "b" not in B: continue
    n += 1; hx += "x" in B
    for d in (0, 1): ok &= proof(A, B, d) == goal(A, B, d)
J(2, ok, f"the same on {n} random deeper pairs, {hx} with x in B(b)")

# J03: Lemma 1
ok = True; n = 0
for F in Bs + [gen(5, "abcd", "xyz") for _ in range(2000)]:
    for s, t in (("a", "b"), ("b", "a"), ("a", "e")):
        G = F.replace(s, t); n += 1
        ok &= formula(G) and re.sub("[^u-z]", "", G) == re.sub("[^u-z]", "", F)
J(3, ok, f"Lemma 1: free letter for free letter keeps formulas formulas, bound letters unchanged ({n} cases)")

# J04: Lemma 2, all orders
ok = True; n = 0; one = forms(1, 0, "ab", "xz")
for F in Bs + [o + f + g for o in "KI" for f in one for g in one] + [gen(5, "ab", "xzw") for _ in range(3000)]:
    ps = quants(F, "x", 0, len(F))
    for o in itertools.permutations(ps) if len(ps) < 5 else [ps]:
        G = F
        for i in o: G = rename(G, i, "y")
        ok &= G == F.replace("x", "y"); n += 1
J(4, ok, f"Lemma 2: x -> y quantifier by quantifier, every order, always legal and ends in F[x->y] ({n} orders)")

# J05: semantics, independent of any derivation
def val(s, i, M, env):
    c = s[i]
    if c == "S": return M[0], i + 1
    if c == "P": return M[1][env[s[i + 1]]], i + 2
    if c == "R": return M[2][env[s[i + 1]]][env[s[i + 2]]], i + 3
    if c == "N": x, j = val(s, i + 1, M, env); return not x, j
    if c in "IKD":
        x, j = val(s, i + 1, M, env); y, j = val(s, j, M, env)
        return ((not x or y) if c == "I" else (x and y) if c == "K" else (x or y)), j
    r = []
    for t in range(len(M[1])): x, j = val(s, i + 2, M, {**env, s[i + 1]: t}); r.append(x)
    return (all(r) if c == "A" else any(r)), j
def models():
    for m in (1, 2):
        rows = list(itertools.product((False, True), repeat=m))
        for S in (False, True):
            for P in rows:
                for R in itertools.product(rows, repeat=m): yield S, P, R
MS = list(models())
def true_in(s, M):
    fr = sorted(set(s) & set(FREE))
    return all(val(s, 0, M, dict(zip(fr, e)))[0] for e in itertools.product(range(len(M[1])), repeat=len(fr)))
small = [B for B in forms(0, 0, "ab", "") + forms(1, 0, "ab", "xz") + forms(2, 0, "ab", "xz") if "b" in B]
ok = True; hit = n = 0
for B in small:
    for A in ("S", "Pa", "AxEyRxy"):
        for d in (0, 1):
            p, g = "I" + (B + A if d else A + B), goal(A, B, d); n += 1
            for M in MS:
                if true_in(p, M): hit += 1; ok &= true_in(g, M)
J(5, ok, f"meaning: {n} pairs in all {len(MS)} structures of 1-2 things; premise true {hit} times, conclusion true each time")

# J06: the hypotheses
f1 = all(true_in("IPbPb", M) for M in MS) and not all(true_in("IPbAyPy", M) for M in MS)
f2 = all(true_in("IRbbRbb", M) for M in MS) and not all(true_in("AyIRbbRyb", M) for M in MS)
f3 = not formula(goal("S", "EyRyb", 0))
J(6, f1 and f2 and f3, "dropping a hypothesis: b in A, b left elsewhere in B: countermodels; y in B(b): the conclusion is no formula")

# J07: steps 3/4: without step 3 the schema is refused exactly when x is in B
ok = True; ref = 0
for B in Bb:
    try: r = proof("S", B, 0, skip3=True) == goal("S", B, 0); ok &= r and "x" not in B
    except No as e: ref += 1; ok &= "x" in B and str(e) == "x in B(a)"
J(7, ok, f"without step 3 the schema refuses exactly the B(b) that contain x ({ref} of {len(Bb)})")

# J08: step 6: order x->z, y->x, z->y is needed
s = "AxEyRyx"; res = []
for o in itertools.permutations([("x", "z"), ("y", "x"), ("z", "y")]):
    t = s
    try:
        for v, w in o:
            p = quants(t, v, 0, len(t))
            if not p: raise No("nothing to rename")
            for i in p: t = rename(t, i, w)
        res.append((o, t))
    except No: pass
J(8, res == [((("x", "z"), ("y", "x"), ("z", "y")), "AyExRxy")], "step 6 on (x)(Ey)R(y,x): of the six orders of the three renamings only the one used is legal")

# J09: what K03 enumerates
src = open(os.path.join(HERE, "..", "proof", "checks", "run_all.py"), encoding="utf8").read()
sys.path.insert(0, os.path.join(HERE, "..", "proof", "checks"))
import kernel
ns = {"AT": lambda P, *t: ("at", P, t), "QUANT": kernel.QUANT}
exec(src[src.index("def forms("):src.index("As = [")], ns)
def pol(F):
    k = F[0]
    if k == "at": return F[1] + "".join(F[2])
    if k == "not": return "N" + pol(F[1])
    if k in ("imp", "and", "or"): return {"imp": "I", "and": "K", "or": "D"}[k] + pol(F[1]) + pol(F[2])
    return {"all": "A", "ex": "E"}[k] + F[1] + pol(F[2])
th = {pol(F) for q, k in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1)) for F in ns["forms"](q, k, (), ("a", "b"), ("x", "z"))}
th = {s for s in th if "b" in s}
miss = set(Bb) - th; inner = [s for s in miss if re.match("[AE].A", s)]
J(9, th < set(Bb) and len(inner) > 0 and not any(re.match("[AE].A", s) for s in th) and not any(set(s) & set("IK") for s in th),
  f"K03 is not 'every B(b)' of its bounds: it lists {len(th)} of {len(Bb)}; no inner all-sign ({len(inner)} missing), no and/implies")

# J10: the rules of page 63 that K12 leaves out, under 'every (y)F is false'
def drop(s):
    c = s[0]
    if c in "SPR": return s
    if c == "N": return "N" + drop(s[1:])
    if c in "IKD": m = end(s, 1); return c + drop(s[1:m]) + drop(s[m:])
    return "KSNS" if s[:2] == "Ay" else s[:2] + drop(s[2:])
def sub(s, G):
    """formula G(h) for the formula variable P(.)"""
    return re.sub("P([a-z])", lambda m: G.replace("h", m[1]), s)
ok = True; n = 0
while n < 3000:
    F, G = gen(4, "ab", "xy"), gen(2, "abh", "zw") if n % 2 else "A" + "y" + gen(2, "abhy", "zw")
    if n % 2 == 0: F = gen(4, "ab", "xzw").replace("w", "u").replace("z", "v")
    H = sub(F, G)
    if not formula(H): raise SystemExit("bad sample")
    n += 1; ok &= drop(H) == sub(drop(F), drop(G)); ok &= drop("I" + F + G) == "I" + drop(F) + drop(G)
ax = all(true_in(drop(a), M) for a in ("IAxPxPa", "IPaExPx") for M in MS)
J(10, ok and ax and not all(true_in(drop("IDPdNPdAyDPyNPy"), M) for M in MS),
  f"K12 tests only the schemata and free letters; the missing rules (detachment, formula for formula variable, the two initial formulas) also survive that reading ({n} cases)")
sys.exit(bad > 0)
