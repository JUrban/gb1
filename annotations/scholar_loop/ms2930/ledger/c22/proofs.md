# Proofs of pages 89, 90, 92, 93, with their ledger lines

Notation modern: ∀, ∃, ¬. "Rec." marks what the page does not write. A bounded check is evidence; where a line is a proof this is said.

## 1. Formulas and sets (page 89)

*Statement.* φ, ψ are the sets of things for which Φ, Ψ are true.
1. ¬, &, ∨ correspond to complement, intersection, union (r00–r02): L01. Pointwise by the truth tables, hence general.
2. ∀x(Φx→Ψx) iff φ⊆ψ (r03–r04): L02. The implication fails exactly at a thing in φ and not in ψ.
3. Margin formula ∃x(Φx&Ψx) (r04.6+, not transcribed): φ and ψ meet, L03. The page asserts nothing of it; no step uses it.
4. ∀x(Φx~Ψx) iff φ=ψ (r05–r06): L04, from step 2 in both directions.
5. Two-place functions and sets of ordered pairs (r07): L05; example < (r08–r10): L06, on an initial segment.
6. ∀x∃yΦ(x,y) iff everything is a first element (r11–r13): L07.

Verdict: *complete as read.*

## 2. Valid and satisfiable (page 89, r14–r19; page 92, r20)

*Statement.* If F is valid, ¬F is not satisfiable; if F is satisfiable, ¬F is not valid.
1. Under each valuation exactly one of F, ¬F is true (rec.).
2. First half L09, second half L10; both converses, hence the duality of page 92, L33.

Verdict: *complete as read* with step 1 supplied. L08 (no general decision) is a remark.

## 3. Finite domains (page 90, r02–r03)

*Statement.* Validity depends on the domain (L11, example taken from page 93); on k things it is "k-zählig identisch" (L12).
1. Rec.: functions on {1,…,k} are the same as truth values for the letters with numerals; ∀ becomes a conjunction, ∃ a disjunction.

Verdict: *complete as read* with step 1 supplied.

## 4. From axioms to one formula (page 90, r05–r26; page 92, r15–r21)

1. Basic relations and equality axioms (page 90, r05–r10): L13–L17, each true when = is identity. In r08–r10 the antecedent is understood from r07; without it each would be false (L15–L17).
2. The list lacks x=y→(x=z→y=z). With = as a variable (r23), symmetry does not follow; with the sixth axiom it does (L18). An incompleteness of the example. The lecture account is confirmed here.
3. Drawing (r12–r13): agrees with the figure of Pappus (L19); the page does not name it.
4. 𝔖 derivable from 𝔄₁…𝔄ₖ iff 𝔄₁&…&𝔄ₖ→𝔖 derivable (r15–r17): L20, not decided by computation; the counterpart for truth values holds, L21.
5. The condition "no free variables" is needed (r18): L22.
6. Basic relations replaced by variables of the same number of places (r20–r23): L23.
7. Axioms with free variables may be replaced by their closures (page 92, r17): L30, same models. Hence the implication with the marked axioms (r18): L31; the mark is a tilde, and negation bars would destroy the statement.
8. Derivability replaced by validity (page 92, r19): L32. This is completeness, left open on page 90, r25–r26 (L24).
9. Dependence is validity of 𝔄→𝔖 (page 92, r20): L34. Independence is satisfiability of 𝔄&¬𝔖 (r21): L35. The page does not name the formula; 𝔄→𝔖 itself would be wrong.

Verdict: for dependence in the wider sense (validity) *complete as read*. For derivability, *gap at steps 4 and 8*: step 4 is stated without proof (the deduction theorem supplies it), and step 8 is the completeness of the rules, which the page itself leaves open.

## 5. Only all-signs (page 92, r01–r05; page 93, r02–r12)

*Statement.* ∀x∀y∀z𝔄(x,y,z), 𝔄 without quantifiers, is valid iff 𝔄(1,2,3) is a propositional identity.
1. Free variables may be bound first (page 92, r01–r02): L25.
2. If 𝔄(1,2,3) is an identity, substitute free variables for the numerals and bind them. Example: L37 (instance), L38 (identity), L39 (back to a, b and to the closed formula), L36 (valid).
3. If not, the refuting valuation is a set of functions on {1,2,3}. That every valuation occurs there, and not on fewer things: L26, for every 𝔄 over one one-place and one two-place variable.
4. Second example ∃xAx→∀xAx (page 93, r07–r08), not valid: L40. Transformations r08–r09 L41, r09–r10 L42; instance ¬A₁∨A₂ not an identity L43; refuted by Φ(1) true, Φ(2) false L44.

Verdict: *complete as read* for the examples. The criterion is not written out in words; steps 2 and 3 in general form are rec.

*Against the lecture account:* its table of decidable cases files page 93, r07–r18 under "only existence signs". r08 is 1-zählig identisch and yet not valid (L55); its prenex form has all-signs only. r07–r12 belong to this section, r13–r23 to the next; the mixed case begins on page 94.

## 6. Only existence signs (page 93, r13–r23)

*Statement.* ∃x∃y𝔄(x,y) is valid iff 𝔄(1,1) is a propositional identity.
1. Necessity (r14–r16): under constant functions 𝔄(x,y) has always the value of 𝔄(1,1), and every valuation of 𝔄(1,1) is such a set of functions: L45. "The same value" is essential: L46.
2. Sufficiency (r17–r18): ∀x𝔄(x,x) L48; hence ∃x𝔄(x,x), the domain not being empty, L49; all the more ∃x∃y𝔄(x,y) L50.
3. Whole criterion: L47, all 65536 matrices over one two-place variable on 1 to 3 things, and for the mixed signature by the diagonal choice.
4. Example (r19): L51; instance ¬A₁∨A₁ (rec.). Transformations r19–r20 L52, r20–r21 L53, r21–r23 L54.

Verdict: *complete as read*.
