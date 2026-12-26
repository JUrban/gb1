"""Computed ledger for pages 5-8.  Every formula is fetched from pageNNN/text.md by its token number, so what is
tested is what the page has as read.  Usage: python -I -B checks/run_all.py  -> one line a claim."""
import os, re, sys, random, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from logic import *

ALL = list(itertools.product((True, False), repeat=2))
CHECKS = []


def claim(n):
    def d(fn):
        CHECKS.append((n, fn)); return fn
    return d


def raw(page, row, n):
    """token n of a row, untouched"""
    for l in open(f"{ROOT}/page{page:03d}/text.md", encoding="utf8"):
        if l.startswith(row + " |"):
            m = re.search(rf"(?:^|\s){n}:(.*?)(?=\s{n + 1}:|$)", l.split("|", 2)[2].rstrip("\n"))
            return m.group(1).strip()
    raise KeyError((page, row, n))


def tex(s):
    """a token (formula) in the checker's syntax; \\underline is only a mark; None if ill formed"""
    s = s.replace("\\vee", "\\lor")
    while "\\underline{" in s:
        s = re.sub(r"\\underline\{(\([^()]*\))\}", r"\1", s)
    return from_tex(s)


def tok(page, row, n):
    return tex(raw(page, row, n))


def toks(page, row, n):
    """a token that is a list of formulas separated by commas"""
    s = raw(page, row, n).strip("$").replace("\\,", " ").replace("\\ ", " ")
    return [tex("$" + p.strip() + "$") for p in s.split(",") if p.strip()]


def eqv(*fs):
    """all well formed and pairwise the same truth function"""
    return all(f is not None for f in fs) and all(equiv(fs[0], f) for f in fs[1:])


def members(f, op):
    f = parse(f) if isinstance(f, str) else f
    return members(f[1], op) + members(f[2], op) if f[0] == op else [f]


def key(f):
    """a formula up to order and repetition inside & and v"""
    if f[0] in ("and", "or"):
        ks = frozenset(key(x) for x in members(f, f[0]))
        return next(iter(ks)) if len(ks) == 1 else (f[0], ks)
    if f[0] == "not":
        return ("not", key(f[1]))
    return f


def lit(f):
    return f[0] == "var" or (f[0] == "not" and f[1][0] == "var")


def is_nf(f, outer, inner):
    return all(lit(x) for m in members(f, outer) for x in members(m, inner))


def nary(op, fs):
    fs = [parse(f) if isinstance(f, str) else f for f in fs]; r = fs[0]
    for f in fs[1:]:
        r = (op, r, f)
    return r


T, F = ("var", "T"), ("var", "F")


def simp(f):
    """only the four rules of p. 6 r16-r17 (used from either side)"""
    if f[0] not in ("and", "or"):
        return f
    a, b = simp(f[1]), simp(f[2]); one, zero = (T, F) if f[0] == "and" else (F, T)
    if zero in (a, b):
        return zero
    return b if a == one else a if b == one else (f[0], a, b)


# ---------------------------------------------------------------- page 5
IMP = {(a, b): not (a and not b) for a, b in ALL}      # wahr->falsch falsch, sonst wahr


def funcs():
    return [dict(zip(ALL, v)) for v in itertools.product((True, False), repeat=4)]


@claim("L01")
def _():
    ok = all(b for (a, b) in ALL if a and IMP[a, b])
    return ok and follows(["A", "A -> B"], "B"), "A, A->B true together only for B true, under the table given"


@claim("L02")
def _():
    good = [f for f in funcs() if all(b for (a, b) in ALL if a and f[a, b])]
    ok = len(good) == 8 and all(not f[True, False] for f in good)
    ok2 = [f for f in good if all(f[p] for p in ALL if p != (True, False))] == [IMP]
    return ok and ok2, "8 of 16 functions meet the demand, all with w->f = f; 'sonst wahr' leaves exactly one"


@claim("L03")
def _():
    rev = [f for f in funcs() if all(a and f[a, b] for (a, b) in ALL if b)]
    return len(rev) == 0, "with the condition turned round (true whenever B is true) no truth function is left"


# ---------------------------------------------------------------- page 6
@claim("L04")
def _():
    f = parse(tok(6, "r01", 2))
    return [value(f, {"A": a, "B": b}) for a, b in ALL] == [True, False, True, True], "table of A->B: w f w w"


def horse(total):
    prem = 5 == 4                                        # a horse has 4 feet
    return prem, 2 * 4 == total, IMP[prem, 2 * 4 == total]


@claim("L05")
def _():
    p, q, v = horse(int(raw(6, "r07", 11)))
    return v, f"premise {p}, conclusion {q}, implication {v}; 2*5 = 10, so 11 is not a consequence by reckoning"


@claim("L06")
def _():
    p, q, v = horse(int(raw(6, "r08", 11)))
    return v, f"premise {p}, conclusion {q}, implication {v}"


@claim("L07")
def _():
    return all(IMP[False, q] for q in (True, False)), "word or digit for five: premise false, value the same"


@claim("L08")
def _():
    return eqv(tok(6, "r10", 4), tok(6, "r10", 8)), "equivalent"


@claim("L09")
def _():
    return eqv("A | (B | C)", "(A | B) | C") and eqv("A | B", "B | A"), "both laws hold with v for &"


@claim("L10")
def _():
    return eqv(tok(6, "r11", 4), tok(6, "r11", 8)), "equivalent"


@claim("L11")
def _():
    s = raw(6, "r12", 1); r = tok(6, "r12", 7); body = s.strip("$")
    dele = {tex("$" + body[:i] + body[i + 1:] + "$") for i, c in enumerate(body) if c in "()"}
    ins = {tex("$" + body[:i] + "(" + body[i:] + "$") for i in range(len(body) + 1)
           if body[i:i + 1] in ("(", "A", "B", "C")}
    k = lambda S: [show(f) for f in {parse(x) for x in S if x} if eqv(f, r)]
    return eqv(tok(6, "r12", 1), r), f"left side ill formed; one bracket deleted: {k(dele)}, one inserted: {k(ins)}"


@claim("L12")
def _():
    p = tex(r"$(A\,\&\,B)\lor C$")
    return eqv(p, tok(6, "r12", 7)) and tok(6, "r12", 1) is None, "standing ill formed, proposal equivalent"


D1 = ("(A & B) | C", "(A | C) & (B | C)")
D2 = ("(A | B) & C", "(A & C) | (B & C)")


@claim("L13")
def _():
    r = [simp(subst(s, {"C": T})) for s in D1]
    return r == [T, T] and all(value(parse(s), {"A": a, "B": b, "C": True}) for s in D1 for a, b in ALL), \
        "both sides reduce to w by the rules of r16-r17 alone"


@claim("L14")
def _():
    r = [simp(subst(s, {"C": F})) for s in D1]
    return r == [parse(tok(6, "r14", 8))] * 2, "both sides reduce to A&B by the rules of r16-r17 alone"


@claim("L15")
def _():
    left = tok(6, "r15", 1); ok = eqv(left, tok(6, "r15", 5)); body = raw(6, "r15", 5).strip("$")
    one = [x for x in "ABC" if eqv(left, tex("$" + body.replace("(", "(" + x, 1) + "$"))]
    full = [f"{w}&{x} v {y}&{z}" for w, x, y, z in itertools.product("ABC", repeat=4)
            if eqv(left, f"({w} & {x}) | ({y} & {z})")]
    return ok, f"right side ill formed; one letter put in the gap: {one}; of 81 fillings {len(full)} pass, first {full[0]}"


@claim("L16")
def _():
    p = tex(r"$(A\,\&\,C) \lor (B \,\&\,C)$")
    return eqv(tok(6, "r15", 1), p) and tok(6, "r15", 5) is None, "standing ill formed, proposal equivalent"


@claim("L17")
def _():
    return all((a and True) == a for a in (True, False)) and tok(6, "r16", 7) == "A", "A&w = A"


@claim("L18")
def _():
    return all((a and False) is False for a in (True, False)), "A&f = f"


@claim("L19")
def _():
    return all((a or False) == a for a in (True, False)), "A v f = A"


@claim("L20")
def _():
    return all((a or True) is True for a in (True, False)), "A v w = w"


@claim("L21")
def _():
    boo = eqv(*D1) and eqv(*D2)
    rng = range(4); tri = list(itertools.product(rng, repeat=3))
    ar2 = all((a + b) * c == a * c + b * c for a, b, c in tri)
    bad = next(t for t in tri if t[0] * t[1] + t[2] != (t[0] + t[2]) * (t[1] + t[2]))
    return boo and ar2 and bool(bad), f"both laws hold for &, v; for +, . only one of them (other fails at a,b,c = {bad})"


# ---------------------------------------------------------------- page 7
@claim("L22")
def _():
    return eqv(tok(7, "r00", 1), tok(7, "r00", 5)), "equivalent"


@claim("L23")
def _():
    return eqv(tok(7, "r01", 3), "A"), "equivalent"


def r04():
    return tex("$" + raw(7, "r04", 1).strip("$").replace("\\&", "", 1) + "$")


INK03 = r"$\underline{(A \lor B)} \,\&\, B\,\&\, \underline{(C \lor B)} \,\&\, \underline{(C \lor A)} \,\&\, C\,\&\, (D \lor A)$"


@claim("L24")
def _():
    a, b = tok(7, "r02", 1), tok(7, "r03", 1)
    return eqv(a, b) and eqv(a, f"({b}) & ({r04()})"), "equivalent, with and without r04"


def product_keys():
    l, r = [members(x, "and") for x in members(tok(7, "r02", 1), "or")]
    return [key(("or", x, y)) for x in l for y in r]


@claim("L25")
def _():
    want = product_keys(); got = [key(m) for m in members(tok(7, "r03", 1), "and")]
    return len(want) == 9 and len(set(want)) == 8 and set(got) == set(want) and len(got) == 8, \
        "9 products, 8 different (BvC = CvB; BvB, CvC shortened): exactly the 8 of the token"


@claim("L26")
def _():
    want = set(product_keys()); m4 = [key(m) for m in members(r04(), "and")]
    asread = [key(m) for m in members(tok(7, "r03", 1), "and")] + m4
    prop = [key(m) for m in members(tex(INK03), "and")] + m4
    return len(prop) == 8 and set(prop) == want and len(asread) == 10, \
        f"r03+r04 as they stand {len(asread)} members, two of them double; r03 without its last two: {len(prop)}, each once"


@claim("L27")
def _():
    return eqv(tok(7, "r05", 1), tok(7, "r05", 6)), "equivalent"


@claim("L28")
def _():
    return eqv(tok(7, "r06", 1), tok(7, "r06", 6)), "equivalent"


def underlined():
    s = raw(7, "r03", 1)
    u = {key(parse(tex("$" + x + "$"))) for x in re.findall(r"\\underline\{(\([^()]*\))\}", s)}
    return u, [m for m in members(tok(7, "r03", 1), "and")]


@claim("L29")
def _():
    u, ms = underlined(); keep = [m for m in ms if key(m) not in u]; single = [m for m in ms if m[0] == "var"]
    absorbed = {key(m) for m in ms if m[0] == "or" and any(s in members(m, "or") for s in single)}
    minimal = all(not eqv(nary("and", ms), nary("and", keep[:i] + keep[i + 1:])) for i in range(len(keep)))
    return len(u) == 5 and u == absorbed and eqv(nary("and", ms), nary("and", keep)) and minimal, \
        f"underlined = the 5 absorbed by B or C; left {[show(k) for k in keep]}, none of which can be spared"


@claim("L30")
def _():
    a = tok(7, "r02", 1); cand = ["B & C & (A | D)", "(B & C & A) | D", "B & (C & A | D)", "B & (C & (A | D))"]
    return eqv(a, tok(7, "r07", 4)), f"token ill formed; bracketings of its letters that pass: {[c for c in cand if eqv(a, c)]}"


@claim("L31")
def _():
    p = tex(r"$B\,\&\,C\,\&\,(A \lor D)$")
    return eqv(tok(7, "r02", 1), p) and tok(7, "r07", 4) is None, "standing ill formed, proposal equivalent to r02"


@claim("L32")
def _():
    return contradiction(tok(7, "r09", 2)), "contradiction"


@claim("L33")
def _():
    return taut(tok(7, "r09", 5)), "tautology"


def elim(f):
    if f[0] == "var":
        return f
    a = [elim(x) for x in f[1:]]
    if f[0] == "imp":
        return ("or", ("not", a[0]), a[1])
    if f[0] == "iff":
        return ("and", ("or", ("not", a[0]), a[1]), ("or", ("not", a[1]), a[0]))
    return (f[0], *a)


def push(f, neg=False):
    if f[0] == "var":
        return ("not", f) if neg else f
    if f[0] == "not":
        return push(f[1], not neg)
    op = {"and": "or", "or": "and"}[f[0]] if neg else f[0]
    return (op, push(f[1], neg), push(f[2], neg))


def dist(f, outer, inner):
    """multiply out until `outer` stands outside (law r12 for the conjunctive, r15 for the disjunctive form)"""
    if f[0] == outer:
        return (outer, dist(f[1], outer, inner), dist(f[2], outer, inner))
    if f[0] == inner:
        a, b = members(dist(f[1], outer, inner), outer), members(dist(f[2], outer, inner), outer)
        # A v A = A (r00-r01) to keep it short
        seen = {}
        for x in a:
            for y in b:
                ls = list(dict.fromkeys(members(x, inner) + members(y, inner)))
                seen.setdefault(frozenset(ls), nary(inner, ls))
        return nary(outer, list(seen.values()))
    return f


def rnd(d, rg):
    if d == 0 or rg.random() < .15:
        return ("var", rg.choice("ABC"))
    k = rg.choice(["not", "and", "or", "imp", "iff"])
    return (k, rnd(d - 1, rg)) if k == "not" else (k, rnd(d - 1, rg), rnd(d - 1, rg))


@claim("L34")
def _():
    rg = random.Random(1); bad = 0; n = 1500; skip = 0
    for _ in range(n):
        f = rnd(3, rg); g = push(elim(f)); c = dist(g, "and", "or"); d = dist(g, "or", "and")
        bad += not (eqv(f, c) and eqv(f, d) and is_nf(c, "and", "or") and is_nf(d, "or", "and"))
        skip += not (is_nf(g, "and", "or") or is_nf(g, "or", "and"))
    return bad == 0 and skip > 0, f"{n} random formulas in A,B,C, depth 3: all come out right; {skip} need step 3"


@claim("L35")
def _():
    return eqv("A <-> B", tok(7, "r14", 1)) and raw(7, "r13", 1) == r"$A \sim B$", "equivalent"


@claim("L36")
def _():
    a, b = tok(7, "r14", 1), tok(7, "r15", 1)
    return eqv(a, b) and elim(parse(a)) == parse(b), "equivalent; also sign for sign what replacing A->B by ~AvB gives"


@claim("L37")
def _():
    return is_nf(parse(tok(7, "r15", 1)), "and", "or"), "conjunction of disjunctions of letters and barred letters"


@claim("L38")
def _():
    a, b = tok(7, "r15", 1), tok(7, "r16", 1); l, r = [members(m, "or") for m in members(parse(a), "and")]
    want = [("and", x, y) for y in r for x in l]
    return eqv(a, b) and members(parse(b), "or") == want, "the 2*2 products, in this order, sign for sign"


@claim("L39")
def _():
    c = [contradiction(m) for m in members(parse(tok(7, "r16", 1)), "or")]
    return c == [False, True, True, False], "always false: members 2 and 3 only, those above the two words"


@claim("L40")
def _():
    a, b = tok(7, "r16", 1), tok(7, "r18", 1)
    live = {key(m) for m in members(parse(a), "or") if not contradiction(m)}
    return eqv(a, b) and live == {key(m) for m in members(parse(b), "or")} and is_nf(parse(b), "or", "and"), \
        "the two members left over; equivalent; disjunctive form"


@claim("L41")
def _():
    f = parse(tok(7, "r18", 1))
    return all(value(f, {"A": a, "B": b}) == ((a and b) or (not a and not b)) for a, b in ALL) and \
        eqv(f, "A <-> B"), "true exactly for ww and ff"


# ---------------------------------------------------------------- page 8
FIELD = {1: (True, True), 2: (False, True), 3: (True, False), 4: (False, False)}  # A over the columns, B at the rows
K = {1: (8, "r04", 1), 2: (8, "r05", 1), 3: (8, "r06", 1), 4: (8, "r07", 1)}


def in_fields(f):
    f = parse(f)
    return [i for i, (a, b) in FIELD.items() if value(f, {"A": a, "B": b})]


@claim("L42")
def _():
    return sorted(FIELD.values()) == sorted(ALL), "4 fields = the 4 pairs of values, each once"


def field_check(i):
    def go():
        w = in_fields(tok(*K[i]))
        return w == [i], f"true in field {w} only"
    return go


for _i in (1, 2, 3, 4):
    claim(f"L{42 + _i}")(field_check(_i))


@claim("L47")
def _():
    return in_fields("~A & ~B") == [4] and in_fields("A & ~B") == [3], \
        "with the cancelled bar over A kept it would be true in field 4, not 3"


def dnf_count(names, ks):
    ks = [parse(k) for k in ks]; vs = [dict(zip(names, t)) for t in itertools.product((True, False), repeat=len(names))]
    tab = [tuple(value(k, v) for v in vs) for k in ks]
    got = {tuple(any(t[j] for t in c) for j in range(len(vs))) for r in range(len(ks) + 1)
           for c in itertools.combinations(tab, r)}
    return tab, vs, got


@claim("L48")
def _():
    _, _, got = dnf_count("AB", [tok(*K[i]) for i in K])
    return len(got) == 16, f"the 16 subsets give {len(got)} different functions = all 2^4"


def selection(names, ks):
    tab, vs, _ = dnf_count(names, ks); n = len(vs)
    for f in itertools.product((True, False), repeat=n):
        take = [t for t in tab if f[t.index(True)]]
        if tuple(any(t[j] for t in take) for j in range(n)) != f:
            return False
    return True


@claim("L49")
def _():
    return selection("AB", [tok(*K[i]) for i in K]), "for each of the 16 functions the prescribed members give the function"


@claim("L50")
def _():
    empty = [f for f in funcs() if not any(f[FIELD[i]] for i in FIELD)]
    return len(empty) == 1 and not any(empty[0].values()), "exactly 1 of 16 functions gets no member: the always false one"


@claim("L51")
def _():
    return contradiction(tok(8, "r05", 8)), "contradiction"


def eight():
    return [tok(8, "r16", 1)] + toks(8, "r17", 1) + toks(8, "r18", 1)


@claim("L52")
def _():
    ks = eight(); tab, _, _ = dnf_count("ABC", ks)
    bars = [k.count("~") for k in ks]
    return len(set(tab)) == 8 and all(sum(t) == 1 for t in tab) and bars == [0, 1, 1, 1, 2, 2, 2, 3], \
        "8 conjunctions, each true in one field, all 8 fields met; bars 0 | 1 1 1 | 2 2 2 3"


@claim("L53")
def _():
    n = len({t.index(True) for t in dnf_count("ABC", eight())[0]})
    return n == 1, f"the list just before covers {n} fields, not one 'first' field; only the number {n} fits"


@claim("L54")
def _():
    return len(eight()) == 2 ** 3 and len({t.index(True) for t in dnf_count("ABC", eight())[0]}) == 8, \
        "2^3 = 8 = number of conjunctions listed"


@claim("L55")
def _():
    _, _, got = dnf_count("ABC", eight())
    return len(got) == 256 and selection("ABC", eight()), "all 2^8 = 256 functions reached, by the same selection"


@claim("L56")
def _():
    return all(is_nf(parse(k), "or", "and") for k in eight()) and is_nf(nary("or", eight()), "or", "and"), \
        "every disjunction of these is a disjunction of conjunctions of letters and barred letters"


DM1, DM2 = "~(A & B) <-> ~A | ~B", "~(A | B) <-> ~A & ~B"


def two_steps(a, b, c, schema):
    whole = eqv(a, b, c)
    first = instance_of(("iff", parse(a), parse(b)), schema)           # with A&B&C grouped to the left
    l, r = parse(b)[1], parse(c)[1]
    second = instance_of(("iff", l, r), schema) and parse(b)[2] == parse(c)[2]
    return bool(whole and first and second), "equivalent; both steps are the law for two members (grouped to the left)"


@claim("L57")
def _():
    return two_steps(tok(8, "r23", 1), tok(8, "r23", 2), tok(8, "r23", 3), DM1)


@claim("L58")
def _():
    return two_steps(tok(8, "r24", 2), tok(8, "r24", 7), tok(8, "r24", 11), DM2)


def dual_step(law):
    """bars on the letters, bar over both sides, bars pushed in by the laws of r23, r24 and double negation"""
    neg = {x: "~" + x for x in "ABC"}
    return [push(("not", subst(s, neg))) for s in law]


@claim("L59")
def _():
    a = dual_step(D1) == [parse(s) for s in D2]; b = dual_step(D2) == [parse(s) for s in D1]
    # r23 with barred letters, both sides negated, only double bars removed: is that r24?
    def undouble(f):
        if f[0] == "not" and f[1][0] == "not":
            return undouble(f[1][1])
        return f if f[0] == "var" else (f[0],) + tuple(undouble(x) for x in f[1:])
    neg = {x: "~" + x for x in "ABC"}
    m = [undouble(("not", subst(tok(8, "r23", i), neg))) for i in (1, 3)]
    dm = m == [parse(tok(8, "r24", i)) for i in (11, 2)]
    return a and b, f"each distributive law gives the other sign for sign; the pair r23/r24 is related likewise ({dm})"


@claim("L60")
def _():
    ks = [parse(k) for k in eight()]; vs = [dict(zip("ABC", t)) for t in itertools.product((True, False), repeat=3)]
    bad = 0
    for bits in range(1, 255):
        take = [k for i, k in enumerate(ks) if bits >> i & 1]; rest = [k for i, k in enumerate(ks) if not bits >> i & 1]
        d = nary("or", take); c2 = push(("not", nary("or", rest)))
        c = [c2] + ([dist(d, "and", "or")] if len(take) <= 4 else [])
        for x in c:
            bad += not (is_nf(x, "and", "or") and all(value(x, v) == value(d, v) for v in vs))
    return bad == 0, "254 functions of A,B,C: negated complement gives a conjunctive form; multiplying out too (tried up to 4 members)"


if __name__ == "__main__":
    for n, fn in CHECKS:
        ok, what = fn()
        print(n, "PASS" if ok else "FAIL", what, sep="\t")
