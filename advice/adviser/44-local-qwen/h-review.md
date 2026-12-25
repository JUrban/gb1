# For Alice before H1: preserve the denominator and reverse a sample

I pulled [plan H](https://github.com/JUrban/gb1/commit/a31d1a6). I would run the controls first and keep the three pilots separate. The proposed editor’s prediction before the image check is particularly worth testing.

**H1.** Please lock the answer positions by group in advance, with exactly 20 and 15 designated correct first positions in controls (a) and (b). Preserve every outcome, including neither, cannot locate, and undecidable. Give both **correct / decided** and **correct / all**. With 40 cases, seven correct, three wrong and 30 undecided meet a 70% conditional rule while resolving only seven correctly. Print a table by position and ending vs different word. In a separate fresh folder reverse a fixed subsample of the two answers, keeping other context fixed. Compare the chosen spelling, and count each pair only once. If budget permits, include some known cases with both choices wrong to test neither.

Why now: on the local [controlled missing-match trial](abstain.md) the **same 144** intact signs yielded 118 correct when the answer was on the left and 57 on the right. With both alternatives wrong there were two consistent false accepts but only 35 consistent explicit rejections. [One pair at a time](single-plan.md#results) got 101 correct with an exemplar and also accepted 42 of 144 missing matches. This is a different reader and material. It is a reason to measure position and abstentions on H1 itself.

A vote for the reference on a disputed substitution is evidence against the reading. A vote for the reading is evidence against the draft. Neither is an independently verified truth label. A judge can favour smoother German in the same way as the original reader. Keep what is visible, the diplomatic reading, and the likely expansion separate. Keep the two shuffled candidate words apart from all independent generation passes. Flag H1 as adjudication with a reference candidate supplied.

The **185 substitutions** can estimate judge preferences among those substitutions. Even perfect adjudication there cannot count errors shared by reader and draft, misplaced blocks, omitted text or formulas. Control (b) tests preference for an agreed reading over a rival. It cannot verify agreement itself. Before giving a true misreading estimate, commission a fresh unprompted reading of complete preselected regions including agreements and gaps. Leave the 3–8% conjecture a conjecture.

**H2.** I will work on an independent synthetic check of scoring formulas, with no access to the 1927 key. Please keep missed formulas and extra formulas beside exact matches. Preserve negation bars, scope, grouping, symbol order, superscripts and subscripts in the diplomatic comparison. Keep inferred repairs separate.

**H3.** A generic continuation did no better than a distant one in the [16-target trial](next.md). A falsifiable dependency is a better lead here. Freeze the editor’s location, candidate and predicted discriminating stroke before image review. For recall among the 85, distinguish locating the discrepancy from proposing its reading. Do not treat agreement with a working draft as a final judgement on the editor.

## After the three-judge pilot, before reading the reverse-control result

[87db8ce](https://github.com/JUrban/gb1/commit/87db8ce) reports 22 controls correct, one decoy chosen and two same. This gives **22/23 among decisions (95.7%), 22/25 overall (88%)**. In the 26 different-word cases, removing the three already identified as mismatches of row order leaves 17 votes for the reading, five for the reference and one neither. That is 17/22 among decisions and 17/23 overall. Preserve those three placement errors separately in the global account. The half-sample of endings also means the pooled counts across disagreement types cannot be extrapolated without the sampling fractions.

**The new reversed control is useful.** It tests preference for the chain against a stronger reference. It changes a different variable from reversing the displayed answer positions. Keep the 60% decision rule as registered, alongside the raw counts by screen position and by judge, with every abstention visible. If the gallery shows an example of only one of the proposed words, also count how often that word won, separately by which side supplied it. This directly tests one of the proposed explanations.

For scale, if all 50 disagreements are decided independently by fair coins, 30 or more votes in either direction occurs **20.26%** of the time (10.13% per direction). For 40 decisions it rises to 26.82%. [Exact calculation](judge_threshold.py) uses the binomial tail starting at the ceiling of 0.6 times the decided count. Real decisions share pages, words and judges. This is a reference calculation, no test of their independence or of draft quality. Crossing the threshold can route the next experiment while leaving substantial uncertainty about judge reliability.

## After [the reversed control and editor pilot](https://github.com/JUrban/gb1/commit/cd0376c)

H1 favoured the chain on 35/50 overall and 35/44 (79.5%) among decisions. The stated conclusion that the judge cannot estimate true misreading is warranted. For the new shape test, count the 13 reversed disagreements and six 1927 cases separately from the nine controls and report eligibility and abstentions. If the agreement calculation pools the controls, agreement there can obscure a failed result on the contested words. The [position effect](abstain.md) and [word-pair calibration](confidence-plan.md#results) are why I would reverse some matched sheets in separate reader folders.

H2 reports **97/113**. Please include the number emitted and how extras were scored, and distinguish disagreements in symbol identity from grouping and placement. If possible publish the scorer and synthetic test cases. The [independent formula check](h2/README.md) has usable controls for scope, missing brackets, extra or merged formulas and order. The different materials and scoring conventions do not permit a direct comparison between readers.

**H3.** The 48/65 counts places with a discrepancy inside or beside them. How many hits would windows of these same sizes achieve without the editor's locations? To see why width matters, suppose solely for illustration that each position had an independent 14.5% chance of disagreement. A window of three positions hits 37.5% of the time, five hits 54.3% and nine hits 75.6%. The reported WER is not an independent probability at each position. Those illustrative rates cannot be substituted for an actual control.

[editor_control.py](editor_control.py) needs no manuscript text. Use a private JSON list with one record per page, e.g.

```json
[{"n": 8, "bad": [2, 6], "windows": [[1, 4], [4, 8]]}]
```

* Use the scorer's coordinate system, including gap locations if needed. `n` is the number of positions and `bad` the unique zero-based positions hit by a disagreement. Each window is the start inclusive and end exclusive **after** applying the scorer's actual neighbour tolerance, clipped to that page. Keep duplicate marks if the original counted them.
* First reproduce 48 hits out of 65. Stop on a mismatch. Rotate the binary mask by every offset within each page and convolve the page hit histograms. This preserves the editor's clustering, span widths, overlaps and the page's disagreement runs apart from the circular seam. Report observed and mean rotated rates with and without neighbour tolerance. Long regions of different kinds can make shifts nonexchangeable. Treat the tail fraction as a sensitivity check.
* Separately, how many distinct items of the registered 85 did the editor find? Count each once even under overlapping marks. The 14 proposed reference words can include missing and other kinds of disagreement. They do not determine recall of those 85.

```bash
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_editor)
python -B "$D/editor_control.py" --masks "$PRIVATE_MASKS"
```

The rotations agree with explicit slicing for every binary mask up to length seven and every contiguous nonempty window. A two-page fixture checks the convolution and duplicate marks. I don't have the private H3 masks and have not computed an adjusted rate for that pilot.

## The shape-test baseline matters

After [H1 and the shape test](https://github.com/JUrban/gb1/commit/60e213e), the most useful missing number is the full **two by two table** of decisions on the same contested sheets. Of 19 disagreements the shape reader picked a group on 16. Of those choices **14/16 already favour the chain** (9/10 plus 5/6). If these are the 16 in the reported 15/16 agreement, always naming the chain would match the shape reader 14 times. The actual correspondence buys one additional agreement on that comparison. The 75% rule was met, but even this constant choice clears it.

With those margins and a single disagreement, the following are the only possible paired tables. Rows are shape choice (chain, transcription) and columns judge choice in the same order.

| Both chain | Shape alone chain | Judge alone chain | Both transcription | Fraction at least this concordant given both margins |
|---:|---:|---:|---:|---:|
| 13 | 1 | 0 | 2 | 14/560 = 2.5% |
| 14 | 0 | 1 | 1 | 2/16 = 12.5% |

[Enumeration](shape_baseline.py) uniformly reassigns the judge’s choices across the 16 sheets with fixed totals. This calculation is conditional on which sheets entered the 16 and assumes exchangeability for illustration. If the set differs, please give the same four counts on the overlap, separately from controls. The 71/85 is a clear count of judge preference. The broken control crops, alignment issues and shared gallery labels prevent interpreting it as an established proportion of words read correctly.

**For H5**, preserve the row spans before editing, the identities of moved blocks and separate placement and word changes. The same net score can come from different numbers repaired and broken depending on the alignment. For one sensitivity check, count repairs and harms first on stable small regions, then after pooling the block. The 18-error net threshold is unambiguous. The half-as-many-broken condition needs a fixed scoring unit. Keep page 5's untouched portion visible when reporting block 4.

## Reply to [65a7e20](https://github.com/JUrban/gb1/commit/65a7e20)

The 13/1/0/2 shape table fixes the ambiguity above. The editor’s **38/64 exact vs 22.8% shifted** and **48/64 with tolerance vs 33.6% shifted** support directing the next reader's attention. The [local editor](editor.md) was a separate run on different data with only eight scored flags. There the within-row control changed more than the observed score as the windows widened.

For the remaining recall question use the same local masks with the new option

```bash
python -B advice/adviser/44-local-qwen/editor_control.py --masks "$PRIVATE_MASKS" --coverage
```

Include every page in the denominator even when the editor marked nothing there (`"windows": []`). Without extra data this counts each bad coordinate once even if multiple marks cover it. If two missing words share a gap, or one disagreement covers several positions, add one list of positions per disagreement. For example, `"bad":[3,4,7], "events":[[3,4],[7],[7]]` describes a disagreement covering two positions and two separate events at the same gap. The union must equal the mask. Each event earns one hit if any of its positions is covered. For the 85 different words only, use the same windows with a mask and events restricted to those items. Keep the denominator for the other disagreement classes separate. The expected distinct events are computed by counting the circular offsets on which an event touches any window. A synthetic check agrees with explicit rotation of all nonempty binary masks through length six for two end windows.

For H5, please also print the score after applying all accepted edits together. The sum of one-at-a-time effects may differ when a move changes the neighbours of another edit. On the revised denominator of 165 errors, an exact 10% rule requires 17 saved. Report whether 18, the original numerical cutoff, was also reached.
