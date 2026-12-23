# Line alignments: transcription tokens ↔ segmented manuscript lines

Purpose: the expert transcription (`PB-MathLog27-30.tex`) is page-level
running text.  To train and evaluate a recogniser we need to know which words
stand on which manuscript line.  One file per page: `pNNN.txt`.

## Tools
* `rocm-venv/bin/python scripts/show_page.py N` – prints the page's
  transcription block as indexed tokens (`17:zählig`), and the ids of the
  segmented lines.  Token decorations: `⟦…⟧` formula (LaTeX), `<<GAP>>`
  material the transcriber skipped (TBC / "-formulas"), `{NOTE:…}` editorial
  remark, `word?` reading marked uncertain by the transcriber, `word~`
  cancelled (struck out) in the manuscript, `word^` editorial supplement that
  is NOT written in the manuscript.
* `data/seg_preview/pNNN.jpg` – the page at half size with every segmented
  line boxed and numbered (the number is printed left of the line).
* `data/lines/pNNN/lKK.png` – the clean image of a single line (white on black).
* `rocm-venv/bin/python scripts/check_align.py N` – validates `pNNN.txt` and
  renders check sheets `data/align_preview/pNNN_k.png`: every line image with
  the text you assigned printed underneath.  ALWAYS look at them.

## File format
```
<line-id>[!] <spec>   # optional comment
```
`spec`:
* `a-b,c,d-e` – token indices (inclusive ranges), in the order written on the line
* `F` – formula(s) only that are not in the transcription
* `U` – shorthand that is NOT in the transcription (inside a gap)
* `X` – not running text: page number, archive stamp, stray marks, drawings
A `!` after the line id = approximate (ink and tokens do not match cleanly,
e.g. the line contains struck-out text without tokens, or you are unsure of
±1 word at a line end).  Every segmented line id must appear exactly once.

## How to align (evidence, in order of reliability)
1. **Formulas** are written in ordinary mathematical longhand – read them and
   match them to the `⟦…⟧` tokens.  A formula-only line whose formula is in the
   transcription gets that token's index; otherwise `F`.
2. **Punctuation** `, . : ; ( ) „ “ ? !` is written normally and visible.
3. **Longhand words** (names such as Skolem, Löwenheim, Frege; Latin letters,
   numerals, "I.", "§") are written normally.
4. **Repeated outlines**: the same German word is always the same outline.
   E.g. on p. 85 the big hook is "Formel(n)", "k-zähl" shows a Latin k.
   Use repetitions inside the page to pin word positions.
5. **Counting**: one outline ≈ one word; very short function words (der, die,
   und, in, zu, ist, so …) are tiny strokes and sometimes fused with a
   neighbour; long compounds may be written as two outlines.  Expect
   8–14 words on a full prose line.
6. Underlining in the manuscript ↔ emphasised words; indentation/paragraph
   starts ↔ sentence starts.

Rules:
* The transcription is in reading order but may deviate (marginal additions,
  insertions written between lines).  An interlinear insertion is its own
  segmented line: give it the inserted tokens and remove them from the host line.
* Cancelled words (`~`) are struck through in the image: assign them to their
  line.  Editorial supplements (`^`), notes and gaps may be included in a range
  or left out; they are ignored.
* Multi-page blocks: the token list covers 2–3 pages; assign only the tokens
  that are on your page.
* Do not force a match.  If a line cannot be placed with confidence mark it
  `U` (shorthand) or `F` (formula) and add `# unsure`.  A wrong alignment is
  worse than a missing one.
* If you see evidence that the transcription itself is wrong or incomplete
  (e.g. clearly more words on the line than tokens), note it as a comment.

See `p085.txt` for a worked example.
