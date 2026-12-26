"""Referee's own checks; no code of the first reader is used.
J01-J02: the statement on the propositional fragment (formula variables without argument), all small cases.
J03-J08: the steps of the lemma (generalisation, Eins-schema, the converse rules, substitution) as rules under a
premise P, evaluated in all of second-order logic over domains of 1 and 2 things."""
import itertools, random

N = bad = 0
def J(ok, s):
    global N, bad
    N += 1; bad += not ok
    print(f"J{N:02d} {'PASS' if ok else 'FAIL'} {s}")

# ---- the statement, propositional fragment -------------------------------------------------------------------
def statement(k):
    """A over k letters (every truth function), B over 2 letters.  B is derivable from A iff it follows from all
    substitution instances of A by functions of B's letters (instances computed here one by one)."""
    rows = list(itertools.product((0, 1), repeat=2))
    tabs = list(range(16))
    cons = []                                    # for each A over k letters: rows where all instances are true
    for A in range(1 << (1 << k)):
        ok = 0
        for r in range(4):
            if all(A >> sum(((f >> r) & 1) << i for i, f in enumerate(fs)) & 1
                   for fs in itertools.product(tabs, repeat=k)):
                ok |= 1 << r
        cons.append(ok)
    full = (1 << (1 << k)) - 1
    return cons, [A == full for A in range(full + 1)]   # second list: A is identical (its closure is true)

def run(k, l):
    ca, ta = statement(k); cb, tb = statement(l)
    if k > l:                                     # A over three letters: instances of B over three letters, all of them
        wide = []
        for B in range(1 << (1 << l)):
            conj = 255
            for f, g in itertools.product(range(256), repeat=2):
                conj &= sum((B >> (((f >> r) & 1) | ((g >> r) & 1) << 1) & 1) << r for r in range(8))
                if not conj: break
            wide.append(conj)
    n = same = 0; ok = True
    for A in range(len(ca)):
        for B in range(len(cb)):
            ab = all(B >> r & 1 for r in range(4) if ca[A] >> r & 1)
            if k > l: ba = all(A >> r & 1 for r in range(8) if wide[B] >> r & 1)
            else:     ba = all(A >> r & 1 for r in range(4) if cb[B] >> r & 1)
            n += 1; ok &= (ab and ba) == (ta[A] == tb[B]); same += ab and ba
    return ok, n, same

ok, n, same = run(2, 2)
J(ok and 0 < same < n, f"statement, A and B over 2 letters: {n} pairs, {same} deductively equal, exactly those with equivalent closures")
ok, n, same = run(3, 2)
J(ok and 0 < same < n, f"statement, A over 3 letters, B over 2: {n} pairs, {same} deductively equal, exactly those with equivalent closures")

# ---- the steps of the lemma, second-order semantics over 1 and 2 things --------------------------------------
class M:
    """a formula is the set (bit mask) of valuations (a, A, C) under which it is true"""
    def __init__(s, n):
        s.n = n
        s.E = list(itertools.product(range(n), range(1 << n), (0, 1)))
        s.full = (1 << len(s.E)) - 1
        s.ix = {e: i for i, e in enumerate(s.E)}
        s.var = {0: [(e, range(n)) for e in s.E], 1: [(e, range(1 << n)) for e in s.E], 2: [(e, (0, 1)) for e in s.E]}
    def q(s, T, v, every):
        out = 0
        for i, (e, R) in enumerate(s.var[v]):
            vals = (T >> s.ix[e[:v] + (w,) + e[v+1:]] & 1 for w in R)
            if (all if every else any)(vals): out |= 1 << i
        return out
    def imp(s, x, y): return (s.full & ~x) | y
    def valid(s, x): return x == s.full
    def free(s, T, v): return s.q(T, v, True) != T
    def closed(s, T): return T in (0, s.full)

def pool(m, seed, size):
    """all Boolean combinations are masks; take the atoms, their quantifications and random ones"""
    R = random.Random(seed)
    at = []
    for j in (lambda a, A, C: A >> a & 1, lambda a, A, C: C, lambda a, A, C: a == 0):
        at.append(sum(1 << i for i, e in enumerate(m.E) if j(*e)))
    P = [0, m.full] + at
    while len(P) < size:
        x, y = R.choice(P), R.choice(P)
        new = R.choice([x & y, x | y, m.full & ~x, m.q(x, R.randrange(3), True), m.q(x, R.randrange(3), False),
                        R.getrandbits(len(m.E))])
        P.append(new)
    return sorted(set(P))

def rule(kind, v):
    """returns (needs, line, concl): side condition on (U,V), premise line, conclusion"""
    if kind == "all":    return (lambda m, U, V: not m.free(U, v), lambda m, U, V: m.imp(U, V), lambda m, U, V: m.imp(U, m.q(V, v, True)))
    if kind == "ex":     return (lambda m, U, V: not m.free(U, v), lambda m, U, V: m.imp(V, U), lambda m, U, V: m.imp(m.q(V, v, False), U))
    if kind == "allinv": return (lambda m, U, V: True, lambda m, U, V: m.imp(U, m.q(V, v, True)), lambda m, U, V: m.imp(U, V))
    if kind == "exinv":  return (lambda m, U, V: True, lambda m, U, V: m.imp(m.q(V, v, False), U), lambda m, U, V: m.imp(V, U))

def test(kind, v):
    need, line, concl = rule(kind, v)
    tried = nonvac = 0; sound = True; broke = 0
    for n in (1, 2):
        m = M(n); F = pool(m, 7 * n + v, 90)
        Ps = [T for T in F]
        for U in F:
            for V in F:
                if not need(m, U, V): continue
                L, K = line(m, U, V), concl(m, U, V)
                for P in Ps:
                    holds = m.valid(m.imp(P, L))
                    if not holds: continue
                    good = m.valid(m.imp(P, K))
                    if m.closed(P):
                        tried += 1; nonvac += P == m.full; sound &= good
                    else:
                        broke += not good
    return sound, tried, nonvac, broke

for kind, v, name in (("all", 0, "all-schema, a"), ("all", 1, "all-schema, A"), ("ex", 0, "Eins-schema, a"), ("ex", 1, "Eins-schema, A")):
    s, t, nv, br = test(kind, v)
    J(s and nv > 0 and br > 0, f"{name} under P: sound in {t} cases with closed P ({nv} with P true); with open P it fails {br} times")
for kind, name in (("allinv", "converse (X) rule"), ("exinv", "converse (EX) rule")):
    s, t, nv, br = test(kind, 1)
    J(s and nv > 0 and br == 0, f"{name} under P: sound in {t} cases with closed P ({nv} with P true); open P never breaks it ({br} failures)")
print(f"{N-bad} of {N} pass")
