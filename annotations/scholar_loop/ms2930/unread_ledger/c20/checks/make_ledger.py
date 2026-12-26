"""Writes ledger.tsv (12 columns) from the entries below; the result column comes from run_all.py."""
import os, runpy
H = os.path.dirname(os.path.abspath(__file__))
R = runpy.run_path(os.path.join(H, "run_all.py"))
# page, place, kind, assertion, claim as given, repair, ink, status, note
h = "holds as read"
E = """
80|r04-r05|equivalence|a<c is defined by the existence of an x with a+x=c|for a,c in 1..8: a<c iff ex x al(a,x,c)|-|-|h|a definition; checked only that it is the right one for positive integers. The outline for the verb in r05 is not decided by this
80|r06-r07|axiom|the formula is the associative law for the relation al|al(a,b,c) & al(c,d,r) & al(b,d,s) -> al(a,s,r); compared with associativity for all 16 operations on two things|r07.2: assoziatives? -> assoziatives|shown 90|change|the page's name for the law is required by the formula: kommutatives would be wrong
80|r08|axiom|the formula is the commutative law for the relation al|al(a,b,c) -> al(b,a,c); compared with commutativity for all 16 operations on two things|r08.2: kommutatives? -> kommutatives|shown 92|change|required by the formula; the outline differs from that of r07
80|r09|axiom|to every x and y there is a sum|all x all y ex z x+y=z on 1..8|-|-|h|instances only; the statement about all numbers needs an infinite domain
80|r13-r14|step|this formula is the associative law with other letters|instance of r06-r07|-|-|h|the page does not say so; all three premises come out in his order
80|r15-r16|step|the formula of r13-r14 with al(r,s,d) exported|(P&Q&R->S) equivalent to (R->(P&Q->S))|-|-|h|-
80|r17|step|d is bound on both sides by (Ez)|(all d.(R(d)->(P&Q->S(d)))) -> ((ex z.R(z)) -> (ex z.(P&Q->S(z))))|-|-|h|R(d) for al(r,s,d), S(d) for al(a,d,c); allowed because d occurs nowhere else
80|r18|step|(Ez)al(r,s,z) is obtained from (x)(y)(Ez)al(x,y,z)|(all x all y ex z al(x,y,z)) -> (ex z al(r,s,z))|-|-|h|instance x:=r, y:=s
80|r19-r20|step|r20 follows by the scheme of detachment from r18 and the result of r17|mp(r18, r18 -> r20, r20)|-|-|h|-
81|r02-r03|step|r03 is a transformation of r20 of page 80|(ex z.(P&Q->S(z))) <-> (P&Q->(ex z.S(z)))|-|-|h|-
81|r04-r06|step|two applications of the scheme for the existential sign, with exportation and importation, give r06|(all r all s (P(r)&Q(s)->C)) -> ((ex x P(x))&(ex y Q(y))->C), and exportation|-|-|h|-
81|r06 (also page 80 r10-r12)|provable|transitivity of < follows from the axioms|ground instances: P,Q,R, P&Q&R->S give S; and all relations on two things|-|-|h|the ground instances are a complete proof
81|r07|other|the commutative law is not used|transitivity in all relations on two things without each axiom in turn; one relation on five things|r07.2: kommutative? -> kommutative|shown 90|change|exactly one of the three axioms can be left out, the commutative law: the word is required. The outline is the one of page 80 r08
81|r09.3|reading|the primitive predicates of the geometric axioms are named after the heading (unread)|predicates and numbers of places collected from r13-r17|r09.3: unread -> Pu(x), Gr(x). Inc(x,y)|shown 95|change|the calculation leaves a family: the three predicates are fixed, order and variables are not
81|r11-r12|axiom|struck axiom: with two points there is a line on which x lies|all x all y (Pu(x)&Pu(y) -> ex z (Gr(z)&Inc(x,z)))|-|-|h|struck out and evidently broken off: y is not used after the arrow. A true sentence of plane geometry nevertheless
81|r13|axiom|incidence holds only between a point and a line|all x all y (Inc(x,y)->Pu(x)&Gr(y))|-|-|h|-
81|r14|axiom|as transcribed: for a point x and a line y there is an x with Inc(x,z) and Inc(y,z)|all z all x all y (Pu(x)&Gr(y) -> ex x (Inc(x,z)&Inc(y,z)))|r14.1: Gr(y) -> Pu(y); (Ex) -> (Ez)|shown 97|change|T row, entered as doubt. The transcribed formula is false in every plane tried, leaves z free, and with r13 makes everything a line
81|r14|reading|the repaired axiom: any two points lie on a line|8 candidates: second predicate Pu or Gr, bound variable x, y, z or u; which hold in all three planes|r14.1: Gr(y) -> Pu(y); (Ex) -> (Ez)|shown 97|change|exactly one candidate passes, and the ink shows it; neither of the two changes alone is enough
81|r16-r17|axiom|two different points lie on at most one line|all x y z u (x!=y & Inc(x,z)&Inc(y,z)&Inc(x,u)&Inc(y,u) -> z=u)|-|-|h|-
81|r15|reading|(z)(u) is an insertion into the prefix of r16|the axiom with z,u quantified|r15.1: [(z)(u)?] -> (z)(u)|shown 96|change|the calculation says nothing between bound and free z, u; the ink is plain, and r16 of the transcription already contains the insertion
81|r20|other|a formula and its negation are not both derivable|-|-|-|not checkable|-
81|r21|step|(x)A(x) and (x)(Ey)A(x,y) are replaced by A|quantifiers and arguments erased|-|-|h|the rule by which L23 and L24 are computed
82|r01|step|(x)A(x)->A(a) goes over into A->A|erase((all x.A(x))->A(a)) = A->A, and this is a tautology|-|-|h|-
82|r02-r03|step|the scheme for the universal sign brings no change at all|erase(P->B(a)) = erase(P->(all x.B(x)))|-|-|h|-
82|r02-r04|other|so only identical formulas are obtained|-|-|-|not checkable|-
82|r07, r09|domain|the formula is identical for one thing but not for two|(all x.A(x)) | ~A(a): least domain in which it fails|r09.1: einzählig? -> einzählig|shown 92|change|the numeral is required by the calculation
82|r10-r11|domain|the formula is identical for two things but not for three|(all x.A(x)) | (all x.(~A(x)|B(x))) | (all x.(~A(x)|~B(x))): least domain in which it fails|r11.5: dreizählig? -> dreizählig|shown 90|change|the numeral is required by the calculation
82|r20|domain|on the things 1,2 (x)A(x) becomes A(1)&A(2)|same truth value for all predicates on two things|-|-|h|-
82|r21|domain|on the things 1,2 (Ex)A(x) becomes A(1)vA(2)|same truth value for all predicates on two things|-|-|h|-
83|r02.2|reading|A(1), B(2), B(1,2) are written shorter (unread)|abbreviation rule read off from r08 -> r09, applied to the three formulas of r01|r02.2: unread -> A_1, B_2, B_{12}|shown 97|change|exactly one candidate
83|r06.1|reading|the variables in which the transformed formula has to be identical (unread)|variables that occur in the transformed r11 and r13|r06.1: unread -> A, B, A_1, B_1, B_2|shown 97|change|a family: the calculation fixes neither choice nor order
83|r07-r08|step|the example: r08 is the first step of the transformation of the formula that stands in r07|(ex x all y A(x,y)) -> (all y ex x A(x,y)): valid; outermost quantifiers expanded = r08|-|-|h|the formula stands plainly in the ink of r07 ((Ex)(y)A(x,y) -> (y)(Ex)A(x,y), after a struck (x)) but has no token in text.md, only the note; it should be added
83|r09|step|r09 is the two-fold transformation of r08|expanded and abbreviated r08 = r09|-|-|h|-
83|r09-r10|provable|this is an identical formula|tautology|-|-|h|-
83|r11|equivalence|the negated universal is equivalent to the existence of a negated instance|~(all x.A(x)) <-> (ex x.~A(x))|-|-|h|the bar over (x) alone negates the whole
83|r12|equivalence|the transformation of r11 is an identical formula|expanded r11 = r12, tautology|-|-|h|-
83|r13|equivalence|a constant member of a disjunction may be drawn out of the universal sign|(all x.(A|B(x))) <-> A|(all x.B(x))|-|-|h|-
83|r14|equivalence|the transformation of r13 is an identical formula|expanded r13 = r14, tautology|-|-|h|-
83|r16|axiom|initial formula|(all x.A(x)) -> A(a)|-|-|h|-
83|r17|step|r16 with a:=1 goes over into an identical formula|expanded r16 with a:=1 = r17, tautology|-|-|h|in the ink a struck beginning with German letters stands to its left
83|r18.1|reading|r16 with a:=2 goes over into this formula (unread)|expanded r16 with a:=2, consequents A_1 and A_2 tried|r18.1: unread -> A_1 & A_2 -> A_2|shown 97|change|exactly one candidate
83|r19-r20|step|if A->B(1) and A->B(2) are identical, so is A->B(1)&B(2)|P->B1, P->B2 give P->B1&B2|-|-|h|-
""".strip().split("\n")
early = {"L17": "-"}
out = []
for i, l in enumerate(E, 1):
    k = f"L{i:02d}"
    if k == "L26" or k == "L27":   # these lines hold a "|" inside the formula
        c = l.split("|"); c = c[:4] + ["|".join(c[4:-4])] + c[-4:]
    elif "A(1)vA(2)" in l or "(A|B(x))" in l:
        c = l.split("|"); c = c[:4] + ["|".join(c[4:-4])] + c[-4:]
    else: c = l.split("|")
    assert len(c) == 9, (k, len(c))
    pg, pl, kind, ass, cl, rep, ink, st, note = c
    if k in R["NOT"]: res, why = "not checkable", R["NOT"][k]
    else: ok, why = R[k](); res = "PASS" if ok else "FAIL"
    st = {"h": h, "change": "holds with a change the ink shows"}.get(st, st)
    note = why if note == "-" else note + ". Computed: " + why
    out.append("\t".join([k, pg, pl, kind, ass, cl, res, rep, ink, st, "-", note]))
open(os.path.join(os.path.dirname(H), "ledger.tsv"), "w").write("\n".join(out) + "\n")
print(len(out), {r: sum(o.split("\t")[6] == r for o in out) for r in ("PASS", "FAIL", "not checkable")}, {len(o.split("\t")) for o in out})
