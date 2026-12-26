"""Writes ledger.tsv: the texts below, the results from checks/run_all.py."""
import subprocess, sys
out = subprocess.run([sys.executable, "-I", "-B", "checks/run_all.py"], capture_output=True, text=True).stdout
res = {l.split("\t")[0]: l.split("\t")[1] for l in out.splitlines()}
H, P = "holds as read", "fails on the paper"
# id | page | place | kind | asserts | given to the program | repair | ink | status | earlier | note
T = r"""
L01|91|r02–r03|provable|The struck formula, from which the transition to a finite conjunction was to come by substitution, is a logical identity.|(A->B1)->((A->B2)->(..->((A->Bn)->(A->B1&..&Bn)))), n=1..6, truth tables|-|-|H|-|Struck on the page; replaced by page 92 r09.
L02|91|r02–r03|count|The brackets of the struck formula close.|opened n-1 against closed 3+dots+1, n=4..8|-|-|H|-|The dots stand for the brackets of the terms left out.
L03|91|r16–r17|step|From A -> Ba one may go over to A -> (a)Ba (a not free in A).|(all a.(A->B(a))) -> (A -> all a.B(a)), up to 4 things|-|-|H|-|No countermodel up to 4; the rule itself is laid down on page 76.
L04|91|r15, r17|step|From Ba -> A one may go over to (Ea)Ba -> A.|(all a.(B(a)->A)) -> ((ex a.B(a)) -> A), up to 4 things|-|-|H|-|No countermodel up to 4.
L05|91|r21.1|axiom|First quantifier axiom.|(all a.A(a)) -> A(b)|-|-|H|-|No countermodel up to 4.
L06|91|r21.1|axiom|Second quantifier axiom.|A(b) -> ex a.A(a)|-|-|H|-|No countermodel up to 4.
L07|91|r22.4, r22.6|step|Formulas got by substitution from the two axioms have the two forms with German K and a functional.|K(..) put for A, fb for b, compared sign for sign|-|-|H|-|-
L08|91|r25–r27|provable|After all is replaced by & and there-is by v over b1..bk, both axiom forms are logical identities.|expansion of both forms for five K (four with inner quantifiers), k=1..3, every b_nu; truth tables|-|-|H|-|k=0 (no such formula in the end piece) is not mentioned on the page; one numeral must then be taken. The words underlined in r23-r24 confine the list to the end piece: see L11.
L09|91|r26–r27|step|The formulas got in this way come by substitution from logical elementary formulas.|K1&..&Kk -> K_nu instance of B1&..&Bk -> B_nu, and dually, k=1..5|-|-|H|-|-
L10|91|r07–r09|step|(Struck) by the change neither schema loses its character and a numerical end formula is not touched.|expansion of F -> G is expansion F -> expansion G; expansion commutes with putting a term for a parameter; formula without quantifiers unchanged|-|-|H|-|Detachment and K0, Ka->Ka' keep their form. Struck on the page.
L11|92|r13–r17, r24–r25 (with 91 r23–r27)|step|Going on above the obstacle one meets again a proof of the same kind, so that in the end all starting formulas are right numerical formulas.|proof of 0=0: (x)(x=0)->a'=0; (x)(x=0)->(a)(a'=0); (a)(a'=0)->0'=0; 0' not 0; not (x)(x=0); 0=0. End-piece list {0}; truth of every starting formula|no single sign repairs it|not shown 95|P|-|Not a slip of the pen, a gap of the method. The end piece contains only the functional 0; then the axiom above the obstacle becomes 0=0 -> 0'=0, which is wrong. S06: with one common list {0..n} the axiom formula is never a propositional identity for all a in the list (n up to 12). S01: in this example a longer common list makes the formulas true, S02: a list for each quantifier separately repairs the example; the page has neither. The list is confined to the end piece in underlined words (91 r23-r24).
L12|92|r09.1|provable|The elementary formula for & is a logical identity.|(A->B)->((A->C)->(A->B&C))|-|-|H|-|-
L13|92|r06–r11|step|From the k single formulas one gets A -> Bz1 & .. & Bzk by applying the elementary formula.|k-1 instances and 2(k-1) detachments, sign for sign, k=1..7|-|-|H|-|The conjunction comes out bracketed to the left.
L14|92|r12|equivalence|A&B&C is written for (A&B)&C.|(A&B)&C <-> A&(B&C); comparison with the result of L13 for k=3|-|-|H|-|The convention is exactly the bracketing which L13 produces.
L15|92|r13.7|reading|We have to go back from the formulas with z1 to zn.|F->B1,..,F->Bn give F->B1&..&Bk for k,n up to 5|r13.7: last index n → k|not shown 88|P|allowed|first: kept n as a slip. For n<k the conclusion does not follow, for n=k it does (S03). The ink has a double hump, no tall stroke, unlike k in r07 and r11: slip of the pen, k is meant; or n is a fresh name for the same number. No change.
L16|92|r14–r15|step|The dual transition for there-is is handled correspondingly.|(B->A)->((C->A)->(BvC->A)) used k-1 times, k up to 6|-|-|H|-|The formula is that of page 76, not written here.
L17|92|r16–r17|count|At each step the maximal unreduced thread length becomes at least 1 smaller.|400 random proof trees, obstacles = quantifier rules; least drop per round|-|-|H|-|Counts lengths only; that the upper part is still a proof is L11.
L18|92|r25 (r19–r25)|count|The same with the induction schema as a further obstacle.|400 random trees, obstacles = quantifier rules and induction; least drop = 1|-|-|H|-|The bound 1 is attained, so 'at least' is the right word. Copies of a premise have equal length.
L19|92|r04.4|reading|The unread formula names the functionals reduced to z1..zk: b1 .. bk.|expanded axioms with k numerals for k functionals (pass), with one functional more (fail)|r04.4: ¤ → $\mathfrak{b}_1 \dots \mathfrak{b}_k$|shown 94|holds with a change the ink shows|required|first: change. The number of functionals must be that of the numerals; b1, three dots, b with index k stand in the ink.
L20|93|r02–r06|step|If Sol A is proved, A(eps A) may be used as a starting formula.|exactly one thing with A => that thing has A, up to 6 things|-|-|H|-|No countermodel up to 6 (evident in general).
L21|93|r13–r16|domain|For the nested term Sol_b B(a,b) and Sol_a A(a,eps_b B(a,b)) are needed, Sol_a A(a,c) in general is not.|all A(.,.) and functions eps on 2 things: conditions true, general Sol_a true / false|-|-|H|-|Confirms the word 'nicht' of r15.9.
L22|93|r17 (r14.2)|arithmetic|eps_b(B a,b) is the least divisor of a other than 1, given as an example where Sol_b B(a,b) holds with a as parameter.|a=1..120: a least divisor other than 1 exists|r17.5: 1 → 0 tried, or 'a other than 1' added|not shown 97|P|-|Fails only at a=1; passes for a=2..120 (S04). With 0 for 1 Sol_b holds for all a, but then r19 fails (S05), so 1 is right. Tacit condition a other than 1; the 1 is plain in the ink.
L23|93|r18–r19.8|arithmetic|The second eps cannot be introduced: a and c need not have a common divisor other than 1.|search a,c in 2..119 without common divisor other than 1|-|-|H|-|E.g. 2 and 3. Confirms the word 'nicht' of r19.6.
L24|93|r19.9–r19.11|arithmetic|The nested eps can be introduced.|a=2..120, c := least divisor of a other than 1: a least common divisor other than 1 exists|-|-|H|-|It equals c. a=1 excepted (L22). First formalisation with the bound a as the number divided: L25.
L25|93|r18.1|reading|eps_a A(a,c) is the least common divisor other than 1 of a and c: a at once the bound variable and the number divided.|number of a in 2..120 with a = least common divisor of a and its least divisor|r18.1: bound letter other than a|not shown 93|P|allowed|first: kept as a loose notation. Taken to the letter every prime satisfies it, so there is no unique a and the nested eps would not be allowed. The ink has a in index, bracket and at the row end: loose notation on the paper, a new letter x is meant for the bound place.
L26|94|r01–r04|provable|(Ea)(Aa & Ba) is provable from Sol A and the axioms if B eps is an axiom instance.|Sol A & all a.B(a) -> ex a.(A(a)&B(a)), up to 4 things|-|-|H|-|The proof itself: L27-L32.
L27|94|r06|provable|If B is A this is trivial.|(ex a.A(a)) -> ex a.(A(a)&A(a)), up to 6 things|-|-|H|-|Only the existence part of Sol A is used.
L28|94|r07|step|Otherwise Ba too comes from an axiom by substitution.|three axioms with eps put for a variable, eps changed to a: sign for sign the instance with a|-|-|H|-|Tried on the two quantifier axioms and a=a. a must be new (r02-r03).
L29|94|r09.3|provable|Second premise.|B(a) -> (A(a) -> A(a)&B(a))|-|-|H|-|Page 76 has the formula with the members in the order A, B; here they are exchanged.
L30|94|r09–r11|step|Detachment.|B(a), r09.3 / A(a) -> A(a)&B(a)|-|-|H|-|-
L31|94|r12–r13|step|Hence, as shown earlier, (Ea)Aa -> (Ea)(Aa & Ba).|(all a.(A(a)->A(a)&B(a))) -> ((ex a.A(a)) -> ex a.(A(a)&B(a))), up to 4 things|-|-|H|-|The reference is page 78; its steps (axiom, chain, rule) go through.
L32|94|r14|step|Hence Sol A -> (Ea)(Aa & Ba).|from X -> Y follows X&U -> Y; semantic check up to 4 things|-|-|H|-|-
L33|94|r15.4–r15.7|step|The inference to be replaced is a detachment.|S(e), S(e)->T(e) / T(e)|-|-|H|-|-
L34|94|r16–r17|equivalence|Instead of the two premises with eps we now have the two there-is formulas.|(Ea)(Aa&Ba) with S and S->T for B; under Sol A equivalent to S(eps), S(eps)->T(eps), up to 3 things|-|-|H|-|-
L35|94|r19.1|provable|From Sol A one gets Ab & Ac -> (Ab -> Ac) (second pair Latin).|Sol A -> (A(b)&A(c) -> (F(b)->F(c))), up to 4 things|-|-|H|-|-
L36|94|r18.1|reading|The formula of r19 comes from Sol A, not from r16 and r17 alone.|r19 without uniqueness; with r16 and r17 only: countermodels with 2 things|-|-|H|allowed|first: r18.1 und → aus. Sol A is indispensable for r19; both words name it as a source, so the calculation does not decide between them.
L37|94|r21.1|equivalence|r21 comes from r19 by rearrangement.|truth table, r19 <-> r21|-|-|H|-|-
L38|94|r22.1|step|r22 from r21 by the rule for there-is.|b not free on the right; sign for sign; up to 3 things|-|-|H|-|-
L39|94|r23.1|step|From r22: .. -> (Ac & Bc -> Ac & Bc) (German, then Latin A).|E->(P->F) gives E->(P&G->F&G)|-|-|H|-|E is the left side of r22, not repeated on the page.
L40|94|r24.1|step|From r23: .. -> (Ac & Bc -> Ac & Ac & Bc).|E->(P&G->F&G) gives E->(P&G->(P&F)&G)|-|-|H|-|Bracketed to the left as laid down on 92 r12.
L41|94|r23–r24|step|The arrows can also be read as leading from the line before.|(P->F)->(P&G->F&G) and the next one: tautologies|-|-|H|-|Either way of taking the leading arrow is sound; page 95 needs the first.
L42|94|r26|step|S for A and S->T for B satisfies the premise of r24.|instance of r24; left side = r16 with b for a; detachment gives Ac&(Sc->Tc) -> Ac&Sc&(Sc->Tc)|-|-|H|-|The result is the first line of page 95 as read.
L43|94|r15–r26|provable|The replaced inference: r16, r17 and Sol A lead to (Ea)(Aa & Ta).|Sol A & r16 & r17 -> ex a.(A(a)&T(a)), up to 4 things|-|-|H|-|Ends on page 95. No countermodel up to 4.
L44|94|r18–r19|other|Sol A (uniqueness) is needed for this inference.|the same with (Ea)Aa only: countermodel with 2 things|-|-|H|-|Implied by the page's appeal to Sol A.
L45|93|r21|step|The eps can be removed from the proof of a numerical formula: a formula without eps is recovered at the end.|(ex a.(A(a)&T)) -> T, up to 5 things|-|-|H|-|Only the last step of the claim; the replacement itself L26-L43, induction and the quantifier rules on page 95, parameters on page 96.
L46|94|r26.10|reading|The variable after B is c.|r24 with B at c := Sc->Tc and with B := Sc->Tc constant in b|-|-|H|allowed|first: kept c (written over b). Both give the same instance; the calculation does not decide. The ink has the correction to c.
L47|94|r12 (struck)|step|The struck Ab -> Ab & Bb is r11 with b for a.|renaming, sign for sign|-|-|H|-|First step of the way of page 78; struck because the result is only cited.
L48|91|r11–r12|other|A proof can be resolved into a tree as before.|-|-|-|NC|-|Informal; depends on pages 87-88.
L49|91|r18–r19|other|Between the lowest obstacles and the end formula the free variables can be removed.|-|-|-|NC|-|Informal; depends on the procedure of page 88.
L50|91|r27.6–r27.15|other|Within the end piece the functionals can be reduced to numerals.|-|-|-|NC|-|Depends on the recursions of pages 88-89.
L51|92|r19–r22|other|Combined with the procedure for induction each round cuts off a treatable end piece.|-|-|-|NC|-|Informal; the length count is L18, the gap L11.
L52|93|r07–r08|other|In the proof of Sol A only eps with Sol already proved may be used.|-|-|-|NC|-|A rule, laid down and not asserted; it gives the order for 'last introduced' (r22).
L53|94|r05|other|The substitution of eps is avoided; at most an earlier eps is substituted.|-|-|-|NC|-|A statement about the whole proof; L28 shows it for an instance.
L54|92|r10 (struck)|other|(B & C) & D stands under r09 and is struck.|-|-|-|NC|-|A fragment, nothing is asserted.
"""
rows = []
for l in T.strip().splitlines():
    c = l.split("|")
    assert len(c) == 11, (l[:60], len(c))
    i = c[0]; r = res.get(i, "not checkable")
    st = {"H": H, "P": P, "NC": "not checkable"}.get(c[8], c[8])
    assert (r == "FAIL") == (st == P) and (r == "not checkable") == (st == "not checkable"), i
    rows.append("\t".join(c[:6] + [r, c[6], c[7], st, c[9], c[10]]))
assert {i for i in res if i[0] == "L"} <= {r[:3] for r in rows}
open("ledger.tsv", "w").write("\n".join(rows) + "\n")
from collections import Counter
print(len(rows), Counter(r.split("\t")[6] for r in rows), {r.count("\t") for r in rows})
