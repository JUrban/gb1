# Second-pass review of the English translation layer

Date: 2026-12-23.  Scope: all 117 files of `transcription/en/` against
`transcription/de/` (the expert transcription as marked-up German, ≈8,000
German words outside formulas).

## Method
* First pass (day 1): six translators working under
  `transcription/TRANSLATION_GUIDE.md` (literal, fragment as fragment, markup
  copied, glossary of Hilbert-school terms, `{Tr.: …}` notes for corrupt or
  ambiguous German).
* Structural check, automatic, every file: same paragraphs; identical multiset
  of formulas per paragraph; same number of `⟨…⟩`, struck-out spans, doubtful
  readings and editor notes (`scripts/check_translation.py`).  Result: 117
  files, 0 problems.
* Second pass (this report): four independent readers, each given a quarter of
  the files, instructed to look for real errors only (mistranslation,
  omission, addition, glossary deviation, markup violation, unsupported
  translator's note), to fix them minimally and to log every change
  (`transcription/review/batchN.tsv`).

## Result

| batch | files | German words | changes | of which sense errors not disclosed by a note |
|---|---|---|---|---|
| 1 (pp. 1–31) | 28 | ≈2,250 | 0 | 0 |
| 2 (pp. 32–61) | 30 | ≈2,400 | 3 | 0 |
| 3 (pp. 62–91) | 30 | ≈1,740 | 0 (+1 by the editor) | 0 |
| 4 (pp. 92–125) | 29 | ≈1,490 | 2 | 0 |

All six changes concern the same policy question — whether a word that the
transcription gives in an evidently corrupt form may be repaired *in the
running English*:

* p. 41 "gelangt" (had been rendered "succeeds" = "gelingt"), p. 42 "scheitert
  sich" (had been rendered "shows itself" = "zeigt sich"), pp. 74 and 113
  "Eins-Zeichen" (had been rendered "existential quantifier" = "Seinszeichen").
  In each case the first translator had disclosed the repair in a `{Tr.}`
  note.  The translation now gives the transcribed word literally and keeps
  the conjecture in the note, as guide rule 1 requires and as the other pages
  already did.
* p. 60: a doubtful-reading mark `?` had drifted from the verb to the pronoun.
* p. 108: a note added on "auf der ersten Stufe" (dative).

No omission, addition, glossary deviation or formula change was found.

## What the review cannot tell
The readers compared English with the *transcribed German*.  Whether the
German is what Bernays wrote is a separate question; the readers listed
63 places where grammar or context suggests a misreading
(`notes/transcription_doubts.md`).  Those are conjectures without sign
evidence and nothing was changed on their account.

## A defect found on the way
One reader noticed that the relation sign "<" was missing in the German of
pp. 87 and 89.  The cause was this project's LaTeX parser (formula spans
without letters or digits were dropped).  Fixed for pp. 51, 52, 53, 87, 89
(tokens, hand alignments, German and English page files).

## The machine translator used for new readings (`src/mt.py`)

The English layer of the transcribed text was made and reviewed by readers (above).  For
text that the pipeline reads itself — the untranscribed lines of this manuscript, or a new
page — a local model translates (the same 8-billion-parameter model that re-ranks the
readings; nothing leaves the machine).  It was measured on the ten held-out pages by
translating the marked-up German of `transcription/de/` and comparing with the reviewed
English (`python src/mt.py --eval`; character n-gram F-score, 1.0 = identical):

| pages | paragraphs | chrF | rejected by the check |
|---|---|---|---|
| dev 30, 53, 89, 118 | 51 | 0.83, 0.83, 0.82, 0.88 | 0 |
| test 25, 45, 64, 85, 91, 113 | 60 | 0.82, 0.81, 0.78, 0.88, 0.62, 0.65 | 1 |
| all ten | 111 | 0.79 (mean of pages) | 1 |

The two low pages (91, 113) are low mostly because the reviewed English carries long
translator's notes that the machine is told not to write.

**A failure found by this evaluation and closed.**  On the first run, page 64 scored 0.51:
after the two-word heading "Ableitung von Formeln." the model did not translate but went on
writing — two thousand characters of German about derivations, none of it in the
manuscript.  This is exactly what the edition must not contain, and the structural check
did not catch it (no formula, gap or doubt mark was affected).  Three guards were added
and tested (`tests/test_confidence.py::test_translation_check_rejects_invented_text`):

* the room for the answer is tied to the length of the source (1.6 × its tokens);
* an answer is cut at the first blank line (one paragraph in, one paragraph out);
* an answer is rejected if it is far longer or shorter than its source, or if it is
  German rather than English; a rejected paragraph is retried once and otherwise stays in
  German, marked `{MT failed check}`.

After that: page 64 0.78, page 45 0.76 → 0.81, mean 0.76 → 0.79.  The one remaining
rejection is correct behaviour: the model dropped the doubt mark of "[gedrängen?]", and the
paragraph was left untranslated instead.

What the check cannot see: a wrong word of the right length in English.  The machine
English of a proposed reading is therefore never better than the German reading above it,
and the edition prints the two together with the confidence marks.
