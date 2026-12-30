# Study 151 · When two letters look wrong, check what binds them

**On [94.23](../../../edition/pages/p094.md), a reader using handwriting
examples from [62](../../../edition/pages/p062.md) preferred x over z for
both final letters.** The earlier instruction and the quantifiers at the
front of the line together favor z for both. This gives the scholar loop
a reason to reopen two apparently agreeing letters.

Retrospective check of two known examples from [150](../150-renamings/README.md).
The [plan](plan.md) separates the original comparison from the follow-up
with examples from the other photograph. I had seen both edition readings
and pointed at the ink by hand. Both are machine transcriptions. Agreement
here measures consistency with those readings. There is no independent
human key or estimate of manuscript accuracy.

## What does the uncertain word on 94.21 do?

Line 20 has `(x)(y) A(x,y) → (x) A(x,x)`. Line 21 says *rechts? Umbenennung
von x in z*. Hide *rechts* and every lower-case name in line 23, even
repeated ones. The structure still visible is

`(□)(E□)(E□)(¬A(□,□) ∨ A(□,□))`.

Expanding the implication negates the left half. Its two universal
quantifiers become existential. The right universal can go before,
between or after them if names are disjoint and the left order is
preserved. The **visible quantifier kinds** pick the first order.
The instruction alone does not determine the layout.

| Apply x → z to | Names in reading order | Agreement with 94.23 | Keeps the two scopes distinct? |
|---|---|---:|---|
| Neither | x x y x y x x | 4/7 | No |
| Left | x z y z y x x | 2/7 | Yes |
| Both | z z y z y z z | 5/7 | No |
| Right | z x y x y z z | **7/7** | Yes |

Moving two binders with the same name to the front would let the inner
one capture occurrences meant for the outer one. Reject those two
mechanical controls **if this is the indicated derivation**. Either of
the two surviving readings is mathematically possible. To choose, one
legible position from 1, 2, 4, 6 or 7 suffices in this grammar. Without
the collision check, one needs a position from each side, one of 2 or 4
and one of 1, 6 or 7. This supports the *sense* of *rechts*. It cannot
establish which shorthand sign Bernays used.

## How much does the photograph add?

Using only exemplars from 62.09–10, compare the five disputed letters
on 94 by mean similarity to examples of each proposed name. Higher is
better. Scores measure shape similarity. At the recorded points
the last two z's individually trail x by 0.050 and 0.021. The outer z
beats x by 0.144. Two x's with larger margins on the left help reject the
alternative that renames the left side.

| Visible disputed positions on 94 | Neither | Left | Both | Right |
|---|---:|---:|---:|---:|
| All five | .7540 | .7022 | .7170 | **.7688** |
| Hide the outer z | **.7499** | .6852 | .6676 | .7323 |
| Hide all declarations | **.7478** | .7233 | .6997 | .7243 |

With the outer z hidden, the unsafe copy wins at all three horizontal
placements (0, −8, +8 pixels). Rejecting the two collisions recovers the
right side at all three. **Remove the other declarations too and the
remaining evidence is fragile.** Right barely wins against left at center,
loses at −8 (.6970 vs .7074) and wins at +8. Even with all five visible,
the margin over copying at +8 is just .00017. The deletions and transfer
are follow-ups to the same-page comparison.

The original same-page test used 94.20–21. Right wins .7952 to .7570
over copying and stays first at both shifts. With just the two instruction
letters it wins .7973 to .7683. The preceding formula alone lacks z.
The [collator](../../../annotations/gaps2930/answers/wave2/c11/page094.edits.tsv)
explicitly compared the instruction z with line 23. That dependence
motivated using 62 as the only visual dictionary. All comparisons still
assume the instruction operands are available.

## Can the result reconstruct a missing instruction?

On 62, carry the left side of line 5 through the arrow chain and take
`(x)(y) A(y,x)` from line 9. Execute `x→z, y→x, z→y` in sequence. This
predicts `(y)(x) A(x,y)` on the right of line 12. Copying matches 4/8,
all on the unchanged left. Execution and a simple swap each match 8/8.
On the four changed positions, every letter favors the swap across
all shifts, with local examples (.783 vs .600 at center), local formula
or instruction alone, and with only 94.20–21 (.780 vs .589).

Now work backwards. Among a–z, allow exactly three moves, each taking
a live name to an unused one. **48 sequences** yield this same result.
Either variable can move first, with any of 24 temporary names. Even
given the alphabet x,y,z, two sequences remain. Knowing five of the
six instruction letters always fixes the sixth here. Erasing both z's
leaves 24 choices. Ask about one temporary letter on 62.10 before
inferring the other. The result alone cannot recover it.

## For Alice

In the next packet, hide the side word, retain rival changes and mark
which declarations would bind each disputed letter. Ask for a separate
reading of the clearest distinguishing declaration before revealing
the later arguments. Include a control where the writer makes a mistake
or starts a different derivation. Let the reader reject the proposed
link. Keep the question mark on *rechts* pending a direct shorthand check.

## Reproduce

Through worker [H113](../../../notes/NOTEBOOK.md) at `f99f1a49`.
Of 2,394 T/M rows on 113 development pages, six contain a German
renaming cue and just these two match the literal *Umbenennung von …
in …* grammar. The solver uses the two known constructions and line
offsets. It checks the arrow chain's endpoints. Intermediate proof
steps remain unverified. Both archived target edits per page match the edition
(c07/f07 and c11/f11). The tests replace all target letters with a
constant and reverse the side word to verify unchanged proposals.

[Positions](points.tsv) are page, row, x, y in full-resolution rectified
[62](../../../photos/PB-Lect29-30/P3060497.JPG) and
[94](../../../photos/PB-Lect29-30/P3060513.JPG). Use [148](../148-repetition/README.md)'s
matcher with two widths, five gallery offsets and the best of 231
translations per comparison. Average within each name, then across
disputed positions. The [environment](../132-proof-bars/README.md#reproduce)
needs the original photographs. From this directory run

```sh
export OPENBLAS_NUM_THREADS=1
python -B solve151.py
python -B ink151.py
python -B test151.py
```
