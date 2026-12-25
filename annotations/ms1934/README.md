# 1934 manuscript (PB-Lect34LogKalk): what is public before the comparison freeze

The reading of this manuscript by **gb1 chain v2** (`config/chain.json`) was made on 25 December 2026 and is
kept out of the repository (`data/ms1934/edition`, git-ignored) until it has been compared with the other
worker's independent reading.  Public here:

- `PROVENANCE.json`: the record that sits in the frozen folder (same checksum as in the freeze list): chain
  definition, models, date, tokens by stage, and for each of the 63 page images the stages it went through.
  No text of the reading.
- `run/`: the scripts and prompt builders that drove the stages, the two page statements (`note.txt`,
  `note_collated.txt`), the grouping of pages into readers' packets, the repeat measurement (`h14.py`) and the
  freeze script.  They ran from a scratch folder and name it; they are kept as the record of what was done,
  not as a tool.  The readers' briefs and sheets are the chain's own (`config/`).
- `reports/ms1934_freeze.md`: counts, the repeat measurement (H14) and the sha256 of every frozen file.

Page files are named by original position in the photographs (`p001.md` … `p063.md`).

**After the freeze: a sealed addendum** (`letters_v3/`).  The blind third look at single letters (stage 10 of
gb1 chain v3) was put to the eight letter questions of this reading without touching the frozen files: 38 rows,
32 for the second reader's letter, 6 for the collator's; 31 formulas would be settled, 30 of them with a changed
letter.  Counts, provenance and checksums are in that folder; the verdicts stay local until the comparison.
