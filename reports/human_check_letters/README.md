# A sheet of single letters for a human reader

What the blind letter check (report `reports/scholar_loop.md`, stage 8e) lacks is a reader who is not a model.
This sheet asks one: 37 single signs cut out of formulas of the 1929/30 manuscript, to be named one by one.

**Please read nothing else first.**  The report's section on stage 8e, the last section of
`notes/transcription_doubts.md`, the notebook entries H77 to H81 and the folders `annotations/letter_check/`
say what two models answered at these places.  Whoever fills in the sheet should not have looked at them.

## Where it is

The pictures are not in Git.  On the machine of the project:

    /project/data/letter_locate/human_sheet/reader/

* `TASK.md`: the same brief the model judges had.
* `exemplars.png`: 36 labelled signs of the same hand (three each of a, b, c, d, e, u, x, y, z, 0, 1, 2).
* `items.png`: the 37 unlabelled signs, numbered; `items/NN.png`: each of them enlarged.

The sign in question is the one in the middle of each picture.  No formula, row or page is shown.  Some items
are known to us and some are not; the sheet does not say which.

## What to hand in

A file `answers.tsv` in that folder, one line an item, tab-separated: the number, the sign (one of the twelve,
or `cannot tell`), a certainty from 0 to 100, and a few words on what was seen.  `cannot tell` is a full
answer.  About fifteen minutes.

The quick way: open `sheet.html` in that folder in a browser (a local page; nothing leaves the machine).  It
shows the labelled signs at the top and each item enlarged with one button a sign; "Save answers.tsv" writes
the file, which then goes into the folder.  The page is made by `python scripts/letter_form.py FOLDER` and
holds nothing that the folder does not show; the second sheet has one too.

## What happens with it

    cd /project && rocm-venv/bin/python scripts/letter_check.py score data/letter_locate/human_sheet

prints how many of the 12 hidden controls were named and the answer at each of the 25 places asked.  These go
into the report beside the two models' answers, place by place.  The list of places, the labels of the
examples and the key stay outside Git until the sheet has been read (`data/letter_locate/human_spec.json`,
`human_uses.tsv`, `human_sheet/host-only.json`); the sheet can be rebuilt from them with
`scripts/letter_check.py build … --judges reader --seed 86`.

## A second sheet: capitals, a connective and a zero

    /project/data/letter_locate/human_sheet_2/reader/

The same kind of sheet for the five signs of notebook entry H82: 24 labelled signs (four each of A, B, C, 0,
& and ∨), 17 unlabelled items.  Hand in `answers.tsv` in that folder in the same form; about ten minutes.

    cd /project && rocm-venv/bin/python scripts/letter_check.py score data/letter_locate/human_sheet_2

Its spec, uses and key are `data/letter_locate/human2_spec.json`, `human2_uses.tsv`,
`human_sheet_2/host-only.json` (seed 87, cuts 88 wide); no labelled sign comes from a row that a locator
could not place in full.

Built on 27 December 2026 from the places of notebook entries H77, H80 and H81: grey cuts at fixed levels,
examples and controls by the rule of `scripts/letter_locate.py uses` (three shown, one hidden a sign).
