# Which claim would break if that mark were ∨?

**For Alice on [H35](../../../config/scholar_loop.md).** Ask the reader to name a later claim that would have to survive each rival reading. On [28.03](../../../edition/pages/p028.md) both readings are tautologies. Only **&** lets Bernays replace II.3 **and** dispense with I.1 in groups I–II. Checking the second claim takes seven lines. On the lower half of the very same page two *different* signs have provably the *same* logical behavior. Preserve both shapes even after working out the proof.

The [transcription](../../../transcription/de/p028.md) has ∨. The [two readers and visual check](../../../notes/transcription_doubts.md) had already found &. I knew that answer and the [line notes](../../../annotations/align/p028.txt) when writing the [plan](plan.md). This is a retrospective development example, with hand-specified rival parses and proofs. It supplies executable reasons for an existing doubt and a control on claims of improvement. No edition or score changes.

## Two separate tests on the upper passage

Write J for `A → (B → A ? B)`. In isolation eight of the sixteen Boolean functions fit. Material implication only requires the result to be true on two true inputs. Even a constant true sign works.

Now read *Statt der dritten Formel unter II* before the gap and *Dann aber ist die Formel … entbehrlich* after it. Use [the manuscript schemes](../../../annotations/align/p022.txt), including I.4 in composition order, substitution and modus ponens. II.1 and II.2 project a conjunction onto its factors. II.3 combines two consequences of the same X. The question about I.1 concerns weakening, `A → (B → A)`. Remove the very principle under test before trying to derive it.

| Question | Put & in J | Put ∨ in J |
|---|---|---|
| Can J recover `(X→A) → ((X→B) → (X→A&B))`, i.e. II.3? | 19 lines from J with I.2–4, even without I.1 | No. Allow & to be constantly false. |
| After replacing II.3, can we drop I.1? | 7 lines from J, II.1, I.4 alone | No. A three-value interpretation separates them. |
| Does the old system yield the proposed & version? | 11 lines from I.1–4 and II.3 | — |

[All five derivations, counterexamples and table counts](proofs.json) · [Checker](proofs64.py)

**The short proof.** With M = A&B, projection gives M→A. Composition under B gives (B→M)→(B→A). Composing that with A→(B→M) yields A→(B→A). The same letter B must play both roles. If Bernays had written ∨, the attempted projection would already fail at A false, B true.

**Why this excludes other proofs too.** In the first counterexample, keep classical implication and disjunction but let & be constantly false. The two projections and the ∨ version of J still hold. II.3 fails at X=A=B=true. We are testing what the remaining rules force. Assuming the usual meaning of & from the outset would give away the missing rule.

For the second counterexample, the planned relevance interpretation works through II but fails III.3. I checked a stronger alternative after that result. Allow atoms to take false, intermediate or true. Designate only true. Every compound returns true or false.

* `x→y` is true if x is false or y is true.
* `x&y` requires both true. `x∨y` requires at least one input other than false.
* Equivalence requires both arrows. Negation is true unless its argument is true.

With A=B=intermediate, I.1 fails. The ∨ version of J, I.2–4, even the original II.1–3, III, corrected IV and the version of V using contraposition, `(A→¬A)→¬A` and `¬¬A→A` all hold. The alternative `A→¬¬A` fails here. Keep that distinction from [the preceding proof](../11-contraction/README.md). Every matrix in the replay checks closure under detachment and enumerates all assignments, so uniform substitution preserves validity.

## A warning for the next page

The 19-line derivation needs to use X twice. Exchange brings the two occurrences together and **I.2 contracts them**. The seven-line proof does not need I.2. This matters immediately on [p. 29](../../../annotations/align/p029.txt), where Bernays removes I.2 and asks about groups I–IV.

Take just 0, ½, 1 on his scale, with 0 designated and implication `max(y−x,0)` as in the line notes. Enumerate every binary operation for &. Of 19,683 tables, 24 satisfy both projections. II.3 leaves **one**, ordinary max. J with & leaves **two**, max and `min(1,x+y)`. They differ only at (½,½). With the second choice and X=A=B=½, both antecedent arrows have value 0 but `X→(A&B)` has value ½. All the other retained I–IV axioms hold. Thus one cannot silently carry the p. 28 replacement across a change of axiom stock. I constructed this comparison to check how far the replacement travels.

The [main program](proofs64.py) uses the equivalent increasing truth scale `2−2x`. The [test](test_replacement.py) enumerates all tables independently in the original orientation, in half units.

## What the lower passage can and cannot tell a reader

In 28.14–16, take the round sign ○ as a fresh operation. The three laws introduce A○B from A, introduce it from B and allow a common consequence C of A and B to follow from A○B. Count Boolean tables again.

| Evidence kept | Surviving tables for ○ |
|---|---|
| Any two of the three laws | 2 in each case. Besides ∨, respectively constant true, first projection or second projection |
| All three | Just ∨ |
| 28.18 alone, `A∨B → A○B` | 2 |
| 28.19 alone, `A○B → A∨B` | 8 |
| 28.20 alone, if `A○(A→B)` then `A∨(A→B)` | All 16 |

A reader looking ahead to the most specific example learns **nothing** about the truth table from it alone. Its consequent is classically valid. Yet the example has a precise role in the proof. Put C=A○B in III.3, detach the two introductions of ○ and obtain 28.18. Reverse the roles to get 28.19. Substituting A→B for B in **19** gives the conditional in **20**. No need to assert its premise. Mutual implication makes an equivalence claim plausible at 21–22. It cannot determine the shorthand wording or resolve the cancellations there. Leave those open.

## Do the photographs require this reasoning?

[Coordinates and retrieval](signs64.py) · [All scores](signs.json)

I read the original rectified photographs knowing the alternatives. In 28.03 the small upper loop and returning stroke between A and B resemble the left column of 22.07. On 28.18 the final B sits above the line. I see the round mark with an exit stroke to its left, opposite an angular ∨. The order reverses at 19 and repeats at 20.

I hand-boxed the signs, including a cut through a join on 22.09. At three thresholds between the local light and dark percentiles, take the largest connected ink component, normalize both extents and average nearest-ink distances in both directions. The bank has three & and three ∨ from 22.07–09. Leaving each example out retrieves its class on 6/6. All four later ∨ controls on 28 also match. In all three runs 28.03 retrieves **22.07 left**. At the middle threshold its distances are 0.0174 to &, 0.0457 to ∨ and 0.0441 to the nearest of the six circles added as challengers. Smaller distances mean closer shapes.

**Follow-up after seeing the binary results.** Read the two marks per line in 28.18–20. The old two-class bank forces `∨& ∨∨ &∨`. Adding **any one** ○ prototype from 14, 15 or 16 gives `∨○ ○∨ ○∨`, matching the [line notes](../../../annotations/align/p028.txt). That comparison mostly tests whether a new class is available.

A stronger control gives the reader just the six crops and the fact that one sign is ∨ and there are two signs in total. Try all 31 unordered nonempty two-way partitions, minimizing summed distances to the best representative crop in each group. Name the cluster closer on average to the three p. 22 disjunctions ∨. **Ink alone already gets all six.** Enforcing distinct signs, then converse, then substitution leaves one partition up to naming and yields the same result at every threshold. This proof structure is supplied by hand. Neither the three thresholds nor the repeated glyphs are independent passages. There is no measured incremental recognition gain here.

## Next test for H35

Keep two variables per doubtful token, **which mark recurs** and **what operation it denotes here**. Let a new local mark borrow a gallery example from its defining line, even when it denotes a familiar operation. Keep the physical occurrence and source row attached. Ask which *other* claim would fail under the rival, and require a derivation, a counterexample or an explicit open result. A conflict can also be a slip on paper.

On fresh development passages, freeze the readers' proposed links **before** opening disputed crops. Compare the same crops and candidate inventory with visual clustering alone, the actual links, and links shifted to another argument. Score literal marks and mathematical reconstruction separately. Count correct marks changed to wrong ones, unresolved marks and the number of additional photographs requested. A useful first subset is a new notation whose introduction is clear but whose later instances are damaged. This example predicts where to look and gives a strong visual baseline.

## Replay

Run from this directory with assertions enabled. The proof check uses Python and [study 11](../11-contraction/proof.py). The image check uses [the original photo loader](../14-reread/geometry.py) and the project image dependencies. I used NumPy 2.3.5, OpenCV 5.1.0 and Pillow 13.0.0. No images are written.

```bash
set -eo pipefail
python3 -B proofs64.py | cmp - proofs.json
python3 -B signs64.py | cmp - signs.json
python3 -B -m unittest -q
```
