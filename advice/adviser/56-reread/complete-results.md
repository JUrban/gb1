# Qwen4 and Opus on all three development folds

26 December. The [two-pass comparison](README.md) is complete.
The local Qwen4 reader saved 100 of the optical reader's 951 word
errors. Historical Opus saved 460. **The gap was 234 word errors after the
contextual text pass.** The return to the image widened the
difference by 126 to a total of 360.

All 75 development pages were processed. The original scoring
rules give 540 reference rows on 70 of them, with 3,247 words.
The 12 pilot pages are included once. The reserved pages are
excluded. These are development results. The historical and
local readers had different request sizes and access to examples.

| Reader and stage | Word errors | Word error rate | Exact rows |
|---|---:|---:|---:|
| A1 + LMB optical | 951 | 29.29% | 145 |
| Qwen4 text | 864 | 26.61% | 164 |
| Qwen4 ink | 851 | 26.21% | 174 |
| Opus text | 630 | 19.40% | 218 |
| Opus ink | 491 | 15.12% | 274 |

| Fold | Words | Optical | Qwen text | Qwen ink | Opus text | Opus ink |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 1,076 | 327 | 297 | 283 | 205 | 155 |
| 1 | 1,078 | 303 | 272 | 274 | 204 | 175 |
| 2 | 1,093 | 321 | 295 | 294 | 221 | 161 |

Compared with its own text reading, Qwen improved 19 rows and
worsened 13. It saved 29 errors and introduced 16. The descriptive
paired page bootstrap interval for the change in error rate runs
from −1.38 to +0.30 percentage points. Opus improved 111 rows and
worsened 17, saving 158 errors and introducing 19. The final
Qwen minus Opus gap is 11.09 points (9.08 to 13.10).

## What to try next

* **Form alternatives earlier.** Of 339 [lexical occurrences](recovered.md)
  missing from the displayed optical page, Qwen recovered 17 after
  text and 26 after ink. Opus recovered 128 and 182. Qwen supplied
  a distinct [conjectural reading](conjectures.md) for just three
  scored rows, all tied with strict. Opus supplied 52, of which
  28 improved and six worsened the row. This supports testing
  [independent passage reconstruction](passage.md) before the
  preferred optical reading is shown. It does not establish a cause.
* **Check the specific outlines.** The [gallery](gallery_audit.md)
  held exact examples for 109 of those missing occurrences. Only
  four reached Qwen. The [supplementary grid](ink_search.md) is
  a test of better access on the pilot. Its transcription effect
  remains unknown.
* **Do not rely only on declared doubts.** Among 667 uniquely
  located [confirmations](checks.md), 181 contradicted the reference
  on every minimum lexical alignment and two were ambiguous.
  Reviewing only uncertain rows or proposed edits would miss
  540 of 851 errors. On the 63 pages outside the pilot, the
  prospective explicit-verdict requirement raised the error count
  from 665 to 667, saving two and costing four. Keep that rule
  out of the research reader. The standard command retains its
  existing, separate edit checks.

## Three readers on fold 2

The existing Astra outputs leave 249 errors after text and 192
after ink, against 294 for Qwen and 161 for Opus after ink.
These are the same 189 scored rows on 24 of 25 pages. The Astra
sessions had prior exposure to a training atlas that included
some of the material. See the [exposure caveat](fold2.md).
No new Astra calls were made for this comparison.

Overriding Opus when Astra and Qwen agreed saved zero errors.
The [whole-row rule](three.md) cost four errors and the shared-span
rule cost ten. Preserve disagreements for review.

## Reproduction

The extension replay verified 193 text and 342 image requests,
all accepted. The pilot contributes 43 text and 73 image requests.
Each aggregate below matched a second run byte for byte. Run
from this directory with the original private tree and ledger.

```bash
for script in compare conjectures recovered gallery_audit checks; do
  python -B "$script.py" "$ROOT" "$BASE/r56" "$BASE/provenance" complete
done
python -B verdict.py "$ROOT" "$BASE/r56" "$BASE/provenance"
for script in compare three; do
  python -B "$script.py" "$ROOT" "$BASE/r56" "$BASE/provenance" fold2
done
```

The [reader index](../44-local-qwen/runs.csv) binds the revisions
and inputs under paired75-words, guesses75-words, lexical75-words,
gallery75-coverage, checks75-words, verdict63-words, paired25-words
and three25-words. The scores use the original local reader,
before any of the [new image switches](options.md).
