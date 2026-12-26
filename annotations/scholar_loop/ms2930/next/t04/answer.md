# Does the list of reasons (p. 4 r14) go on at the second "3)" on page 5?

**Outcome.** No. The "3)" on page 5 is not a new entry. It is a reading instruction, "Nun 3) S. 4": now read point 3), which stands on page 4. After it the text resumes on page 5 at a sign that is repeated from the foot of page 4. The list has three reasons, and c01's change "Weitere Gründe" -> "Weiterer Grund" (L18) stands.

## What each answer would mean

- If the list goes on: at least two entries under 3), the plural "Weitere Gründe" is right, L18 falls.
- If "3)" on p. 5 only points back: one entry under 3), the plural has nothing to refer to, L18 stands.

No formula and no R-line depends on it. No calculation can decide it.

## What the ink shows

1. **Foot of p. 3 (r18) and head of p. 5 (r01).** A long slanting stroke with two short bars at its foot, the same sign in both places. The addition on p. 5 r01-r06 (Aristotelian logic, one-subject predicates, foundations) therefore belongs to the end of point 2.
2. **P. 5 r07-r08.** The "Nun" outline, then "3)". A line runs under them, rises to the right and ends just before "S. 4". It cuts these words off from the rest of the row and leads to the page number.
3. **Right of that line on p. 5, and alone at the foot of p. 4 (r19).** A slanting stroke with two bars going right from its *upper* part, again the same sign in both places. It is clearly different from the sign in 1. On p. 5 it stands directly before "Die theoretische Logik gibt ...".

So he marked the order himself:

p. 3 to the end -> p. 5 r01-r06 -> ("Nun 3) S. 4") -> p. 4 r14-r18 -> p. 5 r08 from "Die theoretische Logik" onward.

The literature list, p. 4 r00-r13, is not placed by these signs.

4. **P. 4 r14.2.** An open hook at the left, a long rising stroke, and at its top one short thick downstroke, where it ends. "zweiter" (p. 3 r09.3) ends in the same way. "weitere" and "weiteren" (p. 3 r16.1, r17.5; cutting p. 51) have the same hook and rise, but run on after the peak in a wave. The word is "Weiterer".
5. **P. 4 r14.3.** The outline does not show the number: "Grund" (p. 3 r09.4) and "Gründe" (p. 2 r05.4) are essentially the same outline. "Grund" follows from "Weiterer", not from this outline.

## The sense

The sentence after the sign (theoretical logic gives very strong philosophical stimulus) is no reason for a cool reception. It continues p. 4 r16-r18, on the philosophical points of view. That agrees with the order above, but the order rests on the signs, not on the sense.

## Consequences

- X50 can be closed: the list does not go on.
- c01 L18 and L19 stand. The weakening mentioned in c01's `method.md` falls away.
- c02's first reader (p. 5, S4) calls r08 "point 3), continuing the list of reasons". That should read: a reference to point 3) on p. 4, then the continuation of the text after it.
- For the edition: `whole.md` prints "Nun 3) Die theoretische Logik gibt ..." as one sentence. "Nun 3) S. 4" should be set as the writer's instruction, and the text given in the order above, or the order stated in a note.
- No R-line changes.

## Checks

`checks/run_all.py`, six checks, all pass:

- K01, K02 read the transcription: the numbered marks on pp. 2-5, and "Nun 3)" with "S. 4".
- K03, K04 measure the end of r14.2 against "weitere" and "weiteren" on p. 3, at two ink thresholds.
- K05, K06 compare the shapes of the four signs, at two thresholds. The two proposed pairs are closer than any cross pair. At the first threshold the margin is small (0.073 against 0.087).

These measurements support the eye and do not replace it. I revised them after seeing results. The first ending measure passed only because thin strokes had broken up at its threshold. A first measure of the side bars failed because it caught the top of the slanting stem, and I replaced it with the shape distance. Two further checks were dropped because they only tested constants I had typed in. `checks/composite.py` makes the comparison sheets `look_signs.png` and `look_words.png`; `look_ctx.png` shows the two places in context.

## What remains open

- The number of r14.3 from the ink alone.
- "zu denen" (r15) is plural although "Abweichung" (r14.4) is transcribed as singular. I did not examine whether r14.4 is "Abweichungen". It does not affect the number of reasons.
