# Referee report: R280, the two definitions of infinity

**Verdict: stands (84).** I found no step that fails.

## Statement
It is the page's matter. p121 r02 names the question of equivalence, p124 r09-r13 gives the two definitions, and the footnote r18-r23 points from the second to the first. The other direction is not argued on the pages. I checked the photographs of pages 120, 121 and 124.

- **D1 as a partial order is right**, but the reader does not say why. p124 r01 has a lone "&" under Ord, and r05 is a connexity clause. p120 r10-r12 writes D1 without connexity, and the cut adds connexity to Ord separately (lecture_v3 and c30 read it so). This matters: if Ord were linear, S10's completion would fail, because two things outside the chain stay unrelated (J03). D2 to D1 would then need an ordering of those things.
- **p120 r14-r15 really is W.** The photograph shows it, while `text.md` has transitivity there. The reader is right, but left this change out of `changes.tsv`, although a reading is at stake: the transcribed formula has finite models.

## Steps
- S1-S5 are on the named rows. S4: K02 proves only that one-to-one implies W. That W may *replace* it rests on S10-S13, which use choice.
- S6: the chain is on p125 and p117; the definition of "<" is supplied.
- S7-S10 are correct. In S8 the predecessor w exists in all cases, including z = x' and v = z.
- S11-S13 are correct. S12 needs comparability in the chain sense, which holds. The countable-choice remark is only a sketch. It is sound in set theory, but it uses numbers that the second stage does not have over an arbitrary domain.
- S14 and S15 are correct. Both models are closed under definition, so the substitution rules hold and identity is genuine. "Not derivable" is relative to the rules as read; page 113 is held back, as the reader says.

## Error outside the steps
The table in section 4 says of things outside the chain: "nowhere; in Dedekind's number theory the domain is the chain (p117)". p117 (`whole.md`) takes the induction formula *not* as an axiom but to define "number", Z(a). So there the domain may hold things outside the chain. The sentence should be changed. No step depends on it.

## Smaller point
"No row says that they are equivalent" passes over "Andere Darstellung" (p120 r13) and "Andere Definition" (p124 r11), which present the two as formulations of one notion. Also, "Frage der ..." is used as a plain topic heading at p120 r09, so it weakly supports "left open". I still accept "posed as a question": no page states or proves the equivalence.

## The reader's programs
All ten pass.
- K03, K04 and K06 run on relations that are not total, since no finite model of the hypotheses exists. They are finite pieces, as described.
- K09 covers one parameter only, as stated. K10 is a finite window.
- Two test less than their place in `steps.tsv` suggests. K01 (no finite model) says nothing about the reading in S2 and S3, and K02 gives half of S4.

## My checks (`checks/run_all.py`, all pass, about 40 s)
- J01 and J02: the S8 step and the completed order on random W relations up to 9 things.
- J03: connexity fails under the linear reading.
- J04: chain comparability for all partial functions up to 6 things.
- J05: the S14 claim with one and two parameters, by exhaustive search, with controls.
- J06: a finite piece of S15 with other exceptional sets.
- J07: W alone allows two values.

## Not checked
The reader's shorthand readings in `changes.tsv` (p121 r02.1, p124 r20-r21), beyond a look at the page images. The dates and attributions quoted from memory.
