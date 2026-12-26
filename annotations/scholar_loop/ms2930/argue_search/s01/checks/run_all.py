"""Checks for Loewenheim's theorem, pages 98-100.  Finite instances only; the general reasons are in answer.md."""
import itertools, random
from fractions import Fraction as Q

random.seed(98)
def report(k, ok, text): print(f"{k} {'PASS' if ok else 'FAIL'} {text}")
def key(t): return (max(t),) + t
def triples(n): return sorted(itertools.product(range(1, n + 1), repeat=3), key=key)

# K01 the order of 98 r19-r21, and the stages of 99 r12-r18
ok = all(set(triples(8)[:n ** 3]) == set(triples(n)) for n in range(1, 9))
t = triples(8)
ok &= t.index((1, 3, 1)) < t.index((1, 1, 4)) and t.index((1, 2, 3)) < t.index((1, 3, 1))
ok &= t[1] == (1, 1, 2) and t[t.index((3, 3, 3)) + 1] == (1, 1, 4)
report("K01", ok, "order of triples: those up to n are the first n^3 (n<=8); both examples; 112 follows 111, 114 follows 333")

# random quantifier-free matrices over F(3 places), G(2 places), H(1 place), as functions of (x,y,z,u,v)
def matrix(depth=3):
    if depth == 0:
        p, n = random.choice([("F", 3), ("G", 2), ("H", 1)])
        return (p, tuple(random.randrange(5) for _ in range(n)))
    c = random.choice("&|~")
    return (c, matrix(depth - 1)) if c == "~" else (c, matrix(depth - 1), matrix(depth - 1))
def ev(m, S, a):
    if m[0] == "~": return not ev(m[1], S, a)
    if m[0] == "&": return ev(m[1], S, a) and ev(m[2], S, a)
    if m[0] == "|": return ev(m[1], S, a) or ev(m[2], S, a)
    return S[m[0]][tuple(a[i] for i in m[1])]
def structure(D):
    return {p: {t: random.random() < .5 for t in itertools.product(D, repeat=n)} for p, n in (("F", 3), ("G", 2), ("H", 1))}
def sat(m, S, D):
    return all(any(ev(m, S, t + p) for p in itertools.product(D, repeat=2)) for t in itertools.product(D, repeat=3))

# K02 a set closed under the correlation is a model by itself (99 r05-r07, r16-r17, r21 with erfuellbar)
n_closed = models = 0; ok = True
for _ in range(600):
    D = range(1, 5); m, S = matrix(), structure(D)
    if not sat(m, S, D): continue
    models += 1
    corr = {t: random.choice([p for p in itertools.product(D, repeat=2) if ev(m, S, t + p)])
            for t in itertools.product(D, repeat=3)}
    for r in (1, 2, 3):
        for C in itertools.combinations(D, r):
            if all(set(corr[t]) <= set(C) for t in itertools.product(C, repeat=3)):
                n_closed += 1
                T = {p: {t: v for t, v in S[p].items() if set(t) <= set(C)} for p in S}   # the part on C alone
                ok &= sat(m, T, C)
report("K02", ok and n_closed > 20, f"closed parts are models: {n_closed} closed parts of {models} random four-membered models")

# K03 'identisch' in 99 r21 would make the step false: H(x)&H(u) closed in {1..k}, not valid for k
ok = True
for k in range(1, 5):
    val = lambda H: all(any(H[x] and H[u] for u in range(k)) for x in range(k))
    ok &= val([True] * k) and not all(val(H) for H in itertools.product([True, False], repeat=k))
report("K03", ok, "99 r21 with 'identisch' fails, k=1..4: (x)(Eu)(H(x)&H(u)) is satisfiable for k things, not identical")

# K04 names after the triple 111 (99 r05-r11)
def names(u, v):
    name = {"o": 1}
    for w in (u, v): name.setdefault(w, len(name) + 1)
    return name[u], name[v]
got = {names(u, v) for u in "oab" for v in "oab"}
report("K04", got == {(1, 1), (1, 2), (2, 1), (2, 2), (2, 3)}, f"possible names of u111,v111: {sorted(got)}")

# K05 the example has no finite model (n<=4): x<u & v<y with < irreflexive and transitive
ok = True
for n in range(1, 5):
    prs = list(itertools.product(range(n), repeat=2))
    for bits in range(1 << len(prs)):
        R = {p for i, p in enumerate(prs) if bits >> i & 1}
        if any((x, x) in R for x in range(n)): continue
        if any(all((x, u) not in R for u in range(n)) for x in range(n)): continue
        if all((x, z) in R for (x, y) in R for (y2, z) in R if y == y2): ok = False
report("K05", ok, "the assumption of 98 r10-r13 is not empty: a formula true for the rationals has no model with 1..4 things")

# K06 the page's numbering run on that model (domain: rationals), and the carried-over function
def lt_matrix(x, y, z, u, v): return x < u and v < y and not x < x and (not (x < y and y < z) or x < z)
good = 0
for _ in range(20):
    corr = {}
    def pair(t):
        if t not in corr:
            u = t[0] + Q(random.randint(1, 4), random.randint(1, 3)); v = t[1] - Q(random.randint(1, 4), random.randint(1, 3))
            corr[t] = (u, v)
        return corr[t]
    thing, done, sizes, treated = {1: Q(0)}, 0, [1], 0      # treated: all triples of 1..treated have their pair
    num = {Q(0): 1}
    for stage in range(3):
        k = len(thing)
        if k > 30: break
        for t in triples(k)[done:]:
            for w in pair(tuple(thing[i] for i in t)):
                if w not in num: num[w] = len(num) + 1; thing[num[w]] = w
        done = k ** 3; treated = k; sizes.append(len(thing))
    ok1 = sorted(thing) == list(range(1, len(thing) + 1)) and len(set(thing.values())) == len(thing)
    ok1 &= all(a < b for a, b in zip(sizes, sizes[1:]))
    less1 = lambda i, j: thing[i] < thing[j]                                     # Psi_1 of 100 r04-r07
    for t in triples(min(treated, 12)):
        p, q = (num[w] for w in corr[tuple(thing[i] for i in t)])
        ok1 &= less1(t[0], p) and less1(q, t[1]) and not less1(t[0], t[0])
    good += ok1
report("K06", good == 20, f"numbering without gap or double name, growing at every stage, formula carried over: {good} of 20 runs")

# K07 Skolem's step, dual form, domain by domain: (x)(Eu)(v)B  <->  some A: (x)(u)(v)(Ew)[A(x,w) & (A(x,u)->B(x,u,v))]
def left(B, D): return all(any(all(B[x, u, v] for v in D) for u in D) for x in D)
def right(B, D):
    prs = list(itertools.product(D, repeat=2))
    for bits in itertools.product([0, 1], repeat=len(prs)):
        A = dict(zip(prs, bits))
        if all(any(A[x, w] and (not A[x, u] or B[x, u, v]) for w in D) for x in D for u in D for v in D): return True
    return False
ok = True; cnt = 0
for n in (1, 2):
    D = range(n); c = list(itertools.product(D, repeat=3))
    for bits in itertools.product([0, 1], repeat=len(c)):
        B = dict(zip(c, bits)); cnt += 1; ok &= left(B, D) == right(B, D)
c = list(itertools.product(range(3), repeat=3)); pos = 0
for _ in range(120):
    B = {t: random.random() < .8 for t in c}; l = left(B, range(3)); pos += l; ok &= l == right(B, range(3))
report("K07", ok and 0 < pos < 120, f"dual Skolem step keeps the domain: all {cnt} B for 1 and 2 things, 120 samples for 3 ({pos} true)")

# K08 satisfiable for k things => for more (94 r07-r09): the numbers above k behave like 1; so for all numbers
ok = True; cnt = 0
for _ in range(300):
    k = random.choice((1, 2)); D = range(1, k + 1); m, S = matrix(), structure(D)
    if not sat(m, S, D): continue
    cnt += 1; f = lambda i: i if i <= k else 1; E = range(1, k + 3)
    T = {p: {t: S[p][tuple(map(f, t))] for t in itertools.product(E, repeat=len(next(iter(S[p]))))} for p in S}
    ok &= sat(m, T, E)
report("K08", ok and cnt > 50, f"blow-up of k-membered models by copies of 1: {cnt} models")

# K09 the proof without choice, on prefixes (x)(Eu): partner of i is i+1; tables on 1..n+1 good if M(i,i+1) for i<=n
def good_tables(M, n):
    c = list(itertools.product(range(1, n + 2), repeat=2)); out = []
    for bits in itertools.product([0, 1], repeat=len(c)):
        R = dict(zip(c, bits))
        if all(M(R, i, i + 1) for i in range(1, n + 1)): out.append(R)
    return out
M1 = lambda R, x, u: R[x, u] and not R[x, x] and not R[u, x]          # satisfiable
M2 = lambda R, x, u: R[x, x] and not R[u, u]                          # not satisfiable
ok = True
for n in (1, 2):
    small = {tuple(sorted(R.items())) for R in good_tables(M1, n)}
    for R in good_tables(M1, n + 1):
        ok &= tuple(sorted((p, v) for p, v in R.items() if max(p) <= n + 1)) in small
ok &= all(good_tables(M1, n) for n in (1, 2, 3)) and bool(good_tables(M2, 1)) and not good_tables(M2, 2)
report("K09", ok, "tables of a stage restrict to tables of the one before; they never run out for a satisfiable example, do for another")
