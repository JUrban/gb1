# Method

Checked: 47 claims. Formulas with one-place letters are decided exactly (every non-empty set of kinds of things is run through). The equivalences of page 96 are proved, not only tested: a program drives the quantifiers inwards by 13 schemata, each of them decided, and compares the results. The metatheorems (94, Skolem, dual form) are tested on random formulas and structures of 2 to 4 things, with fixed seeds; the general reasons are in proofs.md. `run_all.py` takes about 12 seconds; `make_ledger.py` reads its output and writes ledger.tsv.

Not checked: Löwenheim's theorem (infinite domains). L47 rests on an infinite countermodel given by hand. L24 shows what his method yields, not that one existence sign is impossible by every method.

Where the checker fell short: `valid_upto` cannot take six-place letters, so I wrote a numpy evaluator (checks/lib.py).

The calculation could not choose at 94 r04.4: every proposed sense passes. It is not sensitive to the word forms in 96 r18, r21 and 97 r08, r11, r21, nor to the two signs after the exclamation mark in 95 r06.

Next reader: compute the example of page 98 with the dual form of L34, and the step 94 r03–r05 against page 93 (functions blind to some things).

In the folder: the brief's row names in examples end in .png, the files here are .jpg. `lecture/lecture.md` cites page 097 r22–r24; the page ends at r21. No list of doubts on record stands at the top of these pages.
