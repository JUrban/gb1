# Which recursions does the note mean, and what does V then leave?

**Item.** Decide from the ink which recursions the note 055 r28–r32 with 108 r00–r01 admits; determine the class of relations of page 050 and the force of R101.

## 1. The ink

**The two pieces are one note.** 055 r32 is a comma, an *opening* bracket and the outline of "wobei"; the page ends there. Page 108 begins, after its number, with a subordinate clause that ends with a stop and a *closing* bracket (at the edge of r01 and r02), and it has no opening bracket of its own. Bracket, syntax and the leaf numbers 51 and 52 agree: n21 was right, n08 wrong.

**The clause (108 r00–r01)**, compared with the gallery:
- `einsetzung`, `ausdrücke`, `erhalten`, `funktionen`, `vorhergehenden`: same outlines.
- The long word after "aus den": the outline of `funktion` with a loop at the top right, joined to that of `wert` (round bow, point, long rise), with a hook for -en. "Funktionswerten" stands.
- `rekursion`: the outline of 056 r14. `definierenden` has no gallery form (only "definierte"). The word struck before it is illegible.

So: "…(wobei jeweils in der Rekursion die definierenden Ausdrücke durch Einsetzung aus den Funktionswerten der vorhergehenden Funktionen erhalten werden.)"

**Two doubts on 055, neither touching the result** (`changes.tsv`):
- r28: read "dinge". The first letter is an open bow, without the loop of "ding" (055 r08); it is the outline of "menge" in 055 r09. The sense is then "die Menge wird … definiert durch eine Relation". The sign before it, read "auf", looks like "ja" (108 r19).
- r31: read "rekursion". The end has the loop with foot of "funktionen" (108 r01), not the plain bow of 056 r14 and 108 r00: plural.

## 2. Which recursions

φ(a,1)=g(a), φ(a,n+1)=h(a,n,φ(a,n)), with g and h composed by substitution from functions already introduced: what is now called primitive recursion. No quantifier and no relation variable enters a defining expression.

The one latitude left is whether nested substitution is also "elementary". It does not matter:

**(A)** With + and · admitted, the relations are exactly those definable in (N,+,·), the *arithmetical* ones, under either reading. A primitive recursive graph is expressed by a coded course of values (K01, K02); a nested recursion has a finite table that certifies each value (K03).

**(B) The addition is needed.** From Seq and = alone, with the logical signs, no relation satisfies S(R). Proof. By elimination of quantifiers (standard) such an R has, for some K, one constant truth value on all x,y>K with |x−y|>K. If R is not empty, closure under smaller ratios puts (K+1,v) into R for large v. So R is true in that whole region, contains (u,K+1) for all large u, hence pairs of arbitrarily large ratio, and by closure every pair. That contradicts the second demand. (Without order, Seq and = cannot tell which of two far numbers is larger. K04: K=1..5.) V would be empty.

## 3. R101 for this class

**Theorem.** There is a predicate P(R), written with number quantifiers only, whose V is not arithmetical.

Proof.
1. Code the sentences about + and · by numbers k≥1. Let Tₙ be the set of codes of true sentences with at most n logical signs, T the union. Each Tₙ is arithmetical (standard, induction on n); T is not (Tarski).
2. αₙ = Σ_{k∈Tₙ} 3^(−k). Then 0<αₙ≤1/2. Rₙ(x,y): x/y<αₙ is arithmetical and satisfies S.
3. From any cut below a number with ternary digits 0 and 1 only, the set of places with digit 1 is recovered arithmetically: what follows place k adds at most 3^(−k)/2, so the digits are fixed one after the other (K06).
4. P(R): S(R), and the upper bound of R has only digits 0 and 1, and for some n the recovered set contains only codes of sentences with at most n signs and satisfies the clauses of truth for them. By induction on the number of signs exactly one set does so for each n, namely Tₙ (model: K05). So P holds of the Rₙ and of nothing else.
5. The Tₙ increase, so V(x,y) holds exactly if x/y < Σ_{k∈T} 3^(−k) (model: K07). If V were arithmetical, T would be, by 3. Contradiction.

**"However the boundary is drawn."** The proof repeats word for word if any finite number of further basic relations or functions is added: take the sentences of the enlarged language. So it holds for every boundary drawn, as here, by finitely many basic relations with +, · and the logical signs over numbers.

**Limits.** It is not true of every P: if P holds of one R only, V is that R. Nor of every class: one closed under unions, such as all relations, keeps V (K08; S15). The claim must be read "V does not in general belong".

## 4. Outcome

One reading for the clause; X46 can be closed. R101 changes from "stated, tested only" to "stated, proof supplied by a reader", in the sense just given.

**Resting on argument, not program:** (B) for all K, the theorem, and the standard facts cited (elimination of quantifiers, coding, partial truth, Tarski).

**Open:** the struck word in 108 r00. The photograph of page 050 is not in the folder; its formulas were taken from `whole.md`.
