"""Referee's checks; no code of the first reader is imported.  Formulas: str | ('~',x) | ('>',x,y) | ('v',x,y) | ('/',x,y)."""
import itertools, os, re, sys
sys.setrecursionlimit(20000)
HERE = os.path.dirname(os.path.abspath(__file__)); n_ = 0
def J(ok, msg):
    global n_; n_ += 1; print(f"J{n_:02d} {'PASS' if ok else 'FAIL'} {msg}", flush=True)
def parse(s):
    toks = re.findall(r"->|[A-Za-z]\w*|[~/()]", s); p = [0]
    def atom():
        t = toks[p[0]]; p[0] += 1
        if t == '~': return ('~', atom())
        if t == '(':
            x = atom(); o = toks[p[0]]; p[0] += 1; y = atom(); assert toks[p[0]] == ')'; p[0] += 1
            return ({'->': '>', 'v': 'v', '/': '/'}[o], x, y)
        return t
    f = atom(); assert p[0] == len(toks), s; return f
def sub(f, m): return m.get(f, f) if isinstance(f, str) else (f[0],) + tuple(sub(x, m) for x in f[1:])
def let(f): return {f} if isinstance(f, str) else set().union(*map(let, f[1:]))
def val(f, v):
    if isinstance(f, str): return v[f]
    if f[0] == '~': return 1 - val(f[1], v)
    a, b = val(f[1], v), val(f[2], v)
    return {'>': max(1 - a, b), 'v': max(a, b), '/': 1 - a * b}[f[0]]
def taut(f):
    l = sorted(let(f)); return all(val(f, dict(zip(l, r))) for r in itertools.product((0, 1), repeat=len(l)))
I = lambda a, b: ('>', a, b); N = lambda a: ('~', a); S = lambda a, b: ('/', a, b)
A, B, C, D, E = "ABCDE"
Kf = I(A, I(B, A)); Sf = I(I(A, I(B, C)), I(I(A, B), I(A, C))); Nf = I(I(N(B), N(A)), I(A, B))
Ff = I(I(N(C), I('Q', N('P'))), I(I(C, I('Q', 'R')), I(I('P', 'Q'), I('P', 'R'))))
G = I(I(Kf, I(Ff, 'T')), I('U', 'T'))
def mp(M, m): assert M[0] == '>' and M[1] == m, "detachment"; return M[2]
def nmp(M, m): assert M[0] == '/' and M[2][0] == '/' and M[1] == m, "Nicod's rule"; return M[2][2]
pi = lambda d: S(d, S(d, d)); Sig = lambda a, b, e: S(S(e, b), S(S(a, e), S(a, e)))
nic = lambda a, b, c, d, e: S(S(a, S(b, c)), S(pi(d), Sig(a, b, e)))
def tr(f, mode):
    if isinstance(f, str): return f
    if f[0] == '~': x = tr(f[1], mode); return S(x, x) if mode == '/' else N(x)
    x, y = tr(f[1], mode), tr(f[2], mode)
    return I(x, y) if mode == '>' else ('v', N(x), y) if mode == 'v' else S(x, S(y, y))

# ---- the page's axioms, typed by me from the photographs
O = lambda a, b: ('v', a, b)
AX = {"long": ('>', [G]),
      "Lukasiewicz": ('>', [I(I(A, B), I(I(B, C), I(A, C))), I(A, I(N(A), B)), I(I(N(A), A), A)]),
      "Nicod": ('/', [nic(A, B, C, D, E)]),
      "Whitehead-Russell": ('v', [O(N(O(A, A)), A), O(N(A), O(B, A)), O(N(O(A, B)), O(B, A)), O(N(O(N(A), B)), O(N(O(C, A)), O(C, B)))])}
J(all(taut(f) for _, l in AX.values() for f in l), "the page's axioms, typed anew from the photographs, are identical")
def brs(l):
    if len(l) == 1: return [l[0]]
    return [S(x, y) for i in range(1, len(l)) for x in brs(l[:i]) for y in brs(l[i:])]
allb = [S(x, S(S(D, S(D, D)), w)) for x in brs([A, B, C]) for w in brs([E, B, S(S(A, E), S(A, E))])]
good = [f for f in allb if taut(f)]
J(len(allb) == 4 and good == [nic(A, B, C, D, E)], "r17: of the 4 bracketings left open once the long strokes are taken as main, only the one used is identical")

# ---- replay of proofs.txt from its text alone
cur = None; F = {}; bad = 0; nl = 0; got = {}
for line in open(os.path.join(HERE, "../proof/checks/proofs.txt"), encoding="utf8"):
    line = line.rstrip("\n")
    if line.startswith("=="): cur = line[3:line.index(":")]; F[cur] = {}; got[cur] = {}; continue
    m = re.match(r"\s+([KSN]) is line (\d+)$", line)
    if m: got[cur][m[1]] = F[cur][int(m[2])]; continue
    m = re.match(r"(\d+)\. (.*?)   \[(.*)\]$", line); k, f, w = int(m[1]), parse(m[2]), m[3]; nl += 1; T = F[cur]; mode, ax = AX[cur]
    if w.startswith("axiom"): ok = f in ax
    elif ", put " in w:
        a, b = w.split(", put ", 1); ok = f == sub(T[int(a)], {x.split(":=")[0]: parse(x.split(":=")[1]) for x in b.split(", ")})
    else:
        a, b = map(int, re.match(r"(\d+), detached with (\d+)$", w).groups()); M, mi = T[a], T[b]
        ok = M == {'>': I(mi, f), 'v': O(N(mi), f)}.get(mode) or (mode == '/' and M[0] == '/' and M[1] == mi and M[2][0] == '/' and M[2][2] == f)
    bad += not ok; T[k] = f
J(bad == 0 and set(F) == set(AX), f"proofs.txt read as text: each of {nl} lines follows from the page's axioms by substitution or detachment")
J(all(got[s] == {"K": tr(Kf, AX[s][0]), "S": tr(Sf, AX[s][0]), "N": tr(Nf, AX[s][0])} for s in AX), "the lines named K, S, N there are K, S, N, in all four systems")

# ---- section 1 step by step
s1 = sub(G, {'T': Kf}); K1 = I(Kf, I(Ff, Kf)); ok = s1 == I(K1, I('U', Kf)) and K1 == sub(Kf, {A: Kf, B: Ff})
s2 = sub(G, {A: Kf, B: Ff, 'T': Kf}); ok &= s2 == I(I(K1, I(Ff, Kf)), I('U', Kf))
UK = mp(s2, sub(s1, {'U': Ff})); ok &= mp(sub(UK, {'U': UK}), UK) == Kf
WF = I('W', Ff); pr = mp(sub(Kf, {A: I(Ff, WF), B: Kf}), sub(Kf, {A: Ff, B: 'W'})); u = mp(sub(G, {'T': WF}), pr)
ok &= mp(sub(mp(sub(u, {'U': Kf}), Kf), {'W': Kf}), Kf) == Ff
ok &= sub(mp(sub(Ff, {C: 'P'}), sub(Kf, {A: N('P'), B: 'Q'})), {'P': A, 'Q': B, 'R': C}) == Sf
J(ok, "section 1, steps 1-5: each exactly as stated, no further premise")
def inst(f, s, m=None):
    m = {} if m is None else m
    if isinstance(s, str): return m.setdefault(s, f) == f
    return not isinstance(f, str) and f[0] == s[0] and all(inst(x, y, m) for x, y in zip(f[1:], s[1:]))
f6 = sub(Ff, {C: B, 'R': B, 'P': A, 'Q': Kf})
J(not inst(I(A, Kf), Kf) and mp(sub(Kf, {A: Kf, B: A}), Kf) == I(A, Kf) and f6[2][1] == sub(Kf, {A: B, B: Kf}) and f6[2][2] == I(I(A, Kf), I(A, B)),
  "section 1, step 6: B->(t->B) is a case of K; A->t is not (t = K), but K and one detachment with t give it")

# ---- section 2, steps 1-5
def r1(p, w): _, x, (_, y, z) = p; return nmp(nic(x, y, z, D, w), p)
ax = nic(A, B, C, D, E); P0 = S(A, S(B, C)); W = 'W'; V = 'V'
def r2(p, d):   # V/(P/W) gives (W/pi)/V, made only of the axiom and the rule
    _, v, (_, q, w) = p; _, a, (_, b, c) = q
    return nmp(r1(r1(nic(a, b, c, d, E), w), v), p)
def three(p, d, e): _, a, (_, b, c) = p; return r2(nic(a, b, c, 'q', e), d)
ok = r1(S('X', S('Y', 'Z')), W) == S(S(W, 'Y'), S(S('X', W), S('X', W)))
ok &= three(P0, D, E) == S(S(Sig(A, B, E), pi(D)), P0)
def four(sg, d1, d, e): p = S(P0, S(sg, pi(d1))); return r2(three(p, d, e), d), S(S(S(sg, pi(d1)), pi(d)), S(Sig(P0, sg, e), pi(d)))
x, y = four('Z', 'H', D, E); ok &= x == y
sg = Sig(D, D, E); five = three(pi(D), 'H', E); big = four(sg, 'H', D, E)[0]
ok &= five == S(S(sg, pi('H')), pi(D)) and nmp(big, five) == pi(D)
J(ok, "section 2, steps 1-5 as stated, with Sigma_1 := (E/D)/((D/E)/(D/E)): D/(D/D) comes out")
J(not taut(S(S('Z', pi('H')), pi(D))) and taut(five), "section 2, step 5: with 'any' Sigma_1 the minor premise is not even identical; it needs the Sigma that belongs to pi(D)")
nn = lambda x: S(x, x); im = lambda x, y: S(x, nn(y))
s7 = im(P0, im(S(E, B), S(A, E))); s8 = [im(nn(A), S(A, B)), im(nn(B), S(A, B)), im(A, nn(nn(A)))]
J(r1(pi(D), W) == S(S(W, D), S(S(D, W), S(D, W))) and s7[2][1] == Sig(A, B, E) and all(map(taut, s8)) and
  sub(s8[0], {A: nn(A), B: nn(B)}) == im(nn(nn(A)), im(nn(A), B)) and S(nn(nn(A)), nn(A)) == im(im(nn(A), A), A),
  "section 2, steps 6-8: rule (i) on 5 is the exchange, the axiom's Sigma is (E/B)->(A/E), third of Lukasiewicz is 5 for ~A turned round, second is a case of ~A->(A/B) after A->~~A")

# ---- 4(a) as worded
J(sub(A, {A: B}) == B and not taut(I(A, B)), "4(a) as worded fails: B follows from A by substitution, A->B is not identical")
def mats(ax, rule_ok):
    for cells in itertools.product(range(3), repeat=9):
        t = (cells[:3], cells[3:6], cells[6:])
        for des in ((2,), (1, 2)):
            if rule_ok(t, des): yield t, des
def ev(f, t, v): return v[f] if isinstance(f, str) else t[ev(f[1], t, v)][ev(f[2], t, v)]
def holds(f, t, des):
    l = sorted(let(f)); return all(ev(f, t, dict(zip(l, r))) in des for r in itertools.product(range(3), repeat=len(l)))
def nsound(t, des): return not any(x in des and t[x][t[y][z]] in des and z not in des for x in range(3) for y in range(3) for z in range(3))
KS = [tr(Kf, '/'), tr(Sf, '/')]; want = im(P0, im(A, C)); cnt = 0; brk = 0
for t, des in mats(None, nsound):
    if holds(ax, t, des):
        cnt += 1; brk += not all(holds(f, t, des) for f in KS + [tr(Nf, '/'), want])
T4 = ((1, 3, 3, 2), (3, 0, 3, 2), (1, 0, 3, 3), (1, 0, 3, 2)); R4 = range(4)    # designated value 3; found by a search
def h4(f): l = sorted(let(f)); return all(ev(f, T4, dict(zip(l, r))) == 3 for r in itertools.product(R4, repeat=len(l)))
snd = all(z == 3 or T4[3][T4[y][z]] != 3 for y in R4 for z in R4)
J(snd and all(map(h4, KS)) and not h4(want), "4(a), Nicod: K, S and his rule X, X/(Y/Z) : Z do not give (A/(B/C))->(A->C), which the induction needs for a detachment with Y other than Z (a table of 4 values)")
J(brk == 0 and cnt > 0, f"attempt to break Nicod: all 3-valued tables closed under his rule; {cnt} satisfy the axiom, all of them satisfy K, S, N")

# ---- attempt to break the long formula: all 3-valued tables for ->, ~
def ev2(f, t, g, v):
    if isinstance(f, str): return v[f]
    if f[0] == '~': return g[ev2(f[1], t, g, v)]
    return t[ev2(f[1], t, g, v)][ev2(f[2], t, g, v)]
def vals(f, t, g):
    l = sorted(let(f)); return {ev2(f, t, g, dict(zip(l, r))) for r in itertools.product(range(3), repeat=len(l))}
def hG(t, g, des):    # K, F, T, U have no letter in common, so the values of K and F may be taken separately
    if any(t[t[k][t[f][x]]][t[u][x]] not in des for k in (t[0][t[0][0]],) for f in (ev2(Ff, t, g, dict.fromkeys(let(Ff), 0)),) for x in range(3) for u in range(3)): return False
    ks, fs = vals(Kf, t, g), vals(Ff, t, g)
    return all(t[t[k][t[f][x]]][t[u][x]] in des for k in ks for f in fs for x in range(3) for u in range(3))
def h2(f, t, g, des):
    l = sorted(let(f)); return all(ev2(f, t, g, dict(zip(l, r))) in des for r in itertools.product(range(3), repeat=len(l)))
tot = sat = brk = 0
for des in ((2,), (1, 2)):
    for cells in itertools.product(range(3), repeat=9):
        t = (cells[:3], cells[3:6], cells[6:])
        if any(t[x][y] in des for x in des for y in range(3) if y not in des): continue
        for g in itertools.product(range(3), repeat=3):
            tot += 1
            if hG(t, g, des):
                sat += 1; brk += not all(h2(f, t, g, des) for f in (Kf, Sf, Nf, Ff))
J(brk == 0 and sat > 0, f"attempt to break the long formula: of {tot} three-valued tables closed under detachment {sat} satisfy it, all of them satisfy K, F, S, N")

# ---- section 4 repaired: from hypotheses only detachment, theorems of K, S, N put in ready; own program
# term: (formula, kind, x, y): kind 'h' hypothesis, 'a' instance of K/S/N, 'm' detachment
def axm(s, **m): return (sub({'K': Kf, 'S': Sf, 'N': Nf}[s], m), 'a', s, m)
def H(f): return (f, 'h', None, None)
def dm(M, *ms):
    for m in ms: M = (mp(M[0], m[0]), 'm', M, m)
    return M
def dd(h, t):
    memo = {}; um = {}
    def uses(t):
        if id(t) not in um: um[id(t)] = (t[1] == 'h' and t[0] == h) or (t[1] == 'm' and (uses(t[2]) or uses(t[3])))
        return um[id(t)]
    def go(t):
        if id(t) in memo: return memo[id(t)]
        f = t[0]
        if not uses(t): r = dm(axm('K', A=f, B=h), t)
        elif t[1] == 'h':
            r = dm(axm('S', A=h, B=I(h, h), C=h), axm('K', A=h, B=I(h, h)), axm('K', A=h, B=h))
        else: r = dm(axm('S', A=h, B=t[3][0], C=f), go(t[2]), go(t[3]))
        memo[id(t)] = r; return r
    return go(t)
def check(t, goal):     # own replay: only instances of K, S, N and detachment, no hypothesis left
    seen = set(); st = [t]
    while st:
        x = st.pop()
        if id(x) in seen: continue
        seen.add(id(x))
        if x[1] == 'a': assert inst(x[0], {'K': Kf, 'S': Sf, 'N': Nf}[x[2]])
        else: assert x[1] == 'm' and x[2][0] == I(x[3][0], x[0]); st += [x[2], x[3]]
    return t[0] == goal
def efq(a, b): return dd(N(a), dm(axm('N', A=a, B=b), dm(axm('K', A=N(a), B=N(b)), H(N(a)))))
def dne(a): h = N(N(a)); return dd(h, dm(axm('N', A=h, B=a), dm(efq(N(a), N(h)), H(h)), H(h)))
def dni(a): return dm(axm('N', A=a, B=N(N(a))), dne(N(a)))
def contra(a, b): return dd(I(a, b), dm(axm('N', A=N(b), B=N(a)), dd(N(N(a)), dm(dni(b), dm(H(I(a, b)), dm(dne(a), H(N(N(a)))))))))
def cases(p, f):
    c = dm(H(I(N(p), f)), dm(contra(p, f), H(I(p, f)), H(N(f)))); k = I(p, p)
    return dd(I(p, f), dd(I(N(p), f), dm(axm('N', A=k, B=f), dd(N(f), dm(efq(f, N(k)), H(N(f)), c)), dd(p, H(p)))))
T = {}
T['efq'] = efq(A, B); T['KB'] = axm('K', A=B, B=A); T['dni'] = dni(A); T['cases'] = cases(A, B)
ng = N(I(A, B)); T['nimp'] = dd(A, dd(N(B), dm(contra(I(A, B), B), dd(I(A, B), dm(H(I(A, B)), H(A))), H(N(B)))))
ok = check(T['efq'], I(N(A), I(A, B))) and check(T['dni'], I(A, N(N(A)))) and check(T['nimp'], I(A, I(N(B), ng))) and check(T['cases'], I(I(A, B), I(I(N(A), B), B)))
J(ok, "4(a)-(b) repaired (detachment only, theorems ready-made): the lemmas efq, X->~~X, X,~Y : ~(X->Y), proof by cases come out of K, S, N by my own program")
def kal(f):
    l = sorted(let(f))
    def row(g, v):
        if isinstance(g, str): return H(g if v[g] else N(g))
        if g[0] == '~': r = row(g[1], v); return dm(dni(g[1]), r) if val(g[1], v) else r
        x, y = g[1:]
        if not val(x, v): return dm(efq(x, y), row(x, v))
        if val(y, v): return dm(axm('K', A=y, B=x), row(y, v))
        z = dd(I(x, y), dm(H(I(x, y)), row(x, v)))
        return dm(contra(I(x, y), y), z, row(y, v))
    def el(i, v):
        if i == len(l): return row(f, v)
        p = l[i]; return dm(cases(p, f), dd(p, el(i + 1, {**v, p: 1})), dd(N(p), el(i + 1, {**v, p: 0})))
    return el(0, {})
def forms(L, k, mode):
    by = [list(L)]
    for i in range(1, k + 1):
        by.append(([N(x) for x in by[-1]] if mode != '/' else []) + [(mode, x, y) for j in range(i) for x in by[j] for y in by[i - 1 - j]])
    return [f for b in by for f in b]
fs = [f for f in forms("AB", 3, '>') if taut(f)] + [f for f in forms("ABC", 3, '>') if len(let(f)) == 3 and taut(f)] + [f for f in (AX["Lukasiewicz"][1] + [Sf, Ff])]
J(all(check(kal(f), f) for f in fs), f"4(c)-(d) repaired and carried out by my own program from K, S, N: {len(fs)} identical formulas")
c = [(len(x), sum(map(taut, x))) for x in (forms("AB", 4, '>'), forms("AB", 4, 'v'), forms("AB", 5, '/'))]
J(c == [(1514, 466), (1514, 440), (3238, 192)], f"the first reader's lists in K13-K17 are complete: {c}")
