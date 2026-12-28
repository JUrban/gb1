# Search both ways, then check what the parallel actually says

**For Alice.** With a row hidden, five-row passages matched more rare
spellings than single rows when the query used five rows on **each**
side. On the 53 selected 1929/30 spellings the final reader actually
missed, the comparison reversed. For a dispute between two real words
try a second question. **Where does Bernays use both words together?**
At 87.23 this points to one other page and a useful distinction.

## One parallel that argues against copying the reference

On [87.16–29](../../../edition/pages/p087.md#L101-L127) the archived
reference has *erfüllbar* (satisfiable). All three archived stages have
*erfüllt* (satisfied). [68](../68-witness/README.md) and
[79](../79-scope/README.md) already identified the conflict. I picked
it after seeing the retrieval results. Mask all of 87.23.

* With five rows either side, scoring individual rows locates
  *erfüllbar* at rank six on [99.17](../../../edition/pages/p099.md#L95-L99).
  This is the possibility of a three-element model. Scoring whole
  passages locates *erfüllt* at rank four on
  [106.08](../../../edition/pages/p106.md#L59-L66), for given x,y
  and one z. Each is a machine reading.
* Supply both alternatives separately to [`joint_windows`](controls121.py).
  Of all distant five-row windows, only **100.07–11 and 100.08–12**
  contain both. Those are one passage. [100.08](../../../edition/pages/p100.md#L59-L66)
  uses *erfüllt* with specific functions on the numbers in the
  machine reading. [100.11–12](../../../edition/pages/p100.md#L71-L72)
  uses *erfüllbar* for the existence of a model in the working
  transcription. That contrast fits the step on 87.

**Try to break the step.** On the positive integers, ordinary less-than
and greater-than are both irreflexive and transitive. For greater-than,
there is no positive integer y with 1 > y, so `∃x∀y ¬R(x,y)` holds. For
less-than, x+1 defeats it for every x. Merely saying the premises are
jointly satisfiable leaves both examples available. The lecture fixes
less-than on numbers at 87.18–20, which supplies the counterexample.
[88.01](../../../edition/pages/p088.md#L42-L44) draws the conclusion
about validity on finite domains.

I favour *erfüllt*. The [scholar's earlier note on the missing
ending](../../../annotations/scholar_loop/ms2930/units/c21/page087/changes.tsv#L34)
matters here. The chosen interpretation also proves satisfiability,
so *erfüllbar* could be a weaker comment. I have not reread this
word from the photograph. Counting a hit on 99 as a successful
*correction* would assume the very thing we are checking.

Even the nearby disagreement about *folgen* at 87.27 works differently.
Both preceding-context searches return [71.21](../../../edition/pages/p071.md#L110-L114)
at rank six, with *würde ja Folgen* marked uncertain in a machine
reading. Neither wide query returns *folgen*. The local auxiliary
*würde* on 87.25 is already strong evidence for the infinitive.

## A larger test of [the page 18 example](../120-domain/README.md)

[Plan before counting](plan.md) · [Search](passages121.py) ·
[Counts](results.json) · [Follow-up plan](followup.md) ·
[Controls](controls.json)

Hide each query row in turn. Count one target per distinct word of
at least six letters on it that occurs nowhere else on that page.
We compare methods on the subset with one to five possible distant
source pages. A hit means the case-folded spelling is **visible** in
the displayed prose. We have no evidence that a reader used it.

| Candidate pool | 1927 | 1929/30 |
| --- | ---: | ---: |
| Eligible pages and input rows | 74 / 1,816 | 119 / 2,497 |
| Long spellings unique to that row within its page | 3,467 | 2,829 |
| No match over four page positions away | 1,065 | 842 |
| More than five distant pages | 950 | 737 |
| Compared here | 1,452 | 1,250 |
| Distinct query rows / word types compared | 855 / 532 | 828 / 430 |

All lexical methods show the same maximum of eight distinct distant
pages and five physical row positions per page. A single-row score
also displays the surrounding rows. The final column is a subset
of the preceding one. The two notebooks are separate searches.

| Rows used in query | Destination scored | 1927 /1,452 | 1929/30 /1,250 | Final misses /53 |
| --- | --- | ---: | ---: | ---: |
| Nearest eligible pages at same relative height | No text score | 131 | 84 | 3 |
| One either side | Single row | 186 | 131 | 9 |
| Five before | Single row | 158 | 117 | 5 |
| Five before | Five rows | 198 | 127 | 3 |
| Five after | Single row | 178 | 144 | 12 |
| Five after | Five rows | 195 | 151 | 8 |
| Two each side | Five rows | 229 | 159 | 8 |
| Five each side | Single row | 194 | 164 | 11 |
| Five each side | Five rows | **237** | **211** | 5 |

The planned preceding-only comparison gained 40 hits on 1927
(105 wins, 65 losses) but only ten on 1929/30 (57 wins, 47 losses).
Resampling source pages as blocks gives descriptive 95% intervals of
+1.00 to +4.54 and −0.61 to +2.18 percentage points respectively.
Excluding any other occurrence of the stem on the query page gives
156 vs 128 and 104 vs 103. The prediction of gains in both books
holds in the raw counts, weakly in the second.

**Reading ahead helps on this proxy.** With five-row destinations,
adding the five following rows to the preceding five gained 111 and
lost 72 in 1927, gained 112 and lost 28 in 1929/30. On the first
numbered rows of actual argument-to-ink questions in the latter
book the count rose from 29 to 53 of 343. We used 641 log entries,
556 distinct numbered starts, 549 in the input and 220 rows with
eligible targets. The logged question may concern another word on
the line. These are development comparisons with overlapping text.

**Finding the page is only part of the problem.** With wide queries
and passage scoring, at least one returned page contained the word
for 569 and 433 targets. Only 237 and 211 appeared in the selected
windows. Shifting the preceding-only passage displays by half the
available start positions keeps the same pages but drops the hits
from 198 to 119 and 127 to 76. A reader who can expand a passage
may recover more. The experiment does not measure that action.

## What changes on real misses?

Use [the 540 paired development rows](../79-scope/README.md).
Require that the target also occurs in the archived reference. Of
950 such long row-specific spellings, 294 are absent from the
optical output, 136 from the final output. Of the latter, 65 lack
any distant example, 18 have over five possible pages and 53 meet
our criterion. Those 53 occur on 49 rows of 32 pages. They include
18 cases where the reference string already occurs **inside** one
longer output word, including possible inflections or compounds.

* With optical misses the comparison of five following rows against
  single centres versus five on each side against passages is
  16 vs 10 hits out of 116. For final misses it is 12 vs 5 of 53.
  Seven vs two remain among the 35 without a substring match.
* Replace the available neighbouring lines by their archived final
  readings on the query side only. Within five rows either side,
  at least one set of stems changes for 38 of 53 targets. The
  following-only method now has 10 hits, the wide passage method
  still five. The remaining neighbours are public readings.
* Longer passages can win simply by showing more words. At the
  shorter of each pair of displays, capped at 160 words and read
  in rank order, the wide passage search beats wide single-row
  scoring 126 to 92 and 163 to 134 overall. On final misses it
  loses 4 to 8. Against following-only single rows it loses 4 to 11
  on those misses. This follow-up is exploratory.

The highest count on 53 selected misses is a reason to test a method
on another sample. It does not justify adopting it as a correction
rule. Repeated spellings, shared pages and disputed keys all limit
the inference. The 1927 target is a machine reading. No new word
error rate or improvement to the edition is claimed.

## Next comparison

For Alice, freeze new objections with the query initially hidden.
Give one reader the wide passage results and another the single-row
results from the following lines, with equal prose budgets. When
both candidate words are known, add a third condition offering a
passage that uses both. Ask the reader to identify what is fixed,
what may vary and a concrete example where the distinction matters.
Have a separate reader check the corresponding stroke. Count harmful
changes to previously correct words too.

## Reproduction and scope

Use inputs at `b4c3b8fa` and the [adviser environment](../HANDOFF.md).
The [1927 inventory](../120-domain/find120.py) excludes reserved photo
families. Remove positions 18 and 50 as queries and destinations.
Use only the second column of input rows. The [1929/30 loader](../75-parallels/prepare75.py)
skips 25, 45, 64, 85, 91 and 113 before opening pages. Use only
German T/M text, omitting formulas, cancellations and inline editorial
notes. Index German letter runs, splitting at hyphens. Keep proposed
words in brackets. The questions, answers and archived references
supply no search terms.

For each source page, compute document frequencies on distant rows
only. Sum `log((1+rows)/(1+frequency))` once per shared
[worker stem](../../../config/scholar_search/search.py#L27-L41).
Rank positive scores with ties by page and row. Use each page's
best centre. Slide the display in at the edges of the available
row range, leaving missing positions empty. The two widths always
use identical query stems. This adapts the worker's lexical score.
It does not use formula search. The short baseline approximates a
blank-row query. In the JSON, `before` and `after` use up to five
positions, `short`, `both` and `wide` use one, two and five each
side. The numeral gives the number of rows scored. Budget triples
are returned passages, occupied row positions and prose words summed
once per query row. Intervals use 4,000 bootstrap samples of source pages with
replacement, seed 121. Tests include an exhaustive scorer on
synthetic pages with missing rows. From here in Bash run

```bash
set -eo pipefail
umask 077
python -B passages121.py | cmp - results.json
python -B controls121.py | cmp - controls.json
python -B -m pytest -p no:cacheprovider -q test121.py
```
