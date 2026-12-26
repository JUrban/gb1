"""Writes ledger.tsv; the verdict column is taken from run_all.py."""
import subprocess, sys
out = subprocess.run([sys.executable, "-I", "-B", "checks/run_all.py"], capture_output=True, text=True).stdout
V = {l.split("\t")[0]: l.split("\t")[1] for l in out.splitlines()}
H, S, P, N = "holds as read", "holds with a change the ink shows", "fails on the paper", "not checkable"
# number, page, place, kind, assertion, claim for the program, repair, ink, status, earlier, note
L = [
("L01","59","r02","step","from A(a) one may pass to (x)A(x)","rule: A(a) / all x. A(x)","-","-",H,"-","no countermodel up to 3"),
("L02","59","r02–r03","step","the passage is got by prefixing A v not-A, applying the schema and dropping the prefix again","A(a); T -> A(a); T -> all x. A(x); all x. A(x), with T = A | ~A","-","-",H,"-","prefixing and dropping are tautologies; the schema step has no countermodel up to 3"),
("L03","59","r06–r09","arithmetic","the sum of the 100 sums over n equals the double sum over m and n","multiset of terms phi(n,m), n <= k, m <= 100, on both sides","-","-",H,"-","checked for k = 1..5 with phi as an uninterpreted function"),
("L04","59","r12–r15","arithmetic","the double sum with one index twice is ambiguous: it can mean two different sums","sum (n+2m)^n against sum (n+2m)^m, n and m to N","-","-",H,"-","equal for N = 1, different for N = 2, 3, 4; the ranges are not on the page"),
("L05","59","r17–r21","equivalence","the doubly bound formula could stand for any of three (different) formulas","pairwise <-> of the three formulas refuted","-","-",H,"-","three pairs told apart on 2 elements; the literal reading, inner quantifier binding everything, is a fourth"),
("L06","60","r03.1","reading","a formula that is a quite different statement from r03.3, with the all-sign on the other subject","(x) before < with x and a in the two places, not equivalent to (x)(x < a)","r03.1: ¤ → $(x)(a < x)$","shown 97",S,"-","one candidate passes within this family. First version of the check let (x)(x < x) through by a wrong test for the letter a and gave FAIL; corrected once"),
("L07","60","r05.2","reading","an example of a combination of the all-sign and the existence sign","two different quantifiers before x < y or y < x","r05.2: ¤ → $(x)(Ey)(x < y)$","shown 97",S,"-","a family: four mixed combinations, pairwise different; the calculation does not choose, the ink does. As read it is true of the numbers (tested below 59)"),
("L08","60","r06.5","axiom","starting formula for the existence sign","A(a) -> ex x. A(x)","-","-",H,"-","no countermodel up to 3; the ink has the existence sign, so the all-sign named in the words of the row is the slip already on record"),
("L09","60","r08.1","reading","the result of the rule whose premise is r07","from B(a) -> U: which of (Ex)B(x) -> U, (x)B(x) -> U, U -> (Ex)B(x), U -> (x)B(x)","r08.1: ¤ → $(Ex)\\frB(x) \\seq \\frA$","shown 97",S,"-","one candidate: two are sound, and the use of the rule in r12 leaves the one with (Ex); page 63 lists the same schema"),
("L10","60","r09","other","necessary condition for the rule: a only in the place shown","rule sound with the condition; refuted with a in the succedent; refuted with a elsewhere in the antecedent","-","-",H,"-","both violations refuted on 2 elements"),
("L11","60","r10.2","provable","example formula: symmetry of equality","a = b -> b = a","-","-",H,"-","valid with = as identity; its derivation is not on the page"),
("L12","60","r12.4","step","misusing the rule on r10 gives this formula, which must not come out","(ex x. x = b) -> b = a has the form of the schema and is not valid","-","-",H,"-","PASS means: the shape is right and the formula is false on 2 elements, as the example wants"),
("L13","60","r13–r15","step","putting 1 for b and 0 for a in r12 gives r15.3","subst in (ex x. x = b) -> b = a compared with (ex x. x = 0) -> 0 = 1","r13.7: 1 → 0 and r14.1: 0 → 1","not shown 95",P,"-","slip of the pen: 1 stands before b and 0 before a, plainly. He meant 0 for b and 1 for a. The formula his words give, (Ex)(x = 1) -> 1 = 0, would serve the refutation as well"),
("L14","60","r17.1","axiom","an instance of the starting formula r06","c = 0 -> ex x. x = 0","-","-",H,"-","sign for sign the axiom with x = 0 for A(x)"),
("L15","60","r17–r18","step","r18.4 comes from r17 by substitution of 0","subst 0 for the free variable","-","-",H,"-","-"),
("L16","60","r19.2","step","from r18.4 and 0 = 0 follows the last formula of the column","0 = 0; 0 = 0 -> ex x. x = 0; conclusion ~(ex x. x = 0)","r19.2: $\\overline{(Ex)(x = 0)}$ → $(Ex)(x = 0)$","shown 97",S,"-","T row, so entered as a doubt: the bar is the stroke of inference under 0 = 0"),
("L17","60","r18.1–r18.3","step","with r15 one would get 0 = 1, which is absurd","detachment: ex x. x = 0; r15; 0 = 1","-","-",H,"-","needs r19 without the bar (L16)"),
("L18","60","r17.1","reading","the free variable at the beginning of r17","c = 0 and a = 0 as instances of A(a)","r17.1: $c = 0$ → $a = 0$","shown 85",H,"-","both pass, so no doubt is entered. The ink is a blot: a large 0 overwritten, with the closed bowl and the foot of an a; I see no c"),
("L19","61","r03–r06","step","the two premises give the two implications with a","from the two general implications, both instances","-","-",H,"-","-"),
("L20","61","r08","step","chain inference","P -> Q, Q -> R give P -> R","-","-",H,"-","-"),
("L21","61","r09.3","step","general conclusion","A(a) -> C(a) / all x. (A(x) -> C(x))","-","-",H,"-","no countermodel up to 3"),
("L22","61","r13.1","step","from the first formula, r10","all x. (A(x) -> B(x)) gives A(a) -> B(a)","-","-",H,"-","-"),
("L23","61","r13.2","step","C(a) added on both sides","P -> Q gives P & R -> Q & R","-","-",H,"-","-"),
("L24","61","r14","axiom","instance of the starting formula for the existence sign","B(a) & C(a) -> ex x. (B(x) & C(x))","-","-",H,"-","-"),
("L25","61","r15.4","step","the chain inference gives this","r13.2 and r14 chained","-","-",H,"-","-"),
("L26","61","r16.1","other","r16 is a well-formed formula","brackets counted","r16.1: \\mathfrak{C} x)) → \\mathfrak{C}(x))","not shown 85",P,"-","slip of the pen: no opening bracket between C and x; the letter runs straight into the x"),
("L27","61","r16.1","step","schema for the existence sign applied to r15","r15 / (ex x. (A(x) & C(x))) -> ex x. (B(x) & C(x))","-","-",H,"-","computed with the bracket of L26 supplied; no countermodel up to 3"),
("L28","61","r10–r17","step","detachment gives the conclusion of the second inference","r11, r16 / r17; and r10, r11 / r17","-","-",H,"-","r11 has a corrected letter in the ink; with C, as read, the inference holds, with B it is refuted on 2 elements"),
("L29","61","r20","provable","the first inference as a provable formula","all(A->B) & all(B->C) -> all(A->C)","-","-",H,"-","no countermodel up to 3; monadic with 3 predicates, so 8 elements would decide"),
("L30","61","r21","provable","the second inference as a provable formula","all(A->B) & ex(A&C) -> ex(B&C)","-","-",H,"-","as L29"),
("L31","62","r02","axiom","instance of (x)A(x) -> A(a)","all x. all y. A(x,y) -> all y. A(a,y)","-","-",H,"-","no countermodel up to 3"),
("L32","62","r03","axiom","instance of the same formula in y","all y. A(a,y) -> A(a,b)","-","-",H,"-","-"),
("L33","62","r05","step","chain of r02 and r03","P -> Q, Q -> R give P -> R","-","-",H,"-","-"),
("L34","62","r06","step","schema on a","H -> A(a,b) / H -> all x. A(x,b), H the antecedent of r05","-","-",H,"-","-"),
("L35","62","r07","step","a put for b","substitution, sign for sign","-","-",H,"-","-"),
("L36","62","r08","step","x renamed y","renaming with collision test","-","-",H,"-","-"),
("L37","62","r09","step","schema on a","H -> all y. A(y,a) / H -> all x. all y. A(y,x)","-","-",H,"-","-"),
("L38","62","r10","step","renaming x to z, y to x, z to y leads from r09 to r12","three renamings in the succedent, each with collision test","-","-",H,"-","the way round by z is needed: x to y at once collides. Only the succedent is meant; the antecedent stays"),
("L39","62","r12","provable","interchange of two all-signs","all x. all y. A(x,y) -> all y. all x. A(x,y)","-","-",H,"-","no countermodel up to 3; the derivation L31–L38 proves it"),
("L40","62","r15–r19","step","the schema for the all-sign holds with another free and another bound variable","U -> B(c); U -> B(a); U -> all x. B(x); U -> all y. B(y)","-","-",H,"-","needs c not in U nor elsewhere in B"),
("L41","62","r15.9","reading","the formula inside which x is renamed y","candidates whose renaming gives r17 or its succedent","r15.9: ¤ → $(x)\\frB(x)$","shown 95",S,"-","two candidates pass: the succedent alone or the whole implication; the ink has the succedent alone"),
("L42","62","r20","step","the same for the schema of the existence sign","B(c) -> U; B(a) -> U; (ex x. B(x)) -> U; (ex y. B(y)) -> U","-","-",H,"-","-"),
("L43","59","r22–r27","other","A(x) is no formula; a symbol for the predicate alone would allow no substitution of composite predicates","-","-","-",N,"-","remark on notation"),
]
with open("ledger.tsv", "w") as f:
    for n, pg, pl, k, a, c, r, i, s, e, note in L:
        row = [n, pg, pl, k, a, c, V.get(n, "not checkable"), r, i, s, e, note]
        assert len(row) == 12 and not any("\t" in x for x in row)
        f.write("\t".join(row) + "\n")
v = [V.get(x[0], "not checkable") for x in L]
print(len(L), {x: v.count(x) for x in set(v)})
