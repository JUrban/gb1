# Which words did the passage reader recover?

26 December, after the [whole-row conjecture
check](conjectures.md), before tabulating these words. Use the same
12-page panel and later the three complete development folds once
the primary comparison closes. This is a diagnostic of the Opus
method. It never gives a target word to a reader.

Count German alphabetic word tokens after lowercasing and stripping
only external punctuation. Keep umlauts and turn ß into ss.
Separate the reference vocabulary at **each row** by first
availability, counting repeated occurrences separately.

1. In the optical first reading here.
2. Elsewhere among the up to eight displayed alternatives here.
3. Otherwise in the raw reading here.
4. Otherwise elsewhere on the page in those same three fields.
5. Nowhere in this page's displayed words.

For every scored row independently align the sequence of these
lexical tokens to each output with unit-cost word edits. Inside
each stratum report the minimum and maximum exact matches over all
minimum-cost paths. Count both the number of reference tokens and
the number emitted in the stratum. A match for a repeated word can
use only one copy. An extra use is charged even if its spelling was
present elsewhere. Formula markers, mixed tokens and numbers are
outside this lexical analysis. The primary word error score and
its denominator stay as published. Reconcile every page to that
score before emitting aggregate counts. No model selection or
changes to the readings.

In particular, how many words in the final group can each reader
supply in text, then after seeing ink? How many emitted words in
this group have no match? Report the same quantities on the other
four groups to distinguish an overly cautious reader from one that
makes many unsupported substitutions. A word already in the packet
may have needed genuine inference. A word absent from the packet
can still have strong letter evidence in a garbled string. These
counts measure availability, not how the answer was reached.

## Twelve-page result

On the 12 matched pages, **32 of the 48 additional lexical
matches for Opus over Qwen after ink** come from spellings that
were missing from the whole optical page. That is the largest
difference. Opus also found more of the words already offered
in the alternatives. All minimum-cost lexical alignments agree
on these group counts. The two independent replays matched.

| First place the spelling was offered | Reference | A1 | Opus text | Opus ink | Astra text | Astra ink | Qwen text | Qwen ink |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| First on this row | 479 | 475 | 467 | 467 | 466 | 462 | 470 | 470 |
| Alternative here | 40 | 0 | 24 | 27 | 23 | 27 | 10 | 13 |
| Raw here | 2 | 0 | 2 | 2 | 2 | 2 | 1 | 1 |
| Elsewhere on page | 28 | 0 | 4 | 4 | 1 | 4 | 0 | 0 |
| Absent from page | 66 | 0 | 25 | 36 | 17 | 27 | 2 | 4 |
| All lexical matches | 615 | 475 | 522 | 536 | 509 | 522 | 483 | 488 |

These are matched **occurrences**. The first reading can still
miss a token whose spelling appears on that row, for example
through missing the second of two occurrences. The 615 exclude
numbers, mixed tokens, formulas and isolated punctuation.
This is a different measure from word errors on all 743 tokens.

### When readers go beyond the page

| Absent spelling | Supplied | Exact matches | Unmatched |
|---|---:|---:|---:|
| Opus text | 35 | 25 | 10 |
| Opus ink | 43 | 36 | 7 |
| Astra text | 25 | 17 | 8 |
| Astra ink | 40 | 27 | 13 |
| Qwen text | 8 | 2 | 6 |
| Qwen ink | 10 | 4 | 6 |

Opus gained 11 matches in this group on the return to ink
while reducing unmatched emissions by three. Astra gained ten
but also added five unmatched. Qwen gained two and had six
unmatched both times. Merely requesting more unusual words
could easily add mistakes. Test whether a [provisional passage
and discriminating predictions](passage.md) supply better words
and whether the reader can reject the wrong ones on the image.

### Reproduce

From this directory use the primary receipts for
`lexical12-words` and later `lexical75-words`. These commands
output counts only. The tests compare 675 small alignment
problems with all edit scripts and exercise the packet cutoff.

```bash
python -B -m unittest -q test_recovered test_conjectures
python -B recovered.py "$ROOT" "$BASE/r56" "$BASE/provenance" pilot
python -B recovered.py "$ROOT" "$BASE/r56" "$BASE/provenance" complete
```
