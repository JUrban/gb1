import sys, os, re, itertools, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "tools")]
import logic
from kernel import *
import derive as D
n_ = 0
def K(ok, msg):
    global n_; n_ += 1; print(f"K{n_:02d} {'PASS' if ok else 'FAIL'} {msg}")
def attempt(fn, msg):
    try: r = fn(); K(bool(r), msg + (f" [{r}]" if not isinstance(r, bool) else ""))
    except Exception as e: K(False, msg + f" ({type(e).__name__}: {str(e)[:120]})")
# ---- formulas from the page
rows = dict(re.findall(r"^(r\d\d) \| [TM] \| (.*)$", open(os.path.join(HERE, "../units/c04/page016/text.md"), encoding="utf8").read(), re.M))
def plain(t):
    t = re.sub(r"(^| )\d+:", " ", t).replace("$", " ").replace("?", " ").replace("\\seq", "->").replace("\\to", "->").replace("\\{", "(").replace("\\}", ")").replace("\\vee", "|").strip()
    while "\\overline" in t: t = re.sub(r"\\overline\s*\{([^{}]*)\}", r"~(\1)", t)
    return t.rstrip(" .")
def conv(f):
    if isinstance(f, str): return f
    if f[0] in ("atom", "var"): return f[1]
    return (f[0],) + tuple(conv(x) for x in f[1:])
def P(t): return conv(logic.parse(t))
a = plain(rows["r19"]); assert a[0] == "[" and a[-1] == "]"
long_ = P((re.sub(r"->\s*$", "", a[1:-1]) + plain(rows["r22"])).replace("[", "(").replace("]", ")"))
item = P("((A -> (B -> A)) -> (((~C -> (Q -> ~P)) -> ((C -> (Q -> R)) -> ((P -> Q) -> (P -> R)))) -> T)) -> (U -> T)")
luk = [P(plain(rows["r12"].split("5:")[1])), P(plain(rows["r13"]).replace("-> ~(A) ->", "-> (~(A) ->")), P(plain(rows["r14"]))]
r20 = rows["r20"].split("2:")
wr = [P(plain(x)) for x in (rows["r18"], r20[0], r20[1], rows["r21"])]
J = lambda x, y: ("nand", x, y)
nic = J(J("A", J("B", "C")), J(J("D", J("D", "D")), J(J("E", "B"), J(J("A", "E"), J("A", "E")))))
strip = lambda t: re.sub(r"[^A-Z/]", "", t)
K(long_ == item, "r19+r22 as typed (arrow at the line break once) is the formula of R041")
K(strip(text(nic)) == strip(rows["r17"]) and taut(nic), "r17: letters and strokes as typed, brackets by stroke length; identical")
# ---- systems
I = lambda x, y: ("imp", x, y); N = lambda x: ("not", x)
KSN = lambda s: {"K": s.imp("A", s.imp("B", "A")), "S": s.imp(s.imp("A", s.imp("B", "C")), s.imp(s.imp("A", "B"), s.imp("A", "C"))), "N": s.imp(s.imp(s.neg("B"), s.neg("A")), s.imp("A", "B"))}
sysG = System("long", "imp", {"G": long_}); sysL = System("Lukasiewicz", "imp", zip(("L1", "L2", "L3"), (luk[0], luk[2], luk[1])))
sysN = System("Nicod", "nand", {"Nic": nic}); sysW = System("Whitehead-Russell", "or", zip(("T", "Add", "Pe", "Su"), wr))
sysF = System("K,S,N", "imp", {}); sysF.axioms = KSN(sysF)
def rep(s, *names):
    return "lines: " + ", ".join(f"{x} {replay(s.lem[x], s.mode, s.axioms)}" for x in names)
def doG():
    D.long_to_KSN(sysG, long_[1][1], long_[1][2][1], "U")
    assert all(sysG.lem[k].f == f for k, f in KSN(sysG).items()); return rep(sysG, "K", "F", "S", "N")
attempt(doG, "long formula alone, substitution and detachment: K, its inner formula F, S, N derived; every line replayed")
def doN():
    D.nicod_to_luk(sysN); return rep(sysN, "id", "luk1", "luk2", "luk3", "nl", "nr", "st")
attempt(doN, "Nicod's formula alone, his rule: t/(t/t), Lukasiewicz's three (X->Y = X/(Y/Y), ~X = X/X), three stroke lemmas derived")
def doN2():
    L = sysN.L; D.luk_to_KSN(sysN, lambda a, b, c: L("luk1", A=a, B=b, C=c), lambda a: L("luk2", A=a), lambda a, b: L("luk3", A=a, B=b))
    assert all(sysN.lem[k].f == f for k, f in KSN(sysN).items()); return rep(sysN, "K", "S", "N")
attempt(doN2, "Nicod: K, S, N derived in the stroke")
def doL():
    A = sysL.ax; D.luk_to_KSN(sysL, lambda a, b, c: A("L1", A=a, B=b, C=c), lambda a: A("L2", A=a), lambda a, b: A("L3", A=a, B=b))
    assert all(sysL.lem[k].f == f for k, f in KSN(sysL).items()); return rep(sysL, "K", "S", "N")
attempt(doL, "Lukasiewicz's three (r12-r14, bracket of r13 as in the ink): K, S, N derived")
def doW():
    D.wr_to_KSN(sysW); assert all(sysW.lem[k].f == f for k, f in KSN(sysW).items())
    return rep(sysW, "K", "S", "N", "ass", "orl", "orr", "ore")
attempt(doW, "Whitehead-Russell, the four of r18, r20, r21 (X->Y = ~X v Y): K, S, N, exchange law and three lemmas on v derived")
sysF.lem.update({k: sysF.ax(k) for k in "KSN"})
SY = (sysF, sysG, sysL, sysN, sysW)
for s in SY:
    def b(s=s):
        D.basics(s); names = ("DNI", "cases"); ops = {'imp': 4, 'or': 4, 'nand': 4}
        assert len(s.tab) == 4
        for t in s.tab.values(): replay(t, s.mode, s.axioms)
        return rep(s, *names) + ", 4 table lemmas"
    attempt(b, f"{s.name}: the lemmas the induction uses (double negation, proof by cases, four cases of the connective)")
# ---- the completeness procedure run on all small identical formulas
def allf(bins, un, L, size):
    by = {0: list(L)}
    for k in range(1, size + 1):
        by[k] = ([("not", x) for x in by[k-1]] if un else []) + [(o, x, y) for o in bins for i in range(k) for x in by[i] for y in by[k-1-i]]
    return [f for k in by for f in by[k]]
for s, bins, un, size in ((sysF, ["imp"], 1, 4), (sysG, ["imp"], 1, 4), (sysL, ["imp"], 1, 4), (sysN, ["nand"], 0, 5), (sysW, ["or"], 1, 4)):
    def c(s=s, bins=bins, un=un, size=size):
        fs = [f for f in allf(bins, un, "AB", size)]; ts = [f for f in fs if taut(f)]
        m = 0
        for f in ts:
            t = D.kalmar(s, f); assert t.f == f; m = max(m, replay(t, s.mode, s.axioms))
        return f"{len(ts)} identical of {len(fs)}, longest {m} lines"
    attempt(c, f"{s.name}: a proof built and replayed for every identical formula in A, B with at most {size} connectives")
# ---- the systems derive one another's formulas and Frege's six
fre = [P(plain(rows["r05"].split("4:")[1])), P(plain(rows["r06"].split("3:")[1])), P(plain(rows["r07"].split("2:")[1])), P(plain(rows["r08"]))] + [P(x) for x in plain(rows["r09"]).rstrip(". ").split(",")]
def tr(f, s):
    if isinstance(f, str): return f
    return s.neg(tr(f[1], s)) if f[0] == "not" else s.imp(tr(f[1], s), tr(f[2], s))
def cross():
    c = 0
    for s in SY:
        for f in fre + luk + [P(plain(rows["r11"].split("$")[0] + "$" + rows["r11"].split("$")[1] + "$"))]:
            t = D.kalmar(s, tr(f, s)); replay(t, s.mode, s.axioms); c += 1
    return f"{c} proofs"
attempt(cross, "Frege's six, r11 and Lukasiewicz's three proved in each of the five systems")
def longback():
    t = D.kalmar(sysF, sub(long_, {})); return f"{replay(t, 'imp', sysF.axioms)} lines"
attempt(longback, "conversely the long formula (8 letters) proved from K, S, N")
# ---- controls
def ctrl():
    bad = 0
    for f in (I("A", "B"), I(I("A", "B"), "A"), I(I("A", "B"), I("B", "A"))):
        try: D.kalmar(sysF, f)
        except AssertionError: bad += 1
    x = Thm("A", ("mp", sysF.ax("K"), sysF.ax("K")))
    try: replay(x, "imp", sysF.axioms)
    except ValueError: bad += 1
    return bad == 4
attempt(ctrl, "controls: no proof comes out for three formulas that are not identical, and a false line is refused")
# ---- the mended steps (K21-K24)
def case_of(f, s, m=None):          # is f a substitution instance of s?
    m = {} if m is None else m
    if isinstance(s, str): return m.setdefault(s, f) == f
    return not isinstance(f, str) and f[0] == s[0] and all(case_of(x, y, m) for x, y in zip(f[1:], s[1:]))
def m16():
    s = sysG; Kt = s.lem["K"]; Kf = Kt.f; t = Kf; H = I(N("B"), N("A")); ab = I("A", "B")
    At = s.mp(s.L("K", A=t, B="A"), Kt); assert At.f == I("A", t) and not case_of(At.f, Kf)
    M2 = s.L("K", A="B", B=t); assert M2.f == I("B", I(t, "B"))
    F6 = s.L("F", C="B", R="B", P="A", Q=t); M1 = I(N("B"), I(t, N("A")))
    assert F6.f == I(M1, I(M2.f, I(At.f, ab)))
    under = lambda a, b, p, q: s.mp(s.mp(s.L("S", A=a, B=b, C=s.split(s.split(p.f)[1])[1]), p), q)   # a->(b->c), a->b : a->c
    lift = lambda a, p: s.mp(s.L("K", A=p.f, B=a), p)                                                # p : a->p
    x = s.mp(s.L("S", A=N("B"), B=N("A"), C=I(t, N("A"))), lift(N("B"), s.L("K", A=N("A"), B=t)))    # H->M1
    assert x.f == I(H, M1)
    x = under(H, M1, lift(H, F6), x); x = under(H, M2.f, x, lift(H, M2)); x = under(H, At.f, x, lift(H, At))
    assert x.f == I(H, ab) == KSN(s)["N"]; return f"{replay(x, 'imp', s.axioms)} lines"
attempt(m16, "step 1.6: A->t is no case of K (t = K) but K detached with t; N built from F, K, S just as the step now says")
def m25():
    s = sysN; pi = lambda d: J(d, J(d, d)); Sg = lambda a, b, e: J(J(e, b), J(J(a, e), J(a, e)))
    ax = lambda a, b, c, d, e: s.ax("Nic", A=a, B=b, C=c, D=d, E=e)
    def r1(p, w): _, x, (_, y, z) = p.f; return s.mp(ax(x, y, z, "D", w), p)
    def r2(p, d): _, v, (_, q, w) = p.f; _, a, (_, b, c) = q; return s.mp(r1(r1(ax(a, b, c, d, "E"), w), v), p)
    def three(p, d, e): _, a, (_, b, c) = p; return r2(ax(a, b, c, "D", e), d)
    A0 = J("A", J("B", "C")); g = three(A0, "D", "E"); assert g.f == J(J(Sg("A", "B", "E"), pi("D")), A0)
    def four(sg): P1 = J(A0, J(sg, pi("H"))); r = r2(three(P1, "D", "E"), "D"); assert r.f == J(J(J(sg, pi("H")), pi("D")), J(Sg(A0, sg, "E"), pi("D"))); return r
    S1 = Sg("D", "D", "E"); minor = s.inst(g, A="D", B="D", C="D", D="H")
    assert minor.f == J(J(S1, pi("H")), pi("D"))
    r = s.mp(four(S1), minor); assert r.f == pi("D")
    loose = four("Z").f[1]; assert not case_of(loose, g.f) and not taut(loose)
    try: s.mp(four("Z"), minor); return False
    except AssertionError: pass
    return f"{replay(r, 'nand', s.axioms)} lines"
attempt(m25, "step 2.5: with S1 = (E/D)/((D/E)/(D/E)) the minor premise is step 3 with A,B,C:=D and D/(D/D) comes out; with another S1 (a letter) it is no case of 3 and not identical")
# 4(a): a derivation from hypotheses is a list of lines (formula, 'hyp') | (formula, 'thm', Thm) | (formula, 'det', major, minor)
def is_det(s, M, m, f): return M == s.imp(m, f)      # X, X->Y : Y and nothing else
seen_ = {}
def thm_ok(s, t):                    # replay, each theorem once; a substitution instance: its last line, then the theorem under it
    if t.how[0] == "sub": return t.f == sub(t.how[1].f, t.how[2]) and thm_ok(s, t.how[1])
    if id(t) not in seen_: seen_[id(t)] = (t, replay(t, s.mode, s.axioms) > 0)
    return seen_[id(t)][1]
def okd(s, hyps, d):
    for i, l in enumerate(d):
        if l[1] == "hyp": ok = l[0] in hyps
        elif l[1] == "thm": ok = l[2].f == l[0] and thm_ok(s, l[2])
        else: ok = l[1] == "det" and l[2] < i and l[3] < i and is_det(s, d[l[2]][0], d[l[3]][0], l[0])
        if not ok: return False
    return True
def deduce(s, h, d):                 # the three cases of the induction, line by line
    out, at = [], []
    def put(*l): out.append(l); return len(out) - 1
    def thm(t): return put(t.f, "thm", t)
    for l in d:
        f = l[0]
        if f == h: at.append(thm(s.L("I", A=h)))
        elif l[1] != "det": a = put(*l); at.append(put(s.imp(h, f), "det", thm(s.L("K", A=f, B=h)), a))
        else:
            x = d[l[3]][0]; b = thm(s.L("S", A=h, B=x, C=f)); c = put(s.imp(s.imp(h, x), s.imp(h, f)), "det", b, at[l[2]])
            at.append(put(s.imp(h, f), "det", c, at[l[3]]))
    return out
def m4a():
    import random
    rnd = random.Random(1); c = 0
    for s in SY:
        im = s.imp
        for _ in range(60):
            fs = ["A", "B", "C", s.neg("A"), im("A", "B"), im("B", "C"), im("A", im("B", "C")), im(s.neg("A"), "C")]
            hyps = rnd.sample(fs, 4); d = [(h, "hyp") for h in hyps]
            for _ in range(2):
                t = s.L(rnd.choice("KSN"), A=rnd.choice(fs), B=rnd.choice(fs), C=rnd.choice(fs)); d.append((t.f, "thm", t))
            for f in rnd.sample(hyps, 2): t = s.L("K", A=f, B=rnd.choice(fs)); d.append((t.f, "thm", t))
            for _ in range(2):
                n = len(d)
                for i in range(n):
                    for j in range(n):
                        M = d[i][0]
                        try: x, y = s.split(M)
                        except (AssertionError, IndexError): continue
                        if len(d) < 30 and is_det(s, M, d[j][0], y) and all(l[0] != y for l in d): d.append((y, "det", i, j))
            assert okd(s, hyps, d); left = list(hyps)
            goal = d[-1][0]; e = d
            while left:
                h = left.pop(); e = deduce(s, h, e); goal = im(h, goal); assert okd(s, left, e) and e[-1][0] == goal; c += 1
                if len(e) > 1500: break
            if not left: assert taut(goal)
    # what the old wording let in is no line of such a derivation, and the claim fails for it
    assert not okd(sysF, ["A"], [("A", "hyp"), ("B", "det", 0, 0)]) and not taut(I("A", "B"))
    X, Q = "A", J("A", J("B", "C")); assert not okd(sysN, [X, Q], [(X, "hyp"), (Q, "hyp"), ("C", "det", 1, 0)])
    return f"{c} hypotheses removed"
attempt(m4a, "step 4(a): random derivations from hypotheses in the five systems; each H removed by the three cases, result rechecked; substitution in a hypothesis and Nicod's rule with Y other than Z are refused as lines")
def m4b():
    c = 0
    for s in SY:
        assert s.lem["DNI"].f == s.imp("A", s.neg(s.neg("A"))); assert len(s.tab) == 4
        for (o, x, y), t in s.tab.items():
            F = (o, "A", "B"); v = value(F, {"A": bool(x), "B": bool(y)})
            assert t.f == s.imp("A" if x else s.neg("A"), s.imp("B" if y else s.neg("B"), F if v else s.neg(F))); replay(t, s.mode, s.axioms); c += 1
        assert s.lem["cases"].f == s.imp(s.imp("A", "C"), s.imp(s.imp(s.neg("A"), "C"), "C")); c += 2
    return f"{c} theorems"
attempt(m4b, "step 4(b): in each system the four cases are theorems X'->(Y'->Z'), with X->~~X and proof by cases likewise of the form U->V, so that detachment X, X->Y : Y uses them")
# ---- optional: run_all.py list writes checks/proofs.txt, the proofs of K, S, N line by line
if sys.argv[1:] == ["list"]:
    out = []
    for s in SY[1:]:
        num = {}
        out.append(f"== {s.name}: axioms " + "; ".join(f"{k}: {text(f)}" for k, f in s.axioms.items()))
        def go(t):
            if id(t) in num: return num[id(t)]
            r = [go(x) for x in t.how[1:] if isinstance(x, Thm)]
            w = "axiom " + t.how[1] if t.how[0] == "ax" else f"{r[0]}, detached with {r[1]}" if t.how[0] == "mp" else f"{r[0]}, put " + ", ".join(f"{k}:={text(v)}" for k, v in t.how[2].items())
            num[id(t)] = len(num) + 1; out.append(f"{len(num)}. {text(t.f)}   [{w}]"); return len(num)
        for k in "KSN": out.append(f"   {k} is line {go(s.lem[k])}")
    open(os.path.join(HERE, "proofs.txt"), "w", encoding="utf8").write("\n".join(out) + "\n")
