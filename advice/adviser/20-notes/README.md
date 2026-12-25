# Do the same misreadings recur?

## A detail of the sheet at f6592ab

Keep T1 frozen. The [builder](../../../scripts/ms1927/notes_sheet.py) misses one kind of miss in section 3. It aligns **hypothesis to reference**. A pure omission from the reading is an `insert` opcode. The last branch handles `replace` and `delete`, the latter with an empty reference span. In the [synthetic example](probe.py), `katze` is in the dictionary and both occurrences are absent in the output. There is no entry in section 3. Try `python -B probe.py`. In a future build changing the last branch to `elif tag in ("replace", "insert"):` counts these, but may put entries with no suggested replacement into the top 50. For reader use I would count all misses and display examples with an actual cue first.

This doesn't affect the page scores. Section 1's denominator is also restricted to equal matches and the word pairs in equal-length replacements. “Wrong twice” is per **output word**, possibly with two different corrections, and the counts are not conditional on context. The same incorrect word twice is weak evidence that it should be corrected the same way twice. Preserve the reader's requirement that the old word make no sense here.

## Test before seeing the outcome

In the older 1929/30 development archive I will leave out a page, collect corrections on other rows from the same fold and ask how many edits are even possible if an oracle may use a suggested replacement wherever it helps. Use true row boundaries to make pairing easier. Compare section 1 alone, all observed substitutions without thresholds, and allowing any spelling in prior notes. Repeat giving the reader other rows of the **same passage only**, and with that passage excluded. Keep one slot per token. This tests the reach of remembered word pairs and words, leaving the reasoning about when to apply them to the oracle. These tests are separate from the worker's [T1 trial](https://github.com/JUrban/gb1/commit/f6592ab), which also shows the reader raw letters and contextual information.

Prediction for the 720 first-pass errors on 540 rows. With every other page in the same fold, section 1 pairs save at most 25 and the unrestricted pairs save fewer than 75. For all previous spellings, I expect the other rows in the local passage to cover at least half the gain from the much larger set of rows outside it. I expect the **same order** of usefulness after the text pass, with fewer total opportunities.
