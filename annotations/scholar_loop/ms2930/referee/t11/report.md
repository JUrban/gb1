# Referee report: page 26, r30 without I 3

**Verdict: stands** (certainty 98).

## The statement

I looked at the page and at the cuttings of r16 and r30. The ink has N = (¬A→¬B)→(B→A) in r16 and (A→B)→(¬¬A→¬¬B) in r30, with the reference "I 4)." `answer.md` proves exactly r30, by substitution and detachment, from I 1, I 2, I 4 and N. That is the question of the item (X66). The page itself says only "with the help of I 4", not that I 3 is avoided.

One point the answer does not mention: the transcription of page 22 prints I 4 as (B→C)→((A→C)→(B→C)). The project reads (B→C)→((A→B)→(A→C)). Page 22 is not in my folder as ink. The transcribed form is only an instance of I 1, and page 27, r04 needs the prefixing form, so I accept it.

## The steps

I checked each by hand and again by program.

* 1–3: r17, r25, r29 as on the page, from I 1, I 2, I 4, N. In order.
* 4: ¬¬X→X→Y→¬¬Y, then N with ¬X, ¬Y for its letters. In order.
* 5: prefixing A to B→(c→B) gives (A→B)→(A→(c→B)), which is c→e. In order.
* 6–9: in order. Step 7 needs that d is c→B, which it is.
* 10, the heart: ¬e→¬¬e and ¬¬e→(¬e→¬t) give ¬e→(¬e→¬t); I 2 gives ¬e→¬t, N gives t→e, and t is detached. No exchange and no I 3 is hidden here.
* 11–14: step 10 is used with ¬¬A→A in the place of A, a theorem, so detachment is allowed. In I 4 the letters are ¬¬A, A, B. In order.
* I 3: the combinator term gives it. I also found a derivation of my own: from M→(p→q), with M = B→(p→q) a theorem and p = A→(B→C), step 10 used twice more gives p→(B→(A→C)).
* The three tables: all formulas named hold, detachment is sound, and r30 fails. The inference that I 3 does not follow from I 1, I 2, I 4 is right, because I 3 with I 4, r25 and r29 gives r30.
* No circle: V is nowhere used, and N is the premise of the page.

No step fails and no case is left out.

## The first reader's programs

`run_all.py` stops with an import error when run inside `proof/` as handed over, because it expects `tools/` and `units/` beside `checks/`. I ran the unchanged text with its base folder set to mine: 20 of 20 pass.

The checks test what is claimed:

* K02–K15 unfold proof terms into lines. A separate routine accepts a line only as an axiom instance or a detachment from two earlier lines. These are derivations, not tautology tests.
* K16 repeats r30 with `tools/logic.py`; K17 shows that the checker can refuse; K18–K20 go through all values of the tables.

The rule of step 4 and step 13 have no line of their own, but both are contained in the checked lines of r30.

The searches behind "Left open" are not part of `run_all.py`. I reran the three-valued one, and it finds no table without I 1. I did not repeat the search with four and five values. The answer rests nothing on it.

## My own programs

`checks/run_all.py`, 13 checks, all pass, with none of the first reader's code:

* J01–J07: steps 1–3, 5–10, 11–14, r33 and I 3 written as explicit lines with explicit substitutions (no unification), each line then checked.
* J08: the checker refuses a spoiled line.
* J09: an attempt to break the result. In all 265 two- and three-valued tables in which detachment is sound and I 1, I 2, I 4, N hold, step 10, r30, I 3, r25 and r29 hold as well.
* J10: without I 1, but with r25 and r29, none of 273 such tables refutes r30. This agrees with "Left open" and proves nothing further.
* J11–J13: the three four-valued tables recomputed. In each, the missing axiom and I 3 fail too.

## Consequence

X66 can be closed: I 3 may be used at r30 and can be spared. The remark in ledger line L24 may be changed as proposed.
