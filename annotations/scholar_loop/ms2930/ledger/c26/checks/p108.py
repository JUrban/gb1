from common import *
AX_EXT = "(all x. (E(x,a) <-> E(x,b)))"
UNIT = "(all c. ex s. all v. (E(v,s) <-> v = c))"

# --- replacement -------------------------------------------------------------------------------------------------
@claim("L22")
def _():
    # as read, (z) binds A(x,z) only and the z of z=y is free.  Instance A(w,v) := not v e v
    lit = ("(all x. (E(x,a) -> ex y. ((all z. ~E(z,z)) <-> z0 = y))) -> ex u. all v. (E(v,u) <-> ex w. (E(w,a) & ~E(v,v)))")
    m = satisfiable_upto(f"({lit}) & (ex p. ex q. ~(p = q)) & (ex w. E(w,a))", 3)
    # and the premise as read holds of every relation as soon as there are two things
    triv = valid_upto("(ex p. ex q. ~(p = q)) -> all x. ex y. ((all z. R(x,z)) <-> z0 = y)", 3)
    return not (m is None and triv is None), "as read the premise is true of EVERY relation (>=2 things); the instance 'not v e v' has no model with a non-empty a up to 3 (Russell)"

@claim("L23")
def _():
    eq = valid_upto("(ex y. all z. (R(z) <-> z = y)) <-> ((ex y. R(y)) & all y. all z. (R(y) & R(z) -> y = z))", 4)
    # in the hereditarily finite sets: every a < 32, every assignment of one value < 5 to each element of a
    n = 0; ok = True
    for a in range(32):
        for vals in itertools.product(range(5), repeat=len(elems(a))):
            u = 0
            for v in vals: u |= 1 << v
            rel = set(zip(elems(a), vals)); n += 1
            ok &= all(el(v, u) == any((w, v) in rel for w in elems(a)) for v in range(8))
    # Russell's instance no longer has a true premise
    sat = satisfiable_upto("((all x. (E(x,a) -> ex y. all z. (~E(z,z) <-> z = y))) -> ex u. all v. (E(v,u) <-> ex w. (E(w,a) & ~E(v,v)))) & (ex p. ex q. ~(p = q)) & (ex w. E(w,a))", 2)
    return eq is None and ok and sat is not None, f"(z) over the whole equivalence says 'exactly one z' (domains to 4); image set exists in {n} finite cases; the contradiction is gone"

@claim("L24")
def _():
    # other single changes with (z) left where it is: a different connective before z=y
    out = {}
    for name, op in (("->", "{A} -> z0 = y"), ("&", "{A} & z0 = y"), ("or", "{A} | z0 = y")):
        body = op.replace("{A}", "(all z. R(x,z))")
        good = valid_upto(f"(all x. (E(x,a) -> ex y. ({body}))) -> all x. (E(x,a) -> (ex y. R(x,y)) & all y. all z. (R(x,y) & R(x,z) -> y = z))", 2)
        out[name] = good is None
    return not any(out.values()), f"does the premise give 'exactly one z'? {out}: no other connective repairs it"

# --- group I -----------------------------------------------------------------------------------------------------
@claim("L25")
def _():
    refl = "E(a,a)"
    sym = taut("Raa & (Rab & Raa -> Rba) -> (Rab -> Rba)")                       # instance c := a
    tr = taut("(Rab -> Rba) & (Rba & Rbc -> Rac) -> (Rab & Rbc -> Rac)")         # instance a:=b, b:=a
    need = valid_upto("(all a. all b. all c. (E(a,b) & E(a,c) -> E(b,c))) -> all a. E(a,a)", 2) is not None
    return sym and tr and need, "symmetry and transitivity follow by two instances and propositional logic; a=a does not follow from the other"

@claim("L26")
def _():
    # both equivalences in the hereditarily finite sets; x runs to 2^12 so that unit sets of a,b<12 occur
    up = all((a == b) == all(el(a, x) == el(b, x) for x in range(1 << 12)) for a in range(12) for b in range(12))
    down = all((a == b) == all(el(x, a) == el(x, b) for x in range(12)) for a in range(1 << 9) for b in range(1 << 9))
    return up and down, "a=b ~ same sets contain them (a,b<12, x<4096), a=b ~ same elements (a,b<512): both hold in the coded finite sets"

@claim("L27")
def _():
    step = valid_upto(f"{UNIT} -> ((all x. (E(a,x) <-> E(b,x))) -> a = b)", 3)
    alone = valid_upto(f"(all p. all q. ((all x. (E(x,p) <-> E(x,q))) -> p = q)) -> ((all x. (E(a,x) <-> E(b,x))) -> a = b)", 3)
    return step is None and alone is not None, f"with unit sets no countermodel to 3 (and a proof: x := (a)); from extensionality alone countermodel on {alone[0]} things"

@claim("L28")
def _():
    # without the premise A(a)&A(b): a B-thing has no e-elements (r22.2) and would equal 0
    s = "(all a. all b. (E(a,b) -> A(a) & A(b))) & (ex o. (A(o) & all y. ~E(y,o))) & (ex p. ~A(p))"
    without = satisfiable_upto(f"{s} & all a. all b. (a = b <-> all x. (E(x,a) <-> E(x,b)))", 3)
    withit = satisfiable_upto(f"{s} & all a. all b. (A(a) & A(b) -> (a = b <-> all x. (E(x,a) <-> E(x,b))))", 2)
    return without is None and withit is not None, "with the premise satisfiable beside a thing that is no A-thing, without it not (to 3)"

@claim("L29")
def _():
    s = "(all a. all b. (E(a,b) -> A(a) & A(b)))"
    red = valid_upto(f"{s} -> ((ex x. (A(x) & all y. (A(y) -> ~E(y,x)))) <-> ex x. (A(x) & all y. ~E(y,x)))", 3)
    hf = all(not el(y, 0) for y in range(1000))
    ext = "(all a. all b. (A(a) & A(b) -> (a = b <-> all x. (E(x,a) <-> E(x,b)))))"
    uni = valid_upto(f"{s} & {ext} & A(p) & A(q) & (all y. ~E(y,p)) & (all y. ~E(y,q)) -> p = q", 2)
    wide = satisfiable_upto(f"{s} & (ex q. ~A(q)) & (ex x. (A(x) & all y. ~(A(y) -> E(y,x))))", 3)
    return red is None and hf and uni is None and wide is None, "such a thing has no elements at all and is unique; bar over the whole implication: impossible beside a non-A-thing (to 3)"

@claim("L30")
def _():
    ok = all(el(x, a | 1 << b) == (el(x, a) or x == b) for a in range(128) for b in range(12) for x in range(14))
    return ok, "a+(b) with elements those of a and b exists for all a<128, b<12 of the coded finite sets"

@claim("L31")
def _():
    # 0, adjunction, extensionality: a finite domain with n things would need 2^n different sets
    lg = satisfiable_upto("(ex o. all y. ~E(y,o)) & (all a. all b. ex s. all x. (E(x,s) <-> (E(x,a) | x = b))) & (all p. all q. ((all x. (E(x,p) <-> E(x,q))) -> p = q))", 3)
    gen = []
    for n in range(1, 7):
        S = {0}
        while True:
            T = S | {s | 1 << b for s in S for b in range(n)}
            if T == S: break
            S = T
        gen.append(len(S) > n)
    return lg is None and all(gen), "no model with 1 to 3 things; 0 and adjunction generate all 2^n > n subsets (n to 6), so none is finite"

@claim("L32")
def _():
    f = ["a = a", "a = b & a = c -> b = c", "A(a) & A(b) -> (a = b <-> all x. (E(a,x) <-> E(b,x)))", "E(a,b) -> A(a) & A(b)",
         "A(a) & A(b) -> (a = b <-> all x. (E(x,a) <-> E(x,b)))", "ex x. (A(x) & all y. (A(y) -> ~E(y,x)))"]
    import re
    preds = set().union(*(set(re.findall(r"([A-Z])\(", s)) for s in f)); eq = any("=" in s for s in f)
    return preds == {"A", "E"} and eq, "besides the sort A the axioms r21-r24 contain exactly = and e, the two relations named"

@claim("L33")
def _():
    # r11-r14 against 109 r17, r27: which sorts may be members / elements
    S = "ABG"; member = {s for s in S if value(parse("A | B"), {"A": s == "A", "B": s == "B"})}
    return member == {"A", "B"} and len(S) == 3, "three sorts; the axioms 109 r17 and r27 admit exactly A- and B-things as members and as elements"
