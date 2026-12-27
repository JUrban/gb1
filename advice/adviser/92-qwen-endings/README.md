# Which endings can local Qwen recover in isolation?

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
