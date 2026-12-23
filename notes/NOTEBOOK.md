# Lab notebook — Bernays Gabelsberger transcription/translation

Chronological working notes. Newest entries at the bottom. Reports with
results live in `reports/`.

## 2026-12-23 — Day 1: inventory, page extraction, plan

### What the task is
(A) Produce a faithful German reading + English translation of Paul Bernays's
shorthand lecture manuscript *Mathematische Logik*, Göttingen 1929/30
(ETH Hs 973:212), without inventing prose from the mathematics.
(B) Preferably: a reusable pipeline (photo → layout → shorthand reading with
alternatives and confidences → German → English).

### Corrections to HANDOFF.md (it was written from an incomplete source list)
* The photo folder (`PB-Lect29–30/`, name contains an en dash) holds **68
  photos, covering all 125 manuscript pages**, not only pp. 82–125:
  `P3060466.JPG` = p. 1 (single leaf); `P3060467+k` = pp. `2+2k | 3+2k`;
  `P3060528` = pp. 124–125.  Verified by reading the page numbers in the
  corners of all 125 rectified pages (`data/preview/corners.jpg`).
* Five extra photos are sharper re-shoots of pairs that are out of focus in the
  P-series: `Vorl29-30p28.jpeg` (28–29), `IMG_1216` (58–59), `IMG_1217`
  (62–63, P-series is fine), `IMG_1218` (80–81), `IMG_1219` (120–121).
  The transcriber skipped exactly the blurred pages 28–29 (no page markers).
* The Schiff dictionary **is** present: `Schiff/1.pdf` is the whole book
  (Jos. Schiff, *Stenographisches Wörterbuch, System Gabelsberger, mit Wiener
  und Dresdener Schreibweisen*, Wien 1888, 114 PDF pages, ~106 spreads) and
  125 single-spread PDFs at higher resolution named by headword range.
* `PB-Zurich34-35.*` and the evidence companion files named in the handoff are
  not in the workspace; neither are photos of the 1927 or 1934 manuscripts.

### The supervision we actually have
`PB-MathLog27-30.tex`, lines 1464–4398 = expert working transcription of the
1929/30 lecture (German), with page markers.  Parsed by `src/texparse.py`:

| quantity | count |
|---|---:|
| page blocks (some cover 2–3 pages) | 113 |
| German word tokens | 7,183 |
| punctuation tokens | 1,552 |
| formula spans | 688 |
| gap markers (`TBC`, `-formulas`) | 108 |
| words the transcriber marked uncertain (`?`) | 28 |
| cancelled-text words | 48 |

So the in-domain training set is tiny (≈7k words), not line-aligned, and has
holes exactly where reading is hardest.  Consequences:
* generic Gabelsberger knowledge must come from elsewhere → the two
  dictionaries (Ruess ≈15k entries, Schiff ≈16k entries, each entry = longhand
  headword + printed shorthand outline) are the main extra data source;
* a held-out page set must be fixed early and never trained on;
* a language model may only *rank* sign-supported candidates.

### Prior art (web search, 23 Dec 2026)
* Transkribus public models `Gabelsberger_natural` (PyLaia, 430k words:
  Faulhaber diaries, Bavarian council minutes 1900, Carl Schmitt war diaries;
  13.4 % CER on its own validation set) and `Faulhaber` (12.2 % CER).  Closed
  platform; ground truth and weights are not downloadable.  Rabus (DHd 2024)
  reports generic Gabelsberger models transfer badly to new hands.
* LION dataset / Heil & Breznik (IJDAR 2024): Swedish Melin shorthand, 198
  pages, line-level CTC baselines; domain knowledge and synthetic lines help.
* No public Gabelsberger dataset or open model found.  One GitHub project
  (`cordjastram/shorthand-ocr`) has a rule-based Gabelsberger stroke
  synthesiser of unverified fidelity, no weights.

### Done today
* `src/pages.py`, `src/build_pages.py`: paper segmentation (Otsu on Lab b*),
  sheet quadrilateral, perspective warp to 2800 px page height, gutter split.
  All 63 P-photos processed automatically (sheet aspect 1.39–1.44 ≈ √2);
  re-shoots rectified from hand-picked corners (`annotations/reshoots.json`).
  Result: `data/pages/p001..p125.png`, manifest in
  `annotations/pages_manifest.json`.
* `src/ink.py`: local paper-level normalisation on the red channel +
  hysteresis threshold; removes verso show-through cleanly.
* `src/segment.py`: lines as ridges of an anisotropically blurred ink map,
  components assigned to nearest ridge, row fragments merged by facing-end
  heights, tokens by horizontal gaps.
* `src/texparse.py`: transcription → per-page tokens with flags.

### Plan (subject to revision as results come in)
1. Line/token segmentation for all pages; alignment of transcription to lines
   (automatic proposal + visual check), page-level train/dev/test split.
2. Baseline recogniser on Bernays lines only (CTC), report CER/WER.
3. Extract (headword, outline) pairs from Ruess and Schiff; pre-train on them.
4. Decoder with lexicon + German/logic language model, n-best alternatives
   and calibrated confidences.
5. Apply to all pages incl. the gaps; produce the edition (German + English)
   with uncertainty shown; package as a reusable CLI.
