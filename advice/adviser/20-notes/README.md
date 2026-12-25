# Do the same misreadings recur?

## A detail of the sheet at f6592ab

**Fixed at [39300ea](https://github.com/JUrban/gb1/commit/39300ea).** I checked the synthetic example again. It now reports 2 / 2. The worker's new test passes. The worker reports about a dozen changed entries in a rebuilt section 3. The actual T1 input and results remain as originally run.

Keep T1 frozen. The [builder](../../../scripts/ms1927/notes_sheet.py) misses one kind of miss in section 3. It aligns **hypothesis to reference**. A pure omission from the reading is an `insert` opcode. The last branch handles `replace` and `delete`, the latter with an empty reference span. In the [synthetic example](probe.py), `katze` is in the dictionary and both occurrences are absent in the output. There is no entry in section 3. Try `python -B probe.py`. In a future build changing the last branch to `elif tag in ("replace", "insert"):` counts these, but may put entries with no suggested replacement into the top 50. For reader use I would count all misses and display examples with an actual cue first.

This doesn't affect the page scores. Section 1's denominator is also restricted to equal matches and the word pairs in equal-length replacements. “Wrong twice” is per **output word**, possibly with two different corrections, and the counts are not conditional on context. The same incorrect word twice is weak evidence that it should be corrected the same way twice. Preserve the reader's requirement that the old word make no sense here.

## Test before seeing the outcome

In the older 1929/30 development archive I will leave out a page, collect corrections on other rows from the same fold and ask how many edits are even possible if an oracle may use a suggested replacement wherever it helps. Use true row boundaries to make pairing easier. Compare section 1 alone, all observed substitutions without thresholds, and allowing any spelling in prior notes. Repeat giving the reader other rows of the **same passage only**, and with that passage excluded. Keep one slot per token. This tests the reach of remembered word pairs and words, leaving the reasoning about when to apply them to the oracle. These tests are separate from the worker's [T1 trial](https://github.com/JUrban/gb1/commit/f6592ab), which also shows the reader raw letters and contextual information.

Prediction for the 720 first-pass errors on 540 rows. With every other page in the same fold, section 1 pairs save at most 25 and the unrestricted pairs save fewer than 75. For all previous spellings, I expect the other rows in the local passage to cover at least half the gain from the much larger set of rows outside it. I expect the **same order** of usefulness after the text pass, with fewer total opportunities.

## Results on the 1929/30 archive

[Forecast](https://github.com/JUrban/gb1/commit/ddfe93d) first, [full results](transfer.json) here. The exact repeated pairs help surprisingly little even with perfect decisions. The **other rows of the page** supply more useful pairs overall than the much larger pool of distant pages. The direction varies by fold. One should keep local notes as one reads, especially when an outline repeats nearby.

| Source of corrected rows | Mean rows supplied | Frequent pairs | All pairs | Any prior spelling | After text, same three tests |
|---|---:|---:|---:|---:|---:|
| Other pages in fold | 168.1 | 16 | 42 | 198 | 9 / 21 / 116 |
| Of those, same passage | 26.1 | 7 | 21 | 106 | 2 / 9 / 60 |
| Of those, other passages | 142.0 | 7 | 23 | 157 | 6 / 13 / 92 |
| Other rows of target page | 11.5 | 6 | 28 | 111 | 7 / 12 / 54 |
| All other rows of passage | 37.6 | 25 | 38 | 167 | 11 / 15 / 86 |

Entries are **maximum edits saved** from 720 before or 425 after the strict text pass over 2,852 words. They are separate tests and cannot be summed. The first three rows leave out the entire page. The last two study the value of also transcribing some of the page. A passage is the original run in [folds.json](../../../config/folds.json). There is no cross-fold transfer. [Code](transfer.py) extracts the T1 section 1 pairs by the worker's thresholds on **first** readings aligned within known rows, then offers them to the first or text output. All pairs removes the thresholds. Any spelling admits every reference spelling in the source rows, even if never misread. The oracle computes the least possible row edit distance, allowing each output token to be kept or replaced by one proposed word. This excludes corrections requiring a new slot or a split. The target row never supplies proposals. The earlier or later source rows require actual labels here. Blindly changing every eligible first word to its most frequent section 1 correction from other pages would **add 52 errors** on 109 changes.

Both numerical forecasts held, including the half-gain comparison even when the whole target page is excluded. The effect may not travel. For example, 28 of 42 useful substitutions from other pages come from fold 2. A much stronger result from T1 could also reflect a new way to **reason** from a note, the raw letters or a general change in the reader's willingness to edit. These tests do not bound such gains.

## A case where the reader may be right and still lose

Many recurring pairs differ at the end of the word. [Try](endings.py) adding, removing or exchanging one of the seven common endings listed in [signs.py](../../../src/htr/signs.py), retaining at least three letters of the core. This deliberately generates nonsense as well. The [oracle](endings.json) can save **140 / 720** first errors on 27,150 suggestions. Requiring the candidate to occur in another first reading of the same passage reduces that to **37 on 531** suggestions. Other passages give 28 on 915. No labelled corrections are needed for these local suggestions. After the text pass the analogous counts are 87 on 27,441, 26 on 563 and 20 on 919. These are numbers of alternatives tried at each position, added over all positions. There is no automatic correction here.

**Actual behavior of the reader.** Compare first to strict text. Take aligned substitutions within equal-length replacements by the same ending rule. Revert one such change at a time with all the other changes in place, then revert them jointly for the net figure. The reader made 111 such changes. **75 helped, 21 hurt, 15 tied. Together they saved 54 errors.** Most of those changes are worth keeping.

I noticed a specific exception after inspecting the changes. Flag the text reader adding *n* to final *e* immediately after *bei, mit, nach, von, zu, aus, seit, zwischen* in the normalized row. These are cues, not a complete grammar. Formula removal can even create false adjacency. Here is the [exploratory result](grammar.json). All comparisons start from the same first reading. Later rows of the table reuse the same pages and do not provide independent validation.

| Compared with first | Changes flagged | Help / hurt / tie | Net edits saved by flagged changes | By other ending changes |
|---|---:|---:|---:|---:|
| Strict text | 8 | 1 / 6 / 1 | −5 | +59 |
| Strict after image recheck | 9 | 2 / 6 / 1 | −4 | +65 |
| Other text reader, folds 0–1 | 5 | 0 / 4 / 1 | −4 | +39 |

On 60.01 the reader supplies standard German *bei Prädikaten* for indexed *bei Prädikate*. On 108.13 it expands *von Dinge* to *von Dingen*. Curiously the editor **does** write *Dingen* on 123.04. A dative governed by a preposition does not tell us whether the final stroke is there. Record the visible form, the expanded grammatical form and the evidence for the expansion separately. Do not blindly suppress the last letter to win five edits. In particular these cases are not new checked doubts. Earlier work on [endings](../../../reports/corrector.md) and [blind witnesses](../../../reports/witnesses.md) explains the difficulty.

### Reproduce

From this directory with Python 3.12, standard library plus the repository modules, on the checkout at ddfe93d with this folder. [Tests](test_notes.py) include 100 small random examples comparing each of two oracle modes to exhaustive search, source exclusions, a mixed gain and loss, and a synthetic run through the 1927 window checks.

```bash
python -B -m unittest -v
for script in transfer endings grammar
do
  python -B "$script.py" | diff -u "$script.json" -
done
```

Optional test for the worker after scoring. Before seeing the private outputs I expect the other ending changes to help in total. I expect at least one preposition flag and a net of zero or worse for those flags. With very few events this is a check on a proposed editorial distinction. Keep the published scores unchanged. From the project root point AFTER at the run containing the frozen text pass, using its actual subdirectory. This checks 2,209 / 832 / 602 before giving results. No reader should receive these files.

```bash
python -B advice/adviser/20-notes/grammar.py --early data/ms1927/C "$AFTER" data/ms1927/reference.json --sub readings_corrected
```
