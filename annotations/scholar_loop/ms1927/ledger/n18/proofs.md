# Proofs of pages 91-94, each step with its rows and ledger lines

Letters: F, B for his German A, B where a Latin A stands beside them; z numerals; "up to n" = no countermodel in domains of 1 to n things.

## 1. Removal of all and there-is (page 91 r11 - page 92 r25)

**Statement.** A proof of a numerical formula which uses the axioms (x)Ax -> Ab, Ab -> (Ex)Ax and the two quantifier rules (later also induction) can be changed into a figure of numerical formulas whose starting formulas are all right.

0. Struck first attempt (91 r01-r09): the transition by one curried identity. L01, L02, L03, L04, L10. Correct, replaced by step 6.
1. Tree, starting from the end formula (91 r11-r12). L48, not checkable.
2. Obstacles: the two quantifier rules (r13-r17). L03, L04. Below the lowest ones the free variables go (r18-r19). L49, not checkable.
3. Axiom instances (a)Ka -> Kb, Kb -> (Ea)Ka in this end piece, functionals b1..bk (r20-r24). L05, L06, L07.
4. All := conjunction, there-is := disjunction over b1..bk (r25). Axiom instances become instances of propositional identities (r26-r27). L08, L09. Detachment is kept: L10.
5. Reduction of b1..bk to z1..zk (91 r27, 92 r04-r05). L19 (with the formula read in the ink), L50.
6. The premise F -> Ba is replaced by F -> Bz1, .., F -> Bzk; k-1 uses of (A->B)->((A->C)->(A->B&C)) give F -> Bz1&..&Bzk (92 r01-r12). L12, L13, L14. Dually for there-is (r14-r15): L16.
7. Go back from F -> Bz1, .., F -> Bzk (r13; the last index is written n, k is meant). L15.
8. The unreduced thread length drops by at least 1 each time (r16-r17), also with induction (r19-r25). L17, L18, L51.

**Verdict: gap at step 7-8 (L11).** Steps 3-6 are complete for one end piece. The list b1..bk is taken from the end piece only (underlined on 91 r23-r24), yet above the obstacle the same quantifiers are already expanded. Example, a proof of 0=0:

    (x)(x=0) -> a'=0            axiom, a free
    (x)(x=0) -> (a)(a'=0)       rule: obstacle
    (a)(a'=0) -> 0'=0           axiom; the only functional of the end piece is 0
    not (x)(x=0)                from the last two and 0' not 0
    0=0                         by the identity 0=0 -> (not (x)(x=0) -> 0=0)

With the list {0} the premise of the obstacle becomes 0=0 -> 0'=0: a wrong starting formula, although the thread length has dropped. A common list {0..n} never makes this axiom formula a propositional identity (S06, tried to n=12): it produces the functional n+1. In this example a longer list happens to make the formula true (S01), and a list for each quantifier repairs it (S02); neither is on the page. The first reader and `lecture/lecture.md` name this gap; the calculation confirms it with an instance.

## 2. The restricted eps (page 93)

**Rule** (r02-r06): from Sol A, i.e. (Ea)Aa and Ab & Ac -> b=c, introduce eps_a Aa with the starting formula A(eps_a Aa). L20. Order of introduction (r07-r08): L52, a rule.
**Nested term** (r09-r16): Sol_b B(a,b) and Sol_a A(a, eps_b B(a,b)) are enough; Sol_a A(a,c) for all c is not needed. L21.
**Example** (r17-r19): eps_b B(a,b) = least divisor of a other than 1 (L22); least common divisor of a and c other than 1: not allowed for all a, c (L23), but allowed for c = eps_b B(a,b), whose value is then c itself (L24).

**Verdict: complete as read for a other than 1.** At a=1 the first eps already fails (L22). The bound letter a is also used for the number divided (L25); with x for the bound place the example is right. The first reader says both; the calculation agrees and shows that a=1 is the only exception up to 120.

## 3. Removal of eps(A) without free variables (93 r21 - 94 r26)

Every formula B(eps) of the proof is replaced by [B] := (Ea)(Aa & Ba), a new.

**3a. Starting formulas.** Claim: Sol A proves [B] (94 r01-r05). L26.
1. B is A: (Ea)(Aa & Aa) from (Ea)Aa (r06). L27.
2. Otherwise Ba is an axiom instance as well (r07). L28.
3. Ba; Ba -> (Aa -> Aa & Ba); hence Aa -> Aa & Ba (r08-r11). L29, L30.
4. (Ea)Aa -> [B] by page 78 (r12-r13). L31, L47.
5. Sol A -> [B] (r14). L32.

**Verdict: complete as read.**

**3b. Detachment.** From [S] and [S -> T] to [T] (r15-r17). L33, L34.
1. Sol A gives Ab & Ac -> (Pb -> Pc), P not in A (r18-r19); uniqueness is indispensable. L35, L36, L44.
2. Ab & Pb -> (Ac -> Pc) (r21). L37.
3. (Eb)(Ab & Pb) -> (Ac -> Pc) (r22). L38.
4. .. -> (Ac & Qc -> Pc & Qc) (r23). L39, L41.
5. .. -> (Ac & Qc -> Ac & Pc & Qc) (r24). L40, L41.
6. P := S, Q := S -> T; the left side is [S] with b for a (r26). L42, L46. Detachment gives Ac & (Sc->Tc) -> Ac & Sc & (Sc->Tc), the first line of page 95.
7. Page 95: hence Ac & Tc, quantify, detach [S -> T]: [T]. L43.

**Verdict: complete as read** (step 7 stands on page 95).

**3c. End.** A formula T without eps follows from (Ea)(Aa & T). L45. Induction and quantifier rules: page 95; parameters: page 96; not checked here.
