"""python -I -B checks/run_all.py : one line a check."""
import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kernel
from kernel import *
import derivation as D
from derivation import ap, al, ex, lam, an, imp, eq, iff, neg, NUM, PHI, F, ZERO, EQN, N, P, Q, a, b, m, n, x
no = [0]; bad = [0]
def K(ok, what):
    no[0] += 1; bad[0] += not ok; print(f"K{no[0]:02d} {'PASS' if ok else 'FAIL'} {what}", flush=True)
# ---- 1. the derivation
err = ''
try: D.build()
except Exception as e: err = repr(e)[:80]
TEXT = {
 'A1 refl': 'equinumerosity is reflexive', 'A2 symm': 'equinumerosity is symmetric', 'A3 trans': 'equinumerosity is transitive',
 'A4 number': 'number of P = number of Q iff P, Q equinumerous', 'A5 less one': 'equinumerous Q, Q2 stay so less one thing each',
 'A6 plus one': 'equinumerous P, P2 stay so with one new thing each', 'B1 F one-valued': 'F(a,b), F(a,c) => b = c',
 'B2 F one-one': 'F(a,c), F(b,c) => a = b', 'B3 zero first': 'never F(a,0)', 'C1 Phi(m,m)': 'Phi(m,m)',
 'C2 Phi passes on': 'Phi(m,a), F(a,b) => Phi(m,b)', 'C3 last step': 'Phi(m,n) => m = n or for some p F(p,n), Phi(m,p)',
 'D1 series one longer': 'F(a,b) => (Phi(m,b) iff Phi(m,a) or m = b)', 'D2 front step': 'F(a,b), Phi(b,c) => Phi(a,c)',
 'D3 no return': 'Phi(0,n) => for no p F(p,n) and Phi(n,p)', 'E1 beginning': 'F(0, number of {m: Phi(m,0)})',
 'E2 step': '"Phi(0,x) and F(x, number of {m: Phi(m,x)})" is handed on by F',
 'E3 THEOREM': 'r12-r13: Phi(0,n), a = number of {m: Phi(m,n)} => F(n,a)',
 'G1 next number': 'r17-r18: Phi(0,n) => some a: F(n,a), Phi(0,a), not Phi(a,n), and a is the only next number'}
prev = 0
for k, w in TEXT.items():
    t = D.T.get(k); ok = isinstance(t, Thm) and not t.hyps and not fv(t.c)
    K(ok, f"derived {k.split()[0]}: {w}" + (f" [{'uses Ext' if t.ax else 'pure logic'}, up to rule step {D.INFO[k]}]" if ok else ' ' + err))
# the statement proved, written out a second time without the abbreviations of derivation.py
v = lambda s, t=I: ('v', s, t); p, q, r = v('p'), v('q'), v('r'); U, W = v('U', PRED), v('W', PRED); H = v('H', REL)
def eqv(A, B):
    return ex(H, an(al([p], imp(A(p), ex(q, an(B(q), ap(H, p, q))))), al([q], imp(B(q), ex(p, an(A(p), ap(H, p, q))))),
                    al([p, q, r], imp(an(A(p), B(q), B(r), ap(H, p, q), ap(H, p, r)), eq(q, r))),
                    al([p, r, q], imp(an(A(p), A(r), B(q), ap(H, p, q), ap(H, r, q)), eq(p, r)))))
Y = v('Y', PRED)
number = lambda A: ('app', ('c', 'Ext'), lam([Y], eqv(lambda s: ap(Y, s), A)))
zero = number(lambda s: neg(eq(s, s)))
def nx(s, t): return ex(U, ex(W, an(eq(s, number(lambda k: ap(U, k))), eq(t, number(lambda k: ap(W, k))),
                                    ex(p, an(ap(W, p), al([q], iff(ap(U, q), an(neg(eq(q, p)), ap(W, q)))))))))
Z = v('Z', PRED); g, h = v('g'), v('h')
def ser(s, t): return al([Z], imp(ap(Z, s), al([g, h], imp(an(ap(Z, g), nx(g, h)), ap(Z, h))), ap(Z, t)))
want = al([n, a], imp(ser(zero, n), eq(a, number(lambda s: ser(s, n))), nx(n, a)))
K(unfold(D.T['E3 THEOREM'].c) == nf(want), 'the theorem, fully unfolded, is the statement written out independently from the page')
K(set(AXIOMS) == {'Ext'} and unfold(AXIOMS['Ext']) == nf(al([P, Q], iff(eq(number(lambda s: ap(P, s)), number(lambda s: ap(Q, s))),
      al([Y], iff(eqv(lambda s: ap(Y, s), lambda s: ap(P, s)), eqv(lambda s: ap(Y, s), lambda s: ap(Q, s))))))),
  'the only assumption: extensions of "equinumerous with P", "equinumerous with Q" are equal iff these predicates are equivalent')
# ---- 2. the kernel refuses wrong steps
def refused(f):
    try: f()
    except (AssertionError, AttributeError): return True
    return False
px = ap(P, x); e = ex(x, px)
K(all([refused(lambda: allI(x, assume(px))), refused(lambda: exE(assume(e), x, assume(px))), refused(lambda: Thm(object(), (), BOT, ())),
       refused(lambda: conv(assume(ap(F, a, b)), ap(F, b, a))), refused(lambda: impE(assume(imp(px, e)), assume(ap(P, a)))),
       refused(lambda: assume(('all', fn(PRED, O), BOT))), refused(lambda: subst(assume(eq(a, b)), P, assume(ap(P, b)))),
       refused(lambda: allE(assume(al([x], px)), P)), refused(lambda: setattr(assume(px), 'c', BOT))]), 'nine wrong steps are refused by the rules')
# ---- 3. an independent evaluator: the lemmas of pure logic hold in every domain of 1..2 (A1, A2: 3) things
def dom(ty, k):
    if ty == I: return range(k)
    c = list(range(k)) if ty == PRED else [(i, j) for i in range(k) for j in range(k)]
    return [frozenset(s) for l in range(len(c) + 1) for s in itertools.combinations(c, l)]
def ev(t, k, env=()):
    hd = t[0]
    if hd == 'bot': return False
    if hd == 'b': return env[t[1]]
    if hd == 'imp': return not ev(t[1], k, env) or ev(t[2], k, env)
    if hd == 'and': return ev(t[1], k, env) and ev(t[2], k, env)
    if hd == 'or': return ev(t[1], k, env) or ev(t[2], k, env)
    if hd == 'eq': return ev(t[1], k, env) == ev(t[2], k, env)
    if hd == 'all': return all(ev(t[2], k, (d,) + env) for d in dom(t[1], k))
    if hd == 'ex': return any(ev(t[2], k, (d,) + env) for d in dom(t[1], k))
    if t[1][0] == 'app': return (ev(t[1][2], k, env), ev(t[2], k, env)) in ev(t[1][1], k, env)
    return ev(t[2], k, env) in ev(t[1], k, env)
K(all(ev(unfold(D.T[s].c), k) for s in ('A1 refl', 'A2 symm', 'A3 trans', 'A5 less one', 'A6 plus one') for k in (1, 2))
  and ev(unfold(D.T['A1 refl'].c), 3) and ev(unfold(D.T['A2 symm'].c), 3), 'A1-A3, A5, A6 true by brute force on 1 and 2 things (A1, A2 also 3)')
# ---- 4. which premises are needed: Num as any map from size to thing on a finite domain (it respects equinumerosity)
def closure(F_, s):
    r = {s}
    while True:
        t = r | {j for i, j in F_ if i in r}
        if t == r: return r
        r = t
def theorem(num, k):            # num[s] = thing that is the number of predicates of size s, s = 0..k
    F_ = {(num[s], num[s + 1]) for s in range(k)}; c = {i: closure(F_, i) for i in range(k)}
    return [i for i in c[num[0]] if (i, num[sum(i in c[j] for j in c)]) not in F_]
cm = next((num for k in (1, 2, 3) for num in itertools.product(range(k), repeat=k + 1) if theorem(num, k)), None)
K(cm is not None, f'without "different numbers for non-equinumerous predicates" the theorem fails: {len(cm) - 1} things, sizes 0.. get numbers {cm}')
INF = 'w'; A_ = list(range(8)) + [INF]; F_ = {(i, i + 1) for i in range(7)} | {(INF, INF)}
pre = [i for i in A_ if INF in closure(F_, i)]
K(pre == [INF] and (INF, len(pre)) not in F_, 'without "Phi(0,n)" it fails: for the infinite number w only w itself has Phi(m,w), number 1, not F(w,1)')
c = {i: closure({(i, i + 1) for i in range(40)}, i) for i in range(41)}
K(all(sum(j in c[i] for i in c) == j + 1 for j in range(41)), 'number of {m: Phi(m,n)} is n+1 for n = 0..40, so F(n,a) and not F(a,n)')
print(f'{no[0] - bad[0]} of {no[0]} pass')
