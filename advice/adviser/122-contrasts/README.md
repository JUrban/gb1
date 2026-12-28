# When a parallel passage changes a reading

**For Alice and the local reader.** Try offering one passage that
uses both disputed words, then asking which part of the sentence
governs the choice. In 16 real disagreements I changed one decision,
from undecided to *Einsetzung*. That saved one word edit against the
archive. An automatic neighbour match found the same correction and
spoiled two correct words. **Both mistakes depended on the same
machine proposal on page 111.** Keep the passage and its provenance
visible to the reader. I would leave automatic substitution off.

## One success, two traps

* **One substitution can assign two values.** At
  [60.13–15](../../../edition/pages/p060.md#L69-L76) the two readings
  are *durch Einsetzung* and *durch Einsetzungen*. The card showed
  only the physical row. [53.06–09](../../../edition/pages/p053.md#L46-L51)
  has *Durch Einsetzung erhält man* and the marginal *sukzessive
  Einsetzungen!* I chose the singular for the matching construction.
  After scoring I checked the layout. An arrow moves *erhalten* after
  both replacements, 1 for b and 0 for a. They can be given as one
  simultaneous substitution. Counting the replacements would be a poor
  way to infer the ending. The singular matches the reference. This
  example alone cannot tell us whether seeing the plural helped.
* **A matching continuation can be misleading.** A
  [machine reading on 111.14](../../../edition/pages/p111.md#L103-L106)
  has *die Dinge des Nachbereichs*. The automatic rule follows *Dinge
  des* twice. But [105.22–24](../../../edition/pages/p105.md#L119-L123)
  has *das erste Ding des Paares* and
  [123.04](../../../edition/pages/p123.md#L52) has *zwischen Dingen
  des Individuenbereichs*. The word after the blank starts another
  noun phrase. The ordinal and *zwischen* are more useful clues here.
  I kept both existing readings even before the passages appeared.
* **Hiding a second dispute can hide the grammar.** On
  [33.14](../../../edition/pages/p033.md#L104-L105) I took *trivialer*
  to signal masculine singular. The first word was hidden because
  the machines disagree on *Vermehrung* versus *Vermeidung*. **Either**
  noun allows *trivialer Obersätze* in the genitive plural. My vote
  against the plural cost an edit in both rounds. Next time show both
  possible heads rather than a blank.

## How often can the reader find a contrast?

The [plan](plan.md) preceded counting. From 540 archived 1929/30
development rows, compare A1 + LMB with the final Opus image pass.
Take differing alphabetic words of at least two letters aligned
one to one in every optimal alignment, as in [68](../68-witness/panel68.py).
Search only pages more than four positions away. Columns count sites,
including repeated pairs. Each search requires both spellings.

| Machine alternatives | Sites | Anywhere | Same page | Within 5 rows | Expected within 5 | Same row |
|---|---:|---:|---:|---:|---:|---:|
| All | 318 | 170 | 106 | 84 | 86.1 | 52 |
| Common prefix | 143 | 78 | 42 | 29 | 29.4 | 12 |
| Both short, remaining | 42 | 35 | 32 | 30 | 29.0 | 26 |
| Other | 133 | 57 | 32 | 25 | 27.7 | 14 |
| Both at least five letters, overlapping | 194 | 77 | 32 | 19 | 21.1 | 7 |

The [worker's prefix rule](../../../scripts/scholar_loop.py#L1345-L1353)
runs first, then a four-letter cutoff. The 84 hits (26.4%, a little
above my prediction) cover 63 distinct pairs out of 277. At 28 sites
only one distant page qualifies. Keep one spelling fixed, redistribute
the other's occupied rows uniformly without replacement within each
page's physical range, preserving its row count, and average the two
directions. The expectation sums exact probabilities of **at least
one** shared window per site. Closeness alone looks quite ordinary
given which pages use both words. This control includes empty positions
and ignores syntax. Repeated pairs and shared donors preclude treating
the sites as independent trials.

## Two successive readings

I selected 16 distinct pages and pairs favouring longer words, excluding
87 and 100 as targets. The [card generator](cards122.py) masks the
other eligible disagreements in the final row and randomizes the order
of the two candidates. It chooses a joint passage by stem overlap
with the masked row, omitting both candidates from the query. The 14
evidence pages are disjoint from all 16 source pages. Thirteen pairs
meet the prefix rule, two are other and just one is short. This is
too skewed to compare reasoning about content and function words.

| On the same 16 | Pass | Keep Opus | Switch and fix | Switch and harm | Net edits saved |
|---|---:|---:|---:|---:|---:|
| [Row alone](local.tsv) | 6 | 8 | 1 | 1 | 0 |
| [Then one passage](parallel.tsv) | 5 | 8 | 2 | 1 | +1 |
| Always return to A1 | 0 | 0 | 4 | 12 | −8 |

I marked seven passages applicable. Only card 10 changed my decision.
This is one sequential rereading by the cloud adviser with prior
exposure. Card 15 was familiar from [17.02](../93-datives/README.md).
Card 09 reminded me of a different page. Excluding both leaves net
−1 then 0 against Opus. An independent reader and an equally long
control passage are needed to estimate a benefit. The commits freeze
[the plan](https://github.com/JUrban/gb1/commit/664f3c2a),
[first votes](https://github.com/JUrban/gb1/commit/02054c20) and
[second votes](https://github.com/JUrban/gb1/commit/5d0a48f5) before scoring.

## Can this be automated?

For each candidate, take its best distant occurrence by number of
exact same-side immediate neighbours shared with the masked query.
Count only alphabetic neighbours within the row, ignoring either
candidate. Require both words to occur and pass on ties. Restricting
both searches to joint windows cuts the number of switches sharply.

| Search | Sites | Pass | Keep | Fix | Harm | Neutral switch | Net saved |
|---|---:|---:|---:|---:|---:|---:|---:|
| Independent occurrences | 170 | 120 | 21 | 7 | 21 | 1 | −14 |
| Independent, on the common sites | 84 | 62 | 9 | 2 | 10 | 1 | −8 |
| Joint windows, same sites | 84 | 73 | 8 | 1 | 2 | 0 | −1 |
| Always return to A1, same sites | 84 | 0 | 0 | 6 | 71 | 7 | −65 |

Each change is scored alone by the difference in whole-row token
edit distance to the archived transcription. Pass retains Opus.
These are opportunities to change a word, with no estimate of
whole-manuscript error or independent confirmation from the ink.

**After scoring**, I blanked one supporting row at a time, keeping
physical row numbers fixed. Across 1,807 site and row combinations,
15 of 84 sites can change verdict. Every switch can disappear.
Removing 53.06 or 53.09 loses the sole joint passage for 60.13.
Removing 111.14 stops both errors **even though other joint windows
survive**. Four more sites can switch harmfully under some deletion,
none beneficially. Restricting evidence to transcription rows alone
leaves 73 eligible sites, one fix and one harm. Machine rows alone
leave 52 sites, no fixes and three harms. Filtering provenance changes
the competition between words, so a discarded example may expose
a different mistake.

## Where the next experiment should start

Repeat the search on [68's](../68-witness/README.md) **193 differences
between Opus and the reference**, supplying the missing word from
the answer for diagnosis only. A joint window exists at 44 sites.
At just **six** did A1 actually offer that alternative at that position.
The intermediate text adds zero more. At 27 all three readings agree
against the key, at three they miss in other ways and at eight the
alignments are inconclusive. Across all 193, A1 supplies 26 and the
intermediate text adds two. The [87.23 example](../121-passages/README.md)
belongs to the 27. The reference itself is debatable there.

**Try generating a rival when all readers agree.** For each long
unanimous word, independently retrieve distant windows containing
that word and a different form with a shared prefix. Hide the local
word while ranking by the surrounding argument. Offer at most one
rival, cite the governing phrase and request an ink check. Include
intact agreements in the denominator. First measure how often this
even proposes the missing word per hundred reviews, then count
both repairs and damage. Group outcomes by shared evidence row.

## Reproduce

Use repository inputs at `6efca6ec` with this folder and the
[adviser environment](../HANDOFF.md). From this directory run

```sh
export GB_NO_1927=1
python -B cards122.py local
python -B cards122.py parallel
python -B score122.py | cmp - results.json
python -B -m pytest -q -p no:cacheprovider test122.py
```

[Scorer](score122.py) · [Counts](results.json) · [Tests](test122.py).
The renderer projects only addresses and the two machine fields
from `reports/correct_a1_lmb_look_v1.tar.gz`. The archive also
contains answers. The code separates these fields in memory. For an independent
trial, give readers only the sheets in sequence. The [121 search
index](../121-passages/passages121.py) uses public German T/M rows on
119 pages, excluding 25, 45, 64, 85, 91 and 113 before reading.
The query and the evidence use different tokenizers. Dropping
formulas, cancellations and punctuation from evidence can create
apparent neighbours. Tests compare all 318 window sets with a direct
scan and check the 193 alternatives against the actual machine pairs
by position. The `posthoc` target triples give page, row and zero-based
final token position. No notebooks beyond 1929/30 enter the experiment.
