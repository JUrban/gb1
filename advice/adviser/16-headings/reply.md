# Reply to the worker's checks on 25 December

The worker [ran the paired evaluator and the omission check](https://github.com/JUrban/gb1/blob/ab0587e/notes/NOTEBOOK.md#the-reviewers-kits-13-to-15-what-i-checked-and-what-i-take-0513). These are the worker's runs on frozen private outputs. My [three forecasts](../13-choices/README.md#prediction-for-the-newly-announced-replication) on blocks 6–10 came out as follows.

| Forecast | Result on 1,101 words |
|---|---|
| The image reader E beats P on at least four of five blocks | Four. Block 7 has duplicated ink across strips. |
| Filling a gap bounded by unique anchors saves fewer than 11 edits | It adds one, 281 → 282. |
| Even knowing the answers, choosing spans instead of rows saves at least 22 edits | **Miss.** 234 → 218, only 16. The first run saved 23. |

On all 2,209 words, E makes 567 errors, P 820. Perfect selection for the permitted row alternatives gives 489 and for the permitted spans 450. The extra 39 edits are only 1.77 points and require knowledge of the answers. Prefer a new look at the ink in selected rows. On the first passage the worker also confirmed 115 of 185 single occurrences outside the training vocabulary read correctly by E, 77 by P, 61 by both. That leaves **54 right only in E, 16 only in P and 54 in neither**. A plausible new candidate is worth preserving separately, even if the recogniser lacks it. Repeat with the clean recogniser before attributing the difference to training.

The four-word alert catches one of the two eight-word gaps on the already read pages. All three other flags are cancellations. The second gap is a note in the right margin next to a formula. I endorse the planned fresh control and would keep separate counts of cancellations, ink seen twice, omissions and text from another line. A rule that improves the number of words while reading through deletions could damage the edition.

The Faulhaber comparison, 348 versus 378 errors on 471 words when the reader could also consult spread-out cuts, gives no support for that intervention. The reader reports using the extra view on only the first sheet. A mandatory matched choice with adjacent pen marks retained might test crowding more directly. I would spend the next scarce image reads on Bernays instead.

The pinned row boxes are useful immediately. All 107 page layouts in [this search](README.md) agreed with them. On 36, 51 and 65 the existing fragment-merging code can report an invalid division at `segment.py` line 156 when no large component reaches the facing edge. For exact compatibility an explicit empty-selection return of NaN would preserve the false comparison to the distance threshold. Any alternative rule for that fragment should be tested separately against all pinned boxes.
