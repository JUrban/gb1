"""Referee's own checks. Formulas are flat token strings in prefix form, not the first reader's trees:
N F | C F G | D F G | I F G | A v F | E v F | P t | R s t | S.   Free: a b c d e ; bound: x y z w."""
import itertools, random, sys
FREE, BOUND = "abcde", "xyzw"
ARITY = {"N": 1, "C": 2, "D": 2, "I": 2}
bad = 0
def J(n, ok, txt):
    global bad; bad += not ok
    print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {txt}")

def parse(s, i=0, scope=""):
    """end of the formula starting at i, or -1: page 63 r21 (no letter bound twice, no bound letter loose)"""
    if i < 0 or i >= len(s): return -1
    k = s[i]
    if k == "S": return i + 1
    if k in "PR":
        n = 1 if k == "P" else 2
        t = s[i+1:i+1+n]
        return i + 1 + n if len(t) == n and all(c in FREE or c in scope for c in t) else -1
    if k in ARITY:
        i += 1
        for _ in range(ARITY[k]):
            i = parse(s, i, scope)
            if i < 0: return -1
        return i
    if k in "AE":
        v = s[i+1]
        return -1 if v not in BOUND or v in scope else parse(s, i + 2, scope + v)
    return -1
def formula(s): return parse(s) == len(s)
def end(s, i):
    """end of the subexpression at i, letters not judged"""
    k = s[i]
    if k == "S": return i + 1
    if k in "PR": return i + (2 if k == "P" else 3)
    if k in "AE": return end(s, i + 2)
    i += 1
    for _ in range(ARITY[k]): i = end(s, i)
    return i
def check(old, new, kind, data=()):
    """judges a step old => new; does not produce it"""
    if not (formula(old) and formula(new)): return False
    if kind == "sub":
        s, t = data; return s in FREE and t in FREE and new == old.replace(s, t)
    if kind == "ren":                                  # one quantifier; new letter absent from its scope
        i, w = data
        if old[i] not in "AE": return False
        v, j = old[i+1], end(old, i)
        return w not in old[i+2:j] and new == old[:i+1] + w + old[i+2:j].replace(v, w) + old[j:]
    m = end(old, 1); L, R = old[1:m], old[m:]
    if old[0] != "I": return False
    if kind == "all": return "a" not in L and "x" not in R and new == "I" + L + "Ax" + R.replace("a", "x")
    if kind == "ex":  return "a" not in R and "x" not in L and new == "IEx" + L.replace("a", "x") + R
    return False

def proof(A, B, u, v, dual):
    """answer.md steps 1-6; the lines are written down first, then judged one by one by check()"""
    lines = ["I" + B + A if dual else "I" + A + B]; why = []
    def go(new, kind, data=()): why.append((kind, data)); lines.append(new)
    def ren(i, w):
        s = lines[-1]; j = end(s, i); old = s[i+1]
        go(s[:i+1] + w + s[i+2:j].replace(old, w) + s[j:], "ren", (i, w))
    def allren(inner, s_, t_):
        while True:
            s = lines[-1]; m = end(s, 1); lo, hi = (1, m) if dual else (m, len(s))
            q = [i for i in range(lo + inner, hi) if s[i] in "AE" and s[i+1] == s_]
            if not q: return
            ren(q[-1], t_)                             # innermost/last first
    c = None
    if u != "a" and "a" in lines[0]:
        c = next(t for t in "cde" if t not in lines[0]); go(lines[-1].replace("a", c), "sub", ("a", c))
    if u != "a": go(lines[-1].replace(u, "a"), "sub", (u, "a"))
    if v != "x": allren(0, "x", v)
    s = lines[-1]; m = end(s, 1)
    if dual: go("IEx" + s[1:m].replace("a", "x") + s[m:], "ex")
    else: go("I" + s[1:m] + "Ax" + s[m:].replace("a", "x"), "all")
    if c: go(lines[-1].replace(c, "a"), "sub", (c, "a"))
    if v != "x":
        pos = lambda: 1 if dual else end(lines[-1], 1)
        ren(pos(), "w"); allren(2, v, "x"); ren(pos(), v)
    return lines, why
def holds(A, B, u, v, dual):
    ls, why = proof(A, B, u, v, dual); M = B.replace(u, v)
    goal = "IE" + v + M + A if dual else "I" + A + "A" + v + M
    return ls[-1] == goal and all(check(p, q, *w) for p, q, w in zip(ls, ls[1:], why))

def gen(q, k, scope, free, bnd, cons):
    if q == 0 and k == 0:
        L = free + scope
        for s in L: yield "P" + s
        for s in L:
            for t in L: yield "R" + s + t
    if q:
        for v in bnd:
            if v not in scope:
                for o in "AE":
                    for f in gen(q - 1, k, scope + v, free, bnd, cons): yield o + v + f
    if k:
        if "N" in cons:
            for f in gen(q, k - 1, scope, free, bnd, cons): yield "N" + f
        for i in range(q + 1):
            for j in range(k):
                R = list(gen(q - i, k - 1 - j, scope, free, bnd, cons))
                for f in gen(i, j, scope, free, bnd, cons):
                    for g in R:
                        for o in cons:
                            if o != "N": yield o + f + g
def rnd(r, d, free, bnd, scope=""):
    x = r.random(); o = [v for v in bnd if v not in scope]
    if d == 0 or x < .12: return "R" + r.choice(free + scope * 2) + r.choice(free + scope * 2)
    if x < .55 and o:
        v = r.choice(o); return r.choice("AE") + v + rnd(r, d - 1, free, bnd, scope + v)
    if x < .62: return "N" + rnd(r, d - 1, free, bnd, scope)
    return r.choice("CDI") + rnd(r, d - 1, free, bnd, scope) + rnd(r, d - 1, free, bnd, scope)

# J01: formula concept: closure under the page's formation rule = structural test
def close():
    F0 = {"P" + s for s in "abd"} | {"R" + s + t for s in "abd" for t in "abd"}
    lev = [F0]
    for _ in range(2):
        new = set()
        for f in lev[-1]:
            for a in "abd":
                for v in "xy":
                    if v not in f and a in f: new |= {o + v + f.replace(a, v) for o in "AE"}
        lev.append(new)
    return lev
lev = close(); ok = True; n = 0
for q in (1, 2):
    direct = {f for f in gen(q, 0, "", "abd", "xy", "") if all(f[i+1] in f[2*q:] for i in range(0, 2*q, 2))}
    few = lambda S: {f for f in S if formula(f)}
    ok &= lev[q] <= direct and few(lev[q]) == lev[q]; n += len(direct)
    ok &= direct == lev[q]
J(1, ok, f"formulas made by the rule of 63 r21 = formulas by my structural test ({n} with 1-2 quantifiers over one atom)")

# J02: theorem, complete small range, all connectives, both quantifiers at every depth
As = ["S", "Pa", "Rac", "AxRxa", "EyRay", "AxEyRxy", "CAxPxEyRya"]
ok = True; n = 0
for u, v in itertools.product("ab", "xy"):
    bnd = "xyz".replace(v, "")
    for q, k in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1)):
        for B in gen(q, k, "", "ab", bnd, "NCDI" if k and q == 0 or v == "y" else "ND"):
            if u not in B: continue
            for A in As:
                if u in A: continue
                n += 1; ok &= holds(A, B, u, v, False) and holds(A, B, u, v, True)
J(2, ok, f"theorem: {n} pairs A,B(u), u in a,b and v in x,y, both schemata: every line accepted by a separate judge, end formula right")

# J03: larger random formulas
r = random.Random(1717); ok = True; n = hx = 0
for u, v in itertools.product("ab", "xy"):
    for _ in range(3000):
        A = rnd(r, 4, "abd".replace(u, ""), "xyz"); B = rnd(r, 5, "abd", "xyz".replace(v, ""))
        n += 1; hx += "x" in B; ok &= holds(A, B, u, v, r.random() < .5)
J(3, ok, f"theorem on {n} random pairs ({hx} with x bound in B)")

# J04: Lemma 1
ok = True; n = 0
for q, k in ((1, 0), (2, 0), (1, 1), (0, 1)):
    for F in gen(q, k, "", "ab", "xy", "NI"):
        for s, t in (("a", "b"), ("b", "a"), ("a", "d")):
            G = F.replace(s, t); n += 1
            ok &= formula(G) and [c for c in G if c in BOUND] == [c for c in F if c in BOUND]
J(4, ok, f"Lemma 1: {n} replacements of a free letter leave a formula with the same bound letters")

# J05: Lemma 2, every order, free-standing and in the scope of a foreign quantifier (as step 6 needs it)
ok = True; n = 0
def orders(F, G):
    global n, ok
    q = [i for i in range(len(F)) if F[i] in "AE" and F[i+1] == "x"]
    for o in itertools.permutations(q):
        s = F
        for i in o:
            j = end(s, i); t = s[:i+1] + "y" + s[i+2:j].replace("x", "y") + s[j:]
            ok &= check(s, t, "ren", (i, "y")); s = t
        n += 1; ok &= s == G
for q, k in ((1, 0), (2, 0), (1, 1), (2, 1)):
    for F in gen(q, k, "", "a", "xz", "NC"):
        orders(F, F.replace("x", "y"))
        H = "Aw" + F.replace("a", "w"); orders(H, H.replace("x", "y"))
J(5, ok, f"Lemma 2: {n} orders of renaming x to y, all legal, all end in F[x->y]; also under an enclosing (w)")

# J06: truth of the result, by my own evaluation in all structures with 1 and 2 things
def ev(s, i, D, I, env):
    k = s[i]
    if k == "S": return I["S"], i + 1
    if k == "P": return env[s[i+1]] in I["P"], i + 2
    if k == "R": return (env[s[i+1]], env[s[i+2]]) in I["R"], i + 3
    if k == "N": x, j = ev(s, i + 1, D, I, env); return not x, j
    if k in "CDI":
        x, j = ev(s, i + 1, D, I, env); y, j = ev(s, j, D, I, env)
        return (x and y if k == "C" else x or y if k == "D" else (not x) or y), j
    vals = [ev(s, i + 2, D, I, {**env, s[i+1]: d})[0] for d in D]
    return (all(vals) if k == "A" else any(vals)), end(s, i)
def sub(L): return itertools.chain.from_iterable(itertools.combinations(L, m) for m in range(len(L) + 1))
ST = [(range(m), {"S": S, "P": set(P), "R": set(R)}) for m in (1, 2) for S in (0, 1) for P in sub(range(m))
      for R in sub(list(itertools.product(range(m), repeat=2)))]
def true_in(s, D, I):
    fr = [c for c in "abcde" if c in s]
    return all(ev(s, 0, D, I, dict(zip(fr, e)))[0] for e in itertools.product(D, repeat=len(fr)))
ok = True; n = pos = 0
for _ in range(400):
    A = rnd(r, 2, "ad", "xyz"); B = rnd(r, 2, "abb", "xz")
    if "b" not in B: continue
    for D, I in ST:
        for p, g in (("I" + A + B, "I" + A + "Ay" + B.replace("b", "y")), ("I" + B + A, "IEy" + B.replace("b", "y") + A)):
            t = true_in(p, D, I); n += 1; pos += t; ok &= t == true_in(g, D, I)
J(6, ok, f"premise true in a structure exactly when the conclusion is: {n} comparisons ({pos} with true premise), no counterexample")

# J07: hypotheses needed
def val(s): return all(true_in(s, D, I) for D, I in ST)
J(7, val("IPbPb") and not val("IPbAyPy") and val("ISIRbbRbb") and not val("IDSNSAyIRbbRyb") and not formula("ISAyEyRyy"),
  "b also in A or elsewhere in B: result refutable; y in B(b): no formula")

# J08: 'renaming cannot be spared': the reading N also on the axioms and on formula substitution, which K12 leaves out
def drop(s, i=0):
    k = s[i]
    if k in "SPR": return s[i:end(s, i)]
    if k in ARITY:
        out = k; j = i + 1
        for _ in range(ARITY[k]): out += drop(s, j); j = end(s, j)
        return out
    return "CSNS" if s[i:i+2] == "Ay" else s[i:i+2] + drop(s, i + 2)
ok = True; n = 0
for _ in range(400):
    F = rnd(r, 2, "aad", "yz")
    for ax in ("IAx" + F.replace("a", "x") + F, "I" + F + "Ex" + F.replace("a", "x")):
        ok &= formula(ax) and val(drop(ax)); n += 1
    L, M = rnd(r, 2, "ad", "xyz"), rnd(r, 2, "ad", "xyz")
    ok &= drop("I" + L + M) == "I" + drop(L) + drop(M)
g = "IDPdNPdAyDPyNPy"
ok &= val(g) and not val(drop(g)) and val(drop("IDPdNPdDPbNPb"))
J(8, ok, f"every (y)F read as false: {n} instances of the two axioms of 63 r07 stay true, implication is kept, the theorem's conclusion fails")

# J09: range of K03
mine = [B for q, k in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1)) for B in gen(q, k, "", "ab", "xz", "ND") if "b" in B]
inner = [B for B in mine if not (B[0] in "AE" and B[2] == "A")]
J(9, len(inner) * 6 == 6336 and len(mine) > len(inner),
  f"K03 says 'every B(b)' up to (2,0),(1,1): with not/or alone there are {len(mine)}, it takes {6336 // 6}: an inner (x) is left out, and so are &, ->")
sys.exit(bad > 0)
