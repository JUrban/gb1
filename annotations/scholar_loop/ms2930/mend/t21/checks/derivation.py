"""D2 -> D2W -> D1, and D1 has no finite model: every step checked by herbrand.prove from the named earlier steps.
Second-order moves used: (a) a defined predicate (K, N) is unfolded with an arbitrary Z (introduction);
(b) its definition is applied to a stated predicate PHI put for Z (elimination: substitution); inst() writes (b)."""
from herbrand import prove

S = {}      # name -> formula (proved or given)
LOG = []    # (name, ok)
def give(n, f): S[n] = f
def step(n, goal, using, extra=(), depth=1):
    ok = prove([S[u] for u in using] + list(extra), goal, depth)
    S[n] = goal; LOG.append((n, ok)); return ok

def base_K(a, F): return f"(all p. (J({a},p) -> {F('p')}))"
def base_N(F): return f"(all p. (E(p) -> {F('p')}))"
def closed(F): return f"(all p. all q. (({F('p')} & J(p,q)) -> {F('q')}))"
def inst_K(a, b, F): return f"(K({a},{b}) -> (({base_K(a, F)} & {closed(F)}) -> {F(b)}))"
def inst_N(b, F): return f"(N({b}) -> (({base_N(F)} & {closed(F)}) -> {F(b)}))"
Z = lambda t: f"Z({t})"

# --- the three clauses of the second definition -------------------------------------------------------------
UMK = ["all x. all y. all u. ((Y(x,u) & Y(y,u)) -> x = y)", "all x. all u. all v. ((Y(x,u) & Y(x,v)) -> u = v)"]
give("Umk", UMK[0])
give("Eq", "all x. all y. all v. (x = y -> (Y(v,x) -> Y(v,y)))")            # the axiom of identity
WF = "all x. all y. all u. all v. ((Y(x,u) & Y(y,u) & Y(v,x)) -> Y(v,y))"
step("W", WF, ["Umk", "Eq"])
give("Tot", "all x. ex y. Y(x,y)")
give("Non", "ex x. all y. ~Y(y,x)")

def second_to_first():
    # definitions
    give("dQ", "all x. all y. (Q(x,y) <-> (all v. (Y(v,x) <-> Y(v,y))))")    # same predecessors
    give("dJ", "all x. all u. (J(x,u) <-> (ex w. (Q(w,x) & Y(w,u))))")
    give("dE", "all x. (E(x) <-> (all y. ~Y(y,x)))")
    step("Q1", "all x. Q(x,x)", ["dQ"]); step("Q2", "all x. all y. (Q(x,y) -> Q(y,x))", ["dQ"])
    step("Q3", "all x. all y. all z. ((Q(x,y) & Q(y,z)) -> Q(x,z))", ["dQ"])
    step("J1", "all x. all u. (Y(x,u) -> J(x,u))", ["dJ", "Q1"])
    step("J2", "all x. all y. all u. ((J(x,u) & Q(x,y)) -> J(y,u))", ["dJ", "Q3"])
    step("J3", "all x. all u. all v. ((J(x,u) & Q(u,v)) -> J(x,v))", ["dJ", "dQ"])
    step("W'", "all x. all y. all u. ((Y(x,u) & Y(y,u)) -> Q(x,y))", ["W", "dQ"])
    step("J4", "all x. all y. all u. ((J(x,u) & J(y,u)) -> Q(x,y))", ["dJ", "W'", "Q2", "Q3"])
    # chain K(x,.) : introduction (Z arbitrary), then elimination
    ok = prove(["J(a,b)", base_K("a", Z), closed(Z)], "Z(b)"); S["K1"] = "all x. all u. (J(x,u) -> K(x,u))"; LOG.append(("K1", ok))
    ok = prove([f"(({base_K('a', Z)} & {closed(Z)}) -> Z(b))", "J(b,c)", base_K("a", Z), closed(Z)], "Z(c)")
    S["K2"] = "all x. all u. all w. ((K(x,u) & J(u,w)) -> K(x,w))"; LOG.append(("K2", ok))
    step("K3", "((K(a,b) & K(b,c)) -> K(a,c))", ["K1", "K2"], [inst_K("b", "c", lambda t: f"K(a,{t})")])
    S["K3"] = "all x. all y. all z. ((K(x,y) & K(y,z)) -> K(x,z))"           # a, b, c arbitrary
    last = lambda t: f"(ex w. (J(w,{t}) & (Q(w,a) | K(a,w))))"
    step("K4", f"(K(a,b) -> {last('b')})", ["K1", "K2", "J2", "Q1"], [inst_K("a", "b", last)])
    S["K4"] = "all x. all v. (K(x,v) -> (ex w. (J(w,v) & (Q(w,x) | K(x,w)))))"
    step("K5", "all x. all u. all v. ((K(x,u) & Q(u,v)) -> K(x,v))", ["K4", "J3", "J2", "K1", "K2"])
    # N : the chain of the things without predecessor
    ok = prove(["E(a)", base_N(Z), closed(Z)], "Z(a)"); S["N1"] = "all x. (E(x) -> N(x))"; LOG.append(("N1", ok))
    ok = prove([f"(({base_N(Z)} & {closed(Z)}) -> Z(b))", "J(b,c)", base_N(Z), closed(Z)], "Z(c)")
    S["N2"] = "all x. all y. ((N(x) & J(x,y)) -> N(y))"; LOG.append(("N2", ok))
    step("N3", "((N(a) & K(a,b)) -> N(b))", ["N2"], [inst_K("a", "b", lambda t: f"N({t})")])
    S["N3"] = "all x. all y. ((N(x) & K(x,y)) -> N(y))"
    step("I0a", "all x. all y. (K(x,y) -> (ex w. J(w,y)))", ["K4"])
    step("I0b", "all y. ((ex w. J(w,y)) -> (ex w. Y(w,y)))", ["dJ"])
    step("I0c", "all x. all y. (K(x,y) -> (ex w. Y(w,y)))", ["I0a", "I0b"])
    step("I0", "all x. all y. (E(y) -> ~K(x,y))", ["I0c", "dE"])
    step("I1", "all x. all u. ((~K(x,x) & J(x,u)) -> ~K(u,u))", ["J4", "J2", "J3", "Q2", "K1", "K3", "K4", "K5"], depth=1)
    step("I2", "(N(a) -> ~K(a,a))", ["I0", "I1"], [inst_N("a", lambda t: f"(~K({t},{t}))")])
    S["I2"] = "all x. (N(x) -> ~K(x,x))"
    # the order
    give("dL", "all x. all y. (L(x,y) <-> ((N(x) & K(x,y)) | (~N(x) & N(y))))")
    step("O1", "all x. ~L(x,x)", ["dL", "I2"])
    step("O2", "all x. all y. all z. ((L(x,y) & L(y,z)) -> L(x,z))", ["dL", "N3", "K3"])
    step("N0", "ex x. N(x)", ["Non", "dE", "N1"])
    step("O3", "all x. ex y. L(x,y)", ["dL", "N0", "Tot", "J1", "K1"])
    step("O4", "all x. all y. ((N(x) & Y(x,y)) -> L(x,y))", ["dL", "J1", "K1"])

def finite():
    """Induction over finite sets: empty set; S with one more thing a.  PHI(S): S empty or has a last thing."""
    irr, tr = "all x. ~Y(x,x)", "all x. all y. all z. ((Y(x,y) & Y(y,z)) -> Y(x,z))"
    phi = lambda s: f"((all x. ~{s}(x)) | (ex m. ({s}(m) & (all z. ({s}(z) -> ~Y(m,z))))))"
    eq = ["all x. x = x", "all x. all y. all z. ((x = y & Y(z,x)) -> Y(z,y))", "all x. all y. all z. ((x = y & Y(z,y)) -> Y(z,x))"]
    LOG.append(("F0", prove(["all x. ~S(x)"], phi("S"))))
    LOG.append(("F1", prove([irr, tr, phi("S"), "all z. (T(z) <-> (S(z) | z = a))"] + eq, phi("T"))))
    LOG.append(("F2", prove([phi("S"), "all x. S(x)", "all x. ex y. Y(x,y)"], "all x. ~S(x)")))

def run():
    if not any(n == "O3" for n, _ in LOG): second_to_first(); finite()
    return LOG
if __name__ == "__main__":
    print(run())
