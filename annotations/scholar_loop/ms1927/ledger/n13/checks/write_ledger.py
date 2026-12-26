"""Writes ledger.tsv; the verdict column comes from run_all.py, not from this file."""
import os, sys, importlib.util
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(H)
sp=importlib.util.spec_from_file_location("ra",os.path.join(H,"run_all.py")); ra=importlib.util.module_from_spec(sp); sp.loader.exec_module(ra)
# id, page, place, kind, assertion, claim given, earlier, note
X=[
("L01","070","r05.1–r05.6","equivalence","That A(R) is false is the same as that its negation is right.","A false <-> ~A true, both values","-","Trivial; the bar is contradictory negation."),
("L02","070","r03–r07","equivalence","The formula of r07 puts the contradiction described in r03–r05 into signs.","~(ex i. ex r. ~~A(i,r)) <-> all i. all r. ~A(i,r), also with the quantifiers exchanged","-","No countermodel up to 3; proof: quantifier duality. The words name relation before domain, the formula domain first; no difference in truth, but R ranges over relations of the domain, so the formula's order is the proper one."),
("L03","070","r07–r09","step","The opposite of the formula of r07 can be recast as the formula of r09.","~(all i. all r. ~A(i,r)) <-> ex i. ex r. A(i,r)","-","No countermodel up to 3; exhaustive form in L04, steps in L05."),
("L04","070","r07–r09","domain","The same step for every condition A on actual domains with actual relations R.","for each of 2^18 sets A of the 18 pairs (Ind,R) with 1 or 2 things: not all not-A iff some A","-","Exhaustive for these domains."),
("L05","070","r07–r09","step","The recasting goes through in single steps: domain quantifier, relation quantifier, double negation.","chain of four formulas, each implying the next","-","The steps are not written out on the page (reconstruction)."),
("L06","070","r16.1–r16.3","provable","The transition from not-all to there-is-one-not (classically valid).","~(all x. P(x)) -> ex x. ~P(x), and the converse","-","No countermodel up to 4; a monadic formula with one predicate has a countermodel with at most 2 things if any, so this is a decision."),
("L07","070","r15–r16","step","The logical transition of r07–r09 is wholly of the kind of the transition of r16.","both quantifier steps of L05 are r16 with ~A(i,r), resp. (all r. ~A(i,r)), put for P, equal up to names of bound variables","-","Besides the two instances only the removal of a double negation is used."),
("L08","070","r16.5–r16.11","other","The transition of r16 is not recognised from the finite standpoint.","~(all x. P(x)) -> ex x. ~P(x) fails in a Kripke model; its converse holds on all models over the same frame","-","Intuitionistic logic stands in for the finite standpoint, which the page does not formalise; it shows that the step is not derivable without the excluded middle, not Bernays's own reason (p. 64)."),
("L09","070","r07–r09, r15–r17","other","The recasting of r07–r09 is a transfinite one like r16.","~(all i. all r. ~A(i,r)) -> ex i. ex r. A(i,r) fails in a Kripke model; the converse has no countermodel on that frame","-","Same proviso as L08."),
("L10","070","r12–r14","equivalence","Validity and satisfiability are two equivalent, dual forms of the decision problem.","A satisfiable iff ~A not valid, for 7 sentences with a binary R over domains up to 3","-","Samples; the general duality is L04. The equivalence is between A satisfiable and not-A not valid, not between validity and satisfiability of the same formula; the page leaves this unsaid."),
("L11","070","r10–r11","domain","The number axioms are to be satisfied by a certain domain and relation; with p. 69 r12: that domain must be infinite.","axioms 1)–4) of p. 5 for Seq: models among all relations on 1 to 4 things","-","None up to 4 (evidence; pigeonhole argument gives the general case). Rests on pp. 5 and 69, not on this page alone."),
("L12","070","r03.1–r03.7","domain","A(Seq) stands for all the axioms together.","without axiom 3) there is a finite model; with 1)–3) none up to 4","-","First version (leave out any one of 1, 2, 3) was wrong: induction as formalised needs axiom 2. So the demand for an infinite domain comes from the axioms jointly, already 1)–3)."),
("L13","070","r04.10","reading","R stands in the place of Seq and has two arguments.","number of argument places of R(x,y) = that of Seq(x,y) on p. 47","-","No earlier decision."),
("L14","070","r07.1–r07.2","reading","The formula of r07 with the further closing bracket as read.","bracket balance of (Ind)(R)~A(R))","-","One bracket too many."),
("L15","070","r07.2","reading","first: the further bracket is not on the paper.","bracket balance of (Ind)(R)~A(R)","required","first. Standing text fails (L14), proposal passes and the ink has no bracket."),
("L16","070","r07.1","reading","first: A in r07 has the bar.","of four placings of the bar on A in r07 and r09 only bar / no bar agrees with r05 and r08","required","first."),
("L17","070","r16.1","reading","first: the bar stands over the quantifier, P has none.","of eight placings of bars in r16 those giving a valid equivalence","required","first. Two of the eight pass: the page's, and the one from not-(x)not-P to (Ex)P; the ink has no bar on the first P and one on the second. Whether the bar covers the quantifier alone or all of (x)P(x) makes no difference to the sense."),
("L18","070","r05.4","reading","first: A in the second half of the statement has the bar.","falsch/richtig in r05 against the bars of r05 and r07","required","first. Also fixes the two words falsch and richtig."),
("L19","071","r19–r20","other","A proof is a formula sequence in which each formula arises from preceding ones by definite formal rules.","a finite test accepts a five-row derivation of p -> p and rejects it with one row missing","-","Example in a calculus of my choice (three schemes, detachment); the page gives none."),
("L20","072","r04–r06","other","It is to be shown that no two proof figures have end formulas of which one is the negation of the other.","733 end formulas obtained by detachment from instances of three axiom schemes: no pair F, ~F; with a false axiom added: pairs","-","Illustration for propositional logic only; there soundness gives the proof. For arithmetic the page states a task, not a result."),
("L21","072","r05–r06","equivalence","This form of consistency agrees with the later one of p. 81 (no proof of 0 not= 0).","F -> (~F -> ~N) tautology; N, ~N entail F (N for 0 = 0)","-","0 = 0 is needed as a second premiss, as p. 81 says."),
("L22","070","r12–r14","count","Two versions of the decision problem.","number of problems named in r14","-","-"),
("L23","073","r15–r17","count","Two things to consider, corresponding to the two points above.","numbered points on p. 71 and on p. 73","-","-"),
("L24","073","r18","other","The order chosen here is not the order of the two points above.","sequence axioms/inference on p. 71 against p. 73","-","Reversed, so the remark of r18 is right."),
("L25","070","r00.1","count","His own page numbers run on: 69, 70, 71, 72 on pages 70–73.","own number = page - 1, four times","-","71 and 72 stand on the photographs of pages 72 and 73 (in the area of r00) but are missing in the text."),
("L26","070","r09.1","reading","first: A in r09 has no bar.","r09 with and without bar against the opposite of r07","required","first."),
("L27","070","r16.3","reading","first: P in r16.3 has the bar.","r16.1 -> (Ex)P or (Ex)~P","required","first."),
]
N=[
("L28","070","r17","The transition is on a much higher level of abstraction.","informal; that the quantifiers range over relations and domains is seen, not computed"),
("L29","070","r08","The opposite of r07 is the consistency.","identifies unsatisfiability with contradiction; whether it agrees with the notion of p. 71 r02–r04 is a question of completeness, for the number axioms with induction not decidable by this checker"),
("L30","071","r08–r12","A finite proof of consistency is possible in principle if and only if two conditions hold.","informal"),
("L31","071","r13–r15","The axioms can be written down in the logical formula language.","informal as a general statement; for the number axioms carried out on pp. 46–47"),
("L32","071","r16–r18","Inference is reducible to a restricted, enumerable series of processes.","informal here; needs the calculus of pp. 74 ff. and 86"),
("L33","071","r07","Hilbert's Heidelberg lecture was in 1904.","historical; no calculation"),
("L34","072","r02–r03","The problem thereby becomes a finite one.","informal; L19 shows only that the single figure can be tested finitely"),
]
with open(os.path.join(R,"ledger.tsv"),"w",encoding="utf-8") as o:
    for i,pg,pl,k,a,c,e,n in X:
        ok,_=ra.CH[i](); rep=ink="-"; st="holds as read"
        if i=="L14": rep="r07.2: ) → nothing"; ink="shown 95"; st="holds with a change the ink shows"
        if i=="L15": rep="r07.2: ) → nothing"; ink="shown 95"; st="holds with a change the ink shows"
        row=[i,pg,pl,k,a,c,"PASS" if ok else "FAIL",rep,ink,st,e,n]; assert len(row)==12 and not any("\t" in x for x in row); o.write("\t".join(row)+"\n")
    for i,pg,pl,a,w in N: o.write("\t".join([i,pg,pl,"other",a,"-","not checkable","-","-","not checkable","-",w])+"\n")
