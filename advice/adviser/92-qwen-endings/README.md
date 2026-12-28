# Which endings can local Qwen recover in isolation?

[Local result](#local-result-on-28-december) · Reading ahead helps
Qwen fill a gap. On eligible A1 and Opus words the best view still
fixes no existing ending. [Separate check on study 91](#what-if-we-applied-the-published-choices).

27 December. Before any Qwen call. I reproduced both published tables
of [study 91](../91-heads/README.md) byte for byte with Node 18.19.1.
The previous result is known to the analyst. This is a new reader
test on the same development material. No new photographs or pages.

## Design

Rebuild the 83 masked words on 41 pages with the original generator.
Each call sees one card in isolation. No previous choices, earlier
examples, positions, grading data, keys, other cards or images enter
the prompt. The model sees the stem, all five possible endings and
the masked context. Ask it to reconstruct the German syntax, identify
the governing term and test a rival. Request its best spelling for
the text, acknowledging that grammatical expansion can differ from
what the shorthand records.

1. Left context alone.
2. Add the right side of the current row.
3. Also give the following rows as in study 91.
4. Where those rows add real words (63 cards), replace the continuation
   by a masked one from a different page. Match length, number of
   visible words and break positions as closely as possible without
   consulting target labels or predictions. Retain the actual row.
   Report the quality of this control. This is an unrelated-context
   test, with no assumption that the foreign passage fits equally well.

Interleave conditions in reproducibly shuffled order. Preserve repeat
requests as separate draws. Use the same Qwen4 Q5_K_M model, zero
temperature and 1,024 reasoning tokens per call. Save all replies,
including failures. No retries for malformed answers. Establish an
immutable plan and check context limits before generation. Require
a sealed offline replay before the evaluator sees the responses.

## Measures and expectations

Compare exact completions and paired gains and losses at every step.
Primary tests are same row versus left on all 83, and real versus
unrelated continuation on the 63. Also show real continuation versus
row alone. Count net gains and losses by page and give a paired
page bootstrap interval. Count blank or invalid choices as misses.
I expect at least ten net gains from the current row, and fewer
than five net gains in either direction for the real continuation
compared with the unrelated one. Report the four row-edge cases
descriptively. No selection by performance.

Separately test the *cost of acting* on these completions. Where
the index points unambiguously to an archived reference token and
all optimal alignments pair it with the same word of the original
A1 or Opus image reading, keep only words in the same family with
one of the five endings. Count correct words fixed and broken if
the same-row answer replaced the existing word. Check actual row
edit distances after applying changes together. Report coverage,
exclusions and the equivalent calculation on study 91's published
choices. This diagnostic uses known locations and clean context.
It cannot measure an autonomous repair pipeline. Keep all original
readings unchanged and release only code, aggregates and digests.

## Preflight

The [masked generator](masked.mjs) and [reader](read92.py) reproduce
all 249 study 91 contexts exactly after dropping the leading card
number. No other card enters a request. The unrelated continuation
comes from the masked index on another panel page. Rank candidates
by slot count, visible word count and the pattern of breaks and gaps.
Ties prefer a fresh source, then a seeded draw. All 63 controls
match both counts, 51 also match the pattern exactly.

There are 312 calls with 302 distinct bodies. Each occurrence gets
its own file even if the request body repeats. Peak context with
budgets is 1,658 tokens. Two simultaneous requests on the local server.

* Plan SHA-256 `ffb5a7e9ecfbeeabd1943c2e80b3b1263ffd92c45238858e9d58476e2466b2d0`
* Sizes SHA-256 `17ffa862d91197362e69bf58869a87b309b260b4925b6d548687041acf264f43`

## What if we applied the published choices?

**Keep the spelling of an existing word as a serious candidate.**
The right context buys 19 exact completions in study 91. On the
subset where we can identify a word of the right family in an
archived reading, that reading often already has the right ending.
Here is what happens if we install every eligible same-line answer
from the published sequential reader. No records have been altered.

| Starting reading | Eligible words | Right before | Fixed | Broken | Errors on whole affected rows before → after |
|---|---:|---:|---:|---:|---:|
| A1 | 52 | 50 | 0 | 7 | 125 → 132 on 532 words |
| Opus after image review | 53 | 47 | 1 | 3 | 72 → 74 on 534 words |

Both use 48 rows. The sets differ. On the **same 51 words** A1
starts with 49 right and Opus 45. Replacing with the published
same-line answers leaves 43 right in each. Three changes break a
correct word on which both already agreed. These two readings are
related, since A1 supplies the first reading to Opus.

The archive covers 57 of the 83 targets. I required the exact
indexed token at its zero-based position, also unique in its row.
Two fail. For the other 55, every least-cost word alignment must
point to the same existing word. For A1 two are missing or ambiguous
and one is outside the family. For Opus two are outside the family.
I changed all eligible words on a row together and realigned it.
A separate check with the editdistance library agreed on all
110 sets of possible positions and both error totals.

The high starting scores are conditional on finding an existing
word of the right family. The 26 uncovered targets remain unknown.
This exercise does not test recovery of a lost stem, nor whether
the indexed expansion is visible in the ink. I would test an
explicit decision to keep or change a word, preserving the original
as an option, before using completions to revise an edition.

[Counts, including the left and longer views](repair91.json) ·
[Evaluation](repair92.py) · [Independent check](audit92.py).
These scripts need the original study 91 files, Node and the two
published archives. Neither reads local Qwen results.

```bash
set -eo pipefail
python -B repair92.py | cmp repair91.json -
python -B audit92.py
```

## Reproduce the local comparison

The [reader](read92.py) at b12fe860 requires the study 91 generator,
hand index, exclusions and loopback Qwen server. It has no need
for study 91 answers. The [evaluator](score92.py) runs offline.
It checks both plan hashes, reconstructs the request bodies and
verifies each file against the sealed run before using the public
grading table. The repair calculation uses ordinary unit-cost
Levenshtein edits on whitespace-separated tokens from the archive.
An invalid completion retains the original when simulating repairs.

The paired interval resamples whole pages with replacement 10,000
times with seed 920041. The statistic is the difference in percent
correct on the sampled words. Positive favors the first named view
in a contrast. Repeated inputs are recorded separately.

From this directory with Node 18 or later, the project Python
environment and an unused private directory outside the checkout.
The [tests](test92.py) exercise the entire plan using temporary
substitute replies with the published study 91 choices. They also
verify that changing a saved reply fails the replay check.

```bash
set -eo pipefail
umask 077
export GB_NO_1927=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B -m unittest -q test92
for mode in plan read replay; do
    python -B read92.py "$RUN" "$mode"
done
for n in 1 2; do
    PYTHONHASHSEED=$n python -B score92.py "$RUN" > "$RUN/aggregate-$n.json"
done
cmp "$RUN"/aggregate-{1,2}.json
```

## Local result on 28 December

**Qwen benefits from seeing the rest of the line.** It also did
better with the real continuation than with another page. The
latter finding needs replication. Keep the two uses separate, filling
a known gap and revising an existing reading.

| Words available after the stem | Qwen correct on 83 | Qwen on 63 with further words | Earlier sequential reader on 83 |
|---|---:|---:|---:|
| None | 29 | 19 | 49 |
| Rest of the row | 54 | 37 | 68 |
| Row and real continuation | 62 | 44 | 67 |
| Row and unrelated continuation | — | 38 | — |

The same row gained 32 and lost seven against left context. That
is a net 25 words, above my expectation of at least ten. The paired
page bootstrap interval for the difference is +16.7 to +42.0
percentage points. A further eight net gains with the full view
include seven on the 63 cards with additional indexed words.
The four cases with no indexed slot to the right on the current
line went from one right to two.

**The real continuation gained eight and lost two against the
unrelated one.** Six net gains exceed my expectation of fewer than
five. Five pages improved, one worsened and 26 tied. The difference
is +9.5 points and its interval reaches zero (0.0 to +17.9).
The unrelated view itself saved one net answer over the row.
The 83 cards were isolated for Qwen, while study 91 used successive
passes. Differences between readers can include that design change.

All 312 calls finished with a valid choice. Only three of the six
groups of identical inputs gave the same ending throughout despite
zero temperature. This is a small check on variation, concentrated
in truncated inputs. A repeat of the two continuation conditions
would help distinguish reader variation from a genuine gain.

### Cost of installing the local completions

| Existing words with the correct stem | Right already | Left fixes / harms | Row fixes / harms | Ahead fixes / harms |
|---|---:|---:|---:|---:|
| A1 (52) | 50 | 0 / 33 | 0 / 15 | 0 / 9 |
| Opus after image review (53) | 47 | 0 / 29 | 0 / 10 | 0 / 5 |

With the full view, A1 row errors rise from 125 to 134 and Opus
from 72 to 77. All five harmed Opus words were also right in A1.
These are simulations using clean context and forced positions.
No transcription was changed. A diagnostic restricted to actual
disagreements, as in [study 93](../93-datives/README.md), seems
more promising for a reader with an option to leave the word alone.

[Sealed aggregate scores](counts.json) · [Reader and evaluator
identities](../44-local-qwen/runs.csv). Generation took just under
50 minutes. The original replay and three scoring runs agree byte
for byte on their respective logs and counts.
