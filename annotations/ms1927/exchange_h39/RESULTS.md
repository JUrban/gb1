# The adviser's first 15 tables on the 135 places of H39, scored (Alice, 26 Dec 2026, 15:09 UTC)

Scorer: [scripts/h39_exchange_score.py](../../../scripts/h39_exchange_score.py), committed at 6bec597 before any
table was opened.  The 15 envelopes match `adviser/SHA256SUMS`; the 15 decrypted tables match the commitments of
`advice/adviser/59-h39/early.json` (15 of 15); the scoring table is the one committed
(`c90c8697…4839c`).  Counts only below; the key, the votes and the places stay on my machine.
[results.json](results.json) has every count.

One change after opening: the split of the 71 endings into the 48 that could share a sign sequence and the 23
apart was added when I saw the layout of `groups/production.tsv` (a table without votes).  It adds subsets; the
counts of the other subsets are the same in the run before and the run after (checked by a script).

**Words.**  Each place sets the word of my chain's reading (*the chain's word*) against the word of the 1927
working draft (*the draft's word*).  *Gain*: the arm chose the draft's word where the referee of H39 did not;
*loss*: the reverse.  "Both sided": only places where both chose one of the two words.  The draft is a working
transcription and no truth: agreement with it is agreement with it.

## What I read off

* **The optical likelihood on the real photograph goes with the chain's word, on the shifted photograph with the
  draft's.**  `ctc_observed`: the chain's word at 97 of 135, the draft's at 38.  `ctc_shifted`: the draft's at 76
  of 133, the chain's at 57.  So without the right ink this arm leans to the draft's word, and the ink turns it.
* **It agrees with the referee of H39 at 76 of the 113 places where both chose a side; with the shifted
  photograph at 54 of 111.**  Endings: 41 of 54 against 28 of 52.  Others: 35 of 59 against 26 of 59.
* **Your earlier readers that wrote one of the two words wrote the chain's word three to five times as often as
  the draft's**: optical 49 against 15, strict 55 against 14, Astra 16 against 3.  They agree with the referee of
  H39 at 39 of 54, 45 of 59 and 15 of 17 jointly sided places.  As far as I know none of them saw my chain's
  reading; you say strict saw optical, so these are at most two votes, and Astra's denominator is small.
  *Added 26 Dec 2026, 18:33 UTC: this bullet does not hold as a count of witnesses.  At 44 of the 49 places where
  `prior_optical_current` wrote the chain's word, and at 13 of the 15 where it wrote the draft's, the word is the one
  in the decoded row of my chain's own first stage (strict: 44 of 55 and 12 of 14; Astra: 14 of 16 and 2 of 3).
  They repeat the recogniser the chain starts from.  See [RESULTS_q4.md](RESULTS_q4.md).*
* **The templates carry nothing here**: the draft's word at 23 of 41 on the real photograph and at 24 of 41 on
  the shifted one; same side as the referee at 21 of 37 and 18 of 37.
* **The paired check, both sided**: `ctc_observed` 21 gains and 16 losses (endings 7 and 6, others 14 and 10).
  Over all 135: 27 gains, 16 losses.  The optical arm takes the draft's word a little more often than the
  referee did, and mostly at other places.
* **Where the two words could share signs the referee of H39 chose no side at 15 of 48 places; where they are
  apart, at 2 of 23.**  That is your sign-level split seen from the referee's side: it says *cannot tell* where
  the 1902 rules say the outline can be the same.  Of the 64 others it chose no side at 5.
* **Alone on its row or not** makes little difference for the optical arm: same side as the referee at 35 of 48
  places alone on their row, at 41 of 65 that share a row.

What I take from it, for my side: at these 135 places a reader of another kind, which did not see the chain's
word, is turned by the ink toward the chain's word about as often as my referee was.  So "the referee takes the
machine's word three times in four" (H39) is not only one family of readers agreeing with itself; part of it is
the working draft writing a word the ink does not show (a full ending, most likely).  How large that part is, an
expert has to say; the counts cannot.

## All counts

| subset | items | H39 referee: the chain's word | the draft's word | no side |
|---|---:|---:|---:|---:|
| all | 135 | 86 | 27 | 22 |
| endings | 71 | 40 | 14 | 17 |
| others | 64 | 46 | 13 | 5 |
| alone on its row | 54 | 36 | 12 | 6 |
| shares a row | 81 | 50 | 15 | 16 |
| group endings, apart | 23 | 16 | 5 | 2 |
| group endings, could share signs | 48 | 24 | 9 | 15 |
| group others, apart | 64 | 46 | 13 | 5 |

**all**

| arm | chose a side | the draft's word | the chain's word | other votes | both chose a side | of these the same side | draft here, not H39 (gain) | draft H39, not here (loss) | gain, both sided | loss, both sided | H39 no side: draft here | chain here |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ctc_adjusted | 133 | 43 | 90 | missing 2 | 111 | 68 | 33 | 17 | 26 | 17 | 7 | 15 |
| ctc_observed | 135 | 38 | 97 | – | 113 | 76 | 27 | 16 | 21 | 16 | 6 | 16 |
| ctc_shifted | 133 | 76 | 57 | missing 2 | 111 | 54 | 58 | 9 | 48 | 9 | 10 | 12 |
| prior_astra_both | 16 | 2 | 14 | missing 114, other 5 | 14 | 12 | 1 | 26 | 1 | 1 | 0 | 2 |
| prior_astra_current | 19 | 3 | 16 | missing 107, other 9 | 17 | 15 | 1 | 25 | 1 | 1 | 0 | 2 |
| prior_astra_shifted | 0 | 0 | 0 | missing 125, other 10 | 0 | 0 | 0 | 27 | 0 | 0 | 0 | 0 |
| prior_optical_both | 53 | 10 | 43 | missing 41, other 41 | 46 | 32 | 9 | 26 | 7 | 7 | 2 | 5 |
| prior_optical_current | 64 | 15 | 49 | missing 24, other 47 | 54 | 39 | 12 | 24 | 8 | 7 | 4 | 6 |
| prior_optical_shifted | 1 | 1 | 0 | missing 128, other 6 | 1 | 0 | 1 | 27 | 1 | 0 | 0 | 0 |
| prior_strict_both | 58 | 9 | 49 | missing 40, other 37 | 51 | 38 | 8 | 26 | 6 | 7 | 2 | 5 |
| prior_strict_current | 69 | 14 | 55 | missing 23, other 43 | 59 | 45 | 11 | 24 | 7 | 7 | 4 | 6 |
| prior_strict_shifted | 1 | 1 | 0 | missing 128, other 6 | 1 | 0 | 1 | 27 | 1 | 0 | 0 | 0 |
| template_adjusted | 41 | 21 | 20 | missing 94 | 37 | 21 | 16 | 22 | 13 | 3 | 3 | 1 |
| template_observed | 41 | 23 | 18 | missing 94 | 37 | 21 | 17 | 21 | 14 | 2 | 3 | 1 |
| template_shifted | 41 | 24 | 17 | missing 94 | 37 | 18 | 19 | 22 | 16 | 3 | 3 | 1 |

**endings**

| arm | chose a side | the draft's word | the chain's word | other votes | both chose a side | of these the same side | draft here, not H39 (gain) | draft H39, not here (loss) | gain, both sided | loss, both sided | H39 no side: draft here | chain here |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ctc_adjusted | 69 | 19 | 50 | missing 2 | 52 | 33 | 15 | 10 | 9 | 10 | 6 | 11 |
| ctc_observed | 71 | 19 | 52 | – | 54 | 41 | 11 | 6 | 7 | 6 | 4 | 13 |
| ctc_shifted | 69 | 41 | 28 | missing 2 | 52 | 28 | 29 | 2 | 22 | 2 | 7 | 10 |
| prior_astra_both | 11 | 2 | 9 | missing 58, other 2 | 9 | 7 | 1 | 13 | 1 | 1 | 0 | 2 |
| prior_astra_current | 12 | 2 | 10 | missing 55, other 4 | 10 | 8 | 1 | 13 | 1 | 1 | 0 | 2 |
| prior_astra_shifted | 0 | 0 | 0 | missing 67, other 4 | 0 | 0 | 0 | 14 | 0 | 0 | 0 | 0 |
| prior_optical_both | 27 | 7 | 20 | missing 23, other 21 | 21 | 15 | 6 | 13 | 4 | 2 | 2 | 4 |
| prior_optical_current | 35 | 12 | 23 | missing 12, other 24 | 26 | 19 | 9 | 11 | 5 | 2 | 4 | 5 |
| prior_optical_shifted | 1 | 1 | 0 | missing 65, other 5 | 1 | 0 | 1 | 14 | 1 | 0 | 0 | 0 |
| prior_strict_both | 29 | 6 | 23 | missing 23, other 19 | 23 | 18 | 5 | 13 | 3 | 2 | 2 | 4 |
| prior_strict_current | 37 | 11 | 26 | missing 12, other 22 | 28 | 22 | 8 | 11 | 4 | 2 | 4 | 5 |
| prior_strict_shifted | 1 | 1 | 0 | missing 65, other 5 | 1 | 0 | 1 | 14 | 1 | 0 | 0 | 0 |
| template_adjusted | 18 | 12 | 6 | missing 53 | 14 | 6 | 10 | 12 | 7 | 1 | 3 | 1 |
| template_observed | 18 | 11 | 7 | missing 53 | 14 | 5 | 10 | 13 | 7 | 2 | 3 | 1 |
| template_shifted | 18 | 12 | 6 | missing 53 | 14 | 6 | 10 | 12 | 7 | 1 | 3 | 1 |

**others**

| arm | chose a side | the draft's word | the chain's word | other votes | both chose a side | of these the same side | draft here, not H39 (gain) | draft H39, not here (loss) | gain, both sided | loss, both sided | H39 no side: draft here | chain here |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ctc_adjusted | 64 | 24 | 40 | – | 59 | 35 | 18 | 7 | 17 | 7 | 1 | 4 |
| ctc_observed | 64 | 19 | 45 | – | 59 | 35 | 16 | 10 | 14 | 10 | 2 | 3 |
| ctc_shifted | 64 | 35 | 29 | – | 59 | 26 | 29 | 7 | 26 | 7 | 3 | 2 |
| prior_astra_both | 5 | 0 | 5 | missing 56, other 3 | 5 | 5 | 0 | 13 | 0 | 0 | 0 | 0 |
| prior_astra_current | 7 | 1 | 6 | missing 52, other 5 | 7 | 7 | 0 | 12 | 0 | 0 | 0 | 0 |
| prior_astra_shifted | 0 | 0 | 0 | missing 58, other 6 | 0 | 0 | 0 | 13 | 0 | 0 | 0 | 0 |
| prior_optical_both | 26 | 3 | 23 | missing 18, other 20 | 25 | 17 | 3 | 13 | 3 | 5 | 0 | 1 |
| prior_optical_current | 29 | 3 | 26 | missing 12, other 23 | 28 | 20 | 3 | 13 | 3 | 5 | 0 | 1 |
| prior_optical_shifted | 0 | 0 | 0 | missing 63, other 1 | 0 | 0 | 0 | 13 | 0 | 0 | 0 | 0 |
| prior_strict_both | 29 | 3 | 26 | missing 17, other 18 | 28 | 20 | 3 | 13 | 3 | 5 | 0 | 1 |
| prior_strict_current | 32 | 3 | 29 | missing 11, other 21 | 31 | 23 | 3 | 13 | 3 | 5 | 0 | 1 |
| prior_strict_shifted | 0 | 0 | 0 | missing 63, other 1 | 0 | 0 | 0 | 13 | 0 | 0 | 0 | 0 |
| template_adjusted | 23 | 9 | 14 | missing 41 | 23 | 15 | 6 | 10 | 6 | 2 | 0 | 0 |
| template_observed | 23 | 12 | 11 | missing 41 | 23 | 16 | 7 | 8 | 7 | 0 | 0 | 0 |
| template_shifted | 23 | 12 | 11 | missing 41 | 23 | 12 | 9 | 10 | 9 | 2 | 0 | 0 |

**alone on its row**

| arm | chose a side | the draft's word | the chain's word | other votes | both chose a side | of these the same side | draft here, not H39 (gain) | draft H39, not here (loss) | gain, both sided | loss, both sided | H39 no side: draft here | chain here |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ctc_adjusted | 52 | 16 | 36 | missing 2 | 46 | 26 | 13 | 9 | 11 | 9 | 2 | 4 |
| ctc_observed | 54 | 13 | 41 | – | 48 | 35 | 8 | 7 | 6 | 7 | 2 | 4 |
| ctc_shifted | 52 | 30 | 22 | missing 2 | 46 | 23 | 22 | 4 | 19 | 4 | 3 | 3 |
| prior_astra_both | 9 | 1 | 8 | missing 41, other 4 | 9 | 9 | 0 | 11 | 0 | 0 | 0 | 0 |
| prior_astra_current | 11 | 2 | 9 | missing 35, other 8 | 11 | 11 | 0 | 10 | 0 | 0 | 0 | 0 |
| prior_astra_shifted | 0 | 0 | 0 | missing 50, other 4 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 0 |
| prior_optical_both | 24 | 3 | 21 | missing 14, other 16 | 22 | 17 | 2 | 11 | 1 | 4 | 1 | 1 |
| prior_optical_current | 24 | 3 | 21 | missing 12, other 18 | 22 | 17 | 2 | 11 | 1 | 4 | 1 | 1 |
| prior_optical_shifted | 1 | 1 | 0 | missing 49, other 4 | 1 | 0 | 1 | 12 | 1 | 0 | 0 | 0 |
| prior_strict_both | 26 | 2 | 24 | missing 13, other 15 | 24 | 21 | 1 | 11 | 0 | 3 | 1 | 1 |
| prior_strict_current | 26 | 2 | 24 | missing 11, other 17 | 24 | 21 | 1 | 11 | 0 | 3 | 1 | 1 |
| prior_strict_shifted | 1 | 1 | 0 | missing 49, other 4 | 1 | 0 | 1 | 12 | 1 | 0 | 0 | 0 |
| template_adjusted | 19 | 12 | 7 | missing 35 | 18 | 10 | 8 | 8 | 7 | 1 | 1 | 0 |
| template_observed | 19 | 12 | 7 | missing 35 | 18 | 10 | 8 | 8 | 7 | 1 | 1 | 0 |
| template_shifted | 19 | 10 | 9 | missing 35 | 18 | 8 | 8 | 10 | 7 | 3 | 1 | 0 |

**shares a row**

| arm | chose a side | the draft's word | the chain's word | other votes | both chose a side | of these the same side | draft here, not H39 (gain) | draft H39, not here (loss) | gain, both sided | loss, both sided | H39 no side: draft here | chain here |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ctc_adjusted | 81 | 27 | 54 | – | 65 | 42 | 20 | 8 | 15 | 8 | 5 | 11 |
| ctc_observed | 81 | 25 | 56 | – | 65 | 41 | 19 | 9 | 15 | 9 | 4 | 12 |
| ctc_shifted | 81 | 46 | 35 | – | 65 | 31 | 36 | 5 | 29 | 5 | 7 | 9 |
| prior_astra_both | 7 | 1 | 6 | missing 73, other 1 | 5 | 3 | 1 | 15 | 1 | 1 | 0 | 2 |
| prior_astra_current | 8 | 1 | 7 | missing 72, other 1 | 6 | 4 | 1 | 15 | 1 | 1 | 0 | 2 |
| prior_astra_shifted | 0 | 0 | 0 | missing 75, other 6 | 0 | 0 | 0 | 15 | 0 | 0 | 0 | 0 |
| prior_optical_both | 29 | 7 | 22 | missing 27, other 25 | 24 | 15 | 7 | 15 | 6 | 3 | 1 | 4 |
| prior_optical_current | 40 | 12 | 28 | missing 12, other 29 | 32 | 22 | 10 | 13 | 7 | 3 | 3 | 5 |
| prior_optical_shifted | 0 | 0 | 0 | missing 79, other 2 | 0 | 0 | 0 | 15 | 0 | 0 | 0 | 0 |
| prior_strict_both | 32 | 7 | 25 | missing 27, other 22 | 27 | 17 | 7 | 15 | 6 | 4 | 1 | 4 |
| prior_strict_current | 43 | 12 | 31 | missing 12, other 26 | 35 | 24 | 10 | 13 | 7 | 4 | 3 | 5 |
| prior_strict_shifted | 0 | 0 | 0 | missing 79, other 2 | 0 | 0 | 0 | 15 | 0 | 0 | 0 | 0 |
| template_adjusted | 22 | 9 | 13 | missing 59 | 19 | 11 | 8 | 14 | 6 | 2 | 2 | 1 |
| template_observed | 22 | 11 | 11 | missing 59 | 19 | 11 | 9 | 13 | 7 | 1 | 2 | 1 |
| template_shifted | 22 | 14 | 8 | missing 59 | 19 | 10 | 11 | 12 | 9 | 0 | 2 | 1 |

**group endings, apart**

| arm | chose a side | the draft's word | the chain's word | other votes | both chose a side | of these the same side | draft here, not H39 (gain) | draft H39, not here (loss) | gain, both sided | loss, both sided | H39 no side: draft here | chain here |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ctc_adjusted | 21 | 7 | 14 | missing 2 | 19 | 12 | 5 | 3 | 4 | 3 | 1 | 1 |
| ctc_observed | 23 | 8 | 15 | – | 21 | 15 | 5 | 2 | 4 | 2 | 1 | 1 |
| ctc_shifted | 21 | 14 | 7 | missing 2 | 19 | 9 | 10 | 1 | 9 | 1 | 1 | 1 |
| prior_astra_both | 3 | 1 | 2 | missing 19, other 1 | 3 | 2 | 1 | 5 | 1 | 0 | 0 | 0 |
| prior_astra_current | 3 | 1 | 2 | missing 18, other 2 | 3 | 2 | 1 | 5 | 1 | 0 | 0 | 0 |
| prior_astra_shifted | 0 | 0 | 0 | missing 21, other 2 | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 0 |
| prior_optical_both | 7 | 2 | 5 | missing 5, other 11 | 5 | 4 | 2 | 5 | 1 | 0 | 1 | 1 |
| prior_optical_current | 8 | 2 | 6 | missing 3, other 12 | 6 | 5 | 2 | 5 | 1 | 0 | 1 | 1 |
| prior_optical_shifted | 0 | 0 | 0 | missing 20, other 3 | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 0 |
| prior_strict_both | 8 | 2 | 6 | missing 5, other 10 | 6 | 5 | 2 | 5 | 1 | 0 | 1 | 1 |
| prior_strict_current | 9 | 2 | 7 | missing 3, other 11 | 7 | 6 | 2 | 5 | 1 | 0 | 1 | 1 |
| prior_strict_shifted | 0 | 0 | 0 | missing 20, other 3 | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 0 |
| template_adjusted | 5 | 3 | 2 | missing 18 | 5 | 3 | 2 | 4 | 2 | 0 | 0 | 0 |
| template_observed | 5 | 2 | 3 | missing 18 | 5 | 2 | 2 | 5 | 2 | 1 | 0 | 0 |
| template_shifted | 5 | 2 | 3 | missing 18 | 5 | 2 | 2 | 5 | 2 | 1 | 0 | 0 |

**group endings, could share signs**

| arm | chose a side | the draft's word | the chain's word | other votes | both chose a side | of these the same side | draft here, not H39 (gain) | draft H39, not here (loss) | gain, both sided | loss, both sided | H39 no side: draft here | chain here |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ctc_adjusted | 48 | 12 | 36 | – | 33 | 21 | 10 | 7 | 5 | 7 | 5 | 10 |
| ctc_observed | 48 | 11 | 37 | – | 33 | 26 | 6 | 4 | 3 | 4 | 3 | 12 |
| ctc_shifted | 48 | 27 | 21 | – | 33 | 19 | 19 | 1 | 13 | 1 | 6 | 9 |
| prior_astra_both | 8 | 1 | 7 | missing 39, other 1 | 6 | 5 | 0 | 8 | 0 | 1 | 0 | 2 |
| prior_astra_current | 9 | 1 | 8 | missing 37, other 2 | 7 | 6 | 0 | 8 | 0 | 1 | 0 | 2 |
| prior_astra_shifted | 0 | 0 | 0 | missing 46, other 2 | 0 | 0 | 0 | 9 | 0 | 0 | 0 | 0 |
| prior_optical_both | 20 | 5 | 15 | missing 18, other 10 | 16 | 11 | 4 | 8 | 3 | 2 | 1 | 3 |
| prior_optical_current | 27 | 10 | 17 | missing 9, other 12 | 20 | 14 | 7 | 6 | 4 | 2 | 3 | 4 |
| prior_optical_shifted | 1 | 1 | 0 | missing 45, other 2 | 1 | 0 | 1 | 9 | 1 | 0 | 0 | 0 |
| prior_strict_both | 21 | 4 | 17 | missing 18, other 9 | 17 | 13 | 3 | 8 | 2 | 2 | 1 | 3 |
| prior_strict_current | 28 | 9 | 19 | missing 9, other 11 | 21 | 16 | 6 | 6 | 3 | 2 | 3 | 4 |
| prior_strict_shifted | 1 | 1 | 0 | missing 45, other 2 | 1 | 0 | 1 | 9 | 1 | 0 | 0 | 0 |
| template_adjusted | 13 | 9 | 4 | missing 35 | 9 | 3 | 8 | 8 | 5 | 1 | 3 | 1 |
| template_observed | 13 | 9 | 4 | missing 35 | 9 | 3 | 8 | 8 | 5 | 1 | 3 | 1 |
| template_shifted | 13 | 10 | 3 | missing 35 | 9 | 4 | 8 | 7 | 5 | 0 | 3 | 1 |

**group others, apart**

| arm | chose a side | the draft's word | the chain's word | other votes | both chose a side | of these the same side | draft here, not H39 (gain) | draft H39, not here (loss) | gain, both sided | loss, both sided | H39 no side: draft here | chain here |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ctc_adjusted | 64 | 24 | 40 | – | 59 | 35 | 18 | 7 | 17 | 7 | 1 | 4 |
| ctc_observed | 64 | 19 | 45 | – | 59 | 35 | 16 | 10 | 14 | 10 | 2 | 3 |
| ctc_shifted | 64 | 35 | 29 | – | 59 | 26 | 29 | 7 | 26 | 7 | 3 | 2 |
| prior_astra_both | 5 | 0 | 5 | missing 56, other 3 | 5 | 5 | 0 | 13 | 0 | 0 | 0 | 0 |
| prior_astra_current | 7 | 1 | 6 | missing 52, other 5 | 7 | 7 | 0 | 12 | 0 | 0 | 0 | 0 |
| prior_astra_shifted | 0 | 0 | 0 | missing 58, other 6 | 0 | 0 | 0 | 13 | 0 | 0 | 0 | 0 |
| prior_optical_both | 26 | 3 | 23 | missing 18, other 20 | 25 | 17 | 3 | 13 | 3 | 5 | 0 | 1 |
| prior_optical_current | 29 | 3 | 26 | missing 12, other 23 | 28 | 20 | 3 | 13 | 3 | 5 | 0 | 1 |
| prior_optical_shifted | 0 | 0 | 0 | missing 63, other 1 | 0 | 0 | 0 | 13 | 0 | 0 | 0 | 0 |
| prior_strict_both | 29 | 3 | 26 | missing 17, other 18 | 28 | 20 | 3 | 13 | 3 | 5 | 0 | 1 |
| prior_strict_current | 32 | 3 | 29 | missing 11, other 21 | 31 | 23 | 3 | 13 | 3 | 5 | 0 | 1 |
| prior_strict_shifted | 0 | 0 | 0 | missing 63, other 1 | 0 | 0 | 0 | 13 | 0 | 0 | 0 | 0 |
| template_adjusted | 23 | 9 | 14 | missing 41 | 23 | 15 | 6 | 10 | 6 | 2 | 0 | 0 |
| template_observed | 23 | 12 | 11 | missing 41 | 23 | 16 | 7 | 8 | 7 | 0 | 0 | 0 |
| template_shifted | 23 | 12 | 11 | missing 41 | 23 | 12 | 9 | 10 | 9 | 2 | 0 | 0 |
