# Proofs of pages 119–122, with the ledger lines that check them

Modern notation: ∀X, ∃X bind formula variables. "Exact" checks are complete; "up to n" is evidence.

## 1. Deduction-equality of A and A&B: ∀X X ↔ ∀X∀Y(X&Y) (p. 119, left column)

A struck first attempt (r01, L01) put the implication A → A&B, which is not provable.

1. ∀X X → A (r03; L02)
2. ∀X X → A&B, substitution (r05; L03)
3. ∀X X → ∀X∀Y(X&Y), binding A and B (r06; L04)
4. ∀X∀Y(X&Y) → A&B (r07; L05)
5. A&B → A (r08; L06)
6. inference line; ∀X∀Y(X&Y) → A by chain inference (r09; L08). As transcribed the line has become a negation bar over this formula, which makes it a contradiction (L07).
7. → ∀X X, binding A (r10; L09). Together: the equivalence (L10).

*Complete with the change of L07/L08.*

## 2. A(a) and ∀x A(x) (p. 119 r01–r04)

Both closures are the one formula ∀X∀x X(x) (L11). *Complete as read.*

## 3. ∀x A(x) and ∃x A(x): ∀X∀x X(x) ↔ ∀X∃x X(x) (p. 119 r05–r15)

Statement: L12; half to be derived: L14; the other half is not written (L13).

1. ∀X∃x X(x) → ∃x A(x) (r10; L15)
2. → ∃x(A(x) & ¬A(x)), substitution (r11; L17; with the transcribed ∨ also an instance, L16, but useless)
3. a struck beginning with an arrow, which could not have been continued to a provable formula (r12; L18)
4. ∀x(¬A(x) ∨ A(x)) ∨ ∀X∀x X(x) (r13; L19)
5. ∃x(A(x) & ¬A(x)) → ∀X∀x X(x), which is 4 rewritten (r14; L21); with the transcribed ∨ false in every domain (L20)
6. chain inference (r15; L23; with ∨ a premise is false, L22)

*Complete with the changes of L17 and L21.*

## 4. Validity and satisfiability (p. 119 r16–r22)

¬∀X∀Y 𝔄 ↔ ∃X∃Y ¬𝔄 (r19; L24) and ¬∃X∃Y 𝔄 ↔ ∀X∀Y ¬𝔄 (r20; L25). Stated; the proof is the negation rule (p. 115) used twice. *Complete as read* (as a citation). The remark r21–r22 is not checkable (L26).

## 5. Example of the extended decision problem (p. 120 r01–r03)

∀X∃Y∀x((¬X(x) ∨ ¬Y(x)) & (X(x) ∨ Y(x))). Not asserted to be provable; it is, with ¬X for Y (L29). As transcribed the second member is outside the prefix (L27). Calculation requires the brackets; the letter x rests on the ink (L28). The question r04–r08 is not checkable (L31). *Complete with the change of L29.*

## 6. The two definitions of infinity (p. 120 r09–r15)

**D1** ∃Y[Y irreflexive, transitive, serial]. No model with 1–4 things (L32); < on the numbers satisfies it (L33). General: a chain of successors never returns. *Definition correct with the bracket of L35.*

**D2** ∃Y{∃x∀y ¬Y(y,x) & ∀x∀y∀u∀v[Y(x,u)&Y(y,u)&Y(v,x) → Y(v,y)] & ∀x∃y Y(x,y)}.

* With the transcribed transitivity clause the domain {1,2} with Y(1,2), Y(2,2) is a model (L36); there are 2, 33, 804 such relations on 2, 3, 4 things, the numbers lecture.md gives.
* With the clause of the ink there is none on 1–4 things (L37). General (first reader's proof, which I checked by reading): call things equivalent if they have the same predecessors. By the clause all predecessors of one thing u are equivalent, so the class of u determines one class, that of its predecessors. Every thing is a predecessor (totality), so the classes of things that have predecessors are mapped onto all classes; but the class of things without predecessors is not empty and is not among them. Impossible for finitely many classes.
* Every one-to-one mapping on a proper part satisfies it (L38); the clause is properly weaker than one-to-one-ness (L39).

*Definition correct with the changes of L37 and L41.* The equivalence D1 ↔ D2 is only asked (p. 121 r02): *gap*, not on these pages (L42).

## 7. Countability (p. 120 r16–r17; p. 121 r20–r22)

p. 121: ∃Y(Y one-to-one & ∀x∃y Y(x,y) & ∃x{∀y ¬Y(y,x) & ∀Z[Z(x) & ∀u∀v(Z(u)&Y(u,v)→Z(v)) → ∀w Z(w)]}). No finite model (L59); without the totality clause exactly the n! successions of n things are left (L60). So with it Y is the successor relation of a sequence without end. *Definition correct*; the last brackets are cut off or unwritten (L62, L63).

p. 120 abbreviates the induction. **Against lecture.md J 5 and first/ (S6):** that ∃x does not reach the induction is no error of content. If a has no predecessor and induction holds from b, then a = b: otherwise put for Z everything except a; it contains b and is closed (L44, up to 3 and by this argument). So "some first thing, and induction from some thing" already says what p. 121 says (L43). Only when no start is named, that is, induction from every thing, does the formula become contradictory (L45). The rewriting on p. 121 makes the start explicit; it does not correct a false formula. *Correct with the bracket of L47, given a start for the induction.*

The struck first wording of p. 121 r21 is contradictory: if the converse of Y is a function, everything is an image (L61).

## 8. Struck lemma (p. 121 r03–r06)

Without the insertions trivial (L48). With them false for a two-cycle (L49). *Fails*; struck by him.

## 9. Function; existence of the sum (p. 121 r07–r16)

∃Y 𝔉(Y) is provable by identity (L50), and 𝔉 is satisfied by exactly the nⁿ mappings (L51).

∀x∃Y[𝔉(Y) & ∀z(Y(0,z)→z=x) & ∀y∀z∀u∀v(Y(y,u)&Y(z,v)&Sq(y,z)→Sq(u,v))]: stated without proof. Y is k ↦ x+k (L56). Proof (reconstruction): induction on x; for 0 identity; from Y for x pass to Y'(c,d) := ∃h(Y(c,h)&Sq(h,d)) for x' (step checked, L55). It uses only that the successor is total and single-valued, and induction (L53, up to 3); without induction it fails (L54). *Statement correct as read; proof not on the page.*

## 10. Struck definition of finiteness (p. 121 r17–r19)

True in every domain: put X for Y (L58). *Fails* as a definition. No one-sign repair is possible: a closed formula with one-place bound variables only has the same value in all sufficiently large domains, finite or infinite (standard game argument, not computed).

## 11. Order whose cuts are jumps (p. 122 r02–r10)

∃Y[Y a linear order & for every division U, V with U before V: ∃x∀y(Y(x,y)↔V(y)) & ∃y∀x(Y(x,y)↔U(x))].

1. Every finite order satisfies it (L64, L65); the letters of r06 cannot be exchanged (L66); the clause on V in r05 is superfluous (L67).
2. The order has this property iff between any two things there are finitely many. *If* : between u in U and v in V there are finitely many, so U has a last and V a first thing. *Only if*: let a < b and let U be the things c with c ≤ a or finitely many between a and c. If b were not in U, take the last m of U and the first n of V; they are neighbours, a ≤ m, so finitely many lie between a and n: n in U, contradiction. Hence the types finite, ω, ω*, ω*+ω (for sums of such pieces also by enumeration, L68).
3. Add ∀x∃y Y(x,y): no finite model (L69), types ω and ω*+ω, countably infinite (r07; L70).
4. Add instead a last and a first thing: every finite domain (L71), only finite ones (L72). The struck condition would have added nothing (L73).

*Statements complete as read; the proof (2) is not on the page.* The last bracket is missing on the paper (L74).

## 12. Struck variant (p. 122 r11–r15)

Y maps the domain one-to-one onto itself and leads across every division: exactly the (n−1)! cycles on n things (L75, L76). The member he scribbled over would have excluded the domain of one thing (L77); the first reader calls it merely "not needed".
