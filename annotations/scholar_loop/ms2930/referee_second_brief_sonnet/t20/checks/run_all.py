"""Referee's own checks, independent of the proof's code.  Formulas are replaced by their truth functions, and
derivability by saturation of a set of truth functions under the rules (a finite model of the calculus)."""
import itertools
import numpy as np

n = bad = 0
def J(ok, s):
    global n, bad
    n += 1; bad += not ok; print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {s}")

# ---- A: propositional variables p, q, which may be bound.  A formula = 4-bit truth table, bit i = value at (p,q) = (i&1, i>>1)
T = 15
val = lambda f, p, q: (f >> (p | q << 1)) & 1
mk = lambda g: sum(g(i & 1, i >> 1) << i for i in range(4))
imp = lambda a, b: (T & ~a) | b
allv = lambda f, v: mk(lambda p, q: (val(f, 0, q) & val(f, 1, q)) if v == 0 else (val(f, p, 0) & val(f, p, 1)))
exv = lambda f, v: mk(lambda p, q: (val(f, 0, q) | val(f, 1, q)) if v == 0 else (val(f, p, 0) | val(f, p, 1)))
indep = lambda f, v: allv(f, v) == f
def sub(f, g, h): return mk(lambda p, q: val(f, val(g, p, q), val(h, p, q)))

def closure(prem, rules):
    S = {T} | set(prem)
    while True:
        new = set()
        if "sub" in rules: new |= {sub(f, g, h) for f in S for g in range(16) for h in range(16)}
        new |= {b for a in S for b in range(16) if imp(a, b) in S}
        for U in range(16):
            for V in range(16):
                for v in (0, 1):
                    if indep(U, v) and imp(U, V) in S: new.add(imp(U, allv(V, v)))          # all-schema
                    if indep(U, v) and imp(V, U) in S: new.add(imp(exv(V, v), U))           # ex-schema
                    if imp(U, allv(V, v)) in S: new.add(imp(U, V))                          # converse rules
                    if imp(exv(V, v), U) in S: new.add(imp(V, U))
        if new <= S: return S
        S |= new

cl = lambda f: allv(allv(f, 0), 1)
C = [closure([f], {"sub"}) for f in range(16)]
iff = lambda a, b: T & ~(a ^ b)
J(all((b in C[a] and a in C[b]) == (iff(cl(a), cl(b)) == T) for a in range(16) for b in range(16)),
  "statement, propositional: all 256 pairs; deductively equal (saturation) exactly when the closures are equivalent")
J(all((b in C[a]) == (imp(cl(a), cl(b)) == T) for a in range(16) for b in range(16)),
  "the same one direction at a time: B derivable from A exactly when cl A -> cl B holds")
J(all(all(imp(P, g) == T for g in closure([P], {"sub"})) for P in (0, T)),
  "lemma, propositional, both closed premises: every derivable G gives P -> G, all rules of pages 063 and 114")
bads = [a for a in range(16) if any(imp(a, g) != T for g in C[a])]
J(len(bads) > 0, f"control: with open premises the lemma fails for {len(bads)} of the 16 premises")

# ---- B: a one-place formula variable A and an individual variable a over 2 things.  point = (A as 2-bit set, a)
pts = [(A, a) for A in range(4) for a in range(2)]
ix = {p: i for i, p in enumerate(pts)}
bits = ((np.arange(256)[:, None] >> np.arange(8)) & 1).astype(np.uint8)          # formula x point
# substitution for A(.) by any formula H(p; A, a): each point (A,a) goes to (B,a), B arbitrary
perm = np.array([[ix[(B[i], pts[i][1])] for i in range(8)] for B in itertools.product(range(4), repeat=8)])
w = 1 << np.arange(8)
img = [np.unique(bits[f][perm] @ w) for f in range(256)]
F = 255
I = lambda a, b: (F & ~a) | b
def alla(f): return sum((((f >> ix[(A, 0)]) & (f >> ix[(A, 1)]) & 1)) * (1 << ix[(A, x)]) for A in range(4) for x in range(2))
allA = lambda f: F if f == F else 0
def clos(prem):
    S = np.zeros(256, bool); S[F] = True; S[prem] = True
    all_ = np.array([alla(f) for f in range(256)])
    U = np.array([u for u in range(256) if alla(u) == u])            # antecedents without a
    V = np.arange(256)
    while True:
        old = S.sum()
        for f in np.flatnonzero(S): S[img[f]] = True
        a = np.flatnonzero(S)
        S[V[S[I(a[:, None], V[None, :])].any(axis=0)]] = True         # Schlussschema
        u = U[:, None]
        h = S[I(u, V[None, :])]
        S[I(u, all_[None, :])[h]] = True                              # all-schema for a
        if S.sum() == old: return S
C2 = np.array([clos(f) for f in range(256)])
closed = np.array([f == F for f in range(256)])                       # truth of (X)(x) f
J(all(C2[a, b] == ((not closed[a]) or closed[b]) for a in range(256) for b in range(256)),
  "statement, one-place A and a over 2 things: all 65536 pairs; B derivable from A exactly when cl A -> cl B holds")
J(all(all(I(P, g) == F for g in np.flatnonzero(clos(P))) for P in (0, F)),
  "lemma over 2 things, both closed premises: every derivable G gives P -> G")
Aa = sum(((A >> a) & 1) << ix[(A, a)] for A, a in pts)
J(bool(C2[Aa, alla(Aa)]) and I(Aa, alla(Aa)) != F, "control: A(a) gives (x)A(x), and A(a) -> (x)A(x) is not valid")

# ---- C: the induction's quantifier cases, exhaustively, with the premise in place (3 things, V any table of a, z)
ok = True; N = 3
rows = list(itertools.product((0, 1), repeat=N))
for P in (0, 1):                      # closed premise: independent of the eigenvariable
    for Us in itertools.product((0, 1), repeat=2):            # U independent of a, depends on z
        for Vt in itertools.product(rows, repeat=2):
            valid = lambda g: all(g(a, z) for a in range(N) for z in range(2))
            h5 = valid(lambda a, z: not P or (not Us[z]) or Vt[z][a])
            c5 = valid(lambda a, z: not P or (not Us[z]) or all(Vt[z]))
            h6 = valid(lambda a, z: not P or (not Vt[z][a]) or Us[z])
            c6 = valid(lambda a, z: not P or (not any(Vt[z])) or Us[z])
            ok &= (not h5 or c5) and (not h6 or c6)
J(ok, "cases 5 and 6 with a closed premise: all choices of P, U, V over 3 things preserve validity")

print(f"{n-bad} of {n} pass")
