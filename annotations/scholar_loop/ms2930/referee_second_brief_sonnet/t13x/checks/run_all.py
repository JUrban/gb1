"""Referee's own checks. No code of the first reader is imported; proof/checks/proofs.txt is read as data only."""
import os, re, itertools, sys
sys.setrecursionlimit(20000)
HERE = os.path.dirname(os.path.abspath(__file__))
NUM = [0]
def J(ok, msg):
    NUM[0] += 1
    print("J%02d %s %s" % (NUM[0], "PASS" if ok else "FAIL", msg))

# formulas: letter | ('>',a,b) | ('v',a,b) | ('|',a,b) | ('~',a)
def parse(s):
    toks = re.findall(r"->|[A-Z][0-9]*|[()~/v]", s)
    def f(i):
        t = toks[i]
        if t == "~":
            x, i = f(i + 1); return ('~', x), i
        if t == "(":
            a, i = f(i + 1); op = {'->': '>', 'v': 'v', '/': '|'}[toks[i]]
            b, i = f(i + 1); assert toks[i] == ")"; return (op, a, b), i + 1
        return t, i + 1
    x, i = f(0); assert i == len(toks), s
    return x
def sub(f, m):
    if isinstance(f, str): return m.get(f, f)
    return (f[0],) + tuple(sub(x, m) for x in f[1:])
def match(p, f, m):
    if isinstance(p, str):
        if p in m: return m[p] == f
        m[p] = f; return True
    return not isinstance(f, str) and p[0] == f[0] and all(match(a, b, m) for a, b in zip(p[1:], f[1:]))
def letters(f): return {f} if isinstance(f, str) else set().union(*map(letters, f[1:]))
def val(f, v):
    if isinstance(f, str): return v[f]
    if f[0] == '~': return not val(f[1], v)
    a, b = val(f[1], v), val(f[2], v)
    return {'>': (not a) or b, 'v': a or b, '|': not (a and b)}[f[0]]
def taut(f):
    ls = sorted(letters(f))
    return all(val(f, dict(zip(ls, r))) for r in itertools.product((0, 1), repeat=len(ls)))
def detach(mode, major, minor):
    """conclusion, or None"""
    if mode == '>' and major[0] == '>' and major[1] == minor: return major[2]
    if mode == 'v' and major[0] == 'v' and major[1] == ('~', minor): return major[2]
    if mode == '|' and major[0] == '|' and major[1] == minor and major[2][0] == '|': return major[2][2]
    return None

# ---- axioms typed by the referee from the photograph of page 16
Kf = parse("(A->(B->A))")
Ff = parse("((~C->(Q->~P))->((C->(Q->R))->((P->Q)->(P->R))))")
Gf = ('>', ('>', Kf, ('>', Ff, 'T')), ('>', 'U', 'T'))
NIC = parse("((A/(B/C))/((D/(D/D))/((E/B)/((A/E)/(A/E)))))")
LUK = [parse("((A->B)->((B->C)->(A->C)))"), parse("((~A->A)->A)"), parse("(A->(~A->B))")]
WR = [parse("(~(AvA)vA)"), parse("(~Av(BvA))"), parse("(~(AvB)v(BvA))"), parse("(~(~AvB)v(~(CvA)v(CvB)))")]
J(all(map(taut, [Gf, NIC] + LUK + WR)), "the long formula, Nicod's, Lukasiewicz's three and the four of Wh.-R. are identical")

# ---- replay proofs.txt against these axioms
def ksn(imp, neg):
    A, B, C = 'ABC'
    return {'K': imp(A, imp(B, A)), 'S': imp(imp(A, imp(B, C)), imp(imp(A, B), imp(A, C))),
            'N': imp(imp(neg(B), neg(A)), imp(A, B))}
TR = {'>': (lambda a, b: ('>', a, b), lambda a: ('~', a)), 'v': (lambda a, b: ('v', ('~', a), b), lambda a: ('~', a)),
      '|': (lambda a, b: ('|', a, ('|', b, b)), lambda a: ('|', a, a))}
SYS = {'long': ('>', [Gf]), 'Lukasiewicz': ('>', LUK), 'Nicod': ('|', [NIC]), 'Whitehead-Russell': ('v', WR)}
text = open(os.path.join(HERE, "..", "proof", "checks", "proofs.txt"), encoding="utf8").read()
for block in text.split("== ")[1:]:
    name = block.split(":")[0]; mode, axs = SYS[name]
    lines, found, bad = [], {}, 0
    for ln in block.split("\n")[1:]:
        m = re.match(r"(\d+)\. (.*?)\s+\[(.*)\]$", ln)
        if m:
            f, why = parse(m.group(2)), m.group(3)
            assert int(m.group(1)) == len(lines) + 1
            if why.startswith("axiom"): ok = f in axs
            elif "detached with" in why:
                a, b = map(int, re.match(r"(\d+), detached with (\d+)", why).groups())
                ok = a <= len(lines) and b <= len(lines) and detach(mode, lines[a-1], lines[b-1]) == f
            else:
                a, rest = re.match(r"(\d+), put (.*)$", why).groups()
                mp_ = {k: parse(v) for k, v in (x.split(":=") for x in rest.split(", "))}
                ok = int(a) <= len(lines) and sub(lines[int(a)-1], mp_) == f
            bad += not ok; lines.append(f)
        m = re.match(r"\s+([KSN]) is line (\d+)", ln)
        if m: found[m.group(1)] = lines[int(m.group(2))-1]
    J(bad == 0 and found == ksn(*TR[mode]), "%s: %d listed lines follow by the rules from the page's axioms; K, S, N are reached" % (name, len(lines)))

# ---- section 1, steps 1-4, done again with the referee's own substitution and detachment
def mp(mode, a, b):
    r = detach(mode, a, b); assert r is not None; return r
K1 = ('>', Kf, ('>', Ff, Kf))
s1 = sub(Gf, {'T': Kf}); s2 = sub(Gf, {'A': Kf, 'B': Ff, 'T': Kf})
UK = mp('>', s2, sub(s1, {'U': Ff}))
K_ = mp('>', sub(UK, {'U': UK}), UK)
J(s1 == ('>', K1, ('>', 'U', Kf)) and UK == ('>', 'U', Kf) and K_ == Kf, "section 1, steps 1-3 give U->K and K exactly as written")
FwF = sub(Kf, {'A': Ff, 'B': 'W'})
kk = mp('>', sub(Kf, {'A': FwF, 'B': Kf}), FwF)
uwf = mp('>', sub(Gf, {'T': ('>', 'W', Ff)}), kk)
F_ = mp('>', sub(mp('>', sub(uwf, {'U': Kf}), Kf), {'W': Kf}), Kf)
J(F_ == Ff, "section 1, step 4 gives F")
t = Kf
J(not match(Kf, ('>', 'A', t), {}) and match(Kf, ('>', 'B', ('>', t, 'B')), {}),
  "section 1, step 6: B->(t->B) is a case of K, A->t (t the theorem K) is NOT; it needs K and a detachment")

# ---- section 2, steps 1-5
S_ = lambda a, b: ('|', a, b)
pi = lambda d: S_(d, S_(d, d))
Sg = lambda a, b, e: S_(S_(e, b), S_(S_(a, e), S_(a, e)))
def three(a, b, c, d, e):
    return S_(S_(Sg(a, b, e), pi(d)), S_(a, S_(b, c)))
def four(s1_):
    P = S_('A', S_('B', 'C'))
    Sprime = Sg(P, s1_, 'E')
    return S_(S_(S_(s1_, pi('H')), pi('D')), S_(Sprime, pi('D'))), Sprime
f4, Sp = four('W')
lit = S_(S_(S_('W', pi('H')), pi('D')), S_(Sg('A', 'B', 'E'), pi('D')))
J(taut(f4) and not taut(lit), "step 4 holds only with Sigma rebuilt as (E/S1)/((P/E)/(P/E)); with the Sigma of the preamble the formula is not identical")
J(not taut(S_(S_('W', pi('H')), pi('D'))), "step 5 as written: (S1/pi(D1))/pi(D) with S1 'any formula' is NOT identical, so not a case of 3")
S1 = Sg('D', 'D', 'G')
f4, Sp = four(S1)
X = S_(S_(S1, pi('H')), pi('D'))
J(X == three('D', 'D', 'D', 'H', 'G') and mp('|', f4, X) == pi('D'),
  "gap closed: with S1 := (G/D)/((D/G)/(D/G)) the premise of step 5 is the formula of 3 and Nicod's rule gives pi(D)")

# ---- the statement itself: referee's completeness procedure over K, S, N and, for the stroke, over two lemmas
class Sys:
    def __init__(s, mode):
        s.mode = mode; s.imp, s.neg = TR[mode]; s.th = list(ksn(s.imp, s.neg).values()); s.L = {}
    def check(s, t, hyps, memo):
        if id(t) in memo: return memo[id(t)]
        if t[0] == 'h': assert t[1] in hyps; f = t[1]
        elif t[0] == 't': assert any(match(p, t[1], {}) for p in s.th), "not a theorem instance"; f = t[1]
        else: f = mp(s.mode, s.check(t[1], hyps, memo), s.check(t[2], hyps, memo))
        memo[id(t)] = f; return f
def form(t): return t[-1] if t[0] == 'm' else t[1]
def ap(s, f, *xs):
    for x in xs: f = ('m', f, x, mp(s.mode, form(f), form(x)))
    return f
def th(s, name, **m): return ('t', sub(s.L[name], m))
def lam(s, h, t):
    memo = {}
    def go(t):
        if id(t) in memo: return memo[id(t)]
        f = form(t)
        K = lambda: ap(s, ('t', s.imp(f, s.imp(h, f))), t)
        if t[0] == 'h' and f == h: r = ('t', s.imp(h, h))
        elif t[0] != 'm': r = K()
        else:
            a, b = form(t[2]), f
            x, y = go(t[1]), go(t[2])
            r = ap(s, ('t', s.imp(form(x), s.imp(form(y), s.imp(h, b)))), x, y)
        memo[id(t)] = r; return r
    return go(t)
def close(s, name, hyps, body, goal):
    for h in reversed(hyps): body = lam(s, h, body)
    assert s.check(body, [], {}) == goal, name
    s.L[name] = goal; s.th.append(goal)
def lemmas(s):
    I, n = s.imp, s.neg; A, B, C = 'ABC'; H = lambda f: ('h', f); T = lambda f: ('t', f)
    # A->A from S and K, detachment only
    AA = I(A, A)
    x = mp(s.mode, sub(s.th[1], {'B': AA, 'C': A}), sub(s.th[0], {'B': AA}))
    assert mp(s.mode, x, sub(s.th[0], {'B': A})) == AA
    s.th.append(AA)
    N = lambda a, b: T(I(I(n(b), n(a)), I(a, b)))
    K = lambda a, b: T(I(a, I(b, a)))
    close(s, 'efq', [n(A)], ap(s, N(A, B), ap(s, K(n(A), n(B)), H(n(A)))), I(n(A), I(A, B)))
    nn = n(n(A))
    close(s, 'dne', [nn], ap(s, ap(s, N(nn, A), ap(s, th(s, 'efq', A=n(A), B=n(nn)), H(nn))), H(nn)), I(nn, A))
    close(s, 'dni', [], ap(s, N(A, nn), th(s, 'dne', A=n(A))), I(A, nn))
    body = ap(s, th(s, 'dni', A=B), ap(s, H(I(A, B)), ap(s, th(s, 'dne'), H(nn))))
    close(s, 'cp', [I(A, B)], ap(s, N(n(B), n(A)), lam(s, nn, body)), I(I(A, B), I(n(B), n(A))))
    top = I(A, A); f1, f2 = I(B, C), I(n(B), C)
    nb = ap(s, th(s, 'cp', A=B, B=C), H(f1), H(n(C)))
    nnb = ap(s, th(s, 'cp', A=n(B), B=C), H(f2), H(n(C)))
    body = ap(s, th(s, 'efq', A=n(B), B=n(top)), nnb, nb)
    close(s, 'cases', [f1, f2], ap(s, N(top, C), lam(s, n(C), body), T(top)), I(f1, I(f2, C)))
    # A, ~B |- ~(A->B)
    body = ap(s, H(I(A, B)), H(A))
    close(s, 'nimp', [A, n(B)], ap(s, th(s, 'cp', A=I(A, B), B=B), lam(s, I(A, B), body), H(n(B))), I(A, I(n(B), n(I(A, B)))))
    if s.mode == '|': stroke(s)
def stroke(s):
    """X/Y against X->~Y, by Nicod's rule (i): from X/(Y/Z) infer (W/Y)->(X/W)."""
    X, Y, W = 'A', 'B', 'W'
    def rule_i(thm, W_):
        x, yz = thm[1], thm[2]; y, z = yz[1], yz[2]
        inst = sub(NIC, {'A': x, 'B': y, 'C': z, 'D': 'D', 'E': W_})
        return mp('|', inst, thm)
    # commutation B/A -> A/B is rule (i) on D->D = D/(D/D)
    sw = rule_i(pi('A'), 'B'); assert sw == s.imp(S_('B', 'A'), S_('A', 'B'))
    s.th.append(sw)
    swap = lambda a, b: ('t', sub(sw, {'B': a, 'A': b}))          # a/b -> b/a
    n = s.neg
    for name, thm, goal_from, goal_to in (
            ('out', s.imp(Y, n(n(Y))), S_(X, n(n(Y))), S_(X, Y)),
            ('in', s.imp(n(n(Y)), Y), S_(X, Y), S_(X, n(n(Y))))):
        assert any(match(p, thm, {}) for p in s.th)
        r = rule_i(thm, W)                                       # (W/Y')->(X'/W)
        r = sub(r, {'W': X}); s.th.append(r)
        h = ('h', goal_from); u = ap(s, ('t', r), h)
        u = ap(s, swap(form(u)[1], form(u)[2]), u)
        close(s, name, [goal_from], u, s.imp(goal_from, goal_to))
def prove(s, f):
    I, n = s.imp, s.neg; ls = sorted(letters(f)); H = lambda x: ('h', x); T = lambda x: ('t', x)
    A, B = 'AB'
    def row(v):
        def go(g):
            if isinstance(g, str): return H(g if v[g] else n(g))
            if g[0] == '~':
                r = go(g[1]); return ap(s, th(s, 'dni', A=g[1]), r) if val(g[1], v) else r
            _, a, b = g; x, y = val(a, v), val(b, v); p, q = go(a), go(b)
            if g[0] == '>':
                if y: return ap(s, T(I(b, I(a, b))), q)
                if not x: return ap(s, th(s, 'efq', A=a, B=b), p)
                return ap(s, th(s, 'nimp', A=a, B=b), p, q)
            # stroke: a/b is a->~b, up to lemmas 'in' and 'out'
            if not (x and y):
                if not y: imp_ = ap(s, T(I(n(b), I(a, n(b)))), q)
                else: imp_ = ap(s, th(s, 'efq', A=a, B=n(b)), p)
                return ap(s, th(s, 'out', A=a, B=b), imp_)
            body = ap(s, ap(s, th(s, 'in', A=a, B=b), H(g)), p)      # g |- ~b
            gimp = lam(s, g, body)
            return ap(s, th(s, 'cp', A=g, B=n(b)), gimp, ap(s, th(s, 'dni', A=b), q))
        return go(f)
    def elim(i, v):
        if i == len(ls): return row(v)
        p = ls[i]
        a = lam(s, p, elim(i + 1, {**v, p: 1})); b = lam(s, n(p), elim(i + 1, {**v, p: 0}))
        return ap(s, th(s, 'cases', B=p, C=f), a, b)
    r = elim(0, {}); assert s.check(r, [], {}) == f, "wrong end"
def forms(bins, un, ls, size):
    by = {0: list(ls)}
    for k in range(1, size + 1):
        by[k] = [('~', x) for x in by[k-1]] if un else []
        by[k] += [(o, x, y) for o in bins for i in range(k) for x in by[i] for y in by[k-1-i]]
    return [f for k in by for f in by[k]]
for mode, bins, un, label in (('>', ['>'], 1, "arrow and bar (long formula's signs)"), ('|', ['|'], 0, "stroke (Nicod)")):
    try:
        s = Sys(mode); lemmas(s)
        done = []
        for ls, size in (("AB", 4), ("ABC", 3)):
            ts = [f for f in forms(bins, un, ls, size) if taut(f)]
            for f in ts: prove(s, f)
            done.append("%d identical formulas in %s up to %d signs" % (len(ts), ls, size))
        J(True, "%s: proofs built and rechecked from K, S, N for %s" % (label, "; ".join(done)))
    except Exception as e:
        J(False, "%s: %s %s" % (label, type(e).__name__, str(e)[:100]))
