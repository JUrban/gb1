"""Referee's own checks for u13 (no code of the first reader used).
Sets of finite rank are coded by numbers (Ackermann): x is an element of a iff bit x of a is 1."""
from itertools import product, combinations


def report(k, ok, text):
    print(k, 'PASS' if ok else 'FAIL', text)


# ---- R137
n = 65537
sieve = bytearray([1]) * (n + 1)
sieve[0] = sieve[1] = 0
for i in range(2, 257):
    if sieve[i]:
        for j in range(i * i, n + 1, i):
            sieve[j] = 0
report('J01', 2 ** 16 + 1 == n and sieve[n] == 1 and sum(sieve) == 6543,
       '65537 survives the sieve of Eratosthenes (6543 primes up to it)')
hits = [k for k in range(1, 17) if 2 ** k + 1 > 60000 and sieve[2 ** k + 1]]
report('J02', hits == [16], '2^n+1 > 60000 prime, n <= 16: only n = 16')


# ---- step 1: the levels
def els(a):
    return [i for i in range(a.bit_length()) if a >> i & 1]


def un(a):
    r = 0
    for x in els(a):
        r |= x
    return r


def subs(a):
    b = a
    while True:
        yield b
        if b == 0:
            return
        b = (b - 1) & a


# V_1..V_5 are the codes below 1, 2, 4, 16, 65536
size = [0, 1, 2, 4, 16, 65536]
ok = True
for lev in range(1, 6):
    for a in range(size[lev]):
        ok &= un(a) < size[lev]
        ok &= all(x < size[lev] for x in els(a))                 # transitive
report('J03', ok, 'V_1..V_5 transitive, union stays in the level (all 65536 sets)')

ok = True
for lev in range(1, 5):
    for a in range(size[lev]):
        p = 0
        for b in subs(a):
            ok &= b < size[lev]
            p |= 1 << b
        ok &= p < (1 << size[lev])                                # power set one level up
        ok &= all((a | 1 << c) < (1 << size[lev]) for c in range(size[lev]))
report('J04', ok, 'subsets stay in the level, power set and a+(c) one level up, V_1..V_4')

ok, fam, bad = True, 0, 0
for m in range(65536):
    es = els(m)
    if any(x & y for x, y in combinations(es, 2)):
        continue
    u = un(m)
    has = any(all(bin(r & x).count('1') == 1 for x in es) for r in subs(u))
    if 0 in es:
        ok &= not has
        bad += 1
    else:
        ok &= has and u < 65536
        fam += 1
report('J05', ok, 'choice in V_5: %d disjoint families without the null set all have a representative set '
       'inside the union, %d with the null set have none' % (fam, bad))

# V_4 taken as a structure by itself: which axioms hold inside
D = range(16)
E = lambda x, y: y >> x & 1
ext = all(a == b or any(E(x, a) != E(x, b) for x in D) for a in D for b in D)
uni = all(any(all(bool(E(x, v)) == any(E(x, y) and E(y, a) for y in D) for x in D) for v in D) for a in D)
sep = all(all(any(all(bool(E(x, b)) == bool(E(x, a) and s >> x & 1) for x in D) for b in D)
              for s in subs(a)) for a in D)
powr = [a for a in D if any(all(bool(E(z, p)) == all(not E(u, z) or E(u, a) for u in D) for z in D) for p in D)]
report('J06', ext and uni and sep and 0 < len(powr) < 16 and set(powr) == set(range(4)),
       'inside V_4: extensionality, separation, union hold; power set only for the sets of V_3 (so the limit is used)')

# numerals: x -> x+(x)
num = [0]
for k in range(4):
    num.append(num[-1] | 1 << num[-1])
report('J07', len(set(num)) == 5 and all(len(els(num[k])) == k and not (num[k].bit_length() > num[k])
                                         for k in range(5)),
       'null set and four successors: k-th has k elements and is not its own element')

# ---- no finite structure satisfies the axioms: extensionality, null set, adjunction, Russell instance of 2)
found = 0
tot = 0
for k in (1, 2, 3, 4):
    full = (1 << k) - 1
    for ext_ in product(range(full + 1), repeat=k):               # ext_[a] = extension of a
        tot += 1
        S = set(ext_)
        if len(S) < k or 0 not in S:
            continue
        if not all(e | 1 << x in S for e in S for x in range(k)):
            continue
        non = sum(1 << x for x in range(k) if not ext_[x] >> x & 1)
        if all(e & non in S for e in S):
            found += 1
report('J08', found == 0, 'no structure of 1..4 things satisfies uniqueness, null set, 1b) and one instance of 2) '
       '(%d structures)' % tot)


# ---- step 3: witness hull.  Formulas as functions, own evaluator; other formulas, structures of 4 things
def sat(f, e, dom, R):
    op = f[0]
    if op == 'in':
        return (e[f[1]], e[f[2]]) in R
    if op == 'eq':
        return e[f[1]] == e[f[2]]
    if op == 'not':
        return not sat(f[1], e, dom, R)
    if op == 'and':
        return all(sat(g, e, dom, R) for g in f[1:])
    return any(sat(f[2], dict(e, **{f[1]: d}), dom, R) for d in dom)


def fv(f):
    if f[0] in ('in', 'eq'):
        return set(f[1:])
    if f[0] == 'not':
        return fv(f[1])
    if f[0] == 'and':
        return set().union(*map(fv, f[1:]))
    return fv(f[2]) - {f[1]}


def sub(f):
    out = [f]
    for g in f[1:]:
        if isinstance(g, tuple):
            out += sub(g)
    return out


F = [('ex', 'x', ('not', ('ex', 'y', ('in', 'y', 'x')))),
     ('ex', 'y', ('and', ('in', 'y', 'x'), ('not', ('ex', 'z', ('and', ('in', 'z', 'y'), ('in', 'z', 'x')))))),
     ('ex', 'z', ('and', ('in', 'x', 'z'), ('in', 'y', 'z')))]
forms = [g for f in F for g in sub(f)]
exs = [g for g in forms if g[0] == 'ex']


def agree(H, dom, R):
    for g in forms:
        vs = sorted(fv(g))
        for v in product(H, repeat=len(vs)):
            e = dict(zip(vs, v))
            if sat(g, e, H, R) != sat(g, e, dom, R):
                return False
    return True


dom = (0, 1, 2, 3)
prs = list(product(dom, repeat=2))
ok, proper, nonempty, control = True, 0, 0, 0
x = 12345
for t in range(1500):
    x = (x * 1103515245 + 12345) % 2 ** 31
    mask = x >> 8 & 0xffff
    R = {p for i, p in enumerate(prs) if mask >> i & 1}
    H = set()
    while True:
        new = set(H)
        for g in exs:
            vs = sorted(fv(g))
            for v in product(sorted(H), repeat=len(vs)):
                e = dict(zip(vs, v))
                w = [d for d in dom if sat(g[2], dict(e, **{g[1]: d}), dom, R)]
                if w:
                    new.add(w[(t + len(vs)) % len(w)])            # any choice of witness, not the first
        if new == H:
            break
        H = new
    H = tuple(sorted(H))
    ok &= agree(H, dom, R)
    nonempty += bool(H)
    proper += 0 < len(H) < 4
    control += not agree((0, 1), dom, R)
report('J09', ok and proper > 100, 'witness hull agrees with the structure, sample of 1500 relations on 4 things '
       '(%d hulls non-empty, %d of them proper)' % (nonempty, proper))
report('J10', control > 0, 'control: the part {0,1}, not closed under witnesses, disagrees in %d of the 1500' % control)

# ---- first reader's K06 set-up rebuilt: how often is the hull a proper part?
A = [('ex', 'y', ('eq', 'y', 'y')), ('ex', 'x', ('not', ('ex', 'y', ('in', 'y', 'x')))),
     ('not', ('ex', 'x', ('not', ('ex', 'y', ('in', 'x', 'y'))))),
     ('ex', 'x', ('ex', 'y', ('and', ('in', 'x', 'y'), ('not', ('eq', 'x', 'y')))))]
fa = [g for f in A for g in sub(f) if g[0] == 'ex']
small = 0
d3 = (0, 1, 2)
p3 = list(product(d3, repeat=2))
for mask in range(512):
    R = {p for i, p in enumerate(p3) if mask >> i & 1}
    H = set()
    while True:
        new = set(H)
        for g in fa:
            vs = sorted(fv(g))
            for v in product(sorted(H), repeat=len(vs)):
                e = dict(zip(vs, v))
                w = [d for d in d3 if sat(g[2], dict(e, **{g[1]: d}), d3, R)]
                new |= set(w[:1])
        if new == H:
            break
        H = new
    small += 0 < len(H) < 3
report('J11', small > 0, 'K06 is not empty: in %d of its 512 structures the hull is a proper part' % small)
