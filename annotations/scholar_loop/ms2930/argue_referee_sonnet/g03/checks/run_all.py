"""Referee's own checks for proof/answer.md (Loewenheim, pp. 98-100). Independent of the reader's code."""
import itertools as it, random
random.seed(11)

def say(k, ok, txt):
    print(k, 'PASS' if ok else 'FAIL', txt)

def order(n):  # all triples of 1..n in the page's order
    return sorted(it.product(range(1, n + 1), repeat=3), key=lambda t: (max(t), t))

# J01 fresh names: the n-th triple (names 2n, 2n+1) uses only numbers already given (needed by the no-choice remark)
s = order(30)
ok = all(max(t) <= max(1, 2 * i + 1) for i, t in enumerate(s))
say('J01', ok, f'fresh naming is well ordered for the first {len(s)} triples')

def build(f, start, rounds=10, cap=9):
    """The page's naming; returns (names, pairs, stalled, sizes after each stage)."""
    names = [start]; num = {start: 1}; got = {}; done = 0; sizes = [1]
    for _ in range(rounds):
        k = len(names)
        if k == done:
            return names, got, True, sizes
        if k > cap:
            break
        for t in order(k):
            if max(t) <= done:
                continue
            pair = f(*(names[i - 1] for i in t))
            for d in pair:
                if d not in num:
                    names.append(d); num[d] = len(names)
            got[t] = tuple(num[d] for d in pair)
        done = k; sizes.append(len(names))
    return names, got, False, sizes

# J02 any correlation on finite domains (repeats u=v, u=x allowed): the naming stops exactly at the closure of thing 1
ok = True; c = 0
for _ in range(3000):
    n = random.randint(1, 6)
    tab = {t: (random.randrange(n), random.randrange(n)) for t in it.product(range(n), repeat=3)}
    names, got, stalled, sizes = build(lambda x, y, z: tab[x, y, z], 0, rounds=20, cap=99)
    E = {0}
    while True:
        E2 = E | {d for t in it.product(E, repeat=3) for d in tab[t]}
        if E2 == E:
            break
        E = E2
    ok &= stalled and set(names) == E and len(names) == len(E) and set(got) == set(order(len(E)))
    ok &= all(tuple(names[i - 1] for i in got[t]) == tab[tuple(names[i - 1] for i in t)] for t in got)
    c += 1
say('J02', ok, f'{c} random correlations on 1-6 things: stall = closed part, every triple of it treated, one number per thing')

# J03 infinite domain (naturals), pairs with u=v or u=1 allowed: no stall, at least 4 numbers once 333 is treated
ok = True; c = 0
for seed in range(60):
    mode = seed % 4; memo = {}
    def f(x, y, z, mode=mode, memo=memo):
        if (x, y, z) not in memo:
            m = max(x, y, z) + 1
            memo[x, y, z] = [(m, m), (0, m), (m, 0), (m, m + random.randint(0, 2))][mode]
        return memo[x, y, z]
    names, got, stalled, sizes = build(f, 0, rounds=5, cap=12)
    ok &= (not stalled) and all(a < b for a, b in zip(sizes, sizes[1:])) and sizes[min(3, len(sizes) - 1)] >= 4
    # every triple of treated numbers: the matrix u > x,y,z or v > x,y,z holds through the names
    top = max(max(t) for t in got)
    for t in order(top):
        p, q = got[t]
        ok &= max(names[p - 1], names[q - 1]) > max(names[i - 1] for i in t)
    c += 1
say('J03', ok, f'{c} infinite runs incl. u=v and u=thing 1: strict growth, >=4 after stage 3, all treated triples true')

# J04 normal form, two alternations, with the prenexing the reader does not write out; domain of 2, every matrix C
D = (0, 1); Q = list(it.product(D, D)); ok = True; n = 0
idx = lambda x, y, z, w: 8 * x + 4 * y + 2 * z + w
for bits in range(1 << 16):
    C = lambda x, y, z, w: bits >> idx(x, y, z, w) & 1
    EwC = {(x, y, z): C(x, y, z, 0) or C(x, y, z, 1) for x in D for y in D for z in D}
    orig = all(any(all(EwC[x, y, z] for z in D) for y in D) for x in D)
    new = False; pren = False
    for a in range(16):
        A = {q: a >> i & 1 for i, q in enumerate(Q)}
        new = new or (all(A[x, 0] or A[x, 1] for x in D) and all((not A[x, y]) or EwC[x, y, z] for (x, y, z) in EwC))
        if bits % 7 == 0:  # prenex form (x')(x)(y)(z)(Ey')(Ew), sampled
            pren = pren or all(any(any(A[p, r] and ((not A[x, y]) or C(x, y, z, w)) for w in D) for r in D)
                               for p in D for (x, y, z) in EwC)
    ok &= orig == new and (bits % 7 != 0 or pren == orig)
    n += 1
say('J04', ok, f'(x)(Ey)(z)(Ew)C: split by a new letter keeps satisfiability on 2 things, all {n} C; prenex form on every 7th')

# J05 no-choice stages: values read off the model (integers, <) satisfy a matrix for the first N triples under fresh names
def M(x, y, z, u, v):
    return x < u and not x < x and (not (x < y and y < z) or x < z) and z < v
val = {1: 0}; ok = True
for i, (x, y, z) in enumerate(order(8)):
    a, b, c_ = val[x], val[y], val[z]
    val[2 * i + 2] = a + 1; val[2 * i + 3] = c_ + 1
    ok &= M(a, b, c_, val[2 * i + 2], val[2 * i + 3])
say('J05', ok, f'{len(order(8))} stages of the fresh-name assignment are defined and true')

# J06 sense (b) in the case the reader calls empty: model on naturals with a finite closed part inside
ok = True
for cyc in range(1, 8):
    names, got, stalled, sizes = build(lambda x, y, z: ((x + 1) % cyc, z), 100 * 0, rounds=20, cap=99)
    ok &= stalled and set(names) == set(range(cyc))
say('J06', ok, 'where a finite part is closed, the same naming stops at it, so (b) holds there by the closing lemma')
