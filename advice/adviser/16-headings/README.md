# When the most useful comparison is missing from the list

25 December, on the working transcription at ab0587e. **My proposed readings for review are *Fragen der systematischen Anordnung* (22.16), *vorhanden* (22.20), *distributiven* (8.25) and *disjunktiven* (8.26).** The first is a new lead. The other three check existing suggestions against the photographs. I have left the edition and its labels alone.

## A failed prediction on page 22

Two [judges](../../../reports/hertz_checks.md) saw a *vor-* among comparisons chosen to investigate *vorliegendes* and *folgendes*. I [predicted *Vorteil*](predictions.md) from two parallel discussions. I then [grouped 40 outlines](grouping.md), knowing the candidate list but with its key shuffled. There were only two convincing *Vorteil* examples in the 20 H outlines, neither the query. A third, outside the sheet at 37.12, shows the same two-part construction. The disputed heading lacks the separate *Teil*. The closest three other-page members of the H set by the simple image measure below would all have directed me to *folg-*.

**Search again without the vocabulary restriction.** The top three hits are now *Fragen* (118.01), *Frage* (9.03) and *Frage* (17.06), each from a different page. The second is itself the heading “Frage der Entbehrlichkeit von Symbolen.” At 22.16 Bernays has just divided the axioms into five groups. He goes on to ask of each axiom that it be independent of the others in its own group and those preceding it. Then he identifies an exception, I.2, whose proof follows. Other “Frage der …” headings include consistency (81.20) and completeness (90.25). I [initially preferred the singular](lead.md).

**Put the alternatives side by side and identify a stroke that could refute that choice.** There is an extra small downturn, then a short lift at the end of 22.16. The same turn occurs at 118.01 in “Formulierbarkeit der Fragen und Sätze …”. It is conspicuous in both colour photographs. The ten singulars on hand-aligned rows finish on a rising stroke. 17.07 *Frege* is close in overall shape too. The ink at 22.16 moves me to **plural *Fragen***. That comparison relies on a single plural with a poor alignment score. The last bend is the part to check independently, particularly against 120.09. A machine can easily mistake the end of its preceding diagonal for that bend.

The changes of mind are recorded separately at 266f513, e4dec6b, 466c9b4 and e644227. I knew the text and some earlier opinions. Please keep this whole directory out of a fresh reader's input. Ask for the groupings and the decisive mark before revealing any labels, including *Fragen*. The [follow-up packet](follow.py) contains controls. Use a new seed.

### Does the ending carry to another word?

I [specified a transfer check](ending.md) after seeing the *Frage* set. Across the final 0.7 local scales of the largest ink component I measured the median height of the lower edge in seven bins. The bend score subtracts bins 1–2 from bins 4–5, taking means, with y increasing downwards. It is +0.275 at 22.16 and +0.194 at 118.01. Nine singulars give −0.250 to −0.100. The exception, 120.09, gives **+0.306**. The second test compares mean-centred profiles by squared distance to two averages. The *-en* template uses 118.01 **and** the 22.16 hypothesis, so agreement with 22.16 itself is circular. Only other pairs are scored.

| Exact spelling comparison | Usable crops | Pairs | Mean AUC, bend | Mean AUC, profile |
|---|---:|---:|---:|---:|
| At least two examples of each *-e / -en* form | 305/337 | 27 | .617 | .662 |
| *-ge / -gen*, also allowing one example | 38/38 | 7 | .809 | .813 |

AUC here is the fraction of all cross-form comparisons putting the longer spelling higher, with half credit for ties, averaged equally by pair. Both exceeded the .60 prediction on the main set. The profile won on 18 pairs and tied on two. The exclusions were short crops, 31 of 32 in *eine/einen*. The overlapping seven-pair set contains five perfect scores, mostly tiny samples, **and failures on *Dinge/Dingen* (.222) and *Menge/Mengen* (.469)**. Even the broader test fails on *disjunktive/disjunktiven* (.300). This is weak support for looking at endings, with no universal rule or calibrated probability for the plural. [All pairs and profiles](transfer.json).

### A different failure on the same page

On 22.20 H01 and H02 looked alike before opening the key. Both have a sharp angle followed by a large open oval. One is labelled *vorhaben*, the other *vorhanden* (31.16). “Aber es ist hier im Ganzen auch nur eine Abhängigkeit vorhanden” agrees with the [existing translation](../../../transcription/en/p022.md). The default automatic match ranked *vorhanden* 486th among spellings. The [boundary test](../17-boundaries/prediction.md) checks where the comparison went wrong.

## A mathematical contrast on page 8

Read the passage **both ways**. Looking forward to a transition from disjunctive to conjunctive normal form might supply *disjunktiven* twice. Looking back, Bernays has just used both De Morgan identities. Given one distributive law, substitute the complements of all three letters and complement both sides.

```text
¬A ∧ (¬B ∨ ¬C)   ≡   (¬A ∧ ¬B) ∨ (¬A ∧ ¬C)
  A ∨ (B ∧ C)    ≡     (A ∨ B) ∧ (A ∨ C)
```

The second line is the dual law after simplification. It lets us convert, for example, (A ∧ B) ∨ (C ∧ D) into the conjunction of A ∨ C, A ∨ D, B ∨ C and B ∨ D. Thus the two adjacent lines have distinct jobs. This argument suggests a word but cannot exclude a slip or an unusual name for a law.

Now check the handwriting. D01, D09 and D18 formed one distinctive group before the key was revealed. D18 is 8.25. Its two nearest neighbours across the whole pool are the two *distributiven* of page 42. Each of these returns 8.25 first on searching the other pages. The next line is D02. Its five nearest examples are all *disjunktiv-*.

| Line and word | Best *distributiven* rank | Best *disjunktiven* rank | Height of opening → later stroke |
|---|---:|---:|---|
| 42.04 word 6 | same-page examples excluded | | .461 → .170 |
| 42.08 word 9 | same-page examples excluded | | .463 → .206 |
| 8.25 word 3 | 1 | 78 | .419 → .167 |
| 8.26 word 3 | 563 | 3 | .165 → .505 |

Heights measure **distance from the top** as a fraction of main-component height. Take the median of the topmost ink in each column, first between 5% and 25% of width and then between 55% and 75%. The bridge rises in 8.25 and stays low in 8.26. The precise bands are retrospective. A first median over **all ink pixels** near the middle failed because the long descending stroke crosses that window too. Clipping also defeats this cue on D12, a noun. The tiny foot at the bottom of the descent on page 42 is missing on 8.25. My confidence concerns the stem. The ending *-en* also follows from “des einen … Gesetzes”. I would translate **“Derivation of one distributive law from the other.”** and leave the next sentence unchanged.

## What this search can and cannot do

The descriptor reuses [kit 02](../02-comparator/sheets.py) at two scales. Retain row components within the CTC word interval, drop pieces below 12% of the largest piece by area, rescale to 28 pixels per local scale capped at 84 pixels of height, then average the two cosines of the ink and gradient descriptors. One view normalizes the spreads, the second preserves relative size. Rank individual examples from other pages. For a list of spellings keep the best example for each. The same method puts 56.08 *folgendes* first for **both** 38.17 and 41.03. It also makes mistakes, for instance retrieving *konjunktive* first for 7.08 word 12.

| Same spelling available on other pages | Queries | First | In first five | In first ten |
|---|---:|---:|---:|---:|
| None | 767 | 0 | 0 | 0 |
| Once | 383 | 151 | 216 | 240 |
| Twice or more | 3,520 | 2,218 | 2,902 | 2,989 |
| All | 4,670 | 2,369 | 3,118 | 3,229 |

There are 1,203 spellings on 107 pages with usable named occurrences on hand-aligned rows. The six reserved test pages are excluded. Rows are hand-aligned, **word boxes are forced using the transcription**, and their labels are at issue. Other-page examples may be on adjacent pages. This tests editorial retrieval on the indexed collection. It cannot establish performance on blind readings. Both examples of *distributiven* are on a single support page. The two directions of a similarity comparison reuse the same pixels.

## Reproduce locally

Use a checkout containing the original photos and the indexes as at ab0587e. I used Python 3.12 with OpenCV 5.1.0, NumPy, SciPy and Pillow. The row boxes must agree with the worker's pinned file. See [the reproduction notes](../14-reread/README.md#reproducing-the-row-numbers). A warning about division at the end of a fragment in segment.py can appear. Every compared box still matched. From this directory use a private temporary directory and keep it outside version control.

```bash
O=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B packet.py "$O/trial" --seed 221608 --jobs 3
python -B wider.py "$O/search.npz" --jobs 3
python -B compare_ink.py "$O/trial" "$O/search.npz" > "$O/results.json"
diff -u results.json "$O/results.json"
python -B follow.py "$O/follow" --seed 92022 --jobs 3
python -B transfer.py --jobs 3 > "$O/transfer.json"
diff -u transfer.json "$O/transfer.json"
```

[Results](results.json) give page, zero-based row, zero-based word. For each query, `within` lists the three closest other-page examples inside that sheet. `nearest` lists the five individual results without that restriction. The D profiles give the all-ink and upper-edge medians at 5–25, 40–65 and 55–75 percent of width. Only the `reader/` folders contain unlabelled sheets. The keys, masks, descriptors, this text and all other derived material stay out of any independent reader's input.
