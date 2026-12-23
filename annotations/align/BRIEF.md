# Brief for hand-aligning a batch of pages

You align the expert transcription of Paul Bernays's shorthand lecture notes
(Gabelsberger shorthand mixed with ordinary mathematical notation) to the
segmented manuscript lines: for every segmented line of a page you decide
which transcription tokens are written on it.  You do not need to read
shorthand; you use formulas, punctuation, longhand, repeated outlines, word
counts and layout as anchors.

1. Read `/project/annotations/align/README.md` completely (tools, file format,
   evidence, rules) and look at the worked example
   `/project/annotations/align/p085.txt` together with its check sheets
   `/project/data/align_preview/p085_1.png`, `p085_2.png`.
2. For each page N of your batch:
   * `cd /project && rocm-venv/bin/python scripts/show_page.py N` (tokens + line ids);
   * look at `/project/data/seg_preview/pNNN.jpg` (whole page, lines boxed and numbered);
   * look at the line images.  Two renderings exist: `/project/data/lines/pNNN/lKK.png`
     (clean ink, white on black, normalised) and `/project/data/linecrops/pNNN/lKK.jpg`
     (colour crop with some margin: shows struck-out text, underlining and ink
     that shines through from the back of the leaf, which is NOT text);
   * optional first orientation: `/project/annotations/align_auto/pNNN.txt` is an
     automatic alignment made by a weak recogniser.  On pages with a complete
     transcription about 9 of 10 words are on the right line; on pages with
     gaps it is often wrong and it never marks untranscribed lines.  Use it
     as a hint only and verify everything yourself;
   * write `/project/annotations/align/pNNN.txt` in the format of the README;
   * run `rocm-venv/bin/python scripts/check_align.py N` and LOOK at the check
     sheets `/project/data/align_preview/pNNN_k.png`; correct and repeat until
     the validator prints OK and the sheets look right.
3. Many of these pages are only partly transcribed: `<<GAP>>` tokens mark
   places where the transcriber skipped material (often formulas or proof
   figures, sometimes whole passages of shorthand).  Lines that carry material
   which is not in the token list get `F` (formulas / proof figures only) or
   `U` (shorthand, possibly mixed with formulas).  Getting these right matters
   as much as placing the words: they tell us where the unread text is.  A
   line that mixes transcribed words with untranscribed material gets the
   token range, a `!`, and a comment saying what is extra.
4. Multi-page blocks: the token list covers several pages; assign on each page
   only the tokens written there.
5. Do not force a match; when unsure mark `!` and say why in the comment.
   Never edit any file other than `annotations/align/pNNN.txt` of your pages.

Report back briefly (plain text): per page — lines total, lines with tokens,
`U` / `F` / `X` lines, approximate (`!`) lines, tokens left unassigned and why;
and any evidence that the transcription is wrong or incomplete at a specific
place (page, line, what you see).  Factual; say plainly where you were unsure.
