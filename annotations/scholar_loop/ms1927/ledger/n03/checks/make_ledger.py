"""writes ledger.tsv from the rows below; the result column comes from the claims themselves"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import claims
NC = "not checkable"
# id, page, place, kind, assertion, claim given to the program, earlier decision, ink, note
T = [
("L01","026","r03–r05","provable","Once a unit is fixed, every magnitude determines a normal set.","{(m,n): m*a<n*b} has a pair, lacks a pair, has no greatest pair, is closed downwards","-","-","evidence on test magnitudes; the greater pair is given by a formula, so the third property is constructive"),
("L02","026","r07","provable","The assignment of a normal set to each magnitude is precise (different magnitudes, different sets, as page 12 says).","b<c -> some pair lies in N(c) and not in N(b)","-","-","evidence on test magnitudes; the separating pair lies half way between"),
("L03","026","r04–r05","provable","There can be no normal sets other than those determined by a magnitude.","-","-","-","needs an infinite domain and axiom 6** of page 12; see L04; the open word r04.6 does not touch the content"),
("L04","026","r04–r05","other","Reconstructed: the statement of L03 does not follow without the cut axiom 6**.","{(m,n): m^2<2n^2} is normal, and no ratio p/q determines it","-","-","not said on the page; shows where 6** enters. The general case p/q follows from r'=(3r+4)/(2r+3), which lies between r and the root"),
("L05","026","r08.1","equivalence","The condition assigned to a magnitude is the one used on page 12.","m*a<n*b <-> m*(a/n)<b","-","-","-"),
("L06","026","r08.1","reading","The formula is read with m at the unit and n at the magnitude.","as read against three rivals with letters or sign exchanged","allowed","shown 98","first: keep. The rivals tried fail, so the calculation supports the reading; the cancelled start before it is not such a complete rival"),
("L07","026","r09.6","reading","The pairs are written in the order (m,n).","{(m,n)} against {(n,m)}: closed downwards?","allowed","shown 98","first: keep. The rival order fails"),
("L08","026","r09–r10","provable","Every normal set can be represented by such a condition.","-","-","-","same statement as L03, same reason"),
("L09","026","r12–r13","equivalence","A normal set amounts to a division of all pairs into smaller and greater.","every pair in the set < every pair outside it","-","-","one direction, on test magnitudes; the other needs the convention that the lower class has no greatest pair (page 12)"),
("L10","026","r22","equivalence","Instead of the normal set one can take a dyadic fraction, a set of numbers or a division.","normal set -> digits -> set of places -> digits -> normal set, for numbers <=1","-","-","holds with the restrictions of page 25 (numbers <=1, infinite sets), which page 26 does not repeat"),
("L11","026","r18–r21","count","The figure shows divisions of a finite row of points.","rows {1,3}|{2,4}, {1,2,3}|{4}, {1,2}|{3,4}: three different divisions of four points","-","shown 90","the ink of r19_a shows the first line of the figure with open and filled points alternating: it is itself a division, and not a cut; the first reader took it for the undivided row. This fits page 27 r01 (two arbitrary subsets)"),
("L12","026","r20.1","reading","At this place stands no formula but a line of the figure.","3+1=4, 2+2=4, four in the first line","allowed","shown 95","first: change to nothing. The count fits a drawing"),
("L13","027","r02–r03","other","Postulate: the subsets of the set of numbers can be treated as a system of mathematical things.","-","-","-","a postulate about an infinite totality"),
("L14","027","r05","other","Every subset of the number series is characterised by a mathematical condition.","-","-","-","informal; if a condition is a finite expression, the statement contradicts Cantor's diagonal argument (pages 33–41). He gives it as an attempt, not as his thesis"),
("L15","027","r06","equivalence","The subset can be replaced by the dyadic fraction.","subsets of {1..n} <-> 0-1 sequences of length n, n<=10","-","-","true for sequences; as numbers a finite set and an infinite one can coincide, so page 25 leaves finite sets out"),
("L16","027","r07–r09","table","The law of a dyadic fraction is that of a function whose values are 0 or 1.","digits by the recursion of page 16 for numbers <=1","-","-","at place 0 only for numbers <=1; in r22 a_0 may be any integer (page 18)"),
("L17","027","r10","other","Each such law is a finite mathematical object.","-","-","-","informal"),
("L18","027","r19.11","reading","The set of dyadic fractions is called M.","-","allowed","shown 97","first: keep. No claim depends on the letter; it agrees with page 18"),
("L19","027","r12–r13","provable","The upper bound is obtained by forming the union.","(m,n) in the union of N(x), x in M <-> m/n < sup M","-","-","evidence on finite sets and one infinite set whose bound is outside it"),
("L20","027","r16","equivalence","For dyadic fractions there is a procedure resulting from the union.","digits by the rule = expansion of the number whose normal set is the union","-","-","24 places"),
("L21","027","r21–r23","provable","The place n+1 of the upper bound is 1 if some fraction satisfying B agrees with it up to n and has 1 there.","b_{n+1}=1 <-> ex a in M: a_0=b_0,...,a_n=b_n, a_{n+1}=1; b compared with sup M","-","-","read as if and only if, value 0 otherwise and b_0 the greatest a_0 (both page 18); 24 to 40 places"),
("L22","027","r21–r23","equivalence","The rule is that of page 18.","~(all a. (B(a) & E(a) -> ~O(a))) <-> (ex a. (B(a) & E(a) & O(a)))","-","-","no countermodel up to 3; it is a law of monadic logic. Uses that digits are 0 or 1"),
("L23","027","r21–r23","other","Reconstructed: the rule respects the convention that period 0 is excluded.","members without period 0 -> bound without period 0","-","-","first reader (page 27, argument, last paragraph) left this doubtful; the convention for the members is enough. Proof in proofs.md"),
("L24","027","r21.5","reading","The place asked for has the index n+1.","rule with b_{n+1} against b_n, b_{n+2}","allowed","shown 96","first: keep. The rivals fail; the test is that of L25, question and answer having the same letter"),
("L25","027","r21.8","reading","The place determined has the index n+1.","rule with b_{n+1} against b_n, b_{n+2}","allowed","shown 96","first: keep. The rivals fail"),
("L26","027","r22.7","reading","Agreement is required at place 0.","rule with and without a_0=b_0","allowed","shown 95","first: keep. Without it the rule fails when members have different integral parts"),
("L27","027","r22.9","reading","Agreement is required from 1 up to n.","rule with agreement up to n, up to n-1, only at 0 and 1","allowed","shown 95","first: keep. The rivals fail"),
("L28","027","r23.6","reading","The new place of the member is 1.","rule with a_{n+1}=1 against a_n=1, a_{n+1}=0","allowed","shown 94","first: keep. The rivals fail"),
("L29","027","r20.7, r22.2","reading","The condition that defines the set is called B, and the members in the rule are bound by it.","rule with members of M against rule with other fractions added","allowed","shown 97","first: keep. The restriction is needed; the letter itself is only confirmed by its return in r22"),
("L30","028","r02–r07","other","The existence of a law with certain properties may not be a constituent of the law of a dyadic fraction.","-","-","-","a requirement on definitions; L31 and L32 compute what stands behind it"),
("L31","028","r01","step","The rule for the bound contains the condition that a law of a certain kind exists.","same B, range of 'there is' = fractions with denominator <=3, 10, 30, 59","-","-","the result changes with the range, so the existential statement cannot be dropped as idle"),
("L32","028","r01–r07","other","Reconstructed: a bound formed over a range of laws need not have a law in that range.","range = periodic fractions; the bound of {x: 2x^2<1} is not periodic","-","-","example for the step the first reader calls a gap; the irrationality of the bound is proved by the usual parity argument, the program is evidence"),
("L33","028","page 32 r22–r23","other","A dyadic fraction can be determined by different laws.","bound of {x: 3x<1} = 1 at the even places, 0 at the odd","-","-","200 places"),
("L34","028","page 32 r24, r26","other","Where one definition is rejected there may be an admissible one.","bound of {x: 2x^2<1} = digits by integer square root","-","-","100 places; the second rule asks only a bounded question at each place"),
("L35","028","page 33 r01–r03","other","There is no general procedure for replacing the inadmissible definition by an admissible one.","-","-","-","a statement about all definitions; no finite search decides it"),
("L36","029","r02–r03","count","The last numeral assigned is the number of the things, and it does not depend on the order.","all orders of up to 7 things; no two numbers for a set up to 5","-","-","cancelled rows; up to 7, not a proof"),
("L37","029","r10–r14","provable","The relation of agreement in a feature has the two properties named.","R(x,y) := f(x)=f(y) -> R(x,x) and (R(x,z) & R(y,z) -> R(x,y))","-","-","cancelled rows; every feature on up to 5 things; the proof is immediate from equality"),
("L38","029","r14","reading","In the first member of the second property the corrected letter is z.","with z against with y (the letter below the correction)","allowed","shown 90","first: argument S5. Text agrees; with y the property would be a tautology and symmetry would be lost"),
("L39","029","r13–r14","equivalence","Reconstructed: the two properties together say that R is an equivalence relation.","reflexive and comparative <-> reflexive, symmetric, transitive","-","-","first reader's reconstruction, confirmed on all relations on up to 4 things; short proof in proofs.md"),
("L40","029","r16–r17","domain","Only things to which the feature applies may be put for the variables.","f partial: R(x,x) for a thing without the feature","-","-","the proviso is needed; formalised with R false where the feature is missing"),
("L41","029","r17.6","reading","The relation is called R.","-","allowed","shown 97","first: keep. The same letter as in r11 to r14; no claim depends on it"),
("L42","029","r17.13","reading","The variables are x, y, z.","letters occurring in the two properties","allowed","shown 97","first: keep"),
("L43","029","r19.1","reading","The letter R above the cancelled line belongs to that line.","-","allowed","shown 80","first: change to nothing. Nothing is computed with it"),
("L44","029","r19–r23","provable","Reconstructed: conversely a relation with both properties comes from a feature.","f(x) := class of x; (R(x,y) <-> f(x)=f(y)) <-> both properties","-","-","the page breaks off before the converse is stated; all relations on up to 4 things. For an arbitrary relation it fails"),
]
out = []; cnt = {}
for i, pg, pl, kind, say, given, dec, ink, note in T:
    fn = getattr(claims, i, None)
    res = NC if fn is None else ("PASS" if fn()[0] else "FAIL")
    st = {"PASS": "holds as read", NC: NC, "FAIL": "open"}[res]
    row = [i, pg, pl, kind, say, given, res, "-", ink, st, dec, note]
    assert len(row) == 12 and not any("\t" in c or not c for c in row)
    out.append("\t".join(row)); cnt[res] = cnt.get(res, 0) + 1
assert [r[:3] for r in out] == [f"L{k:02d}" for k in range(1, len(out) + 1)]
open(os.path.join(H, "..", "ledger.tsv"), "w").write("\n".join(out) + "\n")
print(len(out), cnt)
