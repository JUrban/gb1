# Study 153 · Which argument changes?

**On page 57, the instruction above the formula locates the change even
when the result is hidden.** The reader needs to find a repeated shape.
It can do that without knowing which letter the shape represents.

[Page 57](../../../edition/pages/p057.md) explains how to use
`a = b → (A(a) → A(b))`. Imagine the result at the right of each
line is illegible. Bernays supplies the meaning of A on the line before it.

| Template | Premise | Prediction | Archived result |
|---|---|---|---|
| 57.18  `A(r) : Zw(r,c,d)` | `Zw(a,c,d)` | replace the first argument | 57.19  `Zw(b,c,d)` |
| 57.20  `A(r) : Zw(c,r,d)` | `Zw(c,a,d)` | replace the second | 57.21  `Zw(c,b,d)` |

The ordinary comparison with the equality missed both positions here.
I then tried a more local question. Which shape in the triple looks
most like the argument of A? On 57.18 the three similarities were
**.853**, .731, .651. On 57.20 they were .636, **.830**, .690.
Both answers survived moving the three centers eight camera pixels
either way and adding a comparison of the unchanged arguments against
the premise. Swapping the two templates made both predictions wrong.
This was a follow-up after opening the answers. The first-then-second
order alone also succeeds here.

## The test fixed before viewing the ink

I read the surrounding prose and formula layouts with variable names
masked and chose four lists that looked like substitutions of equals.
The question was which **one position** differs between premise and
result. I supplied the locations of the equality and argument slots.
The matcher used no named examples. The answer check required the
two letters at the changed position to be the two equality operands.

| Lines | Context | Predicted from list order | Observed order |
|---|---|---|---|
| [55.14–15](../../../edition/pages/p055.md) | equality axioms for betweenness | 1, 2 | 1, 2 |
| [57.19, 21](../../../edition/pages/p057.md) | derivation of those axioms | 1, 2 | 1, 2 |
| [102.06–07](../../../edition/pages/p102.md) | equality represented by a relation | 1, 2 | **2, 1** |
| [103.12–13](../../../edition/pages/p103.md) | membership | 1, 2 | 1, 2 |

On 102, `I(y,z)` carries `B(x,y)` to `B(x,z)`. Then `I(x,y)` carries
`B(x,z)` to `B(y,z)`. The first result is the next premise. The
[collator](../../../annotations/gaps2930/answers/wave2/c12/page102.edits.tsv)
and [second reader](../../../annotations/gaps2930/answers/wave2/f12/page102.edits.tsv)
disagree on J versus I. Both spellings support the same argument.
Keep that question separate.

| Rule at the recorded points | Positions /8 | Entire lists /4 |
|---|---:|---:|
| Always first | 4 | 0 |
| First, then second | 6 | 3 |
| Least similar pair of argument patches | 7 | 3 |
| Match the equality and the unchanged arguments on this line | 8 | 4 |
| Also require different positions within each list | 8 | 4 |
| Also require the same order on 55 and 57 | 8 | 4 |

For each possible change the fourth rule matches one equality operand to
the premise at that position, the other to the result there, and each
remaining premise argument to its counterpart. Use the highest summed
similarity, allowing either direction. Restricting to forward alone also
got all eight. With result centers shifted −8 or +8 pixels the two-way
rule got seven or eight. The forward and parallel rules retained eight.

## What if the result cannot be read?

Withhold each row's result scores in turn. On that row only the match
between an equality operand and a premise argument remains. Other rows
remain available. These are paired replays of the same examples.

* Local matching got **5/8**. Enforcing distinct choices still got 5/8.
  Confirming the first position within each list gave 3/4 on the remaining
  rows, the same as local matching on those rows.
* Summing the two betweenness lists in the proposed order gave **7/8**.
  This recovered 55.14 and 57.21. It missed 57.19. Changing result
  centers by −8 or +8 on the visible rows gave 7/8 or 8/8.
* Two simpler follow-ups limit the claim. Forward-only local matching
  also got **7/8**. Directly taking the position read on the corresponding
  visible row of the other photograph got all four betweenness positions
  at center. Reversing the alignment in the joint method got zero of four.
  The choice of parallel matters. These four cases contain only two
  distinct rules.

## How far does the evidence go?

The eight expressions are machine readings on **three photographs**.
Both archived readers agree on the argument strings, including the
overwritten operand on 103.13. This is a consistency test with hand-marked
positions. It establishes neither a transcription correction nor the
accuracy of an automatic German reader. Even swapping the two equality
patch pairs within each list left the joint method at 8/8. The local
method fell to 7/8. On 55 and 57 both equalities literally read `a=b`.

On a separate [prime-marked control](../../../edition/pages/p109.md),
independent matching got two of three and distinct positions gave
three of three. Order alone gave three. The primes are visible in the
photograph. They can leak into nearby patches.

**For Alice.** When a proposed correction depends on an equality,
show the defining template and ask the reader to mark the repeated
parameter before proposing a letter. Next test whether the result of
one substitution is the next premise, as on 102. Include unrelated
neighboring rules and let the reader reject the link. A wrong template
can confidently move the change to the wrong place.

## Reproduce

[Plan and follow-up](plan.md) · [Term locations](points.tsv) ·
[Template locations](template.tsv) · [Worker H113](../../../notes/NOTEBOOK.md)
through `f99f1a49`. See [151](../151-instructions/README.md) for the
two-width matcher. Here the similarity is averaged over both directions.
This uses the same development photos allowed by [150](../150-renamings/README.md). [Tests](test153.py) also
replace the hidden result similarities with missing values to check
that no score depends on them.

Use [132's environment](../132-proof-bars/README.md#reproduce) and the
original photos. From this directory run

```sh
export OPENBLAS_NUM_THREADS=1
python -B score153.py
python -B controls153.py
python -B test153.py
```
