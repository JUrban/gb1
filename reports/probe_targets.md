# PROBE: does another training target let a small reader learn the new hand from less data?

*25 Dec 2026.  Report of a research agent (Claude Opus) working to a brief of the main worker; one of seven studies
on reading words the recogniser has never seen (`notes/NOTEBOOK.md`, 24 Dec 23:43, "Change of direction").  Its log was
checked: it read project data and models and wrote only in its own folder; no test page, nothing of the 1927
lecture.  The text below is the agent's, unchanged except for file names.  Scripts as they ran: `scripts/probe/`
(they expect to lie in `data/agents/probe/`, with the scheme definitions of `scripts/probe/schemes.py` in
`data/agents/_shared/`); every number: `reports/probe_targets.tsv`; figure: `reports/figures/probe_curves.png`.
Schemes: r0 spelling, r1 spelling without silent letters, r2 vowels as one class, r3 consonant skeleton, r4 r2
without the inflection ending.*

## Answer

**No, not in this test.** Heads that output a written form (r1-r4) make fewer symbol errors and get more keys exactly right than heads that output spelling (r0). The advantage is that the question is easier. Asked the same question (the consonants of the word), or asked to name the word, no scheme beats spelling reliably, and r3 and r4 are worse on new words.

- **New words, look-up without context, all training lines:** r0 16.4 %, r1 16.0, r2 14.8, r3 11.0, r4 7.6 (580 readings = 290 word places x 2 seeds). r3 minus r0 = -5.3 points [-9.2, -1.5]; r4 minus r0 = -8.8 [-12.4, -5.4]; r1 and r2 cannot be told from r0.
- **New words, with the word-trigram decoder:** r0 26.2 %, r1 26.7, r2 25.5, r3 20.7, r4 20.2.
- **The one gain:** r2 at 25 % of the lines names 1.5 points more of all words in context [+0.2, +2.7] (55.6 -> 57.1 %, 5,544 readings) and 1.7 points more by look-up [+0.5, +3.0]. It comes from words already seen 3 or more times, not from new ones, and with context it is gone at 50 % and 100 %.
- **More Bernays lines do little for new words while the encoder is frozen:** look-up goes 16.6 % (no lines) -> 11.4 (10 %) -> 13.9 -> 14.0 -> 16.4 % (all lines). With context it does rise, 19.0 -> 26.2 %. Over the same range all words in context rise 47.1 -> 65.3 %.
- **What moved new words was adapting the encoder.** Same head, same words, spelling target, with context: frozen second-hand encoder 25.5 % (100 % of the lines, subset 0), top three encoder layers trained on only 25 % of the lines 29.3 %, encoder fully trained on this hand 39.0 % (each of 290). The arms differ in more than the encoder (see Limits).

"New words" are the letter words of the held-out lines that occur nowhere in the other four folds: 170 places in fold 0 and 120 in fold 1 (151 and 104 different words). Brackets are 95 % intervals.

## Method

- **Features.** Every line goes once through `p1_fh_r6z_s1`, which never saw Bernays; the 256 numbers per frame (one frame per 2 px) before the output layer are stored. 1,223 Bernays lines, plus one augmented copy of each, and 2,200 Faulhaber lines.
- **Head.** Four convolution blocks of width 192, CTC loss. **Each scheme's head is first trained on 2,000 Faulhaber lines with that scheme's targets**, then on the Bernays lines. This is a change from the brief: it matches the real situation (know the system from one hand, move to another), and gives a point at zero Bernays lines.
- **Data.** Folds 0 and 1 held out in turn; training on the other four folds (971 and 1,014 lines, `!` lines included). Subsets of 10, 25 and 50 % are nested, three draws each; 100 % has two seeds. Scored: the 351 lines without `!`, 1,848 letter words of two or more letters.
- **Look-up.** The key read is looked up among about 64,400 words of the fold lexicon: same key, else nearest key by edit distance, ties to the likeliest word (fold language model unigram).
- **With context (added).** Because an ambiguous key is meant to be resolved by context, the project's beam search with the fold's word trigram was also run over keys. Its settings were tuned for spelling and were not re-tuned. Every line starts without context.
- **Consonants (added).** Every reading is reduced to its r3 key and compared with the r3 key of the true word, so all schemes answer one question.
- **Intervals.** 4,000 resamples of the lines, the same lines for both schemes, both folds pooled.

## Learning curves (`figures/probe_curves.png`)

Difference to r0 in points with its interval. n: 1,848 at 0 %, 5,544 at 10-50 %, 3,696 at 100 %; for new words 290 / 870 / 580.

| measure | lines | r0 | r1 | r2 | r3 | r4 |
|---|---|---|---|---|---|---|
| symbol error, own alphabet | 25 % | 40.0 | -1.1 [-1.5,-0.7] | -3.6 [-4.2,-3.0] | -2.5 [-3.2,-1.8] | -2.9 [-3.5,-2.2] |
| | 100 % | 32.0 | -0.4 [-0.9,+0.1] | -2.6 [-3.3,-1.9] | -1.9 [-2.7,-1.2] | -2.0 [-2.7,-1.4] |
| new words, key right | 100 % | 3.1 | +1.6 [+0.0,+3.2] | +3.6 [+1.3,+6.1] | +7.2 [+4.4,+10.2] | +4.7 [+2.3,+7.2] |
| new words, consonants right | 25 % | 9.9 | -2.0 [-3.8,+0.0] | -2.4 [-4.7,-0.3] | -3.0 [-5.1,-1.0] | -2.9 [-5.4,-0.7] |
| | 100 % | 14.0 | -1.0 [-4.2,+2.1] | -0.7 [-3.8,+2.5] | -3.6 [-6.8,-0.5] | -4.3 [-7.7,-1.0] |
| new words, look-up | 0 % | 16.6 | -2.4 [-5.5,+0.7] | -3.4 [-7.2,+0.4] | -5.2 [-9.0,-1.8] | -8.3 [-12.3,-4.4] |
| | 25 % | 13.9 | -1.7 [-4.0,+0.5] | -1.0 [-4.1,+2.0] | -4.6 [-7.6,-1.7] | -9.4 [-12.4,-6.4] |
| | 100 % | 16.4 | -0.3 [-3.4,+2.7] | -1.6 [-5.3,+2.2] | -5.3 [-9.2,-1.5] | -8.8 [-12.4,-5.4] |
| all words, look-up | 25 % | 33.6 | +0.8 [-0.3,+1.9] | +1.7 [+0.5,+3.0] | +1.3 [-0.1,+2.8] | -1.2 [-2.7,+0.3] |
| | 100 % | 44.2 | +0.4 [-1.0,+1.8] | +0.7 [-0.9,+2.3] | +0.7 [-0.9,+2.3] | -2.4 [-4.0,-0.8] |
| new words, context | 25 % | 20.2 | +1.5 [-1.3,+4.3] | +2.2 [-0.9,+5.2] | -2.4 [-5.8,+0.8] | -4.1 [-7.8,-0.6] |
| | 100 % | 26.2 | +0.5 [-2.6,+3.8] | -0.7 [-4.5,+3.2] | -5.5 [-10.4,-0.9] | -6.0 [-10.3,-1.8] |
| all words, context | 0 % | 47.1 | -1.0 [-2.2,+0.3] | -4.3 [-6.4,-2.3] | -5.3 [-7.4,-3.1] | -6.1 [-8.2,-4.0] |
| | 10 % | 49.5 | -0.1 [-1.2,+1.0] | +0.0 [-1.5,+1.4] | -0.8 [-2.3,+0.7] | -2.6 [-4.0,-1.1] |
| | 25 % | 55.6 | +1.2 [-0.0,+2.3] | +1.5 [+0.2,+2.7] | -0.7 [-2.2,+0.7] | -2.7 [-4.2,-1.1] |
| | 50 % | 60.9 | +0.6 [-0.4,+1.6] | +0.1 [-1.2,+1.3] | -1.8 [-3.1,-0.6] | -4.3 [-5.7,-2.8] |
| | 100 % | 65.3 | +0.5 [-0.7,+1.6] | -0.6 [-2.1,+0.8] | -2.1 [-3.7,-0.6] | -3.8 [-5.3,-2.1] |

**How many lines are needed?** With context, to name 55 % of all words: about 250 lines for r0, r1, r2 and r3, and more for r4 (52.9 % there). To reach 60 %: about 500 lines for r0, r1 and r2; r3 and r4 only pass it with all 993. No scheme shortens the curve by a useful amount. On new words no scheme got beyond 27 % with frozen features.

By frequency in the training subset actually used, 100 % of the lines, look-up (n = 580 / 542 / 750 / 1,824):

| | never | 1-2 | 3-9 | 10+ |
|---|---|---|---|---|
| r0 | 16.4 | 27.5 | 40.9 | 59.3 |
| r1 | 16.0 | 31.4 | 40.4 | 59.3 |
| r2 | 14.8 | 25.3 | 40.7 | 62.1 |
| r3 | 11.0 | 27.9 | 42.9 | 61.6 |
| r4 | 7.6 | 22.0 | 38.8 | 59.8 |

r2 minus r0 in the 10+ bin is +2.7 [+0.6, +4.9]. All bins, sizes and folds are in `probe_targets.tsv`.

**Ambiguity alone costs little for r1 and r2.** With a perfect key the look-up names the never-seen words at 95.9 / 94.7 / 89.4 / 75.9 / 57.6 % for r0-r4 (fold 0, n = 170) and 88.3 / 88.3 / 86.7 / 69.2 / 50.0 % (fold 1, n = 120). For r3 and r4 it is a heavy price.

**The two folds.** Settings were chosen on fold 0. Fold 1 agrees on the main points: r2 shows no gain on all words at 100 % (-0.4 look-up, -0.9 context); on new words r3 loses 10.8 points by look-up and r4 12.5. In fold 0 r3 is ahead of r0 on all words by look-up (+2.9 [+0.6, +5.3]); fold 1 does not confirm it (-1.4 [-3.4, +0.5]).

## Controls

| run (both folds) | r0 | r1 | r2 | r3 | r4 |
|---|---|---|---|---|---|
| encoder that has seen Bernays (`a1`), 100 %: new words, look-up (n = 290) | 33.1 | 29.3 | 29.0 | 24.1 | 16.6 |
| same: all words, context (n = 1,848) | 77.2 | 77.6 | 76.2 | 74.2 | 71.4 |
| features after encoder layer 3, 100 %: new words, look-up (n = 290) | 16.2 | 16.2 | 15.2 | 11.4 | 6.2 |
| same: all words, context (n = 1,848) | 67.8 | 68.2 | 67.6 | 65.7 | 62.2 |
| head without the Faulhaber start, 100 %: new words, look-up (n = 290) | 14.1 | 14.1 | 11.7 | 10.0 | 5.5 |
| encoder layers 4-6 trained too, 25 %: new words, context (n = 290) | 29.3 | | 29.7 | | |
| same: all words, context (n = 1,848) | 64.8 | | 63.5 | | |
| shuffled transcriptions, 100 %: all words, look-up (n = 1,848) | 0.2 | | 0.1 | | |
| same: with context | 3.3 | | 1.1 | | |

- The obvious objection is that the last encoder layer was trained for spelling and so favours r0. Layer 3 and the trained upper layers were run to test it, and the picture is the same. They reduce the objection; they do not remove it, because all these layers learnt under a spelling target.
- The shuffled control shows the measures are not high by chance.

## What this means for the hypothesis

- "The target is wrong" is not supported as the main reason why new words fail. A head trained on spelling gets the consonants of a new word right at least as often as a head trained on consonants only (14.0 against 10.3 %). Leaving letters out of the target did not make the outline easier to read.
- Lower symbol error or more exact keys must not be used to choose a target scheme: r3 is best on exact keys and second worst at naming new words.
- The bottleneck in this set-up looks like the features, i.e. how this hand's outlines are seen. That is a reading of the encoder comparison, not a controlled test.
- **I would not start a full training run for a new target on this evidence.** If one is run anyway, r2 is the only candidate, against r0 with the same seeds, judged on named words. An effect of up to about 3-4 points on new words in either direction cannot be excluded here.

## Limits

- Frozen features and small heads, not a full training run. A network trained from the start on written forms, on both hands, could behave differently; this study cannot show it.
- These readers are weak (32 % symbol error for r0 with all lines, 16 % on the `a1` features).
- The rules in `schemes.py` are hypotheses about the script. A key made from what is really on the paper was not tested; nor was scheme "b1", which is not in that file.
- Only 290 new word places. Repeated draws and seeds re-read the same places, and the intervals resample lines, not training draws. Hundreds of comparisons are in the tables, without correction, so the single r2 gain at 25 % (lower end +0.2) is weak evidence.
- `a1` differs from the frozen encoder in more than having seen the hand: it also trained on synthetic lines and word crops, and it saw the lines on which its heads were then trained.
- Training steps (400 / 600 / 1,000 / 2,000 by size) were set after a pilot on fold 0 with r0 and r2 only. The pilot tried up to 600 steps at 25 % and 1,200 at 100 %, more steps were still helping, and the final values for 10, 50 and 100 % were not themselves piloted. The brief's linear and BiLSTM heads were dropped after short pilots: the linear head was much weaker (76 % symbol error at 200 steps), the BiLSTM too slow to train in the budget. Those first pilot files were deleted.
- The upper-layer arm ran for r0 and r2 only, one draw, 25 % of the lines. Its r2 output layer started at a disadvantage, since it had no training on Faulhaber.
- Subsets are random lines, so even 10 % covers most pages. Whole pages would be a harder and more realistic case.
- The lexicon and language model of a fold always contain all its training pages, also when the head saw only 10 %. This is the same for every scheme.
- "look-up+prior" in the tables uses a weight of 0.2 that was set by hand.

## Files (in the agent's folder `data/agents/probe/`, not in the repository except as named above)

- `tables.tsv`, `tables.json`, `analyse.txt`: every number (`new*` = the fixed new words, `never` = not in the subset used); `curves.png`.
- `items.py` line lists; `extract.py` features; `train.py` heads; `runs.py`, `queue.sh` the runs; `pilot2.py` pilot; `lookup.py`, `near.cpp` look-up; `score.py` word records; `lmdecode.py`, `fast_v.cpp` search over keys; `analyse.py` tables; `plot.py`.
- `runs/`, `scored/`, `decoded/`: readings, word records and decoded lines per run. Do not commit `feats/` (3.5 GB, a cache) or the `runs/*.npz` files (1.5 GB, output probabilities); `feats/` can be deleted.
