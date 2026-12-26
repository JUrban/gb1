# Referee report: the letters a and x are not special (66 r15–r25, 62 r13–r20; R154)

**Verdict: stands.** Certainty 92.

## The statement
It is the page's. 66 r09–r10 announces the removal of the special role of a and x; r15–r21 state the hypothesis (b only at the argument place; y not in 𝔅(b)); 62 r17 gives 𝔄→(y)𝔅(y); 62 r18–r20 add other letters and the being-sign. The calculus and rules are the page's. The r15 wording is the ledger reader's doubtful reading (88); I did not re-read the shorthand. For the being-sign the hypothesis has to be read for 𝔅(b)→𝔄; `answer.md` writes it only for 𝔄→𝔅(b).

## The steps
Proof steps 1–6, both lemmas, the being-sign and the other-letter cases follow. No case is missing. Points tested:
* **Step 6.** Lemma 2 is used for y→x. It applies to (z)𝔅′(z), which no longer contains x. The result is 𝔅[x→y][y→x] = 𝔅, since y was not in 𝔅.
* **Step 2.** "New" c must also differ from b. It does automatically when b occurs; if the argument place is empty, c := b would bring a back into 𝔄 (J07). This is wording, not a gap.
* **Lemma 1.** Getting G(e) from the formula G(a₀) needs the lemma for single places of a letter, not only F[s→t]. The same induction gives it (J05 samples it).
* **Renaming rule.** The citation 59 r04–r05 is only a heading; the rule's text there is not transcribed. The conditions used are supported by 59 r17–r21, 62 r10 and 62 r15. The proof only renames to fresh or absent letters, so any version of the rule serves.

## The first reader's programs
All 12 checks pass when run. Two test less than claimed:
* **K03** is not "every B(b) … complete within stated bounds". An inner quantifier is always existential (never (x)(z)), and the only connectives are "or" and "not" (J08). My J03 covers the omitted shapes, and they go through.
* **K12** says the rules of page 63 stay in force when every (y)F is read as false. It checks only that this reading commutes with the two schemata and one letter substitution, not the axioms. The claim is nevertheless true: the axioms stay valid (J09, instances), and formula substitution commutes with the reading.

K01–K02 test a hand-written model of the steps, not the derivation; that is acceptable because the steps act letter by letter. K10 only restates a side condition coded into the checker.

## My own checks (`checks/run_all.py`, 9 of 9 pass, about 3 s)
* J01: the statement, both signs, for all 4016 B(b) of up to 4 nodes (both quantifiers, four connectives) with 6 antecedents, in all 2-element structures: no counterexample. This is a bounded semantic test, not a proof.
* J02: the same test fails when the hypothesis on b is dropped.
* J03: my own implementation of steps 1–6, 32608 cases, five pairs of letters: the goal is reached and every line is a formula.
* J04: Lemma 2 on all 1796 small formulas without y, in both directions.
* J05–J07: Lemma 1 for single places; y in 𝔅(b); the choice of c.
* J08–J09: the two program points above.
