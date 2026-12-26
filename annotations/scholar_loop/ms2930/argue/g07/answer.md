# What is "our former lemma" (115 r17), and what is 101 r17 for?

Two separate questions; the verdict *two senses stand* is due to the second. ∀X, ∃X stand for his (X), (EX); F for his Fraktur letter.

## A. Page 115, r17

**The claim.** "Es gilt nun auch wieder unser voriger Hilfssatz." No formula, name or page number stands beside it, and the page gives no argument. It states that a lemma proved before for the calculus with bound individual variables holds again in the calculus with bound formula variables.

**Which lemma?** Candidates in the pages at hand:

| candidate | called a lemma? | holds again? | fits here? |
|---|---|---|---|
| Skolem's lemma, 95 r06–r17 | yes: "Hilfsbetrachtung" 95, "Skolemscher Hilfssatz" 98 r08 | yes (K01, K02) | yes, see below |
| Skolem's normal form theorem, 95 r03–r04 | "Satz von Skolem"; but 98 r08 uses "Hilfssatz" loosely for its application | for individual quantifiers by the lemma; for all second-stage formulas not by this route | possible as a by-meaning |
| transformations behind quantifiers, 70–71, 79 | "Folgerung" | yes | already covered by r01–r04 |
| valid for more things ⇒ valid for fewer, 94 | "Bemerkung" | **no** (K06): ∃X∃x∃y(X(x)&¬X(y)) is true for 2, 3, 4 things, false for 1 | no |
| derivable from closed axioms = implication derivable, 90 | no name | yes, and 118 needs it | not called a lemma |
| something on a held-back page (113; also 45, 64, 85, 91) | unknown | – | cannot be excluded |

Page 113 is a weak rival. Page 114 opens with "we must *now* have rules" for bound formula variables, so before it there was no calculus in which a lemma about them could be proved. "Auch wieder" points to the older calculus. Page 113 could at most have recalled the lemma.

**In what form can it hold?** Page 95: ∀xF(x) and ∀x(F(x)→A(x))→∀xA(x) are deductively equal, A not in F. A literal copy with X for x would contain "Z(X)", a formula variable with a formula variable as argument, which 114 r05–r06 forbids (K04). Two forms remain:

1. the old lemma, F now being any formula of the enlarged calculus;
2. the new form, with A bound: ∀xF(x) ~ ∀X[∀x(F(x)→X(x))→∀xX(x)].

The page does not choose between them. The second is the gain: deductive equality has become an equivalence, which is the programme of 118 r15–r18.

**Proof (supplied; K01 for four sample formulas, two with bound formula variables; the steps do not depend on F).**
→: ∀x(F(x)→A(x)) → (∀xF(x)→∀xA(x)); exchange the antecedents; A is not in ∀xF(x), so bind it by the rule of page 114.
←: drop ∀X, put F(c) for A(c); ∀x(F(x)→F(x)) is derivable and falls away.
The same with the prefix ∃x∀y (K02). The proviso "A not in F" is needed for form 1 (K05); in form 2 the variable is bound and rule and substitution see to it.

**Why the place fits.**
* *Before it*, r09–r16 prove that ∀X and ∀x may be exchanged. The lemma under a leading ∀u gives ∀u∀X[…]; the exchange brings ∀X to the front (K02). So the exchange is just what one needs for using the lemma repeatedly.
* *After it*, page 116 begins with "Anwendung". Its r10–r15 put a=c for A(c) and let the derivable a=a fall away: the second half of page 95's proof. Indeed 116 r15, a=b ~ ∀X(X(a)→X(b)), follows from the lemma without prefix, F(b) ~ ∀X[∀x(F(x)→X(x))→X(b)], with a=x for F(x) (K03). The page does not say that it applies the *lemma*; "Anwendung" may refer to the whole calculus. This connection is mine.

**What a proof needs that the page does not name.** Which lemma; the final binding of A; and substitution for A of formulas that themselves contain bound formula variables. This last is full comprehension. The rule of page 63 admits any formula, but was given before such variables existed; 114 does not comment on the extension.

**Result:** one sense, Skolem's lemma, about 86. R264 could then read "stated, proof supplied by a reader", with the identification kept as a proviso.

## B. Page 101, r17

**The page.** "Hinzunahme der Identität": r13 is valid exactly for ≥2 things, r14 exactly for ≤2, both together for 2 (K10). Then r17, ∀x∃y(A(x)&A(y)→x=y), without a word. It claims nothing, so there is nothing to prove. As it stands it follows from a=a (y:=x) and is valid for every number of things (K08).

**Sense 1: a slip in the prefix.** With ∀x∀y or ∃x∀y before the same matrix the formula is valid for exactly one thing (K09); ∀x∀y is also the usual "at most one thing has A" (K13). It would continue the series ≥2, ≤2 with "one". For it: the topic; the matrix, whose A(x)&A(y) is pointless under ∃y; and r14, where he made and mended a mistake in the placing of quantifiers. There (z) first stood in the prefix; with the arrow in its scope that formula is trivial for the same reason, y=x (K10). Against it: the ink has ∃y clearly, and he went over this very row (A(y) struck) without changing it.

**Sense 2: meant as written**, a formula with identity valid whatever the number. Two uses are possible. (a) A test of 94's rule: prefix ∀x∃y, so one thing decides, A₁&A₁→1=1. The rule survives identity for this prefix: if x has no suitable y, then y=x fails too, and x alone is a counterexample (K11: all 64 matrices with one letter, up to 5 things). (b) A preparation for 102: with a letter I for "=" the formula is no longer valid, and ∀xI(x,x) alone restores it (K12). For it: the ink. Against it: no word says so, and 102 r01 begins with other letters, A(x), B(x,y).

**Excluded:** ≠ for =. It would give "at least two" (K09), but no stroke goes through the sign.

I lean slightly to sense 1 (about 55 to 45). That is no ground for changing the row. The edition should print it as it stands, with a note.

## Rounds between argument and ink

1. *Asked:* is 115 r17.8 really "Hilfssatz"? *Ink:* two outlines, the same pair as in 98 r08 "Hilfssatzes". *Changed:* nothing; the candidates without that name fall back.
2. *Asked:* "früherer" or "voriger"? *Ink:* long upstroke, thick downstroke, R, as in "voriges" 120 r04 without its s-loop. *Changed:* read "voriger", as the first reader proposed. "Voriger" might suggest page 113; but "unser voriges Problem" on 120 points back to page 103, seventeen pages. So it does not decide for 113.
3. *Asked:* is something lost after r17? *Ink:* full stop; it is the last row of the leaf; 116 starts with one outline, "Anwendung". *Changed:* led to K03.
4. *Asked:* 101 r17: is it (y), or ≠? *Ink:* neither; (Ey) and = are clear, A(y) is struck, the space below is empty. *Changed:* sense 1 needs a slip on the paper.
5. *Asked:* did he make such a slip nearby? *Ink:* under the blot in r14 a bracket and a z are visible, and (z) is inserted above the line before A(z). *Changed:* sense 1 gains weight. Whether the arrow stood in the scope of the first prefix cannot be seen.

## Open

Page 113, which could overturn A; students' notes, which could settle B. The candidates in A are complete only for the pages I have. That second-stage normal forms cannot be had by this route is shown for the literal copy only (K04). The programs check samples and small domains; the general proofs are those given here.
