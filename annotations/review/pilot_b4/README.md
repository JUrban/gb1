Visual review pilot (23 Dec 2026): verdicts of four independent readers on the machine readings of
the dev pages 30, 53, 89, 118 (recogniser checkpoint b4, epoch 40; read blind: no transcription
used as context).  Brief: `../BRIEF.md`.  Sheets: `src/edition/review.py` (first layout).
Scored against the expert transcription in `reports/data/review_pilot_score.json`
(`scripts/review_score.py`); used to fit the review stage of the confidence
(`src/htr/review_cal.py`).  The positions refer to the tokens of that checkpoint's readings,
which are kept with the scores (`rows`: page, line, pos, tok, verdict, ok).
