"""K01-K15: the programs of the proof, unchanged (proof_checks.py is a copy of proof/checks/run_all.py).
K16-K18: the two mended steps and the corrected remark.  Numbers begin with 1."""
import itertools, os, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
bad = 0
try:
    runpy.run_path(os.path.join(HERE, "proof_checks.py"))
except SystemExit as e:
    bad += bool(e.code)


def K(n, ok, msg):
    global bad
    bad += not ok
    print(f"K{n:02d} {'PASS' if ok else 'FAIL'} {msg}")


# K16 A, from b to b'.  G runs over ALL sets of pairs that contain (1,g) and are closed under (b,w) -> (b',h(b,w)),
# on every successor map of 1..N.  If b has the only partner w in G and (b',z), z != h(b,w), is in G, can it go?
def closed(G, suc, g, h):
    return (1, g) in G and all((suc[b], h[b, w]) in G for b, w in G)


ok, used, stuck2, stuck3, ref = True, 0, 0, 0, False
for N in (2, 3):
    keys = [(b, w) for b in range(1, N+1) for w in (0, 1)]
    subsets = [frozenset(k for k, t in zip(keys, m) if t) for m in itertools.product((0, 1), repeat=len(keys))]
    for im in itertools.product(range(1, N+1), repeat=N):
        suc = dict(enumerate(im, 1))
        for vals in itertools.product((0, 1), repeat=len(keys)):
            h = dict(zip(keys, vals))
            for G in subsets:
                if (1, 0) not in G or not closed(G, suc, 0, h):       # g = 0; g = 1 is the same with 0, 1 exchanged
                    continue
                for b in suc:
                    ws = [w for w in (0, 1) if (b, w) in G]
                    if len(ws) != 1:
                        continue
                    z = 1-h[b, ws[0]]
                    if (suc[b], z) not in G:
                        continue
                    goes = closed(G-{(suc[b], z)}, suc, 0, h)
                    ax2, ax3 = suc[b] != 1, sum(suc[c] == suc[b] for c in suc) == 1
                    if ax2 and ax3:
                        used += 1
                        ok &= goes
                    elif not goes:
                        stuck2 += ax3
                        stuck3 += ax2
                        # the situation the referee's report describes: 1' = 2, 2' = 1, b' = 1, z = g = 0, h(2,0) = 1.
                        # (With the h of his program J01 the number 2 gets two partners as well, so that b has not
                        # "the only partner w"; with h(1,w) = 0 it keeps one, and G is the least set.)
                        if N == 2 and im == (2, 1) and vals[:3] == (0, 0, 1) and G == {(1, 0), (2, 0), (1, 1)} and b == 2:
                            ref |= not ax2
K(16, ok and used > 0 and stuck2 > 0 and stuck3 > 0 and ref,
  f"(b',z) can be taken out in all {used} cases where 2) and 3) hold at b'; it cannot in {stuck2} cases that break only 2) "
  f"(the referee's is one) and {stuck3} that break only 3)")

# K17 B, witness near a_i: d = b_i+(c-a_i) is a number
ok, eq, far, out = True, 0, 0, 0
for T in (2, 4, 8, 16):
    R = range(1, 3*T+4)
    for x in R:
        for y in R:
            same, apart = x == y, abs(x-1) > T and abs(y-1) > T
            if not (same or apart):
                continue
            for c in range(max(1, x-T//2), x+T//2+1):
                d = y+c-x
                ok &= d >= 1
                if same:
                    eq += 1
                    ok &= d == c
                else:
                    far += 1
                    ok &= y > T+1 and d > 1+T//2
    # the referee's situation: d below 1 although more than T/2 from 1; each breaks a premise now cited
    for d in range(-3*T, 1):
        if abs(d-1) > T//2:
            for y in range(-4*T, 4*T):
                if abs(d-y) <= T//2:
                    out += 1
                    ok &= not (y >= 1 and abs(y-1) > T)
K(17, ok and eq > 0 and far > 0 and out > 0,
  f"d is a number in {eq} cases with equal and {far} with great distances from 1 (T to 16); "
  f"{out} situations with d < 1 all break 'b_i is a number more than T from 1'")


# K18 the corrected remark on text.md
def rows(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as fh:
        return dict(l.rstrip("\n").split(" |", 1) for l in fh if l[:1] == "r" and " |" in l)


t55, t108 = rows("units/n09/page055/text.md"), rows("units/n21/page108/text.md")
K(18, not any(f"r{i}" in t55 for i in range(28, 33)) and t108["r00"].strip() == "1:52)" and len(t108["r01"].split()) == 3,
  "text.md: 055 r28-r32 absent; 108 r00 has the page number only, r01 is there")
sys.exit(bad > 0)
