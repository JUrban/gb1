# Proofs of pages 115 to 118

∀X, ∃X for his (X), (EX); F, G for his Fraktur letters. "Derived" means: a proof checker (`checks/so.py`) accepted every
step, using only the propositional calculus, substitution, the rules for binding (P → F(A) gives P → ∀X F(X), A not in P;
dually for ∃) and ∀X F(X) → F(A), F(A) → ∃X F(X). Statements with F, G were derived for sample formulas (7 to 53 cases),
not for the letters themselves; the derivations have the same form each time.

## Page 115: the rules for bound formula variables

1. Binding by ∀X and by ∃X; dropping ∀X (r02–r03): L01, L02, L03.
2. ∀X or ∃X before both sides of → or ~ (r03–r04): L04 to L07.
3. ∀X(F & G) ~ ∀X F & ∀X G (r05–r06): L09. The line as written is not a formula: L08.
4. ∃X(F ∨ G) ~ ∃X F ∨ ∃X G (r07): L10.
5. ¬∀X F ~ ∃X ¬F, ¬∃X F ~ ∀X ¬F (r07): L11.
6. Normal form (r08): L12, on five samples, by finite domains only.
7. Exchange of neighbouring like signs (r08): L13. For unlike signs it is refuted.

The page states these rules and proves none. Verdict: *statements hold; line r06 fails on the paper* (slip; meant is step 3).

**Exchange of ∀X and ∀x** (r09–r16).
1. ∀X F(X), F(A), F(A(a)), ∀x F(A(x)), ∀X∀x F(X(x)) (r10–r12): L14. Example from A → A (r13): L15.
2. F(A(a)), ∀X F(X(a)), ∀x∀X F(X(x)) (r14–r15): L17; the starting formula in r14 lacks its bracket on the paper: L16.
3. Hence ∀X∀x F(X(x)) ~ ∀x∀X F(X(x)) (r15–r16): L18.

Verdict: *complete as read*, with the abbreviation L16. Steps 1 and 2 show that both formulas can be derived from the same
one; the equivalence itself needs in addition binding with the other formula as antecedent (done in L18, not on the page).

**The former lemma** (r17). *Not checkable*: no formula is named. In the form of Skolem's lemma,
∀x A(x) ~ ∀X[∀x(A(x) → X(x)) → ∀x X(x)], it is derived (L20).

## Page 116: identity

**Theorem.** a = b ~ ∀X(X(a) → X(b)).
1. a = b → ∀X(X(a) → X(b)), from the second axiom by binding A (r02–r03): L21.
2. ∀X(X(a) → X(b)) → (A(a) → A(b)) (r10): L22.
3. a = c for A(c): ∀X(X(a) → X(b)) → (a = a → a = b) (r12–r13): L23.
4. ∀X(X(a) → X(b)) → a = b, by a = a (r14): L24.
5. The equivalence (r15): L25.

Verdict: *complete as read*. The use of a = a in step 4 is not mentioned.

**Addition** (r05–r09): a = b → ∀X(X(a) ~ X(b)).
1. a = b → (¬A(b) → ¬A(a)) (r05–r06): L26.
2. ¬A(c) for A(c) gives a = b → (A(b) → A(a)) (r07): L27. The result is not written.
3. a = b → ∀X(X(b) → X(a)) (r08): L28.
4. The double arrow (r09): L29, with step 1 of the theorem.

Verdict: *complete as read*.

**Definition of identity** (r16–r17). Verdict: *gap: both derivations are missing on the page*; they exist and use no axiom.
* a = a: bind A in A(a) → A(a): L30.
* a = b & a = c → b = c: put ¬A(c) for A(c) in ∀X(X(a) → X(b)), which gives A(b) → A(a); with A(a) → A(c) one has
  A(b) → A(c); bind A: L31.

**Remark** (r18–r19). *Holds*: with A free, (A(a) → A(b)) → a = b is refuted in two things; with X bound it is a theorem: L32.

## Page 117: number

**Axioms.** Sq is one-one, ∀x∃y Sq(x,y), ∀x ¬Sq(x,0) (r05–r06): no model with up to three things (L34); the form without
a name follows from the one with 0 (L35). Induction (r09) holds exactly where everything is reached from 0 (L36).
The struck-out axiom, that everything but 0 has a predecessor, follows from induction (L44, formula from the first reader).

**Definition.** Z(a) ~ ∀X[X(0) & ∀x∀y(X(x) & Sq(x,y) → X(y)) → X(a)] (r12–r16). In every domain with up to three things it
singles out what is reached from 0 (L37). It is the definition of being a number, not of the number one (L38). The
converse needs the bound variable (r15): L39.

**Theorems** (r17–r19), stated without proof. H is ∀x∀y(A(x) & Sq(x,y) → A(y)).
1. Z(0): bind A in A(0) & H → A(0): L40.
2. Z(a) → (A(0) & H → A(a)), and H → (A(a) & Sq(a,b) → A(b)); so Z(a) & Sq(a,b) → (A(0) & H → A(b)); bind A: L43.
3. Bind b and a: ∀x∀y(Z(x) & Sq(x,y) → Z(y)): L41.

Verdict: *gap: proofs missing on the page*; they are supplied by the checker from the definition alone, without any axiom on
Sq. Line r19 needs the change of L42.

## Page 118: validity, satisfiability, deductive equality

1. Validity of ∀x(A(x) ∨ ¬A(x)) is ∀X∀x(X(x) ∨ ¬X(x)); satisfiability of ∀x A(x) is ∃X∀x X(x) (r02–r04): L48, L49.
2. The first is provable (r05): L50.
3. The second (r06–r11): ∀y A(y) → ∃X∀x X(x) is an instance (L51); A(c) ∨ ¬A(c) for A(c) (L52); the antecedent is
   derivable and is detached (L53).

Verdict: *complete with the changes of L45, L46, L47* (one closing bracket each). x or y in the last formula: L54, L55, a
bound variable only.

4. Provability takes the place of validity and satisfiability (r12–r14): L56, *not checkable*. It is not an equivalence:
   ∃x A(x) & ∃x ¬A(x) is satisfiable, but its closure under ∃X is false in one thing and so is not provable.
5. Deductive equality becomes equivalence of the closed formulas (r15–r18): L57 on one sample pair, L58 on the variable.
   Verdict: *gap: no proof on the page*. The general reason is the deduction theorem for premises without free variables.
6. Example (r19–r20): from A one gets A & B and back (L59); ∀X X ~ ∀X∀Y(X & Y) (L60). *Holds as read*.

## Against the lecture account

Nothing in `lecture/lecture.md` on these pages is contradicted. Against `first/`: its reason for b instead of e in page 118,
r17 (that the sign (y) would be left without a variable) does not hold; the calculation allows both letters (L58).
