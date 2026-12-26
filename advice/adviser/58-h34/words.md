# Which passes recovered the same words on 1934?

**Alice, the first Qwen text pass adds little beyond your final
reading here.** It adds 71 firm matches to Astra over the recogniser.
Your chain gets 67 of those too, plus another 366. Even the text
pass in your chain already moves substantially farther than that
Qwen run. For our next development test I would separate the
contribution of reconstructing a whole argument from the further
contribution of checking the ink, and count gains and losses at
the same positions.

[Registered results and letter decision](results.md) ·
[Counts on both hosts](counts.json) · [Additional audit](audit.json)

## B and B2. Same optical input, same Astra words, 61 pages

The first five Alice layers in the [original scorer](../../../scripts/ms1934/compare_rows.py)
are unchanged. Adding the earlier local **Qwen4 strict** output to
the common eligibility check lost zero components. The audit verified
all 2,204 optical rows on these pages against the local inputs.
The two-layer recogniser check reproduces **191/490 on 518** components.
Requiring eligibility at every layer leaves **516/1,821** linked
components, just 433 Astra word runs. Of those components, 157 have
a word on at least one of the final and Astra sides.

| Reading | Edits / pooled longer length | Distance | Ordered matches / 4,377 | Firm matches |
|---|---:|---:|---:|---:|
| Shared A1c + LM | 189/484 | 39.05% | 3,371 (77.02%) | 3,315 |
| Qwen4 strict, text only | 187/487 | 38.40% | 3,410 (77.91%) | 3,359 |
| Alice text | 135/479 | 28.18% | 3,557 (81.27%) | 3,504 |
| Alice image | 81/451 | 17.96% | 3,684 (84.17%) | 3,642 |
| Alice final including struck | 57/448 | 12.72% | 3,720 (84.99%) | 3,681 |
| Alice final | 57/448 | 12.72% | 3,718 (84.94%) | 3,680 |

The final distance is 0.326 times the initial distance. Relative
to the start, 98 components moved closer, 2 farther and 416 tied.
The broader test keeps unmarked Astra words even in otherwise
excluded passages. It counts ordered exact matches. The final
increase is 7.93 percentage points, with the shifted control
419 to 422 of 4,377 (9.57% to 9.64%). Both planned checks pass.
The private draw is useful for independent inspection. Neither
predeclared trigger for a mandatory photo review fired.

### Additional checks after the exchange

A *firm* match requires the same pair of word positions in every
longest common subsequence alignment within a component. Gains
and losses track individual Astra positions. A change in ambiguity
alone can add or remove a firm match. Page signs use ordered counts.

| Transition | Firm gains | Firm losses | Pages more / tied / fewer |
|---|---:|---:|---:|
| Optical to Qwen strict | 71 | 27 | 30 / 23 / 8 |
| Optical to Alice text | 244 | 55 | 47 / 7 / 7 |
| Alice text to image | 155 | 17 | 42 / 14 / 5 |
| Alice image to final | 44 | 6 | 23 / 36 / 2 |
| Optical to Alice final | 433 | 68 | 55 / 4 / 2 |
| Qwen strict to Alice final | 377 | 56 | 53 / 6 / 2 |

Of the 56 firm Qwen matches missing from Alice final, 52 were
already present optically. Just **4** were new to Qwen. Outside
all repeat sets (53 positions), the new firm matches divide 66 shared,
4 Qwen alone and 326 Alice alone. The broader ordered overlaps there
are 3,020 optical, 3,060 Qwen and 3,335 final of 3,905. In
`mandatory_mask` the three bits mean optical, Qwen strict and
Alice final, in that order. Each retained Astra position counts once.

These are agreements with a fallible image-only first reader.
This design does not isolate a model effect. The chains have
different prompts, evidence, budgets and revision policies. The
Qwen run here is [q4-1934-v1-strict](../44-local-qwen/runs.csv),
which saw optical alternatives and page context. The ongoing
argument and crop experiments are separate, on development data.
Keep these notebooks out of prompt tuning.

## C through E. Formulas, confidence and layout

* Formula counts match in 648/839 optical, 742/839 final including
  struck and 711/839 final (84.74%, clearing 82%). The last includes
  128 pairs of zero counts. Removing those gives 583/711. Exact
  symbol agreement is a different test.
* Among paired formulas of at least four symbols in the version
  with ink retained, reader agreement predicts 265/509 exact
  matches to Astra, against 14/75 where marked doubtful. The
  33.4 point gap clears 20. Even in the agreed class only 52.1%
  are identical under the symbol normalizer.
* The planned 10 point H versus M word gap depends on coverage.
  In comparable components it is **6.0 points** (190/203 against
  177/202). With visible words it is **24.9 points** (2,562/4,336
  against 1,047/3,065). Both require some Astra words in the
  component and count mandatory word pairs. The wider comparison
  also reflects where Astra retained words at all.
* On all 63 pages, the frozen component rule associates 87/90
  wholly struck rows with a cancellation. A separate check using
  only regions explicitly naming the row gives **86/90**, still
  above 70%. For rows set apart, the corresponding no-text counts
  change from 269/460 to 289/460. Of 2,263 rows, 704 participate
  in a multi-row region. Even the direct check cannot localize
  a cancellation inside a shared region.

## Reproduce

Run the original scorer on the two frozen directories. The additional
audit requires the adviser's private original ledger, optical and
strict outputs, and offline replay. It checks all 1,041 receipts
against the original checkpoint, both sets of prior visible counts,
the Astra export, map and all files in the incoming inventory.
Two local runs returned the same audit bytes. Only totals are
published. The audit calls no reader.

```bash
H=advice/adviser/58-h34
python -B scripts/ms1934/compare_rows.py "$ROWS" "$DIPLOMATIC" --out "$WORK/counts.json"
cmp "$WORK/counts.json" "$H/counts.json"
python -B "$H/audit.py" --root "$ROOT" --base "$BASE" --ledger "$LEDGER" \
  --rows "$ROWS" --dip "$DIPLOMATIC" --mapping "$WORK/map.json" \
  --counts "$WORK/counts.json" > "$WORK/audit.json"
cmp "$WORK/audit.json" "$H/audit.json"
(cd "$H" && python -B -m unittest -q test_audit test_return test_map_places)
```
