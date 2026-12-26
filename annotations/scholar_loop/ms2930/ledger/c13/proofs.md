# Proofs of pages 51-54

`+(X)`: there is an X; `-(X)`: there is none; bars are written `~`. What is marked [supplied] is not on the page.

## 1. The syllogism with an existential premise (p. 51, r02-r06)

**Statement.** All M are P; some S is M; hence some S is P. In the second form: -(M & ~P), +(S & M), hence +(S & P).

1. "All M are P" is -(M & ~P): r02, L01.
2. Second premise +(S & M): r03, L02 (untyped in the transcription, required).
3. -(M & S & ~P): r05, from 1 by the third figure, L05.
4. +(S & M & P): [supplied], from 2 and 3 by the first figure, L06.
5. +(S & P): r04, from 4 by the fourth figure, L06; the inference as a whole L03, L04.

The struck row r06 is the case division M & S = (M & S & ~P) v (M & S & P), L07, which the first figure contains.

**Verdict:** *complete with the changes of L02, L03, L04, L08, L10, L11*; step 4 is not written out but is forced.

## 2. The four simplest inferences (p. 51, r07-r14)

1. -(A & B), +A, hence +(A & ~B): r08, r09, r11, L08.
2. -(A & B), -(A & ~B), hence -A: r08, r11, r13, L09.
3. -A, hence -(A & B): r10, r12, L10.
4. +(A & B), hence +A: r12, r14, L11.

He takes them as given. Each is valid in every domain, the empty one included (only the kinds of things that occur matter,
and all sets of kinds were run through). Figure 2 is not used in section 1; it gives the last step of *barbara*:
-(M & S & ~P) and -(~M & S & ~P), hence -(S & ~P) (computed by the way, not a claim of the page).

**Verdict:** *complete with the changes of L08-L11*.

## 3. The analogy with algebra (p. 51, r25-r27)

1. (x+y)(x-y) = x^2 - y^2: r26, L12, L13.
2. x := f(a), y := g(a) gives r27: L14, L15 (the argument letter, a or u, is indifferent: L16).

**Verdict:** *complete with the change of L12*.

## 4. Formula variables with arguments; substitution (p. 52; p. 53, r01-r03)

1. Values are functions of 0 arguments: r01, L17; the series of variables r02, L18; the predicate symbol r06, L19.
2. A v ~A is identical: r16, L20. A := A(a) gives r18, L21; A := A(a,b) gives r19, L22.
3. (A -> B) -> (~B -> ~A) is axiom V 1 of p. 22: p. 53 r01, L23, L26.
4. A := A(a), B := B(a) gives (A(a) -> B(a)) -> (~B(a) -> ~A(a)): r03, L24, L25, L27.

**Verdict:** page 52 *complete as read* (L18 is a matter of form); page 53 *complete with the changes of L23 and L24*.
As transcribed both formulas are refutable, and the second does not come from the first.

## 5. Identification of variables (p. 53, r06-r11)

From <(a,b) & <(b,c) -> <(a,c), by c := a: <(a,b) & <(b,a) -> <(a,a). L28; the general remark L29.
**Verdict:** *complete as read*.

## 6. The derived rules (p. 53, r16 to p. 54, r08)

The page names the rules and gives no derivations. The derivations below are [supplied]; `checks/hilbert.py` writes each from the axioms
of p. 22 by substitution and detachment alone and checks it line by line.

1. Implication: antecedent added (L30), interchanged (L31), doubled one dropped (L32), chain inference (L33).
2. Laws of calculation (L35) as rules of replacement (L36).
3. Importation, exportation: L37, from I, II.
4. Schemata for & and v: L38, from II 3), III 3); more than two members L39.
5. Double negation dropped: L40, from V 3). Negation of & and v: L41, by truth table only.
6. Contraposition, four forms: L42, from V and I.
7. Equivalence: L43, L45, from IV and I. The three replacements of r06-r08: L46, L47, L48, by truth table; the first is
   also derived (in L50).

**Verdict:** *complete as read* on these pages. They rest on I 4) and IV 3) of p. 22, and those are mistyped in
`whole.md` (L34, L44): with the typed I 4) detachment does not give the chain, and the typed IV 3) is refutable.

## 7. The remark on method (p. 54, r09-r20)

To each rule corresponds an identical formula (L49); from an identical formula P1 -> (P2 -> Q) the rule "from P1, P2 infer Q" is
got by detachment (L50). That formula variables and existence sentences are left out for the theory of betweenness agrees with p. 55
as far as it is read (L51). **Verdict:** *complete as read*.

Nothing in `lecture/lecture.md` on these pages is contradicted by the calculation.
