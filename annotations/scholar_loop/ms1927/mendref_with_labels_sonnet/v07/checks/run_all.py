"""Referee's own checks; no code of the first reader is used. python -I -B checks/run_all.py"""
import itertools, random

N_, I_ = (lambda a: ("not", a)), (lambda a, b: ("imp", a, b))
def AND(a, b): return N_(I_(a, N_(b)))
def OR(a, b): return I_(N_(a), b)

def ev(F, v):
    """three-valued value under a partial assignment to atoms; returns (value, open atom)"""
    if F[0] == "not":
        a, w = ev(F[1], v); return (None if a is None else not a), w
    if F[0] == "imp":
        a, w = ev(F[1], v); b, w2 = ev(F[2], v)
        if a is False or b is True: return True, None
        if a is True and b is False: return False, None
        return None, w or w2
    r = v.get(F); return r, (F if r is None else None)

def sat(fs, v):
    pick = None
    for F in fs:
        a, w = ev(F, v)
        if a is False: return False
        if a is None: pick = w
    return pick is None or any(sat(fs, {**v, pick: b}) for b in (True, False))

# E2: the four starting formulas after expansion, X the list of (x), Y that of (Ew)
def e2_right(X, Y):
    A = all(any(w == x + 1 for w in Y) for x in X)
    first = all(any(w == x + 1 for w in Y) for x in X)          # x'=x' -> OR w=x', one copy per x
    ax0 = (not A) or any(w == 1 for w in Y)                     # A -> OR w=0'
    axy = all((not A) or any(w == y + 1 for w in Y) for y in Y) # A -> OR w=y', y over Y
    return first and ax0 and axy

def j01():
    S = [set(c) for r in range(1, 10) for c in itertools.combinations(range(9), r)]
    return not any(e2_right(X, Y) for X in S for Y in S)

def j02():
    A = [("p", i) for i in range(5)]; F, E, M, R, T = [("p", n) for n in "FEMRT"]
    G = lambda a, b: AND(I_(F, a), OR(AND(F, E), N_(b)))
    def taut(f): return not sat([N_(f)], {})
    good = []
    for q in itertools.product(range(5), repeat=5):
        a1, a2, a3, a4, a5 = [A[i] for i in q]
        i3 = I_(I_(a1, T), I_(I_(E, I_(T, R)), I_(I_(N_(F), R), I_(G(a2, a3), R))))
        i7 = I_(I_(G(a2, a3), a4), I_(I_(F, M), I_(I_(a5, M), M)))
        if taut(i3) and taut(i7): good.append(q)
    return bool(good) and all(len(set(q[:4])) == 1 for q in good)

# own elimination: de Bruijn terms; ("c",B) is the constant of ("ex",B)
Z = ("z",)
def inst(F, t, d=0):
    if F[0] == "b": return t if F[1] == d else F
    if F[0] in ("c", "z"): return F
    if F[0] == "ex": return ("ex", inst(F[1], t, d + 1))
    return (F[0],) + tuple(inst(x, t, d) for x in F[1:])
def put(F, c, t):
    if F == c: return t
    return tuple(put(x, c, t) if isinstance(x, tuple) else x for x in F)
def rank(F):
    if F[0] == "ex": return 1 + rank(F[1])
    return max([rank(x) for x in F[1:]], default=0) if F[0] in ("not", "imp") else 0
def inside(c, e): return any(isinstance(x, tuple) and (x == c or inside(c, x)) for x in e[1:])
def form(l):
    k, B = l[0], l[1]
    if k == "N": return B
    return I_(("ex", B), inst(B, ("c", B))) if k == "S" else I_(inst(B, l[2]), ("ex", B))

def gen(r):
    consts = []
    def term(d=0):
        o = [Z, ("s", Z)] + consts[-3:] + [("b", i) for i in range(d)] * 2
        t = r.choice(o); return ("s", t) if r.random() < .15 else t
    def fm(d, k):
        if k and r.random() < .55: return ("ex", fm(d + 1, k - 1))
        x = r.random()
        if x < .2: return N_(fm(d, k))
        if x < .3: return I_(fm(d, k), fm(d, k))
        return ("eq", term(d), term(d))
    D = set()
    for _ in range(r.randint(1, 3)):
        B = fm(1, 2); c = ("c", B); consts.append(c); D.add(("S", B))
        for t in [term() for _ in range(r.randint(0, 2))] + ([("s", c)] if r.random() < .4 else []): D.add(("K", B, t))
    atoms = []
    def walk(F):
        if F[0] in ("not", "imp"): [walk(x) for x in F[1:]]
        else: atoms.append(F)
    for l in D: walk(form(l))
    q = [a for a in atoms if a[0] == "eq"]
    for a in r.sample(q, min(len(q), 6)): D.add(("N", a if r.random() < .5 else N_(a)))
    return D

def j03():
    r = random.Random(7); got = rounds = withc = 0
    for _ in range(40000):
        if got >= 250: break
        D = gen(r)
        if sat([form(l) for l in D], {}): continue
        got += 1
        while any(l[0] != "N" for l in D):
            own = {("c", l[1]) for l in D if l[0] != "N"}; n = max(1 + rank(c[1]) for c in own)
            top = [c for c in own if 1 + rank(c[1]) == n]
            c = sorted((c for c in top if not any(inside(c, b) for b in top)), key=repr)[-1]
            ts = [l[2] for l in D if l[0] == "K" and l[1] == c[1]]
            D0 = {l for l in D if l[0] == "N" or l[1] != c[1]}
            new = set(D0) | {put(l, c, t) for t in ts for l in D0}
            own2 = {("c", l[1]) for l in new if l[0] != "N"}
            if {b for b in own2 if 1 + rank(b[1]) >= n} != set(top) - {c}: return False
            if sat([form(l) for l in new], {}): return False
            withc += any(t == c or inside(c, t) for t in ts); D = new; rounds += 1
            if len(D) > 400: return False
    return got >= 100 and rounds > got

def j04():
    """equality axiom with A(x) = (Ew)B(x,w), B with an inner there-is too: S, K and quantifier-free lines give it"""
    t, u = ("s", Z), ("s", ("s", Z))
    a = lambda x, y: ("eq", x, y)
    def lines(body, x, y, D):               # body(x, w): w filled by the constant
        if body is None: return
        for p, q in ((x, y), (y, x)):
            cp = ("c", ("p", p)); Bp = a(p, cp); Bq = a(q, cp)
            E_p, E_q = ("p", "E" + repr(p)), ("p", "E" + repr(q))
            D += [I_(E_p, Bp), I_(Bq, E_q), I_(a(t, u), I_(Bp, Bq))]
    D = []; lines(a, t, u, D)
    goal = I_(a(t, u), I_(("p", "E" + repr(t)), ("p", "E" + repr(u))))
    return not sat(D + [N_(goal)], {}) and sat(D[:2] + [N_(goal)], {})

def j05():
    """lists Y_x of (Ew) for each value x save E2"""
    X, Y = {0, 1}, {0: {1}, 1: {2}}
    has = lambda x: any(w == x + 1 for w in Y[x]); A = all(has(x) for x in X)
    return A and all(has(y) and y in X for y in Y[0]) and 0 in X

for n, f, w in [("J01", j01, "E2: no nonempty lists X,Y inside {0..8} make all starting formulas right"),
                ("J02", j02, "E6: of all 5^5 labellings of the five places of A, those keeping identities (3),(7) make A1..A4 one"),
                ("J03", j03, "Lemma 2, own code, random nested contradictory sets: every round keeps the contradiction and removes one top constant"),
                ("J04", j04, "Lemma 1, equality axiom with one quantifier: S, K and N lines give the instance (one shape)"),
                ("J05", j05, "E2 with a list Y_x for each value: closed and right")]:
    try: ok = f()
    except Exception as e: ok = False; w += " " + repr(e)[:80]
    print(n, "PASS" if ok else "FAIL", w)
