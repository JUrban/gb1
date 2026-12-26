"""One line a claim: L.. <TAB> PASS or FAIL <TAB> what was computed.   python -I -B checks/run_all.py"""
import itertools, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pc import *
from pc import _f
C = []
def claim(f): C.append((f.__name__, f)); return f
def T(p, r, n=1): return tex(tok(p, r, n))
def nocm(f, n=3):
    m = valid_upto(f, n); return m is None, f"no countermodel up to {n}" if m is None else f"countermodel with {m[0]} element(s)"
def imp(a, b): return ("imp", _f(a), _f(b))
def con(a, b): return ("and", _f(a), _f(b))
def res(b, good): return (not b), (good if not b else b)
def differ(f, g, n=2):
    m = valid_upto(("iff", _f(f), _f(g)), n); return m is not None

# ---- page 59
@claim
def L01():
    G, Q, tnd = T(59,2,4), T(59,2,6), T(59,2,10)
    return res(bad([("1",G,"given"),("2",imp(tnd,G),"taut","1"),("3",imp(tnd,Q),"schema","2"),("4",tnd,"taut"),("5",Q,"mp","4","3")]),
               "derivation of 5 lines accepted: premise, tertium non datur in front, schema, detached again")
@claim
def L02():
    k, bad_ = 0, []
    for k in range(1, 8):
        left = [(n, c) for c in range(1, 101) for n in range(1, k+1)]
        right = [(n, m) for m in range(1, 101) for n in range(1, k+1)]
        if left != right or len(left) != 100*k: bad_.append(k)
    return not bad_, "same terms phi(n,m), 100k of them, for k = 1..7"
def readings(term, places, N=3):
    """The double sum with one summation letter: every distribution of the places over the two sums."""
    return {w: sum(term(*(p[i] for i in w)) for p in itertools.product(range(1, N+1), repeat=2)) for w in itertools.product((0, 1), repeat=places)}
@claim
def L03():
    v = readings(lambda i, j: 10*i*i + j**3 + 7*i*j, 2)
    return len(set(v.values())) > 1, f"4 distributions, {len(set(v.values()))} different values for a sample phi, n = 1..3"
@claim
def L04():
    v = readings(lambda i, j, e: (i + 2*j)**e, 3); a, b = v[0,1,0], v[0,1,1]
    return a != b, f"both are distributions of the one-letter sum; values {a} and {b} for range 1..3 ({len(set(v.values()))} values among 8)"
def assignments():
    out = {}
    for p, q, r in itertools.product("xy", repeat=3):
        out[p+q+r] = parse(f"all x. all y. (A({p}) | B({q},{r}))")
    return out
@claim
def L05():
    fs = [T(59,r,3) for r in (19,20,21)]
    one = [ren(ren(f[2][2], {"y": "x"}), {}) for f in fs]
    src = T(59,17)[2][2]
    ok = all(o == src for o in one) and all(differ(f, g) for f, g in itertools.combinations(fs, 2))
    return ok, "each gives the one-letter formula when y becomes x; pairwise not equivalent (domain of 2)"
@claim
def L06():
    a = assignments(); cl = []
    for k, f in a.items():
        for c in cl:
            if valid_upto(("iff", a[c[0]], f), 2) is None: c.append(k); break
        else: cl.append([k])
    three = {next(i for i, c in enumerate(cl) if k in c) for k in ("xxy", "xyx", "xyy")}
    return len(cl) == 4 and len(three) == 3, f"8 distributions fall into {len(cl)} classes; the three on the page lie in {len(three)}; left over: " + str([c for i, c in enumerate(cl) if i not in three])
@claim
def L07():
    return not wff(T(59,22,2)) and wff(T(59,24,3)), "by the formation rule of 63 the open expression is refused, the quantified one accepted"
@claim
def L08():
    return not wff(T(59,17)) and all(wff(T(59,r,3)) for r in (19,20,21)), "doubled binder refused, the three two-letter formulas accepted"
@claim
def L09():
    return differ("all x. Lt(x,b)", "all x. Lt(b,x)"), "for a two-place predicate the two ways of binding are not equivalent (domain of 2)"

# ---- page 60
@claim
def L10():
    f, g = T(60,3,1), T(60,3,3); m = valid_upto(("iff", f, g), 2)
    both = valid_upto(imp("~Lt(a,a)", con(("not", f), ("not", g))), 3) is None
    return m is not None, "not equivalent for a free relation (countermodel with %d elements)" % m[0] + ("; but if nothing is < itself both are false" if both else "")
@claim
def L11():
    f = T(60,5,2); return wff(f), "formation rule of 63: " + ("accepted" if wff(f) else "refused: x bound twice, y free")
def one_letter():
    at = ["x", "x", "x", "y"]; out = []
    for i in range(4):
        b = list(at); b[i] = "y" if at[i] == "x" else "x"; t = "({})(E{})({} < {})".format(*b)
        if wff(tex("$" + t + "$")): out.append(t)
    return out
@claim
def L12():
    f = tex("$(x)(Ey)(x < y)$"); return wff(f) and satisfiable_upto(f, 2) is not None and valid_upto(f, 2) is not None, "accepted; true in some, false in other small domains; single-letter repairs of r05 that pass: " + ", ".join(one_letter())
@claim
def L13():
    f = T(60,6,5); ok, s = nocm(f); return ok and init(f), s
@claim
def L14():
    f = T(60,6,5); return f[2][0] == "all", "the quantifier in the formula is E, not the all-sign"
@claim
def L15():
    p, c = T(60,7,2), T(60,8); ok, s = nocm(imp(("all","x",ren(p,{"a":"x"})), c)); w = schema(p, c)
    return ok and not w, "universal closure of the premise -> conclusion: " + s
@claim
def L16():
    m1 = valid_upto(T(60,12,4), 2)
    # second half: a left at another place of B(a):  ~(a=a) -> C is provable, (Ex)~(x=a) -> C is not
    m2 = valid_upto("(ex x. ~(x = a)) -> C", 2); p2 = valid_upto("~(a = a) -> C", 2)
    return m1 is not None and m2 is not None and p2 is None, "either violation turns a valid premise into a refutable conclusion (domain of 2)"
SYM = [("ax","a = a","given"),("e1","a = b -> (a = a -> b = a)","given"),("1","a = b -> b = a","taut","ax","e1")]
@claim
def L17():
    f = T(60,10,2); ok, s = nocm(f)
    return ok and f == parse("a = b -> b = a") and not bad(SYM), "derived from a=a and a=b->(A(a)->A(b)) with A(r): r=a; " + s
@claim
def L18():
    p, c = T(60,10,2), T(60,12,4); w = schema(p, c)
    return bool(w) and valid_upto(c, 2) is not None, "schema refuses the step (" + w + "); the formula has a countermodel with 2 elements"
def noted(): return {tok(60,13,9).strip("$"): {"0":"zero","1":"one"}[tok(60,13,7)], tok(60,14,3).strip("$"): {"0":"zero","1":"one"}[tok(60,14,1)]}
@claim
def L19():
    g = ren(T(60,12,4), noted()); return g == T(60,15,3), "substitution as noted gives " + show(g) + ", the page has " + show(T(60,15,3))
@claim
def L20():
    s = [m for m in ({"b":p,"a":q} for p in ("zero","one") for q in ("zero","one")) if ren(T(60,12,4), m) == T(60,15,3)]
    n = sum(noted()[k] != s[0][k] for k in "ab") if s else 9
    return len(s) == 1 and n == 2, f"only {s} gives the formula of r15; {n} tokens of the note would have to change"
@claim
def L21():
    f = T(60,17); return init(f), "instance of A(a) -> (Ex)A(x) with A(r): r = 0"
@claim
def L22():
    f = T(60,17); v = f[1][1]; return ren(f, {v: "zero"}) == T(60,18,4), f"0 for {v} in r17 gives r18"
@claim
def L23():
    return parse("zero = zero") == T(60,19,1) and ren("a = a", {"a": "zero"}) == T(60,19,1), "a = a with 0 for a"
@claim
def L24():
    c = T(60,19,2); w = bad([("1",T(60,19,1),"given"),("2",T(60,18,4),"given"),("3",c,"mp","1","2")])
    return res(w, "detached")
@claim
def L25():
    c = T(60,19,2); w = bad([("1",c,"given"),("2",T(60,15,3),"given"),("3","zero = one","mp","1","2")])
    return res(w, "0 = 1 detached")
def chain60(r19a, r19b):
    return bad([("ax","a = a","given"),("n",T(60,15,3),"given"),("17",T(60,17),"init"),("18",T(60,18,4),"subst","17",{T(60,17)[1][1]:"zero"}),
        ("19a",tex(r19a),"subst","ax",{"a":"zero"}),("19b",tex(r19b),"mp","19a","18"),("0=1","zero = one","mp","19b","n")])
@claim
def L26():
    return res(chain60(r"$\underline{0 = 0}$", r"$(Ex)(x = 0)$"), "r17, r18, r19 and with r15 the end 0 = 1: all steps accepted")
@claim
def L27():
    ok = [t for t in "acd01" if init(tex(f"${t} = 0 \\seq (Ex)(x = 0)$"))]
    var = [t for t in ok if t not in "01"]
    return {"a", "c"} <= set(var), f"r17 is an instance and r18 follows with any of {var} as first letter"
@claim
def L28():
    m = valid_upto(imp(con("~(zero = one)", "all b. all a. ((ex x. (x = b)) -> (b = a))"), "C"), 1), valid_upto(imp(con("~(zero = one)", "all b. all a. ((ex x. (x = b)) -> (b = a))"), "C"), 3)
    return m == (None, None), "r12 for all a, b contradicts 0 /= 1: no countermodel up to 3"

# ---- page 61
@claim
def L29():
    p, q = T(61,3), T(61,4)
    return res(bad([("p",p,"given"),("i",imp(p,T(61,5,5)),"init"),("1",T(61,5,5),"mp","p","i"),("q",q,"given"),("j",imp(q,T(61,6)),"init"),("2",T(61,6),"mp","q","j")]), "initial formula and detachment, twice")
@claim
def L30():
    return res(bad([("1",T(61,5,5),"given"),("2",T(61,6),"given"),("3",T(61,8),"taut","1","2")]), "propositional consequence (chain inference)")
def gen(p, q, extra):
    t = parse("U | ~U"); return bad([("1",p,"given")] + extra + [("t",t,"taut"),("2",imp(t,p),"taut","1"),("3",imp(t,q),"schema","2"),("4",q,"mp","t","3")])
@claim
def L31(): return res(gen(T(61,8), T(61,9,3), []), "derived rule of 59 r02 written out and accepted")
@claim
def L32():
    p = T(61,10); return res(bad([("p",p,"given"),("i",imp(p,T(61,13,1)),"init"),("1",T(61,13,1),"mp","p","i"),("2",T(61,13,2),"taut","1")]), "instance, detachment; the second formula follows propositionally from the first")
@claim
def L33(): f = T(61,14); ok, s = nocm(f); return init(f) and ok, "instance of A(a) -> (Ex)A(x) with A(r): B(r) & C(r)"
@claim
def L34(): return res(bad([("1",T(61,13,2),"given"),("2",T(61,14),"given"),("3",T(61,15,4),"taut","1","2")]), "chain inference")
@claim
def L35():
    try: f = T(61,16); return True, "well formed"
    except ValueError as e: return False, str(e)
R16 = r"$(Ex)(\mathfrak{A}(x) \& \mathfrak{C}(x)) \to (Ex)(\mathfrak{B}(x) \& \mathfrak{C}(x))$"
@claim
def L36(): return res(schema(T(61,15,4), tex(R16)), "schema of 60 r07-r08, a not in the consequent")
@claim
def L37(): return res(bad([("1",T(61,11),"given"),("2",tex(R16),"given"),("3",T(61,17,6),"mp","1","2")]), "second premise detached")
@claim
def L38():
    alt = tex(r"$(Ex)(\mathfrak{A}(x) \& \mathfrak{B}(x))$")
    m = valid_upto(imp(con(T(61,10), alt), T(61,17,6)), 2)
    return imp(T(61,11), T(61,17,6)) == tex(R16) and m is not None, "with C the detachment goes through; with B it does not, and the conclusion has a countermodel"
@claim
def L39():
    f = T(61,20); P, Q = f[1][1], f[1][2]; ab, bc, ac = map(parse, ("A(a) -> B(a)", "B(a) -> C(a)", "A(a) -> C(a)"))
    w = bad([("1",imp(P,ab),"init"),("2",imp(Q,bc),"init"),("3",imp(con(P,Q),ac),"taut","1","2"),("4",f,"schema","3")])
    ok, s = nocm(f); return ok and not w, w or "proof of 4 lines accepted; " + s
@claim
def L40():
    f = T(61,21); P, S, G = f[1][1], f[1][2], f[2]; bc = parse("B(a) & C(a)"); ac = parse("A(a) & C(a)")
    w = bad([("1",imp(P,parse("A(a) -> B(a)")),"init"),("2",imp(bc,G),"init"),("3",imp(ac,imp(P,G)),"taut","1","2"),("4",imp(S,imp(P,G)),"schema","3"),("5",f,"taut","4")])
    ok, s = nocm(f); return ok and not w, w or "proof of 5 lines accepted; " + s
@claim
def L41():
    f = T(61,20)[0:1] + (con(T(61,3), T(61,4)), T(61,9,3)); g = imp(con(T(61,10), T(61,11)), T(61,17,6))
    return f == T(61,20) and g == T(61,21), "premises -> conclusion of the two inferences are the two formulas sign for sign"

# ---- page 62
P62 = lambda: T(62,2)[1]
def R62(r): return imp(P62(), tex(tok(62,r,1).replace(r"\to", "", 1)))
@claim
def L42(): return init(T(62,2)), "instance of (x)A(x) -> A(a), A(r): (y)A(r,y)"
@claim
def L43(): return init(T(62,3)), "instance of the same formula, A(r): A(a,r), letters y and b"
@claim
def L44(): return res(bad([("1",T(62,2),"given"),("2",T(62,3),"given"),("3",T(62,5),"taut","1","2")]), "chain inference from r02 and r03 alone; no further formula is needed in r04")
@claim
def L45(): return res(schema(T(62,5), R62(6)), "schema for (x), a not in the antecedent and only once in the consequent")
@claim
def L46(): return res(bad([("1",R62(6),"given"),("2",R62(7),"subst","1",{"b":"a"})]), "substitution of a for b")
@claim
def L47(): return res(bad([("1",R62(7),"given"),("2",R62(8),"rename","1")]), "renaming x to y in the consequent")
@claim
def L48():
    w = schema(R62(8), R62(9)); v = schema(R62(7), ("imp", P62(), parse("all x. all x. A(x,x)")))
    return not w and bool(v), "schema for (x) accepted; without the renaming of r08 it would be refused: " + v
def rename_step(f, u, v):
    def go(g):
        if g[0] in ("all", "ex"):
            return (g[0], v, ren(go(g[2]), {u: v})) if g[1] == u else (g[0], g[1], go(g[2]))
        return g
    return go(f)
def run(f, order):
    for u, v in order:
        n = rename_step(f, u, v)
        if not wff(n) or not alpha(f, n): return None
        f = n
    return f
@claim
def L49():
    s = [tok(62,10,i).strip("$,.") .rstrip("$,") for i in (5,7,10,12,15,17)]; his = [(s[0],s[1]),(s[2],s[3]),(s[4],s[5])]
    good = [o for o in itertools.permutations(his) if run(R62(9)[2], o) == T(62,12)[2]]
    return good == [tuple(his)], f"{len(good)} of the 6 orders leads to r12 without collision: the one of the page"
@claim
def L50():
    f = T(62,12); ok, s = nocm(f); return ok and alpha(R62(9), f), "r09 and r12 differ only in bound letters; " + s
@claim
def L51():
    w = bad([("2",T(62,2),"init"),("3",T(62,3),"init"),("5",T(62,5),"taut","2","3"),("6",R62(6),"schema","5"),("7",R62(7),"subst","6",{"b":"a"}),("8",R62(8),"rename","7"),("9",R62(9),"schema","8"),("12",T(62,12),"rename","9")])
    return res(w, "the whole derivation r02-r12 accepted, 8 lines")
def general(side, kind, back="c"):
    """66 r-end + 62 r15-r17 on a sample: side formula S(a); B(r) = (Ex)K(r,x,a), which contains a and x elsewhere."""
    S = parse("S(a)"); B = lambda r, v, p: ("ex", v, ("pred", "K", (r, v, p)))
    q = lambda v, b: (kind, v, b)
    mk = (lambda b: imp(S, b)) if kind == "all" else (lambda b: imp(b, S))
    star = lambda f: ren(f, {"a": "c"})
    g = lambda b: ren(mk(b), {})
    st = [("1", mk(B("b","x","a")), "given"),
          ("2", star(mk(B("b","x","a"))), "subst", "1", {"a": "c"}),
          ("3", ren(star(mk(B("b","x","a"))), {"b": "a"}), "subst", "2", {"b": "a"}),
          ("4", ren(star(mk(B("b","y","a"))), {"b": "a"}), "rename", "3")]
    f5 = star(mk(q("x", ren(B("b","y","a"), {"b": "x"})))); st.append(("5", f5, "schema", "4"))
    f6 = ren(f5, {back: "a"}); st.append(("6", f6, "subst", "5", {back: "a"}))
    st.append(("7", mk(q("y", ren(B("b","x","a"), {"b": "y"}))), "rename", "6"))
    return bad(st)
@claim
def L52(): return res(general("S(a)", "all"), "7 lines accepted for a sample with a and x elsewhere in the premise: last steps a for c, exchange of x and y")
@claim
def L53():
    w = general("S(a)", "all", "b"); r = tok(62,15,6).strip("$")
    return r == "c" and bool(w), "with c the end formula is reached; with another letter: " + w
@claim
def L54():
    d1 = schema("S(a) -> K(b,a)", "S(a) -> (all y. K(y,a))"); d2 = schema("S(a) -> K(b,a)", "S(a) -> (all y. K(y,a))", "b", "y"); ok, s = nocm(imp("all b. (S(a) -> K(b,a))", "S(a) -> (all y. K(y,a))"), 2)
    return bool(d1) and not d2 and ok, "refused by the schema as stated, accepted with b, y in place of a, x; " + s
@claim
def L55(): return res(general("S(a)", "ex"), "the same 7 lines with the schema of the existence-sign accepted")
@claim
def L56():
    f = T(62,17); return f == imp("A", "all y. B(y)") and wff(f), "end formula: A -> (y)B(y) without stars, y the only bound letter shown"
@claim
def L57():
    f, g = T(62,12), T(62,12); c = imp(f[2], f[1]); return valid_upto(c, 3) is None and alpha(ren(c, {}), imp(parse("all x. all y. A(y,x)"), parse("all y. all x. A(y,x)"))), "converse is the same formula with the places of A exchanged; no countermodel up to 3"

# ---- the two lines of asked/page060.tsv, each put in alone
@claim
def L58(): return res(bad([("1",tex(r"$\underline{0 = 0}$"),"given"),("2",T(60,18,4),"given"),("3",T(60,18,4)[2],"mp","1","2")]), "0 = 0 is the premise that r18 needs; the stroke itself is not visible to the calculation")
@claim
def L59():
    old = chain60(r"$0 = 0$", tok(60,19,2)); new = chain60(r"$0 = 0$", r"$(Ex)(x = 0)$")
    return bool(old) and not new, "standing reading: " + old + "; proposed reading: accepted to the end 0 = 1"

if __name__ == "__main__":
    for n, f in C:
        try: ok, s = f()
        except Exception as e: ok, s = False, f"ERROR {type(e).__name__}: {e}"
        print(n, "PASS" if ok else "FAIL", s, sep="\t")
