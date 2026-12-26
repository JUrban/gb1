"""Writes ledger.tsv from the lines below and the results of run_all.py given on standard input."""
import sys, os
res = dict((l.split("\t")[0], l.rstrip("\n").split("\t")[1:]) for l in sys.stdin)
H = "holds as read"; HC = "holds with a change the ink shows"; FP = "fails on the paper"
# id|page|place|kind|assertion|claim given to the program|repair|ink|status|earlier|note
L = r'''L01|94|r02–r18|other|A formula (x)(y)(Eu)(Ev)(Ew)F is valid exactly when it is identical in a domain of two things.|random F in a two-place letter: valid on 2 iff valid on 3, true in samples on 4|-|-|H|-|random test, no exception; the general proof is L06, L07, L09, L10, L11
L02|94|r03.3|domain|The domain to be taken has two things (zweizählig).|(x)(y)(Eu)(not-A(x) v A(y)) valid on 1, not on 2|-|-|H|-|supports the reading zwei-: one thing is not enough, two are (L01)
L03|94|r04.4|reading|Instead of two things one may take functions that do not change when certain things are put for one another.|functions on 4 things blind to all but one, or to all but two, against 2 things|r04.4: ¤ → open|unclear 35|open|-|first, asked: both senses pass, so the calculation does not choose between bis auf einen and the other proposals
L04|94|r06–r08|domain|A formula identical for more than k things is so for k things.|valid(k+1) implies valid(k), k=1,2; doubling a thing keeps all truth values|-|-|H|-|the doubling argument is general for the calculus without identity; the converse fails, so the direction as read is the right one
L05|94|r09.2–r09.5|domain|The corresponding theorem holds for satisfiability.|sat(k) implies sat(k+1), k=1,2|-|-|H|-|corresponding = with the direction reversed; literally the same direction would be false
L06|94|r10–r12|count|The disjunction has one member for every choice of u, v, w among 1, 2.|the eight triples against {1,2}^3|-|-|H|-|the 8 of r14 is this number
L07|94|r10–r12|equivalence|Identity for two things is expressed by the one disjunction for the pair (1,2).|400 matrices: tautology for (1,2) iff valid on 2 things|-|-|H|-|the pairs (1,1), (2,2), (2,1) come by identifying or exchanging signs
L08|94|r11.1, r12.1|other|The members are formulas with five arguments.|the six members of r11, r12 parsed with the commas as typed|r11.1, r12.1: a comma put in before the third, before the fifth argument|not shown 95|FP|-|slip of the pen in the middle member of each row, meaning not in doubt
L09|94|r13.1|provable|F(a,b,a,b,a) implies (Eu)(Ev)(Ew)F(a,b,u,v,w).|G(a,b,a) -> (Eu)(Ev)(Ew)G(u,v,w)|-|-|H|-|the member 121 of r12
L10|94|r14–r15|step|With eight such formulas and the schema of disjunction r15 is obtained.|8 implications valid; with the disjunction they give q, 7 do not|-|-|H|-|confirms the figure 8 in r14.1
L11|94|r16|step|a, b are bound by all-signs.|(x)(q -> A(x)) ~ (q -> (x)A(x))|-|-|H|-|the rule of p. 67 used twice
L12|94|r20.1|provable|(x)(y)A(x,y) -> (x)A(x,x) is the example of a valid formula.|as read|-|-|H|-|no countermodel up to 3; proof by L13, L14
L13|94|r21–r23|equivalence|After renaming x on the right the formula becomes (z)(Ex)(Ey)(not-A(x,y) v A(z,z)).|r20 ~ r23|-|-|H|-|proof by decided schemata
L14|94|r24|provable|The expansion for one thing is identically true, therefore the formula is valid.|not-A11 v A11; r23 on 1 and up to 3 things|-|-|H|-|one all-sign, so one thing decides
L15|95|r12.2–r14.1|provable|(x)(F -> A) -> ((x)F -> (x)A) is derivable.|as read, one-place letters|-|-|H|-|decided exactly
L16|95|r08–r10|equivalence|(x)(F(x) -> A(x)) -> (x)A(x) is deduktionsgleich with (x)F(x).|for every F on 1 to 4 things: r08 for all A iff (x)F(x)|-|-|H|-|derivations in L18, L19; the stronger relation überführbar would be false
L17|95|r06.1+|reading|A(c) does not occur in F.|r08 with F = not-A: valid, while (x)not-A(x) is not|r06.1+: (nothing) → $A(c)$ kommt nicht in $\mathfrak{A}$ vor!|shown 88|HC|required|first, asked: without the proviso the lemma r08–r10 fails, with it it holds (L15, L16, L18, L19); the two signs after the exclamation mark are not touched by the calculation
L18|95|r14–r15|step|Exchanging the antecedents, the wanted formula is got from (x)F(x).|(p->(q->r)) -> (q->(p->r)) and detachment|-|-|H|-|-
L19|95|r15–r18|step|Putting F(c) for A(c) in the formula gives (x)F(x).|substitution in r17, then detachment|-|-|H|-|uses the proviso: F itself stays unchanged
L20|95|r18.6|provable|(x)(F(x) -> F(x)) is derivable.|as read|-|-|H|-|-
L21|95|r21–r24|equivalence|(Ex)(u)(v)F is deduktionsgleich with r23–r24.|for every F: r23–r24 for all A iff r21|-|-|H|-|2 things all A, 3 and 4 things random; derivation in L22 and by substitution of F for A
L22|95|r19–r24|step|The same argument goes through for (Ex)(u)(v).|(x)(u)(v)(F->A) -> ((Ex)(u)(v)F -> (Ex)(u)(v)A)|-|-|H|-|one instance of each premise suffices
L23|95|r25|other|The formula variable A with three arguments must not occur in F(x,u,v).|r23–r24 with F = not-A against r21|-|-|H|-|the proviso is necessary; confirms nicht in r25.9
L24|95|r05.2–r05.5|reading|Every formula is reduced to one whose all-signs follow the existence sign (singular) in front.|number of existence signs in front of the result of p. 96 r03 is at most 1|r05.2: das → die; r05.4: stehende → stehenden; r05.5: Eins-Zeichen → Seinszeichen|shown 85|HC|required|first: the construction of p. 96 gives five; the calculation shows the method does not give one, not that no other method could
L25|96|r01–r03|other|The part under the brace is the F(x,u,v) of p. 95.|free variables of (Ey)(Ez)(w)B|-|-|H|-|-
L26|96|r03–r06|step|r03 is deduktionsgleich with r05–r06.|r21 and r23–r24 with the braced formula put for F|-|-|H|-|sign for sign an instance
L27|96|r05–r09|equivalence|The implication is transformed into r08 v r09.|r05–r06 ~ r08–r09|-|-|H|-|a proof, the schemata are decided
L28|96|r08–r10|equivalence|The disjunction is brought to the prefix (Ex)(Eu)(Ev)(Ey)(Ez)(w)(u1)(v1).|r08–r09 ~ r10|-|-|H|-|a proof; one (Ex) serves both members
L29|96|r10.1–r10.6|reading|The pieces of r10 are one formula.|the six tokens joined and parsed|-|-|H|allowed|first: change and standing tokens joined are the same formula
L30|96|r11–r17|equivalence|(Ex)(Ey)(u)(v)(Ez)(w)B is deduktionsgleich with r14, r17.|implication of the lemma ~ r14/r17 with the bracket set as in L31; 300 random B|-|-|H|-|the bracket of r17 is taken as A(x,y,u1,v1)
L31|96|r17.1|other|The second member of r17 is A with four arguments.|r17 parsed with the bracket as typed|r17.1: (A x,y,u_1,v_1) → A(x,y,u_1,v_1)|not shown 96|FP|-|slip of the pen: the bracket plainly stands before the letter
L32|96|r15–r17|other|The y was put into A(x,y,u,v) after a first version without it was struck out.|r14/r17 with three-place A against r12|-|-|H|-|the struck-out version is refuted on 2 things, his correction is necessary
L33|96|r18–r20|other|Step by step all all-signs can be brought behind the existence signs.|the step on every prefix of length 1 to 12|-|-|H|-|the number of all-blocks before an existence sign falls by one each time, which proves it for every length
L34|96–97|96 r21–97 r02|other|For satisfiability every formula can be replaced by one with all all-signs before the existence signs.|negations of 96 r03 and r10: prefixes, and satisfiable by some A iff the old one holds|-|-|H|-|confirms the order vor den Seinszeichen
L35|97|r04|other|The theorem of Löwenheim follows.|-|-|-|not checkable|-|needs infinite domains and p. 98
L36|97|r06–r07|step|Behind all-signs the conjunctive, behind existence signs the disjunctive normal form is to be used.|distribution of (x) over & and v, of (Ex) over v and &|-|-|H|-|the two adjectives exchanged would fail
L37|97|r08|equivalence|(x)(F(x) & G) goes into (x)F(x) & G.|as read|-|-|H|-|-
L38|97|r09|equivalence|(x)(F(x) & G(x)) goes into (x)F(x) & (x)G(x).|as read|-|-|H|-|-
L39|97|r08.3, r09.3|reading|The relation in r08, r09 is überführbar.|left ~ right provable|-|-|H|allowed|first: the relation of p. 71 holds; that the word is überführbar and not überführt is a matter of the ink, the calculation is not sensitive to it
L40|97|r10|step|In the end parts (x)(A(x) v not-B(x) v ...) remain.|(x) before a conjunctive form splits into such parts; such a part does not split|-|-|H|-|-
L41|97|r11.8|other|The corresponding part for the existence sign is (Ex)(not-A(x) & ...).|negation of r10 with three members|-|-|H|-|confirms the bar and the &
L42|97|r12–r13|other|The formulas for barbara and darii are already decomposed.|both formulas of p. 78: scope of each quantifier elementary; validity|-|-|H|-|both also decided valid
L43|97|r14–r16|other|Every member of the conjunction must be valid, and this is necessary and sufficient.|300 random conjunctions of disjunctions of elementary parts|-|-|H|-|confirms Konjunktions- in r14; for disjunctive members it is false
L44|97|r17.2|step|A Disjunktionsglied can be brought to the form r20 (first sense: a member of the disjunctive form).|(x)A & (y)B & (Ev)C & (Ev)not-C ~ (x)(y)(Ev)(A & B & C & not-C)|r17.2: Disjunktionsglied → Konjunktionsglied|not shown 88|FP|-|first formalisation; the word is meant differently or is a slip: see L45. What fails is the uniting of the existence signs, not every formula of the form r20
L45|97|r17–r20|step|The same, a Disjunktionsglied being a member of r14–r16, itself a disjunction.|two all-units, two existence units and a negated unit ~ (x)(y)(Ev)(...)|-|-|H|-|corrected formalisation of L44; the single (Ev) of r20 is right
L46|97|r20–r21|other|With this the problem is solved, by the criterion of p. 94.|300 random one-place (x)(y)(Ev)F: valid on 2 things iff valid|-|-|H|-|for one-place letters, see L47
L47|97|r05–r21|other|The method is stated without a restriction on the letters.|the same claim for a formula with a two-place letter|r05: (nothing) → a restriction to one-place letters|not shown 95|FP|-|omission of the writer, stated on p. 100; the program shows no countermodel up to 3, the infinite countermodel is by hand'''
S = {"H": H, "HC": HC, "FP": FP}; out = []
for l in L.split("\n"):
    c = l.split("|"); assert len(c) == 11, l
    r = res[c[0]][0]; out.append("\t".join(c[:6] + [r] + c[6:8] + [S.get(c[8], c[8])] + c[9:]))
open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ledger.tsv"), "w").write("\n".join(out) + "\n")
rs = [v[0] for v in res.values()]; print(len(out), {x: rs.count(x) for x in set(rs)}, {len(x.split("\t")) for x in out})
