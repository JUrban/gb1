# Referee report

**Verdict: stands** (certainty 93). No step found that does not follow.

## The statement

The item asks that 6a), 6\*) and 6\*\*), over axioms 1)-5), give 6). Page 9 (r11-r28), page 10 (r08-r20) and the insertion for page 12 (page 11, r05-r10) say what `answer.md` uses, read from the page texts (I viewed the photograph of page 10 only, for layout). "Commensurable" is the page's p·α/m. The one addition, two non-empty classes, is stated by the reader, is in `lecture_v3.md`, and is needed. The statement proved is the page's. The converse and the equivalences with 6b) go beyond the item and also hold.

## Steps

See `steps.tsv`. The main line (A1-A3, B1-B3) is complete. A uses only 1)-4), 6a) and the parts of one α. B1 gives non-empty classes among the commensurable magnitudes, B2 covers all three cases of 6\*\*), and B3 and its mirror case follow from A and B2.

Points looked at closely:

* **D (6\*).** The text takes ε with mε≤δ, then says β−ε is still in II. With equality it is not (J04). One more halving gives the strict inequality, and also ε<β. This is wording, not a gap.
* **D (6a).** "Neither greatest nor least" is not argued in the text; it is immediate from 4).
* **E1, E (equivalences).** For an empty system 6) holds vacuously and 6b) fails, since the empty system can be extended. "Fix an old α" presumes a magnitude, as the page evidently does. It should be said. It does not touch the item.
* **E2.** Using 6b) requires carrying the positive reals back to an extension of the old system through f. This is standard and not written out.
* **C.** All three models do what is claimed. For a second view of why B must be right: by 6a) the system embeds in the positive reals, 6\*) makes it closed under rational multiples, and 6\*\*) then puts every real multiple of α in it.

## The first reader's programs

`proof/checks/run_all.py`: 24 of 24 pass. The linear steps (Fourier-Motzkin over atoms) and the order steps (all weak orders of the named elements) test what they say. Two reach less far than the text they support:

* K13 samples the failure of 6a) and of 6) in the pair model, but not 6\*\*) there, which `answer.md` asserts.
* K19 checks only two inequalities between numbers, not f, the supremum or the use of 6b). The reader partly admits this.

K21 asserts facts about whole numbers that could hardly fail; it is an illustration. "Every calculation and order step checked by program" is somewhat generous for C and E.

## My own checks (`checks/run_all.py`, 7 of 7 pass)

J01: no system of 1 to 3 elements satisfies 1)-3), so the statement has no small finite models and cannot be tested by enumeration. J02: lemma A on random exact triples. J03: step B3 on all chains up to 6 elements. J04: the strictness in D. J05: the counting bound in E2. J06: 6\*\*) in the model without 6a), sampled. J07: the commensurable magnitudes in the model without 6\*). These are samples or finite abstractions; the verdict rests on reading the argument.
