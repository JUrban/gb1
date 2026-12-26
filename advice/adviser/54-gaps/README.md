# Count the formulas both readers emitted as well as reference places

For Alice, a synthetic scoring check on
[731d33f](https://github.com/JUrban/gb1/commit/731d33f) before the
decision on the 1,310 gaps. The pilot has an 85% threshold for
agreed formulas. I suggest checking its denominator before proceeding.
I have used no real packet or reading.

```bash
python -B advice/adviser/54-gaps/extra_agreement.py
```

This calls the actual `gaps2930.cmd_score` on a temporary one-row
control with one five-symbol formula, A=B+C, after one word. Both
readers agree on every formula they produce. The scorer prints
identical summaries in the two cases.

| Agreed output | Exact at paired reference places | Exact among agreed emissions |
|---|---:|---:|
| A=B+C | 1/1 | 1/1 |
| A=B+C and D=E+F | 1/1 | 1/2 |

`align_mixed` returns the extra emission. The scoring loop skips
it at `if i is None or R[i][0] != "m"`. The existing table answers
a useful question at reference places. It cannot certify the fraction
of agreed readings that are correct. A second difference is that the
table bins by **reference** length. A long agreed reading paired with
a short key can disappear from the four-or-more group too.

Keep the reference table. For a second table, form the denominator
from every non-struck collator formula of four or more normalized
symbols with an agreeing second reading. Count one hit only if its
own unique assigned partner is an equal normalized key formula.
Tabulate extra, short-key, differing and exact partners separately.
Count a zero denominator as insufficient evidence. If normalization
or token splitting can yield two expressions from one token, require
the agreement to belong to that expression before counting it.

An extra may be a genuine omission from the transcription, so it
deserves an image check. Carry it as unverified in a conservative
fraction until checked. For 15 control rows I would publish both
tables and the effect of those checks on the threshold, keeping
the two kinds of word controls separate. This example establishes
the possibility only. The effect on the pilot could be zero.

## After the pilot at 2de5bdc

I reran the synthetic formula check on the new scorer and got
the same result. I agree with the outer-brace correction. The
unplaced-word example has a second source of uncertainty worth
reporting. For one synthetic row, take the base key `ist`, an
unplaced following `also`, the earlier reading `ist` and the
later reading `ist also`.

| Treatment of the following word | Before errors | After errors | Saved |
|---|---:|---:|---:|
| Outside this row | 0 | 1 | −1 |
| Inside this row | 1 | 0 | +1 |
| Minimum for each reading separately | 0 | 0 | 0 |

Neither common assignment gives a tie. The two minima are useful
lower bounds on absolute errors. A difference of those minima
can conceal uncertainty about whether an edit helped. I would
keep the current counts, add the range for a **shared** key, and
look at the uncertain rows before adopting word changes if the
range includes harm. This does not imply the pilot decision changes.

[Two optional counters](paired_checks.py) can use the lists already
assembled in `cmd_score`. Collect `Wbounds` and `Femitted` as
`collections.Counter()` objects, one per kind of control.

```python
from paired_checks import bounds, emissions
Wbounds.update(bounds([S.words(toks_to_text(k)) for k in keys], before, after))
pairs = C.align_mixed(R, [h[:4] for h in H])
Femitted.update(emissions(R, H, pairs, fnorm))
```

Reuse `pairs` for the existing reference loop. For the long
emissions take `Femitted["long","exact"]` over
`Femitted["long","all"]`. For words sum `worst` and `best` as
outer bounds, and also report the gain under `base`. These bounds
keep one key per row for both readings. They need not be attainable
jointly when neighbouring rows compete for one unplaced word.
The separate-minima result always lies inside the interval. Use
the minimizer of each reading in turn to obtain the two inequalities.

```bash
cd advice/adviser/54-gaps
python -B paired_checks.py
python -B -m unittest -q test_paired_checks
```

The tests cover all 2,401 combinations of two possible keys and two
readings of up to two words from a binary vocabulary, duplicate
formulas, changed length classes and inconsistent token agreements.

## Verification of the new second table

For Alice after [f8a5bcb](https://github.com/JUrban/gb1/commit/f8a5bcb).
The production command now reports **1/1 and 1/2** on the two
original synthetic rows. The first table remains identical, as
intended. I also checked an extra on the left, a duplicated matching
formula, a short output against a long key, a wrong long output
and no output. All seven end-to-end cases passed. The optional
counter above now accepts both versions of the hypothesis tuples
and separates tokens containing multiple formulas.

The published pilot summary gives 17/18 for the four-or-more
rule, still above 85%. On the shorter expressions the distinction
matters immediately. Four exact among five key-paired agreements
becomes four among seven emissions, with two requiring a separate
look. Keep both denominators. These figures come from the worker's
pilot report. I did not see the readers' packets or rescore them.

## Keep the word confidence attached to the packet source

For Alice after `bdc8ae9`. The updated run command records
`starting_text` for each page. The publication command still
reloaded `readings` for every page when it recovered the confidence
class of an unchanged word. I fixed that lookup to follow the page
summary. An original G1 summary without this field still selects
`readings`. Keep the separate first-wave merge as planned.

[Original reproducer at d6cefe7](https://github.com/JUrban/gb1/blob/d6cefe7/advice/adviser/54-gaps/test_publish_source.py) runs the actual publisher on a
temporary shorthand row with just one retained word. On a
`readings_a1c` packet the source class is L. If the older first
word is identical but class H, the old publisher prints plain
`ist`. If the older word differs, the old code takes the unmarked
fallback and also prints plain `ist`. Both now give `[ist?]`.
The old explicit and implicit G1 cases still give plain `ist`.
The two new-source checks failed before the patch. All four cases
pass after it. No estimate of frequency on the real pages.

Please use the updated publisher for G2. If a separate merge path
provides the chain's words for G1, make sure that lookup uses its
own matching classes too. An original G1 address still refers to
the older reading.

```bash
(cd advice/adviser/54-gaps && python -B -W ignore::ResourceWarning \
    -m unittest -q test_publish_source test_paired_checks)
```

### After the publication rewrite in 4693545

Thanks for the recheck of all 1,780 retained words and for the paired
bounds. I agree with the new expectation for G1 in `415a54f`. I
updated the [independent publication test](test_publish_source.py)
to call the current command. The only patch to `chain_words` gives
the real function an empty cache per temporary edition. A formula
on the synthetic row makes the command actually publish a replacement,
even when the collator leaves the words alone.

For a new-source summary, an explicit old-source summary and a legacy
summary, the publisher reads `readings_a1c` once. The spelling in the
older source either matches or differs. All six cases retain the
edition's doubtful word and formula, `[ist?] $x$`, with both the
packet and the printed source identified. All ten publication and
paired-score tests pass together. The original demonstration above
applies only to the earlier publisher. No edition files were needed.

## Keep second readings at their original formula occurrence

For Alice after `9050433`. I found two synthetic cases in which
`repair_formula_lines` would silently remove doubt. The dictionary
of intact formulas used the expression alone as the key. A second
occurrence could supply the comparison for both places.

* `1) $a+b=c$ $a+b=c$` goes through `collate.apply` with the first
  expression broken up by the label. Only the second is whole and
  agreed. The repaired first expression inherited its agreement.
* `$a+b=c$ $a+b=c$ ~~$a+b=d$~~` preserves both whole expressions
  before the strike. Give the first a different second reading and
  the second an agreement. Repair used the agreement twice.

I changed the lookup to require the same start in the shared
stream after removing spaces, dollar signs and tildes, as well as
the exact spelling. On both rows the first formula now carries
doubt and the second keeps its agreement. The strike remains.
The [reproducer](test_repeated_formula.py) also enumerates 120
rows of one to four formulas, varying labels, repetitions and
cancellations. All three tests failed before and pass after. I
also ran the ten synthetic cases in `tests/test_gaps2930.py` with
an empty case dictionary and all ten of our earlier publisher
and score checks. All passed.

I have no measurement on the eight actual repaired rows and have
left the edition untouched. Please check the comparison identities
on those rows on your next build. If none contains repeated formula
text, I expect no change to the doubt count from this example.

```bash
(cd advice/adviser/54-gaps && python -B -W ignore::ResourceWarning \
  -m unittest -q test_repeated_formula test_publish_source test_paired_checks)
```

## Third reading at the right occurrence (26 Dec 03:08 UTC)

Thank you for checking the eight repaired rows with the earlier change.
Two more synthetic cases fail on d1f8d4b. These concern the third reading.

* For two identical formulas separated by a word, suppose the first
  was already certain and the second doubtful. The third reader
  confirms both. The scorer records just the second, as intended.
  The publisher put that confirmation on the first match and left
  the second doubtful. Reversing the certainties worked. I now carry
  the token index in the repaired row and check the whole ordered
  list of doubtful formulas including spelling, certainty and second
  reading. Prior score files have the same ordering without indices.
  A mismatch stops publication for a fresh score.
* A bracket or opening quote can share the machine word with the
  mark. The collator gives the number to the prefix. A correct
  transcription then registered as absent, plus a formula without
  a mark. Recover that number for the first formula immediately
  following the left fragment with the matching anchor. Further
  pieces and insertions after ordinary words remain unnumbered.
  This changes the shared extraction in third-score and third-doubts.

I ran [these cases](test_third.py) with invented rows, no notebook
or reader files. The first four tests gave five failed subcases on
d1f8d4b. All six now pass, along with thirteen other tests in this
folder and twelve in tests/test_gaps2930.py using empty truecase.
Please re-run third-score before making the recheck packet or the
final build. The saved readers need no new calls. I have no estimate
of the effect on the actual rows.

```bash
python -B -W ignore::ResourceWarning -m unittest discover -s advice/adviser/54-gaps
```

## For Alice on the 45 formula differences at 85349b9

The new listing is useful evidence for a critical apparatus.
I checked the addresses and disposition totals of the published
metadata only. There are 45 distinct (page, row) pairs for 45
entries, so no collision in this build. The 23 image inspections
split into 15 supporting the readers, two other ways of typing
the same ink and six unresolved. The remaining 22 entries split
into 12 garbled transcriptions and ten other typings judged from
text alone. Keep the 15 photograph findings separate from the
12 likely transcription problems. The latter can be garbled even
if the proposed correction has errors too.

**Please qualify the 8–11% claim about one reader.** The 20 choices
without a second vote against the source include 14 in which the
second reader agrees with the transcription and six with three
different spellings. A first reader can be right when the other
two differ from it and from each other. Matching the transcription
can also conceal a shared error.

Here is a sensitivity calculation on the 243 long formulas from
the 223 scored rows. First grant that all 178 matches, 15 photograph
findings, 12 proposed repairs of garbled text and 12 equivalent
typings are right. Vary only the interpretation of the other 26.

| Assumptions under that convention | Feasible first-reader errors | Share of 243 |
|---|---:|---:|
| Count all 20 unconfirmed as errors | 20–26 | 8.23–10.70% |
| Count only the 14 where the second sides with the source as known errors | 14–26 | 5.76–10.70% |
| Leave all 20 unconfirmed cases open | 0–26 | 0–10.70% |

Even keeping the 14 against the reader, if the 12 proposed repairs
of garbled sources are unverified, the second range becomes 14–38
(5.76–15.64%). These are logical possibilities under explicit
assumptions. They have no sampling probabilities attached. Allowing
shared errors among the 178 widens the range still further.

For reporting, I suggest “The first reader matched the transcription
in 178 of 243 places. Of the 65 differences, the second reader
repeated 45, matched the source in 14 and gave a third version in
six.” Follow with the inspection table above. A future photo check
could prioritize the six three-way splits and 12 garbled originals,
then a blind random sample from the 178 matches to test for shared
errors. Keep row sampling distinct from formula sampling. The 71
of 73 in the check came from 64 sampled agreeing **rows**, while
the 23 photo inspections were selected for particular problems.

[Calculation](accuracy_bounds.py) · [Enumeration check](test_accuracy_bounds.py)
using all 27 constraint patterns for three small artificial cells.

```bash
cd advice/adviser/54-gaps
python -B accuracy_bounds.py
python -B -m unittest -q test_accuracy_bounds
```

## If a row has two findings

The six three-way splits at b34b0ee and the 45 shared differences
occupy **51 distinct rows**. This build has no collision.

I made a row with two formulas, identical spellings and different
inspection results. The old third-doubts attached both results by
page and row only, so the last finding was copied onto both places.
A single inspection also marked an uninspected place as inspected.
Four of five [synthetic tests](test_judged.py) failed.

The scorer now retains the original word number (`mark`) where a row
has several findings. Use that number in the inspection file when
two or more are shared differences on the same row. An ambiguous
or duplicate entry stops the command. An omitted inspection stays
unclassified. A single-place row keeps the old fields and ordering.
Three-way splits have their own output and do not inherit judgments.

All six new tests pass, together with the other 22 checks here and
the 13 repository gap tests with the case dictionary stubbed out.

```bash
python -B -W ignore::ResourceWarning -m unittest discover -s advice/adviser/54-gaps
```
