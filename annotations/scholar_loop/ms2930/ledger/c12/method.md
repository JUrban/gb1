# Method

Nearly everything on these pages can be decided. Three predicates give eight types of things; a sentence of these pages depends only on which types occur. `checks/lib.py` tries all 255 non-empty sets of types, so PASS is a proof here. `tools/logic.py` has no sign for "something is"; I built the judgements on its parser and checked all 256 moods again with `valid_upto(.., 3)`: no disagreement (L62, most of the 25 seconds).

The formulas are taken by program from `text.md`, not retyped; only missing ones (L18, L19, L28, L56) are typed in the script. If `text.md` is changed, the run shows it. For most steps the program also put on or took off every single bar: practically every such misreading breaks the step, so the bars of pp. 48–50 are secured by calculation. This does not cover exchanges of symmetric members (S & P for P & S).

A line of kind `reading` has PASS when the proposed reading passes. Three FAILs: L10 (tacit condition), L26 (slip, plus missing), L39 (reason too strong). None has a repair in the ink. First versions that failed: L03 (24 instead of 19), L55 (without existence of A), and the long overline as negation (L22).

Not checkable: words (zusehen, herauskommt, angängig, Form/Formel) and L04. In L27 the calculation supports "für", but the word rests on the ink.

Next: compute p. 51 (four rules of Brentano) and p. 46 with the same engine.

Folder: `text.md` splits doubtful formulas into tokens; the long overlines should be typed as lines of inference. On p. 48 r21 and p. 50 r21 the first reader entered `change` on transcribed rows; I entered `doubt`. No `asked/` here; nothing else wrong.
