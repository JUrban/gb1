# Planted questions for the letter judge (H15)

Rows of the 1929/30 manuscript (never one of the six test pages) in which one letter of the key's formulas is
blanked and the key's letter is one of two candidates.  `two_sided`: eight questions, 46 rows, three judges;
`one_sided`: four questions, 20 rows, one judge, the candidate without reference rows being the true letter of
twelve rows.  In each: `KEY.json` (kept outside the judges' folders), the judges' `question.md`, `refs.md` and
`answers.tsv`.  Images are rebuilt, with the same rows, by

    python scripts/ms1927/letters.py planted OUT KEY.json --judges 3
    python scripts/ms1927/letters.py planted OUT KEY.json --judges 1 --one-sided

and the answers scored by `python scripts/ms1927/letters.py score KEY.json FOLDER...`: 44 of 46 decided and all
44 right; 20 of 20 right.  The two rows answered "neither" are in `notes/transcription_doubts.md`.
