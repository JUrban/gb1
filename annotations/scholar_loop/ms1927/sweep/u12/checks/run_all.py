"""Checks for R110, R112, R125. Run from the folder: python -I -B checks/run_all.py"""
import itertools, random

results = []
def check(name, ok, text):
    print(f"K{len(results)+1:02d} {'PASS' if ok else 'FAIL'} {name}: {text}")
    results.append(ok)

def subsets(s):
    s = list(s)
    return [frozenset(c) for r in range(len(s)+1) for c in itertools.combinations(s, r)]

# ---------- R110: the sets 0, 0+(0), ... are all different ----------
ns = [frozenset()]
for _ in range(12):
    ns.append(ns[-1] | {ns[-1]})
check("R110", len(set(ns)) == 13
      and all(n not in n and all(e <= n for e in n) for n in ns)
      and all(ns[j] in ns[k] for k in range(13) for j in range(k)),
      "first 13 sets 0, x+(x): transitive, not self-membered, pairwise different")

# ---------- R112, step 1: a choice function from axiom 6 (non-empty, disjoint) ----------
def pair(a, b):
    return frozenset([frozenset([a]), frozenset([a, b])])

def reduction(n):
    m = frozenset(range(n))
    T = subsets(m)
    U = set(m) | set(T)          # union of m and the power set of m
    S = [b for b in T if b]
    star = {b: frozenset(pair(b, x) for x in b) for b in S}
    fam = list(star.values())
    ok = all(fam) and all(not (p & q) for p, q in itertools.combinations(fam, 2))
    ok = ok and all(part <= U for s in fam for p in s for part in p)  # pair in T(T(U))
    count = 0
    for sel in itertools.product(*[list(s) for s in fam]):
        R = frozenset(sel)
        count += 1
        for b in S:
            xs = [x for x in b if pair(b, x) in R]
            ok = ok and len(xs) == 1 and len(R & star[b]) == 1
    want = 1
    for b in S:
        want *= len(b)
    return ok and count == want, count

r = [reduction(n) for n in range(4)]
check("R112-reduction", all(o for o, _ in r),
      f"sets of 0..3 things: the pair family is non-empty, disjoint; every representative set is a choice function ({[c for _, c in r]})")

# ---------- R112, step 2: Zermelo's chain ----------
def chain_checks(n, phi):
    """phi: dict mask -> chosen bit, for every non-empty mask."""
    m = (1 << n) - 1
    succ = lambda A: A & ~(1 << phi[A]) if A else 0
    K = {m}
    while True:
        new = {succ(A) for A in K} | {A & B for A in K for B in K}
        if new <= K:
            break
        K |= new
    sub = lambda a, b: a & b == a
    total = all(sub(A, B) or sub(B, A) for A in K for B in K)
    step = all(sub(A, succ(C)) or sub(C, A) for A in K for C in K)
    def hull(B):
        D = m
        for A in K:
            if sub(B, A):
                D &= A
        return D
    R = {x: hull(1 << x) for x in range(n)}
    least = True
    for B in range(1, m+1):
        C = hull(B)
        f = phi[C]
        least = least and C in K and bool(B >> f & 1) and R[f] == C and all(R[f] >> b & 1 for b in range(n) if B >> b & 1)
    le = lambda x, y: bool(R[x] >> y & 1)
    rng = range(n)
    order = (all(le(x, x) for x in rng)
             and all(le(x, y) or le(y, x) for x in rng for y in rng)
             and all(x == y for x in rng for y in rng if le(x, y) and le(y, x))
             and all(le(x, z) for x in rng for y in rng for z in rng if le(x, y) and le(y, z)))
    return total, step, least, order, K

def choice_functions(n):
    masks = list(range(1, 1 << n))
    for c in itertools.product(*[[i for i in range(n) if A >> i & 1] for A in masks]):
        yield dict(zip(masks, c))

agg = [True]*4
count = 0
for n in range(5):
    for phi in choice_functions(n):
        res = chain_checks(n, phi)
        agg = [a and b for a, b in zip(agg, res[:4])]
        count += 1
rnd = random.Random(1)
extra = 0
for n in (5, 6, 7):
    for _ in range(300):
        phi = {A: rnd.choice([i for i in range(n) if A >> i & 1]) for A in range(1, 1 << n)}
        res = chain_checks(n, phi)
        agg = [a and b for a, b in zip(agg, res[:4])]
        extra += 1
scope = f"all {count} choice functions on 0..4 things and {extra} random ones on 5..7"
check("R112-comparable", agg[0], "the chain is totally ordered by inclusion; " + scope)
check("R112-successor", agg[1], "for A, C in the chain: A within C' or C within A; " + scope)
check("R112-least", agg[2], "phi(C_B) lies in B, R_f = C_B contains B; " + scope)
check("R112-wellorder", agg[3], "x<=y iff y in R_x is a linear order on the finite set; " + scope)

# chain = intersection of ALL closed families (the definition used in the proof), n <= 3
ok = True
for n in range(4):
    m = (1 << n) - 1
    allfam = [set(c) for r_ in range(1, (1 << n)+1) for c in itertools.combinations(range(1 << n), r_)]
    for phi in choice_functions(n):
        succ = lambda A: A & ~(1 << phi[A]) if A else 0
        inter = set(range(m+1))
        for F in allfam:
            if m in F and all(succ(A) in F for A in F) and all(A & B in F for A in F for B in F):
                inter &= F
        ok = ok and inter == chain_checks(n, phi)[4]
check("R112-definition", ok, "intersection of all closed families equals the generated chain, 0..3 things")

# ---------- R125: a model of the definitions in which the three laws fail ----------
add = lambda a, b: a + b
mul = lambda a, b: a * len(b)          # a put for every sign of b
suc = lambda a: a + "x"
one = "x"
words = ["".join(w) for k in range(1, 5) for w in itertools.product("xy", repeat=k)]
check("R125-recursion", all(add(a, one) == suc(a) and mul(a, one) == a and suc(a) != one
                            and all(add(a, suc(b)) == suc(add(a, b)) and mul(a, suc(b)) == add(mul(a, b), a) for b in words)
                            for a in words),
      f"recursion equations for + and . hold with 1=x, successor = append x, all words of length 1..4 ({len(words)})")
small = [w for w in words if len(w) <= 3]
check("R125-regrouping", all(add(a, add(b, c)) == add(add(a, b), c)
                             and mul(a, add(b, c)) == add(mul(a, b), mul(a, c))
                             and mul(a, mul(b, c)) == mul(mul(a, b), c)
                             for a in small for b in small for c in small),
      f"a+(b+c), a(b+c), a(bc) laws hold, words of length 1..3 ({len(small)**3} triples)")
check("R125-comm-sum", add("y", one) != add(one, "y"), f"y+1={add('y',one)}, 1+y={add(one,'y')}")
check("R125-comm-prod", mul(one, "y") != mul("y", one), f"1.y={mul(one,'y')}, y.1={mul('y',one)}")
lhs = mul(add("x", "y"), "xx")
rhs = add(mul("x", "xx"), mul("y", "xx"))
check("R125-right-distr", lhs != rhs, f"(x+y).xx={lhs}, x.xx+y.xx={rhs}")
nums = ["1"*k for k in range(1, 8)]
check("R125-numerals", all(add(a, b) == add(b, a) and mul(a, b) == mul(b, a)
                           and all(mul(add(a, b), c) == add(mul(a, c), mul(b, c)) for c in nums)
                           for a in nums for b in nums),
      "for numerals 1..7 every instance of the three laws comes out equal by writing both sides")

print(f"{sum(results)}/{len(results)} pass")
