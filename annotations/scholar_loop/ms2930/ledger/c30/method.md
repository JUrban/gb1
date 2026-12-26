# Method

`checks/page.py` parses the formulas directly from `text.md` (second-order quantifiers, his named properties with lowered variables, his order of strength), so what is tested is the text as it stands. `tools/logic.py` has no second-order quantifiers and is too slow for all relations on four things; it was not used. `run_all.py` takes about eight seconds.

Computed: well-formedness, definitions compared with their meaning over all relations on 1–4 things, absence of finite models, substitutions, agreement with pages 117, 121, 122. "Needs identity" is tested by doubling every thing. Not checkable: statements on infinite domains, on all axiom systems, and remarks.

Several lines (L18, L20–L22, L31, L32, L34, L36, L38, L41) test more than the page says; they are of kind `other` or `count` and say so where it matters.

Two of my own formalisations were corrected once (L21, L47; see the notes).

Few claims here are sensitive to a misreading: most formulas are definitions, and a wrong definition is still a formula. p. 123 r10 is the example: the ink plainly shows another order of the arguments, but the transcribed formula passes, so by the rules I entered no doubt; the first reader's doubt should stand on the ink.

Rows looked at: p. 123 r10, r11, r18; p. 124 r01, r05, r16, r17; p. 125 r04, r09, r12; overviews of pp. 123 and 124. Rows whose claim passed were otherwise not compared with the ink.

A next reader could compute: D1 and D2 on finitely described infinite structures; the continuity formula of p. 122 with the cut of p. 124.

The folder: the pages are 123, 124 and 125; `asked/` exists for p. 123 only. `text.md` of p. 125 r09 splits one formula into six tokens with the dollar signs only at the ends.
