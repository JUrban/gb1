"""Writes ledger.tsv; the verdict of each line is taken from checks/run_all.py."""
import os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H)
out = subprocess.run([sys.executable, "-I", "-B", H + "/run_all.py"], capture_output=True, text=True, check=True).stdout
res = {l.split("\t")[0]: l.split("\t")[1:] for l in out.splitlines()}
OK, INK, PAP, OP, NC = "holds as read", "holds with a change the ink shows", "fails on the paper", "open", "not checkable"
T = """L01|030|r01-r02|table|The three values 0, 1/2, 1 do for the independence proof of p. 29.|imp=max(b-a,0), and=max, or=min, iff=abs(a-b) on {0,1/2,1}: closed, I-IV except I 2 always 0, I 2 not, detachment keeps 0|OK|-|-|-|The operations are those of p. 29 with max(B-A,0); with the second B in the transcribed p. 29 the table would fail. Axioms as on p. 22 (I 4 and IV 3 in the correct form).
L02|030|r03-r05|other|No finite valuation characterises I-IV.|for 2 and 3 values: every table with one distinguished value in which I-IV and detachment hold also makes G (disjunction of all Ai~Aj, n+1 letters) distinguished; G is refuted in a finite order for n=1,2,3|OK|-|-|-|No counterexample for 2 and 3 values; the claim for every n is proved by hand in proofs.md, not by program. For n=3 the axioms were tested in the order on a sample of values. The page gives no proof.
L03|030|r04.8-r04.12|other|The same for I-III.|as L02, with (Ai->Aj)&(Aj->Ai) in place of Ai~Aj|OK|-|-|-|No counterexample for 2 and 3 values; general proof as for L02.
L04|030|r08-r10|equivalence|F ~ N is identical, N a conjunctive normal form of F.|taut(F <-> N) for every non-identical truth function of up to 3 letters|OK|-|-|-|Full normal form.
L05|030|r11.1-r11.7|provable|F ~ N is derivable without F.|every identical formula is derivable from I-V|NC|-|-|-|Completeness of I-V, claimed on p. 24. The program confirms only that all axioms of I-V are identical.
L06|030|r12.1-r12.2|equivalence|F -> N likewise.|taut(F -> N), same formulas as L04|OK|-|-|-|Derivability rests on L05.
L07|030|r12.3-r13.5|step|With F added N is derivable, and each conjunct.|f; f<->n&m; IV 1; detachment twice; II 1, II 2; detachment|OK|-|-|-|Checked line by line by instance_of and mp, for the conjuncts of N.
L08|030|r13.3-r14.6|step|The conjuncts meant are those of F, and among them is one without opposite members.|for non-identical F: some member of F, F taken as a conjunction as it stands, is a disjunction of letters and negated letters without an opposite pair|PAP|r13.6: $\\frF$ -> $\\frN$|not shown 95|-|first: kept F and called it a slip. Counterexample F = A->B. The ink has the plain F of r12, not the arched N: slip of the pen, he meant N (L09).
L09|030|r13.3-r14.6|step|Repair of L08: among the conjuncts of N is one without opposite members.|as L08 with N, full normal forms up to 3 letters and all normal forms of up to 3 clauses in A, B|PAP|-|-|-|Verdict for the repaired reading; the page has F. The reason (else N and F identical, so F derivable) is not written.
L10|030|r14.7-r15.1|other|A v -B v C v E is an example of a conjunct without opposite members.|members of the formula contain no pair X, ~X; not a tautology|OK|-|-|-|-
L11|030|r16.4-r17.2|step|-A for B, A for C and E gives A v --A v A v A.|subst(r15.1, {B: ~A, C: A, E: A}) equals r17.2 sign for sign|OK|-|-|-|Confirms the formulas of r15, r16 and r17.
L12|030|r17.3-r17.7|step|From it A results.|formal derivation of A from r17.2|OK|-|-|-|Uses A->A (from I 1, I 2), V 3, III 3.
L13|030|r17.8-r18.3|step|From A every formula by substitution.|instance_of(X, A)|OK|-|-|-|-
L14|030|r14-r17|step|The example is general: the same substitution reduces any such conjunct to A.|clause without opposite members, A for the unnegated and ~A for the negated letters, equivalent to A|OK|-|-|-|General form of the example; the page has only the example.
L15|031|r05-r07|step|Kettenschluss a->b, b->c / a->c.|computed conclusion equals r07|OK|-|-|-|A rule by definition; its soundness was computed.
L16|031|r13-r16|other|Different axiom systems only if there is a cycle (necessary).|closed relation on up to 4 elements with more than one independent axiom system contains a cycle of two or more elements|OK|-|-|-|No counterexample up to 4 elements. First formalisation (axiom system = any generating set) was wrong: it makes a->b, b->c, a->c a counterexample; corrected once to independent systems, a word the page lacks.
L17|031|r13-r16|other|A cycle is sufficient for different axiom systems.|closed relation on up to 4 elements with a cycle of two or more elements has more than one independent axiom system|PAP|none by one sign|not shown 95|-|Counterexample: a<->b alone, only system {a->b, b->a}. Row 15 is clear and gives no lower bound for n. Under the first formalisation of L16 this half would hold and the other fail, so the equivalence fails either way. The lecture account says the same.
L18|031|r13-r16|other|Corrected theorem: more than one independent axiom system iff there is a cycle of three or more elements, or a two-cycle connected with a further element.|criterion against uniqueness for all closed relations on up to 4 elements|OK|-|-|-|Not on the page; the sharp form found by enumeration (no counterexample up to 4). A bound n>=3 alone would make the condition sufficient but not necessary.
L19|031|r19.4|axiom|ab->a and abc->b are self-evident.|consequent is in the antecedent|OK|-|-|-|-
L20|031|r21-r22|step|Unmittelbarer Schluss from ab->c to the sentence of r22.|antecedent has exactly one element more, same consequent; follows|OK|-|-|-|Valid as read, but see L21.
L21|031|r22.1|reading|The conclusion is a real inference from ab->c, not a trivial sentence.|conclusion does not hold without the premise|INK|r22.1: $a\\,b\\,c \\seq c$ -> $a\\,b\\,d \\seq c$|shown 98|required|first: doubt abd->c. As transcribed the conclusion is trivial and the premise idle; with d it is the figure of 32 r22. Third letter: closed bowl with a tall straight stem, last letter an open c.
L22|031|r24-r29|step|Syllogism with three minors and the major rstu->v.|syll(minors, major) equals r29|OK|-|-|-|Letter by letter; r on the left comes from ref->t.
L23|032|r01|other|u is the accessory element of the example.|antecedent of the major minus consequents of the minors|OK|-|-|-|-
L24|032|r02-r03|count|b occurs twice and is listed once.|letters of the minors' antecedents and u counted; b counted in 31 r29|OK|-|-|-|-
L25|032|r05|other|The figure generalises the Kettenschluss.|syll with one minor and a one-element major equals the Kettenschluss|OK|-|-|-|-
L26|032|r07-r10|step|ab->r, ref->t / abef->t.|syll equals r10|OK|-|-|-|-
L27|032|r10-r15|step|abef->t, bcd->s, ab->r, rstu->v / abcdefu->v.|syll equals r15, r10 being the first minor|OK|-|-|-|r10 must be counted among the premises: it is conclusion above and premise below.
L28|032|r06|other|The new conclusion is sharper.|r15 has a proper part of the antecedent of 31 r29; old follows from new, not conversely|OK|-|-|-|-
L29|032|r16|other|On the left r no longer stands.|r in the antecedent of 31 r29, not of 32 r15|OK|-|-|-|-
L30|032|r22|step|ab->c / abd->c is an immediate inference.|one element added, conclusion not trivial|OK|-|-|-|Supports L21.
L31|032|r23-r27|step|abd->a, abd->b, ab->c / abd->c.|minors trivial; syll equals r27 and the conclusion of r22|OK|-|-|-|-
L32|032|r19-r21|other|Immediate inferences can be eliminated if trivial sentences are admitted.|for all A < B on 5 elements: minors B->x (x in A), major A->c give B->c|OK|-|-|-|Exhaustive for 5 elements; the pattern is general.
L33|032|r28.1|other|The example under this heading increases the accessory elements.|number of accessory elements in 33 r07-r13 greater than in 33 r02-r06|OP|r28.1: vermehrung -> vermeidung|unclear 80|-|Doubt already on record, not repeated. The example goes from two accessory elements to none, so the word must mean avoiding. Same outline as 33 r14; no cutting of the word in the folder.
L34|033|r02-r06|step|The syllogism of the first figure with the rows as typed.|syll(cd->v; pquv->w) equals r06|INK|r02.2: untranscribed -> $a\\,b \\seq u$|shown 99|-|Without the formula of r02 u remains and a, b are missing. Repair in L35.
L35|033|r02.2|reading|The formula left out in r02 is ab->u.|syll(ab->u, cd->v; pquv->w) equals r06; search over other first minors|INK|-|shown 99|required|first: doubt ab->u. The only fitting minor among those tried; verdict for the repaired reading. Ink: a, b, arrow, u.
L36|033|r07-r13|step|The same conclusion without accessory elements.|syll equals r13 and r06, accessory elements none|OK|-|-|-|Machine-read rows r07-r13 confirmed.
L37|033|r09-r10|axiom|The added minors pq->p, pq->q are trivial.|consequent is in the antecedent|OK|-|-|-|-
L38|033|r02-r13|other|The removal of accessory elements is general.|every syllogism over 4 elements with accessory C: minors C->c added, same conclusion|OK|-|-|-|Page has only the example.
L39|033|r14.1|other|The example under this heading increases the trivial major premises.|trivial major in 33 r20-r25 but not in r15-r19|OP|r14.1: vermehrung -> vermeidung|unclear 80|-|Doubt already on record, not repeated. The example goes from a trivial major to a non-trivial one.
L40|033|r15-r19|step|ab->r, bc->s, rs->r / abc->r, the major trivial.|syll equals r19; major trivial|OK|-|-|-|Machine-read rows confirmed.
L41|033|r20-r25|step|abc->r is got from abc->a, abc->b, ab->r.|syll equals r25, r20 and r19; minors trivial, major not|OK|-|-|-|Machine-read rows confirmed.
L42|033|r27.9|reading|The sentence that is trivial too and need not be derived is the conclusion of the figure above.|r27.9 equals r25|INK|r27.9: $a\\,b\\, \\seq r$ -> $a\\,b\\,c \\seq r$|shown 99|required|first: doubt abc->r. As transcribed the sentence repeats its own condition and speaks of a premise, not of what is derived. Ink: a plain c between b and the arrow.
L43|033|r27-r28|step|If ab->r is trivial, abc->r is trivial.|r in A implies r in B for A < B|OK|-|-|-|With the reading of L42.
L44|033|r14-r28|other|The removal of trivial majors is general.|every syllogism over 4 elements with trivial major: conclusion trivial, or got from a minor with trivial minors|OK|-|-|-|Page has only the example.
L45|032|r19-33 r28|other|The three eliminations together lose no non-trivial sentence.|for all 512 systems on 3 elements: closure under syllogisms without accessory elements and with non-trivial major equals all non-trivial consequences|OK|-|-|-|Reconstructed general statement, not on the page.
L46|033|r29-r30|other|A normal form with one antecedent for all minors exists, and there the syllogism is a Kettenschluss.|six figures of pp. 31-33 with every minor enlarged to the antecedent of the conclusion|OK|-|-|-|Checked for the examples; the last word of r30 is not decided by this, only its sense."""
S = {"OK": OK, "INK": INK, "PAP": PAP, "OP": OP, "NC": NC}
rows = []
for l in T.splitlines():
    f = l.replace("\\\\", "\\").split("|"); assert len(f) == 11, l
    i, p, pl, k, what, given, st, rep, ink, dec, note = f
    v, comp = res[i][0], res[i][1]
    rows.append([i, p, pl, k, what, given, v, rep, ink, S[st], dec, (note + " " if note != "-" else "") + f"[computed: {comp}]"])
assert [r[0] for r in rows] == sorted(res)
assert all(len(r) == 12 and not any("\t" in x for x in r) for r in rows)
open(R + "/ledger.tsv", "w", encoding="utf8").write("".join("\t".join(r) + "\n" for r in rows))
from collections import Counter
print(Counter(r[6] for r in rows), Counter(r[9] for r in rows))
