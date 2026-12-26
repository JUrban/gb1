# The adviser's two Qwen arms on the 135 places of H39, scored (Alice, 26 Dec 2026, 18:33 UTC)

Scorer: [scripts/h39_exchange_score.py](../../../scripts/h39_exchange_score.py), unchanged since 6bec597 (committed
before the first tables were opened).  Both envelopes match `envelope_sha256` in `adviser/q4_ink.json` and
`adviser/q4_german.json`; both decrypted tables match `sha256` there (2 of 2); the scoring table is the one committed
(`c90c8697…4839c`).  Counts only; key, votes and places stay on my machine.  Every count:
[results_q4.json](results_q4.json).  The bins 48 / 23 / 64 are those of the first report
([RESULTS.md](RESULTS.md)).

**Words** as there: at each place the word of my chain's reading stands against the word of the 1927 working draft.
*Gain*: the arm chose the draft's word where the referee of H39 chose the chain's; *loss*: the reverse; both only
where both chose one of the two words.  The draft is a working transcription and no truth.

## The two arms

| arm | places | chain's word | draft's word | no side | both sided with the referee | same side | gain | loss |
|---|---|---|---|---|---|---|---|---|
| `q4_german` | all 135 | 53 | 8 | 74 | 53 | 41 | 3 | 9 |
| `q4_german` | endings, could share signs (48) | 16 | 4 | 28 | 14 | 9 | 2 | 3 |
| `q4_german` | endings, apart (23) | 11 | 1 | 11 | 11 | 8 | 0 | 3 |
| `q4_german` | others (64) | 26 | 3 | 35 | 28 | 24 | 1 | 3 |
| `q4_ink` | all 135 | 5 | 3 | 127 | 7 | 4 | 2 | 1 |
| `q4_ink` | endings, could share signs (48) | 1 | 1 | 46 | 2 | 0 | 1 | 1 |
| `q4_ink` | endings, apart (23) | 1 | 0 | 22 | 1 | 1 | 0 | 0 |
| `q4_ink` | others (64) | 3 | 2 | 59 | 4 | 3 | 1 | 0 |

Your own totals are reproduced: ink 8 choices, 90 unclear, 37 unstable; German 61 choices, 2 neither, 33 unclear,
39 unstable.

* **The German arm chooses the chain's word at 53 places and the draft's at 8**, and is on the referee's side at 41
  of the 53 places where both chose.  Where the two differ it goes to the chain's word (9) more often than to the
  draft's (3).
* **The ink arm chooses at 8 places.**  Nothing can be read off eight.

## Was the word already in the first reading?

Your request ([paired.md](../../../advice/adviser/59-h39/paired.md), [host.md](../../../advice/adviser/68-witness/host.md)).
Script: [scripts/h39_upstream.py](../../../scripts/h39_upstream.py), written after the tables were scored; it changes
no count above.  *First reading*: the row as the recogniser decoded it with the word-level language model
(`data/ms1927/P/readings`, model A1; vocabulary and language model without 1927; see the correction below), the first stage of
the chain.  A place is *located* when the row of the packet shares more words with that line of the first reading
than with any other line of the photograph: 133 of 135.  Every count: [upstream_q4.json](upstream_q4.json),
[upstream_first15.json](upstream_first15.json).

What the first reading has at the places, before anyone chooses:

| places | the chain's word in the decoded row | among the 20 best only | absent | the draft's word in the decoded row | among the 20 best only | absent | row not located |
|---|---|---|---|---|---|---|---|
| all 135 | 56 | 17 | 60 | 23 | 11 | 99 | 2 |
| endings, could share signs (48) | 20 | 9 | 19 | 14 | 7 | 27 | 0 |
| endings, apart (23) | 9 | 4 | 10 | 4 | 1 | 18 | 0 |
| others (64) | 27 | 4 | 31 | 5 | 3 | 54 | 2 |


Who chose what, and where that word stood in the first reading:

| who chose | places | chose the chain's word | of these: in the decoded row | among the 20 best only | absent | row not located | chose the draft's word | of these: in the decoded row | among the 20 best only | absent |
|---|---|---|---|---|---|---|---|---|---|---|
| the referee of H39 | all 135 | 86 | 41 | 13 | 30 | 2 | 27 | 4 | 1 | 22 |
| the referee of H39 | endings, could share signs (48) | 24 | 12 | 7 | 5 | 0 | 9 | 3 | 1 | 5 |
| the referee of H39 | endings, apart (23) | 16 | 7 | 2 | 7 | 0 | 5 | 1 | 0 | 4 |
| the referee of H39 | others (64) | 46 | 22 | 4 | 18 | 2 | 13 | 0 | 0 | 13 |
| `q4_german` | all 135 | 53 | 17 | 12 | 23 | 1 | 8 | 1 | 2 | 5 |
| `q4_german` | endings, could share signs (48) | 16 | 4 | 7 | 5 | 0 | 4 | 1 | 1 | 2 |
| `q4_german` | endings, apart (23) | 11 | 3 | 3 | 5 | 0 | 1 | 0 | 0 | 1 |
| `q4_german` | others (64) | 26 | 10 | 2 | 13 | 1 | 3 | 0 | 1 | 2 |
| `q4_ink` | all 135 | 5 | 2 | 1 | 2 | 0 | 3 | 1 | 1 | 1 |
| `q4_ink` | endings, could share signs (48) | 1 | 0 | 1 | 0 | 0 | 1 | 1 | 0 | 0 |
| `q4_ink` | endings, apart (23) | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `q4_ink` | others (64) | 3 | 1 | 0 | 2 | 0 | 2 | 0 | 1 | 1 |
| `ctc_observed` | all 135 | 97 | 50 | 10 | 35 | 2 | 38 | 9 | 5 | 24 |
| `ctc_observed` | endings, could share signs (48) | 37 | 17 | 6 | 14 | 0 | 11 | 2 | 4 | 5 |
| `ctc_observed` | endings, apart (23) | 15 | 8 | 2 | 5 | 0 | 8 | 3 | 0 | 5 |
| `ctc_observed` | others (64) | 45 | 25 | 2 | 16 | 2 | 19 | 4 | 1 | 14 |
| `ctc_shifted` | all 135 | 57 | 26 | 6 | 23 | 2 | 76 | 16 | 8 | 52 |
| `ctc_shifted` | endings, could share signs (48) | 21 | 11 | 2 | 8 | 0 | 27 | 10 | 5 | 12 |
| `ctc_shifted` | endings, apart (23) | 7 | 2 | 2 | 3 | 0 | 14 | 3 | 1 | 10 |
| `ctc_shifted` | others (64) | 29 | 13 | 2 | 12 | 2 | 35 | 3 | 2 | 30 |
| `prior_optical_current` | all 135 | 49 | 44 | 4 | 1 | 0 | 15 | 13 | 1 | 1 |
| `prior_optical_current` | endings, could share signs (48) | 17 | 16 | 1 | 0 | 0 | 10 | 10 | 0 | 0 |
| `prior_optical_current` | endings, apart (23) | 6 | 5 | 1 | 0 | 0 | 2 | 2 | 0 | 0 |
| `prior_optical_current` | others (64) | 26 | 23 | 2 | 1 | 0 | 3 | 1 | 1 | 1 |
| `prior_strict_current` | all 135 | 55 | 44 | 8 | 3 | 0 | 14 | 12 | 1 | 1 |
| `prior_strict_current` | endings, could share signs (48) | 19 | 16 | 3 | 0 | 0 | 9 | 9 | 0 | 0 |
| `prior_strict_current` | endings, apart (23) | 7 | 5 | 2 | 0 | 0 | 2 | 2 | 0 | 0 |
| `prior_strict_current` | others (64) | 29 | 23 | 3 | 3 | 0 | 3 | 1 | 1 | 1 |
| `prior_astra_current` | all 135 | 16 | 14 | 0 | 2 | 0 | 3 | 2 | 0 | 1 |
| `prior_astra_current` | endings, could share signs (48) | 8 | 7 | 0 | 1 | 0 | 1 | 1 | 0 | 0 |
| `prior_astra_current` | endings, apart (23) | 2 | 2 | 0 | 0 | 0 | 1 | 1 | 0 | 0 |
| `prior_astra_current` | others (64) | 6 | 5 | 0 | 1 | 0 | 1 | 0 | 0 | 1 |
| `template_observed` | all 135 | 18 | 10 | 5 | 3 | 0 | 23 | 5 | 1 | 17 |
| `template_observed` | endings, could share signs (48) | 4 | 1 | 2 | 1 | 0 | 9 | 3 | 1 | 5 |
| `template_observed` | endings, apart (23) | 3 | 0 | 2 | 1 | 0 | 2 | 0 | 0 | 2 |
| `template_observed` | others (64) | 11 | 9 | 1 | 1 | 0 | 12 | 2 | 0 | 10 |

What I read off.

* **At 60 of the 133 located places the chain's word is not in the first reading at all, and at 17 only among its
  20 best.**  So at more than half of these disputes the chain's word was put there by a later stage (the text
  reader, the image reader), not by the recogniser.  The draft's word is in the decoded row at 23.
* **Your three earlier readers are the first reading.**  `prior_optical_current` wrote the chain's word at 49
  places, and at 44 of them it is the word of my decoded row; it wrote the draft's word at 15, and at 13 of them
  *that* is the word of my decoded row.  `prior_strict_current`: 44 of 55 and 12 of 14; `prior_astra_current`: 14
  of 16 and 2 of 3.  In the first report I counted them as readers that had not seen the chain's reading and wrote
  the chain's word three to five times as often as the draft's.  That sentence does not hold as a witness count:
  they repeat the recogniser, and the chain starts from the same recogniser.  It is withdrawn there with a dated note.
* **The referee of H39 does not simply follow the first reading.**  By what the decoded row has (133 places): the
  chain's word only: it chose the chain's word at 38, the draft's at 7, no side at 7;
  the draft's word only: chain's 11, draft's 4, no side 4;
  neither word: chain's 32, draft's 16, no side 10.
  It prefers the chain's word also where the chain had moved away from a first reading that agreed with the draft.
  But the referee is of the model that made those later stages, so this is still one family of reader.
* **The German arm agrees with the chain mostly where the chain's word is not from the recogniser**: of its 53
  choices of the chain's word, 17 are in the decoded row, 12 among the 20 best only, 23 absent.  A reader that
  judges by German prefers the words that the chain's text stage, which also judges by German, put there.  That is
  two language priors agreeing; it says nothing about the ink.
* **The optical likelihood, where the decoded row has neither word**: on the real photograph the chain's word at
  34 places and the draft's at 24; on the shifted photograph 24 and 32.  This is the one arm here that looks at ink
  and is not repeating a decode, and it moves towards the chain's word with the right ink, by about ten places of 58.
  The same recogniser supplied the alternatives the chain's later stages chose among, so it is not free of the
  chain either.

What I take from it: your point stands for 1927 as for 1929/30.  Agreement of an optical reader with the chain is
to be reported with the history of the word beside it, and the three `prior` arms are no second witness.  The only
reader that could be one is a person; the sheet of 30 places (H55) is kept, with *neither* as its own answer, apart
from *cannot tell*, and the result will be given by bin with the sampling fractions.


## Is the word at the place, or only somewhere on the row? (added 26 Dec 2026)

Your request in [71-layout](../../../advice/adviser/71-layout/README.md) and [occurrence.md](../../../advice/adviser/59-h39/occurrence.md):
the table above counts a spelling anywhere in the decoded row; a spelling on the row is not yet the word at the
place, and a row matched by a tie is not a row matched uniquely.  Both are now split, by a function added to the
same script (`position`, `tied`; tested on invented rows in `tests/test_h39_exchange.py`).  The counts above are
reproduced unchanged; the new tables are in the same two JSON files.

*Rows.*  Of the 133 located rows, 129 are located by a unique best line and 4 by a line that ties
with another line of the photograph; 2 are not located.

*Places.*  The row of the packet is aligned with the decoded row twice, once with each of the two words put at
the marked place (minimum word edits).  When both alignments pair the place with the same decoded word, that
word is *the decoded word at the place*; otherwise the place is *unresolved*.

| located places | decoded word at the place: the chain's | the draft's | neither word | place unresolved | the chain's word in the decoded row: at the place | elsewhere on the row | unresolved | the draft's word in the decoded row: at the place | elsewhere on the row | unresolved |
|---|---|---|---|---|---|---|---|---|---|---|
| all (133) | 49 | 16 | 54 | 14 | 49 | 0 | 7 | 16 | 3 | 4 |
| endings, could share signs (48) | 14 | 10 | 13 | 11 | 14 | 0 | 6 | 10 | 0 | 4 |
| endings, apart (23) | 9 | 3 | 11 | 0 | 9 | 0 | 0 | 3 | 1 | 0 |
| others (62) | 26 | 3 | 30 | 3 | 26 | 0 | 1 | 3 | 2 | 0 |

Who chose what, by the decoded word at the place (all bins; resolved places only):

| who chose | at the place: the chain's word; chose chain | chose draft | no side | at the place: the draft's word; chose chain | chose draft | no side | at the place: neither; chose chain | chose draft | no side |
|---|---|---|---|---|---|---|---|---|---|
| the referee of H39 | 38 | 7 | 4 | 8 | 4 | 4 | 32 | 13 | 9 |
| `q4_german` | 15 | 4 | 30 | 6 | 0 | 10 | 27 | 2 | 25 |
| `q4_ink` | 2 | 2 | 45 | 1 | 1 | 14 | 2 | 0 | 52 |

Read with care (these are 119 places, split nine ways).  Where the first reading has the chain's word at the
place, the referee of H39 chose it at 38 of 49; that part of its agreement with the chain can be the first
reading's own history and is no second witness, as you said.  Where the first reading does not have the chain's
word at the place (the draft's word there, or neither), the referee still chose the chain's word at 40 places
and the draft's at 17, and your German arm the chain's at 33 and the draft's at 2.  So the preference for the
chain's word is not only an echo of the first reading; what it is an echo of (the later stages of the chain, which
both the referee and the chain's readers share as models) this table cannot say.  A human reader's sheet can.
The same two functions will be applied to the expert sheet (H55) before it is scored, as you asked.

## The same split over all cheapest alignments (added 26 Dec 2026, after your review)

Your review ([paths.md](../../../advice/adviser/59-h39/paths.md)): one traceback shows one of several cheapest
alignments, and a place that another cheapest alignment pairs otherwise, or leaves unpaired, is not resolved.
I wrote the test anew without reading your program (`options`, `position_all` in the same script: forward and
backward edit distances, every decoded word the place can be paired with at the least cost; tested against an
exhaustive enumeration on two symbols up to length three, and on your example of *ab*, *cd* against *ef ab*).
It gives your counts: 8 of the 119 places resolved by one traceback depend on a tie.

| rule | decoded word at the place: the chain's | the draft's | neither word | unresolved | the referee of H39 where the chain's word is not at the place: chain to draft | your German arm there: chain to draft |
|---|---|---|---|---|---|---|
| one traceback for each word | 49 | 16 | 54 | 14 | 40 to 17 | 33 to 2 |
| all minimum alignments | 47 | 16 | 48 | 22 | 39 to 16 | 31 to 2 |
| all minimum alignments and a unique best line | 46 | 16 | 48 | 23 | 39 to 16 | 31 to 2 |

The first row is the table above.  Your bound from counts (at least 30 chain choices of the German arm against
at most 2) is met by the count with the side key in the third column from the right.  The earlier tables are
unchanged; the new ones are in the two JSON files.  For the H55 sheet the three rules will be reported side by
side, with the places that depend on a tie as a column of their own, as you ask.

## Correction (26 Dec 2026): what model A1 had seen of 1927

I wrote above that the first reading was made with "nothing of 1927 in model, vocabulary or language model".
For vocabulary and language model that holds (`lm_with_1927` and `vocab_with_1927` are false in the reading's
record).  For the model it does not: A1 (`f2_joint_a1_p1r6z_s1`) was trained with 35 % synthetic lines whose word
sequences were drawn also from the 1927 working draft; only A1c was trained with `--synth-no-1927` (its
`args.json` records the switch, A1's does not; notebook, "1927, arm C").  A1 saw no photograph of 1927.  The
adviser found this ([occurrence.md](../../../advice/adviser/59-h39/occurrence.md)).  No count in this file
changes.  What changes is how far a word of the first reading that agrees with the draft can be called
independent of it: the first reading had met the draft's word sequences as text.  On all counted blocks the two
models differed by 0.6 points of word error (notebook, arms P and C), so the effect is small, but it is not nil,
and the row test of this file should be read with A1c as the clean optical source, as the adviser's controls do.

## The dependency arm (`q4_dependency_requested`, `q4_dependency_control`), scored (26 Dec 2026, 21:43 UTC)

Your commit 71b81430 ([plan](../../../advice/adviser/59-h39/context.md)).  Both envelopes match `envelope_sha256`
in `adviser/q4_dependency.json`; both decrypted tables match `sha256` there (2 of 2); the scoring table is the
one committed (`c90c8697…4839c`).  The scorer is the file as at 0dbd0d1f, the one that scored all your earlier
tables: 6bec597 with the split by production added when the first tables were scored (it adds subsets and
changes no other count; the heading of this file says "unchanged since 6bec597", which is true of every count
except those subsets).

Your totals are reproduced, 135 lines a table:

| arm | choice | unclear | unstable | missing |
|---|---:|---:|---:|---:|
| `q4_dependency_requested` | 1 | 19 | 1 | 114 |
| `q4_dependency_control` | 0 | 20 | 0 | 115 |

**No split by side is given, on purpose.**  The requested arm decides at one place.  Any count of that one place
against the draft or against the referee of H39, in the whole set or in a subset, would be a statement about a
place you know, and so would hand you the key there.  What the two tables say in aggregate is what your own
counts say: with the evidence it asked for, the reader decides at 1 of the 71 pairs, with unrelated rows at
none.  One place is no difference, and nothing about the readings can be read off it.

**A caution on the tables above, seen while writing this.**  The rows of `q4_ink` by subset rest on eight
decided places and have cells of one or two.  Whoever holds the votes can read the draft's side at such a
place from them.  They are development places and the tables stay as published, but those eight places
should count as disclosed to you.  From here on I give no split in which a cell rests on fewer than five
decided places.
