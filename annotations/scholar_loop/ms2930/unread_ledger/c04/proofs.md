# Proofs on pages 13 to 16

There is no `lecture/` or `first/` in this folder; nothing could be compared with them.

## 1. Contraposition (p. 13, r02–r15)

*S -> T, not-T; therefore not-S.*

1. Example: finitely many primes imply convergence of the sum of reciprocals; the sum diverges; so there are infinitely many primes (r02–r07; L01, L02: finite evidence for the premises).
2. In symbols (r08–r11; L03).
3. (A -> B) & ~B -> ~A is identical (r12, r13; L04).
4. With ~A v B for A -> B (r14; L05, L06), then ~A & ~B -> ~A (r15; L07, L08).

Verdict: *complete with the change of L05* (an opening bracket, plain in the ink).

## 2. Disjunctive inference (p. 13 r16 – p. 14 r09)

*S1 -> T, S2 -> T, S3 -> T, S1 v S2 v S3; therefore T.*

1. Example of the altitudes, three cases (r16–r18; L09), the disjunction (r19; L10), the conclusion (r20) and the symbols (r21–r24; L11).
2. The formula (p. 14 r02–r03; L12).
3. Implications resolved (r04; L13), drawn together (r05; L14, L15), distributed (r06–r07; L16), the contradictory member dropped (r08; L17, L18).

Verdict: *complete with the change of L10* (the obtuse case is in the ink of the disjunction, not in the transcription).

## 3. Importation and exportation (p. 14, r10–r17)

1. A -> (B -> C) and A & B -> C are the same (r11; L19), namely ~A v ~B v C (r12; L20).
2. Applied to both inferences (r13–r16; L21–L23).
3. The equivalences are identical too (r17; L24).

Verdict: *complete with the change of L19* (the two formulas of r11 are in the ink, not in the transcription).

## 4. Coefficients of the normal form (p. 15, r01–r11)

*Every truth function phi(A,B,C) is the conjunction of its full clauses, each joined by "or" to the value of phi at the row where the clause is false.*

1. The form (r01–r03; L25, L26).
2. The coefficients (r04–r06; L27); only those with value f remain (r05–r07; L29).
3. Development by one variable (r08–r10; L30, L31).
4. The dual (r11; L32).

Verdict: *complete with the change of L25*. The last coefficient is called zeta although there are eight (L28); nothing depends on it.

## 5. The inference carried out formally (p. 15, r13–r18)

Identical formula (r15; L33), substitution (r16; L34), detachment with S -> T (r17; L35), detachment with ~T (r18; L36).

Verdict: *complete as read*.

## 6. Axiom systems (p. 16)

The page states the systems and proves nothing; the derivations below were made for this ledger (`checks/derive.py`, substitution and detachment only).

1. Frege's six formulas (r05–r09; L37–L41). The third follows from the first two (r10; L42), so it is dispensable, not necessary. The last three can be replaced by (~B -> ~A) -> (A -> B) (r10–r11; L43–L46), and conversely this follows from them.
2. Lukasiewicz (r12–r14; L47–L50): the first two formulas of Frege and that of r11 are derivable (L51).
3. Nicod (r17; L52): identical; that it suffices was not derived (L53).
4. Whitehead and Russell (r18–r21; L54–L57): four formulas, association absent; they suffice (L58).
5. The one formula of r19 and r22: identical (L59); it yields A -> (B -> A) and its inner formula F, and from these the system of r05, r06, r11 (L60), by the course of pages 19 and 20.

Verdict: statements *complete with the changes of L37, L39, L41, L42, L46, L48*; that r05, r06, r11 yield every identical formula is the known completeness theorem and is not proved here (L61).
