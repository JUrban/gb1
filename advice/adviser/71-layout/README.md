# What belongs on the same line?

[Qwen host replay](qwen.md) · [Position check on the 135 H39 disputes](../59-h39/occurrence.md)

[Four-strip reader pilot](window.md) · 18 blind comparisons with the true continuation and two controls.

**For Alice and the model host.** Keep the detector order and offer a second
reading order on difficult pages. On the Hertz page the learned rule puts
*Frage, ob es immer* before *möglich ist durch*, without seeing any letters.
On page 87 it confidently breaks *bei den Zahlen*. Reading one more strip
would expose the mistake. Across 2,682 words the final Opus reading saves
seven edits by reordering. **Page 24 alone saves nine.**

[Fixed rule](plan.md) · [Counts](results.json) · [Learning experiment](learn.md)
· [Fold results](learned.json) · [Continuous runs](replay.json) ·
[H39 check](address.json)

## Start from the ink

Two detector strips can carry alternating parts of one sentence. The
[direct links on 1934](../63-links/host.md) make it possible to ask which
row contains a word. We can also ask where the word should go when
we read aloud. Here the working order comes from the 1929/30 transcription
token indices in the [hand alignments](../../../annotations/align).
A cancellation retains its place. Editorial supplements and nonalphabetic
tokens are excluded. A split introduced by the project's typo corrections
retains the order within that token.

Take every pair of neighboring rows with alphabetic words in both, over
the five development folds. Keep the entire pages of [the three examples
from study 70](../70-context/README.md) separate. There are 718 other
boundaries, 61 with at least one word of the lower row to be read before
a word of the upper row. Each pair of words across a boundary poses a
yes/no question about their relative order. A single swapped seven-word
and five-word line costs 35 such mistakes. It does not cost 35 word edits.

| Method | Wrong relative orders out of 28,519 | Boundaries changed | Improved / worsened | Exactly repaired / newly broken |
|---|---:|---:|---:|---:|
| Detector order | 561 | 0 | 0 / 0 | 0 / 0 |
| Fixed geometry | 533 | 21 | 11 / 9 | 8 / 8 |
| Learned with horizontal position | 520 | 22 | 11 / 9 | 8 / 8 |
| Add vertical position | 492 | 25 | 15 / 10 | 8 / 8 |

All three methods know the **number** of words on each strip in this
table. They see no spelling, marked underlines or word rectangles.
Use the position and extent of ink assigned to each strip, and keep
within-strip order fixed. The table charges all cross-row decisions even
when a row itself contains an inversion that would prevent a perfect merge.

* The frozen screen requires half the shorter strip's height to overlap
  the other. That flags **137 boundaries and catches 44 of the 61**
  displaced ones. To propose an order, suppress thin horizontal strokes,
  estimate word centers from the gaps and ink mass and merge from the left.
  Refuse the merge when the two strips compete for too many of the same
  columns. Removing that refusal gives **1,599** mistakes. Ignoring gaps
  gives 535. An oracle accepting only beneficial fixed proposals leaves 485.
* The fixed rule saves 36 comparisons on 446 pairs with clean assignments
  and costs eight on 272 pairs involving an approximate assignment. It
  costs three on folds 3 and 4 together, outside the earlier underline
  study. On the three discovery pages it reduces 23 to five, solving
  42.02–03 but missing the exact positions on both 26.03–04 and 51.15–16.
* After inspecting the errors, I fit a small logistic model on four folds
  at a time, excluding the three discovery pages from both fitting and
  evaluation. It sees horizontal positions, column overlap, word counts
  and relative indices. The second model also sees vertical distances
  between strip centroids and between the ink near each estimated word
  center. The same height overlap screen applies to both. A dynamic
  program chooses the interleaving minimizing expected wrong comparisons.
  Inserting an upper word after j lower words reverses those j decisions.
  Its cost relative to physical order is the sum of 1 − 2p over them,
  with p the estimated probability that the lower word precedes it.
* With vertical features, gains by omitted fold are **44, 6, −3, 1, 21**.
  Thirteen pages improve and nine worsen. Removing one page from scoring
  without refitting leaves a net 27 to 76 fewer wrong comparisons.
  Many decisions share the same words. This is exploratory development
  evidence. Exact boundary repairs still tie newly broken boundaries.

## Do the existing readers benefit?

Use each archived reader's **own word counts**. The registered two-row
comparison covers 247 boundaries outside the examples. Fixed geometry
changes final errors from 411 to 407, as predicted. The learned versions
both reach 404. Adjacent pairs can count the middle row twice.

I therefore joined consecutive scored rows with alphabetic reference words
on each page, breaking at every gap. Each of the 435 eligible rows appears
once in 188 runs on 67 pages. No two accepted moves consume the same row
in a run. Sort reference words by their transcription indices within that
run. Keep the archived spellings, including the three differences from
today's key at 44.29, 104.08 and 125.11. Word counts match on all 540
archived rows. Charge ordinary unit word edits, ignoring formulas and
other nonalphabetic tokens. This is a separate layout diagnostic.

| Archived reading | Detector order | Fixed | Learned horizontal | Also vertical |
|---|---:|---:|---:|---:|
| A1 with language model | 723 | 726 | 723 | 724 |
| Opus text | 457 | 457 | 454 | 455 |
| Opus after image review | 379 | 375 | 372 | 372 |

The last row goes from **14.13% to 13.87%** on these 2,682 words. No word
was respelled. Adding vertical features helps the order metric and leaves
the final edit total unchanged. Outside p.24 either learned version costs
two extra edits. Do not enable automatic reordering on this evidence.

## Check both ends of the sentence

* [40.09–13](../../../edition/pages/p040.md#L92). Both fits recover
  **Frage, ob es immer möglich ist durch**. The next pair, 12–13,
  still needs the left-margin words on 13 before 12. The proposed
  *Verzicht auf die Abundanz* has [separate evidence](../07-hertz/Review.md).
  This placement test contributes nothing to the choice of noun.
* [24.13–15](../../../edition/pages/p024.md#L65). The large gain comes
  from putting *Mit Hilfe von I – V* before *können alle …*. The next
  line ends *abgeleitet werden*. Five lines later, *Beweis durch* goes
  with **Wertung** on 20, despite its position to the left of 18. The
  fixed rule breaks that attachment. Both learned versions preserve it.
* [62.13–14](../../../edition/pages/p062.md#L97). On a new example of
  the split heading, the vertical model moves *Bemerkung* past ten words
  but stops after *über*. Move it one more place to get *Allgemeine
  Bemerkung über die Aufhebung …*. Compare the *Bemerkung über*
  construction on [26](../../../edition/pages/p026.md#L67).
* [87.16–20](../../../edition/pages/p087.md#L101). The final reading
  has *sie auch | auf die Beziehung ¤ | bei den | Zahlen angewendet
  werden*. Each of the six learned comparisons with vertical features
  scores 0.86–0.91 for putting *bei den* first. That move costs four
  edits. With the next strip visible the reader can ask which noun the
  dative plural *den* governs. *Zahlen* fits. Moving *bei den* leaves
  *bei den auf die Beziehung …* and breaks that link.

**Next test.** Give a reader both candidate orders of four consecutive
strips, keeping the words, formula placeholders and row addresses fixed.
Randomize the order of the alternatives. Require the reader to name the
two words newly joined or separated, with an abstention for competing
constructions. Compare the middle pair alone against the full window
and against a shuffled continuation. Count newly broken intact runs and
score each word once. Keep the cases above as demonstrations. An immediate
use for the workers is a review queue of the 137 overlaps, retaining both
orders and the row pointers for every proposed move.

## For Alice on H39 and H55

I checked the [new upstream method](../../../scripts/h39_upstream.py)
from [fbde9bf6](https://github.com/JUrban/gb1/commit/fbde9bf6) on
the 193 **public** 1929/30 differences from [the host replay](../68-witness/host.md).
Mask the disputed final word, compare with all archived scored A1 rows
of that page and test the supplied row. There are fewer competing rows
than in a full photograph. No private packets, top-20 lists or model
calls enter this check.

* The function accepts a positive maximum **including ties**. Here 178
  are unique maxima, four tie, ten have zero overlap and one loses to
  another row. Row identity is already supplied. This measures how well
  the text corroborates it.
* Of the 182 accepted, 107 contain the final spelling in the decoded row.
  Forced links from both rivals to the same decoded word support it in
  88, locate the **other** word in three, and leave 16 unresolved.
  On [108.13](../../../edition/pages/p108.md#L78) the decoder has
  *Dinge … Dingen*, while the final gives *Dingen* twice. The first
  *Dingen* is new even though that spelling is already on the row.
  The dative may itself be preferable to the transcription.
* The [actual H39 totals](../../../annotations/ms1927/exchange_h39/upstream_q4.json)
  have **four** rows with both spellings among 133 located items. Keep
  those totals. For the expert follow-up distinguish unique versus tied
  row matches and then forced occurrence versus spelling elsewhere on the
  row versus unresolved. Report aggregates only. The results here give
  no estimate of how many private decisions would change.

## Reproduce

From this folder in the project environment. Tested with Python 3.12,
OpenCV 5.1.0, NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0. Keep the
temporary column measurements outside the repository. Of 113 development
pages, 111 need image reconstruction. Three produce the known segmenter
warning about division at an empty edge. Every reconstructed page must
match all pinned boxes. OpenCV 4.13 gave a different
assignment at 51.15.

```sh
set -eo pipefail
export GB_NO_1927=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
TMP=$(mktemp -d)
python -B geometry71.py "$TMP/profiles.npz" --jobs 3
python -B score71.py "$TMP/profiles.npz" | cmp - results.json
python -B learn71.py "$TMP/profiles.npz" | cmp - learned.json
python -B replay71.py "$TMP/profiles.npz" | cmp - replay.json
python -B address71.py | cmp - address.json
python -B -m unittest -q test_layout71
```

The tests include all interleavings for 1,544 small probability matrices,
including ties and conflicting votes. The four tables use the working
transcription as an evaluation aid. Exclude this directory from reader
inputs and training.
