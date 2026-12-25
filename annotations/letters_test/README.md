# Planted questions for the letter judge (H15, H15c)

Rows of the 1929/30 manuscript (never one of the six test pages) in which the key's letter is one of two
candidates.  In each folder: `KEY.json` (kept outside the readers' folders), the readers' `question.md`,
`refs.md` and `answers.tsv`.  No images.

| folder | what the reader had | readers | rows | decided | right |
|---|---|---|---|---|---|
| `blind/` | images and reference rows, **nothing typed about the row** (the stage as it is used) | 3 | 44 scored of 46 | 44 | 44 |
| `two_sided/` | images, references, and the row as typed with the letter blanked (first form) | 3 | 46 | 44 | 44 |
| `one_sided/` | the same; the true letter of twelve rows has no reference row | 1 | 20 | 20 | 20 |
| `text_only/` | the typed rows and typed references of the two folders above, **no image** (control) | 1 | 66 | 66 | 65 |

The control is why the first form was dropped: its test can be passed without the photograph.  `blind/` holds the
same 46 rows as `two_sided/`; two of them are not scored because the key is in doubt
(`notes/transcription_doubts.md`).  Images are rebuilt, with the same rows, by

    python scripts/ms1927/letters.py planted OUT KEY.json --judges 3 --blind
    python scripts/ms1927/letters.py planted OUT KEY.json --judges 3
    python scripts/ms1927/letters.py planted OUT KEY.json --judges 1 --one-sided

and the answers scored by `python scripts/ms1927/letters.py score KEY.json FOLDER...`.  `text_only/j1/BRIEF.md` is
what the control reader was told; its questions are those of the two first-form folders, numbered 1 to 12.
