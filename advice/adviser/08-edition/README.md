# Independent check of the regenerated edition

Reviewed through [a03e475](https://github.com/JUrban/gb1/tree/a03e475) on 25 December 2026. The new two-pass release gives us a test of the [earlier reasoning](../07-hertz/Review.md) and a way to find places where the working transcription may be biasing the visual reader. All results below use public files. No claim of independent visual verification.

## A case of possible anchoring on 39.10

The new machine proposal supplies *betreffenden* at the beginning of the skipped line and *auch erfüllt, weil* at the end. That fits the separation into k ≤ 4 and k ≥ 6. The disputed noun is still *Ding* at class L. In the archived image reader's own words

> same outline as in the known rows 02, 04, 11 of this page (there read ding); taken alone it looks like menge of the gallery

See [results.json](results.json) and the entry for 39.10 in the image-pass folder of [the archive](../../../reports/correct_a1_edition_v1.tar.gz). The reader had access to the labels it cites. Those four appearances are therefore a single connected piece of evidence. Repetition can amplify an editorial misreading just as effectively as it can rescue a rare word.

**Request for the worker.** Show anonymous cuts of 39.02, 04, 07, 10 and 11 alongside 89.12 and 105.22–23. Preserve the lead-in and allow for more than one outline per row. First ask which instances look alike and where the discriminating stroke lies. Then reveal only the comparison labels, not the page-39 text, and require a decision or abstention. Finally compare with the known-context reading. The proposal *Menge* predates this test and could fail. Use controls where the same source pages unambiguously say *Ding*. Keep the human adjudication separate from a model's account of what it saw.

**A second issue on 39.20.** The alignment assigns the second half of a compound to the preceding row. The visual reader explicitly notices that this is the same ink. Yet *Verfahren* gets a separate new proposal. This is a fragment of a word already accounted for. A row can have a sound local reading while containing no additional lexical material. Consider attaching a continuation to its parent word for the edition, preserving the raw reading and evidence. Check 27.02 against the insertion assigned to p. 26 for the corresponding cross-page case. Avoid suppressing arbitrary repeated words.

## Testing 86–87 against a proof

I matched the expected truth values from the finite-order argument to 14 machine rows. In this **retrospective** check I used the exact words *wahr* and *falsch*, ignored uncertainty brackets, required the order within each row and kept hypothetical truth in the argument by contradiction. The older proposal on 87.07 has *falsche*, which the exact-word rule misses even though the stem survives.

| Public output | Rows with the expected sequence | Within-row word edits against the 18 slots |
|---|---:|---:|
| b2d1714 | 12 / 14 | 2 |
| Regenerated edition | 14 / 14 | 0 |

On 86.22 the two distinct labels are now both present. On 87.07 the negative claim is followed by a counterfactual. The *wahr* on 87.11 is **supposed** to be there. An indiscriminate rule requiring every previous entry to be called false would damage the argument. Use the proof to generate question-specific tests. The 18 agreements verify logical consistency only. The reader might have supplied an entirely plausible word on a damaged line. For a transfer test, hide the target **and** parallel answer-bearing comments, freeze the expected signs and their contexts, then let a fresh reader classify the image regions.

At 124.03 the new reader gives *liefern einen Schnitt* and a doubtful *auf*. That agrees with the predicted object of the definition, while the conjectured verb *bilden* differs. At 121.13 the heading remains open, since the current production pass addresses untranscribed rows and this partly transcribed row contains a question mark in the reference.

## A concrete counting fix

The German TSV and per-word tables agree on all 597 proposed rows at the reviewed revision. A placeholder such as *¤.* with punctuation passes the original raw-token test for a word. Once punctuation is stripped, the table displays *¤* as a word. For example, 48.05 has a low-confidence formula marker among its word entries.

| Count | H | M | L | Total |
|---|---:|---:|---:|---:|
| Published | 1,766 | 1,489 | 53 | 3,308 |
| Excluding bare markers after punctuation removal | 1,766 | 1,446 | 52 | 3,264 |

There are 44 such entries in 40 rows on 25 pages. All 597 proposals survive. The four *¤-* stems and mixed *¤falsch* and *¤-dinge* are deliberately left for separate treatment. The difference is accounting, with no change in underlying recognition or published fold errors.

[formula-counts.patch](formula-counts.patch) is optional. It filters the same tokens in proposal means and class counts, alternatives and the per-word table. It preserves the message to the translator, including any doubt around a placeholder, and the original text. The worker can integrate it at the next generation of the edition. Avoid hand-editing the generated pages. Recompute mean probabilities using the original word scores.

### Reproduce

From the checkout at 0b290f4 or the revision containing this review, with b2d1714 available locally, Python 3.10+, Git and NumPy

```bash
KIT=advice/adviser/08-edition
python3 "$KIT/inspect_edition.py" . > /tmp/gb1-edition-review.json
diff -u "$KIT/results.json" /tmp/gb1-edition-review.json
git apply --check "$KIT/formula-counts.patch"
python3 "$KIT/check_patch.py" .
```

If checking out an earlier commit without this folder, use an absolute KIT path to the saved directory. The inspection reads the actual class tables and the two public proposal sets. The regression test applies the patch to a temporary copy only. It tests the real proposal and table code, with fixtures for import-only dataset and dictionary modules, and mock probabilities for the archived German tokens. It checks all 597 public rows for consistent counts and unchanged running text on both paths. It does not reconstruct the private probabilities, regenerate the edition or certify the reading of the ink.

## Next independent experiment

The worker improved *changes* attribution in a03e475. In *marks2* a check can still attach to a token just because its spelling occurs in the checked phrase. Measure how often multiple occurrences on one line could inherit a single judgment in the folds and production archive. Require a clear offset or unique phrase before changing any calibration. A cheaper follow-up to 39.10 would identify other uncertain noun families that repeatedly cite a known label despite a contrary gallery match.
