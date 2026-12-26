"""Referee's own checks.  Nothing is imported from proof/.
Formulas: ('P',name,args) ('N',F) ('C',op,F,G) ('Q',q,v,F).  Free letters a b c d e.., bound letters x y z w0.."""
import itertools, random, sys
FREE = set("abcde") | {"n1"}
BND = {"x", "y", "z", "w", "m1"}
bad = tot = 0


def J(ok, txt):
    global bad, tot
    tot += 1; bad += (not ok)
    print(f"J{tot:02d} {'PASS' if ok else 'FAIL'} {txt}")


def isf(F, env=frozenset()):
    if F[0] == 'P': return all(t in FREE or t in env for t in F[2])
    if F[0] == 'N': return isf(F[1], env)
    if F[0] == 'C': return isf(F[2], env) and isf(F[3], env)
    return F[2] in BND and F[2] not in env and isf(F[3], env | {F[2]})


def lets(F):
    if F[0] == 'P': return set(F[2])
    if F[0] == 'N': return lets(F[1])
    if F[0] == 'C': return lets(F[2]) | lets(F[3])
    return {F[2]} | lets(F[3])


def sb(F, s, t):
    if F[0] == 'P': return ('P', F[1], tuple(t if i == s else i for i in F[2]))
    if F[0] == 'N': return ('N', sb(F[1], s, t))
    if F[0] == 'C': return ('C', F[1], sb(F[2], s, t), sb(F[3], s, t))
    return ('Q', F[1], t if F[2] == s else F[2], sb(F[3], s, t))


def renamings(F, v, w):
    """all results of ONE renaming of one quantifier over v to w that the rule of page 59 allows (before the
    test that the whole is a formula)"""
    if F[0] == 'P': return
    if F[0] == 'N':
        for G in renamings(F[1], v, w): yield ('N', G)
    elif F[0] == 'C':
        for G in renamings(F[2], v, w): yield ('C', F[1], G, F[3])
        for G in renamings(F[3], v, w): yield ('C', F[1], F[2], G)
    else:
        if F[2] == v and w not in lets(F[3]): yield ('Q', F[1], w, sb(F[3], v, w))
        for G in renamings(F[3], v, w): yield ('Q', F[1], F[2], G)


def count(F, v):
    if F[0] == 'P': return 0
    if F[0] == 'N': return count(F[1], v)
    if F[0] == 'C': return count(F[2], v) + count(F[3], v)
    return (F[2] == v) + count(F[3], v)


def ends(F, v, w):
    """end points of all maximal chains of legal renamings v->w; every quantifier over v must be got rid of"""
    seen = {F}; todo = [F]; out = set()
    while todo:
        G = todo.pop(); nx = [H for H in renamings(G, v, w) if isf(H)]
        if not nx: out.add(G)
        for H in nx:
            if H not in seen: seen.add(H); todo.append(H)
    return out


def forms(q, k, env, free, bnd, preds, ops):
    """ALL formulas with exactly q quantifiers and k connectives: both quantifiers everywhere, all ops, not"""
    L = tuple(free) + tuple(env)
    if q == k == 0:
        for n, ar in preds:
            for t in itertools.product(L, repeat=ar): yield ('P', n, t)
    if q:
        for v in bnd:
            if v not in env:
                for o in ("all", "ex"):
                    for F in forms(q - 1, k, env + (v,), free, bnd, preds, ops): yield ('Q', o, v, F)
    if k:
        for F in forms(q, k - 1, env, free, bnd, preds, ops): yield ('N', F)
        for i in range(q + 1):
            for j in range(k):
                R = list(forms(q - i, k - 1 - j, env, free, bnd, preds, ops))
                for F in forms(i, j, env, free, bnd, preds, ops):
                    for G in R:
                        for o in ops: yield ('C', o, F, G)


def imp(A, B, dual): return ('C', 'imp', B, A) if dual else ('C', 'imp', A, B)


class Stop(Exception): pass


def one(ok, why):
    if not ok: raise Stop(why)


def run(A, B, dual):
    """steps 1-6 of answer.md for b and y; at each step what the text asserts is tested"""
    one('b' not in lets(A) and 'y' not in lets(B), 'hypothesis')
    A0, B0 = A, B
    a_in = 'a' in lets(A) | lets(B)
    if a_in: A, B = sb(A, 'a', 'n1'), sb(B, 'a', 'n1')                # 1
    one('a' not in lets(A) | lets(B) and isf(imp(A, B, dual)), 'step 1')
    A, B = sb(A, 'b', 'a'), sb(B, 'b', 'a')                           # 2
    one('a' not in lets(A) and isf(imp(A, B, dual)), 'step 2')
    one('y' not in lets(B), 'step 3, hypothesis of Lemma 2')          # 3
    E = ends(B, 'x', 'y'); one(E == {sb(B, 'x', 'y')}, 'step 3, Lemma 2')
    B = E.pop(); one('x' not in lets(B) and isf(B), 'step 3, x still there')
    one('a' not in lets(A) and 'x' not in lets(B), 'step 4, schema')  # 4
    S = ('Q', 'ex' if dual else 'all', 'x', sb(B, 'a', 'x')); one(isf(S), 'step 4, no formula')
    if a_in: A, S = sb(A, 'n1', 'a'), sb(S, 'n1', 'a')                # 5
    one(A == A0 and S[3] == sb(sb(B0, 'x', 'y'), 'b', 'x'), 'step 5')
    one('m1' not in lets(S[3]), 'step 6, z not new')                  # 6
    S = ('Q', S[1], 'm1', sb(S[3], 'x', 'm1')); one(isf(S) and 'x' not in lets(S), 'step 6, first')
    E = ends(S, 'y', 'x'); one(E == {sb(S, 'y', 'x')}, 'step 6, second'); S = E.pop()
    one('y' not in lets(S), 'step 6, y still there')
    S = ('Q', S[1], 'y', sb(S[3], 'm1', 'y')); one(isf(S), 'step 6, third')
    one(S == ('Q', S[1], 'y', sb(B0, 'b', 'y')), 'end formula')
    return imp(A, S, dual)


# J01 all B, both quantifiers at every depth, or/and/imp
PR = (('P', 1), ('R', 2))
As = [('P', 'S', ()), ('P', 'P', ('a',)), ('Q', 'all', 'x', ('P', 'R', ('x', 'a'))), ('Q', 'ex', 'y', ('P', 'R', ('a', 'y')))]
n = 0; why = None
for q, k in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1)):
    for B in forms(q, k, (), "ab", "xz", PR, ("or", "and", "imp")):
        if 'b' not in lets(B): continue
        for A in As:
            for d in (False, True):
                n += 1
                try: run(A, B, d)
                except Stop as e: why = why or (A, B, d, str(e))
J(why is None, f"steps 1-6, every assertion of the text tested: all B(b), both quantifiers at every depth, or/and/imp/not, up to (2,0),(1,1): {n} runs {why or ''}")

# J02 Lemma 2 exhaustively, all orders, B with two quantifiers and one binary connective
n = 0; ok = True
for q, k in ((2, 0), (3, 0), (2, 1)):
    for F in forms(q, k, (), "a", "xzw", (('R', 2),) if q < 3 else (('P', 1),), ("or",)):
        if count(F, 'x'):
            n += 1; ok &= ends(F, 'x', 'y') == {sb(F, 'x', 'y')}
J(ok, f"Lemma 2: every maximal chain of legal renamings x->y ends in F[x->y], in any order: {n} formulas")

# J03 Lemma 1
n = 0; ok = True
def bl(F):
    if F[0] == 'P': return []
    if F[0] == 'N': return bl(F[1])
    if F[0] == 'C': return bl(F[2]) + bl(F[3])
    return [F[2]] + bl(F[3])
for q, k in ((0, 1), (1, 1), (2, 0)):
    for F in forms(q, k, (), "ab", "xz", PR, ("or",)):
        for s, t in (("a", "b"), ("b", "a"), ("a", "c")):
            G = sb(F, s, t); n += 1; ok &= isf(G) and bl(G) == bl(F)
J(ok, f"Lemma 1: free for free keeps a formula a formula, bound letters unchanged: {n} cases")


# semantics: truth in all structures with 1 and 2 things
def ev(F, D, I, s):
    if F[0] == 'P': return I[(F[1],) + tuple(s[t] for t in F[2])]
    if F[0] == 'N': return not ev(F[1], D, I, s)
    if F[0] == 'C':
        p, r = ev(F[2], D, I, s), ev(F[3], D, I, s)
        return {'or': p or r, 'and': p and r, 'imp': (not p) or r}[F[1]]
    g = (ev(F[3], D, I, {**s, F[2]: d}) for d in range(D))
    return all(g) if F[1] == 'all' else any(g)


STR = []
for D in (1, 2):
    ks = [('S',)] + [('P', i) for i in range(D)] + [('R', i, j) for i in range(D) for j in range(D)]
    for v in itertools.product((False, True), repeat=len(ks)): STR.append((D, dict(zip(ks, v))))


def true_in(F, D, I):
    fr = sorted(lets(F) & FREE)
    return all(ev(F, D, I, dict(zip(fr, v))) for v in itertools.product(range(D), repeat=len(fr)))


# J04 premise true for all values in a structure => conclusion too, on the end formula itself
rnd = random.Random(7)
pool = [B for q, k in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1)) for B in forms(q, k, (), "ab", "xz", PR, ("or", "imp")) if 'b' in lets(B)]
n = h = 0; ok = True
for B in rnd.sample(pool, 500):
    for A in As:
        for d in (False, True):
            F = imp(A, B, d); G = run(A, B, d); n += 1
            for D, I in STR:
                if true_in(F, D, I): h += 1; ok &= true_in(G, D, I)
J(ok and h > 1000, f"the statement by truth values: {n} pairs of a sample of B(b), {h} structures with 1-2 things where the premise holds: the conclusion holds")

# J05 step 2 taken with its cited reason only
def reason_only(A, B):
    A, B = sb(A, 'a', 'n1'), sb(B, 'a', 'n1'); pre = 'a' not in lets(A) | lets(B)
    return pre, 'a' not in lets(sb(A, 'b', 'a'))
Pb = ('P', 'P', ('b',))
J(reason_only(Pb, Pb) == (True, False) and all(reason_only(A, Pb) == (True, True) for A in As),
  "step 2: 'a stood nowhere before' alone does not give 'a not in A*' (A = P(b)); with the hypothesis on b it does")

# J06 without that hypothesis the statement is false
G = ('C', 'imp', Pb, ('Q', 'all', 'y', ('P', 'P', ('y',))))
J(all(true_in(imp(Pb, Pb, False), D, I) for D, I in STR) and not all(true_in(G, D, I) for D, I in STR),
  "b also in A: P(b)->P(b) holds everywhere, P(b)->(y)P(y) has a countermodel")

# J07 y in B(b) but not enclosing the place: still outside the formula concept
B = ('C', 'or', Pb, ('Q', 'all', 'y', ('P', 'P', ('y',))))
J(isf(B) and not isf(('Q', 'all', 'y', sb(B, 'b', 'y'))), "y in B(b) even beside the argument place: (y)B(y) is no formula by 63 r21")

# J08 what the first reader's K03 leaves out: two quantifiers with an inner all, and the connectives & and ->
full = [B for q, k in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1)) for B in forms(q, k, (), "ab", "xz", PR, ("or",)) if 'b' in lets(B)]
def inner_all(F, dep=0):
    if F[0] == 'P': return False
    if F[0] == 'N': return inner_all(F[1], dep)
    if F[0] == 'C': return inner_all(F[2], dep) or inner_all(F[3], dep)
    return (dep > 0 and F[1] == 'all') or inner_all(F[3], dep + 1)
part = [B for B in full if not inner_all(B)]
J(len(part) * 6 == 6336 and len(full) > len(part),
  f"K03's 6336 pairs = 6 x {len(part)} formulas without an inner (x); with it there are {len(full)} (or, not only)")
print(f"{tot - bad} of {tot} pass")
sys.exit(bad > 0)
