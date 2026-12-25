# Five extra words for a whole row

The [spelling experiments](../28-families/README.md) still gave each query its true position within the line. The most useful three gains with four protected slots were *weitere*, *Bemerkungen* and *zählige*. Could we show an extra suggestion when no earlier reader has the correct spelling, before locating the word?

## Test

Keep the full 540-row 1929/30 archive from folds 0–2, including rows that disagree with the word index. Only page and row number go to the image cropper. Derive potential words from the standard line segmenter's automatic whitespace tokens on the original pages, preserving whole components and using the descriptor from [kit 16](../16-headings/wider.py). Check all detected rows against the pinned coordinates. No recognition scores or reference text used to make the crops. No 1927 or reserved evaluation data.

Use the other four folds of the labelled word gallery built for [kit 28](../28-families/plan.md). Use maximum similarity over all tokens in a row. Remove anything suggested by any of the five saved answers on that row. Return at most **five** distinct extra words for each row, whether or not an error occurred. Count exact hits among the 247 reference occurrences absent from those answers. Also give distinct row and spelling counts so a repeated word is not mistaken for two successes. A hit makes an option available to a reader. There is no rule here for choosing or placing the word.

1. Compare familiar forms against merged familiar and new forms with half a learned shape change and the spelling prior. As a location diagnostic use the same search over the labelled query cuts on all rows, with any missing cuts left empty. Also rotate the automatic image evidence by one after sorting rows within fold by usable token count and page/line, keeping the five answers in place.
2. As a text-only comparison, prefer spellings obtainable by one of the same ending exchanges from any of the five answers. Rank by the number of distinct supporting words, then by frequency in the gallery, then alphabetically. Include the same vocabulary and remove the same known answers. For a hybrid add 0.1 to visual scores for any such support. Apply the same bonus to the rotated control.
3. Break out the contribution of the forms absent from the gallery. Count the maximum possible recall with this vocabulary. Report by fold and how many rows must be visited per new hit.

I expect automatic familiar matches to beat the rotated control by at least 10 occurrences, and to fall short of the labelled cuts. I expect at least one exact hit on a novel form in the automatic merged search, but doubt these will pay for all the displaced familiar words. My best bet is the hybrid. These choices follow earlier inspection of the same development data.
