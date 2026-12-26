# The letters a and x are not special (66 r15–r25, 62 r13–r20; R154)

**Item.** Prove for all formulas, not for 300 samples: if b stands in 𝔄→𝔅(b) only at the argument place and y does not occur in 𝔅(b), then 𝔄→𝔅(b) yields 𝔄→(y)𝔅(y), and 𝔅(b)→𝔄 yields (Ey)𝔅(y)→𝔄.

**Outcome.** Proved by Bernays's own steps, for every formula and any free letter u and bound letter v in place of b and y.

## Rules used
* Schema (63 r08–r10): from 𝔄→𝔅(a) infer 𝔄→(x)𝔅(x), dually for (Ex); a only at the argument place. x is not in 𝔅(a), otherwise the result is no formula (63 r21).
* Free letter for free letter, throughout the line (63 r13). So the premise must be a proved formula, not a mere assumption about one b.
* Renaming (59 r04–r05): Qv G(v) becomes Qw G(w), also inside a formula, if w is not in G and the result is a formula.
* Formula (63 r21): free and bound letters are different sorts; a quantifier (x) stands only before an 𝔄(x) from an 𝔄(a) without x. So no letter is bound twice.

Write F[s→t] for: every s becomes t, also behind quantifiers.

## Two lemmas
**Lemma 1.** If F is a formula and s, t are free, F[s→t] is a formula with the same bound letters. *Induction on F:* clear for atoms and connectives. For Qw G(w), G(e) with a new free e is a shorter formula without w; so is G(e)[s→t], and Qw may be put before it.

**Lemma 2.** If y does not occur in the formula F, finitely many renamings lead from F to F[x→y], through formulas only. *Induction on F:*
* Atom: x, being bound, does not occur; no step.
* Connective: treat the parts one after the other.
* Qw G(w), w≠x: w≠y, since y is not in F. Apply the hypothesis to G(e), e new and free, then put w back for e. No step meets w, as only x and y are touched.
* Qx G(x): x is not otherwise in G (formula concept), nor is y. One renaming gives Qy G(y).

Inside a larger formula the steps stay legal if no quantifier that encloses F binds x or y. ∎

## The proof
Let Φ₀ = 𝔄→𝔅(b).

1. If a occurs in Φ₀, put a new free letter c for it (66 r16, r18); otherwise skip this and step 5. A formula by Lemma 1. Now a occurs nowhere.
2. Put a for b (r19–r20): 𝔄*→𝔅*(a). By the hypothesis of the theorem (66 r15) b stands in Φ₀ only at the argument place, so not in 𝔄. Step 1 changed at most a into c, and c, being new, is not b: b still stands only there. By step 1 a stood nowhere, so a now stands exactly where b stood: only at the argument place (r21); 𝔄* does not contain a.
3. In 𝔅*(a) rename x to y (r23–r24). y is not in 𝔅(b), hence not in 𝔅*(a), so Lemma 2 applies; the "exchange" is here a one-way renaming. In 𝔅**(a) x no longer occurs. 𝔄* is untouched and may contain x and y.
4. Schema (r25): 𝔄*→(x)𝔅**(x). Both conditions hold by 2 and 3.
5. Put a for c (62 r15). c was new, so exactly the old a's return: 𝔄→(x)𝔅′(x), 𝔅′ = 𝔅[x→y].
6. Exchange x and y inside (x)𝔅′(x) (62 r15–r16), with a new z as in 62 r10. Outer x to z: legal, z is new. Then y to x: Lemma 2, x is now absent. Then z to y: legal, y is now absent. Result: **𝔄→(y)𝔅(y)** (62 r17).

*Being-sign* (62 r20): the same steps on 𝔅(b)→𝔄 with the other schema; 1–3, 5 and 6 do not depend on the side or on the quantifier.

*Other letters* (62 r18–r19): b with x needs only 1, 2, 4, 5; a with y only 3, 4, 6. ∎

## What the program confirms
* K01–K02: each step replaces letters one by one, so a finite table of the kinds of letter decides all formulas; checked completely, it gives the end formula and the conditions of step 4.
* K03–K04: a checker that knows only the rules above accepts every step for 6336 pairs and 6000 random ones, both schemata. The 6336 are complete within the bounds K03 prints; there the only connectives are "or" and "not", and a quantifier inside another is always (Ex).
* K05: Lemma 2 on samples, in different orders.
* K13: step 2 on all 8208 pairs with 𝔄 up to one quantifier and 𝔅 up to one quantifier or one connective ("or", "not"). If b stands only at the argument place and step 1 has been done, its claim holds; if b stands elsewhere too, it fails each time.

On my argument alone rest the two inductions and that the steps act letter by letter.

## Nothing can be spared
* b also in 𝔄, or elsewhere in 𝔅: false results (K06, K07). So the hypothesis in 66 r15, untranscribed, is needed.
* y in 𝔅(b): the conclusion is no formula (K08).
* Step 1: without it the schema is refused, and forcing it gives a false result (K09).
* Step 3: row 22, cancelled, fails when x is in 𝔅* (K10).
* The third letter in step 6 (K11).
* Renaming itself: read every (y)F as false. The rules of page 63 stay in force, the theorem fails (K12). Page 63 omits it; it comes from page 59.

## Ink and status
I looked at 66 r15, r16 and r24. After "Ferner:" stands 𝔄→𝔅(b), then a single b among outlines; the encircled insertion under r23–r24 has 𝔅, star, (a). Both agree with the ledger's entries, repeated in `changes.tsv` (shorthand words taken over, not re-read). In r24 the sentence stops after 𝔅*: slip S25 stands; step 3 supplies the meaning.

R154 keeps `proved on the page with a repair`; its note should read "proved for all formulas" instead of "tested on 300 sample pairs".

Nothing remains open.
