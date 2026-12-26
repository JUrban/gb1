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
# ---- the marked steps (mended.py)
import mended as M
attempt(lambda: M.step16(sysG), "1.6 as now written: A->t is no case of K for these t, t->(A->t) is, t detached; N comes out")
attempt(lambda: M.step25(sysN), "2.1-2.5 as written: (S1/pi(D1))/pi(D) with a free D1 is a case of 3 (A,B,C:=D, D:=D1); pi(D) comes out")
attempt(lambda: M.step28(sysN), "2.8 as now written, from (i), 5 and 6 only: ~A->(A/B), ~B->(A/B), A->~~A, his second, his third")
attempt(lambda: M.step4a(SY), "4(a) as now worded, its induction carried out line by line in all five systems until no premise is left; every end theorem replayed")
attempt(lambda: M.step4a_refused(sysN), "4(a): substitution in a premise and X, X/(Y/Z) / Z with Y other than Z are refused; in the referee's 5-valued table every failure has Y other than Z")
# ---- optional: run_all.py list  writes checks/proofs.txt, the proofs of K, S, N line by line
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
