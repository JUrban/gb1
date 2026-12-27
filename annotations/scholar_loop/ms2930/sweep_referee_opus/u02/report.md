# Referee report: R287, struck variant of page 122 (r11-r15)

**Verdict: stands, with a gap.** The refutation of the table's wording and the classification of all models are proved without a gap. The gap is in a side remark ("The ink and the scope", the one-way form); nothing else uses it, and I close it below.

## The statement

I compared r11, r13, r14 and r15 on the photographs. The formula in `answer.md` is the page's: Y and its converse are functions; for every division U, V into two non-empty classes some Y-pair leads across, in one direction or the other. The "v" in r15 is plain.

F as "to every x exactly one y" has support on pages 121 (r07-r11) and 123. If it meant only "at most one", open chains would be added (J08); the integers would still satisfy the formula, so the refutation does not hang on this.

The page does not say what the struck formula expresses. The refuted sentence, "exactly the cycles through all things", is the table's, and `answer.md` says so. One reservation it does not mention: "cycle" must mean a closed finite cycle. Permutation theory also speaks of infinite cycles, and in that usage the table's wording would be true.

## The steps

* **1, 2.** Correct: a division without a crossing is a set U, neither empty nor D, with x in U <-> s x in U.
* **3 (only if).** "x is in O exactly if s x is" gives no reason. From s x to x it needs s one-to-one; the set-up says s is a bijection. Follows.
* **4 (if).** The two inductions use both directions of step 2. Follows.
* **Classification.** Both cases are treated.* **Consequences.** All follow from the classification.
* **Countermodel.** Complete by hand: U(x) <-> U(x+1) for all integers makes U constant.

**The gap: the one-way form.** `answer.md` says that with U(x)&V(y) alone "finite models stay the same (K05)" and that the table's wording "would fit that one-way formula on all domains". K05 tries only n = 1..4, and K04 only the integers. That does not give a statement about all domains. It is true, and closes as follows:

* The one-way form implies the two-way form, so its models are single orbits.
* An infinite orbit is a copy of the integers, and U = {m >= 0} refutes it (K04).
* On a finite cycle, start in U and go round until a thing of V is met. The last step before it leads from U to V. So every finite cycle satisfies the one-way form.

**The scribbled member.** "Would exclude only the domain of one thing (K06)" is likewise tested only for n = 1..4, but follows from the classification: a single orbit with s a = a is {a}.

**Not decidable in my folder.** The remark on `first/unit.md`, which is not here. `ITEM.md` also asks for a `lines.tsv`; my copy has none.

## The programs

All seven checks (K01-K07) pass. K01 evaluates the formula literally over all relations and all pairs U, V, n = 1..4. K02 runs through all permutations up to n = 8. K03 is nearly empty: its search never leaves a constant word, which restates the hand argument. K04 samples one thing from each of three classes, which suffices. K07 is right.

Two test less than the text citing them claims: K05 ("finite models") and K06 ("only the domain of one thing"). Their own output lines state the range correctly.

## My own attempt to break it

Eight checks, written without the first reader's code; all eight pass.

* J01: the literal formula on every relation, n = 1..4, against cycles built directly.
* J02, J03: steps 2-4 and the Claim on all permutations, n = 1..6.
* J04: one-way against two-way form, n = 1..6.
* J05: things going into themselves in single cycles, n = 1..6.
* J06: all two-class words of length 2..12 over neighbouring integers.
* J07: U = {m >= 0} in both directions.
* J08: the weaker reading of F, n = 1..4.

No counterexample. The infinite case rests on the hand proof.
