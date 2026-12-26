"""Writes ledger.tsv from the lines below and the verdicts of run_all.py."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import run_all
R = {}
for n, f in run_all.C: R[n] = f()
S = "holds as read"
# id | page | place | kind | assertion | as given to the program | note | (status, earlier)
T = r"""
L01|099|r02.1|axiom|The choice function applied to A gives the existential quantifier.|(b)(Ab -> Ae) -> (Ae <-> (Ea)Aa)|no countermodel up to 4, not a proof (the proof is one line: L03)
L02|099|r03.1|axiom|The choice function applied to not-A gives the universal quantifier.|(b)(~Ab -> ~Ad) -> (Ad <-> (a)Aa)|no countermodel up to 4; the bar stands only inside the bracket and is needed there
L03|099|r01–r03|provable|With these two axioms one gets the calculus with (a) and (Ea).|Ab -> E, G -> Ab, and the two rules, propositionally from r02, r03 and the choice axiom of page 98|the epsilon term is put for the free variable in the rules
L04|099|r03.3–r03.4|other|The descriptive "the one which" is covered too.|exactly one thing has A -> the chosen thing is it|no countermodel up to 4; taken from an aside of two words
L05|099|r08–r10|axiom|Three kinds of initial formula for one epsilon, terms a, b, c ... k.|A(t)->A(e), e/=0->A(e), A(t)->e<=t, for all A on 0..6|only the least number, else 0, satisfies all three
L06|099|r13–r14|step|After putting 0 for epsilon, formulas of the second and third kind are true.|0/=0 -> A(0); A(t) -> delta(0,t)=0|
L07|099|r14–r16|step|Only a formula of the first kind can become false, and then A(z) is true and A(0) false for some z.|not (A(t)->A(0)) iff A(t) and not A(0)|
L08|099|r16–r18|step|Going through 0, 1, ... z one meets a first z0 with A(z0), and z0 is not 0.|for all A on 0..6 and all z with A(z), not A(0)|z0 does not depend on which false formula gave z
L09|099|r18–r19|step|With z0 for epsilon all formulas of the first and second kind are true.|A(t)->A(z0); z0/=0 -> A(z0)|
L10|099|r19–r22|step|The third kind is true too: a z1 with A(z1) does not precede z0, so delta(z0,z1)=0.|A(z1) -> delta(z0,z1)=0, delta computed by the recursion of page 116|with a later z instead of the first z0 it fails, so "zuerst" matters; order of the arguments of delta confirmed
L11|099|r13–r19|other|Used silently: the value of A(z) does not depend on what is put for epsilon.|A(x,e) with e the replacement: is kind 1 still true after the second replacement?|PASS means: the condition is necessary (a table breaks the proof without it); stated only on page 117
L12|100|r01.2|axiom|Choice axiom for functions.|A(g) -> A(eps_f A f) for all predicates of the 8 functions {0,1,2}->{0,1}|finite check only
L13|100|r03.1|axiom|Axiom of equality of choice: equivalent predicates have equal chosen functions.|operator on extensions; and r01 without r03 over 2 things|consistent with r01 and not a consequence of it
L14|100|r04|provable|For numbers this axiom can be dispensed with.|the three axioms of page 98 leave one value of epsilon for every A on 0..6|
L15|100|r08–r10|other|The values 0, 1, 2, 3 code an ordering of a set of numbers.|every pair gets exactly one of the values, all ordered subsets of 0..3|
L16|100|r12–r17|equivalence|A(h,f): h is a segment of the ordering f.|r15, r16, r17 iff h is an initial part, all ordered subsets of 0..3|
L17|100|r18–r24|equivalence|The formula says that f is a well-ordering.|formula iff every non-empty subset has a first element, codes on subsets of 0..3, transitivity not presupposed|on finite sets the formula even forces transitivity, given f(a,b)=2 iff f(b,a)=3
L18|100|r18–r24|domain|The formula rejects an order that is not a well-ordering.|descending order of all numbers, h=0|b=a+1 refutes every a: infinite domain, evident from the form
L19|100|r20.1|step|The clause that something of the ordered set lies outside h is needed (inserted by the writer).|r19–r24 without r20|first version claimed the need for every non-empty set and failed: with h the whole set a non-member a makes both sides false. The clause matters exactly when all numbers are ordered
L20|100|r23–r25|equivalence|In words: on every segment follows a first element.|matrix of r23, r24 iff a is the first member outside h, for proper segments|r25 leaves out "proper", r20 has it
L21|101|r10–r11|axiom|The two axioms for the case function phi; consistency proof easy.|exactly one value for every a, b, u, v below 3|a rule of computation, so the same for all numerals
L22|101|r12.1|provable|There is an f satisfying the recursion for given a and b.|initial pieces, all b-tables with 2 or 3 values|exactly one f each time; the infinite statement is not decided by this
L23|101|r17, r20.2|step|g0(0) = a.|phi(0,0,a,0)=a|
L24|101|r19–r21|step|With g0 for f and 0 for n the formula A(f,n) becomes provable.|A(g0,0), all b-tables with 2 values|x<0 is never true
L25|101|r16.1|other|The sign < in A(f,n), corrected by the writer from a sign with a double stroke below.|A with <= : start and step tried|PASS means: the correction is needed; with <= both start and step fail
L26|101|r22.1|axiom|A(g0,0) -> (Ef)A(f,0).|A(g,c) -> (Ef)A(f,c)|no countermodel up to 3
L27|101|r26.4|step|Off n' the function g equals f.|y/=n' -> g(y)=f(y), g from r23|
L28|101|r27.1|step|g(0) = f(0).|all cases|uses 0 /= n'
L29|101|r27.1|step|g(n') = b(f(n),n) = b(g(n),n).|all cases|second equation uses n /= n'
L30|102|r01.1|step|f(0)=a -> g(0)=a.|all cases|
L31|102|r03.1|arithmetic|a<n -> a'<n'.|a, n to 14, < from delta as on page 116|
L32|102|r03–r04|step|Hence g(a')=f(a') and g(a)=f(a).|a'<n' -> both equations|
L33|102|r05.1|step|Below n the recursion equation passes from f to g.|all cases|
L34|102|r06.1|step|The premise a<n is distributed over the implication.|(P->(Q->R)) -> ((P->Q)->(P->R)), and all cases|brackets after the second b left out by the writer, unambiguous
L35|102|r07.1|step|The conclusion holds even for a<n'.|follows from r06, r09 and p. 101 r27, and all cases|without p. 101 r27 it does not follow
L36|102|r09.2|arithmetic|a<n' -> a<n or a=n.|a, n to 14|
L37|102|r10|step|(a) can be put before both sides.|(a)(P->Q) -> ((a)P -> (a)Q)|no countermodel up to 4
L38|102|r11.1|step|A(f,n) -> A(g_{f,n},n').|all cases|
L39|102|r12.1|step|(Ef)A(f,n) -> A(g_{f,n},n').|for every free f on the right, all cases|f bound on the left, free on the right. Slip of the pen or loose writing; r11 and r16 say what is meant; nothing later uses r12
L40|102|r12.1|other|Which change makes r12 true?|no (Ef) on the left; (Ef) on the right too; the chosen f in the index|three repairs pass, none is in the ink
L41|102|r14–r15|step|A(g,n') -> (Ef)A(f,n'), and the instance with g_{f,n}.|existential axiom up to 3, instance in all cases|
L42|102|r16.1|step|(Ef)A(f,n) -> (Ef)A(f,n').|rule for (Ef) applied to r11 and r15; all cases|does not need r12
L43|102|r17.6|step|By induction (Ef)A(f,n) for every n.|n = 0..3, all b-tables with 2 values|start L24, L26, step L42
L44|102|r18.13|arithmetic|The premise a<a' is always satisfied.|a to 199|
L45|102|r18–r21|step|Put a' for n, drop the premise a<a', and the formula without n results.|same step with S(f(a'),f(a)) for the equation: S = descending; and a structure with 2 things|the letter put for n is caught by (a). What is proved is an f for each n, what is claimed one f for all. The result is true (L47), the step is not valid; an error of the argument, not of the reading
L46|102|r18.7|other|The substitution of a' for n done correctly, the bound letter renamed.|(Ef){f(0)=a & (c)(c<a' -> f(c')=b(f(c),c))}|holds, but the premise is then c<a', not always true: it cannot be dropped
L47|102|r21.1|provable|There is an f that satisfies the recursion for all a.|uniqueness below n, then F(x)=f_x(x), for every choice of f_n up to 3|repaired proof, reconstructed, not on the page
L48|102|r21.3–r22.8|provable|The recursion function is eps_f B(f).|every f with B(f) is the one computed step by step, 0..4|depends on L45 or its repair L47
L49|101|r04–r08|provable|If the functions are well-ordered, equality of choice can be dispensed with, as for numbers.|first function with A, 8 functions, 2 orders|"der Funktionen" (first reader's insertion at r04.3) is what makes the claim one about functions; allowed
L50|101|r06.3|reading|The relation postulated for functions is written with the order sign, not <.|does < of numbers, taken place by place, order the functions?|first: change of $<$ to $\prec$. It does not; a new relation is needed. But the box could write < for a new relation, so the calculation does not decide between the signs. Seen in the ink: horizontal tail to the left, curved lower arm
L51|099–102|all formulas|other|The formulas as typed are well formed.|brackets balanced; page 100 r19–r24 taken together|
"""
SP = {"L39": ("FAIL", "$(Ef) \\mathfrak{A} f, n \\to$ → $\\mathfrak{A} f, n \\to$, or $\\mathfrak{A} \\mathfrak{g}_{f,n}, n'$ → $(Ef) \\mathfrak{A} \\mathfrak{g}_{f,n}, n'$", "not shown 97", "fails on the paper", "-"),
      "L45": ("FAIL", "no change of one sign repairs it", "not shown 97", "fails on the paper", "-")}
NC = r"""
L52|099|r11|other|All free variables have been removed by the earlier procedure.|-|depends on pages 87–88, which are not mine
L53|101|r01|other|In this way the theory of well-ordering and of the second number class can be founded.|-|informal, infinite domain
L54|101|r02–r03|other|An independent formalisation of the numbers of the second class is possible too.|-|informal
L55|101|r04–r06|other|A well-ordering of the functions can be postulated.|-|needs an infinite domain
L56|101|r05, r07|other|The recursion schema can be dispensed with.|-|the theorem itself is L22, L47; but < was introduced by the recursion for delta (page 116), so < or delta has to be kept as basic: whether that counts, no program decides
"""
rows = []
for l in T.strip().splitlines():
    i, pg, pl, k, a, g, n = l.split("|")
    v = "PASS" if R[i][0] else "FAIL"
    if i in SP: assert v == SP[i][0]; rep, ink, st, er = SP[i][1:]
    else: assert v == "PASS", i; rep, ink, st, er = "-", "-", S, "-"
    if i == "L50": rep, ink, st, er = "r06.3: $<$ → $\\prec$", "shown 88", "holds with a change the ink shows", "allowed"
    rows.append([i, pg, pl, k, a, g, v, rep, ink, st, er, n or "-"])
for l in NC.strip().splitlines():
    i, pg, pl, k, a, g, n = l.split("|")
    rows.append([i, pg, pl, k, a, g, "not checkable", "-", "-", "not checkable", "-", n])
assert len({r[0] for r in rows}) == len(rows) and set(R) <= {r[0] for r in rows}
assert all(len(r) == 12 and all(c and "\t" not in c for c in r) for r in rows)
open(os.path.join(H, "..", "ledger.tsv"), "w", encoding="utf8").write("".join("\t".join(r) + "\n" for r in rows))
print(len(rows), sum(r[6] == "PASS" for r in rows), sum(r[6] == "FAIL" for r in rows), sum(r[6][0] == "n" for r in rows))
