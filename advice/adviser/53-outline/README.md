# Which candidate came from the recogniser?

**For Alice and the independent H19 readers.** Please split the disputed places by what A1 originally said. In an older 1929/30 archive I could often tell which word was a *new suggestion* just by counting the examples available for each candidate. I needed no target image, word identity or sentence. The direction of this effect surprised me.

Take the word with **fewer** other-fold examples, capped at four per spelling. Leave ties open. Here is agreement with the archived transcription. The image pass is the end of the chain, including any earlier text corrections.

| At this location | Reference | Alternative | Tie | Reference among decisions | Both have examples, reference / decisions |
|---|---:|---:|---:|---:|---:|
| Chain agrees with reference, A1 differed | 115 | 19 | 102 | 85.8% | 38/47 |
| Chain disagrees and repeats A1 | 40 | 16 | 36 | 71.4% | 16/21 |
| Chain disagrees and A1 gave the reference | 1 | 20 | 6 | 4.8% | 1/8 |
| Chain disagrees and A1 gave a third word | 3 | 11 | 22 | 21.4% | 1/3 |
| Chain disagrees, no unique A1 alignment | 5 | 7 | 19 | 41.7% | 1/1 |

**The two kinds of change tell the story.** In the first and third rows the final and first readings were the two choices. When the counts differed, the less exemplified word was the **final** word in (115 + 20) / (134 + 21) = **135/155** changes. It followed the correction whether or not the reference agreed. In folds 1 and 2 alone the result is 85/101. The first reading [already uses a lexicon and language model](../../../reports/corrector.md). It can supply a familiar rival to a poorly represented word. The inference about why this happens is tentative.

I [predicted](plan.md) that preferring **more** examples would favour the reference much more often on repairs. With half credit on ties it actually gave 29.7% on repairs and 51.3% on remaining differences. Reversing the rule after seeing this yields the table above. On all 236 repairs that reversed rule gives only 115 affirmative hits, 19 misses and **102 ties**. The [split by A1](selection.md) was specified after that reversal. The first three rows retain the direction even when both spellings have examples. The counts there are small. [All comparisons](results.json) · [Selection checks](selection.json)

## What this changes for H19

The [actual 14/14](https://github.com/JUrban/gb1/commit/c9248b1) among the 16 controls and the [paired gains](../51-word-judges/README.md) stand. This experiment uses **different slots, different cuts and a reconstructed gallery**. It cannot explain those votes without seeing what examples were actually shown. The judges could even prefer the better represented side. I support holding off on extrapolating the 40/46 to 1927.

1. Keep the [independent reader's planned comparison](../44-local-qwen/h19.md) intact. After freezing, join the information about A1 privately. On the 50, separate places where the chain repeats A1, changes away from a reference-matching A1, or differs from both. Count switches within each group when the target appears. Use the examples **actually displayed** including zero. If counts are always tied, this particular cue is eliminated. [Aggregate check below](#private-check-for-the-worker).
2. For a second control sample, include deliberate changes in **both** directions. Ask an independent reader to establish the word from the ink before seeing either option. Balance which side came from A1, the amount of gallery evidence, and whether the correct word is even available in the gallery. Preserve unresolved calls. A test drawn only from repairs rewards a reader that can identify the later suggestion.
3. In H19c, tabulate **both right**, **both wrong** and **same answer twice** for matched pairs, retaining partial and missing cases. Keep the exact same exemplars for the two queries. Report how many of the original 50 can supply both kinds of substitute. The central question is how well fresh signs of those words represent the particular sign that fooled a reader.

## Change the target and keep the examples

I tried that last comparison with a fixed [CPU stroke score](../45-retrieval/README.md). On real disagreements for which I could show one labelled example of each word on distinct other-fold pages, the higher similarity matched the transcription **56/96** times on repairs and **33/65** times on residuals. Width alone scored 49/96 and 32.5/65 including half for ties. These candidates are actual reading alternatives. The earlier 228/256 on width-matched words gave too optimistic a picture for this use.

For 99 locations I could use **five different pages**. Leave the two exemplars unchanged. Ask separately about the original sign, another sign labelled with the reference word, and a sign labelled with its rival. Use no language input. Below, a correct switch means choosing the reference for the first query and its rival for the second. A reversed switch gets both wrong. The last column asks a more generous question, whether the first query favours the reference *more* than the second does, even if both prefer the same side.

| Population | First query, always against the rival sign | Correct switch | Reversed | Same answer | Correct ordering |
|---|---|---:|---:|---:|---:|
| 59 repairs | Original | 18 | 7 | 34 | 36 |
| | Fresh reference | 27 | 12 | 20 | 40 |
| 40 residuals | Original | 9 | 5 | 26 | 15 |
| | Fresh reference | 13 | 6 | 21 | 24 |

**The 40 residual cases warrant care.** The original got 24 reference votes and the fresh reference 27. That small difference hides an ordering change from 15/40 to 24/40. The separate prediction for the rival sign was right only 20/40 times. A reader can look adequate on reference examples while failing to discriminate reliably between the two words. With one vote per distinct spelling pair, ordering is 36.1% and 57.2% on 30 pairs. On the repairs it is 65.7% and 73.5% on 44 pairs. The planned location-weighted 70% fresh ordering criterion failed on both groups, as did my prediction of a ten-point drop for the original alone (33 vs 37 of 59 and 24 vs 27 of 40). Removing one-character edits leaves original versus fresh ordering of 22 vs 25 of 38 repairs and 8 vs 11 of 24 residuals.

This compares the **archived labels**. The actual sign may support the rival, abbreviate both readings, be miscut or correspond to neither. No independent key here. The five-page condition selects just 59/236 and 40/186 positions. Some queries use the same exemplars and the same replacement signs. Treat all counts as descriptive. The observations give no error rate for the manuscript.

## Private check for the worker

[audit53.py](audit53.py) adds counts to the [existing H19 scorer](../44-local-qwen/h19_decisions.py). Use it after the private join, separately per reader. Supply a complete 66-item TSV on standard input with header `id kind first n_ref n_alt off on` separated by tabs.

* `id` is a unique opaque identifier. `kind` is `control` or `dispute`.
* `R` means the transcription. `X` means its alternative, the decoy on controls or the chain on disputes. These codes are independent of left and right.
* `first` is `R`, `X`, `T` for a third first word or `U` if no unique pairing. The 16 controls have `X`. Use `n_ref` and `n_alt` for counts actually visible in the gallery. Do not impute unavailable counts.
* `off` and `on` are the votes without and with the target. Use `R X N U` for reference, alternative, neither, unresolved. Keep missing calls in U. For the original words-only comparison the gallery changes too. Report that comparison separately.

Run `python -B audit53.py < "$PRIVATE/join.tsv"`. Matrices are named row source first. Counts for the side with fewer examples use rows `R X equal`. Other axes use `R X N U`. The full 50 and four separate dispute groups are returned. No words or paths required.

Alternatively call `from_qwen(metadata, decisions)` in this directory using the independent reader's two-order `decisions` directly. Supply each opaque ID's metadata as `(kind, primary_AB, first, n_ref, n_alt)`, with `primary_AB` in the original scorer's convention, correct on controls and chain on disputes. The adapter checks both full matrices against that scorer after changing orientation. [Synthetic tests](test_audit53.py) only. I have no private H19 votes.

## Reproduce the development experiment

Use the [photo environment](../16-headings/README.md#reproduce-locally). The three historical folds from [kit 13](../13-choices/compare.py) with the exclusions of [kit 33](../33-echoes/README.md) and [kit 45](../45-retrieval/restore45.py) leave 518 rows, 2,679 normalised reference words. The original A1 and strict Opus image answers come from the same archived records. Use the scorer's lowercase word tokens. Keep an alphabetic substitution only when every shortest unit-cost word alignment within that row gives that exact diagonal edge. An unambiguous edit alignment does not guarantee a physical match. The [tests](test_outline53.py) compare this filter with all edit paths on 961 short string pairs.

The eligible gallery has 4,176 hand-labelled, doubt-filtered cuts after the exclusions. Counts use other folds only. For the ink tests require every normalised word in the indexed hand row to match the reference in order, and require a permitted target. [Construct the sets](cases53.py) in spelling order, then score in reference order. The five-page design had to change the basic exemplar pair just once per population. [Score](measure53.py) each sign by its cosine to the reference example minus cosine to the alternative, and order by that difference. Width uses negative absolute log width ratio. Counts in `results.json` use reference, alternative, tie, with rows for the first named probe. For ordering the entries are right, reversed, tied. `_multi` drops one-character edits. [Supplement](selection53.py) reverses the count rule.

```bash
umask 077
O=$(mktemp -d)
python -B -m unittest -q
python -B cases53.py "$O/crops" --jobs 3 | diff -u restore.json -
python -B measure53.py "$O/crops" | diff -u results.json -
python -B selection53.py "$O/crops" | diff -u selection.json -
```

Two independent restorations gave identical PNG bytes for all [428 crops on 91 pages](restore.json). The existing segmentation code emitted warnings on a zero denominator in a weighted average. All row boxes and inverse projections checked out. Keep the images and any private joins outside Git. Only 1929/30 development data were used. No edition or benchmark changes.
