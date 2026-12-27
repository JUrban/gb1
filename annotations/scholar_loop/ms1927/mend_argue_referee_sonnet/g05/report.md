# Referee report, item g05

**Verdict: stands, with a gap** (certainty 70). The main line (F, two-stage models, mirror model, numeral model) holds. The gaps are in side arguments.

## Statement
It is the page's in part. The refusal of the counterexample (p63 r28, p64 r01, p70 r15-r16) and of the two alternatives (p65 r10-r14) is the page's claim, proved relative to the added premise F. The page's double-negation sentence (p65 r15) is proved only for plain denial. The reader says so openly.

## Steps
* S1-S4, S6-S11: rows say what is claimed (rows of 61 opened; readings are machine readings; I viewed the p65 photograph for the formulas only).
* S5: the conclusion is on the page, but it follows the remark on the denied general judgement directly. The existential remarks (S4) come later, so the "hence" from S4 is the reader's arrangement.
* S8: both models checked independently (J02). S14 as worded needs the mirror model for the second alternative (J08); S8 supplies it.
* S9: correct with P settled (J04). There is a further reading: plain denial applied to the stipulated opposite. It fails for "there is" and holds for "all" (J05), so it agrees with the reader's plain-denial half.
* S13: a one-line induction. Standard soundness; the forms K06 omits have no countermodel (J06).
* S15: the model is right, induction included.
* S16: exclusion is not stated on the page for general judgements.
* **S18 (the gap):** the last clause (refusing (i) needs no demand for a bound) is not given by K09 or K15. In the K15 model, "the search ends" can only be rendered as the conclusion itself (J09). Striking the clause closes the gap; nothing else uses it.
* The step list has no step drawing claim (a) from S12 and S14; answer.md section 3(a) does, correctly.

## Outside the step list (answer.md)
* "F, or K08" (sections 4, 5): K08/S17 show that no method working from findings yields the alternative. To get "cannot be inferred" one also needs that a finite inference of an alternative is a method giving one member. This premise is not named. It can be added.
* Section 5: "the derivation on pages 78-79 is harmless up to the double-barred existential" needs P settled, because p79 r03 itself removes a double bar on the predicate (J07). The condition is omitted.
* "The lecture supports F (p61)": p61 r18 says intuitionism admits only what can be done finitely. Read literally, that is the other half. It supports F only as a definition of the standpoint.

## Programs
All 15 pass. Four test less than claimed:
* K06: no and/or rules, no reductio, not the basic quantifier rules.
* K08: cannot fail by construction.
* K10: tests end formulas, not the derivation.
* K15: the model cannot separate "search ends" from the conclusion.

K09 cannot fail either, but says what it does not test.

## Own checks (checks/run_all.py, J01-J09)
Own evaluator, every rooted order up to 3 stages, 2 things. No counterexample to the statement. A first version of J03 failed because it expected a finite model refuting the double-negated first alternative with P unsettled. There is none: that need for "P settled" shows only with infinitely many stages. The reader does not claim otherwise, and J03 was corrected.

## Reader's verdict and the table
"Sound with a supplement" is the right word. Column 5 of verdict.tsv proposes no status (hence "-"). answer.md says "no status changes", and I doubt that for two lines:
* R145: its statement column (no instance can be refuted) is by the reader's own account not on the page, so "stated" fits only the non-inferability half of the title. Splitting or rewording the line is needed.
* R143: "they exclude each other" is likewise not said on the page (S16 is supplied). The reader does not flag this.
