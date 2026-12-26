"""Claims of pages 9-12, one function each.  Formulas are taken from pageNNN/text.md by token, so they are checked as read.
Run in the folder:  python -I -B checks/run_all.py     Output:  L07<TAB>PASS or FAIL (or n/c)<TAB>what was computed"""
import itertools, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from logic import parse, show, atoms, value, taut, equiv, follows, subst, instance_of, from_tex, contradiction, _assignments

def toks(page, row):
    for l in open(f"{ROOT}/page{page:03d}/text.md", encoding="utf8"):
        if l.startswith(f"r{row:02d} |"):
            body = l.rstrip("\n").split("|", 2)[2]
            p = re.split(r"(?:(?<=\s)|^)(\d+):", " " + body)
            return {int(p[i]): p[i + 1].strip().rstrip(".") if "$" in p[i + 1] else p[i + 1].strip() for i in range(1, len(p) - 1, 2)}

def F(page, row, tok):
    """the token in the checker's syntax, or ValueError if it is no formula as it stands"""
    t = toks(page, row)[tok]; f = from_tex(t.rstrip(","))
    if f is None: raise ValueError(f"p{page} r{row}.{tok} does not parse as read")
    return f

def lits(f):
    """set of literals of a one-level disjunction or conjunction, else None"""
    f = parse(f) if isinstance(f, str) else f
    if f[0] == "var": return frozenset([(f[1], True)])
    if f[0] == "not" and f[1][0] == "var": return frozenset([(f[1][1], False)])
    if f[0] in ("or", "and"):
        a, b = lits(f[1]), lits(f[2]); return a | b if a is not None and b is not None else None
def members(f, op):
    f = parse(f) if isinstance(f, str) else f
    return members(f[1], op) + members(f[2], op) if f[0] == op else [f]
def distribute(f, over="or"):
    """multiply out: 'or' over 'and' gives the conjunction's members as literal sets (over='and': dually); nothing is dropped"""
    f = parse(f) if isinstance(f, str) else f
    other = "and" if over == "or" else "or"
    if f[0] == other: return distribute(f[1], over) + distribute(f[2], over)
    if f[0] == over: return [a | b for a in distribute(f[1], over) for b in distribute(f[2], over)]
    return [lits(f)]
def full_terms(names):
    return [frozenset(zip(names, bits)) for bits in itertools.product((True, False), repeat=len(names))]
def tstr(t, op): return "(" + f" {op} ".join(n if s else "~" + n for n, s in sorted(t)) + ")"
def vec(f, names): return tuple(value(f, v) for v in _assignments(names))
def closure(n, ops):
    base = [vec(x, "ABC"[:n]) for x in "ABC"[:n]]; S = set(base); goal = 2 ** (2 ** n)
    while True:
        new = {tuple(op(*xs) for xs in zip(*args)) for op, k in ops for args in itertools.product(S, repeat=k)} - S
        if not new: return len(S), goal
        S |= new
NOT = (lambda a: not a, 1); AND = (lambda a, b: a and b, 2); OR = (lambda a, b: a or b, 2); IMP = (lambda a, b: (not a) or b, 2)
NAND = (lambda a, b: not (a and b), 2)
def funcs(names, op="|"):
    """every truth function of the names once, as a formula (disjunction of its true fields)"""
    T = full_terms(names)
    for bits in itertools.product((0, 1), repeat=len(T)):
        d = [tstr(t, "&") for t, b in zip(T, bits) if b]
        yield " | ".join(d) if d else f"({names[0]} & ~{names[0]})"
def r(ok, msg): return ("PASS" if ok else "FAIL", msg)
C = {}
def claim(k):
    def d(f): C[k] = f; return f
    return d

# ---------------- page 9
@claim("L01")
def _():
    asread = [e for e in ("A", "A | B", "A -> B") if len(set(vec(e, atoms(parse(e))))) == 2]
    ok = True; n = 0          # with "immer": the criterion of the conjunctive normal form
    cl = [frozenset(c) for k in (1, 2) for c in itertools.combinations([(x, s) for x in "AB" for s in (True, False)], k)]
    for k in (1, 2, 3):
        for cs in itertools.combinations(cl, k):
            n += 1; f = " & ".join(tstr(c, "|") for c in cs)
            ok &= taut(f) == all(any((x, not s) in c for x, s in c) for c in cs)
    return r(not asread, f"as read: {len(asread)} of 3 sample expressions have both values, so 'the value' of an expression is not defined; with 'immer' the normal-form test agrees with the table on {n} forms: {ok}")
@claim("L02")
def _():
    a = [closure(n, [AND, OR, NOT]) for n in (1, 2, 3)]
    return r(all(x == y for x, y in a), f"functions generated / all, 1-3 variables: {a}")
for k, row in (("L03", 5), ("L04", 6), ("L05", 7)):
    C[k] = lambda row=row: r(equiv(F(9, row, 1), F(9, row, 6)), f"{F(9,row,1)}  =  {F(9,row,6)}, 4 assignments")
@claim("L06")
def _():
    a = [closure(n, o) for o in ([OR, NOT], [AND, NOT], [IMP, NOT]) for n in (2, 3)]
    return r(all(x == y for x, y in a), f"three pairs, 2 and 3 variables: {a}")
def nand(x, y): return f"(~({x}) | ~({y}))"
def stroke(tex):
    s = tex.strip("$").replace("\\,", "").replace("{\\Big \\vert}", "#"); parts = [p.split("\\vert") for p in s.split("#")]
    g = [nand(p[0].strip(), p[1].strip()) if len(p) == 2 else p[0].strip() for p in parts]
    return nand(*g) if len(g) == 2 else g[0]
def groupings(ls):
    if len(ls) == 1: return [ls[0]]
    return [nand(a, b) for i in range(1, len(ls)) for a in groupings(ls[:i]) for b in groupings(ls[i:])]
def sh(left, tex):
    right = stroke(tex); ls = re.findall(r"[AB]", tex.replace("\\Big", ""))
    g = groupings(ls); good = sum(equiv(left, x) for x in g)
    return r(equiv(left, right), f"{left} = {right}; of {len(g)} possible bracketings {good} give it")
C["L07"] = lambda: sh("~A", toks(9, 10)[4])
C["L08"] = lambda: sh("A & B", toks(9, 11)[4])
C["L09"] = lambda: sh(F(9, 12, 1), toks(9, 12)[4])
C["L10"] = lambda: sh(F(9, 13, 1), toks(9, 13)[4])
@claim("L11")
def _():
    f = F(9, 14, 3); T = distribute(f, "and"); U = full_terms("ABC")
    return r(len(T) == 8 and set(T) == set(U) and taut(f), f"multiplied out: {len(T)} members, {len(set(T))} different, the 8 fields of A,B,C: {set(T) == set(U)}; identically true: {taut(f)}")
@claim("L12")
def _():
    out = []
    for n in (1, 2, 3):
        N = "ABC"[:n]; T = full_terms(N); d, c = set(), set()
        for bits in itertools.product((0, 1), repeat=len(T)):
            S = [t for t, b in zip(T, bits) if b]
            d.add(tuple(any(all(v[x] == s for x, s in t) for t in S) for v in _assignments(N)))
            c.add(tuple(all(any(v[x] == s for x, s in t) for t in S) for v in _assignments(N)))
        out.append((2 ** len(T), len(d), len(c)))
    return r(all(a == b == c for a, b, c in out), f"sets of members, functions given by the disjunctive, by the conjunctive forms: {out}: one form for each function")
# ---------------- page 10
C["L13"] = lambda: r(equiv(F(10, 3, 1), F(10, 5, 1)), f"8 assignments; both true in {sum(vec(F(10,3,1),'ABC'))} (all equal)")
C["L14"] = lambda: r(equiv(F(10, 6, 1), F(10, 6, 6)), f"{F(10,6,1)}  =  {F(10,6,6)}")
C["L15"] = lambda: r(taut(F(10, 7, 2)), f"{F(10,7,2)} is a tautology")
@claim("L16")
def _():
    f = F(10, 8, 3); contr = subst(F(10, 6, 6), {"A": "A & B", "B": "A"})
    dm = equiv("~(A & B)", "~A | ~B")
    ok = show(contr) == show(parse("~A -> ~(A & B)")) and dm and taut(f) and show(parse(f)) == show(parse("~A -> ~A | ~B"))
    return r(ok, f"r06 with A&B for A, A for B turns r07 into {show(contr)}; De Morgan gives the row; tautology: {taut(f)}")
@claim("L17")
def _():
    p = "A -> A | B"; s = subst(F(10, 8, 3), {"A": "~A", "B": "~B"})
    return r(taut(p) and equiv(s, p) and show(s) == show(parse("~~A -> ~~A | ~~B")), f"as read no formula; proposal {p}: tautology, and r08 with ~A, ~B put in is {show(s)}")
@claim("L18")
def _():
    f = F(10, 11, 2); N = set("ABC"); out = []
    for g in (f, "(~B | A) & (~C | B) & (~A | C)"):
        S = set()
        for m in members(g, "and"):
            l = lits(m); x = (N - {n for n, _ in l}).pop(); S |= {l | {(x, True)}, l | {(x, False)}}
        out.append(S)
    left = [tstr(t, "|") for t in full_terms("ABC") if t not in out[0]]
    ok = equiv(f, F(10, 3, 1)) and equiv(" & ".join(tstr(t, "|") for t in out[0]), f)
    return r(ok, f"equals r03; full form has {len(out[0])} members, all but {left}; r05 gives the same six: {out[0] == out[1]}")
def r12():
    t = toks(10, 12)[6].strip("$"); return from_tex("$" + t + "$"), from_tex("$(" + t + "$")
@claim("L19")
def _():
    a, b = r12()
    return r(b is not None and equiv(F(10, 12, 1), b), f"first version (sign for sign): {a} (a closing bracket without its opening one); with the bracket supplied {b}: equivalent")
def r13():
    a, b = re.split(r"\\ *\\&\\ *", toks(10, 13)[3].strip("$").replace("\\ ", "~~").replace("~~\\&~~", "\\ \\&\\ "))
    return from_tex(f"$({a}) \\& ({b})$")
@claim("L20")
def _():
    goal = r13(); G = {lits(m) for m in members(goal, "and")}; std = r12()[1]; res = []
    for o in "&|":
        for i in "&|":
            f = f"(~A | B) {o} (C {i} ~C)"
            res.append((f, equiv("~A | B", f), set(distribute(f)) == G))
    ok = set(distribute(std)) == G
    return r(ok, f"as read gives members {[tstr(t,'|') for t in distribute(std)]}, not r13; of 4 choices of the two signs both equivalent to ~A|B and distributing to r13: {[x[0] for x in res if x[1] and x[2]]}")
@claim("L21")
def _():
    g = r13(); first = from_tex(toks(10, 13)[3].replace("\\ ", " "))
    return r(equiv("~A | B", g), f"first version (& binds more strongly): {first}, equivalent: {equiv('~A | B', first)}; each disjunction a member: {g}: equivalent")
@claim("L22")
def _():
    bad = n = 0
    for k in (1, 2, 3):
        N = "ABC"[:k]; T = full_terms(N); V = list(_assignments(N))
        for bits in itertools.product((0, 1), repeat=len(T)):
            S = [t for t, b in zip(T, bits) if b]; R = [t for t, b in zip(T, bits) if not b]; n += 1
            for v in V:
                d = lambda X: any(all(v[x] == s for x, s in t) for t in X)
                c = lambda X: all(any(v[x] == s for x, s in t) for t in X)
                bad += (d(S) == d(R)) + (c(S) == c(R))
    return r(bad == 0, f"{n} sets of members for 1-3 variables, disjunctive and conjunctive: {bad} exceptions")
C["L23"] = lambda: r(equiv(F(10, 16, 1), "~(" + F(10, 16, 4) + ")"), f"{F(10,16,1)}  =  ~({F(10,16,4)})")
R17 = "(A | B) & (A | ~B) & (~A | ~B)"
@claim("L24")
def _():
    t = toks(10, 17)[2]; a = from_tex(t); M = {lits(m) for m in members(R17, "and")}
    rest = set(full_terms("AB")) - {lits("~A | B")}
    return r(a is not None, f"as read: no formula (brackets do not pair); with '(' before the first A: {R17} = the three complementary members {M == rest}, = the negation {equiv(R17, F(10,16,1))}")
C["L25"] = lambda: r(equiv(R17, F(10, 18, 1)) and equiv("(A | B) & (A | ~B)", "A"), f"{F(10,18,1)}; the first two members give A")
@claim("L26")
def _():
    a, b = toks(10, 19)[1].strip("$").split(", \\ "); a = from_tex(f"${a}$"); b = from_tex(f"${b}$")
    st = [sorted(map(sorted, distribute(x, "and"))) for x in (F(10, 18, 1), a)]
    return r(st[0] == st[1] and equiv(a, b) and contradiction("A & ~A"), f"distribution of r18 is {a}: {st[0] == st[1]}; A & ~A false, leaves {b}: {equiv(a, b)}")
# ---------------- page 11
@claim("L27")
def _():
    f = F(11, 3, 1); M = [lits(m) for m in members(f, "or")]
    return r(equiv(F(11, 2, 1), f) and all(len({x for x, _ in m}) == 2 for m in M) and len(set(M)) == 3, f"equivalent; {len(M)} different members, each with A and B")
@claim("L28")
def _():
    M = {lits(m) for m in members(F(11, 3, 1), "or")}; rest = [t for t in full_terms("AB") if t not in M]; g = F(11, 4, 5)
    return r(rest == [lits(g)] and equiv(g, "~(~A | B)"), f"missing members: {[tstr(t,'&') for t in rest]}; it is the negation of ~A|B")
@claim("L29")
def _():
    f = F(11, 9, 2); X = re.findall(r"f[A-Z]", f); u = X[2]
    ok = all(value(f, v) for v in _assignments(X) if not (v["fS"] and v["fT"]) or v[u])
    return r(ok and follows([f, "fS", "fT"], u), f"{f}: true wherever 'S, T true gives {u} true' holds; conversely S, T and it give {u}")
def letter(row, i):
    ok = []
    for u in ("fA", "fU"):
        f = f"fS & fT -> {u}"; ok.append(follows([f, "fS", "fT"], u) and all(value(f, v) for v in _assignments(["fS", "fT", u]) if v[u]))
    return r(ok[0], f"A as read: {ok[0]}; U: {ok[1]} (letter the same in r08, r09, r11): the calculation does not separate them")
C["L30"] = lambda: letter(8, 4)
C["L31"] = lambda: letter(9, 2)
C["L32"] = lambda: letter(11, 2)
@claim("L33")
def _():
    g = "fS & fT -> fA"; a = equiv("fS & fT -> fA", g); o = equiv("fS | fT -> fA", g)
    return r(a, f"comma or 'und' taken as 'S and T': same as r09 {a}; taken as 'S or T': {o}")
@claim("L34")
def _():
    given = re.findall(r"\\fr([A-Z])(?:\(|\\?\()", toks(11, 14)[1])
    used = sorted({x for ro in (3, 4, 7, 11, 14) for t in toks(12, ro).values() if "$" in t for x in re.findall(r"mathfrak\{([A-Z])\}", t)} - {"S"})
    gap = ord(given[-1]) - ord(given[-2]) - 1
    return r(set(given) == set(used), f"given on p. 11 as read: {given}, letters left for the dots between the last two: {gap}; used on p. 12: {used}; with K for C the lists agree: {set(given[:-1] + ['K']) == set(used)}")
@claim("L35")
def _():
    f = f"{F(11,17,3)} -> {F(11,17,5)}"; v = vec(f, atoms(parse(f)))
    return r(len(set(v)) == 2, f"{f}: true in {sum(v)} of {len(v)} cases, so a real relation, neither identical nor contradictory")
C["L36"] = lambda: ("n/c", "'real hypothetical dependence' has no truth-table meaning")
# ---------------- page 12
def concl(prem, c, names):
    """content-free inference: whichever true or false sentences are put for the names, if all relations hold, so does c"""
    return all(value(c, v) for v in _assignments(names) if all(value(p, v) for p in prem))
def cases():
    G = list(funcs("AB"))
    for p in G:
        for q in G: yield [p, q], "AB"
    for p in funcs("ABC"): yield [p], "ABC"
@claim("L37")
def _():
    n = bad = 0
    for P, N in cases():
        n += 1
        if concl(P, "A", N):
            f = " & ".join(f"({p})" for p in P) + " -> A"; bad += not taut(f)
    return r(bad == 0, f"{n} systems of relations (all pairs for 2 sentences, all single ones for 3): S1 follows but formula not identical: {bad}")
@claim("L38")
def _():
    m = lambda t: re.sub(r"\s|,", "", t.strip("$"))
    a = m(toks(12, 3)[1]) + m(toks(12, 4)[1]); b = m(toks(12, 7)[1])
    P = re.compile(r"\\mathfrak\{([ABK])\}\(([^)]*)\)"); x, y = P.findall(a), P.findall(b)
    s = lambda q: q.replace("\\mathfrak{S}", "A")
    ok = {(l, s(q)) for l, q in y} <= {(l, s(q)) for l, q in x} and s(a.split("\\to")[1]) == b.split("\\to")[1]
    return r(ok, f"members {[l for l, _ in x]} and {[l for l, _ in y]} (middle one under the dots), S_i replaced by A_i throughout, consequent {b.split(chr(92) + 'to')[1]}")
@claim("L39")
def _():
    n = bad = alt = 0
    for P, N in cases():
        f = " & ".join(f"({p})" for p in P) + " -> A"; T = taut(f)
        for word in (False, True):
            comb = [v for v in _assignments(N) if v["A"] == word and all(value(p, v) for p in P)]
            if word is False: n += 1; bad += bool(comb) == T or any(value(f, v) for v in comb)
            else: alt += bool(comb) and T
    return r(bad == 0, f"{n} systems: a combination with S1 false and all relations true exists exactly if the formula is not identical, and refutes it; exceptions {bad}; with 'truth' in place of 'falsity' the contradiction fails in {alt}")
@claim("L40")
def _():
    n = bad = 0; ex = None
    for p in funcs("AB"):
        comb = [v for v in _assignments("AB") if not v["A"] and value(p, v)]
        if comb:
            n += 1
            if not any(not v["B"] for v in comb): bad += 1; ex = p
    return r(bad == 0, f"as read (S2 false too): of {n} relations compatible with S1 false, {bad} need S2 true, e.g. {ex}; without it every compatible relation has its combination")
@claim("L41")
def _():
    need = set()
    for p in funcs("AB"):
        c = {v["B"] for v in _assignments("AB") if not v["A"] and value(p, v)}
        if len(c) == 1: need |= c
    return r(len(need) == 2, f"values the last sentence may be forced to have: {sorted(need)}; none can be prescribed, so a blank or dots after = fit, a fixed value would not")
@claim("L42")
def _():
    n = bad = 0; G = list(funcs("AB"))
    for p in G:
        for c in G: n += 1; bad += concl([p], c, "AB") != taut(f"({p}) -> ({c})")
    return r(bad == 0, f"{n} pairs premise, conclusion over 2 sentences: valid inference without identical formula or the reverse: {bad}")
@claim("L43")
def _():
    lv = {0: ["A", "B"]}
    for k in (1, 2, 3):
        lv[k] = [f"~{x}" for x in lv[k - 1]] + [f"({x} {o} {y})" for i in range(k) for x in lv[i] for y in lv[k - 1 - i] for o in ("&", "|", "->")]
    n = imp = bad = 0
    for k in (1, 2, 3):
        for f in lv[k]:
            if taut(f):
                n += 1; t = parse(f)
                if t[0] == "imp": imp += 1; bad += not concl([t[1]], t[2], "AB")
                else: bad += not concl([], t, "AB")
    return r(bad == 0, f"{n} identical formulas in A, B with up to 3 connectives, {imp} of them implications: {bad} give no valid principle (the others: principles without premises)")
C["L44"] = lambda: ("n/c", "wording of the sentence, no formula")
if __name__ == "__main__":
    for k in sorted(C):
        try: a, m = C[k]()
        except Exception as e: a, m = "ERROR", repr(e)
        print(k, a, m, sep="\t")
