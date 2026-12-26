# Referee report: Löwenheim's theorem, pp. 98-100

**Verdict: stands.** No step is wrong. Three remarks around the proof need correcting; none touches it.

## The statement

98 r09-r13 (formula seen in the photograph), 99 and 100 r07-r08 argue what the reader says: (x)(y)(z)(Eu)(Ev)𝔄 satisfiable, "aber nicht in einem endlichen Bereich", hence satisfiable in the numbers. The restriction is in the ink: a brace opens after "erfüllbar", and "unendlicher" is written above "Individuenbereich". R228 says "finite or countable"; the reader supplies the finite case (S3). The statement is the page's.

## The steps

All steps called "on the page" are there. The doubtful points:

* **S1.** 97 r01-r04 gives the replacement and "Folgerung", not that the domain stays the same; the reader says so. The proof needs it, and it holds: with A(x,y) the value of (z)B one direction, by plain inference the other. Tested in J08.
* **S3.** True for "finite or countable". It does not give the reader's sense (b), a countable part of the *given* domain, when the formula also has a finite model somewhere. Closed in one line: run the naming on the given domain; it stops, and the things named are a closed finite part (S9), or it goes on for ever, and S12-S15 apply (J04).
* **S5.** In the ink, underlined. "Auswahl" rests on shape and sense; "zugeordnet" in the same row already carries the step. As stated (all triples of an infinite domain at once) it needs the full axiom of choice. The remark "dependent choice suffices" in `steps.tsv` is true of the theorem, not of this step; `answer.md` says it correctly.
* **S7, S10, S11.** Each follows from S9 and the hypothesis of S2. S10 holds for the case the page assumes, u=2, v=3. If the pair of 1 1 1 is (1,2), (2,1) or (2,2), only 1 and 2 are in use at that point. The reader's induction, over any k from 1, covers these cases (J03).
* **S11, the word.** The outline in 99 r21 is *identisch*, unlike *erfüllbar* in r17. With *identisch* the sentence is false, also for the page's own prefix (J09).
* **S12.** Needs S8 too; `answer.md` names it.
* **S14.** The table cites nothing, and S13 alone would not do. It needs S2/S5 (the pair exists), S6 (only finitely many triples come before), S8 and S12 (every number names one thing), and a matrix without quantifiers. `answer.md` has and uses them all. No gap.

## The principles

* Dependent choice suffices for the page's construction: right.
* No choice is needed for the bare statement: right. With fresh names the N-th triple uses only numbers already in use (J05), distributions restrict to the stage before, and the tree branches finitely over a definite order. The clause "extensions of every length" is necessary: dead ends occur (J06).
* "For sense (b) that much is needed": right, but the example (x)(Ey)R(x,y) has a model of one thing, so it lies outside the page's hypothesis. Mended: on the finite R-sequences let S be proper extension. S(x,u) & ¬S(x,x) & (S(x,y)&S(y,z)→S(x,z)) holds with u chosen for x and has no finite model. A countable part that is a model gives, by always taking the extension with smallest number, an endless R-sequence. So the need remains under the page's restriction (J07).

I found no principle used silently. One wrong reference: "Auswahl" occurs again on page **110**, not 109 (`whole.md`).

## The reader's programs

All eight pass. They are small cases, and `answer.md` calls them that. One is cited for more than it tests: K02 stands in `steps.tsv` for S7 without qualification, but it samples only the prefix (x)(Eu) with one two-place letter. K07 stops at 5 things; the infinite case is by hand.

## My own programs

Nine checks, all pass: J01 the closing lemma, complete for (x)(Eu), one two-place letter, 3 things; J02 the same for the page's prefix, sampled; J03-J09 as cited above. The infinite steps (S5, S12, S14, the limit in the tree) I checked by hand only.

## The reader's verdict

"Sound with a supplement" is right: the reason for the last step and a principle of choice are supplied, and one word is a slip.
