"""Referee's own checks for group III (pp. 109-110) and I-IV.  Run: python -I -B checks/run_all.py
Pairs are tagged tuples ('p', x, y); epsilon is an ARBITRARY relation, since the class theorem may use no more."""
import ast, itertools, os, random
random.seed(5)
F = frozenset
def pr(x, y): return ('p', x, y)
def isp(t): return isinstance(t, tuple) and t[0] == 'p'
# operations of III 5)-8)
def dom(R): return F(t[1] for t in R)
def con(R): return F(pr(t[2], t[1]) for t in R)
def cart(m, n): return F(pr(x, y) for x in m for y in n)
def s7a(R): return F(pr(t[1][1], t[2]) for t in R)
def s7b(R): return F(pr(t[1][2], t[2]) for t in R)
def s8a(R, m): return F(t for t in R if pr(t[1][1], t[2]) in m)
def s8b(R, m): return F(t for t in R if pr(t[1][2], t[2]) in m)
def tup(v):
    t = v[0]
    for x in v[1:]: t = pr(t, x)
    return t
def power(V, n):
    r = V
    for _ in range(n - 1): r = cart(r, V)
    return r
def place(R, i, j, n, V):
    """class of the n-tuples over V with (x_i, x_j) in R"""
    if i > j: return place(con(R), j, i, n, V)
    if i == j: R = cart(V, dom(R & F(pr(x, x) for x in V))) if i > 1 else dom(R & F(pr(x, x) for x in V))
    if i == j:
        r = R if i == 1 else cart(power(V, i - 1), dom(con(R)))
    elif j == 2: r = R & cart(V, V)
    elif i == j - 1: r = s8b(power(V, j), R)
    else: r = s8a(power(V, j), place(R, i, j - 1, j - 1, V))
    for _ in range(n - j): r = cart(r, V)
    return r

def j01():
    V = F(range(3)); cells = list(itertools.product(range(3), repeat=2)); c = bad = 0
    for b in range(512):
        e = F(pr(*x) for k, x in enumerate(cells) if b >> k & 1)
        for n in (2, 3, 4):
            if n == 4 and b % 16: continue
            for i in range(1, n + 1):
                for j in range(1, n + 1):
                    c += 1
                    bad += place(e, i, j, n, V) != F(tup(v) for v in itertools.product(V, repeat=n) if pr(v[i-1], v[j-1]) in e)
    return not bad, f"placing x_i eps x_j in n places by 3),5),6),8): every relation on 3 things, {c} cases, {bad} wrong"

def j02():
    V = F(range(3)); cells = list(itertools.product(range(3), repeat=2)); c = bad = 0
    I = F(pr(x, x) for x in V)
    for b in range(512):
        e = F(pr(*x) for k, x in enumerate(cells) if b >> k & 1); E = lambda x, y: pr(x, y) in e
        # there is y for all z: (z eps x <-> z eps y) & not x eps y    (y place 2, z place 3)
        a, d, U = place(e, 3, 1, 3, V), place(e, 3, 2, 3, V), power(V, 3)
        diff = (a - (a & d)) | (d - (a & d))
        r = dom((cart(V, V) - dom(diff)) & (cart(V, V) - place(e, 1, 2, 2, V)))
        c += 1; bad += r != F(x for x in V if any(all(E(z, x) == E(z, y) for z in V) and not E(x, y) for y in V))
        for q in V:      # an A-thing as FIRST member: q eps x; the reader treats x eps q only
            c += 1; bad += dom(con(e & cart(F([q]), V))) != F(x for x in V if E(q, x))
    return not bad, f"one formula with E,A and the parameter case 'a eps x' the reader leaves out, by {{a}}: {c} cases, {bad} wrong"

def j03():
    base = [0, 1]; V = F(base) | F(pr(x, y) for x in base for y in base); V |= F([pr(pr(0, 1), 1)])
    T = F(pr(x, x) for x in V | cart(V, V)) & cart(cart(V, V), V)
    P1, P2 = s7a(T), s7b(T)
    ok = P1 == F(pr(z[1], z) for z in V if isp(z)) and P2 == F(pr(z[2], z) for z in V if isp(z))
    ok &= all(((pr(x, z) in P1) and (pr(y, z) in P2)) == (z == pr(x, y)) for x in V for y in V for z in V)
    return ok, "3) cut with (VxV)xV and 7) give 'x is first', 'y is second member of z'; their conjunction is Phi"

def j04():
    t = [pr(pr(x, y), z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]; p = [pr(x, y) for x in (0, 1) for y in (0, 1)]
    bad = n = 0
    for b in range(256):
        R = F(x for k, x in enumerate(t) if b >> k & 1)
        for c in range(16):
            m = F(x for k, x in enumerate(p) if c >> k & 1); n += 1
            # with the one demand of p. 112 r10 (rot) in place of 7), 8)
            rot = lambda S: F(pr(x[1][1], pr(x[1][2], x[2])) for x in S)
            inv = lambda S: F(pr(pr(x[1], x[2][1]), x[2][2]) for x in S)
            bad += s8b(R, m) != R & inv(cart(F((0, 1)), m)) or s7b(R) != dom(con(rot(R)))
    return not bad, f"second half of 8) and of 7), which K08 leaves partly untested ({n} cases)"

def j05():
    """Model with two unpaired B-things p, q: every demand of III commutes with the swap, 9) included."""
    A = ['0', '1', '2']; mem = {'1': ['0'], '2': ['0', '1']}
    def sw(x): return {'P': 'Q', 'Q': 'P'}.get(x, x) if not isp(x) else pr(sw(x[1]), sw(x[2]))
    im = lambda m: F(map(sw, m)); B = A + ['P', 'Q']
    two = [pr(x, y) for x in B for y in B]; tri = [pr(x, y) for x in two for y in B]; ok = True
    for _ in range(300):                       # arbitrary classes, not invariant ones: equivariance is the lemma
        m, n = F(random.sample(B + two, 9)), F(random.sample(B + two, 9)); R = F(random.sample(two, 8)); T = F(random.sample(tri, 20))
        for f, a in [(F.union, (m, n)), (F.intersection, (m, n)), (F.difference, (m, n)), (dom, (R,)), (con, (R,)),
                     (cart, (m, n)), (s7a, (T,)), (s7b, (T,)), (s8a, (T, R)), (s8b, (T, R))]:
            ok &= im(f(*a)) == f(*map(im, a))
    E = F(pr(x, y) for y in mem for x in mem[y]); I = F(pr(x, x) for x in B + two)
    ch = [F(pr(x, y) for x, y in zip(mem, v)) for v in itertools.product(*mem.values())]
    ok &= im(E) == E and im(I) == I and all(im(c) == c for c in ch) and im(F(['P'])) != F(['P'])
    return ok, "swap of two unpaired B-things: 2)-8) equivariant, classes of 3), 4) and all choice classes of 9) fixed, {p} not"

def j06():
    """IV without III asks for nothing: sets 0, 1={0}, 2={0,1}; the subset {1} of 2 is missing."""
    M = {'0': F(), '1': F('0'), '2': F('01')}
    def iv1(G): return all(any(m == s for s in M.values()) for m in G if any(m <= s for s in M.values()))
    return iv1([F()]) and iv1([]) and not iv1([F(), F('1')]), \
        "separation IV 1 holds for a non-separative domain when the only class is empty; one unit class of III 1) breaks it"

def j07():
    S = [F()]
    for _ in range(3): S = list({F(c) for r in range(len(S) + 1) for c in itertools.combinations(S, r)})
    seen = {F([F([x]), F([F(), F([y])])]) for x in S for y in S}
    return len(S) == 16 and len(seen) == 256, "pair ((x),(0,(y))) of p. 111 r20 is one-to-one on the 16 sets of rank < 4"

def j08():
    ok = True; S = list('0abcdefg')
    for x in S:
        for y in S:
            R = cart(F('0'), cart(F([x]), F([y])))
            ok &= dom(R) == F('0') and len({t[1] for t in R}) == len(R) and dom(con(R)) == F([pr(x, y)])
    return ok, "IV 2 as worded: {0}x({x}x{y}) forces A((x,y)) for every two A-things, not only for (0,0)"

def j09():
    cells = list(itertools.product(range(3), repeat=2))
    ok = True
    for b in range(512):
        e = {x for k, x in enumerate(cells) if b >> k & 1}
        ok &= not any(all(((x, r) in e) == ((x, x) not in e) for x in range(3)) for r in range(3))
    return ok, "no relation on 3 things gives Russell's class the members of a thing (step S16)"

def j10():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'proof', 'checks', 'run_all.py')
    fn = {f.name: {n.id for n in ast.walk(f) if isinstance(n, ast.Name)} for f in ast.parse(open(p).read()).body if isinstance(f, ast.FunctionDef)}
    miss = 'conv' not in fn['k08'] and 'eight_yz' not in fn['k08']
    uni = [k for k in fn if 'union' in fn[k] and k != 'union']
    return miss and uni == ['k07'], "first reader's K08 never calls the converse nor the second half of 8); union occurs in K07 only"

for k, f in sorted(globals().copy().items()):
    if k[0] == 'j' and k[1:].isdigit():
        try: g, m = f()
        except Exception as e: g, m = False, repr(e)
        print(k.upper(), 'PASS' if g else 'FAIL', m)
