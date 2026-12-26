"""Item a8: the heading word of 32 r28 and 33 r14.  K01-K05 mathematics, K06-K07 measurements on the photographs."""
import itertools, os, sys
H = os.path.dirname(os.path.abspath(__file__)); U = os.path.join(H, "..", "units", "c08")
sys.path.insert(0, os.path.join(U, "checks"))
from hertz import S, one, show, syll, trivial
from PIL import Image, ImageOps
n = 0
def K(ok, text):
    global n; n += 1; print(f"K{n:02d} {'PASS' if ok else 'FAIL'} {text}")
P = lambda r: one("033", f"{r}.1")

# 32 r28 / 33 r02-r13 (r02.2 = ab->u is the doubt already on record)
c1, a1 = syll([S("ab>u"), P("r03")], P("r04")); c2, a2 = syll([P(r) for r in ("r07", "r08", "r09", "r10")], P("r11"))
K(c1 == P("r06") == c2 == P("r13") and a1 == {"p", "q"} and not a2 and trivial(P("r09")) and trivial(P("r10")),
  f"33 r02-r13: same conclusion {show(c1)}; accessory elements {sorted(a1)} in the first figure, {sorted(a2)} in the second")
# 33 r14 / r15-r25
d1, b1 = syll([P("r15"), P("r16")], P("r17")); d2, b2 = syll([one("033", "r21.6"), P("r22")], P("r23"))
K(d1 == P("r19") == P("r20") == d2 == P("r25") and trivial(P("r17")) and not trivial(P("r23")),
  f"33 r15-r25: same conclusion {show(d1)}; major {show(P('r17'))} trivial in the first figure, {show(P('r23'))} not trivial in the second")

E = "abcd"; SUB = [frozenset(x) for k in range(5) for x in itertools.combinations(E, k)]
def sylls():
    """all syllogisms over 4 elements: major M->z, minors A_i->m_i for a nonempty set of m_i in M"""
    for M in SUB:
        for z in E:
            for k in range(1, len(M) + 1):
                for ms in itertools.combinations(sorted(M), k):
                    for As in itertools.product(SUB, repeat=k):
                        yield list(zip(As, ms)), (M, z)
tot = acc = bad = badrev = tm = badtm = 0
for mi, ma in sylls():
    if len(mi) > 2: continue                       # one or two given minors; bounded
    tot += 1; c, a = syll(mi, ma)
    if a:
        acc += 1; c3, a3 = syll(mi + [(frozenset(x), x) for x in a], ma); bad += c3 != c or bool(a3)
        # read backwards: leaving out the trivial minors gives the accessory elements back
        badrev += syll([m for m in mi], ma) != (c3, a)
    if ma[1] in ma[0]:
        tm += 1
        if not trivial(c):
            g = [m for m in mi if m[1] == ma[1]]; A = g[0][0]
            badtm += not (A <= c[0] and (syll([(c[0], x) for x in A], g[0])[0] == c if A else True))
K(acc > 0 and bad == 0, f"accessory elements removable by trivial minors: {acc} of {tot} syllogisms on 4 elements (1 or 2 minors), failures {bad}")
K(badrev == 0, f"the same step read backwards produces accessory elements (so 'Vermehrung' would name a possible operation, but not the direction of the figures); failures {badrev}")
K(tm > 0 and badtm == 0, f"trivial majors: {tm} cases; conclusion trivial or an extension of the minor with that consequent; failures {badtm}")

# ---- ink: the link before the last sign.  Longest stretch of columns crossed by one thin rising stroke.
def link(im):
    im = ImageOps.autocontrast(im.convert("L"), cutoff=1); w, h = im.size; px = im.load()
    runs = []
    for x in range(w):
        r = []; y = 0
        while y < h:
            if px[x, y] < 128:
                y0 = y
                while y < h and px[x, y] < 128: y += 1
                r.append((y0, y))
            else: y += 1
        runs.append(r)
    ys = [y for r in runs for q in r for y in q]; height = max(ys) - min(ys)
    best = (0, 0); x = 0
    while x < w:
        x0 = x; T = 0.16 * height
        while x < w and len(runs[x]) == 1 and runs[x][0][1] - runs[x][0][0] <= T and (x == x0 or abs(sum(runs[x][0]) - sum(runs[x-1][0])) <= 4): x += 1
        if x - x0 > best[0]:
            best = (x - x0, (sum(runs[x0][0]) - sum(runs[x-1][0])) / 2 / (x - x0))
        x = max(x, x0 + 1)
    return best[0] / height, best[1]
G = os.path.join(U, "gallery", "Hs973-212_p")
g = lambda f: ImageOps.invert(Image.open(G + f + ".png").convert("L"))
h1 = Image.open(os.path.join(U, "page032/rows/r28_a.jpg")).convert("L").crop((110, 50, 290, 165))
h2 = Image.open(os.path.join(U, "page033/rows/r14_a.jpg")).convert("L").crop((35, 70, 225, 180))
A = [link(h1), link(h2)]
B = [link(g(f)) for f in ("068_l12_w04", "057_l11_w03")]
C = [link(g(f)) for f in ("023_l03_w01", "007_l08_w01")]
f = lambda L: ", ".join(f"{a:.2f}/{b:.2f}" for a, b in L)
if "-v" in sys.argv:
    print(f(A), "|", f(B), "|", f(C)); print("mehr", f([link(g(x)) for x in ("041_l14_w01", "094_l08_w00", "101_l08_w08")]))
K(min(a for a, _ in A + B) > max(a for a, _ in C), f"longest thin link, length in word heights / slope: headings {f(A)}; Unterscheidung {f(B)}; Verbindung {f(C)}")
K(abs(A[0][0] - A[1][0]) < .1 and abs(A[0][1] - A[1][1]) < .1, "the two headings agree with each other in this link")
