"""Checks for u13 (R137 complete; R120: finite kernels only, the proof is by hand in answer.md)."""
from itertools import product, combinations
from math import isqrt


def report(k, ok, text):
    print(k, 'PASS' if ok else 'FAIL', text)


N = 2 ** 16 + 1
report('K01', N == 65537 and isqrt(N) == 256 and all(N % d for d in range(2, 257)),
       '2^16+1 = 65537 and no divisor in 2..256, so it is prime')
# Lucas certificate: N-1 = 2^16; 3^(N-1)=1 and 3^((N-1)/2) != 1 give order N-1
report('K02', pow(3, N - 1, N) == 1 and pow(3, (N - 1) // 2, N) == N - 1,
       '3 has order 65536 mod 65537 (second, independent proof of primality)')
report('K03', N > 60000, '65537 is a prime of the form 2^n+1 greater than 60000')


def powerset(s):
    s = list(s)
    return [frozenset(c) for r in range(len(s) + 1) for c in combinations(s, r)]


V = [frozenset()]
for i in range(4):
    V.append(frozenset(powerset(V[-1])))

ok = True
for a_ in range(4):          # ranks V_0..V_3; V_4 holds the results of one step
    Va = V[a_]
    V1 = frozenset(powerset(Va))                      # V_{a+1}
    for x in Va:
        for y in Va:
            ok &= frozenset([x, y]) in V1             # pair
    for a in V1:
        for c in Va:
            ok &= (a | {c}) in V1                     # adjunction, c of lower rank
        ok &= all(b in V1 for b in powerset(a))       # every subset (separation)
        ok &= frozenset().union(*a) in V1             # union
        ok &= all(b in V1 for b in powerset(a))
        ok &= frozenset(powerset(a)) <= V1            # so P(a) lies in V_{a+2}
report('K04', ok, 'rank bounds for pair, adjunction, subset, union, power set on V_0..V_3, all cases')

ok = True
for n in range(5):
    subs = powerset(range(n))
    for f in product(range(len(subs)), repeat=n):
        diag = frozenset(i for i in range(n) if i not in subs[f[i]])
        ok &= all(subs[f[i]] != diag for i in range(n))
report('K05', ok, 'Cantor: the diagonal set is missed by every map n -> P(n), n <= 4, all maps')

# Skolem hull and Tarski-Vaught on every binary relation on 3 things (illustration of the induction)
# formulas: ('E',i,j) ('=',i,j) ('~',f) ('&',f,g) ('ex',v,f)
def holds(f, env, dom, R):
    t = f[0]
    if t == 'E':
        return (env[f[1]], env[f[2]]) in R
    if t == '=':
        return env[f[1]] == env[f[2]]
    if t == '~':
        return not holds(f[1], env, dom, R)
    if t == '&':
        return holds(f[1], env, dom, R) and holds(f[2], env, dom, R)
    return any(holds(f[2], {**env, f[1]: b}, dom, R) for b in dom)


def free(f):
    t = f[0]
    if t in ('E', '='):
        return {f[1], f[2]}
    if t == '~':
        return free(f[1])
    if t == '&':
        return free(f[1]) | free(f[2])
    return free(f[2]) - {f[1]}


def subformulas(f):
    yield f
    for g in f[1:]:
        if isinstance(g, tuple):
            yield from subformulas(g)


sents = [('ex', 'y', ('=', 'y', 'y')),
         ('ex', 'x', ('~', ('ex', 'y', ('E', 'y', 'x')))),
         ('~', ('ex', 'x', ('~', ('ex', 'y', ('E', 'x', 'y'))))),
         ('ex', 'x', ('ex', 'y', ('&', ('E', 'x', 'y'), ('~', ('=', 'x', 'y')))))]
forms = [g for s in sents for g in subformulas(s)]
dom = (0, 1, 2)
pairs = list(product(dom, repeat=2))
ok, count = True, 0
for mask in range(2 ** 9):
    R = {p for i, p in enumerate(pairs) if mask >> i & 1}
    hull = set()
    while True:
        new = set(hull)
        for g in forms:
            if g[0] != 'ex':
                continue
            vs = sorted(free(g))
            for vals in product(sorted(hull), repeat=len(vs)):
                env = dict(zip(vs, vals))
                for b in dom:
                    if holds(g[2], {**env, g[1]: b}, dom, R):
                        new.add(b)
                        break
        if new == hull:
            break
        hull = new
    H = tuple(sorted(hull))
    for g in forms:
        vs = sorted(free(g))
        for vals in product(H, repeat=len(vs)):
            env = dict(zip(vs, vals))
            ok &= holds(g, env, H, R) == holds(g, env, dom, R)
            count += 1
report('K06', ok, 'witness hull is elementary for a subformula-closed set, all 512 relations on 3 things, %d cases' % count)
