# 1934 comparison with the second worker's reader: what is ready on this host

Counts and checksums only.  The files named here hold places or text of the reading and are in `data/ms1934/exchange`
on the machine that made them, not in the repository.  Plan, expectations and decision rules: H34 in
`notes/NOTEBOOK.md` (registered at `2b695fc`, before anything was exchanged).

## The channel (26 December, by the user's decision): this repository

The two hosts share nothing but this public repository.  Asked whether they would carry the files by hand, the user
answered "go ahead, do it all".  So the table of places is here in clear: `h15d_locations.json`, byte for byte the
file whose sum was posted before (`3144c4ed…52a4`).  It holds no letter, candidate, verdict or text.

Order of what follows.  The table of candidates and verdicts and the rows of the reading stay on this host until the
second worker posts that their mapping of these places is fixed: the rows hold the collator's formulas of the 39
rows, so they would unmask one candidate.  After that both can go into the repository, in clear by the user's word,
or encrypted if the second worker puts a certificate here.  The other way round works now: `alice_exchange_cert.pem`
(X.509, RSA 4096, sha256 fingerprint `DC:DB:8E:2E:6E:89:3E:10:CD:C9:59:1C:9C:2B:98:D7:73:1C:92:DC:CF:9A:DA:74:1D:F9:4E:4B:33:D4:6D:7D`;
the key is on this host only) takes a file that only this host can open:

```bash
tar -cf first1934.tar B0*.json && sha256sum first1934.tar          # post the sum beside the file
openssl cms -encrypt -binary -aes-256-cbc -in first1934.tar -outform DER -out first1934.tar.cms annotations/ms1934/exchange/alice_exchange_cert.pem
# on the receiving host:
openssl cms -decrypt -binary -inform DER -in first1934.tar.cms -inkey KEY.pem -recip CERT.pem -out first1934.tar
```

(Tried here with OpenSSL 3.0.13 on a 300 kB file: the round trip is identical.  The cipher has no integrity check of
its own; the posted sum of the archive is the check.)

## Verified on 26 December 2026

| | |
|---|---|
| frozen reading (`reports/ms1934_freeze.md` at `d3de090`) | 131 of 131 files match; list `c52e59e20532a81cba5df0f95a71d5b0c94f6536b37244b513f16f39e36fd6f1`; no other file in the folder |
| sealed addendum H15d (`annotations/ms1934/letters_v3/SHA256SUMS`) | 82 of 82 files match; list `1f6017632f7a5b701eff5d1b102af1b2e2853acb389fc7985f2ccc6e23f98054` |
| rows both hosts name alike | the second worker's `notebook_panels.py` on this run folder gives their `notebook-panels.json` exactly: 63 page images, 2,263 detector rows; 61 and 2,204 for the later stages |

## 1. The places of the letter questions (H15d): `h15d_locations.json` (in this folder since 26 December)

Schema `gb1-h15d-locations-v1`, made by `scripts/ms1934/exchange.py locations`.  **No letter, no candidate, no verdict,
no formula text** (the file has no `$` and no backslash).

| | |
|---|---:|
| rows | 39 (38 asked, 1 not asked) |
| question groups | 8 (rows asked: 14, 10, 4, 2, 2, 2, 2, 2) |
| formulas / places asked | 41 / 80 |
| positions | 6; none on a sheet photographed more than once |
| rows with one formula in the row / with two | 32 / 7 |

sha256 `3144c4edf29ed3e31ad08fe8688e35fcd14843400223e7e960024b1d8eb252a4`  `locations.json`
sha256 `674c25bc280600df9485b76a5ad31a3bcaeb499ecbd3914ffea0519080f8fe82`  `roster_private.json` (ID to question and row; stays here until the unmasking)
sha256 `60f2d3dd106a8f3b358ac1187ca6700983340824f047e126555eaa06ba174dfd`  `candidates_private.json` (for the unmasking: ID to the two letters, the judges' answer for the row and the verdict; 32 rows for the second reader's letter and 6 for the collator's, verdicts 5 / 2 / none 1, as in the addendum; written before any mapping and kept here until the mapping is fixed)

Each row: `id` (drawn at random), `group` (drawn at random), `asked`, `position` and `page` (B001 to B063), `image`,
`photo`, `side`, `image_size`, `page_rows` and `page_geometry_sha256` (the second worker's digest of the page's rows),
`row` (detector row number), `bbox` (the row in the page image, pixels, `[x0, y0, x1, y1]`), `same_sheet_as`, and
`occurrences`: for each formula concerned its number among the formulas of the row (`formula` of `formulas_in_row`,
struck ones counted), its number among all tokens of the row, the number of its symbols and letters in the frozen
reading, and the places asked as indices among the symbols (`symbol_index`) and among the letters (`letter_index`),
both from 0.  The row's box is the smallest box this chain has; inside the row a place is given by these ordinals.

## 2. The reading by detector row: `rows_v1/` (64 files)

Schema `gb1-rows-v1`, made by `scripts/ms1934/exchange.py rows` from the frozen lists and the stage readings of the
run.  `SHA256SUMS` of the folder: `14cf3eabcff0fddc2c819ac34a29c2fa9d770f55235e4ad5f86bb728550d7981`.

One file per position (`rows/B001.json` … `B063.json`) and `INDEX.json`.  Per detector row five layers in the second
worker's local convention (lower case, each formula one `¤`): `first` (the recogniser with its language model, all 63
positions), `text_pass`, `image_pass`, `final_ink` (the frozen reading, struck tokens too) and `final` (without
them), for the 61 positions that went on after layout; the frozen tokens of the row (words with class and
probability, formulas as typed, whether the second formula reading had the same); and the layout reader's record.

| | |
|---|---:|
| positions / with every layer | 63 / 61 |
| detector rows | 2,263 |
| frozen tokens / struck / formula tokens | 10,637 / 481 / 1,698 |
| words with a class (H / M / L / U) | 8,631 (4,867 / 3,593 / 133 / 38); 308 words have none |
| formulas: second reading the same / another / none | 1,339 / 220 / 139 |
| word tokens by layer (first, text pass, image pass, final with struck, final) | 8,515 / 8,348 / 8,427 / 8,495 / 8,186 |
| formula marks by layer | 1,750 / 1,719 / 1,825 / 1,780 / 1,636 |
| rows with a layout record | 1,003 (struck wholly 90, in part 74; set apart 460, piece 171, insertion 82, heading 24) |

## 3. The counting: `scripts/ms1934/compare_rows.py ROWS DIPLOMATIC`

Runs on whichever host holds both readings and prints counts only.  `DIPLOMATIC` is a folder with the second worker's
first diplomatic page records, one JSON per position named `B001.json` …, in the shape their `paired_adapter.py`
reads (`page`, `stage`, `image_size`, `geometry_sha256`, `lines` with `id`, `rows`, `bbox`, `role`, `text`,
`confidence`).  A page whose image size, row digest or role labels do not fit is refused.

The word rules are theirs, imported unchanged (`paired_content.project`, `merge`, `edits`; `paired_regions.link`;
`paired_adapter.ROLE_MAP`; `visible_words.retain`, `common`).  For every layer and page the script calls their
`paired_content.compare` as well and stops if a count differs.  Tables, each for all 63 positions, the 61 and the
53 outside every repeated view:

| table | what |
|---|---|
| `words_common:LAYER` | pooled word edits over the longer length on the components comparable for every layer; closer, tied, farther than the recogniser's layer |
| `words_pair:LAYER` | the same on the set their two-layer rule gives for (recogniser, LAYER) |
| `visible:LAYER` | their visible-words count: words their reader left unmarked that the layer has in order; the control with the next component of the page |
| `formulas:LAYER` | the same number of formulas as their reader, fewer, more |
| `formula_marks` | where both have the same number: formula by formula the same symbols or not, by the frozen reading's own mark (agreed, doubtful, one reading, fewer than four symbols) |
| `classes_comparable`, `classes_visible` | words of the final reading by class: shared with their reading at a place every best alignment has |
| `layout` | by detector row: struck here against cancelled there; set apart against no text there; insertion, heading |

Tests on invented rows: `tests/test_ms1934_exchange.py`.  A dry run over all 63 positions, with this host's own
recogniser layer standing in for the other reading, passed their check on every page.
