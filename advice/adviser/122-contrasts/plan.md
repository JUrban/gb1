# Searching for both words before deciding

Starting at 6efca6ec. The [87.23 example](../121-passages/README.md)
comes from a difference between a final reading and the transcription.
Would a scholar even have those two choices? Does seeing the pair
together elsewhere help on **real disagreements**?

I know the archive totals, some ending examples, several individual
rows and the studies on this material. No count or card from this
experiment seen yet. I will be the reader, with all these limitations.
No claim of blind or independent replication.

## Before looking up the desired answers

1. Use the [study 68](../68-witness/panel68.py) forced one-to-one
   different alphabetic words, each at least two letters, between
   A1 plus LMB and the final Opus image-stage output on the 540
   archived development rows. Build from machine readings alone.
   Use the [121](../121-passages/passages121.py) 1929/30 German
   public index, same omissions, no question logs or answers.
   Exclude 25, 45, 64, 85, 91 and 113 before opening a page.
   Require more than four page positions between target and evidence.
   No 1927 or 1934 data. No training.
2. Count whether both words occur anywhere, on one page, within
   five consecutive physical row positions as in 121, or in the same
   row. Break out the worker's same-stem class, short words and
   others. Also require both words at least five letters as a separate
   check. I expect a common window for fewer than one in four
   contests, mostly short words or endings. Count unique unordered
   pairs and one-page coincidences. Compare to randomly placing
   one form's occupied rows on that same page, keeping the other
   form fixed and preserving row count. Count expected hits by exact
   combinations over the range of observed row numbers, averaging
   the two orientations. This is a descriptive control.
3. Make up to 16 cards on distinct source pages and word pairs.
   Exclude 87 and 100 as targets. Prefer longer *shorter* word, then
   greater combined length. Break ties, randomize side and shuffle
   by a fixed reproducible seed. Use the final row as context,
   hide all other eligible disagreements on it. Show the two
   alternatives without their order of origin, page, or score.
   For each pair take the five-row match sharing most distinct
   non-stop stems with this masked row (ignore candidates), ties
   by page then start. Keep all evidence outside the source pages
   of the selected cards. Require a positive match to both words,
   even if there is no context overlap.
4. Freeze my first decisions before looking at the second sheets.
   Then inspect one passage per card with both forms visible. Record
   a revised decision or pass and whether it supplies a genuine
   distinction applicable here. Allow neither throughout. Freeze
   again **before** scoring. Score by the effect of changing only
   that word with respect to whole-row edit distance using the
   normalized tokens of 68. Pass or neither keeps the current
   reading. Report coverage, score changes, helpful and harmful
   switches. Do not treat an initial vote as a control by another
   reader. My prediction is more useful contrasts for content
   words than function words and no net improvement over Opus.
5. Separately score an automatic test on all eligible machine pairs.
   Reward equality of each immediate left and right neighbour with
   a distant occurrence (one point each, same row, letters only,
   no boundaries, either candidate itself gives no evidence).
   Take the best occurrence on each side. Vote only on strict wins.
   Compare occurrences in windows containing both versus searching
   for the two forms separately in the same distant corpus. Report
   the comparison on identical eligible sites and do not promote
   an only-attested word by default.
6. Finally count the same availability for forced differences of
   final against reference in study 68. These are oracle alternatives.
   How many have the reference word from A1, and how many did all
   three stages miss? Separate the original example. Keep generated
   packets, indexes and answers from the archives out of Git.
