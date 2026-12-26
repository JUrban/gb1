"""Writes ledger.tsv (results are taken from the claims themselves)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_all as r
X = [l.split("|") for l in r"""
01|74|r03–r04|provable|The chain formula with R, S, T and parameters a, b, c is a law, got from the principle of the preceding page.|instance_of(chain formula, ((A→B)∧(B→C))→(A→C)); tautology|A proof, not only evidence: instance of a tautology.
02|74|r01–r04|domain|The relation formula holds for every fixed system of parameter values.|valid_upto(chain formula, 2), a, b, c arbitrary|No countermodel up to 2; L01 proves it in general.
03|74|r08–r09|step|From an inference principle one reaches the inference itself by separating the premisses.|derivation: R→S, S→T, L01, A→(B→A∧B), three detachments, end R→T|Uses the schema of ms 76 (page 112) and the formula page 076 r04.1.
04|75|r06–r08|table|Truth conditions of ∧, ∨ and the bar in words.|10 entries compared with the usual tables|The rows are definitions; what is checked is that the wording (which value is the exception) gives the connective that stands in the formula.
05|75|r09–r10|table|A→B, having the value of ¬A∨B, is false only for A true, B false.|value(¬A∨B), 4 entries; also formula 074 r15.5|The defining formula is the same on 074 r15.
06|75|r11.6|table|A⇄B has the value of (A→B)∧(B→A).|4 entries: true iff the values agree|Agrees with the use in replaceability, r17–r18.
07|75|r19|equivalence|¬(A∧B) is replaceable by ¬A∨¬B.|equiv|-
08|75|r20.1–r20.4|equivalence|¬(A∨B) is replaceable by ¬A∧¬B.|equiv|-
09|75|r21.1–r21.4|equivalence|¬(A→B) is replaceable by A∧¬B.|equiv|A control in the script shows that the bar on the other letter fails.
10|75|r20.6–r20.8|equivalence|A∧A by A.|equiv|-
11|75|r20.9–r20.11|equivalence|A∨A by A.|equiv|-
12|75|r21.6–r23.1|equivalence|Commutative and associative calculation holds.|equiv for ∧ and ∨, two laws each|The laws are named in words, the formulas are supplied.
13|75|r15.2–r15.5|equivalence|First distributive law.|equiv(A∨(B∧C), (A∨B)∧(A∨C))|-
14|75|r16.1–r16.4|equivalence|Second distributive law.|equiv(A∧(B∨C), (A∧B)∨(A∧C))|-
15|75|r22–r23.5|equivalence|Every combination of statements is replaceable by a conjunctive normal form.|nf(f) built by the laws of the page and double negation; equiv(f, nf(f)) for more than 4000 formulas in A, B, C|Evidence for the general statement; the recursion in nf is the proof by induction. Needs double negation, see L50.
16|75|r24|other|From the conjunctive form one can read off directly whether the formula is valid.|valid iff each member contains a letter with and without bar; all forms with up to 3 members in 2 letters, all pairs of members in 3 letters|The criterion is not written on the page; it is supplied. Exhaustive in the family, otherwise evidence.
17|75|r25|other|The disjunctive form serves to determine satisfiability.|satisfiable iff some member contains no letter with and without bar; same family|Criterion supplied, as L16.
18|76|r00.6–r01.2|step|From two opposed statements any statement can be derived.|A, ¬A, A→(¬A→B), two detachments|Formula from ms 76 (page 112).
19|76|r02.1|axiom|A∧B→A.|taut|-
20|76|r03.1|axiom|A∧B→B.|taut|-
21|76|r04.1|axiom|A→(B→A∧B).|taut|-
22|76|r01.3|axiom|A→A∨B.|taut|-
23|76|r03.2|axiom|B→A∨B.|taut|-
24|76|r04.2|axiom|(A→C)→((B→C)→(A∨B→C)).|taut|-
25|76|r07.1|provable|Exercise: A→¬¬A is to be proved.|proof term from the four arrow formulas and (A→B)→((A→¬B)→¬A); a second one from A→(¬A→B) and (¬A→A)→A|The page gives no proof. Neither ¬¬A→A nor the formulas for ∧, ∨ are needed. The small sign after the formula stays unread; nothing depends on it.
26|76|r08.1|provable|Exercise: (A→B)→(¬B→¬A) is to be proved.|proof terms as in L25, one for each pair of negation formulas|As L25; confirms for the exercises that either pair will do.
27|76|r05, r07.1|step|Exercise: verify A→¬¬A by normal form.|nf = ¬A∨A, letter with and without bar|-
28|76|r05, r08.1|step|Exercise: verify (A→B)→(¬B→¬A) by normal form.|every member of nf has a letter with and without bar|-
29|76|r07.2–r09|other|A is replaceable by B if and only if A→B and B→A are both logical formulas.|all 256 pairs of truth functions of two variables|Exhaustive for two variables; for more it follows from the table of ⇄ (L06).
30|76|r10.3–r11.4|step|From U→V and U→W follows U→V∧W.|follows; proof term from the arrow formulas and A→(B→A∧B)|First run stopped on my name for the German letters (the reading routine calls them fU, fV, fW); names corrected, claim unchanged.
31|76|r19.2|axiom|(a)Aa→Ab.|valid_upto 4|No countermodel up to 4.
32|76|r22|equivalence|The bound variable may be renamed.|derivation of (a)Aa→(c)Ac and back by axiom and rule; same for (Ea); valid_upto 4|So renaming is derivable, provided the new letter is not caught by another operator.
33|76|r23–r26|step|From A→B(a), a not free in A, to A→(a)B(a).|valid_upto 4 of (a)(A→B(a))→(A→(a)B(a)); countermodel when a is free in A|No countermodel up to 4; the condition of r25 is necessary, the negation word there is required.
34|76|r27.3|axiom|Dually Ab→(Ea)Aa.|valid_upto 4; equivalent to (a)¬Aa→¬Ab|No countermodel up to 4.
35|76|r28–077 r02.1|step|From B(a)→A, a not free in A, to (Ea)B(a)→A.|valid_upto 4; countermodel when a is free in A|No countermodel up to 4; the condition is necessary.
36|77|r01–r03|other|These demands determine (a) and (Ea) uniquely.|derivation with a second pair of operators under the same axioms and rules, both directions; count of all operators on 1, 2, 3 things: exactly one of each kind|The page gives no proof; the derivation is one, given that the rules may be applied to formulas with the other operator (r07).
37|77|r05|step|The formulas may contain further free variables as parameters.|L33 and L35 with a third variable c, valid_upto 2|No countermodel up to 2.
38|77|r07|step|A and B may contain operators with their scopes.|L33 and L35 with (x)A(x,c), (Ey)B(a,y), valid_upto 2|One example, no countermodel up to 2. Substitution of a letter bound inside is excluded by renaming (076 r22).
39|77|r09–r10|step|Aa→(¬A∨A→A(a)) may be set down.|instance_of A→(B→A)|-
40|77|r12|step|Detachment from r09 and r10.|mp, sign for sign|-
41|77|r13|step|Rule for (a) applied to r12.|rule with test that a is not in ¬A∨A|-
42|77|r14–r15|step|With ¬A∨A the schema gives (a)Aa.|tautology; mp|A derived rule from a provable A(a), not the formula A(a)→(a)Aa: that has a countermodel on 2 things (computed in the same check).
43|77|r16|other|Any formulas may be put for the statement variables.|the six formulas of 076 with (x)P(x,c), Q(c), (Ey)P(c,y); valid_upto 2|Substitution in a tautology always gives a law; the program shows one case.
44|77|r17–r18|step|B→(C→A(a)) gives B∧C→Aa.|follows; proof term with A∧B→A, A∧B→B|First run failed through a fault in my proof builder (bracket abstraction), mended; claim unchanged.
45|77|r19|step|Rule for (a) applied to r18.|rule with test of the variable; countermodel when a is free in B|Holds if a is free in neither B nor C. The page does not repeat this condition (it stands on 076 r25).
46|77|r20|step|Back to B→(C→(a)Aa).|follows; proof term with A→(B→A∧B)|-
47|77|r23, r25|step|(a)Aa→Ab and Ab→Bb.|axiom instance; b put for the free a in r21|-
48|77|r24.1|step|Chain inference: (a)Aa→Bb.|follows; proof term from (B→C)→((A→B)→(A→C))|-
49|77|r24.2|step|Rule for (a), on b: (a)Aa→(b)Bb.|rule with test that b is not free on the left; valid_upto 4 of the whole|No countermodel up to 4.
50|75|r15–r23|other|Supplementary: do the replacement laws written on the page suffice for the normal form of every combination?|two values 0, 1 with a bar that is always 0: all laws hold, ¬¬A = A does not|PASS means the independence is shown: double negation is used silently. Not a fault of the page, whose replaceability is defined by values.
""".strip().splitlines()]
out = []
for n, pg, pl, kind, says, given, note in X:
    f = r.N01 if n == "50" else getattr(r, "L" + n)
    res = "PASS" if f() else "FAIL"; assert res == "PASS"
    out.append(["L" + n, "%03d" % int(pg), pl, kind, says, given, res, "-", "-", "holds as read", "-", note])
for n, pg, pl, says, note in (("51", "074", "r07–r09", "With all valid combinations and a method of detaching premisses all elementary inferences are obtained.", "Informal: 'elementary inference' is not defined apart from this. One case is L03."),
                              ("52", "074", "r10", "The question of the valid combinations is completely solved.", "Statement about the state of research; the method behind it is checked in L15 and L16.")):
    out.append(["L" + n, pg, pl, "other", says, "-", "not checkable", "-", "-", "not checkable", "-", note])
assert all(len(o) == 12 and not any("\t" in c or not c for c in o) for o in out)
open(os.path.join(r.ROOT, "ledger.tsv"), "w", encoding="utf-8").write("\n".join("\t".join(o) for o in out) + "\n")
print(len(out))
