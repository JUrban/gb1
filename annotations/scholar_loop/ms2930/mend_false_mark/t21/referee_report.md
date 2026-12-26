# Referee report on item 13 (R277–R279)

**Verdict: stands.** No false step found; no step that needs a premise the proof does not have.

## The statement

I looked at the photographs. 120 r10–r12 and 124 r10 give D1 (irreflexive, transitive, everything has a successor). 124 r12–r13 gives D2. 120 r14–r15 and 124 r17 both show W, with three members Y(x,u), Y(y,u), Y(v,x) and the conclusion Y(v,y), not the transitivity clause of the running text. The proof uses exactly these formulas. The pages only assert that W can be put for Umkeind and that the footnote's passage goes from the second definition to the first. Sections 1 and 2 prove what these need. The rest answers the item and is not ascribed to the page.

## Doubtful places

* **Section 2, step 3, "as on p. 125".** The page's chain contains its starting thing; the K here does not. With the page's chain step 5 would be false. K is defined explicitly, so nothing breaks.
* **Step 5, second case.** From K(x,w) and w≡x it concludes K(x,x). That K does not change when its second argument is replaced by an ≡ thing is not said in the text (it is K5 in `derivation.py`). It follows from the steps cited: let K(x,u), u≡v. By 3 some w has J(w,u) and w≡x or K(x,w); by 2 J(w,v); so J(x,v), hence K(x,v), or K(x,w) and J(w,v), hence K(x,v). J04 and J05 test this from the facts of steps 2 and 3 alone. No gap.
* **Step 6, sections 3 and 4.** Correct as written.
* **Section 3, induction step.** In the case Y(m,a) the new element a is taken because Y(a,z) would give Y(m,z). The choice of m excludes this only for z in the old S. The case z=a, which belongs to the enlarged set, is left out and has to be supplied.
* **Section 5, first model.** F must be non-empty to have a last thing. If F is empty, a thing outside F has no possible successor, already a contradiction. a and b differ by irreflexivity.
* **Second model.** Disjointness: if u is in L_i and L_j, i<j, its J-predecessors in the two are ≡ by 2, and every L_n is closed under ≡ by 2; going down reaches E, whose members have no J-predecessor. Every L_n is fixed by the permutations that fix the support F of Y. There are |F| points and |F|+1 stretches, so at most 2|F|+1 disjoint non-empty sets: correct.
* **Third model.** The reason for "each other pair onto itself" is left to the reader: if f(a) lay in another pair outside F, exchanging that pair alone would move f(a) and not a; f(a) in F is excluded because f maps F onto F. Correct.
* **Jech–Sochor.** Applicable: all four conditions speak only of the domain and relations on it.

## The first reader's programs

All 14 checks pass (17 s). K02 is a real derivation: each of the 27 steps is shown from named earlier ones. The generalisations and the introduction rule for K and N are entered by hand; I read each: right. K12 and K13 are complete for the numbers of fixed atoms they name, and K14 is one finite case, as the answer says ("finite parts").

Three checks test less than claimed:

* **K08** claims that transitivity fails for y=x+1 and y=2x; only x+1 is tested.
* **K10** says "the constructed order", but tests a rule typed in by hand, never compared with the construction.
* **K11** does the same for the bare chain order and the corrected order.

All three claims are true (J12–J14).

## My own programs

14 checks, all pass, sharing no code with the first reader.

* The statement on all 66,066 relations on 1–4 things: J01.
* Twelve claims of section 2 on all 1,374 relations with W on 1–4 things and on 1,500 random larger ones: J02, J03.
* Step 5 from its citations alone, with a control that fails when a premise is dropped: J04–J06.
* The induction step of section 3 and the joining of section 4: J07, J08.
* The three permutation models with few fixed atoms: J09–J11. J11 lets three pairs go into four, so that a shift would be possible.
* The constructed orders compared with the typed rules on the numbers below 40: J12, J13; the two counterexamples: J14.

The general parts of sections 4 and 5 rest on the hand argument, which I checked by hand.
