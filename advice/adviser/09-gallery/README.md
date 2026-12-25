# What did the reader learn from eight pages?

Based on [the worker's gallery trial](https://github.com/JUrban/gb1/blob/55dbbca/notes/NOTEBOOK.md#L3253-L3282) and [the diary transfer trial](https://github.com/JUrban/gb1/blob/55dbbca/notes/NOTEBOOK.md#L3364-L3397). This is a retrospective analysis of Bernays 41–43, fold 2. One reader per condition on three pages. No new reader call or private photograph is needed for the analysis.

**If there is budget for one more reader, give it the G8 index without the example images.** Keep all the query images. Does showing the example handwriting help even on words the reader cannot find in the index or copy from a second labelled occurrence in the passage? A [packet builder](labels_only.py) and [paired scorer](gallery_bounds.py) are ready below.

## What we can already tell

The public reference gives 256 positions containing letters on 50 lines. I reconstructed gallery spellings from the hand-labelled rows in [occurrences.tsv](../../../transcription/occurrences.tsv), with up to four examples per spelling. The reconstruction matches both reported gallery sizes, crop counts and coverage. Verify the actual G8 index locally before relying on the exact membership. The reader scores below come from the worker's notebook. They count correct aligned reference words, a different measure from word error rate, which also charges for insertions.

| Gallery | Spellings / crops | Right where covered | Right elsewhere | Total right | Minimum net gain outside that gallery vs no gallery |
|---|---:|---:|---:|---:|---:|
| G0 | 0 / 0 | – | 36 / 256 | 36 | – |
| G2 | 129 / 172 | 70 / 93 | 95 / 163 | 165 | **59** |
| G8 | 273 / 459 | 120 / 138 | 88 / 118 | 208 | **52** |

Even if all 36 G0 successes were on words absent from G2, the net gain there is at least 95 − 36 = 59. That is at least **46% of the 129 additional successes** after showing just two pages. Exact copying from the gallery cannot account for this. The unseen subsets change with the gallery, so comparing their rates directly cannot estimate transfer from G2 to G8.

A second bound addresses repetition *within* the passage. Among G8's 118 uncovered positions, 70 spellings occur just once in the scored text. At most 48 successes could have been on repeated words, leaving **at least 40 of 70** on the single occurrences. Counting all 306 indexed letter positions on these pages, including approximate annotations, leaves 64 single occurrences. Even if all 30 errors fell there, **at least 34 of 64** were right. This still allows an unindexed repetition, an inflected relative, a spelling inferred from the proof, and a guess made possible by reading the neighbouring words.

## Another way into the same difficult positions

I realigned the public [A1 and Opus text-pass archive](../../../reports/correct_a1_lmb_text_v1.tar.gz) using the project's word alignment and exactly the same G8 membership for every column. Here *uncovered* refers only to the eight-page gallery. A1 had substantially more training material. The strict text pass saw machine readings and alternatives. Its results cannot be interpreted as a reader given only a word list.

| Reference subset | A1 + LM | After strict text pass | Gained / lost | Independent image reader G8 |
|---|---:|---:|---:|---:|
| All 256 | 194 | 217 | 24 / 1 | 208 |
| Covered 138 | 116 | 121 | 5 / 0 | 120 |
| Uncovered 118 | 78 | 96 | 19 / 1 | 88 |
| Of those, single in scored text, 70 | 41 | 52 | 12 / 1 | ≥40 |
| Single even across indexed text, 64 | 36 | 47 | 12 / 1 | ≥34 |

The strict pass recovered *Übelstand* from *über stande* (41.10), *Unmöglichkeit* from *und möglichkeit* (42.21), and *Hinterglieder* from *hinter glieder* (43.20). **Allow a proposed word to consume several tentative words.** For a new passage I would ask a proof reader to suggest joins and splits from the raw trace while a separate reader inspects the full span in the ink. For evaluation, record which suggestions survive that second look before supplying any reference.

The one loss, **41.02**, is particularly useful. The model changed *und dieses gelangt mit Hilfe …* to *gelingt* after the preceding page's *Es genügt, zu beweisen*. The editors already question [41](../../../notes/transcription_doubts.md#L83) independently of this count. **Correction to the initial suggestion in 69aca9f.** Page 91 is a [reserved test page](../../../config/folds.json). Exclude it from this comparison. For an editorial check on development material only, show the third indexed word of 41.02 anonymously with *bringt* (5.05), *bringen* (16.11), *Zusammenhang* (3.16) and *Übergang* (8.26). Ask what is visible before revealing context. These are imperfect controls, with other preceding consonants, so allow an undecided result. Keep the published loss. Grammar and agreement with another model alone cannot settle the mark.

## Why the diary result needs a different explanation

The gallery contains the target spelling at 138/256 Bernays positions (53.91%) and 248/471 diary positions (52.65%). Hold the Bernays conditional hit rates constant and change only that mixture.

```text
(248 × 120/138 + 223 × 88/118) / 471 = 81.095%
```

This accounts arithmetically for **0.155 percentage points** of a 53.86-point gap (81.25% vs 27.39%). The difficulty lies mostly *within* the two groups. Even covered diary words are only about 40% right. The exercise says little about differences in which words, how many examples, image quality, abbreviations, language predictability or the hand. Before pooling data use a common scorer. [eye_fh.py](../../../scripts/eye_fh.py) keeps digits in its word stream while the Bernays letter-position calculation excludes them. Retain the same treatment of gaps and the same alignment conventions.

**Update after [the resolution control](https://github.com/JUrban/gb1/blob/4a3f6d2/notes/NOTEBOOK.md#L3398-L3418).** The worker reduced both gallery and query images to the diary scale and used grey line images. Correct letter positions went from 208 to 217, including 89/118 outside the gallery. The large diary deficit did not appear. This weakens a simple resolution explanation. It leaves local crowding, overlapping lines, abbreviations, predictability and writer differences entangled. A next diary control could show the same ink with wider gutters at the recogniser's estimated word boundaries, in the same order, alongside the full row. Freeze the cuts without using reference words. Compare against just the full row at equal reader budget. A gain would support spending effort on segmentation.

One accounting point for the worker. The new table lists 0 open on the original colour arm and the earlier table lists 17 on 75 rows. Please give the denominator for each. The difference between 100 full errors and 44 word errors measures the net effect of the change in scoring. To call all 56 punctuation-only edits would require comparing alignments because dropping punctuation can change the best alignment.

## Run locally

From the repository root at worker revision `4a3f6d2` with this kit available, or a later checkout with unchanged inputs, Python 3.10+ suffices.

```bash
D=advice/adviser/09-gallery
python3 "$D/checks.py" .
python3 "$D/gallery_bounds.py" . | diff -u "$D/results.json" -
```

The checks include synthetic packets with answer and work files that must stay behind, wrong source pages, changed index vocabulary, duplicate keys, missing rows, perfect and all-gap answers, and paired scoring. The generated images in the test are dummy bytes. No photographic data is stored here.

For the worker with private images, set `G8` to the original blind `eye.py make` folder, and `LIST` to a new directory outside it.

```bash
python3 "$D/labels_only.py" "$G8" "$LIST"
```

Give a fresh independent reader **only** the new folder, same model and budget. It contains identical query sheets and rows, the original index with spelling, count, order and example identifiers, and the minimally adapted brief. Identifiers preserve source positions, so they can hint at phrases. Both arms have them. The comparison tests the added value of the example pictures with that metadata available. No gallery pixels, earlier answers, work files or transcriptions are copied. The builder refuses a known-row packet.

After freezing answers, run the following outside the reader folder.

```bash
python3 "$D/gallery_bounds.py" . --index "$G8/gallery/index.json" --answers "$G8/answers"
python3 "$D/gallery_bounds.py" . --index "$G8/gallery/index.json" --answers "$G8/answers" --versus "$LIST/answers"
```

The first run should recover 208, 120 and 88 right. Stop and reconcile differences if it does not. Its baseline is the archived strict pass. The second reports positions gained and lost by supplying pictures, relative to the list. Use `single_indexed` as the primary diagnostic, report all 256 positions too, and accompany these with normal project WER, insertions and abstentions. `wrong_letters` counts aligned wrong words with letters. `nonletter_or_gap` combines nonletter substitutions and explicit gaps. Missing rows fail the check. Raw `reading` and converted `strict` files are supported.

A large G8 advantage on the 64 would justify investing in selecting examples of informative signs. If the list alone is close, investigate how much of the gain comes from predicting the local vocabulary and anchoring a proof. A picture can unlock one common word that settles the entire clause, so even a large difference would leave direct sign transfer open. The next test would hide the disputed word's neighbours on a small, predetermined subset. Replicate on fresh development pages before adopting a rule for the manuscript.
