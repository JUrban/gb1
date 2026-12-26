# Pages 115 to 118: the predicate calculus with bound formula variables, and what it is good for

**[T]** = the text says it; **[R]** = my reconstruction. ∀X, ∃X stand for his (X), (EX); free individual variables a, b, c, bound
x, y; free formula variables A, B, bound X, Y, Z; 𝔄, 𝔅 metavariables. Pages 115 and 116 were read by machine and checked here against
the ink; pages 117 and 118 are the expert's transcription.

## 1. What is presupposed
From p. 114: from 𝔄 → 𝔅(A), with A nowhere else, infer 𝔄 → ∀X𝔅(X) (**R1**); from 𝔄 → ∀X𝔅(X) infer 𝔄 → 𝔅(A) (**R2**); dually for ∃X.
R2 applied to the identical formula ∀X𝔄(X) → ∀X𝔄(X) gives **(1)** ∀X𝔄(X) → 𝔄(A), and dually **(2)** 𝔄(A) → ∃X𝔄(X).
(1) and (2) are schemata: since a formula variable may not be an argument of a formula variable, they cannot be written as single
formulas like ∀xA(x) → A(a). From p. 57: a = a; a = b → (A(a) → A(b)). For A(c) any formula may be put, and from p. 115 on formulas
with ∀X as well; the system is therefore impredicative second-order logic with full comprehension, comprehension being contained in
the substitution rule.

## 2. Page 115: the rules
**Claimed [T]:** all rules of the first-order calculus return: binding, dropping of ∀X, quantifying both sides of an implication or equivalence,
distribution of ∀X over & and of ∃X over ∨, negation, normal form, exchange of neighbouring like quantifiers.
No proof is given and none is needed: R1, R2 have the form of the first-order schemata.
Exchange holds for quantifiers of the same kind only; the text does not say so expressly.

**New [T]:** formula variables have arguments, so binding one kind of variable interacts with the other.
1. ∀X𝔄(X); 𝔄(A) by (1). (r10)
2. 𝔄(A(a)), substitution of A(a) for A. (r10-11)
3. ∀x𝔄(A(x)), binding a. (r11)
4. ∀X∀x𝔄(X(x)), binding A( ). (r12) Example: A → A yields ∀X∀x(X(x) → X(x)). (r13)
5. From 2, binding in the other order: ∀X𝔄(X(a)), ∀x∀X𝔄(X(x)). (r14-15)
6. Hence ∀X and ∀x may be exchanged. (r15-16, underlined)
   As a provable equivalence **[R]**: ∀X∀x𝔄(X(x)) → 𝔄(A(a)) by (1) and its first-order counterpart; the antecedent contains neither A nor a,
   so bind A, then a. The converse is the same with the order reversed.

**"Our previous lemma holds again" [T, r17]; which one is not said.** The lemma so named in the lecture is Skolem's (pp. 95, 98): 𝔄* := ∀x𝔄(x)
is deduktionsgleich with ∀x(𝔄(x) → A(x)) → ∀xA(x). If it is meant, the gain is **[R]** that it can now be stated as one theorem:
∀x𝔄(x) ~ ∀X[∀x(𝔄(x) → X(x)) → ∀xX(x)].
Proof. (→) ∀x(𝔄(x)→A(x)) → (∀x𝔄(x)→∀xA(x)), exchange antecedents, bind A. (←) (1) with 𝔄(c) for A(c); the antecedent
∀x(𝔄(x)→𝔄(x)) is derivable and falls away. A lemma on the missing p. 113 is not excluded.

## 3. Page 116: identity
**Theorem [T].** a = b ~ ∀X(X(a) → X(b)).
1. a = b → (A(a) → A(b)): axiom. (r05)
2. a = b → ∀X(X(a) → X(b)): R1. (r02-03)
3. ∀X(X(a) → X(b)) → (A(a) → A(b)): (1). (r10)
4. ∀X(X(a) → X(b)) → (a = a → a = b): a = c put for A(c). (r12-13)
5. ∀X(X(a) → X(b)) → a = b: a = a detached. (r14)
6. The equivalence from 2 and 5. (r15)

**Addition [T, in square brackets, r05-09].** One arrow is as strong as the double one.
7. a = b → (¬A(b) → ¬A(a)); put ¬A(c) for A(c): a = b → (A(b) → A(a)).
8. a = b → ∀X(X(b) → X(a)), and with 2: a = b → ∀X(X(a) ~ X(b)).
The corrections show the history: line r10 first had ~ in both places; he then saw that → suffices and added the bracket to prove it.

**Definition [T, r16-17].** Take 6 as definition of a = b. Then a = a and a = b & a = c → b = c are derivable. Proofs **[R]**:
* a = a: bind A in A(a) → A(a).
* The second axiom a = b → (A(a) → A(b)) is (1) itself.
* a = b & a = c → b = c, way (i): in the second axiom put for A(d) the formula d = c, i.e. ∀X(X(d) → X(c)), and import. This is the way of
  p. 57, but the predicate put in contains the quantifier over all predicates.
  Way (ii), without that: from the antecedent, by 7, A(b) → A(a), and A(a) → A(c); chain: A(b) → A(c); bind A.

**Remarks [T].** The essential thing is that the consequent A(a) → A(b), once A is bound, can serve as a premise (r18-19): with free A the formula
(A(a) → A(b)) → a = b would claim that a single predicate suffices, which is false in general. Then in key words: such definitions are
unsatisfactory in content; set-theoretic standpoint; totality of logical functions (r20). Interpretation **[R]**: "all X" ranges also over the
predicate "= a" that is being defined; the circle is harmless only if the totality of logical functions (p. 88) is taken as given.

## 4. Page 117: number after Dedekind
**Axioms [T]:** Sq is one-one; ∀x∃y Sq(x,y); ∀x¬Sq(x,0) (or, without a name, ∃y∀x¬Sq(x,y)); induction
**(Ind)** A(0) & ∀x∀y(A(x) & Sq(x,y) → A(y)) → A(a).
Struck out: ∀x(x ≠ 0 → ∃y Sq(y,x)). Why **[R]**: it follows from (Ind). Put for A(c): c = 0 ∨ ∃zSq(z,c); A(0) by 0 = 0, the step because
Sq(x,y) gives ∃zSq(z,y).

**Dedekind's turn [T]:** (Ind) is not made an axiom but used "zur Definition des Zahl-Seins" (r11; the transcription has "Zahl eins", see below):
if a is a number, (Ind) shall hold for all A; conversely, if it holds for all A, a shall be a number. As premise this needs the bound variable:
**(Z)** Z(a) ~ ∀X[X(0) & ∀x∀y(X(x) & Sq(x,y) → X(y)) → X(a)].
This is the pattern of p. 116: axiom with free A, binding, converse, definition.

Write H(A) for ∀x∀y(A(x) & Sq(x,y) → A(y)). **Claimed [T]** without proof: Z(0), and Z(a) & Sq(a,b) → Z(b). Proofs **[R]**:
1. A(0) & H(A) → A(0) is identical; bind A; by (Z): Z(0).
2. Z(a) → (A(0) & H(A) → A(a)): (Z) and (1).
3. H(A) → (A(a) & Sq(a,b) → A(b)): dropping ∀x∀y.
4. Z(a) & Sq(a,b) → (A(0) & H(A) → A(b)): from 2, 3 in the propositional calculus.
5. A does not occur in the antecedent: bind A, use (Z): Z(a) & Sq(a,b) → Z(b); bind a, b: r18.
No axiom on Sq is used.
What this gains **[R]**: induction is now provable for numbers, A(0) & H(A) → (Z(a) → A(a)) (from 2), also with the hypothesis Z(x) in the step
(put A(c) & Z(c) for A(c) and use 1, 5); p. 104 has this form. The axiom of infinity remains in the axioms on Sq.
Without the name 0, ∃y∀x¬Sq(x,y) leaves open several beginnings; the definition would have to be relative to a chosen one.

## 5. Page 118: validity, satisfiability, deductive equality
1. Validity of ∀x(A(x) ∨ ¬A(x)) is expressed by ∀X∀x(X(x) ∨ ¬X(x)); satisfiability of ∀xA(x) by ∃X∀yX(y). (r02-04) **[T]**
2. The first is provable: from A ∨ ¬A by substitution and two bindings. Steps **[R]**; the text: "ohne Weiteres klar".
3. The second **[T]**: ∀yA(y) → ∃X∀yX(y) is a case of (2); put A(c) ∨ ¬A(c) for A(c); the antecedent ∀y(A(y) ∨ ¬A(y)) is derivable; detach.
4. So the assertion of validity or satisfiability is replaced by provability of the formula with bound formula variables. (r12-14) **[T]**
   Limits **[R]**: provability implies validity in every non-empty domain. That a valid first-level formula is provable is not claimed; p. 120 states the
   question, sharpened to: is a first-level formula that is provable on the second level provable on the first? Satisfiability in some
   domain does not make ∃X𝔄(X) provable: the formulas of p. 120 are satisfiable in infinite domains only, and ∃X𝔄(X) then says that the
   domain is infinite. "Beweisbarkeit" must not be read as another word for the old notion.
5. Deduktionsgleichheit can be dispensed with (r15-18) **[T]**: instead of saying that 𝔄(A,B,a) and 𝔅(A,B,C,a,b) are derivable from each other, one asserts
   𝔄* ~ 𝔅*, with 𝔄* = ∀X∀Y∀x𝔄(X,Y,x), 𝔅* = ∀X∀Y∀Z∀x∀y𝔅(X,Y,Z,x,y).
   Proof **[R]**. If ⊢ 𝔄* ~ 𝔅*, then from 𝔄, by binding, 𝔄*, 𝔅*, and 𝔅 by dropping; likewise back. Conversely let 𝔅 be derivable from 𝔄. Then 𝔅* is
   derivable from 𝔄*. 𝔄* has no free variable, so substitutions leave it alone and it may be put as antecedent before every line of the derivation:
   added basic formulas get it by A → (B → A), the Schlußschema by I, the binding schemata after importation. The last line is 𝔄* → 𝔅*. Likewise 𝔅* → 𝔄*.
   On the first level the notion was necessary (pp. 71-72): A(a) and ∀xA(x) are deduktionsgleich, but A(a) → ∀xA(x) is not provable, because a free
   variable expresses generality for the whole formula only. Binding makes the scope explicit for formula variables too.
6. Example **[T]**: A and A & B are deduktionsgleich; ∀X X ~ ∀X∀Y(X & Y). Proof (p. 119): ∀X X → A & B by substitution of A & B for A in ∀X X → A; bind A, B.
   Conversely ∀X∀Y(X & Y) → A & B → A; bind A. Both sides are refutable; this is the fact of p. 72 that all non-identical formulas of the propositional
   calculus form one class.

## 6. Dependence
Used: p. 114 (R1, R2), p. 57 (equality), pp. 66-79 (derived rules), pp. 71-72 (Überführbarkeit, Deduktionsgleichheit), pp. 88-90 (validity, satisfiability),
perhaps p. 95 (lemma). Used later: p. 119 (more deductive equalities), p. 120 (completeness as conservativity, infinity), p. 121 (functions defined by
recursion through ∃Y), p. 123 (X(a) → X(b) as relation between things), p. 125 (Dedekind's chain: the same formula with a for 0 and any relation for Sq).

## 7. Source and departures
The matter is that of Hilbert-Ackermann 1928, ch. IV (bound predicate variables, identity, number, formulation of the decision problem) and, for p. 117,
of Dedekind 1888: Z(a) says that a belongs to the chain of 0. The definition of identity is Leibniz's, in Russell's one-directional form. Bernays goes his
own way in taking rules where the notation forbids axioms, and in making the disappearance of "Deduktionsgleichheit" the first profit of the new variables.
(From general knowledge; no source text was in the folder.)

## 8. Slips of the writer
* p. 115 r06: right side (X)(𝔄(X) & X 𝔅(X)) for (X)𝔄(X) & (X)𝔅(X).
* p. 115 r14: 𝔄 A(a) for 𝔄(A(a)).
* p. 116 r16-17: the verb is missing: "dann [sind] die Formeln … ableitbar".

## 9. Readings
* Machine row changed: p. 115 r17.7 "voriger" for "früherer" (ink like "voriges" on p. 120).
* Doubts about the transcription: p. 117 r11.4 "Seins" for "eins" (changes the sense: being a number, not the number one); p. 117 r19 one bracket too many;
  p. 118 r02, r03, r10 closing bracket missing; r04, r08 (EX)(y)X(y) for (EX)(x)X(x); r10.2 "Diese" for "Die"; r17 last letter b for e.

## 10. Open
* Which Hilfssatz p. 115 r17 means: p. 113 would settle it, or students' notes of the lecture.
* The exact charge of p. 116 r20 against definitions like that of identity: only key words are there; the circle reading is mine.
* p. 117 r08 "Nur noch" or "Nun noch": the ink leans to "Nur"; nothing depends on it.
