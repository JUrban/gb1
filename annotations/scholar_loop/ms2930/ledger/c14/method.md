Checked: all formulas of pages 55–57, every step of the betweenness proof, the substitutions, the logic of page 58. The tool cannot enumerate a three-place relation on four things (2^64), so `checks/common.py` has a small satisfiability search. By Herbrand's theorem it decides entailment between universal formulas completely, with = governed only by the axioms of the page. On page 58 only small one-place formulas occur; small domains decide them, so those lines are proofs too.

Formalisation choices: "the exchange of c and d in (9)" is compared with the formula used, ignoring order of conjuncts, sides of = and importation. "We lack the judgment …" is taken as "no formula with free variables says it", tested by passing to subdomains. No formalisation was changed after a FAIL. One helper line (L29) was extended afterwards by a computation for its note.

Result: the formulas are all right. The failures are one remark in words (an exchange left unnamed), one typing slip and one transcribed sentence lacking two words. The first reader had seen all three; the calculation makes the last two required and shows that both missing words are needed.

Not checked: the two struck beginnings, the omitted brackets of 58 r08, readings of words that no calculation touches (55 r03 verb; 58 r01 noch; 58 r14 Einsetzen or Einsetzung; 58 r21). L38 and L63 are only look-ups in `whole.md`.

A next reader could compute the condition on a in the schema together with pages 60 and 63, and the derivation of the rule A(a) / (x)A(x) on page 59.

Folder: TASK.md mentions `asked/`; there is none here. Page 58 r03 has two outlines without a token, so its changes use `r03.2+` and `r03.5+` (word to be inserted after that token), as the first reader did.
