"""Referee's own checks for item 24 (written without the first reader's code).
A structure is a table f[a][b] over a universe 0..n-1; relations are read off f only."""
from itertools import product, combinations


def report(k, ok, text):
    print(k, 'PASS' if ok else 'FAIL', text)


def tables(n, converse=True):
    """all tables: member set M, 0 off M, 1 on the diagonal of M, 2 or 3 elsewhere"""
    for mem in product((0, 1), repeat=n):
        M = [i for i in range(n) if mem[i]]
        pairs = [(a, b) for a in M for b in M if (a < b if converse else a != b)]
        for vals in product((2, 3), repeat=len(pairs)):
            f = [[0] * n for _ in range(n)]
            for a in M:
                f[a][a] = 1
            for (a, b), v in zip(pairs, vals):
                f[a][b] = v
                if converse:
                    f[b][a] = 5 - v
            yield M, f


def page_A(h, f, n, bad=3):          # r15, r16 for functions h into 0,1 (r17)
    return (all(f[a][a] == 1 for a in range(n) if h[a] == 1) and
            all(h[b] == 1 for a in range(n) if h[a] == 1 for b in range(n) if f[a][b] == bad))


def page_matrix(a, h, f, n):         # r23, r24
    return all((h[b] == 0 and f[b][b] == 1) is (f[a][b] in (1, 2)) for b in range(n))


def page_formula(f, n, bad=3):       # r19, r20, r23, r24
    for h in product((0, 1), repeat=n):
        if page_A(h, f, n, bad) and any(h[a] == 0 and f[a][a] == 1 for a in range(n)):
            if not any(page_matrix(a, h, f, n) for a in range(n)):
                return False
    return True


def nonempty(M):
    return [c for r in range(1, len(M) + 1) for c in combinations(M, r)]


def firsts(S, f):
    return [a for a in S if all(b == a or f[a][b] == 2 for b in S)]


def trans(S, f):
    return not any(f[a][b] == 2 and f[b][c] == 2 and f[a][c] != 2 for a in S for b in S for c in S)


def wellordered(S, f):
    return trans(S, f) and all(firsts(T, f) for T in nonempty(S))


def segments(M, f):
    out = [()]
    for S in nonempty(M):
        if all(b in S for a in S for b in M if f[b][a] == 2):
            out.append(S)
    return out


ALL = [(n, M, f) for n in range(1, 6) for M, f in tables(n)]

report('J01', all(page_formula(f, n) == wellordered(M, f) for n, M, f in ALL),
       'formula iff well-ordering, %d tables on up to 5 numbers' % len(ALL))

ok = True
for n, M, f in ALL:
    for S in segments(M, f):
        if len(S) < len(M):
            h = [int(i in S) for i in range(n)]
            rest = [i for i in M if i not in S]
            ok &= [a for a in range(n) if page_matrix(a, h, f, n)] == firsts(rest, f)
report('J02', ok, 'step (2): for a proper segment the matrix picks exactly the first element outside')

tot = hold = 0
ok = True
for n in (2, 3, 4):
    for M, f in tables(n, converse=False):
        tot += 1
        if page_formula(f, n):
            hold += 1
            ok &= wellordered(M, f) and all(f[a][b] + f[b][a] == 5 for a in M for b in M if a != b)
        else:
            ok &= not wellordered(M, f)
report('J03', ok and 0 < hold < tot, 'values 2, 3 put freely off the diagonal: the formula itself forces them converse (%d of %d tables)' % (hold, tot))

report('J04', all(set(S) <= set(T) or set(T) <= set(S)
                  for n, M, f in ALL for S in segments(M, f) for T in segments(M, f)),
       'step (3b) chain: any two segments are comparable, good or not')

ran = 0
ok = True
vac = 0
for n, M, f in ALL:
    good = [S for S in segments(M, f) if wellordered(S, f)]
    W = tuple(sorted({x for S in good for x in S}))
    if W != tuple(M):
        vac += len(firsts([i for i in M if i not in W], f))
    for S in good:
        for a in firsts([i for i in M if i not in S], f):
            ran += 1
            ok &= tuple(sorted(S + (a,))) in good
report('J05', ok and ran > 0, 'step (3b) extension, for every good proper segment: %d cases' % ran)
report('J06', vac == 0, 'the extension loop of K06 (W = union of all good segments) has %d cases, so it tests nothing' % vac)

ran = 0
ok = True
for n, M, f in ALL:
    segs = segments(M, f)
    for S in nonempty(M):
        for H in segs:
            part = [x for x in S if x in H]
            if part and firsts(part, f):
                ran += 1
                ok &= firsts(S, f) == firsts(part, f)
report('J07', ok and ran > 0, 'step (3b) union: first of S in H is first of S, H any segment: %d cases' % ran)

report('J08', all(trans(M, f) for n, M, f in ALL if all(firsts(T, f) for T in nonempty(M) if len(T) == 3)),
       'first elements of three-element subsets already force transitivity')

# r20 dropped, h = M
ok = True
for n, M, f in ALL:
    h = [int(i in M) for i in range(n)]
    ok &= any(page_matrix(a, h, f, n) for a in range(n)) == (len(M) < n)
report('J09', ok, 'step (4): with h = M some a satisfies the matrix iff some number is outside M')

wrong = sum(page_formula(f, n, bad=2) != wellordered(M, f) for n, M, f in ALL)
report('J10', wrong > 0, 'the 3 of r16 matters: with 2 the equivalence fails on %d tables' % wrong)

# infinite orders: sums of blocks w (0,1,2,..) and d (..,2,1,0), worked by cuts.
# A cut (i,k): in block i, w: the first k elements are inside; d: all but the last k are inside; k = None: only d,
# nothing of the block inside.  First element outside: w -> exists; d with k > 0 -> exists; d with None -> none.


def cuts(blocks, K=4):
    for i, t in enumerate(blocks):
        if t == 'w':
            for k in range(K):
                yield i, k, True
        else:
            yield i, None, False
            for k in range(1, K):
                yield i, k, True


ok = True
cnt = 0
for r in range(1, 5):
    for blocks in product('wd', repeat=r):
        cnt += 1
        formula = all(has for _, _, has in cuts(blocks))
        # subset test: a descending sequence exists iff there is a block d
        ok &= formula == ('d' not in blocks)
report('J11', ok, 'infinite sums of ascending and descending sequences: formula iff no descending block (%d orders, by cuts)' % cnt)


# mutant of the code: two different members may get 0 both ways; the two conditions K02 asserts still hold
f = [[1, 0], [0, 1]]
k02 = all((f[a][b] == 1) == (a == b) and (f[a][b] == 2) == (f[b][a] == 3) for a in range(2) for b in range(2))
report('J12', k02, 'the two conditions of K02 do not notice two different members with value 0')
