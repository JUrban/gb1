# Pages 34–37: Hertz's syllogism, its normal forms, its place in positive logic, and abundant sentences

Conventions: Γ, U, W finite sets of elements; U → v a sentence. "R" marks my reconstruction; everything else is in the text.
Details step by step in pageNNN/argument.md.

## Defined
* *Abundant* (p. 37 r13–r16; transcribed "evident"): a sentence obtained from another sentence of the system by the unmittelbarer Schluss,
  "or, what says the same", by adding an element to the antecedent.
* By example: collecting into a complex succedent, U → x (x ∈ V) ⊢ U → V, and the chain inference U → V, V → w ⊢ U → w (p. 34 r22–r34).
* By description: two normal forms (p. 37 r01–r03). *First:* all majors axioms, minors trivial or derived [or axioms]. *Second:* all minors axioms.
  On p. 43 they are called the Aristotelian and the Goclenian proof.

## Claimed
1. Every syllogism can be replaced by syllogisms whose minors all have the antecedent of the conclusion (p. 33 end, p. 34).
2. With complexes as succedents the syllogism is collecting plus chain inference (p. 34).
3. The principle of every Hertz syllogism is an eigentliche Implikationsformel (p. 35).
4. Derived majors can be eliminated (p. 36).
5. There is an independent inabundant axiom system (p. 37 r17).
6. Abundant sentences are avoidable in proving inabundant ones (p. 37 r18–r19).
7. An axiom A derivable from an axiom B can be made harmless: replace A, B by A, A → B (p. 37 r20–r24).
Claims 1, 2 and 4 are shown by one example each, 3 by an example worked out in full, 5 and 6 are bare headings, 7 is a remark with a reason.

## Proofs

**1. Common antecedent** (p. 34 r01–r21). Given ab → r, bcd → s, rs → w.
 1. abcd → a, abcd → b, trivial (r07, r08); ab → r (r09); hence abcd → r (r11).
 2. abcd → b, → c, → d, trivial (r12–r14); bcd → s (r15); hence abcd → s (r17).
 3. abcd → r, abcd → s; rs → w (r18, r19); hence abcd → w (r21).
 R: for any syllogism with conclusion U → v do 1 and 2 for each minor, use U → z for accessory z, then the major.

**2. Chain inference** (r24–r34). abcd → a, abcd → b ⊢ abcd → ab; ab → r ⊢ abcd → r; likewise abcd → s; ⊢ abcd → rs; rs → w ⊢ abcd → w.

**3. Positive logic** (p. 35). Syllogism abef → t, bcd → s, ab → r, rstu → v ⊢ abcdefu → v (r05–r10).
 1. P1 = A→(B→(E→(F→T))), P2 = B→(C→(D→S)), P3 = A→(B→R), P4 = R→(S→(T→(U→V))); K = A→(B→(C→(D→(E→(F→(U→V)))))) (r11–r14).
 2. P5, …, P11 = A, B, C, D, E, F, U (r15–r16).
 3. By modus ponens alone: T from P1,P5,P6,P9,P10 (r19); S from P2,**P6,P7,P8** (r20; he wrote 7, 8, 9, a slip); R from P3,P5,P6 (r21);
    V from P4,R,S,T,P11 (r22).
 4. So P1→(…→(P11→V)) is an eigentliche Implikationsformel by the definition of p. 23 (r23), and it is the formula P1→(P2→(P3→(P4→K))) (r24).
 R: the argument is general; together with p. 23, Hertz's syllogism is derivable from the implication axioms I. The converse is not discussed.

**4. Eliminating derived majors** (p. 36). Given ab→r, bcd→s, cd→t and axioms rs→u, st→v, uv→w.
 * Original arrangement: rs→u, st→v; uv→w ⊢ rst→w; then ab→r, bcd→s, cd→t; rst→w ⊢ abcd→w (r03–r12).
 * Left column: ab→r, bcd→s; rs→u ⊢ abcd→u. bcd→s, cd→t; st→v ⊢ bcd→v. abcd→u, bcd→v; uv→w ⊢ abcd→w.
 * Right column: the same with antecedent abcd throughout, six inferences giving r, s, t, v, u, w in this order.
 R (general): if W → w is derivable and Γ → x has a normal proof for every x ∈ W, then Γ → w has one; induction on the derivation of
 W → w (p. 36 argument S8). It is a cut permutation: composition on the major side is moved to the minors, and with a fixed Γ the
 proof becomes a plain forward generation of elements from Γ.

**5. The other normal form** (p. 37 r03–r12). It is the original arrangement of p. 36: minors axioms, each conclusion the next major; advantage, "direct
 continuation". R (general): order the elements reached from Γ, start from the last axiom, replace the latest derived element by the antecedent of its axiom,
 and so on back into Γ; accessory elements are needed (p. 43 says so; pp. 43–44 carry out an example starting from a trivial major).

**6. Independent inabundant axiom system** (r17). R, finitely many elements: the non-trivial inabundant sentences of the closed system are axioms
 for it (shrink any antecedent to a minimal one); strike dependent ones one by one. This fails for infinitely many elements: that is the subject of pp. 38–40.

**7. Avoidability of abundant sentences** (r18–r19). R: induction on |Γ| and the stage at which w is reached from Γ (p. 37 argument S8): every derived sentence can be
 kept inabundant. Abundant *axioms* cannot be avoided: from a→b, ab→w the inabundant a→w is not derivable without ab→w.
 I do not know Hertz's wording of the theorem; this is what can be proved in the lecture's terms.

**8. Trivial independence** (r20–r24), read: "Es sei zB A aus B ableitbar; wir ersetzen A, B durch A, 'wenn A, so B'."
 1. {A, B} and {A, A→B} are equivalent. 2. R: if neither A follows from the other axioms nor B from them together with A, then both new axioms are
 independent. 3. R: if instead B were derivable from A, A→B would be derivable; so the direction "A aus B" is the right one.
 4. A → B is abundant because B is already in the system (B as sentence with empty antecedent). Hence the demand "inabundant" in claim 5.

## Depends on, used later
Pp. 23 (eigentliche Implikationsformel), 31–33 (all notions of Hertz). Used: p. 38 (unabhängig, inabundant, abundant axioms a_0…a_(k−1) → a_k, an iterated form of
the device in 8), p. 39 f. (London's example), p. 43 f. (both proof forms).

## Source
Hertz's papers of 1922/23 in terms and theorems. The link to positive implicational logic (p. 35) and the propositional remark (p. 37) go beyond Hertz's
own framework as far as I can tell; the latter sentence is a judgement from memory.

## Slips of the writer
P. 35 r20: P2, P7, P8, P9 for P2, P6, P7, P8. Cancelled by himself: a third letter in p. 34 r01; a conclusion in p. 36 r39; at the foot of p. 35 the formula without its conclusion K.

## Doubts about the transcription (new)
* p. 37 r21: "zB A aus B" for "speziell bei? A und B". The two signs are the "zB" of four other pages; "aus" as three times on p. 35. Argument: 8.3. Strong.
* p. 37 r03: "Anordnung" for "Anwendung" (flat middle). Strong. With it probably "diese liegt" (ending not written) and "Andere".
* p. 37 r12: formula abcd → w. omitted; "direkten". p. 37 r22: "so" for "si". p. 35 r04: "dar" for "das".
* Those on record (eigentliche, abundant, inabundant) fit the argument without remainder.

## Open
* p. 36 r39: the last letter of the cancelled formula (r, t or v); of no consequence.
* p. 35 r24.1: short form of "das heisst", to be written as the edition prefers.
* The exact statements behind 5, 6, 7: Hertz 1923 would settle them.
