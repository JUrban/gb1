"""Referee's own checks (independent of proof/checks). Finite instances only."""
import itertools

# formulas: ('eq',t,u) ('imp',p,q) ('and',p,q) ('all',v,p) ('ex',v,p); terms: ('0',) ('s',t) ('v',name)
Z = ('0',)


def S(t): return ('s', t)


def V(n): return ('v', n)


def val(t, env):
    if t[0] == '0': return 0
    if t[0] == 's': return val(t[1], env) + 1
    return env[t[1]]


def ev(f, env, L):
    """truth value after (all)/(ex) are replaced by conjunction/disjunction over the list L"""
    k = f[0]
    if k == 'eq': return val(f[1], env) == val(f[2], env)
    if k == 'imp': return (not ev(f[1], env, L)) or ev(f[2], env, L)
    if k == 'and': return ev(f[1], env, L) and ev(f[2], env, L)
    q = all if k == 'all' else any
    return q(ev(f[2], {**env, f[1]: n}, L) for n in L)


def out(name, ok, text):
    print(name, "PASS" if ok else "FAIL", text)


X0 = ('all', 'x', ('eq', V('x'), Z))
Y0 = ('all', 'y', ('eq', S(V('y')), Z))
E = ('eq', Z, Z)
L1 = ('imp', X0, ('eq', S(V('a')), Z))
L2 = ('imp', X0, Y0)
L3 = ('imp', Y0, ('eq', S(Z), Z))
L4 = ('imp', E, ('imp', L2, ('imp', L3, E)))


def j01():
    # L1 is (x)Kx -> Kb with Kx: x=0, b:=a'; L2 follows from L1 by the rule of all; L4 is A->(B->(C->A))
    axiom1 = L1 == ('imp', X0, ('eq', S(V('a')), Z))
    taut = all((not A) or ((not B) or ((not C) or A)) for A, B, C in itertools.product([0, 1], repeat=3))
    detach = L4[1] == E and L4[2][1] == L2 and L4[2][2][1] == L3 and L4[2][2][2] == E
    end_terms = {0}  # the only instance of a quantifier axiom below the rule of all is L3, with term 0
    end_ok = all(ev(f, {}, end_terms) for f in (E, L3, L4))
    return axiom1 and taut and detach and end_ok and not ev(L1, {'a': 0}, end_terms)


def j02():
    # 0=0 -> (Ey)(y=a') gives by the rule of all 0=0 -> (x)(Ey)(y=x'); every non-empty list below 9 has a false member formula
    for r in range(1, 10):
        for L in itertools.combinations(range(9), r):
            if all(ev(('imp', E, ('ex', 'y', ('eq', V('y'), S(V('a'))))), {'a': z}, L) for z in L):
                return False
    return True


def j03():
    # a parameter bound inside the formula: the description must be unfolded under the quantifier.
    # D = {0,1,2}; k: D->D is the described function; (x)C(k(x),x) = (x)(Ea)(a=k(x) & C(a,x)) always,
    # but (Ea)(x)(a=k(x) & C(a,x)) (one quantifier put around the whole formula) is not equivalent.
    D = range(3); inner = True; outer_differs = False
    for k in itertools.product(D, repeat=3):
        for bits in range(512):
            C = lambda a, x: bits >> (3 * a + x) & 1
            true = all(C(k[x], x) for x in D)
            inner &= true == all(any(a == k[x] and C(a, x) for a in D) for x in D)
            outer_differs |= true != any(all(a == k[x] and C(a, x) for x in D) for a in D)
    return inner and outer_differs


def j04():
    # kappa as least member or 0: the four least-number axioms of pages 98-99 and equal choice, all sets below 8
    D = range(8)
    ext = [frozenset(i for i in D if m >> i & 1) for m in range(256)]
    for A in ext:
        ks = [a for a in D if (not A or (a in A and all(c not in A for c in range(a)))) and (A or a == 0)]
        if len(ks) != 1: return False
        k = ks[0]
        if any(not (k in A and k <= b) for b in A): return False
        if k != 0 and k not in A: return False
    return True


def j05():
    # digit interpretation: separation, union, power set, a+(x), choice, with the full range of members, below 2^8
    el = lambda x, y: y >> x & 1
    for a in range(256):
        m = [x for x in range(8) if el(x, a)]
        U = 0
        for y in m: U |= y
        if any(el(z, U) != any(el(z, y) for y in m) for z in range(32)): return False
        if any(el(z, a | 1 << x) != (el(z, a) or z == x) for x in range(16) for z in range(16)): return False
        P = sum(1 << s for s in range(256) if s & a == s)
        if any(el(s, P) != (s & a == s) for s in range(512)): return False
        if 0 not in m and all(p & q == 0 for p, q in itertools.combinations(m, 2)):
            c = sum(1 << min(i for i in range(8) if el(i, y)) for y in m)
            if any(bin(c & y).count('1') != 1 for y in m): return False
    return True


def j06():
    # the case the reader left out (ordinals): in no extensional structure up to 4 things has a set exactly all ordinals
    for n in range(1, 5):
        for bits in range(1 << (n * n)):
            el = lambda x, y: bits >> (x * n + y) & 1
            mem = [frozenset(x for x in range(n) if el(x, y)) for y in range(n)]
            if len(set(mem)) != n: continue

            def well(s):
                return all(any(not (mem[m] & set(t)) for m in t) for r in range(1, len(s) + 1) for t in itertools.combinations(s, r))

            def ordinal(a):
                M = mem[a]
                return (all(mem[y] <= M for y in M) and all(p == q or p in mem[q] or q in mem[p] for p in M for q in M)
                        and all(mem[z] <= mem[y] for y in M for z in mem[y]) and well(sorted(M)))
            O = frozenset(a for a in range(n) if ordinal(a))
            if O in mem: return False
    return True


out("J01", j01(), "page 92 counterexample re-run: derivation shape holds, end piece true over {0}, starting formula above becomes false")
out("J02", j02(), "rule of all on (Ey)(y=a'): no finite list of numbers below 9 serves (all 511 lists)")
out("J03", j03(), "description with a bound parameter: unfolding at the atom is right, one quantifier around the whole formula is wrong")
out("J04", j04(), "kappa satisfies the least-number axioms (stronger than the reader's two), all sets below 8")
out("J05", j05(), "digit model: union, adjunction, power set, choice with all members, numbers below 256")
out("J06", j06(), "no set of all ordinals in extensional structures of up to 4 things (the case left out in S10)")
