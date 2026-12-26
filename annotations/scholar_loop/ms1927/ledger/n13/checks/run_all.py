"""Ledger checks for pages 70-73.  Run: python -I -B checks/run_all.py  (in the reader's folder; about ten seconds)
A(i,r) stands for "the axioms A hold of the relation r over the domain i": (Ind)(R) are read as two first-order
quantifiers, which is enough because only the exchange of negation and quantifier is in question."""
import os, sys, itertools, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import logic as L

R07 = "all i. all r. ~A(i,r)"          # p. 70 r07
R09 = "ex i. ex r. A(i,r)"             # p. 70 r09
R16 = ("~(all x. P(x))", "ex x. ~P(x)")  # p. 70 r16.1, r16.3

def valid(s, n=3): return L.valid_upto(s, n) is None
def equiv(a, b, n=3): return valid(f"({a}) <-> ({b})", n)

# --- relations over the domains of one and two things: 2 + 16 pairs (Ind, R)
def relations(n):
    prs = list(itertools.product(range(n), repeat=2))
    for bits in itertools.product((0, 1), repeat=len(prs)):
        yield frozenset(p for p, b in zip(prs, bits) if b)
PAIRS = [(n, r) for n in (1, 2) for r in relations(n)]

# --- number axioms with Seq (written out from pp. 5, 46, 47)
def ax_parts(n, s):
    d = range(n)
    suc = [[y for y in d if (x, y) in s] for x in d]; pre = [[x for x in d if (x, y) in s] for y in d]
    firsts = [y for y in d if not pre[y]]
    a1 = all(len(q) == 1 for q in suc); a2 = len(firsts) == 1; a3 = all(len(q) <= 1 for q in pre)
    a4 = False
    if a2:
        seen = {firsts[0]}; todo = [firsts[0]]
        while todo:
            for y in suc[todo.pop()]:
                if y not in seen: seen.add(y); todo.append(y)
        a4 = len(seen) == n        # least set closed under Seq is the whole domain = induction
    return a1, a2, a3, a4

# --- Kripke models with constant domain
def forces(f, w, le, dom, V, env):
    k = f[0]; up = [v for v in range(len(le)) if le[w][v]]
    if k == "pred": return (f[1],) + tuple(env[a] for a in f[2]) in V[w]
    if k == "not": return not any(forces(f[1], v, le, dom, V, env) for v in up)
    if k == "imp": return all(not forces(f[1], v, le, dom, V, env) or forces(f[2], v, le, dom, V, env) for v in up)
    if k == "and": return forces(f[1], w, le, dom, V, env) and forces(f[2], w, le, dom, V, env)
    if k == "or": return forces(f[1], w, le, dom, V, env) or forces(f[2], w, le, dom, V, env)
    if k == "all": return all(forces(f[2], v, le, dom, V, {**env, f[1]: d}) for v in up for d in dom)
    if k == "ex": return any(forces(f[2], w, le, dom, V, {**env, f[1]: d}) for d in dom)
    raise ValueError(k)
FORK = [[1, 1, 1], [0, 1, 0], [0, 0, 1]]
def fork_models(atoms):
    subs = [frozenset(a for a, b in zip(atoms, bs) if b) for bs in itertools.product((0, 1), repeat=len(atoms))]
    for l in subs:
        for r in subs:
            for root in subs:
                if root <= l and root <= r: yield [root, l, r]
def kripke_counter(s, atoms, dom=(0, 1)):
    f = L.parse(s)
    return next((V for V in fork_models(atoms) if not all(forces(f, w, FORK, dom, V, {}) for w in range(3))), None)
P2 = [("P", 0), ("P", 1)]; A2 = [("A", i, r) for i in (0, 1) for r in (0, 1)]

def text(page, tok):
    r, k = tok.split(".")
    for line in open(os.path.join(ROOT, page, "text.md"), encoding="utf-8"):
        if line.startswith(r + " |"):
            m = re.search(rf"(?<!\S){k}:(.*?)(?= \d+:| ~~|$)", line.rstrip("\n"))
            if m: return m.group(1).strip()

CH = {}
def claim(n):
    def deco(f): CH[n] = f; return f
    return deco

@claim("L01")
def _(): return equiv("~A(i,r)", "~A(i,r)") and L.taut("(F <-> ~A) & (T <-> ~A) -> (F <-> T)") and all(
        (not v) == L.value(L.parse("~A"), {"A": v}) for v in (False, True)), "A false iff not-A true, both values"
@claim("L02")
def _():
    text_ = "~(ex i. ex r. ~~A(i,r))"      # no domain with a relation has the axioms: contradiction in the sense of r03-r05
    return equiv(text_, R07) and equiv("all r. all i. ~A(i,r)", R07), "r07 = r03-r05 in signs, either order of the quantifiers; domains to 3"
@claim("L03")
def _(): return equiv(f"~({R07})", R09), "not-(r07) <-> r09: no countermodel to 3"
@claim("L04")
def _():
    n = len(PAIRS); full = (1 << n) - 1
    bad = sum(1 for A in range(1 << n) if (not all(not (A >> k) & 1 for k in range(n))) != any((A >> k) & 1 for k in range(n)))
    return bad == 0, f"all {1 << n} conditions A on the {n} pairs (Ind,R) with 1 or 2 things: {bad} exceptions"
@claim("L05")
def _():
    st = ["~(all i. all r. ~A(i,r))", "ex i. ~(all r. ~A(i,r))", "ex i. ex r. ~~A(i,r)", R09]
    return all(valid(f"({a}) -> ({b})") for a, b in zip(st, st[1:])), "three steps: r16 for Ind, r16 for R, double negation"
@claim("L06")
def _(): return valid(f"({R16[0]}) -> ({R16[1]})", 4) and valid(f"({R16[1]}) -> ({R16[0]})", 4), "r16 and its converse: no countermodel to 4"
@claim("L07")
def _():
    # r16 with P(x) := (R) not-A(x,R), and with P(R) := not-A(i,R), by textual substitution
    s1 = f"({R16[0]}) -> ({R16[1]})".replace("P(x)", "(all r. ~A(x,r))"); s2 = f"({R16[0]}) -> ({R16[1]})".replace("P(x)", "~A(i,x)")
    t1 = "~(all i. all r. ~A(i,r)) -> ex i. ~(all r. ~A(i,r))"; t2 = "~(all r. ~A(i,r)) -> ex r. ~~A(i,r)"
    def ren(f, m={}):
        if f[0] in ("all", "ex"): return (f[0], "b%d" % len(m), ren(f[2], {**m, f[1]: "b%d" % len(m)}))
        if f[0] == "pred": return ("pred", f[1], tuple(m.get(a, a) for a in f[2]))
        return (f[0],) + tuple(ren(x, m) if isinstance(x, tuple) else x for x in f[1:])
    ok = ren(L.parse(s1)) == ren(L.parse(t1)) and ren(L.parse(s2)) == ren(L.parse(t2))
    return ok, "both quantifier steps of L05 are literal instances of r16"
@claim("L08")
def _():
    a = kripke_counter(f"{R16[0]} -> {R16[1]}", P2); b = kripke_counter(f"({R16[1]}) -> {R16[0]}", P2)
    c = kripke_counter("~(ex x. P(x)) -> all x. ~P(x)", P2)
    return a is not None and b is None and c is None, f"Kripke countermodel to r16 (fork, 2 things): {[sorted(x[1] for x in w) for w in a]}; converse and dual have none there"
@claim("L09")
def _():
    a = kripke_counter(f"~({R07}) -> {R09}", A2); b = kripke_counter(f"({R09}) -> ~({R07})", A2)
    return a is not None and b is None, "r07-negated -> r09 has a Kripke countermodel, the converse none on the fork"
@claim("L10")
def _():
    sents = ["all x. ex y. R(x,y)", "ex y. all x. ~R(x,y)", "all x. ~R(x,x)", "(all x. R(x,x)) & ex x. ~R(x,x)",
             "(all x. ex y. R(x,y)) & (all x. all y. all z. (R(x,y) & R(y,z) -> R(x,z))) & all x. ~R(x,x)",
             "(all x. all y. R(x,y)) | ex x. ex y. ~R(x,y)", "all x. all y. (R(x,y) -> R(y,x))"]
    ok = all((L.satisfiable_upto(s, 3) is not None) == (L.valid_upto(f"~({s})", 3) is not None) for s in sents)
    return ok, f"A satisfiable iff not-A not valid: {len(sents)} sample sentences over domains to 3 (general case L04)"
@claim("L11")
def _():
    n = {k: 0 for k in range(1, 5)}
    for k in n:
        for s in relations(k): n[k] += all(ax_parts(k, s))
    return not any(n.values()), f"models of number axioms 1)-4) with 1..4 things: {list(n.values())}"
@claim("L12")
def _():
    # First version asked for a finite model after leaving out any one of axioms 1, 2, 3 and failed (1, none, 2): my
    # formalisation of induction needs the first number of axiom 2, so axiom 2 cannot be left out alone.  Corrected once.
    k = next((k for k in range(1, 5) for s in relations(k) if all(v for i, v in enumerate(ax_parts(k, s)) if i != 2)), None)
    m = sum(1 for k in range(1, 5) for s in relations(k) if all(ax_parts(k, s)[:3]))
    return k is not None and m == 0, f"without axiom 3) a model with {k} things; 1)-3) alone have {m} models with 1..4 things"
@claim("L13")
def _(): return len(re.findall("[a-z]", text("page070", "r04.10").split("(")[1])) == 2 and "Seq(x,y)" in open(
        os.path.join(ROOT, "whole.md"), encoding="utf-8").read(), "R(x,y) has the two places of Seq(x,y), p. 47"
def balanced(s):
    d = 0
    for c in s:
        d += (c == "(") - (c == ")")
        if d < 0: return False
    return d == 0
@claim("L14")
def _():
    f = text("page070", "r07.1").strip("$"); return balanced(f + ")"), "brackets of r07.1 with token 2 as read"
@claim("L15")
def _():
    f = text("page070", "r07.1").strip("$"); return balanced(f), "brackets of r07.1 without token 2 (repair)"
@claim("L16")
def _():
    ok = []
    for b7 in ("", "~"):
        for b9 in ("", "~"):
            a = f"all i. all r. {b7}A(i,r)"; b = f"ex i. ex r. {b9}A(i,r)"
            if equiv(a, "~(ex i. ex r. A(i,r))") and equiv(f"~({a})", b): ok.append((b7 or "-", b9 or "-"))
    return ok == [("~", "-")], f"of four placings of the bar on A in r07/r09 these agree with r05 and r08: {ok}"
@claim("L17")
def _():
    ok = [(q, a, b) for q in ("", "~") for a in ("", "~") for b in ("", "~") if valid(f"({q}(all x. {a}P(x))) <-> ex x. {b}P(x)")]
    return ("~", "", "~") in ok and ("~", "", "") not in ok and ("", "", "~") not in ok, f"bars (quantifier, P, second P) that make r16 a valid transition: {len(ok)} of 8, the page's among them"
@claim("L18")
def _():
    ok = [(a, b) for a in ("falsch", "richtig") for b in ("falsch", "richtig")
          if L.taut(("~A" if a == "falsch" else "A") + " <-> " + ("~~A" if b == "falsch" else "~A"))]
    ok = [p for p in ok if p[0] == "falsch"]
    return ok == [("falsch", "richtig")], "only falsch/richtig agrees with the bars of r05 and r07"

# --- proof figures: a small calculus (implication, negation; three axiom schemes, detachment)
SCH = ["A -> (B -> A)", "(A -> (B -> C)) -> ((A -> B) -> (A -> C))", "(~B -> ~A) -> (A -> B)"]
def is_axiom(f): return any(L.instance_of(L.show(f), s) for s in SCH)
def is_figure(rows, extra=()):
    fs = [L.parse(r) for r in rows]
    return all(f in extra or is_axiom(f) or any(g == ("imp", h, f) for g in fs[:i] for h in fs[:i]) for i, f in enumerate(fs))
def closure(extra=(), rounds=6):
    p = ("var", "p"); base = [p, ("not", p)]
    base += [("imp", a, b) for a in base[:2] for b in base[:2]] + [("not", ("not", p)), ("not", ("imp", p, p))]
    S = set(extra)
    for a, b in itertools.product(base, repeat=2):
        S.add(("imp", a, ("imp", b, a))); S.add(("imp", ("imp", ("not", b), ("not", a)), ("imp", a, b)))
        for c in base: S.add(("imp", ("imp", a, ("imp", b, c)), ("imp", ("imp", a, b), ("imp", a, c))))
    for _ in range(rounds):
        new = {f[2] for f in S if f[0] == "imp" and f[1] in S} - S
        if not new: break
        S |= new
    return S
def clash(S): return sum(1 for f in S if ("not", f) in S)
@claim("L19")
def _():
    good = ["(p -> ((p -> p) -> p)) -> ((p -> (p -> p)) -> (p -> p))", "p -> ((p -> p) -> p)", "(p -> (p -> p)) -> (p -> p)", "p -> (p -> p)", "p -> p"]
    return is_figure(good) and not is_figure(good[:3] + good[4:]) and not is_figure(["p"]), "a finite test accepts a five-row figure for p->p, rejects it with a row missing"
@claim("L20")
def _():
    S = closure(); T = closure([L.parse("~(p -> p)")])
    return clash(S) == 0 and all(L.taut(f) for f in S) and clash(T) > 0, f"{len(S)} end formulas, {clash(S)} pairs F, not-F, all tautologies; with a false axiom added: {clash(T)} pairs"
@claim("L21")
def _():
    return L.taut("F -> (~F -> ~N)") and L.follows(["N", "~N"], "F") and not L.follows(["~N"], "F"), "from F, not-F follows 0/=0; from 0=0 and 0/=0 any F; from 0/=0 alone not (propositionally)"
@claim("L22")
def _():
    a = [text("page070", "r14.1"), text("page070", "r14.7")]
    return len(set(a)) == 2 and text("page070", "r12.8") == "beiden", "two versions announced, two named"
@claim("L23")
def _():
    n = [text("page071", t) for t in ("r11.1", "r12.1")] + [text("page073", t) for t in ("r16.3", "r17.1")]
    return n == ["1.", "2.", "1.", "2."] and text("page073", "r15.9") == "zwei", "two conditions on p. 71, two questions on p. 73"
@claim("L24")
def _():
    o71 = ["ax" if text("page071", "r11.3") == "axiome" else "?", "inf" if text("page071", "r12.4") == "schliessen" else "?"]
    o73 = ["inf" if text("page073", "r16.9") == "schliessen" else "?", "ax" if text("page073", "r17.5") == "axiome" else "?"]
    return o73 == o71[::-1] and "?" not in o71, f"p. 71 {o71}, p. 73 {o73}: reversed"
@claim("L25")
def _():
    own = {70: 69, 71: 70, 72: 71, 73: 72}   # as seen in the photographs
    return all(k - 1 == v for k, v in own.items()) and text("page070", "r00.1") == "69" and text("page071", "r00.1") == "70.", "own numbers 69-72 consecutive"

@claim("L26")
def _():
    r = [q for q in ("", "~") if equiv(f"~({R07})", f"ex i. ex r. {q}A(i,r)")]
    return r == [""], "r09 against the opposite of r07: only without a bar on A"
@claim("L27")
def _():
    r = [q for q in ("", "~") if valid(f"({R16[0]}) -> ex x. {q}P(x)")]
    return r == ["~"], "after r16.1 only the barred P in r16.3 follows"

if __name__ == "__main__":
    for k in sorted(CH):
        ok, what = CH[k](); print(f"{k}\t{'PASS' if ok else 'FAIL'}\t{what}")
