"""Referee's own checks (item 12, unit n09).  Sets are Python frozensets; none of the first reader's code is used."""
from itertools import combinations, product, permutations

res = []


def report(ok, text):
    res.append(bool(ok))
    print("J%02d %s %s" % (len(res), "PASS" if ok else "FAIL", text))


def powerset(s):
    s = sorted(s, key=repr)
    return [frozenset(c) for k in range(len(s) + 1) for c in combinations(s, k)]


def choices(m):
    bs = [b for b in powerset(m) if b]
    for c in product(*[sorted(b) for b in bs]):
        yield dict(zip(bs, c))


def cut(f, A):
    return A - {f[A]} if A else A


# --- R110, side remark -------------------------------------------------------
n = [frozenset()]
for _ in range(9):
    n.append(n[-1] | {n[-1]})
report(all((n[i] in n[j]) == (i < j) for i in range(10) for j in range(10)),
       "R110: n_i is a member of n_j exactly when i<j, i,j<10 (so all different, none in itself)")

# --- R112 step 1: representatives found by filtering ALL subsets of the union
ok, seen = True, []
for k in range(4):
    m = frozenset(range(k))
    fam = [frozenset(frozenset([frozenset([b]), frozenset([b, x])]) for x in b) for b in powerset(m) if b]
    union = frozenset().union(*fam)
    reps = [R for R in powerset(union) if all(len(R & s) == 1 for s in fam)]
    fs = set()
    for R in reps:
        f = []
        for b in powerset(m):
            if b:
                xs = [x for x in b if frozenset([frozenset([b]), frozenset([b, x])]) in R]
                ok &= len(xs) == 1
                f.append(xs[0])
        fs.add(tuple(f))
    seen.append((len(reps), len(fs)))
    ok &= fs == set(tuple(g.values()) for g in choices(m))
report(ok, "R112 step 1: representative sets of the pair family = choice functions, 0..3 things %s" % seen)

# --- R112 step 3: the crucial case from its cited premises only --------------
P4 = powerset(range(4))
bad = used = 0
for A in P4:
    for a in A:
        A1 = A - {a}
        for C in P4:
            if C < A and (A1 <= C or C <= A1):
                used += 1
                bad += not C <= A1
report(bad == 0 and used, "R112 step 3: C properly in A, A' = A minus one thing, A' comparable with C => C in A' (%d cases)" % used)
# without the comparability premise the case must fail: the premise is needed
report(any(C < A and not C <= A - {a} for A in P4 for a in A for C in P4),
       "R112 step 3: without 'A' comparable with C' that case fails, so the premise named there is needed")


def closed(F, f, m):
    if m not in F or any(cut(f, A) not in F for A in F):
        return False
    return all(A & B in F for A in F for B in F)


# --- R112 steps 2-4 for every closed family (3 things), K = intersection ------
okK = okC = okE = True
nfam = nchain = 0
m = frozenset(range(3))
P3 = powerset(m)
for f in choices(m):
    fams = [F for F in (set(c) | {m} for c in powerset([p for p in P3 if p != m])) if closed(F, f, m)]
    nfam += len(fams)
    K = set.intersection(*fams)
    okK &= closed(K, f, m) and all(A <= B or B <= A for A in K for B in K)
    for F in fams:
        if any(not (A <= B or B <= A) for A in F for B in F):
            continue
        nchain += 1
        okC &= all(A <= cut(f, C) or C <= A for A in F for C in F)
        for B in P3:
            if B:
                hull = lambda X: frozenset.intersection(*[A for A in F if X <= A])
                e = f[hull(B)]
                okE &= e in B and hull(frozenset([e])) == hull(B)
report(okK, "R112 steps 2,3: K (intersection of all closed families) is closed and a chain, 3 things (%d closed families)" % nfam)
report(okC and okE, "R112 step 4: H-property, e in B, R(e)=C(B) in every closed chain, minimal or not, 3 things (%d chains)" % nchain)

# --- R112, the statement: the order from the definition of step 4 ------------
ok, cnt = True, 0
for k in range(5):
    m = frozenset(range(k))
    for f in choices(m):
        cnt += 1
        K, A = [m], m
        while A:                     # finite case: K is m, m', m'', ..., null set
            A = cut(f, A)
            K.append(A)
        R = {x: min((A for A in K if x in A), key=len) for x in m}
        le = lambda x, y: y in R[x]
        rows = [p for p in permutations(sorted(m)) if all(le(p[i], p[j]) == (i <= j) for i in range(k) for j in range(k))]
        ok &= len(rows) == 1
report(ok, "R112: the relation of step 4 is a linear order in exactly one arrangement, %d choice functions on 0..4 things" % cnt)

# --- R112, one infinite set: m = numbers, f(A) = least even member, else least odd one.
# (i,j) = {2p: p>=i} u {2p+1: p>=j}; INF = none left.  K should be (i,0), (INF,j), (INF,INF).
INF = float("inf")
N = 40
fst = lambda A: 2 * A[0] if A[0] < INF else 2 * A[1] + 1
dash = lambda A: A if A == (INF, INF) else ((A[0] + 1, A[1]) if A[0] < INF else (INF, A[1] + 1))
inK = lambda A: A[1] == 0 or A[0] == INF
sub = lambda A, B: A[0] >= B[0] and A[1] >= B[1]
Ks = [(i, 0) for i in range(N)] + [(INF, j) for j in range(N)] + [(INF, INF)]
ok = all(inK(dash(A)) for A in Ks) and all(sub(A, B) or sub(B, A) for A in Ks for B in Ks)
ok &= all(inK((max(A[0], B[0]), max(A[1], B[1]))) for A in Ks for B in Ks)
ok &= inK((INF, 0)) and inK((INF, INF))      # limits of the two infinite descending rows
ok &= all(sub(A, dash(C)) or sub(C, A) for A in Ks for C in Ks)
hull1 = lambda x: (x // 2, 0) if x % 2 == 0 else (INF, x // 2)
has = lambda A, y: y // 2 >= A[y % 2]
ok &= all(fst(hull1(x)) == x for x in range(2 * N))
ok &= all(has(hull1(x), y) == ((x % 2, x) <= (y % 2, y)) for x in range(2 * N) for y in range(2 * N))
report(ok, "R112 on an infinite set: evens before odds comes out, a limit stage included (window of %d numbers)" % (2 * N))

# --- R125 --------------------------------------------------------------------
W = ["".join(w) for k in range(1, 4) for w in product("xy", repeat=k)]
add = lambda a, b: a + b
every = lambda a, b: "".join(a for _ in b)                      # a for every sign of b (first reader)
ones = lambda a, b: "".join(a if s == "x" else s for s in b)    # a for every 1 of b (the page's wording, 1 = x)


def base(mul):
    r = all(add(a, b + "x") == add(a, b) + "x" and mul(a, b + "x") == add(mul(a, b), a) and mul(a, "x") == a for a in W for b in W)
    return r and all(add(a, add(b, c)) == add(add(a, b), c) and mul(a, add(b, c)) == add(mul(a, b), mul(a, c))
                     and mul(a, mul(b, c)) == mul(mul(a, b), c) for a in W for b in W for c in W)


def failures(mul):
    s = next(((a, b) for a in W for b in W if add(a, b) != add(b, a)), None)
    p = next(((a, b) for a in W for b in W if mul(a, b) != mul(b, a)), None)
    d = next(((a, b, c) for a in W for b in W for c in W if mul(add(a, b), c) != add(mul(a, c), mul(b, c))), None)
    return s, p, d


for name, mul in (("every sign replaced", every), ("only every 1 replaced", ones)):
    fl = failures(mul)
    report(base(mul) and all(fl), "R125, %s: recursion equations and laws of r12, r15, r17 hold, the three laws fail at %s" % (name, fl))
report(ones("x", "y") == ones("y", "x") and ones("y", "xx") != ones("xx", "y"),
       "R125: with only every 1 replaced the pair 1,y no longer refutes ab=ba, the pair y,11 does")
suc = [w + "x" for w in W]
report(len(set(suc)) == len(W) and "x" not in suc, "R125: successor one-to-one and never 1, %d words" % len(W))
Z = ["1" * k for k in range(1, 10)]
m1 = lambda a, b: b.replace("1", a)
report(all(a + b == b + a and m1(a, b) == m1(b, a) and all(m1(a + b, c) == m1(a, c) + m1(b, c) for c in Z) for a in Z for b in Z),
       "R125: for numerals 1..9 both sides of the three laws come out the same")
print("%d/%d pass" % (sum(res), len(res)))
