# Referee report: the letters a and x are not special (66 r15-r25, 62 r13-r20; R154)

**Verdict: stands.**

## The statement
It is the statement of the page and of R154: with b only at the argument place in 𝔄→𝔅(b) and y not in 𝔅(b), 𝔄→(y)𝔅(y) follows; the same for the being-sign. Page 62 r18-r20 itself gives the extension to other free and bound letters. The photographs show 𝔄→𝔅(b) and the single b in r15, the insertion with y and 𝔅(b) in r17, and 𝔅*(a) in the insertion under r23-r24. I did not read the shorthand words myself; the wording of the hypothesis rests on the ledger reader. The calculus is Bernays's: the schema, free substitution, renaming, his formula concept. The renaming conditions used are a strict form (59 r04-r05 is only the heading), so no step uses more than the page allows. The formula examples in 66 r12-r14 are outside R154 and outside the proof.

## The steps
All follow (steps.tsv). Those I pressed:
* Step 2: "𝔄* does not contain a" needs b absent from 𝔄. That is the theorem's hypothesis, so it is available.
* Step 1: "new" must also mean other than b (relevant only if b occurs nowhere). This is wording, not a gap.
* Step 6: Lemma 2 is stated for x to y and is used for y to x. Its proof holds word for word with the letters exchanged. It must be applied to the whole (z)𝔅′(z), not to the body, which is no formula. There it applies: x is absent and no quantifier encloses it.
* Lemma 2, case Qw: the intermediate lines stay formulas, since renaming x to y never introduces w.
* "Other letters": the two subsets of steps are correct.

## The programs
All twelve K checks print PASS.
* **K03 tests less than claimed.** It says "every B(b)" within its bounds, and answer.md says "complete within stated bounds". The enumerator has only ¬ and ∨, and every inner quantifier is existential. There is no &, no →, and no inner universal (J08). My J01 closes this.
* **K12 tests less than claimed.** "The rules of 63 stay in force" under the reading is tested only on samples, for the two schemata and free substitution. Identical formulas, inference and formula-variable substitution are not tested. The claim is true; it bears only on the aside that renaming cannot be spared.
* K01-K02 are a hand-written letter trace, not tied to the rule checker. answer.md says the letter-by-letter action rests on its own argument.
* K11 shows the need for a third letter on one formula and by renaming alone. Read it that way.
* K04 and K05 are samples and are presented as such.

## My own checks (checks/run_all.py, 8 of 8 pass, about 20 s)
J01: the six steps on all B(b) with up to two operators (every connective, both quantifiers at any depth), six 𝔄, both schemata, 135828 derivations. J02: 6000 random deeper pairs, four letter cases. J03: Lemma 2 on all formulas up to three operators, every order, 41982 sequences. J04: Lemma 1. J05: sampled instances of the statement preserve truth in all models with one or two individuals. J06, J07: controls, failing as they should when b is also in 𝔄 or step 1 is left out. No counterexample found.

## Open
Nothing on the theorem.
