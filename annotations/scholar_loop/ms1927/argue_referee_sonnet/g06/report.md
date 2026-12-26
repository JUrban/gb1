# Referee report, g06

**Verdict: stands, with a gap (78).**

## The statement
C1-C4 are the page's claims: p021 (text only, no photograph), p025 r07-r10, p031, p069 r09-r11. The p025 reading holds. "No finite system satisfies the axioms" is on neither p025 nor p069; the reader says so. The page's own word is "actually infinite".

## Steps
* **S16 (gap).** It cites axioms 2-4 of p009. The empty system satisfies axioms 1-4, so "infinite" does not follow (J01). It needs one existing magnitude, and axiom 1 (closure), which is not cited. It closes at once: take one magnitude (p010 starts from a unit). After that axiom 4 is not even needed (J02 on small tables; a finite semigroup has an idempotent). p009 also says every magnitude has a greater one. S17 inherits the gap.
* **S8 (overstated).** p024 says that an intuitive grasp is "at least very doubtful and in need of discussion". The step says space, motion and tones "do not supply" it.
* **S2.** p021 says that "the axioms" "seem" clear, with the induction insert inside that sentence. "The first three" is the reader's narrowing. The named-witness reading is the reader's own.
* **S12, S13.** p032 r07-r10 also argues that the interchanges end, because the b series exhausts the things. The step list leaves this out, and it is most of what S13 calls missing. S13 treats only a longer second series; the shorter one is the mirror case (J04). S14 needs only the longer one.
* **S14.** The counting route is sound. "Or in its place Dedekind's definition" is not enough for "no finite system" in the counting sense: that a counted finite system is not Dedekind-infinite is the pigeonhole step itself.

## Claims in answer.md and verdict.tsv outside the step list
* "The second half of R058, and R152, do not [rest on p021]" and "follows, without the construction, from the independence of number from order": **wrong for the counting route**. p031 r15-r17 counts by attaching the numerals 1, 11, ... of p021, and p031-p032 prove independence in those terms. Only the Dedekind route is free of them.
* "p. 59 calls this intuitive induction": the name is on the page headed "Page 58" in whole.md.
* "daraus": something is inserted above r07, but I could not confirm the word. The argument does not need it: "das folgende durch Anhängen von 1 entstehende Zahlzeichen" already means the successor. The reason given for the change (K05) rests on a reading the sentence does not have.

## Principles
Those the reader names are needed. Not named: the existence of a magnitude.

## The reader's programs
All ten pass. Four test less than claimed:
* K01 is true by construction.
* K05 passes by the way its weak reading is defined.
* K07 takes b as a rearrangement of a, so m = k, the point at issue, is assumed.
* K10, cited for S7, tests a two-stage model and a tautology, not S7.

K08 is bare pigeonhole. K09 tests only the conclusion of S16 (nonempty tables), not its map.

## My checks (checks/run_all.py, all pass, finite cases)
J01: the empty model. J02: no commutative semigroup on 1-4 things has a+b never a. J03: successor relations on up to 4 things. There is no model; existence, a non-successor and axiom 3 are each needed, uniqueness of the successor is not. J04: the interchange with m not assumed equal to k.

## Table of results
* **R058**, "proved on the page with a repair": **no**. The finite-domain clause is not argued on the page at all, so supplying it is no repair of a page proof. Keep "proved on the page" for the unclosed series and move the clause to R152's matter (stated on p069, proof supplied).
* **R068** unchanged: yes. **R152** "stated, proof supplied by a reader": yes.

The reader's verdict "sound with a supplement" is the right word, once a magnitude is assumed to exist. X50 is closed for the argument, not for the ink of pages 020-021.
