"""Writes ledger.tsv from the claims below and the results of run_all.py (run in the folder)."""
import os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__))
R = {}
for l in subprocess.run([sys.executable, "-I", "-B", H + "/run_all.py"], capture_output=True, text=True, timeout=55).stdout.splitlines():
    k, a, m = l.split("\t"); R[k] = (a, m)
HR, HC, OP, NC = "holds as read", "holds with a change the ink shows", "open", "not checkable"
FR = r"$(\overline{A}\lor B) \,\&\, (C\lor\overline{C})$"
D = [ # id, page, place, kind, assertion, claim as given, repair, ink, status, earlier, note
("L01","009","r01–r02","other","There is a method for finding out whether an expression has the value true.","the value of an expression without an assignment is defined; with 'immer': a conjunctive form is a tautology iff every member has a letter plain and negated","r02.4+: (nothing) → immer","shown 95",HC,"required","first (a word, not a formula): the truth value depends on the assignment, so only 'immer wahr' can be tested; the test itself is not written on the page"),
("L02","009","r04","other","With conjunction, disjunction and negation one can express every truth function.","closure of the variables under &, v, ~ = all functions, 1 to 3 variables","-","-",HR,"-","checked up to 3 variables; in general by the disjunctive form of p. 8"),
("L03","009","r05","equivalence","Disjunction by conjunction and negation.","A | B <-> ~(~A & ~B)","-","-",HR,"-","-"),
("L04","009","r06","equivalence","Conjunction by disjunction and negation.","A & B <-> ~(~A | ~B)","-","-",HR,"-","-"),
("L05","009","r07","equivalence","Disjunction by implication and negation.","A | B <-> (~A -> B)","-","-",HR,"-","-"),
("L06","009","r08","other","Each of the three pairs of signs suffices.","closure under {|,~}, {&,~}, {->,~} = all functions of 2 and 3 variables","-","-",HR,"-","checked up to 3 variables; in general from L02 to L05"),
("L07","009","r10.2–r10.4","equivalence","Negation by the stroke.","~A <-> A|A with X|Y := ~X v ~Y","-","-",HR,"-","r10.1 runs the definition and the left side of this equation together; separated as in the ink"),
("L08","009","r11.2–r11.4","equivalence","Conjunction by the stroke, the long stroke being the main one.","A & B <-> (A|B)|(A|B)","-","-",HR,"-","only 1 of the 5 bracketings holds; r11.1 contains the definition of the ring and the left side A & B"),
("L09","009","r12","equivalence","Disjunction by the stroke.","A v B <-> (A|A)|(B|B)","-","-",HR,"-","only 1 of the 5 bracketings holds"),
("L10","009","r13","equivalence","Implication by the stroke.","(A -> B) <-> A|(B|B)","-","-",HR,"-","the other bracketing fails, so the long first stroke matters"),
("L11","009","r14","count","The product of the three excluded middles can be expanded (into the fields of A, B, C).","distribution gives 8 different conjunctions, the fields; the whole is a tautology","-","-",HR,"-","the result of the expansion is not written on the page"),
("L12","009","r15–r17","other","Whether two expressions give the same truth function can be decided (by the distinguished forms).","sets of full members <-> truth functions is one to one, 1 to 3 variables, both forms","-","-",HR,"-","that the distinguished forms are the means is a reconstruction; checked up to 3 variables"),
("L13","010","r02–r05","equivalence","The two cycles of implications are the same truth function.","(A->B)&(B->C)&(C->A) <-> (B->A)&(C->B)&(A->C)","-","-",HR,"-","-"),
("L14","010","r06","equivalence","Contraposition.","(A -> B) <-> (~B -> ~A)","-","-",HR,"-","-"),
("L15","010","r07","provable","The formula is identically true.","taut(A & B -> A)","-","-",HR,"-","the word r07.4 is not decided by program; the formula being identically true supports the first reader's 'wahr' for 'war' (already recorded in first/)"),
("L16","010","r06–r08","step","r08 comes from r07 by contraposition (and De Morgan) and is identically true.","substitute A&B, A in r06; ~(A&B) <-> ~A v ~B; taut(r08)","-","-",HR,"-","the step holds, so an inferring word at r08.1 (first: also) is allowed; the calculation does not require it"),
("L17","010","r09","reading","A third identical formula stands in the row whose transcription has only the full stop.","taut(A -> A v B); from r08 with ~A, ~B for A, B and double negation","r09.0+: (nothing) → $A \\seq A \\lor B$","shown 97",HC,"allowed","first: the row as transcribed asserts nothing, hence nothing fails; the formula, plain in the ink, follows from r08"),
("L18","010","r10–r11","equivalence","The example is the first formula of the exercise and can be brought into the distinguished conjunctive form.","r11 <-> r03; six full members","-","-",HR,"-","the six members are not written on the page; r05 leads to the same six"),
("L19","010","r12","equivalence","The disjunction is the same truth function as the longer expression.","~A v B <-> (~A v B) & (C v ~C)","-","-",HR,"-","first version, sign for sign, is no formula: a closing bracket without an opening one; second version with the opening bracket supplied; the equivalence is not sensitive to the reading, the next step is: L20"),
("L20","010","r12.6–r13.3","reading","r13 is got from r12 by distribution.","distribute(r12.6) = members of r13","r12.6: "+FR+r" (opening bracket supplied) → $\overline{A}\lor B \lor (C \,\&\, \overline{C})$","shown 98",HC,"required","asked (both readers alike) and first: of the four choices of the two signs only this one is equivalent and distributes to r13; the text itself lacks the opening bracket"),
("L21","010","r12–r13","equivalence","The conjunction of the two longer disjunctions is still the same truth function as r12.1.","~A v B <-> (~A v B v C) & (~A v B v ~C)","-","-",HR,"-","first version let & bind more strongly than v, which gives a tautology and fails; the row leaves out the brackets round the disjunctions, as r12 does"),
("L22","010","r14–r15","other","The missing members of a distinguished form (disjunctive or conjunctive) form the negation of the expression.","for every set of full members, 1 to 3 variables: form(S) = not form(complement of S)","-","-",HR,"-","holds with empty disjunction false, empty conjunction true; proof for any number in proofs.md"),
("L23","010","r16","equivalence","The negated implication is the negation of the disjunction.","~(A -> B) <-> ~(~A v B)","-","-",HR,"-","-"),
("L24","010","r17","reading","The three complementary members form the negation.","r17.2 is a formula, equals the full members other than ~A v B, and equals ~(A -> B)",r"r17.2: $A\underbrace{\lor B)\,\&\, …}$ → $\underbrace{(A\lor B)\,\&\,(A \lor \overline{B})\,\&\,(\overline{A} \lor \overline{B})}$","shown 97",HC,"required","first: only the opening bracket is missing in the text; where the brace begins makes no difference to the calculation"),
("L25","010","r17–r18","step","The three members reduce to r18.","r17 <-> A & (~A v ~B); (A v B)&(A v ~B) <-> A","-","-",HR,"-","uses r17 with the bracket of L24"),
("L26","010","r18–r19","step","Distribution, then the false member is dropped.","distribute(r18) = first formula of r19; A & ~A contradictory; first <-> second formula","-","-",HR,"-","-"),
("L27","011","r02–r03","equivalence","r03 is the distinguished disjunctive form of the disjunction.","~A v B <-> r03; members different and full","-","-",HR,"-","-"),
("L28","011","r04","equivalence","The complementary expression is the one missing member.","full members minus r03 = {A & ~B}; <-> ~(~A v B)","-","-",HR,"-","agrees with the end of p. 10 (L26)"),
("L29","011","r08–r11","step","If the third sentence is true whenever S and T are, the implication has the value true, and conversely.","all assignments: (S and T true => third true) iff S & T -> third is true","-","-",HR,"-","material truth only"),
("L30","011","r08.4","reading","Letter of the consequent.","L29 with A and with U","-","-",HR,"allowed","asked (both readers) and first: U for A; both pass, only the letter must be the same in the three rows; the ink looks like U, not like the A of r14, but no claim requires it"),
("L31","011","r09.2","reading","Letter of the consequent in the implication.","L29 with A and with U","-","-",HR,"allowed","asked (both readers) and first: U for A, as L30"),
("L32","011","r11.2","reading","Letter of the consequent in the converse.","L29 with A and with U","-","-",HR,"allowed","asked (both readers) and first: U for A, as L30"),
("L33","011","r08.2","reading","The two premises are both supposed, as in r09.","'S, T' as S & T gives r09.2; as S v T it does not","-","-",HR,"allowed","first: 'S und T' for the comma; the comma is understood as 'and' and says the same"),
("L34","011","r14.1","reading","The relations given here are the ones used on p. 12.","letters of r14.1 = letters of the relations on p. 12, and the dots stand for omitted letters",r"r14.1, last line: $\frC$ → $\frK$","shown 95",HC,"required","first: a comparison of lists, not a logical calculation; with C no letter is left for the dots and K is used on p. 12 without being given; the ink has the letter of p. 12; the machine rows r15, r16 repeat lines 2 and 4 of this display, r16 with K"),
("L35","011","r17","other","Example of a dependence between sentences.","S1&S2&S3&~S4 -> S5 v S6 is neither identical nor contradictory","-","-",HR,"-","only a test that the example is a real relation"),
("L36","011","r11","other","The truth of the implication needs no real hypothetical dependence.","-","-","-",NC,"-","informal notion"),
("L37","012","r02–r08","step","If the first sentence follows, whatever the sentences, the implication is identically true.","for all systems of relations: S1 true under every choice of true and false sentences making the relations true => taut(conjunction -> A1)","-","-",HR,"-","2 sentences and 2 relations, 3 sentences and 1 relation; general proof in proofs.md"),
("L38","012","r03–r04, r07","step","r07 is the implication of r03 and r04 with variables for the sentences.","replace S_i by A_i in r03 r04, compare members and consequent with r07","-","-",HR,"-","the relation B is under the dots in r07"),
("L39","012","r09–r16","step","If the falsity of the first sentence were compatible with the relations, a combination of values would refute the identical formula.","combination with S1 false and relations true exists iff formula not a tautology; it makes the formula false","-","-",HR,"-","also shows that 'falsity' is required in r09/r10: with 'truth' the contradiction does not come; same range as L37"),
("L40","012","r13.3","reading","In the combination the second sentence has the value false as well.","every relation compatible with S1 false is compatible with S1 and S2 false","r13.3: falsch → (nothing)","shown 95",HC,"required","first: nothing prescribes the second value; the one word 'falsch' belongs to the line of S1 and hangs below the rule"),
("L41","012","r15.1–r15.3","reading","The list ends with the last sentence, its value left open.","is there one value the last sentence can always have? (2 sentences)","-","-",HR,"allowed","first: S_n, =, no dots; dots or a blank say the same, a fixed value would be wrong; the tokens r15.1 to r15.3 are one formula cut in three by the numbering"),
("L42","012","r17–r20","other","Every principle of inference about whole sentences is represented by an identical formula.","all premises and conclusions over 2 sentences: valid inference iff taut(premise -> conclusion)","-","-",HR,"-","several premises: take their conjunction"),
("L43","012","r21","other","Conversely every identical formula gives a principle of inference.","identical formulas in A, B with up to 3 connectives: implication => from antecedent to consequent; otherwise a principle without premises","-","-",HR,"-","sense of the sentence only; its construction is unclear (L44)"),
("L44","012","r15.5, r21.1, r21.9","reading","Words the first reader left open or doubted beside the formulas.","-","-","-",NC,"-","first: words only; no claim is sensitive to them"),
]
assert [d[0] for d in D] == sorted(R)
with open(os.path.dirname(H) + "/ledger.tsv", "w", encoding="utf8") as o:
    for i, pg, pl, ki, a, c, rep, ink, st, ea, no in D:
        res, msg = R[i]; res = {"n/c": "not checkable"}.get(res, res)
        assert (res == "FAIL") <= (st == HC) and res != "ERROR", (i, msg)
        row = [i, pg, pl, ki, a, c, res, rep, ink, st, ea, no]
        assert len(row) == 12 and not any("\t" in x or "\n" in x or not x for x in row); o.write("\t".join(row) + "\n")
n = [R[k][0] for k in R]
print(len(n), n.count("PASS"), n.count("FAIL"), n.count("n/c"))
