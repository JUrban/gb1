import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recheck as R
def say(k, ok, t): print('J%02d %s %s' % (k, 'PASS' if ok else 'FAIL', t), flush=True)
base = {'ax_succ0','ax_inj','ax_eps','ax_epsf','ax_phi1','ax_phi2'}
g1, g2 = map(R.can, R.goal()); saved = None
for k, mode, extra in ((1, 'least', 'ax_least'), (2, 'induction', 'ax_ind')):
    try:
        T, log, G = R.run(mode); a, b = G[id(T['102 r21'])], G[id(T['102 r22'])]
        ok = not a[0] and not b[0] and R.can(a[1]) == g1 and R.can(b[1]) == g2 and a[2] | b[2] == base | {extra} and all(not G[id(t)][0] for n, t in T.items() if n != '_forms')
        say(k, ok, 'all %d steps (%s) recomputed by my own checker; r21, r22 as typed by me, no hypotheses, axioms %s + %s' % (len(log), mode, 'six', extra))
        saved = saved or (T, log)
    except R.Bad as e: say(k, False, str(e))
# 3: the checker can refuse
def refuses(log):
    try: R.replay(log); return False
    except R.Bad: return True
K = R.K; v = ('v','x'); f = ('fv','f'); W = R.LOG; res = []
class Fake:
    def __init__(s, c): s.c = c
W.clear(); h = K.hyp(('=', v, R.Z)); res.append(refuses([('hyp', (h.c,), h), ('allI', ('n','x',h), Fake(('alln', ('=', ('b',0), R.Z))))]))
W.clear(); ex = ('exf', ('=', ('ap',('fb',0),R.Z), R.Z)); A = ('=', ('ap',f,R.Z), R.Z); h1 = K.hyp(ex); h2 = K.hyp(A)
res.append(refuses(list(W) + [('exE', (h1,'f',h2), Fake(A))]))
res.append(refuses([('taut', (('=', R.Z, v),), Fake(('=', R.Z, v)))]))
W.clear(); u = K.allI('n','x', K.refl(v)); res.append(refuses(list(W) + [('allE', (u, R.Z), Fake(('=', R.Z, v)))]))

say(3, len(res) == 4 and all(res), 'my checker refuses a caught letter, (Ef) dropped with f free, a non-tautology, a wrong instance')
# 4: the page-37 order on ALL successor maps on 1..4 things, all sets h
def orders():
    for k in range(1, 5):
        for s in itertools.product(range(k), repeat=k):
            closed = [H for H in range(1 << k) if all(not H >> x & 1 or H >> s[x] & 1 for x in range(k))]
            yield k, s, [[all(not H >> a & 1 or H >> b & 1 for H in closed) for b in range(k)] for a in range(k)]
ok = True; cnt = 0; stepS = True
for k, s, L in orders():
    cnt += 1; D = range(k)
    for a in D:
        ok &= L[a][a]
        for b in D:
            if L[a][b]: ok &= L[a][s[b]] and L[s[a]][s[b]] and (b == a or L[s[a]][b]) and (b == a or any(b == s[y] and L[a][y] for y in D))
            if L[s[a]][b]: ok &= L[a][b]
            for c in D: ok &= not (L[a][b] and L[b][c]) or L[a][c]
            if len({y for y in D if s[y] == s[b]}) == 1 and L[s[a]][s[b]]: ok &= L[s[a]][b] or a == b
    if 0 not in s:
        for a in D: ok &= not L[a][0] or a == 0
        for b in D:
            for e in {0, b}:
                if L[e][0] and L[e][b]: stepS &= L[0][b]
say(4, ok, 'steps 2-4 (order facts) on all %d successor maps on 1 to 4 things, each with only the axiom it cites' % cnt)
say(5, stepS, 'step 5: on the same maps with 0 no successor, any value e of the choice from {0,b} with e<=0, e<=b gives 0<=b')
# 6: uniqueness (i), all pairs, 7: F(x)=f_x(x) for every choice of f_n; numbers 0..N, two values and three values
def sat(f, n, a, b, N): return f[0] == a and all(f[x+1] == b[f[x]][x] for x in range(min(n, N)))
uni = rec = True; c6 = c7 = 0
for v, N in ((2, 4), (3, 2)):
    fs = list(itertools.product(range(v), repeat=N+1))
    for bt in itertools.product(range(v), repeat=v*N):
        b = [bt[N*u:N*u+N] for u in range(v)]
        for a in range(v):
            As = [[f for f in fs if sat(f, n, a, b, N)] for n in range(N+1)]
            rec &= all(As)
            for n in range(N+1):
                for m in range(n+1):
                    for x in range(m+1): c6 += 1; uni &= len({f[x] for f in As[n]} | {h[x] for h in As[m]}) == 1
            vals = [{f[x] for f in As[x]} for x in range(N+1)]      # every possible f_x(x)
            for F in itertools.product(*vals): c7 += 1; rec &= sat(F, N, a, b, N)
say(6, uni, '(i): all solutions below n and below m agree up to the smaller, all tables b (2 values on 0..4, 3 values on 0..2), %d cases' % c6)
say(7, rec, '(iii): F(x)=f_x(x) satisfies the recursion whatever f_n is chosen, same tables, %d functions F' % c7)
# 8: neither induction nor 098 r04: numbers and c with c'=c
phi = lambda p, q, u, w: u if p == q else w
classes = ['c', 0, 1, 'other number']; no = all(phi(u, 0, 1, 0) != u for u in classes)
# with the page-37 order: {c} u N closed sets; N is closed and lacks c, so not 0<=c; {c} is closed and lacks 0, so not c<=0
say(8, no, "independence: f(c)=phi(f(c),0,0',0) has no solution, all four kinds of value")
