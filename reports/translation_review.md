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
German is what Bernays wrote is a separate question; the readers listed some
70 places where grammar or context suggests a misreading
(`notes/transcription_doubts.md`).  Those are conjectures without sign
evidence and nothing was changed on their account.

## A defect found on the way
One reader noticed that the relation sign "<" was missing in the German of
pp. 87 and 89.  The cause was this project's LaTeX parser (formula spans
without letters or digits were dropped).  Fixed for pp. 51, 52, 53, 87, 89
(tokens, hand alignments, German and English page files).
