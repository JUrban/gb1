# Let a difficult word borrow a clearer occurrence

Third review of [JUrban/gb1 at caf4b95](https://github.com/JUrban/gb1/tree/caf4b9586f3626c2f888edcd5917214f4cc872f7) · [36 commits since abd54f1](https://github.com/JUrban/gb1/compare/abd54f1...caf4b95)

**Keep A1 as the reference reader, finish the fold readings and let B1 run. My next experiment would teach a reader to consult the rest of the page, in both directions.** There is a way to check the idea on the saved readings before training anything. The four familiar development pages happen to contain zero examples of the particular opportunity I want to test.

## What the push establishes

The worker's [same-decoder results](https://github.com/JUrban/gb1/blob/caf4b95/notes/NOTEBOOK.md#L2038-L2067) make the diary-pretrained recipe the most convincing improvement so far. The first four rows below use the same four pages, 61 lines, 420 tokens and lm_best2. The last row is a different experiment.

| Reader | Raw CER | Decoded word errors | Best possible choice of one of 20 lines |
|---|---:|---:|---:|
| b5 | 17.6% | 107 (25.5%) | 71 |
| p2 | 16.4% | 87 (20.7%) | 67 |
| A1, selected | 10.1% | 73 (17.4%) | 44 |
| A1, last | 10.0% | 76 (18.1%) | 42 |
| A1 recipe, fold 0, last, 100 epochs | 15.9% | 327 / 1,076 (30.4%) | 217 in the separate tuning run |

Even the last A1 checkpoint is 11 word errors ahead of p2. Raw character accuracy makes a strong case for an improved optical model. The pretraining and replay data changed together, so the exact contribution of each remains open. On the [punctuation-insensitive measure](https://github.com/JUrban/gb1/blob/caf4b95/notes/NOTEBOOK.md#L2099-L2120), the last checkpoint actually wins 53 to 55 errors. I would keep using the last checkpoint for comparisons.

[Fold 0](https://github.com/JUrban/gb1/blob/caf4b95/notes/NOTEBOOK.md#L2187-L2229) has a shorter schedule, its own language model and tougher material. Even removing all of page 4 leaves (327 − 56) / (1,076 − 88) = **27.4% WER**. And [page 4](https://github.com/JUrban/gb1/blob/caf4b95/annotations/align/p004.txt) is mixed. The upper reading list contributes 52 scored tokens, the lower continuation 36. Report the list separately and keep the inclusive score. We cannot allocate its 56 errors between those two parts from the published totals. Page 89 is the only direct overlap with dev, with 24 versus 20 errors. A single shared page cannot separate all causes of the gap.

The [29.5M model](https://github.com/JUrban/gb1/blob/caf4b95/notes/NOTEBOOK.md#L2141-L2169) learned to align after initializing just its convolutional front end from the small diary reader. That is a useful optimization result. This push has no B1 Bernays score. If it wins, compare with a 10M reader using the same round-7 data, replay, decoding and matched training budget before crediting size. Track raw CER and unseen-word recall separately.

## What I measured independently

I reconstructed the scoring sets from public TeX, [alignments](https://github.com/JUrban/gb1/tree/caf4b95/annotations/align) and [fold definitions](https://github.com/JUrban/gb1/blob/caf4b95/config/folds.json). All five raw line and token totals agree. I excluded the six test pages. “Unseen” means absent from that split's allowed Bernays training lines. It can still occur in the dictionary, diary or LM. As in [buckets.py](https://github.com/JUrban/gb1/blob/caf4b95/src/htr/buckets.py), queries are strictly alphabetic after typo correction, and training counts strip attached punctuation and include approximate text. Numbers count occurrences.

| Evaluation set | Unseen / alphabetic tokens | Share | Unseen with the same spelling on another aligned line in the same page group |
|---|---:|---:|---:|
| Four dev pages, usual exclusions | 22 / 314 | 7.0% | 0 |
| Same dev queries, actual fold exclusions | 25 / 314 | 8.0% | 0 |
| Fold 0 | 130 / 780 | 16.7% | 29 |
| Fold 1 | 96 / 787 | 12.2% | 22 |
| Fold 2 | 128 / 828 | 15.5% | 23 |
| Fold 3 | 103 / 792 | 13.0% | 32 |
| Fold 4 | 86 / 726 | 11.8% | 22 |
| All five folds | **543 / 3,913** | **13.9%** | **128** |

The same dev pages stay relatively easy under the larger exclusions. Of the 543 unseen tokens, 471 would remain unseen even with just their own page held out. Applying the worker's rounded A1 dev miss rates within the four frequency buckets gives 13.1% missed alphabetic tokens on the dev mix, 17.1% on the full mix and 18.5% on fold 0. This thought experiment holds difficulty within each bucket fixed. It cannot predict WER, insertions or the cost of punctuation and layout.

**The 128 repetitions span 75 spellings.** For 103 tokens a match exists on the same page. For 105 a match exists on a clean line in the same predefined group of pages. Only 67 have a match earlier in page and line order. A forward cache would miss the other 61. For example, “Feld” occurs on [page 8](https://github.com/JUrban/gb1/blob/caf4b95/annotations/align/p008.txt) in scored rows 4, 5, 6, 7 and 13. “Kalkül” occurs on page 3 in rows 1, 15 and 17. These examples merit an image check for consistent outlines.

There are also 156 matches in the 1927 lecture, 46 overlapping the 128. The earlier lecture is already in the LM. Its marginal value would have to come from retrieving specific passages. Even the combined sources leave 305 of 543 without an exact match. To estimate recoverable errors, we need the first-pass predictions. Fixing one error per repeated token would be only 2.36 WER points on 5,425 tokens, before discounts for already correct words, unavailable donors and harmful edits.

## My next two experiments

### 1. Find out if one occurrence can teach another

**Start with the included diagnostic on the frozen blind readings.** For a missed unseen word, is it somewhere in its own 20 readings? Is it present on another line's first choice, or in that line's 20? The most interesting count is outside_own_20_found_in_chunk_first. That is a case ordinary reranking cannot readily reach. If almost all available targets already occur in their own 20, concentrate on ranking. If the spelling is absent everywhere, stop extending the cache.

For an actual reader, store every predicted span with a local CNN embedding, its position relative to the writing line and a distribution over spellings. Query by the target image alone. Exclude its whole line. Start with one mutually nearest span from a different line, restrict proposals to its top few spellings and retain the original. Require supporting evidence from the target ink. Let a small learned decision rule abstain. Freeze the first pass to avoid feedback. Build an independent version of the donor index with line context reset, since adjacent LM guesses can echo one another.

Compare earlier lines alone, all lines, a text-only cache and visual neighbors from shuffled pages at the same proposal budget. Measure the union with the encoder bank and lexicon on **A1**. Report new correct candidates, final corrections and spoiled readings on intact lines. Unseen status defined from the true answer is for analysis only.

**The ambitious architecture is a support-conditioned recognizer.** Generate episodes in the diary corpus. Hide one spelling from the episode lexicon, show a labeled occurrence on a different line, and ask the model to read the query line. Use cross-attention from local query features to support features with a separate copy probability and a “no match” outcome. Train with hard visual rivals, absent and corrupted supports, and whole held-out word types for evaluation. Compare with an equally trained model receiving shuffled supports. A successful model should learn when two outlines correspond, even when it has never learned that spelling as a class. A later test can use partial matches on stems and endings for the 305 unsupported tokens. A fallback character path must remain available.

### 2. Measure the actual task of completing gaps

The 113 non-test fold pages have **575 rows marked U**. Of these, 292 have transcribed rows only before them, 106 only after, 117 on both sides and 60 on neither side. Only 168 have a transcribed row within three row positions. This counts available annotations, including approximate alignments. Some U marks are fragments, and proximity in the scan need not imply continuity in the text. Six wholly untranscribed pages lie outside this sample.

Keep the blind benchmark. Add a second benchmark using the same fold models. Hide contiguous runs of clean text, matching the run lengths and available directions above as closely as possible. Mask overlapping transcription indices too. Compare a blind pass, the existing prior-line known context, a two-sided text model and a reader allowed to retrieve visible expert-labeled spans from the same page. Use the same masks and score only the hidden runs. Record unmatched strata, report wholly unknown pages separately and label this as assisted reading. Real gaps may be intrinsically harder.

For a human-level claim, commission independent blind readings on a small stratified sample with identical access to context. Adjudicate disagreements against the scan. Count omissions, negations, quantifiers and uncertain readings as well as WER. Fold 0's 94.4% accuracy on 392 high-confidence emitted tokens tells us little about omitted text.

## What I would retire or defer

* [The 57-weight comparator](https://github.com/JUrban/gb1/blob/caf4b95/notes/NOTEBOOK.md#L1879-L1915) improved the cheap baseline, but adding it to the encoder fixed 17 and spoiled 23. I withdraw it as a production recommendation. The paste test is more informative. A typical correct crop won at 22 of 29 disputed sites, and a three-row shift flipped eight. Test a representation with both line-relative height and a locally normalized crop. Preserve vertical distinctions that carry meaning.
* [The union experiment](https://github.com/JUrban/gb1/blob/caf4b95/notes/NOTEBOOK.md#L1933-L1964) on the older f2 reader took the slot oracle from 76 errors to 65 with the lexicon and 52 with both sources. Those 13 extra potential corrections justify keeping encoder proposals. They cannot be applied numerically to A1.
* [Qwen](https://github.com/JUrban/gb1/blob/caf4b95/notes/NOTEBOOK.md#L2171-L2185) gives 68 errors when tuned and scored on dev, 82 with weights chosen on the other three pages, versus 73 without it. Keep no reranking eligible. The [new script](https://github.com/JUrban/gb1/blob/caf4b95/scripts/cv_rescore.py#L36-L64) can silently skip missing pages and scores. With five requested folds and just one available, every row can land in one group, forcing the no-reranking fallback. The kit adds a coverage check. I found no evidence that this affected a reported run.
* A small [calibration clarification](https://github.com/JUrban/gb1/blob/caf4b95/src/htr/calibrate.py#L67-L98) matters for interpreting my previous review. The worker is right about the correctness labels, which are aligned. The greedy agreement **input feature** still uses set membership anywhere in the line. Repeated words can receive extra support. Test position alignment at the next refit.

## Fix replay before tuning again

[cv_tune.py](https://github.com/JUrban/gb1/blob/caf4b95/scripts/cv_tune.py#L25-L60) takes [typo-corrected text lines](https://github.com/JUrban/gb1/blob/caf4b95/src/htr/data.py#L47-L60). The [blind page reader](https://github.com/JUrban/gb1/blob/caf4b95/src/htr/read_pages.py#L33-L97) uses raw normalized references and decodes every segmented row. I found 12 clean references affected by corrections, taking 5,425 tokens to 5,428. In fold 0 the only one is page 104 line 8, “nicth” versus “nicht”. Separately, 172 of 930 scored lines immediately follow an X, F or U row skipped by the tuner, 42 in fold 0. These are potential context differences. Neither observation establishes why 327 and 328 differ.

Reproduce the official raw score first, then report corrected scores separately. The parity patch replays all rows and refreshes the cache on input changes. The checker compares predictions line by line and resamples the 25 predefined page groups for fixed-arm differences. Treat fold 0's temperature search as exploratory.

## Why the temperature result is scientifically interesting

[The decoder](https://github.com/JUrban/gb1/blob/caf4b95/src/htr/decode.py#L156-L219) raises frame probabilities to a power t before summing CTC paths. For a fixed label sequence y, let pᵢ be an original path probability, P their sum, and qᵢ = pᵢ / P. Apart from a line-wide constant, before pruning,

**log Σᵢ pᵢᵗ = t log P + (1 − t) Hₜ(q)**

where Hₜ is Rényi entropy. A power below one favors words with probability spread across many alignments. It also changes the acoustic weight relative to the LM and which characters pass the probability floor.

A tiny example shows why this matters. After a certain “b” and blank, take two frames each with P(a) = 0.25 and P(blank) = 0.75. Original CTC favors “b” over “ba” by 0.5625 to 0.4375. Taking square roots after summing preserves that order. Taking square roots at each frame and normalizing makes “ba” win at about 0.598. The LM and candidate gate were identical. The included test reproduces this reversal in the project decoder.

The patch separates the frame power, the post-sum power and the character gate. Compare the current 0.5 frame power against a 0.5 post-sum power at the same gate, then vary the gate alone. If the first two differ, rescore a fixed union of strings with unpruned forward sums to separate ranking from finite-beam effects. Report oracle coverage and insertion/deletion counts. This experiment needs no new training.

**Scope of verification.** I ran the public reconstruction, 16 selected repository checks and the kit's synthetic tests. I checked the patches against caf4b95. The project checkpoints, full line images, local experiment reports and saved fold readings were unavailable here. Recognition metrics above come from the worker's notebook. No new Bernays accuracy result is claimed.
