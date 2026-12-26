"""writes ledger.tsv from the claims below and the results of run_all.py (so the verdicts cannot differ)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_all as R
res = {f.__name__: f() for f in R.C}
H, S, X, O, N = "holds as read", "holds with a change the ink shows", "fails on the paper", "open", "not checkable"
bar = "the long stroke is the inference line between premise and conclusion, not a negation bar; "
D = [
("L01",51,"r02.1, r02.2","equivalence","The two major premises are two ways of writing one sentence","(all M are P) <-> -(M & ~P)","-","-",H,"-",""),
("L02",51,"r03.2+","reading","The inference from r02 to r04 has a second premise, which the row leaves untyped","-(M & ~P) => +(S & P), without and with +(S & M)","after r03.2 nothing → $+(S \\& M)$ bzw $+(S \\& M)$","shown 96",S,"required","first: right; without the premise the inference is false (nothing need exist)"),
("L03",51,"r02.1, r03, r04.1","step","From 'all M are P' and +(S & M) follows the conclusion in r04, left","M -> P, +(S & M) => not +(S & P)","$\\overline{+(S \\& P)}$ → $+(S \\& P)$","shown 98",S,"-",bar+"the first reader said so too but let the typed bar stand; the other passing change (minus under a bar) is only the same sentence twice negated"),
("L04",51,"r02.2, r03, r04.2","step","The same inference with the major premise as a negative existence sentence","-(M & ~P), +(S & M) => not +(S & P)","$\\overline{+(S \\& P)}$ → $+(S \\& P)$","shown 98",S,"-",bar+"as L03"),
("L05",51,"r02.2, r05.1","step","The intermediate sentence follows from the major premise by the figure of r10, r12","-(M & ~P) => -(M & S & ~P) by -A / -(A & B)","-","-",H,"-","needs the repaired figure of L10"),
("L06",51,"r05.1, r03, r04","step","The intermediate sentence and the minor premise give the conclusion by two of the figures (steps not written out)","-(M&S&~P), +(S&M) => +(S&M&P) => +(S&P)","-","-",H,"-","reconstruction; order of conjuncts and double negation used silently; repaired forms of r03, r04, r11, r14"),
("L07",51,"r06","equivalence","(struck out) the two cases together are M & S","(M&S&~P) v (M&S&P) <-> M&S","-","-",H,"-","struck on the paper, though true"),
("L08",51,"r08.1, r09.1, r11.4","axiom","First simplest inference: from -(A & B) and +(A) the sentence below the stroke","-(A&B), +A => not +(A & ~B)","$\\overline{+(A \\& \\overline{B})}$ → $+(A \\& \\overline{B})$","shown 98",S,"-",bar+"the short bar over B stays; token r11.4 runs to r11.6"),
("L09",51,"r08.2, r11.1, r13.1","axiom","Second simplest inference: from -(A & B) and -(A & ~B) the sentence below the stroke","-(A&B), -(A&~B) => not -A","$\\overline{-(A)}$ → $-(A)$","shown 98",S,"-",bar+"full stop and closing bracket of the parenthesis follow"),
("L10",51,"r10.1, r12.1","axiom","Third simplest inference: from -A the sentence below the stroke","-A => not -(A&B)","$\\overline{-(A \\& B)}$ → $-(A \\& B)$","shown 98",S,"-",bar+"token r12.1 runs to r12.3"),
("L11",51,"r12.4, r14.1","axiom","Fourth simplest inference: from +(A & B) the sentence below the stroke","+(A&B) => not +A","$\\overline{+ A}$ → $+ A$","shown 97",S,"-",bar+"the A is thickened"),
("L12",51,"r26.1","arithmetic","The algebraic identity","(x+y)(x-2) = x^2 - y^2","$(x + y)(x - 2) = x^2 - y^2$ → $(x + y)(x - y) = x^2 - y^2$","shown 98",S,"-","of x, y, z, 0, 1, 2, 3 in this place only y makes it an identity"),
("L13",51,"r26.1","reading","The first reader's x - y is right","both forms over all integer pairs -4..4","-","shown 98",H,"required","first: the proposal passes, the standing reading fails (L12)"),
("L14",51,"r27.1","arithmetic","The identity for functions","(f(a)+g(a))(f(a)-g(a)) = f(a)^2 - g(a)^2","-","-",H,"-","the exponent at f means the square of the value; read as repeated application the identity is false"),
("L15",51,"r26.1, r27.1","step","The identity for functions comes from the algebraic one by putting functions for the variables","x := f(a), y := g(a) in r26","-","-",H,"-","carried out in the repaired r26; from x - 2 the row does not arise, a second reason for L12"),
("L16",51,"r27.1","reading","The argument letter is u and not a","renaming a to u at six places","-","-",H,"allowed","first: the ink does look like u (no closed bowl), 80; no calculation is sensitive to it, so no entry in changes.tsv"),
("L17",52,"r01","count","The values of the variables can be taken as functions of 0 arguments","number of truth functions of 0 arguments over 1, 2, 3 things = number of truth values","-","-",H,"-",""),
("L18",52,"r02.1","reading","The three signs form the series of formula variables with 0, 1, 2 arguments","each member is a prime formula","$A, A(a), A(a,b,$ → $A, A(a), A(a,b)$","shown 88",S,"required","first: a question of form only; the last sign stands at the height of the letters, the commas hang below the line"),
("L19",52,"r06.2","reading","The predicate symbol stands with its two empty places","number of places of < on pp. 51-53","-","-",H,"allowed","first: the ink plainly has the brackets and the comma, 96; nothing on the pages fails without them, so no entry in changes.tsv"),
("L20",52,"r16.1","provable","An identical formula","A v ~A","-","-",H,"-",""),
("L21",52,"r16.1, r18.1","step","The formula of r18 comes from r16 by substitution","A := A(a)","-","-",H,"-",""),
("L22",52,"r16.1, r19.1","step","The formula of r19 comes from r16 by substitution","A := A(a,b)","-","-",H,"-",""),
("L23",53,"r01.2","provable","The formula substituted into is an identical one (contraposition)","(A->B) -> (~B -> ~A(a))","$(A \\seq B) \\seq (\\overline{B} \\seq \\overline{A(a)})$ → $(A \\seq B) \\seq (\\overline{B} \\seq \\overline{A})$","shown 98",S,"-","A and A(a) are different variables (p. 52 r03); logic.py cannot hold both, first version replaced by a truth table over the different prime formulas"),
("L24",53,"r03.1","provable","The result of the substitution is an identical formula","(A(a)->B(a)) -> (~B(a) -> ~A)","$(A(a) \\seq B(a)) \\seq (\\overline{B(a)} \\seq \\overline{A})$ → $(A(a) \\seq B(a)) \\seq (\\overline{B(a)} \\seq \\overline{A(a)})$","shown 98",S,"-","formalisation as in L23"),
("L25",53,"r01.2, r03.1","step","r03 comes from r01 by substitution","A := A(a), B := B(a) at every place","both rows as in L23 and L24","shown 98",S,"-","the (a) of the transcription belongs one row lower"),
("L26",53,"r01.2","reading","The first reader's formula without (a) is right","standing reading and proposal","-","shown 98",H,"required","first: the proposal is axiom V 1 of p. 22 sign for sign"),
("L27",53,"r03.1","reading","The first reader's formula with (a) at the end is right","standing reading and proposal","-","shown 98",H,"required","first"),
("L28",53,"r08, r10, r11.1","step","Putting a for c in r08 gives r11","c := a at both places","-","-",H,"-","no other identification of two variables gives r11"),
("L29",53,"r06, r08, r11","other","Substitution also yields identification of variables, and what arises follows from the general formula","all six v := w in r08; all a,b,c r08 -> all a,b r11","-","-",H,"-","second part: no countermodel up to 3 things"),
("L30",53,"r18, r20","step","To I 1) corresponds the adding of an antecedent","B => A->B from A->(B->A)","-","-",H,"-",""),
("L31",53,"r20.11","step","To I 3) corresponds the interchange of antecedents","A->(B->C) => B->(A->C)","-","-",H,"-",""),
("L32",53,"r21.3","step","To I 2) corresponds the dropping of a doubled antecedent","A->(A->B) => A->B","-","-",H,"-",""),
("L33",53,"r21.2","step","To I 4) corresponds the chain inference","A->B, B->C => A->C from (B->C)->((A->B)->(A->C))","-","-",H,"-","with the form whole.md gives in the machine-read row of p. 22"),
("L34",53,"r20, r21.2","step","The chain inference comes from I 4) as p. 22 is typed","(B->C)->((A->C)->(B->C))","p. 22, I 4): $((A \\seq C) \\seq (B \\seq C))$ → $((A \\seq B) \\seq (A \\seq C))$","unclear 0",O,"-","page 22 is not in this folder, its ink not seen; two letters differ; the machine reading of the same page has the right form"),
("L35",53,"r23","equivalence","The laws of calculation for conjunction and disjunction","associative, commutative, distributive laws","-","-",H,"-","the page only names them; the formulas are those of p. 6"),
("L36",53,"r23.7","step","The laws serve as rules of replacement","(A~B) -> (F(A) ~ F(B)) for each connective","-","-",H,"-","true under either reading of the word; the first reader's word doubt is not decided by calculation"),
("L37",53,"r24","step","Importation and exportation","A->(B->C) => A&B->C and back","-","-",H,"-",""),
("L38",53,"r25","step","Schemata for conjunction and disjunction","A->B, A->C => A->B&C; B->A, C->A => BvC->A","-","-",H,"-","p. 22, III 3) and II 3) with the bracket (A -> B & C) at the end"),
("L39",53,"r25.7, r26","step","The schemata hold for more than two members too","3, 4, 5 members","-","-",H,"-","general by induction"),
("L40",54,"r00.5","step","A double negation may be left out","~~A => A","-","-",H,"-",""),
("L41",54,"r00.8, r01","equivalence","Rule of replacement for negation with conjunction and disjunction","~(A&B) ~ ~A v ~B; ~(AvB) ~ ~A & ~B","-","-",H,"-","formulas supplied, the page names only the rule"),
("L42",54,"r03","count","Contraposition has four forms","bar patterns of A->B, each with its contrapositive","-","-",H,"-","the first reader's open word (forms or formulas) makes no difference"),
("L43",54,"r04","step","An equivalence splits into two implications and is put together from them","A~B => A->B, B->A; and back","-","-",H,"-",""),
("L44",54,"r04.7","step","The putting together comes from IV 3) as p. 22 is typed","(A->B)->((B->A)->(A~C))","p. 22, IV 3): $(A \\sim C)$ → $(A \\sim B)$","unclear 0",O,"-","page 22 is not in this folder, its ink not seen; the typed form is no identical formula"),
("L45",54,"r05","step","Equivalence is symmetric and transitive","A~B => B~A; A~B, B~C => A~C","-","-",H,"-",""),
("L46",54,"r06.3, r06.5","equivalence","The first formula may be replaced by the second","A <-> B, ~A <-> ~B","-","-",H,"-",""),
("L47",54,"r07.1, r07.3","equivalence","The first formula may be replaced by the second","A <-> ~B, ~A <-> B","-","-",H,"-",""),
("L48",54,"r08.1, r08.3","equivalence","The first formula may be replaced by the second","~(A <-> B), A <-> ~B","-","-",H,"-",""),
("L49",54,"r09, r10","provable","To each of the rules corresponds an identical formula","the formulas of p. 22 and of rules 1) to 7)","-","-",H,"-","p. 22 in the forms of L33 and L43; formulas mostly supplied"),
("L50",54,"r11, r12","step","From the identical formula the rule is obtained as a derived rule","P1, P2, P1->(P2->Q) => Q by detachment","-","-",H,"-","all rules of L30-L45 are derived in this way in checks/hilbert.py"),
("L51",54,"r15, r16, r18, r20","other","For the theory of betweenness existence sentences and formula variables are left out","p. 55 as read has no quantifier and no formula variable","-","-",H,"-","p. 55 from whole.md; four rows there are unread, so not complete"),
("L52",51,"r07.2+","reading","The heading of the four figures calls them the simplest inferences","-","-","-",N,"-","first: a word; no calculation depends on it"),
("L53",51,"r07.1","reading","(struck out) + M","-","-","-",N,"-","first: an abandoned beginning, asserts nothing"),
("L54",51,"r18, r19","other","Without naming the subject relations between several things cannot be expressed","-","-","-",N,"-","informal: a claim about all possible notations of the kind"),
("L55",51,"r28","other","Mathematics has a notation for variable values and one for variable functions","-","-","-",N,"-","first: a word doubt (r28.4, r28.8); convention, not calculable"),
("L56",52,"r03, r04","other","A is another variable than A( ), and A( ) than A( , )","-","-","-",N,"-","first: a word doubt; L23 shows only that the two must be kept apart"),
("L57",54,"r17","other","Leaving out the formula variables gives a domain that suffices for various theories","-","-","-",N,"-","informal"),
]
assert len({d[0] for d in D}) == len(D) and set(res) <= {d[0] for d in D}
with open(os.path.join(R.R, "ledger.tsv"), "w", encoding="utf8") as o:
    for i, pg, pl, k, says, cl, rep, ink, st, ea, note in D:
        v = ("PASS" if res[i][0] else "FAIL") if i in res else "not checkable"
        assert (v == "PASS") == (st == H) and (v == "not checkable") == (st == N), i
        row = [i, str(pg), pl, k, says, cl, v, rep, ink, st, ea, note or "-"]
        assert len(row) == 12 and not any("\t" in c for c in row); o.write("\t".join(row) + "\n")
vs = [("PASS" if res[d[0]][0] else "FAIL") if d[0] in res else "n" for d in D]
print(len(D), vs.count("PASS"), vs.count("FAIL"), vs.count("n"))
