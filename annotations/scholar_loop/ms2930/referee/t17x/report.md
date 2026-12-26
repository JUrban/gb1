# Referee's report: R154, the letters a and x are not special

**Verdict: stands, with a gap.** The gap, in step 1 of "The proof", is closed below.

## The statement
It is the page's. The hypothesis on b is in the ink of 66 r15 ("... die Variable b nur an der Argumentstelle", continued by "vor" in r16), "y not in B(b)" is r17, the end formula is 62 r17, other letters 62 r18-r19, the being-sign 62 r20. I looked at the photographs. The calculus is that of page 63 with the renaming rule of 59 r04-r05, which the page itself uses (66 r24, 62 r16). The premise is rightly taken as a proved formula.

## The step that fails as written
**Step 1** says: "If a occurs in B(b), put a new free letter c for it throughout; otherwise skip this and step 5. ... Now a occurs nowhere." That is false if a stands in A but not in B(b): step 1 is skipped, a stays in A, step 2's "A* does not contain a" is false, and the schema in step 4 is refused.

Smallest witness: P(a) -> P(b) v not P(b). (J03). J02: refused in 4544 of 23968 cases, exactly when a is in A and not in B(b).

**Mend:** "If a occurs in *A -> B(b)*, put c for it throughout." This is also what the page says: 66 r16 "setzen dann für a, sofern es [auftritt]", with no restriction to B(b); ledger line L45 has "a in A or B".

## The other steps
* Lemma 1: follows. The new letter e is chosen different from s and t.
* Lemma 2: follows. In the case Qw G(w) no renaming meets w; in the case Qx G(x) no second x can stand in G, by the formula concept. The remark on enclosing quantifiers is met in steps 3 and 6.
* Steps 2, 4, 5: right once step 1 is mended.
* Step 3: right. x is gone from B** and A* is untouched, even if it has x or y.
* Step 6: right in this order: outer x to z, inner y to x, outer z to y. The inner y's are exactly the former x's, because y was not in B(b).
* Being-sign and other letters: truly the same steps; the lists 1, 2, 4, 5 and 3, 4, 6 are right.

## The first reader's programs
`run_all.py` does not start as handed in: `logic` is looked for in `proof/tools`, which is not there. With the folder's `tools/` on the path all 12 pass.

* **The programs hide the gap.** `kernel.derive` replaces a if it is in `letters(F)`, the *whole* line, and the table of K01-K02 uses one flag for a in either part. They test the mended step 1, not the one written.
* **K03** prints "every B(b)" up to two quantifiers and calls this complete. The generator allows only (Ex) as inner quantifier, and only "not" and "or" as connectives; neither limit is stated in the answer or the printed line. It misses 32 of 64 B(b) with two quantifiers. Harmless: J01 and J10 fill it in.
* **K04** likewise accepts the mended steps, not "every step" as written.
* **K12** prints that "the rules of 63 stay in force" when (y)F is read as false, but computes only the two schemata and one substitution, on samples. The formulas and modus ponens are not tested. The theorem does not rest on it.
* K01, K02, K05-K11 test what they print.

## My own programs
Own code, formulas as flat strings.

* J01, J04, J05, J10: the mended steps reach the goal in every case, for both schemata, all four connectives, both quantifiers and all four cases of the letters.
* J06, J07: both lemmas.
* J08: the statement itself by truth in all 128 structures on two things: 418338 cases with a true premise, none with a false conclusion. J09 is the control: with b also in A the test finds the false result.

## Consequence
R154 may be noted as "proved for all formulas" once step 1 is reworded.
