"""Builds ledger.tsv and the changes.tsv files; the result column comes from run_all.py."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); sys.path.insert(0, H)
import run_all
RES = {n: f() for n, f in run_all.CH}
# id ¦ page ¦ place ¦ kind ¦ assertion ¦ claim for the program ¦ note   [¦ repair ¦ ink]
T = r"""
L01¦89¦r00¦equivalence¦Negation of a logical function corresponds to the complement of its set.¦not Phi(x) iff x in complement of phi¦domains of 1-4 things
L02¦89¦r02¦equivalence¦Conjunction corresponds to intersection, disjunction to union.¦Phi&Psi iff in the intersection; Phi or Psi iff in the union¦domains of 1-4 things
L03¦89¦r03.1¦reading¦The unread formula is true if and only if phi is a subset of psi (r03-r04).¦which of the 32 forms Qx.(Phi(x) op Psi(x)) is true exactly when phi is contained in psi¦exactly one candidate of the form Qx(Phi op Psi), up to logically equivalent spellings; the ink shows it. A formula (Ex)(Phi(x) & Psi(x)) stands at the right end of r04 without a token in text.md; the page says nothing of it (it would express that the sets meet)¦r03.1: ¤ → $(x)(\Phi(x) \seq \Psi(x))$¦shown 98
L04¦89¦r05–r06¦equivalence¦(x)(Phi(x) ~ Psi(x)) is true if and only if phi and psi are the same set.¦all x. (P(x) <-> R(x)) against P = R¦domains of 1-4 things
L05¦89¦r07–r10¦equivalence¦To the function < on the positive integers corresponds the set of pairs (m,n) with m smaller than n.¦(a,b) in {(m,n): m<n} iff a<b, for 1..40¦a definition worked on an example; checked on an initial piece only
L06¦89¦r11–r13¦equivalence¦(x)(Ey)Phi(x,y) is true iff every thing occurs at least once as first element in the set of pairs.¦all x. ex y. F(x,y) against {first elements} = domain, all relations¦domains of 1-3 things; the word for the first (not second) element is required
L07¦89¦r18–r19.1¦equivalence¦If a formula is valid, its negation is not satisfiable.¦valid(F) implies not satisfiable(~F), all sentences Qx Qy M(A(x),A(y))¦exact for this class (bound 2 for one monadic predicate); holds in general by definition
L08¦89¦r19¦equivalence¦If a formula is satisfiable, its opposite is not valid.¦satisfiable(F) implies not valid(~F), same class¦exact for this class
L09¦89¦r16–r17¦other¦Validity is not decidable without more ado but is a problem from case to case.¦-¦remark on the general problem, infinite
L10¦90¦r02–r03¦domain¦Validity depends on the domain of individuals; for finite domains one gets validity for k things.¦(ex x. A(x)) -> (all x. A(x)) valid for 1 thing and not for 2¦the example is that of p. 93 r08
L11¦90¦r05.2¦reading¦The unread formula lists the basic predicates of the example (geometry).¦predicates with their places in r06-r10 against those replaced in r20-r23 and those read¦a family: the calculation fixes the four predicates and their number of places, not order or letters of the variables. One deleted sign before the last formula¦r05.2: ¤ → ${\it Pu}(x), {\it Gr}(x), {\it Inc}(x,y), x = y$¦shown 95
L12¦90¦r06¦axiom¦x = x is an axiom of equality.¦x = x¦= taken as identity
L13¦90¦r07¦axiom¦Equal things have the property Pu together.¦x = y -> (Pu(x) -> Pu(y))¦= taken as identity
L14¦90¦r08¦axiom¦Equal things have the property Gr together.¦x = y -> (Gr(x) -> Gr(y))¦the left side is not written again on the paper
L15¦90¦r09¦axiom¦Equal things may be exchanged in the first place of Inc.¦x = y -> (Inc(x,z) -> Inc(y,z))¦= taken as identity
L16¦90¦r10¦axiom¦Equal things may be exchanged in the second place of Inc.¦x = y -> (Inc(z,x) -> Inc(z,y))¦= taken as identity
L17¦90¦r15–r17¦equivalence¦S is derivable from the axioms iff the implication A1&...&Ak->S is derivable.¦consequence from A1,A2 iff A1&A2->S valid, closed sentences, k=2¦checked for consequence instead of derivability; the syntactic statement is the deduction theorem
L18¦90¦r18¦other¦The equivalence of r17 is asserted only if the axioms contain no free variables.¦A(x) -> all x. A(x) has a countermodel though (x)A(x) follows from A(x) by the rule¦the proviso is needed. The equality axioms r06-r10 as written do have free variables: they must first be closed, as p. 92 r17 says
L19¦90¦r19–r23¦equivalence¦Meaning of the signs is eliminated: instead of derivability ask for validity with Pu, Gr, Inc, = replaced by variables A, B, C, D.¦closed axioms r06-r10 with D for = -> consequence: no countermodel; axioms or consequence alone: countermodel¦one worked instance, up to 2 things
L20¦90¦r25¦other¦The completeness of the rules is only tried out empirically.¦-¦no finite calculation
L21¦90¦r26¦other¦The inferences of elementary geometry can be carried out in the predicate calculus.¦-¦no particular inference on the page
L22¦92¦r01–r02¦equivalence¦One may always assume that the formula contains no free variables.¦M(A(x),A(y)) valid iff its universal closure is, all 16 matrices¦exact for this class
L23¦92¦r03–r05¦equivalence¦Simplest case: (x)(y)(z)A(x,y,z) with A free of quantifiers is decided by A(1,2,3).¦valid iff A(1,2,3) a tautology, all 256 matrices over one predicate¦r03.1 holds two separate formulas in one token (wide gap on the paper)
L24¦92¦r12–r13¦equivalence¦The four formulas state: set empty, not empty, complement empty, complement not empty.¦~ex x. F; ex x. F; all x. F; ~all x. F against the four statements about F¦order of the four formulas agrees with the order of the words
L25¦92¦r17–r18¦equivalence¦If only axioms without free variables are put in place of the axioms, derivability of S is that of the implication.¦closure(A) -> S valid iff S follows from A; the same with the mark read as negation¦the mark over the letter A in r18 is a short wavy stroke; read as negation the statement fails, so the tilde of the text is right (allowed by the ink, required by the calculation)
L26¦92¦r16.4¦reading¦The unread formula beside the axioms and S names the basic signs of the example.¦the set of predicate signs of p. 90 r06-r10¦a family: the calculation fixes the set of four signs, the order (24) is free; the ink gives the order¦r16.4: ¤ → ${\it Pu}, {\it Gr}, =, {\it Inc}$¦shown 95
L27¦92¦r20.5–r20.11¦equivalence¦The problem of dependence is the problem of validity.¦S follows from A iff A->S valid¦semantic form, exact for this class
L28¦92¦r21¦equivalence¦The problem of independence is the problem of satisfiability.¦S does not follow from A iff A & ~S satisfiable¦semantic form, exact for this class
L29¦92¦r21.4¦reading¦The unread sign joins independence and the line below it to one right side, satisfiability.¦consistency of A1,A2 iff A1&A2 satisfiable¦the calculation says nothing of the sign itself, only that both lines may share the right side. Below r21 stands a line cut by the edge of the photograph, without tokens: probably "bzw der Widerspruchsfreiheit" (70)¦r21.4: ¤ → $\}$¦shown 90
L30¦93¦r02–r03¦provable¦Example: the formula is valid.¦all x. all y. (A(x,y) & B(x) -> A(x,y))¦validity also follows from the tautology L32. In B(x) a second argument is struck out on the paper
L31¦93¦r04¦step¦The matrix with 1, 2 for x, y.¦A(u,v) & B(u) -> A(u,v)¦instance of A & B -> A
L32¦93¦r05¦provable¦A12 & B1 -> A12 is a tautology.¦A12 & B1 -> A12¦truth table, a proof
L33¦93¦r06¦provable¦The same with free variables a, b is derivable, from which the formula follows.¦A(a,b) & B(a) -> A(a,b)¦-
L34¦93¦r07–r08¦provable¦Counter-example to validity: (Ex)A(x) -> (x)A(x) is not valid.¦(ex x. A(x)) -> (all x. A(x)) has a countermodel¦two things needed
L35¦93¦r08–r09¦step¦Transformation of the implication into a disjunction.¦r08 <-> r09¦-
L36¦93¦r09–r10¦step¦The quantifiers are brought to the front.¦r09 <-> r10¦-
L37¦93¦r11¦provable¦Not-A1 or A2 is not a tautology.¦~A1 | A2 has a falsifying assignment¦-
L38¦93¦r12¦table¦Phi(1) true, Phi(2) false falsifies the formula.¦assignments making ~A1 | A2 false¦the only one
L39¦93¦r13–r16¦equivalence¦(Ex)(Ey)A(x,y) can be valid only if A(1,1) is a tautology, as constant functions show.¦(Ex)(Ey)A valid iff A(1,1) a tautology, all 65536 matrices over one binary predicate¦necessity and sufficiency
L40¦93¦r17¦step¦If A(1,1) is a tautology, (x)A(x,x) is valid.¦A(1,1) tautology implies (x)A(x,x) valid¦-
L41¦93¦r17.9–r18¦step¦Then also (Ex)A(x,x) and all the more (Ex)(Ey)A(x,y).¦(all x. R(x,x)) -> ex x. R(x,x); (ex x. R(x,x)) -> ex x. ex y. R(x,y)¦needs a non-empty domain
L42¦93¦r19¦provable¦Example of a valid formula of this kind.¦ex x. ex y. (~A(x) | A(y)); ~A1 | A1¦-
L43¦93¦r20¦step¦It can be transformed into a disjunction of two existential formulas.¦r19 <-> r20¦-
L44¦93¦r21¦step¦Transformed further with the negated universal quantifier.¦r20 <-> r21¦the bar stands over the quantifier only: read as its negation
L45¦93¦r22–r23¦step¦Or, as an implication, (x)A(x) -> (Ex)A(x).¦r21 <-> r23, and r23 valid¦-
"""
CHG = {"089": [("r03.1", r"$(x)(\Phi(x) \seq \Psi(x))$", 98, "(x), large bracket, Phi (ring with upright and top bar) (x), long arrow with head, Psi (x), closing bracket; then a blotted deletion before the words", "L03")],
       "090": [("r05.2", r"${\it Pu}(x), {\it Gr}(x), {\it Inc}(x,y), x = y$", 95, "Pu with (x) written over, comma, Gr(x), comma, Inc(x,y), comma, a blotted deletion, then x = y; no full stop", "L11")],
       "092": [("r16.4", r"${\it Pu}, {\it Gr}, =, {\it Inc}$", 95, "after a wide gap: Pu, comma, Gr, comma, two parallel strokes, comma, Inc, full stop; no arguments", "L26"),
               ("r21.4", r"$\}$", 90, "tall closing brace, its point to the right, right before the sign of equality; it takes in this row and the line below, which the edge of the photograph cuts", "L29")]}
out = []
for line in T.strip().split("\n"):
    c = line.split("¦"); assert len(c) in (7, 9), line
    r, comp = RES[c[0]]; res = "not checkable" if r is None else "PASS" if r else "FAIL"
    rep, ink = (c[7], c[8]) if len(c) == 9 else ("-", "-")
    st = "not checkable" if r is None else "holds with a change the ink shows" if rep != "-" else "holds as read"
    note = comp if c[6] == "-" else c[6]
    row = c[:6] + [res, rep, ink, st, "-", note]; assert len(row) == 12 and not any("\t" in x for x in row)
    out.append("\t".join(row))
assert [o.split("\t")[0] for o in out] == [n for n, _ in run_all.CH]
open(R + "/ledger.tsv", "w").write("\n".join(out) + "\n")
for p, rows in CHG.items():
    open(f"{R}/page{p}/changes.tsv", "w").write("".join("\t".join([t, "change", f, str(c), i, l]) + "\n" for t, f, c, i, l in rows))
res = [o.split("\t")[6] for o in out]
n = {k: res.count(k) for k in ("PASS", "FAIL", "not checkable")}
open(R + "/done.txt", "w").write(f"claims listed {len(out)}, PASS {n['PASS']}, FAIL {n['FAIL']}, not checkable {n['not checkable']}, repairs shown in the ink 4\nunread formulas on these pages 4, read 4, left unread 0\n")
print(n, len(out))
