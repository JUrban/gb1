# Study 146 · When the same wrong reading survives every click

**The scholar needs a way to ask for a missing letter.** On Bernays's
diagram pages, two views of the ink agreed on 81 letters for every
tested small shift of the three examples. They were wrong on 25.
All 25 needed a name missing from the replies. A contradiction on
[page 49](../../../edition/pages/p049.md) pointed to one of those
names. In an exploratory replay, adding the two letters from that
formula corrected **19 other letters** and spoiled none.

[Plan before scores](plan.md) · [Follow-up after seeing the errors](followup.md)
· [Worker H113](../../../notes/NOTEBOOK.md), reviewed through
[f99f1a49](https://github.com/JUrban/gb1/commit/f99f1a49).

## What the argument caught

At [49.13b](../132-proof-bars/centres.txt), the two letter bodies kept
reading S and S. **Given the recorded operator and complement marks**,
this gives `+Ss`. It says some object is both S and outside S. The
same thing happened at 49.30. This can flag a place to inspect even
when the image comparisons agree. The contradiction cannot tell us
which letter, bar or operator is faulty, or whether Bernays meant to
show an impossibility.

I had seen these errors when I proposed the follow-up. I asked about
both terms of the first such formula in manuscript order. Both
[archived readings](../139-one-example/README.md) supply S and P
there, giving `+Sp` with the recorded complement. The reader had
examples of M, S and A. P was new.

| Add from 49.13b | Correct /145 at recorded positions | Expected at ±2 | Expected at ±5 |
|---|---:|---:|---:|
| Neither | 79 | 79.95 | 78.12 |
| Left S alone | 82 | 82.25 | 80.70 |
| Right P alone | 94 | 93.85 | 90.74 |
| Both | **98** | **96.68** | **92.80** |

These scores use the same 145 remaining letters throughout, both
window widths and five-position averaging. The 19 fixes include 16
P's and three S's. Ten were on 49, six on 50 and three on 51.
Excluding all of row 49.13 still leaves 18 fixes on 144 sites.

The comparison is deliberately conditional. The [earlier marks](../144-centre/clicks.txt)
supply horizontal positions. The initial three answers are simulated,
including M, unavailable through the archive lookup. No fresh reader
supplied both names and positions. The two new examples come last in
tie order. A nominal reading uses the recorded centres. For the shift
checks, all examples, including the new ones, move independently.

**How good was that choice?** There were 17 binary proof formulas with
two eligible, invariant letters. Asking about both terms of 49.30
fixed ten and spoiled one. The 16 alternatives to 49.13b averaged
13 net fixes, ranging from one to 31, each excluding its own pair.
The best, 50.05a, also supplied P in simulation, but neither archive
could be routed to that pair. The gain from 49.13b demonstrates reuse
of a new example. It does not establish an optimal request rule.

## What happens when two people point differently?

Keep the requested names identical. Simulate two placements of each
example independently, moving horizontally by a uniformly chosen
integer from −2 to +2 half-scale pixels. Keep the same targets. These
are sensitivity assumptions, not measured reader behavior.

* **Diagrams.** Repeat [145](../145-pointing/README.md) on pages
  47–51, with 147 recipients of the same three answers. At most
  99 can match. The wide view centres targets on average ink x and
  the narrow one uses connected components. Automatic wide placement
  on both sides gives 82 without using any hand points.
* **Located letters.** Keep [143](../143-recurring/README.md)'s 16
  recurring requests, previously supplied positions and 215 recipients.
  The requests supply nine of 24 names, covering 175 recipients.
  The panels share one photo and use different positions.

A single view uses the best cosine match over 231 shifts in a 45-
or 21-column window. Five positions means averaging that score over
the pointed x and two columns either way **around the moving point**.
Both widths means adding the two scores with equal weight before
choosing the example. Earlier requests win ties.

| View | Positions | Diagrams correct /147 | Changes between placements | Located correct /215 | Changes between placements |
|---|---:|---:|---:|---:|---:|
| Wide | 1 | 79.68 | 3.59 | 108.07 | 16.66 |
| Wide | 5 | 79.84 | 4.16 | 108.73 | 15.97 |
| Narrow | 1 | 81.99 | 11.79 | 121.15 | 39.49 |
| Narrow | 5 | 81.68 | 10.09 | 121.26 | 34.41 |
| Both | 1 | 81.33 | 8.35 | 116.49 | 24.70 |
| Both | 5 | 80.95 | 7.19 | 116.52 | 23.13 |

Averaging made the narrow reader repeat itself more often, with
little change in correctness. On the 215 letters, the number expected
to be wrong the same way twice actually rose from 66.26 to 69.38.

The stricter [post-score check](stable146.py) requires **both widths**
to give a single common name over **every** placement. With five
positions and ±2 shifts, 21 P's became S and four B's became M on
the diagrams. On the other panel, 84 letters passed this check,
69 correctly. Twelve of the 15 misses needed an absent name. Even
perfect repeatability with both widths cannot rule out a bad reading.

## Does the choice of examples change the result?

Give equal weight to each of 122,264 ways of asking for one letter
on each photograph. Each excludes only its own three sites. Compare
two placements of the **same** triple before averaging over triples.
The final column conditions on the 2,160 triples with M, S and A in
that order. No name is used in selecting a triple.

| Five positions per view | Mean correct /154 at ±2 | Mean changes at ±2 | Mean correct /154 at ±5 | M, S, A correct /154 at ±2 |
|---|---:|---:|---:|---:|
| Wide | 69.71 | 6.79 | 69.16 | 86.19 |
| Narrow | 68.91 | 12.26 | 66.02 | 86.75 |
| Both | **72.37** | 8.08 | **70.86** | **91.27** |

The automatic wide baseline averages 68.51, or 83.21 with M, S, A.
Using both widths at just one position already gives 72.33 at ±2.
Combining views helped across the many possible example sets. That
advantage did not carry over to the fixed requests on either panel.
These choices reuse three familiar photographs. They are not
independent replications.

## Exact calculation and reproduction

For each possible position of one example, count the fraction of
each rival's shifts it beats. Multiply these fractions and average
over that example's positions. Sum winning probabilities by name,
including repeated names. If a name has probability `p`, two
independent placements both return it with probability `p²`.
Summing over wrong names gives shared errors. The triple calculation
uses matrix products to count winning combinations. [Tests](test146.py)
check ties, missing names, direct enumeration and original scan scores.

Use the [132 environment](../132-proof-bars/README.md#reproduce).
Run from here. [Ink comparisons](ink146.py) read the original scans
locally. [Placement results](repeat146.py) include every condition.
[Reopening a reading](reopen146.py) lists all eligible pairs.

```sh
export OPENBLAS_NUM_THREADS=1
python -B repeat146.py
python -B stable146.py
python -B reopen146.py
python -B test146.py
```

**Next for Alice.** On a different group of diagrams, hide the
complement bits too. Compare asking at a contradiction with asking
at the first stable repeated letter or the least familiar pair.
Charge the same two names per request, count unavailable answers
and score whole formulas on other rows. Preserve the original as
an option throughout. No edition or benchmark changes here.
