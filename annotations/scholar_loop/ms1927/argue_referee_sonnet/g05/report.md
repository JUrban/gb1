# Referee report, item g05

**Verdict: stands, with a gap (certainty 70).** The core is right: the refusals of pages 63-65 become proofs once one assumes F (finitely admitted inferences preserve truth in staged models). F is still an assumption of a reader; the account says so.

## The statement
Parts (a) and (b) are the page's (p63 r28 to p64 r01, p64 r09-r12, p65 r05-r14), proved only under the added F. Part (c), p65 r15 on double negation, is set out as part of the claim and **never proved**. The reader's own K05 shows it false for the stipulated opposites, and F cannot help, since the step becomes an identity. So: in part.

## Steps
* **S9, the gap.** It does not follow from S8 for the stipulated opposites. It can be closed only as a remark on the general law with plain denial: if P is settled, not-not of ((Ex) not-P or (x)P) holds, the alternative is not inferable, so double negation fails on it (my J12). The reader does not give this.
* **S5.** The page draws the refusal from S3 ("in particular ... from this", p63 r28). The account of existence (S4) comes afterwards on p64, opened as a further question. Section 2 of answer.md reorders this and makes S4 the reason.
* **S8.** "May not presuppose" is not "cannot be inferred". S12-S14 supply the rest.
* **S13.** True only for intuitionistic rules of denial. The lecture's own laws (p75, every statement true or false) are not preserved.
* **S15.** Checked by hand: persistence, induction at both stages, no numeral counterexample. It holds.
* **S18, wrong.** "Refused only if 'there is' demands a known or bounded example" is false: one may refuse that the search ends at all, which is refusing Markov's principle, with no demand for a bound. "A search ends" is classical metareasoning. A side remark; the main proof does not use it.
* **Section 5, R145 (not in steps.tsv).** "If (Ex) not-P is excluded, every presented a has P" needs P settled. Without it only not-not-P(a) follows, and not-not of the alternative fails on an infinite chain where P(k) appears at stage k (J05). Adding "P settled" mends it.

Readings: the change to "noch nicht" at p63 r28.7 I could not decide from the ink; nothing depends on it.

Principles: compactness is needed only for S15 and is named. F is needed. Settled P is used silently in section 5.

## The reader's programs
All ten pass. Four test less than claimed:
* K04: "neither refutable" is run with P settled for one pair only, and finite frames force not-not for any P (J04), so it cannot show whether "settled" is needed.
* K06: no rule for "and" or "or", no excluded middle for findings, no page-76 rules as rules, yet S13 cites it.
* K08 and K09: true by construction; they cannot fail.

K10 also tests only end formulas, not the derivation of pages 78-79.

## My checks (checks/run_all.py, J01-J12, all pass)
Own Kripke code: the refusals, the exclusions, the page-76 quantifier rules, the "and"/"or" formulas, the failure of the p75 denial laws, double negation under both readings, the closure of S9, and the infinite-chain witnesses.

## The reader's verdict word and the statuses
"Sound with a supplement" is not right: F does not rescue (c). Better: (a) and (b) sound with a supplement, (c) fails as written for the stipulated opposites.

verdict.tsv column 5 is "-", but answer.md says "No status changes":
* R142 "stated, proof supplied": right, the proof resting on F.
* R143: right for the stipulations and "neither need hold". "They exclude each other" is not on the page and should be marked as a reader's.
* R144 "fails as written": right.
* **R145: "stated" is wrong.** The table's statement is only "no instance can be refuted", which the reader agrees is not on the page. It should be "supplied by a reader, proved" (for settled P). "Not inferable", in its title, is stated.
