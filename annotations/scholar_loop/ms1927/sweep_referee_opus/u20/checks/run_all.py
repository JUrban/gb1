"""Referee's own checks for item 20; shares no code with proof/checks."""
from itertools import product, combinations
import random

R = []
def J(ok, text):
    R.append(bool(ok))
    print("J%02d %s %s" % (len(R), "PASS" if ok else "FAIL", text))

# --- structures (size, succ) in which induction holds: all reached from 0 ---
def generated(n):
    for s in product(range(n), repeat=n):
        seen, x = set(), 0
        while x not in seen:
            seen.add(x); x = s[x]
        if len(seen) == n:
            yield s

# J01/J02 uniqueness, for ALL c and b at once: two solutions f != g for some b, c exist
# iff f0 = g0 and never f(n)=g(n) with f(n') != g(n').
def two_solutions(n, s):
    for f in product(range(n), repeat=n):
        for g in product(range(n), repeat=n):
            if f != g and f[0] == g[0] and all(f[s[x]] == g[s[x]] for x in range(n) if f[x] == g[x]):
                return True
    return False
st = [(n, s) for n in (1, 2, 3, 4) for s in generated(n)]
J(st and not any(two_solutions(n, s) for n, s in st),
  "uniqueness: no two solutions for any a, b in the %d structures of size 1-4 with induction" % len(st))
J(two_solutions(2, (0, 1)), "control: without induction (second element unreached) two solutions exist")

# J03 existence needs more than induction and equality: a cycle has no solution
sols = [f for f in product((0, 1), repeat=2) if f[0] == 0 and all(f[(1, 1)[n]] == 1 - f[n] for n in (0, 1))]
J(sols == [], "existence fails on the cycle 0->1->1 (b(u,n)=1-u): step 3 really uses the intended numbers")

# --- small propositional prover on equations written as strings ---
def ev(F, v):
    if isinstance(F, str): return v[F]
    if F[0] == 'n': return not ev(F[1], v)
    if F[0] == 'i': return (not ev(F[1], v)) or ev(F[2], v)
def ats(F, S):
    if isinstance(F, str): S.add(F)
    else:
        for G in F[1:]: ats(G, S)
def entails(prem, goal):
    S = set()
    for F in prem + [goal]: ats(F, S)
    S = sorted(S)
    assert len(S) <= 18
    for bits in product((False, True), repeat=len(S)):
        v = dict(zip(S, bits))
        if not ev(goal, v) and all(ev(p, v) for p in prem): return False
    return True
eq = lambda s, t: s + '=' + t
def leib(s, t, A): return ('i', eq(s, t), ('i', A(s), A(t)))

# J04 the step of the induction from the recursion equations and the equality axiom ALONE (no a=a)
def step(par, drop=False):
    f, g, f1, g1 = 'f(%sn)' % par, 'g(%sn)' % par, "f(%sn')" % par, "g(%sn')" % par
    bf, bg = 'b(%s,n%s)' % (f, par), 'b(%s,n%s)' % (g, par)
    pr = [eq(f1, bf), eq(g1, bg)] if not drop else [eq(f1, bf)]
    ax = [leib(f, g, lambda w: eq(f1, 'b(%s,n%s)' % (w, par))),   # f1 = b(g,n)
          leib(g1, bg, lambda w: eq(w, bg)),                      # b(g,n) = b(g,n)
          leib(g1, bg, lambda w: ('n', eq(w, g1))),               # bg=g1 -> g1=g1
          leib(g1, bg, lambda w: ('n', eq(w, w))),                # g1 = g1
          leib(g1, bg, lambda w: eq(w, g1)),                      # b(g,n) = g1
          leib(bg, g1, lambda w: eq(f1, w))]                      # f1 = g1
    return entails(pr + ax, ('i', eq(f, g), eq(f1, g1)))
J(step(''), "uniqueness step f(n)=g(n) -> f(n')=g(n') from the equations and the equality axiom alone (a=a not needed)")
J(step('p,') and step('p,q,'), "the same with one and with two parameters")
J(not step('', True), "control: without the equation for g(n') the same instances do not give it")
# J07 base
base = [eq('f0', 'a'), eq('g0', 'a'), leib('g0', 'a', lambda w: eq(w, 'a')),
        leib('g0', 'a', lambda w: ('n', eq(w, w))), leib('g0', 'a', lambda w: eq(w, 'g0')),
        leib('a', 'g0', lambda w: eq('f0', w))]
J(entails(base, eq('f0', 'g0')), "base f0=g0 from f0=a, g0=a and the equality axiom")

# J08 numerals: unfold y(k) into t_k, evaluate, compare with an independent loop; result a number
rnd = random.Random(1927)
def unfold(k): return ('a',) if k == 0 else ('b', unfold(k - 1), k - 1)
def value(t, a, b): return a if t[0] == 'a' else b[value(t[1], a, b), t[2]]
ok, cnt = True, 0
for _ in range(200):
    a = rnd.randrange(7); b = {(u, n): rnd.randrange(7) for u in range(7) for n in range(40)}
    y = a
    for k in range(41):
        ok &= value(unfold(k), a, b) == y; cnt += 1
        if k < 40: y = b[y, k]
J(ok, "t_k, with a a number and b number-valued, evaluates to the number the recursion gives (%d cases, k<=40)" % cnt)

# J09 step 2's transfer and the uniqueness of the value
y1, bk = "y(k')", lambda w: 'b(%s,k)' % w
J(entails([eq('y(k)', 't'), eq(y1, bk('y(k)')), leib('y(k)', 't', lambda w: eq(y1, bk(w)))], eq(y1, bk('t')))
  and entails([eq('y(k)', 't'), eq('y(k)', 's'), leib('y(k)', 't', lambda w: eq(w, 's'))], eq('t', 's')),
  "one equality instance gives y(k')=b(t,k); one gives t=s for any second value s")

# J10 existence and uniqueness on 0..m, all tables, by extension one value at a time
def ext(V, m):
    tot = 0
    for c in range(V):
        for tab in product(range(V), repeat=V * m):
            n_sol = sum(1 for q in product(range(V), repeat=m + 1)
                        if q[0] == c and all(q[n + 1] == tab[q[n] * m + n] for n in range(m)))
            if n_sol != 1: return 0
            tot += 1
    return tot
J(ext(2, 5) == 2 * 2 ** 10 and ext(4, 1) == 4 * 4 ** 4, "exactly one solution on 0..5 (2 values) and on 0..1 (4 values), all tables")

# J11 R196: delta(a')=a and induction give x=0 or x=(dx)', all structures of size 1-4
ok, cnt = True, 0
for n, s in st:
    for d in product(range(n), repeat=n):
        if all(d[s[x]] == x for x in range(n)):
            cnt += 1; ok &= all(x == 0 or x == s[d[x]] for x in range(n))
J(ok and cnt, "R196: x=0 or x=(dx)' in all %d structures of size 1-4 with d(a')=a and induction" % cnt)

# J12-J14 R198: search in the space Z={0,1,2}, one non-number 3
Zn = (0, 1, 2)
def reached(s):
    r, x = set(), 0
    while x not in r: r.add(x); x = s[x]
    return r
def search(struck):
    """struck: page 115 (equality within identity, reflexive on Z); else page 82 with a=a."""
    off = [(3, 0), (3, 1), (3, 2), (0, 3), (1, 3), (2, 3)]
    Es = ([{(0, 0), (1, 1), (2, 2)} | x for x in (set(), {(3, 3)})] if struck else
          [{(i, i) for i in range(4)} | set(c) for r in range(7) for c in combinations(off, r)])
    models = lost = lostd = 0; first = None
    for s in product(Zn, repeat=3):
        if not set(Zn) <= reached(s) : continue   # induction for all predicates, conclusion for Z
        for d in product(range(4), repeat=3):
            for E in Es:
                if any((s[a], 0) in E or (d[s[a]], a) not in E for a in Zn): continue
                models += 1
                bad = [(a, b) for a in Zn for b in Zn if (s[a], s[b]) in E and (a, b) not in E]
                if bad:
                    lost += 1; lostd += all(d[a] in Zn for a in Zn); first = first or (s, d, sorted(E - {(i, i) for i in range(4)}))
    return models, lost, lostd, first
m82, l82, ld, first = search(False)
J(l82 > 0, "R198 page 82: %d of %d models with one non-number lose a'=b' -> a=b for numbers, e.g. s,d,extra = %s" % (l82, m82, first))
J(l82 > 0 and ld == 0, "R198: none of these %d has d(Z) within Z, as the added axiom Za -> Zd(a) demands" % l82)
# page 115, derivation from instances written out by me
da, db = "d(a')", "d(b')"
P = ['Za', 'Zb', ('i', 'Za', eq(da, 'a')), ('i', 'Zb', eq(db, 'b')), ('i', 'Z' + da, eq(da, da)),
     leib(da, 'a', lambda w: ('n', 'Z' + w)), leib("a'", "b'", lambda w: eq(da, 'd(%s)' % w)),
     leib(da, 'a', lambda w: eq(w, db)), leib(db, 'b', lambda w: eq('a', w))]
G = ('i', eq("a'", "b'"), eq('a', 'b'))
J(entails(P, G) and not entails([p for i, p in enumerate(P) if i != 5], G),
  "R198 page 115: injectivity for numbers derived; the instance with not-Z is needed among these lines")
print("passed %d of %d" % (sum(R), len(R)))
