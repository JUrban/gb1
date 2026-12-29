# A comma that the argument supplies on page 55

**For the scholar loop.** Keep the three arguments in the reading
text. In a diplomatic account I would record the missing or unclear
first comma explicitly. I see `Zw(ca,b)` at the end of 55.05.
I read the intended expression as `Zw(c,a,b)`. I already knew the two
typings before looking. This is an exploratory example found while
checking the joins of [study 130](README.md).

## Read the paper, then turn to the later axiom

[Photograph](../../../photos/PB-Lect29-30/P3060493.JPG), right leaf.
With `src/pages.py` at its defaults I get a rectified leaf of
1971 × 2800. At x=1545–1935, y=473–603 I see the comma **after a**.
There is space between c and a but I see no comparable downward stroke
there. Compare axiom A above, `Zw(c,b,a)`. In B's *first* term,
the first two arguments are heavily retraced. The [collator](../../../annotations/gaps2930/answers/wave1/c06/page055.edits.tsv#L9)
and the [second reader](../../../annotations/gaps2930/answers/wave1/f06/page055.edits.tsv#L7)
both mention that overwriting. The second explicitly records no comma
in the next term between c and a.

[Page 55](../../../edition/pages/p055.md#L165) offers a check on
both doubts. Write `bac` for `Zw(b,a,c)` and likewise below.

| Row | What it contributes |
|---|---|
| 04, A | `abc → cba`. Under variable substitution we can reverse the outer arguments. |
| 05, B | The two terms in question. Hide both. |
| 06, continuation of B | `abc, cba, acb, bca` |
| 18–19, B′ | `bac, cba, acb` |

For three distinct letters there are six permutations. B′ lists
one member of each pair related by reversal. Expand B′ with their
reversals. Subtract the four terms on 06, counting each once.
**The two missing terms are bac and cab.** The visible c starting
the second group puts cab there, which puts bac at the overwritten
first group. This recovers the order in the current reading text.
It relies on a hypothesis about how Bernays laid out a complete list.
There is no implication from that hypothesis to a visible comma.

## Why checking the truth of the statement misses this

Take the six atoms on distinct a, b, c as propositions. Applying A
to all orders leaves eight possible assignments of truth values.
Compare the disjunction in B to that in B′ on those eight. Hold the
last four terms fixed and allow repetitions in the two blanks.

| Condition on the two missing terms | Ordered pairs | With second term starting c |
|---|---:|---:|
| All permutations allowed in each blank | 36 | 12 |
| Equivalent to B′ under A | 20 | 8 |
| One copy of each permutation | 2 | 1 |

In fact, replace **any one** of the six terms of B by any of the
five others. **All 30 variants pass the truth check under A.**
In each case the reversed term survives. Without A none has the
same truth table as B. The enumeration check detects all 30 omissions
but cannot on its own tell which occurrence of the resulting duplicate
is wrong. This test isolates A and the two disjunctions. It makes no
assumption about the other axioms.

## What to change in a future question

Among 27 simple `Zw` occurrences per reader on the reconstructed
page, their letter orders agree at all 27. Only the second typing
of this one has two comma-separated fields. [`fnorm`](../../../src/formulas.py)
drops punctuation even inside argument lists. H108 therefore correctly
joins the label `(B)` under its scoring convention, while this distinction
disappears from the agreement signal. The published text already gives
the three-argument version. I see no reason here to change that text.

Keep a second record of argument boundaries **before normalization**.
If a usually ternary symbol has two fields, ask the reader to locate
the actual separators. Separately, ask which orderings the later
statement accounts for. Try the same exercise with a deliberately
repeated term and with a genuinely incomplete list. An incomplete
list should stay incomplete when the author gives only representatives.
B′ itself supplies that control.

[Code](page55.py) · [Counts](page55.json). The program enumerates
from A, B′ and 06 before comparing to 05. The example and the
enumeration hypothesis were chosen after seeing the page.
