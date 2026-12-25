## What the chain says about its own reading (no transcription exists)

| after | words | mean probability | predicted word errors |
|---|---:|---:|---:|
| first reading (recogniser, 61 pages) | 8,508 | 0.760 | 24.0 % |
| text pass | 8,434 | 0.849 | 15.1 % |
| image pass | 8,543 | 0.874 | 12.6 % |

These are the chain's own marks, calibrated on the 1929/30 manuscript; on this manuscript nothing can check
them.  The collators then wrote 2,570 lines (1,629 formula, 268 keep, 230 insert, 162 delete, 142 replace,
102 move, 19 struck, 9 valid, 9 new); 2,104 were applied (certainty 60 or more), 3 could not be placed.

## Second reading of the formulas (58 pages)

| symbols | formulas of the collator | second reader the same | another | none |
|---|---:|---:|---:|---:|
| 1 to 3 | 522 | 480 | 30 | 12 |
| 4 to 10 | 428 | 366 | 51 | 11 |
| 11 or more | 609 | 493 | 104 | 12 |

Of the 1,037 formulas of four or more symbols 859 are the same in both readings (83 %); the other 178 are
printed as doubtful.  115 formulas only the second reader has (22 of them struck out on the paper by that
reader's remark).  Positions 1, 2 and 3 hold no formula of eleven or more symbols and had no second reading.

## The one thing that could be measured: an opening photographed twice (H14)

Positions 46/47 and 50/51 show the same opening.  They went through layout, text and image stages,
collation and the second formula reading with different readers at every stage, none knowing of the
other; only the editor (text alone) saw both.  Design, expectation and decision rule were written into
`notes/NOTEBOOK.md` before any count (commits 4989c80, b112893); the bound on formulas was corrected
after the other worker's objection (9161ecb).

| | result |
|---|---|
| words after the image pass | 264 in each reading; 252 the same; 18 differing places (6.8 %) |
| ... lower bound | each reading on average at least 9 edits (3.4 % of its words) from the paper |
| words after collation (not independent) | 265 and 262; 10 differing places (3.8 %) |
| formulas of 4+ symbols after collation | 41 and 40; 66 of 81 have the same formula as partner (81 %); one best alignment on each page |
| ... lower bound | whole-formula edit distance 3 + 4 = 7; each reading on average at least 3.5 formulas (8 %) from the paper |
| formulas on which collator and second reader agree | 64 of 78 the same in the other photograph (82 %) |
| formulas printed as doubtful | 2 of 3 the same in the other photograph |

Expected: 8 to 18 % of words differing (found 6.8 %), 55 to 75 % of formulas the same (found 81 %), agreed
formulas the same at 80 % or more (found 82 %), doubtful ones at half or less (3 formulas: no finding).
Agreement does not show a reading is right: the readers are the same models with the same notation
sheets, and several German capitals of this manuscript are not on those sheets.

## Photographs

63 page images.  Positions 22, 24, 26 show the writer's page 14 and 23, 27 his page 15 (26 and 27 with a loose
slip across the opening); 46/47 and 50/51 are the opening above; 42 is the blank back of a sheet.  Positions 24
and 42 were taken out after the layout stage and are in the frozen folder with the first reading and the layout
answer only.  Page files are named by original position (`p001.md` … `p063.md`), never renumbered.
