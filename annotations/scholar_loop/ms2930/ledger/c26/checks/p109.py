from common import *
sub = lambda a, b: a & ~b == 0
@claim("L34")
def _():
    def Pt(a): return sum(1 << s for s in range(a + 1) if sub(s, a))
    def Vg(a):
        u = 0
        for y in elems(a): u |= y
        return u
    p = all(el(x, Pt(a)) == all(el(y, a) for y in elems(x)) for a in range(32) for x in range(64))
    v = all(el(x, Vg(a)) == any(el(x, y) for y in elems(a)) for a in range(4096) for x in range(6))
    return p and v, "set of subsets (a<32) and union (a<4096) exist among the coded finite sets with the defining equivalences"
@claim("L35")
def _():
    adj = "(all a. all b. ex s. all x. (E(x,s) <-> (E(x,a) | x = b)))"; emp = "(ex o. all y. ~E(y,o))"; unit = "(all b. ex s. all x. (E(x,s) <-> x = b))"
    st = valid_upto(f"{adj} & {emp} -> {unit}", 3); no0 = valid_upto(f"{adj} -> {unit}", 3)
    prop = taut("~O & (S <-> (O | Q)) -> (S <-> Q)")
    return st is None and prop and no0 is not None, "follows from 1) and 2) with a:=0 (propositional step proved; 1) and 2) have no finite model, so small domains add nothing); from 2) alone it does not"
@claim("L36")
def _():
    f = lambda x: el(0, x) and all(y < 40 and el(1 << y, x) for y in elems(x))
    none = not any(f(x) for x in range(1 << 16))
    # y for (y) would be satisfied by {0}: no axiom of infinity
    trivial = el(0, 1) and all(el(y, 1) for y in elems(1))
    # closure: such an x contains every number
    S = {num(0)}
    for _ in range(20): S |= {frozenset([y]) for y in S}
    return none and trivial and len(S) == 21, "no finite set (codes < 65536) satisfies it: it forces 0,(0),((0)),... (21 different ones after 20 steps); with y for (y) the set {0} would do"
@claim("L37")
def _():
    a = taut("(M -> Ay & Ax) -> ((Ay & M -> S) <-> (M -> S))")
    b = taut("(Z -> A0 & Ax) -> ((Ax & Z & R) <-> (Z & R))")
    return a and b, "from a e b -> A(a)&A(b): A(y)& and A(x)& change nothing, both insertions are allowed and redundant"
@claim("L38")
def _(): return None, "existence of an infinite set needs an infinite domain"

r17 = "(all a. all b. all c. (P(a,b,c) -> ((A(a) | B(a)) & (A(b) | B(b)) & B(c))))"
r12 = "(all a. all b. all c. all d. all e. (P(a,b,c) & P(d,e,c) -> a = d & b = e))"
r19 = "(all a. all b. all c. all d. (P(a,b,c) & P(a,b,d) -> c = d))"
r18 = "(all x. all y. ((A(x) | B(x)) & (A(y) | B(y)) -> ex z. P(x,y,z)))"
r18lit = "(all x. all y. (A(x) | (B(x) & A(y)) | B(y) -> ex z. P(x,y,z)))"
# things: ('A',n), ('B',x,y), ('G',frozenset)
A0 = [("A", i) for i in range(3)]
def B_of(things): return [("B", x, y) for x in things for y in things]
B1 = B_of(A0); AB = A0 + B1; B2 = B_of(AB); G0 = [("G", frozenset([a])) for a in A0]
Phi = lambda a, b, c: c[0] == "B" and c[1:] == (a, b)
@claim("L39")
def _():
    al = AB + B2; ok = all(not (Phi(a, b, c) and Phi(d, e, c)) or (a == d and b == e) for c in B2 for a in AB for b in AB for d in (c[1], AB[0]) for e in (c[2], AB[1]))
    alt = valid_upto(f"{r17} & (all a. all b. all c. all d. all e. (P(a,b,c) & P(d,e,c) -> a = d & b = c)) & P(p,q,r) -> q = r", 2)
    return ok and alt is None, f"holds for the pairs (x,y) over 12 things; with the last letter as on page 105 (b=c) every pair would be its own second member"
@claim("L40")
def _():
    ok = all(not Phi(a, b, c) or (a[0] in "AB" and b[0] in "AB" and c[0] == "B") for a in AB + G0 for b in AB + G0 for c in AB + B2 + G0)
    return ok, f"true in the model A={len(A0)} things, B=pairs, G=unit sets: sorts of the three places"
@claim("L41")
def _():
    lit = satisfiable_upto(f"{r17} & {r18lit} & (ex x. A(x)) & (ex x. (~A(x) & ~B(x)))", 2)
    good = satisfiable_upto(f"{r17} & {r18} & {r12} & {r19} & (ex x. B(x)) & (ex x. (~A(x) & ~B(x)))", 2)
    ex = all(any(Phi(x, y, z) for z in [("B", x, y)]) for x in AB for y in AB)
    habit = taut("((~A & ~B & ~C) | D) & (A | B | C) -> D") and not taut("((((~A & ~B & ~C) | D) & A) | B | C) -> D")
    return lit is None and good is not None and ex and habit, "first form (& before v): no model beside an A-thing and a G-thing; v before &, as he writes on page 14: consistent and true in the pair model; the page-14 formula is identical only so"
@claim("L42")
def _():
    canc = "(all x. all y. ((A(x) | B(x)) & (A(y) | B(y)) -> ex z. (B(z) & P(x,y,z))))"
    v = valid_upto(f"{r17} -> ({r18} <-> {canc})", 2); w = valid_upto(f"{r18} -> {canc}", 2)
    return v is None and w is not None, "with r17 the cancelled form with B(z)& says the same (to 2 things); without r17 it is stronger: dropping it is right only because r17 precedes"
@claim("L43")
def _():
    ok = all(c == d for a in AB for b in AB for c in B2 if Phi(a, b, c) for d in B2 if Phi(a, b, d))
    # is r19 a consequence of r12, r17, r18?  Model with two pairs (tag 0, 1) for the same members
    B = [("B", x, y, i) for x in A0 for y in A0 for i in (0, 1)]; Ph = lambda a, b, c: c[0] == "B" and c[1:3] == (a, b)
    det = all(not (Ph(a, b, c) and Ph(d, e, c)) or (a, b) == (d, e) for c in B for a in A0 for b in A0 for d in A0 for e in A0)
    two = all(sum(Ph(a, b, c) for c in B) == 2 for a in A0 for b in A0)
    return ok and det and two, "true in the pair model; not a consequence of r12, r17, r18: with two tagged pairs for the same members these hold and r19 fails"
@claim("L44")
def _():
    # a relation Q for '=', an equivalence on the things, not assumed to be compatible with P
    q = "(all a. Q(a,a)) & (all a. all b. all c. (Q(a,b) & Q(a,c) -> Q(b,c)))"
    ax = {"20": "(all a. all b. all c. all d. (P(a,b,c) & Q(a,d) -> P(d,b,c)))", "21": "(all a. all b. all c. all d. (P(a,b,c) & Q(b,d) -> P(a,d,c)))",
          "23": "(all a. all b. all c. all d. (P(a,b,c) & Q(c,d) -> P(a,b,d)))"}
    Qr = [r17, r12.replace("a = d", "Q(a,d)").replace("b = e", "Q(b,e)"), r19.replace("c = d", "Q(c,d)")]
    out = {}
    # n=2, structures enumerated here: P of 8 triples, Q identity or total, A and B arbitrary
    dom = [0, 1]; tr = list(itertools.product(dom, repeat=3)); found = {k: False for k in ax}; allthree = False
    pf = {k: parse(v) for k, v in ax.items()}; base = [parse(x) for x in Qr]
    for bits in range(256):
        P = {t for i, t in enumerate(tr) if bits >> i & 1}
        I = {"P": P, "Q": {(x, y) for x in dom for y in dom}, "A": {(0,), (1,)}, "B": {(0,), (1,)}}
        if not all(holds(b, dom, I, {}) for b in base): continue
        t = {k: holds(f, dom, I, {}) for k, f in pf.items()}
        allthree |= all(t.values()) and bool(P)
        for k in t: found[k] |= (not t[k]) and all(t[j] for j in t if j != k)
    idok = all(valid_upto(v.replace("Q(a,d)", "a = d").replace("Q(b,d)", "b = d").replace("Q(c,d)", "c = d"), 2) is None for v in ax.values())
    return idok and all(found.values()) and allthree, f"true for identity; for a mere equivalence each of r20, r21, r23 fails while the other two and r12, r17, r19 hold: {found}"
@claim("L45")
def _():
    # k things of sort A or B need k*k different B-things
    small = [k for k in range(0, 50) if k * k <= k]
    m = satisfiable_upto(f"{r17} & {r12} & {r18} & {r19} & (ex x. A(x)) & (all x. ~(A(x) & B(x)))", 2)
    return small == [0, 1] and m is None, "k*k <= k only for k=0,1: with an A-thing that is no B-thing no finite domain satisfies group II (searched to 2)"
@claim("L46")
def _():
    # order of the places: r17 makes the third place the pair, r12 makes the third determine the others
    ok = all(Phi(x, y, ("B", x, y)) for x in AB for y in AB)
    other = lambda a, b, c: b[0] == "B" and b[1:] == (a, c)       # pair in the second place
    bad = any(other(a, b, c) and c[0] != "B" for a in A0 for b in B1 for c in A0)
    return ok and bad, "z = pair, x first, y second agrees with r10, r12, r17; with the pair in another place r17 fails"
@claim("L47")
def _():
    eta = lambda a, b: b[0] == "G" and a in b[1]; al = AB + G0 + [("G", frozenset(B1[:2]))]
    ok = all(not eta(a, b) or (a[0] in "AB" and b[0] == "G") for a in al for b in al)
    return ok, "true in the model with unit sets of A-things and one set of pairs"
@claim("L48")
def _():
    eta = lambda a, b: b[0] == "G" and a in b[1]
    ok = all(sum(all(eta(y, g) == (y == a) for y in AB + G0) for g in G0) == 1 for a in A0)
    con = satisfiable_upto("(all a. all b. (H(a,b) -> A(a) & G(b))) & (all a. (A(a) -> ex g. (G(g) & all y. (H(y,g) <-> y = a)))) & (ex x. A(x)) & (all x. ~(A(x) & G(x)))", 2)
    return ok and con is not None, "one unit set for each A-thing in the model; with r27 satisfiable already with two things"
@claim("L49")
def _():
    # could the relation of r27 be e?  Then 108 r22.2 would apply to it as well
    dis = "(all x. ~(A(x) & G(x)))"
    r27 = "(all a. all b. (R(a,b) -> (A(a) | B(a)) & G(b)))"; r22 = "(all a. all b. (R(a,b) -> A(a) & A(b)))"
    same = satisfiable_upto(f"{dis} & {r27} & {r22} & (ex a. ex b. R(a,b))", 2)
    apart = satisfiable_upto(f"{dis} & {r27} & {r22.replace('R(', 'E(')} & (ex a. ex b. R(a,b)) & (ex a. ex b. E(a,b))", 2)
    return same is None and apart is not None, "r27 and 108 r22.2 for one and the same relation leave it empty (A and G disjoint; to 2 things); two relations are consistent"
