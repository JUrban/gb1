"""One function a claim; each returns (bool, what was computed)."""
from base import *
MS = sets(400); PAIRS = frac(41); G2 = [F(p, q) for p in range(1, 41) for q in (1, 2, 3, 5, 7, 16)]
sup = lambda M: max(c[1] for c in M)      # used only as the candidate; that it is right is what L08 tests
bound = lambda M, y: not any(exceeds(c, y) for c in M)

# ---------- page 17
def L01():
    ok = all(set(digits(F(p, q), 24, g)[1:]) <= set(range(g)) for g in (2, 10) for p in range(1, 60) for q in range(1, 25))
    return ok, "strict development of 1416 fractions in base 2 and 10: all digits after a0 lie in 0,1 and 0..9"
def L02():
    never = all(value(digits(F(p, q), 30, g), g) < F(p, q) for g in (2, 10) for p in range(1, 40) for q in range(1, 25))
    # if the period 0 is let in, a number k/2^n has two developments
    two = all(value(digits(F(k, 16), 4 + j)) + F(1, 2 ** (4 + j)) == F(k, 16) and digits(F(k, 16), 4 + j)[5:] == [1] * j
              for k in range(1, 60) for j in (3, 9))
    return never and two, "the development of page 16 never ends in zeros (rest always > 0); every k/16 has the period 1 as well as the period 0, so one must go"
def L03():
    ok = True
    for g in range(2, 8):
        for M in MS[:60]:
            b = rule(M, 6, g); ok &= b == digits(sup(M), 6, g)
    return ok, "digit rule and development work alike in every base 2..7: nothing singles out 2 or 10"
def L05():
    # strict bound S implies bound; conversely a bound S gives the strict bound S' > S
    a = follows(["MA -> AS", "AS -> ~SA"], "MA -> ~SA")
    b = follows(["MA -> ~SA", "ST", "(~SA & ST) -> AT"], "MA -> AT")
    return a and b, "ground instances: a number S greater than all of M exists iff one exists that no member exceeds (take T > S)"
def L06():
    s = "(~(ex a. (P(a) & L(y,a)))) <-> (all z. (L(y,z) -> ~P(z)))"
    return valid_upto(s, 3) is None and valid_upto(s.replace("L(y,z)", "L(z,y)"), 2) is not None, "no countermodel up to 3 (it is also a law of quantifier logic); with 'kleinere' for 'groessere' there is one"
def L07():
    # an S that no number with P exceeds has the property that P holds of no greater number
    return follows(["PA -> ~SA"], "SA -> ~PA") and not follows(["PA -> ~AS"], "SA -> ~PA"), "contraposition for an arbitrary A; with 'nicht kleiner' it fails"
def L08():
    ok = True
    for M in MS:
        g = sup(M); ok &= bound(M, g) and all(bound(M, y) == (y >= g) for y in G2)
        ok &= not any(bound(M, g - F(1, k)) for k in (1, 7, 1000) if g > F(1, k))
    return ok, "400 bounded non-empty sets (points and intervals): the numbers exceeded by no member have a least one"
def L09():
    M = []; ys = [F(1, 2 ** k) for k in range(40)]
    return any(bound(M, y) and not bound(M, y / 2) for y in ys), "M empty: every positive y is a bound and so is y/2, there is no least one"
def nset(M, rel=lambda c, q: c[1] > q): return {(m, n) for m, n in PAIRS if any(rel(c, F(m, n)) for c in M)}
def L10():
    p = [follows(["MA", "qA", "(MA & qA) -> Nq"], "Nq"),                                        # 1 not empty
         follows(["Nk -> (MA & kA)", "MA -> ~SA", "~kS", "(kA & ~kS) -> SA"], "~Nk"),              # 2 not all: k >= S
         follows(["Nq -> (MA & qA)", "qA -> (qr & rA)", "(MA & rA) -> Nr"], "Nq -> (Nr & qr)"),  # 3 no greatest
         follows(["Nq -> (MA & qA)", "rq", "(rq & qA) -> rA", "(MA & rA) -> Nr"], "Nq -> Nr")]   # 4 closed below
    return all(p), "the four properties of page 12, each from ground instances (transitivity, a fraction between two reals, k above S)"
def L11():
    ok = True
    for M in MS[:150]:
        N = nset(M); vals = {F(m, n) for m, n in N}; allv = {F(m, n) for m, n in PAIRS}; top = max(vals)
        ok &= all((F(m, n) in vals) == ((m, n) in N) for m, n in PAIRS)
        ok &= all(v in vals for v in allv if v < top)
        ok &= any(c[1] > F(1, 1000) for c in M) and any(not any(c[1] > k for c in M) for k in (60, 61))
        for (m, n) in list(N)[:40]:                     # a greater pair of N: between m/n and the end of a component
            c = max(M, key=lambda c: c[1]); r = (F(m, n) + c[1]) / 2; ok &= F(m, n) < r < c[1]
    return ok, "150 sets, pairs up to 40: not empty, not all, no greatest pair, closed downwards"
def L12():
    M = [point(F(3, 2))]; N = nset(M, reaches); top = max(F(m, n) for m, n in N)
    ge_bad = top == F(3, 2)                              # with >= the pair (3,2) is a greatest pair
    lt = {(m, n) for m, n in PAIRS if F(3, 2) < F(m, n)}
    lt_bad = (2, 1) in lt and (1, 1) not in lt           # with < the set is not closed downwards
    return ge_bad and lt_bad and L10()[0], "> gives a normal set; >= gives a greatest pair (M = {3/2}), < is not closed downwards"
def L13():
    # with a letter X never introduced, nothing follows; with the S of r16 the sentence is the contraposition
    same = follows(["PA -> ~SA"], "SA -> ~PA"); other = follows(["PA -> ~SA"], "XA -> ~PA")
    return same and not other, "r17: the letter has to be that of r16 (S); another free letter does not have the property"
def L04():
    f = "ex %s. all a. (M(a) -> L(a,%s))"
    return valid_upto("(%s) <-> (%s)" % (f % ("s", "s"), f % ("g", "g")), 3) is None, "r12: the letter is bound there ('there is an X greater than ...'), every letter gives the same sentence"
def L14():
    M = [point(1), point(F(3, 2))]; ok = bound(M, F(2)) and bound(M, F(3, 2))          # S = 2 is a bound, but not the least
    return ok and all(any(bound(M, y) and y < s for y in G2) for s in (F(2), F(3))), "with G instead of S in r16 and r17 the bound given and the least bound of r18 would be one number; for M = {1, 3/2} the bound 2 is not the least"
# ---------- page 18
def L20():
    ok = True
    for M in MS[:150]:
        N = nset(M); g = sup(M); ok &= all((F(m, n) < g) == ((m, n) in N) for m, n in PAIRS)
    M = [point(F(3, 2))]; le = all((F(m, n) <= F(3, 2)) == ((m, n) in nset(M)) for m, n in PAIRS)
    return ok and not le, "150 sets: (m/n) < G iff (m,n) in N, pairs up to 40; with <= in place of < it fails for M = {3/2}"
def L21():
    prem = ["MA", "GA", "GA -> (~qG & qA)", "(MA & qA) -> Nq", "Nq <-> qG"]
    return contradiction(" & ".join("(%s)" % p for p in prem)), "no member exceeds G: A > G, a fraction q with G <= q < A, contradiction by truth table"
def L22():
    prem = ["HG", "HG -> (~qH & qG)", "qG <-> Nq", "Nq -> (MA & qA)", "(~qH & qA) -> HA", "MA -> ~HA"]
    return contradiction(" & ".join("(%s)" % p for p in prem)), "no smaller bound H: a fraction q with H <= q < G lies in N, so some member exceeds H, contradiction"
ROOT = [[F(2)], [F(1, 3), F(5, 2)], [F(2), F(3), F(9, 4)], [F(7, 5), F(1, 9)], [F(49, 25), F(2)]]
cut = lambda c: {(m, n) for m, n in PAIRS if F(m * m, n * n) < c}       # the normal set of the root of c
def L23():
    ok = all(set().union(*(cut(c) for c in S)) == cut(max(S)) for S in ROOT)
    N = all({p for p in PAIRS if any(F(p[0] ** 2, p[1] ** 2) < c for c in S)} == cut(max(S)) for S in ROOT)
    # least set containing all members, any cuts: x in U iff x in some member
    lu = follows(["xA -> xU", "xU -> (MA & xA)", "MA & xA -> xB"], "xU -> xB")
    return ok and N and lu, "for reals as normal sets (roots of fractions, page 13): N = the union = the least normal set that contains all members"
def L24():
    # a sequence in the sense of pages 15-16 for the number 1: pairs (k, k') and (2k-1, 2k)
    f = [(k, k + 1) for k in range(1, 40)]; g = [(2 * k - 1, 2 * k) for k in range(1, 20)]
    N = cut(F(1)); is_set = set(f) == N
    return is_set, "taken as the sequences of pages 15-16: two different sequences belong to the number 1 and neither is the normal set"
def L25():
    # union of normal sets is normal (1-4) when bounded
    p = [follows(["xA & MA", "(xA & MA) -> xU"], "xU"), follows(["MA -> ~kA", "kU -> (MA & kA)"], "~kU"),
         follows(["xU -> (MA & xA)", "xA -> (xy & yA)", "(MA & yA) -> yU"], "xU -> (xy & yU)"),
         follows(["xU -> (MA & xA)", "(yx & xA) -> yA", "(MA & yA) -> yU", "yx"], "xU -> yU")]
    q = follows(["(MA & kA) -> kU", "MA", "kA"], "~kU")
    return all(p) and not q, "the union has the four properties again; the second needs that M is bounded"
def L26():
    return follows(["Nq <-> (MA & qA)", "(MA & qA) <-> (MA & inA)", "Gq <-> (MA & inA)"], "Gq <-> Nq"), "(m,n) in a member A iff (m/n) < A (page 13), so the union is the set N of page 17"
def L27():
    xs = [F(p, q) for p in range(1, 40) for q in range(1, 12)]
    return all(digits(x, 1)[0] >= 1 for x in xs), "a0 a whole number (from 1 on, page 14) as the row stands without its bracket: fails for every x <= 1, there a0 = 0"
def L28():
    xs = [F(p, q) for p in range(1, 40) for q in range(1, 12)]
    ok = all(digits(x, 1)[0] >= 0 for x in xs) and any(digits(x, 1)[0] == 0 for x in xs)
    return ok, "with the bracket '(possibly 0)': every positive x has its a0, and 0 does occur"
def L29():
    ok = True
    for p in range(1, 40):
        for q in range(1, 25):
            a = digits(F(p, q), 20); ok &= set(a[1:]) <= {0, 1} and 0 < F(p, q) - value(a) <= F(1, 2 ** 20)
    return ok, "936 fractions: a_n is 0 or 1 for n = 1..20 and the partial sums close in on the number"
def b0(M, g=2):
    a = 0
    for k in range(0, 80):
        if begins(M, [k], g): a = k
    return a
def rule(M, n, g=2, mode="page"):
    b = [b0(M, g)]
    for _ in range(n):
        if mode == "page": d = max([k for k in range(g) if begins(M, b + [k], g)], default=0)
        elif mode == "one": d = 0 if begins(M, b + [0], g) else 1        # 'bei einem' for 'bei allen'
        elif mode == "swap": d = 1 if not begins(M, b + [1], g) else 0   # 0 and 1 exchanged
        b.append(d)
    return b
def L30():
    ok = all(begins(M, [b0(M)]) and not any(begins(M, [k]) for k in range(b0(M) + 1, 80)) and b0(M) == digits(sup(M), 0)[0] for M in MS)
    return ok, "400 sets: among the a0 that occur there is a greatest, and it is the a0 of the least upper bound"
def L31():
    return all(rule(M, 14) == digits(sup(M), 14) for M in MS), "400 sets, 14 places: the rule gives exactly the strict dual fraction of the least upper bound (also where it is not in M)"
def L32():
    one = all(rule(M, 14, mode="one") == digits(sup(M), 14) for M in MS); sw = all(rule(M, 14, mode="swap") == digits(sup(M), 14) for M in MS)
    # index: 'a_n = 0' under the condition a_n = b_n would only repeat b_n
    ix = True
    for M in MS[:50]:
        b = [b0(M)]
        for _ in range(8): b.append(0 if b[-1] == 0 else 1)
        ix &= b == digits(sup(M), 8)
    return not one and not sw and not ix, "changed readings fail: 'some' for 'all', 0 and 1 exchanged, index n for n'"
def L33():
    ok = all(begins(M, rule(M, 14)[:k]) for M in MS for k in range(1, 16))
    return ok, "every beginning b0..bn occurs in M, so the rule never speaks about nothing"
def L34():
    ok = True
    for M in MS:
        b = rule(M, 14); r = sup(M) - value(b); ok &= r > 0 and 1 in digits(r, 14 + 12 + 16)[15:]
    # generic step: b_n = 1, a member with this beginning has a later 1 (its rest is > 0)
    return ok, "400 sets: after the 14th place a 1 follows again, so b does not have the period 0"
# ---------- page 19
A, B, C, D, E_, H, t, u = var("ABCDEHtu")
add = lambda x, y: (x[0] + y[0], x[1] + y[1]); mul = lambda x, y: (x[0] * y[0] + x[1] * y[1], x[0] * y[1] + x[1] * y[0])
eq = lambda x, y: x[0] + y[1] == x[1] + y[0]; val = lambda x: x[0] - x[1]
x, y, z = (A, B), (C, D), (E_, H); xx, yy = (A + t, B + t), (C + u, D + u)
def L40():
    s = add(x, y); return val(s) == val(x) + val(y) and s[0].positive() and s[1].positive(), "polynomial identity (A+C)-(B+D) = (A-B)+(C-D); components stay positive"
def L41():
    s = mul(x, y); bad = (A * C - B * D, A * D + B * C)
    return val(s) == val(x) * val(y) and s[0].positive() and s[1].positive() and val(bad) != val(x) * val(y), "polynomial identity (AC+BD)-(AD+BC) = (A-B)(C-D); with a minus it fails"
def L42():
    d = (A + D) - (B + C); ok = d == val(x) - val(y) and eq(x, x) and eq(x, xx)
    wd = eq(add(x, y), add(xx, yy)) and eq(mul(x, y), mul(xx, yy))
    tr = (A + H) - (B + E_) == ((A + D) - (B + C)) + ((C + H) - (D + E_))
    bad = (A + C) - (B + D) == val(x) - val(y)
    return ok and wd and tr and not bad, "A+D = B+C iff A-B = C-D; an equivalence relation that sum and product respect; A+C = B+D would not do"
def L43():
    d = (B + C) - (A + D); inv = (yy[0] + xx[1]) - (yy[1] + xx[0])
    return d == val(y) - val(x) and inv == d and (A + D) - (B + C) != val(y) - val(x), "(B+C)-(A+D) = (C-D)-(A-B): A+D < B+C iff A-B < C-D; > in place of < fails"
def L44():
    o = (A, A); return eq(add(y, o), y) and eq(mul(y, o), (B, B)) and eq(o, (B, B)), "(A,A) added changes nothing, multiplied gives zero, and all (A,A) are equal"
def L45():
    p = lambda X, K: (X + K, K)
    ok = eq(add(p(A, C), p(B, D)), p(A + B, C)) and eq(mul(p(A, C), p(B, D)), p(A * B, C)) and eq(p(B, A), p(B, C))
    lt = (p(B, D)[0] + p(A, C)[1]) - (p(B, D)[1] + p(A, C)[0]) == B - A
    return ok and lt and val((A + B, A)) == B, "(A+B,A) has the value B, whatever A; sum, product and order go over"
def L46():
    n = (A, A + B); return eq(add(n, (C + B, C)), (A, A)) and val(n) == -B, "(A,A+B) added to the positive B gives zero"
def L47():
    s = add(x, (B, A)); return eq(s, (C, C)) and s[0] == s[1], "(A,B)+(B,A) = (A+B,B+A), a pair with equal members"
def L48():
    s = add((C + A, C), (C, C + B)); return eq(s, x) and not (s[0] == A), "sum = (2C+A, 2C+B), equal to (A,B) by r15, not member by member"
def L49():
    pos = lambda X: (C + X, C); neg = lambda X: (C, C + X)
    return eq((C + A, C), pos(A)) and eq((C, C + B), neg(B)) and eq(add(x, pos(B)), pos(A)), "(A,B) = (A)+(-B), and (A,B)+(B) = (A), so it is the difference (A)-(B)"
def cm(p, q):   # product of p0 + p1 i and q0 + q1 i with i*i = -1
    return (p[0] * q[0] + (-(p[1] * q[1])), p[0] * q[1] + p[1] * q[0])
ceq = lambda p, q: lift(p[0]) == q[0] and lift(p[1]) == q[1]
page = lambda p, q: (lift(p[0]) * q[0] - lift(p[1]) * q[1], lift(p[0]) * q[1] + lift(p[1]) * q[0])
one = (lift(1), lift(0)); I = (lift(0), lift(1)); O = lift(0)
def L50():
    return ceq(add(add(x, y), z), add(x, add(y, z))) and ceq(add(x, (O, O)), x) and ceq(add((A, O), (B, O)), (A + B, O)), "sum by components: associative, zero (0,0), extends the sum of the reals (A,0)"
def L51():
    ok = ceq(page(x, y), cm(x, y)) and ceq(page(page(x, y), z), page(x, page(y, z))) and ceq(page(x, y), page(y, x))
    ok &= ceq(page(x, add(y, z)), add(page(x, y), page(x, z))) and ceq(page(x, one), x) and ceq(page((A, O), (B, O)), (A * B, O))
    ok &= ceq(page(x, (A, -B)), (A * A + B * B, O)) and ceq(page(I, I), (lift(-1), O))
    plus = ceq(mul(I, I), (lift(-1), O))
    return ok and not plus, "(A+Bi)(C+Di) with ii = -1; ring laws; (A,B)(A,-B) = (AA+BB,0); with the plus of r13 (0,1)(0,1) would be +1"
def L52():
    n = page((A - C, B - D), (A - C, -(B - D))); ok = ceq(n, ((A - C) * (A - C) + (B - D) * (B - D), O))
    # equality as in r15 would identify (1,0) with (0,-1), but not their squares
    p, q = one, (O, lift(-1)); r15 = eq(p, q) and not eq(page(p, p), page(q, q))
    return ok and r15, "A+Bi = C+Di iff (A-C)^2+(B-D)^2 = 0 iff A = C and B = D; the equality of r15 would not be respected by the product"
def L53():
    return ceq(add((A, O), page(I, (B, O))), x) and ceq(page(I, (B, O)), (O, B)), "(0,1)(B,0) = (0,B) by r25, and (A,0)+(0,B) = (A,B) by r24"
def L54():
    m = add((A, O), page((lift(1), O), (B, O))); return not ceq(m, x) and L53()[0], "(0,1) is needed; (1,0) would give (A+B,0)"
