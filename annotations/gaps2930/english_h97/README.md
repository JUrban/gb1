# English of the machine-read rows of 1929/30 (H97, 28 December 2026)

The rows of *Mathematische Logik* 1929/30 that have no transcription and carry a machine reading were the last
English in the three editions made by the local translation model.  Two translators (`claude-sonnet-5-6`), one
after the other, translated them under the brief and the controls of the two notebooks
(`config/translate_reading.md`; `scripts/ms1927/english.py`): word by word, a fragment stays a fragment, nothing
supplied, nothing mended.  **No person has checked the reading or this English.**

| | |
|---|---|
| rows, pages | 562 rows with at least one word on 77 pages (not the six test pages; not the 37 rows the second pass translated itself) |
| accepted by the program (every formula character for character, the same marks) | 77 of 77 pages; before, the older English: 45 of 77 |
| control pages as transcribed, chrF against the reviewed English | 0.964, 0.947, 0.906, 0.918 (local model 0.88, 0.83, 0.82, 0.83) |
| control pages with five words taken out | 0 of 20 supplied, 20 of 20 holes kept |
| English words per German word, rows of three words or more | median 1.00, mean 1.09 (older English the same); no row over 2.0 |
| rows whose letters are the same as in the older English | 363 of 562 |
| cost | 118,921 tokens (57,938 and 60,983), 7 and 14 tool calls |

What changes for a reader of the pages is mostly the marks: the older English printed a doubtful formula as `¤`
and often lost the brackets of a doubtful word; the new one carries both as the German has them.

The page builder prints a row's new English only while the row's German is the text that was translated (a hash
of the row as block E prints it, `transcription/machine_rows_english.tsv`); when a later round changes the row,
the older route comes back for that row until it is translated again.  Each page says how many of its rows carry
which English.

To repeat: `scripts/english2930.py sources OUT`, `scripts/ms1927/english.py packet DEST --dirs OUT --chars 20000
--seed 2930`, one translator a batch with `TASK.md` of its folder, `english.py check DEST`,
`scripts/english2930.py publish OUT DEST`, `src/edition/build.py --readings=readings_a1c`.

Files: `b01`, `b02` (the packet's German, the translator's English, `key.json` with the controls and the words
taken out), `rows.json` (the rows as printed, with hashes), `score.json`, `PROVENANCE.json`.  Notebook H97.
