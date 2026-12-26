# Page 065 r15: does a mark tie "double negation" to the struck rows?

**Outcome.** No mark ties r15 to the struck rows. The words are certain. A struck word that the page text does not list shows that r15 was a comment on *pairs* of formulas: double negation "bzw" excluded middle. The sentence belongs to that earlier state and was left standing. As it stands it speaks of the negations just stipulated, and for those it is false. R144 keeps its status, `fails as written`.

## 1. What each answer would mean (calculated before the decision)

P is decided for each numeral, as on these pages. "Refused" means that a Kripke model refutes the formula.

| r15 speaks of | outcome | check |
|---|---|---|
| the two stipulated opposites, ¬∀xP := ∃x¬P and ¬∃xP := ∀x¬P | **false**: both excluded middles are refused, both double negations hold | K01–K03 |
| the general laws, with ordinary negation | true: the two laws stand and fall together | K07 |
| the struck formulas, with ordinary negation | half true: r14 is refused; r11 holds, and is refused only for undecided P | K08, K09 |
| only the inner negation stipulated, the outer ordinary | half true: the ∃ case is refused, the ∀ case is not | K10 |

*Proof for the first line.* By the stipulations ¬¬∀xP is ¬∃x¬P, which is ∀x¬¬P. Likewise ¬¬∃xP is ¬∀x¬P, which is ∃x¬¬P (K03). For a decided P(d), ¬¬P(d) gives P(d): if P(d) holds we are done; if ¬P(d) holds, it contradicts ¬¬P(d) (K04). So ∀x¬¬P gives ∀xP, and ∃x¬¬P gives ∃xP. ∎

*Proof that struck r11 holds with ordinary negation.* Assume ¬¬∀xP. If ¬P(d), then ¬∀xP, a contradiction; so ¬¬P(d), hence P(d), for every d. ∎

The second line is proved in `proofs.md` 8.

*Why the general link does not reach the stipulated opposites.* The link uses that what leads to a contradiction is thereby negated. The stipulated opposite asks for more: the refutation of ∀xP does not give ∃x¬P (K06). The law of contradiction does hold for the opposites (K05), so the condition named in the struck parenthesis r19–r20 is not enough to carry the link over to them.

## 2. The ink

* **r15.12–13.** A d-loop running into a p-loop below the line, then a long rising stroke, as in the gallery cuttings of "doppelt" and in struck r20. Then a low zigzag, a long rising join and a hook with a deep tail, again as in r20. Nothing resembles the "ausgeschlossenen dritten" of r17. The reading stands.
* **Marks.** On the rows and the overview, margins included, there is no caret, bracket, line, number or cross. The wedge with a flag at the end of r17 goes with r18, "s. 65", and points to the next page.
* **A struck word in r11 and r14**, between the struck formula and the valid disjunction, not listed in `text.md`. It has a short forked top and a stem falling to the left into a long loop. The gallery cuttings of "bzw" have this outline; "oder", "also", "auch" and "das" do not. In r11 a comma stands before it. In r14 one zigzag strikes formula and word together and stops before the disjunction. I read "bzw", about 85.

## 3. What the ink shows about the order of writing

1. "Bzw" needs something on both sides. So the disjunctions were not simply substituted for the struck formulas, as `proofs.md` 8 supposes. They were to stand *beside* them.
2. In r14 double negation followed by "bzw" was written a second time. So the formula in r11 had not yet been given up when r14 was begun.
3. In this state the text runs smoothly: neither pair can be inferred; "that is, double negation then no longer holds" (r15); Brouwer says instead that excluded middle fails (r16–r17); the parenthesis (r19–r20) explains why the two come to the same.
4. Later the double negations, both "bzw" and the parenthesis were struck, but r15 was not.

Steps 1 and 2 rest on the ink and on the reading "bzw". Steps 3 and 4 are inference: no stroke shows that r15 was written before the striking.

## 4. Fault or remark on the laws?

He took the two laws as equivalent (r19–r20), so r15 had the general link *behind* it. But "das heisst" and "dann" make the sentence a consequence of the stipulations, and there it is false. His reason for the striking is not on the page.

**Smallest true statement in its place:** "then the law of excluded middle no longer holds" (for these opposites, K01). This is for a note, not a reading.

## 5. For the table

* R144: status unchanged. The note should say that the general link holds for ordinary negation but not for the stipulated opposites.
* X22: what r15 refers to is settled as above.
* An editor may add the struck "bzw" to r11 and r14. No token changes, so no `changes.tsv`.

## 6. What remains open

The moment of the striking relative to r15, and its reason. K02, K05, K08 (first half) and K10 (second half) only search small models. For K02 and K08 the proofs are in section 1. For K05: a d with ¬P(d) contradicts ∀xP, and a d with P(d) contradicts ∀x¬P. For K10: ¬∃x¬P gives ¬¬P(d), hence P(d), for every d.
