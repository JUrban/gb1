"""Referee's own checks for t15x.  Nothing imported from the first reader.
A relation on n elements is a tuple of n successor bit masks (row a, bit b: a->b)."""
import itertools as I

def tc(r):
    "transitive closure (Warshall on rows)"
    r = list(r)
    for k in range(len(r)):
        for i in range(len(r)):
            if r[i] >> k & 1: r[i] |= r[k]
    return tuple(r)

def tc0(r):
    "the same, a->a not counted"
    return tuple(x & ~(1 << i) for i, x in enumerate(tc(r)))

def cond(r):
    "R080 word for word, on elements: a 3-cycle or longer, or a<->b with a joined further element"
    # in a closed system a longer cycle contains a 3-cycle a->b->c->a (shortcut), so 3 suffices
    n = len(r); h = lambda a, b: r[a] >> b & 1
    for a, b, c in I.permutations(range(n), 3):
        if h(a, b) and h(b, c) and h(c, a): return True
        if h(a, b) and h(b, a) and (h(a, c) or h(c, a) or h(b, c) or h(c, b)): return True
    return False

def unique(r, close):
    """exactly one independent axiom system iff the indispensable sentences generate R:
    p is indispensable if R without p does not generate R; if a minimal S has a dispensable p,
    thinning R without p gives another one."""
    n = len(r); e = [0] * n
    for a in range(n):
        for b in range(n):
            if r[a] >> b & 1:
                q = list(r); q[a] ^= 1 << b
                if close(q) != r: e[a] |= 1 << b
    return close(e) == r

def extend(L, loops):
    "all closed systems on n+1 elements from those on n: predecessors D and successors U of the new element"
    out = []
    for r in L:
        n = len(r); full = 1 << n
        ups = [U for U in range(full) if all(r[u] & ~U == 0 for u in range(n) if U >> u & 1)]
        downs = [D for D in range(full) if all(D >> x & 1 for x in range(n) if r[x] & D)]
        for D in downs:
            for U in ups:
                if any(D >> x & 1 and U & ~r[x] & ~(0 if loops else 1 << x) for x in range(n)): continue
                m = tuple(r[x] | ((D >> x & 1) << n) for x in range(n))
                if not loops: out.append(m + (U,)); continue
                if not D & U: out.append(m + (U,))
                out.append(m + (U | full,))
    return out

def closed_noloop_ext(L):
    "a->a not counted: closure must be tested after dropping loops"
    out = []
    for r in L:
        n = len(r); refl = [r[i] | 1 << i for i in range(n)]
        ups = [U for U in range(1 << n) if all(refl[u] & ~U == 0 for u in range(n) if U >> u & 1)]
        downs = [D for D in range(1 << n) if all(D >> x & 1 for x in range(n) if refl[x] & D)]
        for D in downs:
            for U in ups:
                if all(U & ~refl[x] == 0 for x in range(n) if D >> x & 1):
                    out.append(tuple(r[x] | ((D >> x & 1) << n) for x in range(n)) + (U,))
    return out

no = bad = 0
def J(ok, text):
    global no, bad
    no += 1; bad += not ok
    print(f"J{no:02d} {'PASS' if ok else 'FAIL'} {text}")

# 1. direct listing of all subsets on up to 3 elements, both conventions, also validates unique()
def subsets(r):
    P = [(a, b) for a in range(len(r)) for b in range(len(r)) if r[a] >> b & 1]
    for k in range(len(P) + 1):
        for s in I.combinations(P, k):
            q = [0] * len(r)
            for a, b in s: q[a] |= 1 << b
            yield s, tuple(q)
def direct(r, close):
    gens = [set(s) for s, q in subsets(r) if close(q) == r]
    return sum(not any(g < s for g in gens) for s in gens)
ok = okc = True; N = 0
for close in (tc, tc0):
    for n in (1, 2, 3):
        R = {close([x >> n * i & (1 << n) - 1 for i in range(n)]) for x in range(1 << n * n)}
        for r in R:
            c = direct(r, close); N += 1
            ok &= (c > 1) == cond(r) and c >= 1; okc &= (c == 1) == unique(r, close)
J(ok, f"theorem by direct listing of all subsets, 1 to 3 elements, a->a counted and not counted ({N} systems)")
J(okc, "one independent axiom system iff the indispensable sentences generate R (same systems)")

# 2. larger complete listings through the indispensable sentences
L = [(0,), (1,)]
for n in (2, 3, 4, 5): L = extend(L, True)
J(len(L) == len(set(L)) == 154303 and all(tc(r) == r for r in L), f"{len(L)} closed systems on 5 elements, a->a counted, all closed and different")
J(all(unique(r, tc) != cond(r) for r in L), "theorem on all of them (first reader: 4 elements in this convention)")
M = [(0,)]
for n in (2, 3, 4, 5): M = closed_noloop_ext(M)
J(len(M) == len(set(M)) == 6942 and all(tc0(r) == r and unique(r, tc0) != cond(r) for r in M), f"theorem on all {len(M)} closed systems on 5 elements, a->a not counted")

# 3. the reason given in case (i): 'no c_i->c_(i+1) comes by the rule from two other sentences'
def onestep(S, p): return any(x == p[0] and w == p[1] and y == z for x, y in S - {p} for z, w in S - {p})
def close_set(S):
    n = 1 + max(x for p in S for x in p); q = [0] * n
    for a, b in S: q[a] |= 1 << b
    return tc(q)
def derivable(S, p):
    n = 1 + max(max(q) for q in S | {p}); r = [0] * n
    for a, b in S - {p}: r[a] |= 1 << b
    return bool(tc(r)[p[0]] >> p[1] & 1)
G = {(0, 1), (1, 2), (2, 3), (3, 0), (0, 3)}
J(close_set(G) == (15,) * 4 and not any(onestep(G, p) for p in G) and derivable(G, (0, 3)),
  "that reason alone is too weak: a->b,b->c,c->d,d->a,a->d generates a class of 4, no member comes from two others in one step, yet a->d is superfluous")
ok = True
for m in range(3, 13):
    for H in ({(i, (i + 1) % m) for i in range(m)}, {((i + 1) % m, i) for i in range(m)}):
        ok &= close_set(H) == ((1 << m) - 1,) * m
        ok &= all(sum(x == p[0] for x, y in H) == 1 and not derivable(H, p) for p in H)
J(ok, "repair: each c_i starts exactly one sentence of H, and no sentence of H is derivable from all the others (m = 3 to 12, both directions)")

# 4. the page's sentence
J(direct((3, 3), tc) == 1 and direct((2, 1), tc0) == 1, "a<->b alone: one independent axiom system in both conventions, so 'hinreichend' fails for n = 2")
r = tc([0b110, 0b001, 0])
J(direct(r, tc) == 2 and not any(r[a] >> b & 1 and r[b] >> c & 1 and r[c] >> a & 1 for a, b, c in I.permutations(range(3))),
  "closure of a<->b, a->c: two independent axiom systems, no cycle of three")
print(f"{no - bad} of {no} pass")
