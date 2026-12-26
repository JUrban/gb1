"""Writes ledger.tsv; verdicts of the L-lines are taken from run_all.py, not typed."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import run_all as R
H, HC, NC = "holds as read", "holds with a change the ink shows", "not checkable"
D = "\\"
X = r"$(x)(y)({\it Pu}(x)\,\&\,{\it Pu}(y) \seq (Ez)({\it Inc}(x,z)\,\&\,{\it Inc}(y,z)))$"
Y = r"$(Ex)(y)A(x,y) \seq (y)(Ex)A(x,y)$"
# id, page, place, kind, assertion, given, repair, ink, status, earlier, note
rows = [
("L01","080","r06.1–r07.1","axiom","The associative law of addition, written with the three-place relation, is an axiom.",R.ASS,"-","-",H,"-","checked in arithmetic; the r written over a cancelled e is needed, with e the law is false"),
("L02","080","r08.1","axiom","The commutative law is an axiom of addition.",R.KOM,"-","-",H,"-","-"),
("L03","080","r09.1","axiom","The sum of any two things exists.",R.EX,"-","-",H,"-","-"),
("L04","080","r10.1–r12.1","equivalence","Transitivity of < is, by the definition of r04, the formula of r11/r12.","a<b & b<c -> a<c with a<c := ex x. al(a,x,c); compared with "+R.THM,"-","-",H,"-","-"),
("L05","080","r06–r12","provable","The transitivity of < follows from the axioms.",f"{R.ASS}; {R.EX} |= {R.THM}","-","-",H,"-","no countermodel up to 2 things; proved step by step in L06–L12. Associativity and existence are each needed. The axioms do not give irreflexivity (one thing, 0+0=0)"),
("L06","080","r13.1–r14.1","step","The formula is a case of the associative law by substitution.",R.R13+" from L01","-","-",H,"-","-"),
("L07","080","r15.1–r16.1","step","Third member in front, exportation.",R.R15+" from L06","-","-",H,"-","-"),
("L08","080","r17","step","The variable d is bound on both sides by (Ez).",f"({R.R18}) -> {R.R20} from L07","-","-",H,"-","the resulting formula is not written on the page; d occurs nowhere else"),
("L09","080","r18.1–r18.5","step","(Ez)alpha(r,s,z) is got from the existence axiom.",f"{R.R18} from {R.EX}","-","-",H,"-","-"),
("L10","080","r19–r20.1","step","Detachment gives the formula of r20.",R.R20+" from L08, L09","-","-",H,"-","-"),
("L11","081","r02–r03.1","step","By transformation (Ez) goes into the consequent.",R.R03+" from L10","-","-",H,"-","rule of p. 73"),
("L12","081","r04–r06.1","step","Two uses of the schema for the existence sign with exportation and importation give the theorem.",R.THM+" from L11","-","-",H,"-","the intermediate formulas are supplied; r and s are bound only where they no longer occur elsewhere"),
("L13","081","r07","other","The commutative law is not used.","axioms used in L06–L12; model x+y=x on two things","-","-",H,"-","-"),
("L14","081","r13.1","axiom","Only a point is incident, and only with a line.",R.G1,"-","-",H,"-","two finite planes as intended models"),
("L15","081","r14.1","axiom","Axiom of the joining line, as transcribed.",R.g2(q="Gr",v="x")+"   [last bracket supplied]",f"r14.1: as transcribed → {X}","shown 98",HC,"-","transcribed row; three signs differ: second predicate, bound letter, last bracket. None of these changes alone is enough"),
("L16","081","r14.1","reading","The axiom with Pu(y), (Ez) and the last bracket is the right reading.",R.g2(),"-","shown 98",H,"required","first and asked (both readers alike): the only one of 12 variants that is closed and true"),
("L17","081","r16.1–r17.1","axiom","Uniqueness of the joining line, as transcribed over two rows.","all x. all y. all z. all u. (~ x = y & Inc(x,z) & Inc(y,z) & Inc(x,u) & Inc(y,u) -> z = u","r17.1: … z = u → … z = u)","shown 97",HC,"-","transcribed row; only the closing bracket is missing"),
("L18","081","r17.1","reading","The closing bracket stands at the end of r17.",R.g3(),"-","shown 97",H,"required","first; also computed: the condition that x and y differ is needed"),
("L19","081","r12.2","reading","In the cancelled formula the relation is written Ink, not Inc.",R.g2(k="Gr(z) & ")+"   against "+R.g2(),"-","-",H,"allowed","first; a spelling, no claim depends on it. Second conjunct Inc(y,z) supplied. The cancelled Gr(z) is superfluous once r13 stands, which agrees with the cancelling"),
("L20","081","r20","provable","A formula and its negation are not both derivable.","delete(~F) = ~delete(F); images of axioms and rules identical","-","-",H,"-","six test formulas; the induction over derivations is by hand (proofs.md)"),
("L21","081","r21–r22","step","(x)A(x) and (x)(Ey)A(x,y) are replaced by A, variables with different numbers of places by different variables.","delete(all x. A(x)); delete(all x. ex y. A(x,y))","-","-",H,"-","-"),
("L22","082","r01","step","The axiom goes over into A -> A.","delete((all x. A(x)) -> A(a))","-","-",H,"-","-"),
("L23","082","r02.1–r03.1","step","Premiss and conclusion of the schema do not differ after the replacement.","delete(G -> B(a)) = delete(G -> all x. B(x))","-","-",H,"-","G for the German A; computed also for the dual schema"),
("L24","082","r02–r04","provable","Only identical formulas are obtained.","images of both axioms, both schemata, detachment, substitution","-","-",H,"-","rule by rule; induction by hand"),
("L25","082","r07.1, r09.1","table","The formula is one-valued identical.",R.F7,"-","-",H,"-","-"),
("L26","082","r07.1, r09.3–r09.5","table","The same formula is not two-valued identical.",R.F7,"-","-",H,"-","fails for either choice of a"),
("L27","082","r10.1, r11.2","table","The formula is two-valued identical.",R.F10,"-","-",H,"-","-"),
("L28","082","r10.1, r11.4–r11.6","table","The same formula is not three-valued identical.",R.F10,"-","-",H,"-","-"),
("L29","082","r14–r22","domain","Application to a finite domain turns formulas of the predicate calculus into formulas of the propositional calculus (conjunction, disjunction, any value for a free variable).","image over k things identical <-> formula true in the domain of k things","-","-",H,"-","seven test formulas, k = 1, 2"),
("L30","083","r07.2+","reading","An example is announced whose replacement is r08; the text has no formula after the colon.","unknown F with outer expansion "+R.F8,f"after r07.2: (nothing) → {Y}","shown 98",HC,"-","transcribed row; the formula was worked out from r08 by a search over 64 prefix forms"),
("L31","083","r07.2+","reading","The formula after the colon is the exchange of (Ex) and (y).",R.F,"-","shown 98",H,"required","first; its outer expansion is r08 sign for sign"),
("L32","083","r08.1–r09.1","step","Replacing the inner signs in r08 gives r09.",R.F9+" from "+R.F8,"-","-",H,"-","all indices agree"),
("L33","083","r09.1–r10","table","The formula of r09 is identical.",R.F9,"-","-",H,"-","-"),
("L34","083","r11.1","equivalence","Negated all-sign and existence of a negative case are equivalent.","~(all x. A(x)) <-> ex x. ~A(x)","-","-",H,"-","no countermodel up to 4; derivable (K-list of the lecture)"),
("L35","083","r12.1","step","The two-valued form of r11, identical.","~(A1 & A2) <-> ~A1 | ~A2","-","-",H,"-","-"),
("L36","083","r13.1","equivalence","A member without x may be drawn out of (x) over a disjunction.","(all x. (A | B(x))) <-> A | (all x. B(x))","-","-",H,"-","no countermodel up to 4; derived on p. 73"),
("L37","083","r14.1","step","The two-valued form of r13, identical.","(A | B1) & (A | B2) <-> A | (B1 & B2)","-","-",H,"-","-"),
("L38","083","r16.1–r17.1","step","The axiom goes over into the formula of r17 for a = 1, identical.","A1 & A2 -> A1","-","-",H,"-","-"),
("L39","083","r16.1–r18.1","step","The axiom goes over into the formula of r18 for a = 2, identical.","A1 & A2 -> A2","-","-",H,"-","-"),
("L40","083","r19.8–r20.3","step","If both premisses are two-valued identical, so is the conclusion.","G -> B1, G -> B2 |= G -> B1 & B2","-","-",H,"-","G for the German A; both premisses are needed"),
("L41","083","r04.2, r05.1","reading","The definition asks that every such replacement give an identical formula.","images of A(a) -> A(b) over 2 things","-","-",H,"allowed","first; the word for every is in the transcription already, the second word of the insertion does not alter the computation"),
("L42","083","r06.1","reading","The fourth variable of the list is B with index 1, not A with index 2.","A, B, A1, B1, B2 against A, B, A1, A2, B2","-","shown 96",H,"allowed","first; a list of examples, no claim needs it; seen in the ink, B with index 1. Not entered here because no calculation requires it"),
("L43","081","r20.4","reading","Between the formula and its negation stands the word for and, not a comma.","-","-","-",H,"allowed","first; a word, no calculation depends on it"),
("L44","082","r04.3–r04.9","other","The proof has no great bearing.","-","-","-",NC,"-","informal; L24 shows one reason: the map also passes a formula that fails for two things"),
("L45","082","r06","other","Division of the formulas into classes of equal deductive strength by k-valued identity.","-","-","-",NC,"-","heading without assertion; L25–L28 give formulas that separate k = 1, 2, 3"),
("L46","082","r12–r17","other","The axioms come from the propositional calculus by a passage to the limit, so finite application must lead back.","-","-","-",NC,"-","heuristic; the finite half is L29"),
]
with open(os.path.join(here, "..", "ledger.tsv"), "w") as f:
    for r in rows:
        i, pg, pl, kind, says, given, rep, ink, st, early, note = r
        if st == NC: v = NC
        else:
            ok, what = getattr(R, i)(); v = "PASS" if ok else "FAIL"
            note = (what if note == "-" else note + "; computed: " + what)
        assert (v == "FAIL") == (st == HC), i
        cols = [i, "page"+pg, pl, kind, says, given, v, rep, ink, st, early, note]
        assert len(cols) == 12 and not any("\t" in c or "\n" in c for c in cols), i
        f.write("\t".join(cols) + "\n")
