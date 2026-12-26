# Referee's report: the letters a and x are not special (66 r15–r25, 62 r13–r20; R154)

**Verdict: stands.** No step fails to follow from what it cites.

## The statement
It is the page's. Row 66 r15 shows 𝔄→𝔅(b), then a single b among outlines; the words "nur an der Argumentstelle" I take from the ledger, as the first reader did. Row 66 r17 has "y kommt nicht in 𝔅(b) vor", 62 r17 the conclusion, 62 r18–r19 the other letters, 62 r20 the being-sign. The insertion under 66 r24 is 𝔅*(a), as the answer says.

The calculus is that of page 63 with renaming from page 59; the answer says that page 63 omits it, and 66 r24 and 62 r16 use it by name. "Yields" is read as inference from a proved formula, which substitution for a free letter requires.

## The steps
* **Lemma 1.** Sound. "The same bound letters" is what allows Qw to be put back.
* **Lemma 2.** All cases are there. For Qw, w≠y follows because y is not in F. For Qx, the scope contains no second quantifier on x and no y, so one renaming does it.
* **Step 2**, tested by itself. It cites the hypothesis of the theorem, step 1 (a nowhere) and that c is new, so not b. These give the claim. Without the hypothesis it fails in every small case (J09); the citation is needed, and it is there.
* **Step 3.** Steps 1 and 2 change free letters only, so y stays absent. The consequent is under no quantifier.
* **Step 4.** a only at the argument place comes from 2 (step 3 touches bound letters only); x absent comes from 3.
* **Step 5.** After the schema no a is left, and c stands only where a stood.
* **Step 6.** Lemma 2 is used with x and y exchanged; x is absent, and the enclosing quantifier binds z. That the old 𝔅 returns needs y not in 𝔅(b) (J10). The step does not repeat this, but step 3 has used it and 𝔅′ = 𝔅[x→y] depends on it. Wording, no gap.
* **Being-sign, other letters.** The dual differs only in schema and side. For b with x, "v not in 𝔅" says that x is absent, so 3 and 6 are empty. For a with y, the hypothesis is the schema's own condition, so 1, 2 and 5 are empty.

## The first reader's programs
All 13 checks pass when run.
* K01–K02 are a complete table of letter classes. They rest on the steps acting letter by letter, which the answer states.
* K03 is complete within its printed bounds. Its schema replaces every a in 𝔅, so it cannot notice an a outside the argument place; K02 and K13 cover that.
* K04 and K05 are called samples. K13 tests step 2 with a marked place and can fail.
* **K12 tests less than its line says.** "The rules of 63 stay in force" is tried on 1500 samples, for the two schemata and one substitution; the initial formulas, substitution for formula variables and the inference schema are not tried. The claim is right all the same: the reading changes only (y)F, uniformly, and the rules of 63 speak of (x). The proof does not use it.

## My own program
Ten checks, none using the first reader's code; the last run printed ten passes.
* J01–J02: the derivation rebuilt line by line on 1656 systematic and 5000 random cases, all connectives, renamings compared by binding structure.
* J03–J05: Lemma 2 in every order of legal renamings (3558 formulas), Lemma 1 (4000), and Lemma 2 failing when y is in F.
* J06: no refutation in structures with one or two things, 948 pairs. J07–J08: the same evaluation refutes the theorem without the hypothesis on b.
* J09–J10: step 2 and the end of step 6, each from its premises alone.

The first version of J07 failed because I had entered a wrong expectation for one added pair; I removed the pair.
