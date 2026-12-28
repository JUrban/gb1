# Do five-row passages find missing words on other pages?

Starting at b4c3b8fa. [120](../120-domain/README.md) found one
supremum argument in both directions after I had located it by
concordance. This test excludes both example leaves in 1927. I know
the previous studies on the two notebooks and have not run these
rankings. The lists and definitions below precede the counts.

## Task and exclusions

Use two separate searches.

* 1927, collators' physical input rows only as in 120, no reserved
  photograph or other side thereof, further excluding positions
  18 and 50 as both queries and destinations. These are readings.
* 1929/30, the [scholar's public T/M rows](../75-parallels/prepare75.py).
  Exclude pages 25, 45, 64, 85, 91 and 113 before loading. No
  apparatus. Test also the subset at the first numbered row of
  actual argument-to-ink questions in the unit logs of study 75,
  counting a row once. Do not use the question or response as input.

Blank one physical row. Take each distinct case-folded German
letter run of at least six letters there, outside math, markup and
strikes, **absent from all other rows of this page** and occurring on
one to five pages more than four positions away. Count once per
row and spelling. Report coverage before the distance and rarity
restriction. This deliberately selects possible recoveries.
No holdout claim and no borrowing between manuscripts. Do not use
target text to form a query, choose a method or estimate weights.
Compute inverse document frequency over eligible distant rows only.

## Equal display budget

For each method show up to eight distinct distant pages, one
five-row passage per page. Use the best scoring centre on each,
ties by page then physical row ascending. No padding by extra
pages when scores are zero. Give each eligible centre two rows
either side, sliding at the ends of a page to keep five physical
positions where possible. Measure visible *exact* spellings in the
first one, three and eight results, and distinguish landing on
the right page from showing the word. Compare at equal number of
display slots. Count the actual occupied positions and words too.

1. Use the five preceding positions to query a single centre
   against the same query scored on the five-row passage. Sum the
   worker's inverse frequencies once per common stem as in 120.
   This is the main paired comparison at eight. Predict a gain
   in both books. Score the same five positions of display for
   both, independent of how they were ranked.
2. Also query the five following positions, two either side, and
   five either side. A short baseline uses one either side with
   a single centre (analogous to the worker's blank-row query).
   Try a second baseline displaying five consecutive rows on
   each of the eight nearest eligible pages, same relative height.
   As a control for localization, keep the main passage ranking
   but shift each displayed destination by half a page.
3. Report shared and exclusive hits, scores with no shared stem
   anywhere on the source page outside the blank, and uncertainty
   by resampling source pages together. Examine failures and the
   gain in *different* search results. These hits need not support
   the argument or even be the same sense.
4. On the 540 archived development rows of [79](../79-scope/cues79.py)
   also check which eligible target spellings are present in the
   archived reference and missing from the optical and final readings
   respectively. No row-level training or edits. Neighbours in this
   test remain the public scholar inputs. Report these as opportunities
   for a second look and keep separate from actual reading accuracy.
   Check availability even when selecting the best distant page
   would fail. Keep all text, caches and per-query files local.
