"""Referee's own checks for R216.  J01-J07 use none of the first reader's code; J08-J09 look at it.
J01/J02: step 4 and step 5 are universal, so it is enough to refute the ground instances over the
terms x, y, e, t(x), t(e): every identification of these terms and every truth value is run through.
That is a proof for models of any size, not a sample."""
import contextlib, importlib.util, io, itertools, os

def report(i, ok, text): print(f'J{i:02d} {"PASS" if ok else "FAIL"} {text}')

def partitions(n):
    def rec(k, cur, m):
        if k == n: yield tuple(cur); return
        for c in range(m + 1): yield from rec(k + 1, cur + [c], max(m, c + 1))
    return rec(0, [], 0)

def subsets(s):
    s = list(s)
    for m in range(2 ** len(s)): yield frozenset(p for k, p in enumerate(s) if m >> k & 1)

def ground(drop=()):
    """all situations in which the instances of the premises hold (except those dropped)"""
    for x, y, e, tx, te in partitions(5):
        if x == e and tx != te: continue                      # t is a function
        D = {x, y, e, tx, te}; rows = {x, e}; t = {x: tx, e: te}
        cells = [(r, c) for r in rows for c in D]
        goodB = [Br for Br in subsets(cells)
                 if ('startB' in drop or all((r, t[r]) in Br for r in rows))
                 and ('uniqB' in drop or all(sum((r, c) in Br for c in D) <= 1 for r in rows))]
        goodA = [Ar for Ar in subsets(cells)
                 if ('startA' in drop or (e, te) in Ar)
                 and ('uniqA' in drop or x == e or not ((x, tx) in Ar and (e, te) in Ar))]
        for Br in goodB:
            if (x, y) not in Br: continue
            for Ar in goodA: yield x, y, e, tx, te, Br, Ar

def step4(s):
    x, y, e, tx, te, Br, Ar = s
    return (x, y) not in Ar or (y == tx and x == e and y == te)
def step4a(s):
    x, y, e, tx, te, Br, Ar = s
    return (x, y) not in Ar or y == tx
def step4b(s):                                                # from y = t(x) and A(x,t(x))
    x, y, e, tx, te, Br, Ar = s
    return not (y == tx and (x, tx) in Ar) or x == e
def step5(s):                                                 # B(x,y) & A(x,y) -> A(x,t(x))
    x, y, e, tx, te, Br, Ar = s
    return (x, y) not in Ar or (x, tx) in Ar

n = 0; ok = True
for s in ground(): n += 1; ok &= step4(s)
report(1, ok and n > 0, f'step 4 holds in all {n} ground situations (any domain)')

n = 0; ok = True
for s in ground(('startA', 'uniqA')): n += 1; ok &= step5(s)
report(2, ok and n > 0, f'step 5, eps-free side to eps side, from the B-premises alone: {n} ground situations')

need = {'startB': step4a, 'uniqB': step4a, 'startA': step4b, 'uniqA': step4b}
fails = {d: any(not f(s) for s in ground((d,))) for d, f in need.items()}
report(3, all(fails.values()), 'each of the four premises is needed in step 4: without A(e,t(e)) or B(x,t(x)) it fails')

def one(it): return sum(map(bool, it)) == 1
cnt = 0; okU = okS = okE = True
for N in (1, 2, 3):
    D = range(N); cells = list(itertools.product(D, D)); rel = list(subsets(cells))
    for Br in rel:
        if not all(one((a, b) in Br for b in D) for a in D): continue
        ts = [t for t in itertools.product(D, repeat=N) if all((a, t[a]) in Br for a in D)]
        okU &= len(ts) == 1
        for Ar in rel:
            t = ts[0]
            solC = one((a, t[a]) in Ar for a in D)
            free = one(any((a, b) in Br and (a, b) in Ar for b in D) for a in D)
            okE &= solC == free
            if not solC: continue
            cnt += 1
            es = [e for e in D if (e, t[e]) in Ar]
            okU &= len(es) == 1
            okS &= Br & Ar == {(es[0], t[es[0]])}
report(4, okU and cnt > 0, f'of all functions t and things e exactly one choice satisfies the starting formulas ({cnt} models, 1-3 things)')
report(5, okE and okS, 'Sol_a A(a,t(a)) is equivalent to Sol_a (Eb)(B(a,b)&A(a,b)); the nested pair is the only one (1-3 things)')

D = (0, 1); cells = list(itertools.product(D, D)); a_not = b_not = 0
for t in itertools.product(D, repeat=2):
    for Ar in subsets(cells):
        nested = one((a, t[a]) in Ar for a in D)
        general = all(one((a, c) in Ar for a in D) for c in D)
        a_not += nested and not general; b_not += general and not nested
named = one(a == a and a == 0 for a in D) and not one(a == 1 and a == 0 for a in D) \
    and all(one(a == c for a in D) for c in D) and not one(a == a for a in D)
report(6, a_not > 0 and b_not > 0 and named,
       f'on two things: nested without general {a_not} times, general without nested {b_not} times; both named examples right')

def least(ds): return min(ds) if ds else None
ok = True
for m in range(2, 61):
    div = lambda k: {d for d in range(2, k + 1) if k % d == 0}
    b = least(div(m)); ok &= b is not None and least(div(m) & div(b)) == b
    ok &= any(least(div(m) & div(c)) is None for c in range(1, m + 2))
report(7, ok, "the page's own example (numbers 2-60): nested condition holds, the general one fails")

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('first', os.path.join(here, '..', 'proof', 'checks', 'run_all.py'))
F = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(F)
v = lambda s: ('v', s); t = lambda s: ('t', s); e = ('e',)
x, y, b = v('x'), v('y'), v('b')
Q = ('ex', 'b', ('&', ('B', x, b), ('A', x, b)))
want = {'t1': ('&', ('B', e, t(e)), ('A', e, t(e))),
        't2': ('ex', 'a', ('ex', 'b', ('&', ('B', v('a'), b), ('A', v('a'), b)))),
        't3': ('all', 'x', ('all', 'y', ('->', ('&', ('B', x, y), ('A', x, y)), ('&', ('=', x, e), ('=', y, t(e)))))),
        't4': ('all', 'x', ('->', ('A', x, t(x)), Q)), 't5': ('all', 'x', ('->', Q, ('A', x, t(x))))}
report(8, all(F.R[k][1] == w and F.R[k][0] <= F.prem for k, w in want.items()),
       'the theorems the first reader builds are exactly the formulas its lines K03-K05 announce')

def why(f):
    try: f()
    except AssertionError as err: return str(err)
    return None
def outer_first():
    k = F.K([F.P1, F.P2, F.P3, F.P4]); k.assume(F.P3)
def no_outer():
    k = F.K([F.P1, F.P2]); k.introduce_t(k.andI(k.allE(k.assume(F.P1), v('p')), k.allE(k.assume(F.P2), v('p')))); k.start_e()
report(9, why(outer_first) == 'inner eps not yet introduced' and why(no_outer) is not None,
       'its kernel refuses the outer eps for the stated reason, and gives no outer starting formula without the second Sol')
