# Digest of the unit ledgers (made by a script)

## c01 (page001, page002, page003, page004)

claims listed 21, PASS 16, FAIL 1, not checkable 4, repairs shown in the ink 1 (r14.2 on page 4; r14.3 goes with it, ink unclear)

**FAIL**

* L18 4 r14.2–r15.9 [count] further reasons (plural) are listed under 3) || claim: number of reasons given after the colon, 1, is at least 2 || repair: r14.2: Weitere → Weiterer; r14.3: Gründe: → Grund: || holds with a change || a count of prose, weaker than a formula: a heading in the plural with one entry is possible in notes. Ink: r14.2 ends in the thick downstroke of 'unter' and 'dieser', not in the wave of 'weiteren'; the noun does not show its number

**not checkable**

* L01 1 r12–r14 [other] logical inference is to be turned into an application of rules of calculation || claim: none: a programme, no particular rule is named || repair: - || not checkable || the propositional part of it is made good on pp. 5–15, outside these pages
* L04 2 r11–r14 [other] shortening is to be expected only in involved cases; ordinary cases are surveyed at once || claim: none: a statement about frequency and habit || repair: - || not checkable || the conclusion (nothing gained in ordinary cases) is not written on the page
* L12 3 r13–r14 [other] the achievements of the calculus so developed were meagre || claim: none: a judgement || repair: - || not checkable || -
* L21 4 r16–r18 [other] what he will do about the philosophical points of view || claim: none: a declaration of intent || repair: - || not checkable || the word readings there (first: r17.3, r17.4, r18.1, r18.4) are untouched by any calculation

**proofs.md on the lecture account**

Against `lecture/lecture.md`, parts A and B: nothing on these pages contradicts it.

## c02 (page005, page006, page007, page008)

claims listed 65, PASS 56, FAIL 4, not checkable 5, repairs shown in the ink 4

**FAIL**

* L11 6 r12 [equivalence] The formula on the left is the same truth function as (A∨C)&(B∨C). || claim: (A & B) | C) <-> (A | C) & (B | C) || repair: r12.1: $(A\,\&\,B)\lor C)$ → $(A\,\&\,B)\lor C$ || holds with a change || ill formed as read: a closing bracket too many; dropping it and adding an outer opening one give the same truth function, the ink has neither extra bracket
* L15 6 r15 [equivalence] (A∨B)&C is the same truth function as the formula on the right. || claim: (A | B) & C <-> ( & B) | (A & C) || repair: r15.5: $(\,\&\,B) \lor (A \,\&\,C)$ → $(A\,\&\,C) \lor (B \,\&\,C)$ || holds with a change || ill formed as read; the smallest repair by calculation (C in the gap) is not what the ink has; the ink has another filling that also passes
* L30 7 r07 [equivalence] What is left is the formula of r07. || claim: (A&B&C)|(B&C&D) <-> token r07.4 || repair: r07.4: $B\,\&\,C\,\&\,A ﬂor D)$ → $B\,\&\,C\,\&\,(A \lor D)$ || holds with a change || damaged token: opening bracket and the sign ∨ lost; the bracketing (B&C&A)∨D fails
* L53 8 r19.1–r19.2 [count] The conjunctions listed belong to the 'first field'. || claim: number of fields covered by the list = 1 || repair: r19.1: erstes → 8; r19.2: feld → felder || holds with a change || read as a remark on the list just before it

**not checkable**

* L61 5 r04.5–r04.8 [count] Judgements are of two forms. || claim: - || repair: - || not checkable || informal; the first reader leaves the words open
* L62 6 r19.2–r19.3 [reading] The two laws are called distributive. || claim: - || repair: - || not checkable || first: doubt on a word; no formula depends on it; L21 fits it, L15 and L11 are the two laws
* L63 7 r12.4–r12.5 [reading] Step 3 applies the laws of calculation of page 6. || claim: - || repair: - || not checkable || first: doubt on a word; L34 shows that the distributive laws of page 6 do what step 3 needs
* L64 8 r25.4 [reading] The laws of r25 are the distributive ones. || claim: - || repair: - || not checkable || first, already on record; the calculation (L59) does not choose between this pair and r23/r24; only the shape of the word does
* L65 8 r13.9 [other] The function named in r13 is the one to be represented. || claim: - || repair: - || not checkable || a word; the selection rule (L49) needs the given function there, first reader's 'slip' is right in sense

**proofs.md on the lecture account**

## The lecture account
`lecture/lecture.md`, section B, agrees with the calculation: the proof of section 5 is complete, including the empty disjunction. Its "apply the distributive laws" for step 3 is more than the transcribed row says, but right in substance (L34).

## c03 (page009, page010, page011, page012)

claims listed 44, PASS 37, FAIL 5, not checkable 2, repairs shown in the ink 6 (5 for the FAILs, 1 missing formula)

**FAIL**

* L01 009 r01–r02 [other] There is a method for finding out whether an expression has the value true. || claim: the value of an expression without an assignment is defined; with 'immer': a conjunctive form is a tautology iff every member has a letter plain and negated || repair: r02.4+: (nothing) → immer || holds with a change || first (a word, not a formula): the truth value depends on the assignment, so only 'immer wahr' can be tested; the test itself is not written on the page
* L20 010 r12.6–r13.3 [reading] r13 is got from r12 by distribution. || claim: distribute(r12.6) = members of r13 || repair: r12.6: $(\overline{A}\lor B) \,\&\, (C\lor\overline{C})$ (opening bracket supplied) → $\overline{A}\lor B \lor (C \,\&\, \overline{C})$ || holds with a change || asked (both readers alike) and first: of the four choices of the two signs only this one is equivalent and distributes to r13; the text itself lacks the opening bracket
* L24 010 r17 [reading] The three complementary members form the negation. || claim: r17.2 is a formula, equals the full members other than ~A v B, and equals ~(A -> B) || repair: r17.2: $A\underbrace{\lor B)\,\&\, …}$ → $\underbrace{(A\lor B)\,\&\,(A \lor \overline{B})\,\&\,(\overline{A} \lor \overline{B})}$ || holds with a change || first: only the opening bracket is missing in the text; where the brace begins makes no difference to the calculation
* L34 011 r14.1 [reading] The relations given here are the ones used on p. 12. || claim: letters of r14.1 = letters of the relations on p. 12, and the dots stand for omitted letters || repair: r14.1, last line: $\frC$ → $\frK$ || holds with a change || first: a comparison of lists, not a logical calculation; with C no letter is left for the dots and K is used on p. 12 without being given; the ink has the letter of p. 12; the machine rows r15, r16 repeat lines 2 and 4 of this display, r16 with K
* L40 012 r13.3 [reading] In the combination the second sentence has the value false as well. || claim: every relation compatible with S1 false is compatible with S1 and S2 false || repair: r13.3: falsch → (nothing) || holds with a change || first: nothing prescribes the second value; the one word 'falsch' belongs to the line of S1 and hangs below the rule

**not checkable**

* L36 011 r11 [other] The truth of the implication needs no real hypothetical dependence. || claim: - || repair: - || not checkable || informal notion
* L44 012 r15.5, r21.1, r21.9 [reading] Words the first reader left open or doubted beside the formulas. || claim: - || repair: - || not checkable || first: words only; no claim is sensitive to them

**proofs.md on the lecture account**

## Against the lecture account
Nothing computed contradicts `lecture/lecture.md`, section B. It leaves the letter of p. 11 r08-r11 open; the calculation cannot decide it.

## c04 (page013, page014, page015, page016)

claims listed 56, PASS 47, FAIL 5, not checkable 4, repairs shown in the ink 9 (tokens entered in changes.tsv; one more, page 16 r10.1, was already on record)

**FAIL**

* L05 page013 r14.1 [equivalence] The same formula with the implication written out, as typed. || claim: from_tex of the typed row, then taut || repair: r14.1: opening bracket before the first letter || holds with a change || as typed there is a closing bracket without an opening one: not well formed; see L06
* L09 page013 r19.7+ [count] Every triangle is either acute or right-angled (as typed). || claim: all non-degenerate triangles of the 5x5 grid with a corner at 0, sorted by a^2+b^2-c^2 || repair: r19.7+: add stumpfwinklig oder || holds with a change || 284 obtuse grid triangles fall under neither case; see L10
* L27 page015 r03.1, r06.6 [count] The coefficients of the eight members are lettered alpha, beta, gamma to zeta. || claim: position of the last letter in the Greek alphabet = 8 || repair: r03.1, r06.6: zeta → theta || fails on the paper || loose naming, harmless: zeta is the 6th letter, 8 are needed. The ink has a hooked zeta at both places, no closed loop with a cross stroke; nothing to change
* L37 page016 r10.1 [other] The third formula is necessary (as transcribed), that is, not derivable from the others. || claim: search refuted by a proof: formula 3 from 1 and 2 by substitution and detachment || repair: r10.1: Notwendigkeit → Entbehrlichkeit || holds with a change || a formal proof exists (L38). The doubt is already on record on this page and is not entered again
* L45 page016 r13.1 [axiom] Second formula of Lukasiewicz, as typed. || claim: from_tex of the typed row, then taut || repair: r13.1: opening bracket after the first arrow || holds with a change || one closing bracket too many: not well formed; see L46

**not checkable**

* L53 page013 r03.9, r05.4, r10.5 [reading] The sum of the Rezidualen of whole numbers converges (as transcribed). || claim: - || repair: see L01 || not checkable || first: the word names no known quantity
* L54 page016 r10.8 [reading] The three lauter are replaceable (as transcribed). || claim: - || repair: see L39 || not checkable || first: the word does not say which three
* L55 page013 r24.1 [reading] One colon, not two, after the abbreviation. || claim: - || repair: r24.1: two colons → one || not checkable || first: punctuation, no claim depends on it
* L56 page016 r01–r02 [other] All identical formulas are to be derived from a few. || claim: - || repair: - || not checkable || a problem, not an assertion; its solution is on pp. 20-24

**ledger lines that name the lecture account**

* L11 page013 r16–r20 [step] From the three implications and the disjunction the common consequent follows. || claim: follows([S1->T, S2->T, S3->T, S1|S2|S3], T) || repair: - || holds as read || with the two-case premise as typed the inference is ALSO valid (r17 idle). What fails is the premise r19 (L09), not the inference: against lecture.md, section Examples

**proofs.md on the lecture account**

**Verdict:** complete with the change of L09. The inference is valid even with the transcribed two-case premise (L11): what fails then is the truth of that premise, and r17 stands idle. `lecture/lecture.md` (Examples) says the inference by cases fails; the calculation contradicts this.

## c05 (page017, page018, page019, page020)

claims listed 61, PASS 51, FAIL 7, not checkable 3, repairs shown in the ink 5

**FAIL**

* L03 page017 r14.4–r14.6 [equivalence] The lower premise with the strokes as transcribed (two equal strokes) means A -> B & C. || claim: equiv(~(A & B & C), A -> B & C); no grouping is visible in the transcription || repair: r14.4: $A \ \vert \ B \ \vert \ C$ → $A \,\Big\vert\, B \,\vert\, C$ || holds with a change || first: larger first stroke. Of the three ways to take the strokes only the one with the first stroke principal gives his meaning | computed: three equal strokes as 'not all three': False; grouped to the left (A|B)|C: False; grouped to the right A|(B|C): True
* L05 page017 r15.3–r15.7 [step] Read as transcribed: A and B and C are eliminated, i.e. none of the three letters is in the conclusion. || claim: conclusion C contains none of {A, B, C} || repair: r15.6: C → moves to row 14 as conclusion of the scheme || holds with a change || first: C belongs under the rule of the scheme. 'at once': two detachments of the ordinary scheme become one step | computed: the conclusion is C itself; only A and B disappear
* L07 page017 r17.6–r18.6 [reading] Condition as transcribed: the variable U is not AMONG the two expressions (it could still occur inside them); then the theorem of page 18 holds. || claim: for all gA, gB different from gU: F, K |- gA, gB || repair: r17.6: darunter → darin || holds with a change || first: Darin. Already in the list of doubts on record, so not repeated in changes.tsv. New: a true countermodel, not only a step that breaks. The outline agrees with the cutting of darin and not with that of dabei | computed: gA := gU -> p (contains gU, is not gU), gB := p -> p: the formula F is identical, gA is not, so gA cannot be derived
* L17 page018 r16.6–r17 [step] gA -> gB put for U in an unread formula gives r17. || claim: subst(?, U := gA -> gB) = 18 r17.1; search over the formulas at hand || repair: r16.10: ¤ → $\mathfrak{F}$ || holds with a change || first: German F. The search excludes every other formula of the page | computed: no formula stands in r16.10; of 10 formulas at hand only ['F'] gives r17 with gU := gA -> gB
* L22 page019 r05–r06 [other] Condition: C, D, U, V do not occur in F; taken literally with the F of page 17, whose variable is written U too. || claim: G with gF := [gA -> (gB -> gU)] -> gU and the same gU: derivation and taut(G) || repair: r05.5 and all U of page 19: U → another variable || fails on the paper || slip of notation, not of argument: the ink has the same letter on both pages; he means a new variable, and the condition of r05 says so. New: with one letter the theorem is false, not only the proof | computed: step 19r14 no longer fits; G is identical for arbitrary gA, gB (True), hence yields only identical formulas and cannot yield, say, gA := p
* L31 page019 r12–r14 [step] CC for V and F for U in an unread formula gives r14. || claim: subst(?, V:=CC, U:=gF) = 19 r14.1 written out || repair: r12.3: ¤ → $\mathfrak{G}$ || holds with a change || first: German G in the insertion above row 13, before the word durch | computed: no formula stands in r12.3; of F, K, G, r09, r11 only ['G'] gives r14 with V := CC, U := gF
* L50 page020 r13.4–r13.6 (struck out) [reading] Replacement of A ~ B by A. || claim: equiv(20 r13.4, 20 r13.6) || repair: r13.6: A → a longer expression || fails on the paper || first: kept as a line that breaks off. The ink has only the one letter and the line is struck out: an unfinished trial, not an error | computed: no equivalence; counter-assignment {'A': True, 'B': False}

**not checkable**

* L02 page017 r06 [other] Question which formulas suffice as starting formulas. || claim: - || repair: - || not checkable || a question; answered in part by page 20, see the line for page 20 r08
* L27 page019 r07 [reading] Struck-out start of a formula with A -> (B -> A). || claim: - || repair: - || not checkable || first: one struck-out piece instead of six tokens; an unfinished formula, no claim depends on it
* L32 page019 r13.3 [reading] A second G on the line of r13. || claim: - || repair: - || not checkable || first: to be deleted, the only G is the one of the insertion. The photograph has no G on the line itself; the calculation needs one G only

**ledger lines that name the lecture account**

* L61 page020 r05–r07 [other] (not said) The page claims one direction only, G yields the given formulas; the given formulas need not yield G, even if A -> (B -> A) is among them. || claim: three-valued table in which A -> (B -> A) holds and detachment is safe, but F and G with gA = gB = A -> (B -> A) fail || repair: - || holds as read || against lecture.md, which says that any finite system containing A -> (B -> A) can be replaced by one axiom: it can if the system is strong enough to derive G (every complete one is), not in general | computed: table (rows of ->, value 0 distinguished) (0, 1, 1) (0, 0, 1) (0, 0, 0): A -> (B -> A) always 0, detachment keeps 0, F and G built from it do not

**proofs.md on the lecture account**

**One direction only (L61).** The page claims that 𝔊 *yields* the given formulas. The converse needs more than K: from K alone the 𝔉 and 𝔊 built with 𝔄 = 𝔅 = K are not derivable (three-valued table). The sentence in `lecture/lecture.md` that any finite system containing K can be replaced by one axiom is therefore too strong as an equivalence of systems. It is right for a system in which 𝔊 is derivable, in particular for every complete one.

## c06 (page021, page022, page023, page024)

claims 49; PASS 41; FAIL 6; not checkable 2; repairs shown in the ink 5 (page 21 r01.1, page 22 r05.1 and r12.1, page 23 r16.1 and r16.2)

**FAIL**

* L01 page021 r01.1 [reading] read as 'every system of the formulas with ->, bar suffices as initial formulas' (first word as transcribed) || claim: the system {A->A}: is K = A->(B->A) derivable from it?  valuation: x->y = w only for x = y || repair: r01.1: jedes → für das || holds with a change || first: a counterexample decides against the literal sentence. The repair is a word; the ligature is the one of r16.2-3 with another article. L02-L07 prove what the repaired sentence announces.
* L12 page022 r05.1 [axiom] the fourth formula of group I as transcribed is an axiom that belongs to the group: not a consequence of the others (r18-r19) || claim: (B->C)->((A->C)->(B->C)) || repair: r05.1: (A→C)→(B→C) → (A→B)→(A→C) || holds with a change || the formula is identical, but a mere instance of the first; r06 (machine-read, same line of ink) has the right form
* L17 page022 r12.1 [axiom] the third formula of group IV as transcribed is an axiom || claim: (A->B)->((B->A)->(A<->C)) || repair: r12.1: last letter C → B || holds with a change || search over the last letter: only B passes
* L22 page022 r20.8-r20.11 [count] on the whole there is only one dependence, that of the second formula of I || claim: for every axiom except I2: is it independent of all the others (V 2 in the first form)? || repair: none in the ink (the mathematics would want: two, the second and the third formula of I) || fails on the paper || first (keep nur) and lecture C2 take the count as true. I 3 follows from I 1, I 4, V 1-3, without I 2; with it I 2 follows too, so both could go at once. An oversight of the lecture, not a misreading: the long stroke before nur is curved and flatter than the short straight nicht of page 24 r18 and carries the inserted auch, and the next sentence names one formula only. The other 14 axioms are independent of all the rest.
* L26 page023 r16.1 [reading] as transcribed: from I one derives P1->(P2->...->(Pt->Pk)) || claim: P1..Pt distinct premises, last member Pk with k the number of all premises (r12): t = 1, k = 2 gives A->B || repair: r16.1: 𝔓_t→𝔓_k → 𝔓_k→𝔓_h || holds with a change || first and asked (both readers): t is introduced nowhere; as it stands it holds only if one adds t >= k
* L28 page023 r16.1 [count] the brackets of the formula in r16 are balanced || claim: count of ( and ) in the ink: before P1, P2, Pk against the end || repair: one or two closing brackets more || fails on the paper || three open, one closes in the ink (the transcription has two and one); slip of the pen, the grouping is clear from r13

**not checkable**

* L10 page021 r09-r12 [other] it is not obvious that finitely many of the identical formulas suffice; the proof goes by the same principle, with more labour || claim: - || repair: - || not checkable || informal; the finite basis itself is proved by L03, L05, L06
* L33 page023 r05-r14 [other] premises, normal proof, end formula, genuine implication formula || claim: - || repair: - || not checkable || definitions; used in L25, L30, L34

**earlier decisions the calculation contradicts**

* L22 page022 r20.8-r20.11 [count] on the whole there is only one dependence, that of the second formula of I || claim: for every axiom except I2: is it independent of all the others (V 2 in the first form)? || repair: none in the ink (the mathematics would want: two, the second and the third formula of I) || fails on the paper || first (keep nur) and lecture C2 take the count as true. I 3 follows from I 1, I 4, V 1-3, without I 2; with it I 2 follows too, so both could go at once. An oversight of the lecture, not a misreading: the long stroke before nur is curved and flatter than the short straight nicht of page 24 r18 and carries the inserted auch, and the next sentence names one formula only. The other 14 axioms are independent of all the rest.

**ledger lines that name the lecture account**

* L23 page022 r20-r21 [other] (not said on the page, bears on r14 and r20) with the second form of V 2 the second formula of I is no longer provable from the others || claim: a table with I1, I3, I4, II-IV, V1, V2b, V3 valid, I2 not || repair: - || holds as read || confirms first (S7) and lecture C2: the sentence of r20-r21 belongs to the first form of V 2

**proofs.md on the lecture account**

**Independence** (r18–r21).
1. Each axiom is independent of its own group and the earlier ones: L20. *Holds.* (Stated as a demand on the page.)
2. I 2 is provable from the others: L21. *Holds* for V 2 = (A→¬A)→¬A. *(rec.)*
   (A→(A→B)) → (A→(¬B→¬A)) [V 1, I 4] → (¬B→(A→¬A)) [I 3] → (¬B→¬A) [V 2, I 4] → (¬¬A→¬¬B) [V 1] → (¬¬A→B) [V 3, I 4] → (A→B) [A→¬¬A, I 3, I 4]. With A→¬¬A as V 2 it is not provable: L23.
3. This is the *only* dependence: L22. **Fails.** I 3 (exchange) is derivable from I 1, I 4, V 1, V 2, V 3, without I 2 *(rec., mine)*:
   a. A→¬¬A from I 1, V 1, V 2, I 4; (¬A→A)→A from V 1, V 2, V 3, I 4; A→(¬A→B) from I 1, V 1, V 3, I 4.
   b. Rule R: from P and X→(P→Q) follows X→Q. For X→(¬Q→¬P) by V 1; ¬P→Q by (a) from P; so X→(¬Q→Q), so X→Q.
   c. R with P = [A→¬¬A] applied to I 4, (¬¬A→B)→((A→¬¬A)→(A→B)): (¬¬A→B)→(A→B).
   d. A→((¬B→¬A)→(¬B→B)) by (a) and I 4, so A→((¬B→¬A)→B); R with P = V 1: ((¬B→¬A)→B)→((A→B)→B). Hence A→((A→B)→B).
   e. From (d) and I 4: h = B→((A→(B→C))→(A→C)). Write X = A→(B→C), Y = B→(X→(A→C)), so h is Y. From (d), I 4: X→(Y→(B→(A→C))). As h holds, (d) gives (Y→Z)→Z; hence X→(B→(A→C)), which is I 3.
   Then I 2 follows by 2. So I 2 and I 3 can both be left out; the other fourteen are independent of all the rest. With A→¬¬A as V 2, I 3 is again dependent (now with I 2): L24.
Verdict: 1 and 2 complete with reconstruction; 3 **fails on the paper**.
`lecture/lecture.md` C2 and `first/page022` S7 repeat the count; the calculation contradicts them.

## c07 (page026, page027, page028, page029)

92 claims listed, 83 PASS, 6 FAIL, 3 not checkable, 5 FAILs repaired by 4 changes shown in the ink (p26 r02, p26 r12, p28 r03, p29 r09), 1 slip on the paper (p27 r05)

**FAIL**

* L03 26 r02.1 [axiom] the other premise, the second formula of V, is a formula || claim: (A->~A)->~A) as transcribed || repair: r02.1: (A→¬A)→¬A) → (A→¬A)→¬A || holds with a change || one closing bracket too many; without it the token is V 2 and a tautology; computed: not well formed: one bracket too many
* L10 26 r12.1 [step] the premise r02 with ¬A for A || claim: ¬A -> ¬¬A) -> ¬¬A as transcribed, instance of V2 || repair: r12.1: ¬A→¬¬A)→¬¬A → (¬A→¬¬A)→¬¬A || holds with a change || opening bracket missing in the transcription; with it an instance of V 2 (A := ¬A); computed: not well formed: opening bracket missing
* L33 27 r05.1 [step] instance of I 2 which leads from r04 to r06 || claim: A->((A->B)->(A->~B)); corrected: (A->(A->B))->(A->~B) || repair: r05.1: A→(A→B)→(A→¬B) → (A→(A→¬B))→(A→¬B) || fails on the paper || first version took the missing bracket as grouping to the right; second version puts the outer bracket; both fail. Of 16 distributions of single bars only bars over both B are an instance of I 2 that joins r04 to r06. Ink: no bar over the first B, no outer bracket: slip of the pen; computed: no instance of I2, refuted by {'A': True, 'B': True}; repairs that work: 1 of 16 (('', '', '~', '~'))
* L52 28 r03.1 [provable] this formula can take the place of the third formula under II || claim: from I, II1, II2 and A->(B->A|B) as transcribed follows II3 || repair: r03.1: A→(B→A∨B) → A→(B→A&B) || holds with a change || with ∨ refuted by two values with & constantly false; with & it is equivalent to II 3 on the basis of I; computed: model with & always false satisfies all but II3: ({'A': 1, 'B': 1, 'C': 1}, 0)
* L54 28 r04.6 [provable] then A→(B→A) can be dispensed with || claim: K from I2, I3, I4, II1, II2 and r03 as transcribed || repair: r03.1: as L52 || holds with a change || with ∨ refuted by a three-valued table (Sugihara) in which I 2, I 3, I 4, II 1, II 2, III 1, III 2 and r03 hold, detachment keeps, and I 1 fails; III 3 does not hold in the table, and the claim about II does not use it. A first run wrongly kept II 3, which r03 replaces, among the premises; it was taken out; with & see L55; computed: 3-valued model of the premises: I1 has ({'A': 0, 'B': 1}, -1)
* L75 29 r09.1 [table] with this value for → the other formulas always have the value 0 || claim: A->B = Max(B-A,B) as transcribed; I1, I3, I4, II-IV = 0? || repair: r09.1: Max((B−A),B) → Max((B−A),0) || holds with a change || as transcribed even A→A has the value A; of A, B, 0, 1 as second member only 0 works; computed: A->A has value 1 at A=1; not always 0: 12 of 12 formulas

**not checkable**

* L29 26 r17.5+ [reading] first reader: a struck beginning of a formula after the comma || claim: - || repair: - || not checkable || first; struck fragment, nothing asserted; computed: struck fragment
* L36 27 r07.1–r07.4 [reading] first reader: struck beginning of a formula || claim: - || repair: - || not checkable || first; cancelled, last letter overwritten; no step leads through it (r06, r08 give r09); computed: cancelled
* L71 28 r17.1, r19, r22 [other] the result presupposes both connectives in one calculus || claim: - || repair: - || not checkable || a statement on the language: L66 and L67 put a ∘-formula for C in III 3 and conversely; that the result fails without this would need a definition of the separate calculi. r17.1 (first: open, B or a mark) depends on the ink only; computed: statement on the language

**proofs.md on the lecture account**

## Against the lecture account
No contradiction found. Its section C5 (0 for B, III 3 in r18) and C4 (& in p. 28 r03) agree with L75, L52 and L85; C2's remark that the table with ¬A = 1−A satisfies V 1 and V 3 but not V 2 fits L80 (no negation on 0, 1/2, 1 satisfies all of V).

## c08 (page030, page031, page032, page033)

claims listed 46, PASS 38, FAIL 7, not checkable 1, repairs shown in the ink 3

**FAIL**

* L08 030 r13.3-r14.6 [step] The conjuncts meant are those of F, and among them is one without opposite members. || claim: for non-identical F: some member of F, F taken as a conjunction as it stands, is a disjunction of letters and negated letters without an opposite pair || repair: r13.6: $\frF$ -> $\frN$ || fails on the paper || first: kept F and called it a slip. Counterexample F = A->B. The ink has the plain F of r12, not the arched N: slip of the pen, he meant N (L09). [computed: F = A -> B is not identical, but has no conjunct that is a disjunction of letters and negated letters]
* L17 031 r13-r16 [other] A cycle is sufficient for different axiom systems. || claim: closed relation on up to 4 elements with a cycle of two or more elements has more than one independent axiom system || repair: none by one sign || fails on the paper || Counterexample: a<->b alone, only system {a->b, b->a}. Row 15 is clear and gives no lower bound for n. Under the first formalisation of L16 this half would hold and the other fail, so the equivalence fails either way. The lecture account says the same. [computed: counterexample a->a, a->b, b->a, b->b; independent axiom systems: 1]
* L21 031 r22.1 [reading] The conclusion is a real inference from ab->c, not a trivial sentence. || claim: conclusion does not hold without the premise || repair: r22.1: $a\,b\,c \seq c$ -> $a\,b\,d \seq c$ || holds with a change || first: doubt abd->c. As transcribed the conclusion is trivial and the premise idle; with d it is the figure of 32 r22. Third letter: closed bowl with a tall straight stem, last letter an open c. [computed: abc->c trivial: True; with abd->c added True, trivial False]
* L33 032 r28.1 [other] The example under this heading increases the accessory elements. || claim: number of accessory elements in 33 r07-r13 greater than in 33 r02-r06 || repair: r28.1: vermehrung -> vermeidung || open || Doubt already on record, not repeated. The example goes from two accessory elements to none, so the word must mean avoiding. Same outline as 33 r14; no cutting of the word in the folder. [computed: accessory elements in the first figure ['p', 'q'], in the second []]
* L34 033 r02-r06 [step] The syllogism of the first figure with the rows as typed. || claim: syll(cd->v; pquv->w) equals r06 || repair: r02.2: untranscribed -> $a\,b \seq u$ || holds with a change || Without the formula of r02 u remains and a, b are missing. Repair in L35. [computed: with the rows as typed cdpqu->w, page abcdpq->w]
* L39 033 r14.1 [other] The example under this heading increases the trivial major premises. || claim: trivial major in 33 r20-r25 but not in r15-r19 || repair: r14.1: vermehrung -> vermeidung || open || Doubt already on record, not repeated. The example goes from a trivial major to a non-trivial one. [computed: trivial major in the first figure True, in the second False]
* L42 033 r27.9 [reading] The sentence that is trivial too and need not be derived is the conclusion of the figure above. || claim: r27.9 equals r25 || repair: r27.9: $a\,b\, \seq r$ -> $a\,b\,c \seq r$ || holds with a change || first: doubt abc->r. As transcribed the sentence repeats its own condition and speaks of a premise, not of what is derived. Ink: a plain c between b and the arrow. [computed: r27.2 ab->r = new major True; r27.9 ab->r = the sentence to be derived (abc->r): False; with abc->r: True]

**not checkable**

* L05 030 r11.1-r11.7 [provable] F ~ N is derivable without F. || claim: every identical formula is derivable from I-V || repair: - || not checkable || Completeness of I-V, claimed on p. 24. The program confirms only that all axioms of I-V are identical. [computed: axioms I-V that are not identical: []; that every identical formula is derivable (completeness) is a statement about infinitely many formulas]

**proofs.md on the lecture account**

*Verdict: fails* in the sufficient half, in this one kind of case (every cycle a two-element cycle connected with nothing else). No reading of the ink removes it. No proof is on the page. This agrees with the lecture account.

## c09 (page034, page035, page036, page037)

claims 62, PASS 56, FAIL 4, not checkable 2, repairs shown in the ink 2

**FAIL**

* L23 page035 r20 [step] S is obtained from P2, P7, P8, P9. || claim: closure of the listed premises under detachment only, no substitution; each premise left out in turn || repair: r20.4: P9 -> P6 (that is P2, P6, P7, P8) || fails on the paper || first kept the ink and called it a slip: confirmed. The last index has the open bowl on the left and the hook below, like the 9 of r15 and r19, unlike the 6 of r15, r19, r21. Slip of the pen: he meant 6, 7, 8. Among all changes of one index only 9 to 6 works
* L30 page035 r26 [reading] The struck formula at the foot was to be the formula of the example. || claim: (A->(B->(E->(F->T))))->((B->(C->(D->S)))->((A->(B->R))->(R->(S->(T->(U->V)))))), typed from first/page035/changes.tsv || repair: conclusion K to be added, as in r24 || fails on the paper || first: the struck formula read as P1->(P2->(P3->P4)); it is that formula, and it is not identical, which explains why he cancelled it and wrote r24. The page asserts nothing of it
* L50 page037 r07-r12 [step] From ab->r, bcd->s, cd->t and rst->w follows what stands under the line. || claim: conclusion computed and looked for in r12 || repair: before r12.1: nothing -> $a b c d \to w$. || holds with a change || first: formula missing in the transcription, doubt. The figure has no conclusion as transcribed; the formula and a full stop stand plainly under the line
* L57 page037 r21.4-r21.8 [reading] Let A and B be derivable; the replacement produces independence. || claim: G the other axioms, all truth functions of two variables for G, A, B; G|-A and G|-B; is each of A, A->B independent of the rest? || repair: r21.6: und -> aus || holds with a change || first: aus for und, doubt. As transcribed the replacement never gives independence. The sign is the one between T, S, R, V and their premises on page 35, a short stroke with a bowl; und (page 35 r22.1) has two bends and a foot

**not checkable**

* L45 page036 r39.3 [reading] A conclusion under the line was cancelled. || claim: conclusion of r36.2, r39.1, r39.2 computed || repair: r39.3: r | t | v || open || first left it open: still open. The only correct conclusion is abcd->v, so a cancelled r or t was an error and needs no other reason; the ink shows a stem with a cross-stroke and a foot, which speaks for t, but the cancelling stroke can be the cross-stroke
* L62 page037 r21.3, r21.4, r22.4 [reading] 'zB' and 'so' for the transcribed words. || claim: - || repair: - || not checkable || first: doubts on words; no calculation depends on them

**proofs.md on the lecture account**

**Complete with the change of L57**; the two provisos are not on the page. The lecture account (section D, Abundance) says that *any* such dependent system can be made independent this way. That is too strong: if A and B are equivalent, A→B follows from the other axioms with A, and the new system is dependent again (L58: 434 of 2401 cases without the provisos, 434 of 434 with them).

## c10 (page038, page039, page040, page041)

claims listed 63; PASS 56; FAIL 4; not checkable 3; repairs shown in the ink 3 of the 4 failures (6 tokens entered: page 38 five, page 39 one), 1 fault on the paper

**FAIL**

* L03 038 r06–r10 [provable] The closed system consists of 1) and 2) and nothing else. || claim: for all K, b with indices ≤6: listed (as the tokens stand) iff derivable || repair: r06.4+: missing → $a_0 \to a_k$; r08.4–r08.5: die aus → und || holds with a change || by program: of the four combinations only both repairs together pass; "aus" alone fails like "die aus" (only trivial sentences would be left in 2); the sign in r08 is one single sign, whose outline und and aus share, so the calculation chooses und; computed: counterexample ((0,), 1, 'derivable, not listed'); only with both repairs right (indices <= 6)
* L07 038 r14 [step] After striking out the dependent sentences only a_{k+l}→a_k, k=1,2,…, remain (as transcribed). || claim: set of sentences not derivable from the others = {a_{k+l}→a_k, all k,l≥1}, indices ≤8 inside a system to 24 || repair: r14.8: $a_{k+l} \seq a_k$ → $a_{k+1} \seq a_k$ || holds with a change || first version kept; 21 of the 28 are chains of others; computed: 21 of 28 are dependent, e.g. a_3->a_1; also not what is left of r02: False
* L16 039 r08–r09 [domain] The first axioms, written a_0a_1a_2a_3a_4→a_5 for k=1,2,3,4, are satisfied (as transcribed). || claim: a_0…a_4→a_5 true in {0,1,2,3,4} || repair: r09.1: $a_0 a_1 a_2 a_3 a_4 \seq a_5, k = 1, 2, 3 ,4$ → $a_0 \dots a_{k-1} \seq a_k, k = 1, \dots, 4$ || holds with a change || contradicts r12, where the same formula is not satisfied; computed: a_0...a_4->a_5 is false in {0,1,2,3,4} (premises in, 5 not)
* L37 040 r25.5 [other] The row is a formula. || claim: number of opening = number of closing brackets || repair: r25.5: strike one of the two round brackets before the brace || fails on the paper || slip of the pen: four opening signs (brace and bracket written into each other), five closing ones, all plain; computed: 4 opening, 5 closing; striking one ')' gives 3 formulas, 3 a tautology

**not checkable**

* L49 041 r19.3+, r22.2 [reading] A closing bracket after r19; a semicolon after the range in r22. || claim: - || repair: - || not checkable || first; punctuation, no value depends on it
* L62 038 r16.12 [reading] The admitted sentences are called evident (transcription) or abundant (record). || claim: - || repair: - || not checkable || a name; both would have the definition of p. 37, L12 fits either
* L63 040 r09–r14 [other] Question whether an independent axiom system can always be had in this way. || claim: - || repair: - || not checkable || a question about all infinite systems, no answer on the page; first leaves r12.1 open: the examples keep sentences with added premises (L12, L26), so what is given up is their absence

**ledger lines that name the lecture account**

* L61 041 r09–r14 [other] Reconstruction: the result needs group IV (equivalence) to be absent, which the page does not say. || claim: values for a~b with IV; derivation of A→(B→A&B) with E for A~(A→B) || repair: - || holds as read || confirms lecture/lecture.md C6; an omission of the text; computed: no value of a~b satisfies IV; with IV the simple schema gives A->(B->A&B) (45 lines)

**proofs.md on the lecture account**

## Against the earlier accounts
`lecture/lecture.md` is confirmed in every point computed here, including group IV. Two judgements in `first/` are too strong:
the transcribed CvC on p. 40 does not make the claim fail (L39), and the arrow before a_k on p. 39 r04 does not change the condition (L15).

## c11 (page042, page043, page044, page046)

claims listed 63; PASS 55; FAIL 5; not checkable 3; repairs shown in the ink: 9 tokens (8 entered in changes.tsv, 1 already on record)

**FAIL**

* L06 42 r04-r09 [other] Adding the distributive formulas does not suffice to derive II 3); r06 as transcribed ('scheitert') denies it, since the calculation offered succeeds. || claim: claim as transcribed: 'the valuation without c fails to show that II 3) is not derivable', i.e. NOT(I, II 1 2, III, distributive formulas always w, rules preserve w, II 3) not always w) || repair: r06.2: scheitert -> zeigt || holds with a change || first doubt 'zeigt', already on record at the head of the page, so not entered again in changes.tsv; T row. Computed: the demonstration succeeds on four values, so it does not fail; with 'zeigt' the sentence is true
* L20 42 r22.3 [equivalence] Strict implication is ~(p&~q) as transcribed, i.e. the necessity of the material implication. || claim: reflexive frames to 3 worlds: '~(p & ~q)' = 'necessarily (p materially implies q)' || repair: r22.3: ~(p & ~q) -> ~(p & -q) || holds with a change || first and asked (both readers) propose the same; T row, hence doubt. Computed: countermodel with 2 worlds: q false but possible
* L29 43 r15.1, r16.1, r17.1 [reading] Rows 15 to 17 as typed, each run together as one formula with two arrows. || claim: a row must be one sentence X->z of Hertz's calculus: 'abc->ugh->f', 'cd->vgi->k', 'df->wguvr->s' || repair: r15.1, r16.1, r17.1: a gap after u, v, w (two axioms a row) || holds with a change || first keep, with the gap written in. A matter of spacing in the typesetting, T rows; entered as doubt. Computed: two arrows a row: no sentence of the calculus; split after u, v, w they are the axioms used on p. 44
* L41 44 r24, r26 [step] Rule: from A->B follows, as r26 is typed, the negation of the whole formula -B->-A. || claim: from 'A -> B' to '~(~B -> ~A)', the long bar taken as negation || repair: r26.1: \overline{\overline{B} \to \overline{A}} -> inference stroke over \overline{B} \to \overline{A} || holds with a change || first keep, with the remark that the long stroke is the inference line. Formalisation literal on purpose; T row, entered as doubt. Computed: refuted in a domain of one thing
* L43 44 r30, r31.1 [step] Rule: from A->B follows, as r31 is typed, the negation of A&C->B&C. || claim: from 'A -> B' to '~(A & C -> B & C)', the long bar taken as negation || repair: r31.1: \overline{A \& C \to B \& C} -> inference stroke over A \& C \to B \& C || holds with a change || first keep, with the remark that the long stroke is the inference line. T row, entered as doubt. Computed: refuted in a domain of one thing

**not checkable**

* L23 42 r25 [other] (struck out) This too does not give the usual meaning of the hypothetical sentence. || claim: - || repair: - || not checkable || cancelled on the paper; a judgement about usage. Computed: judgement about ordinary meaning, and struck out
* L48 46 r02.4-r03.14 [equivalence] 'Some things are A' and 'there are things with the property A' say the same. || claim: - || repair: - || not checkable || two wordings of one definition. Computed: definition in words
* L50 46 r10-r14 [other] The calculus is to be developed only as far as the Aristotelian inferences require. || claim: - || repair: - || not checkable || programme; which rules suffice is the matter of pp. 47-50. Computed: statement of intention

**proofs.md on the lecture account**

## Compared with `lecture/lecture.md`

## c12 (page047, page048, page049, page050)

claims listed 62; PASS 58; FAIL 3; not checkable 1; repairs shown in the ink 6 (L07, L12, L27, L28, L38, L56)

**FAIL**

* L10 047 r20.9–r20.22 [step] The same holds of the pairs A v M, +(B & M) and +(A & M), +(B & M) || claim: from the general judgement M follow all four formulas || repair: r20.7: M erfüllt → M, A und B erfüllt (non-empty) || fails on the paper || a tacit condition, no slip of a sign: with M everything the + formulas still need A and B non-empty; the consequence he draws is right (L11)
* L26 048 r15.2–r18.1 [step] From S & M -> S & P and +(S & M) follows S & P || claim: entailment r15.2, r16.2 |- r18.1, a formula standing alone read as a general judgement || repair: r18.1: S & P → +(S & P) || fails on the paper || slip of the pen: the plus and the bracket are left out under the line; r16.1 has the same conclusion in full; first kept S & P and called it a slip too
* L39 049 r20–r21 [step] In figure II the exchange of S with P is not permitted, because no sentence of the forms considered would result || claim: exchange the letters S and P in r14-r17; a, e, i, o in figure II? || repair: r20.7: P → non-P || fails on the paper || for the general mood the exchanged conclusion is an e sentence, and one gets eae, a mood already found; for aoo the claim holds; it holds for both if S is exchanged with non-P, which is what his bracket (L40) writes; harmless: nothing new arises

**not checkable**

* L04 047 r07.4 [reading] S and P are for the moment not to be distinguished (first: the struck M replaced by P) || claim: - || repair: - || not checkable || first: struck letter M under the P of r06; a convention, no calculation depends on the token; the ink has the crossed-out M

**ledger lines that name the lecture account**

* L15 048 r01–r04 [count] Six possibilities remain, the three columns and three more by exchanging A and B || claim: pairs of r16 x r17 (p. 47) with a conclusion, against r02/r03 and their A/B exchanges || repair: - || holds as read || corrects the lecture account: ten pairs fall away, not only the three written out

**proofs.md on the lecture account**

Verdict: *complete with the changes of L07 and L12*; *small gap at step 4* (non-emptiness of A and B is not said; the consequence is right). The exchange of A with B among the pairs that fall away is used and not said.
The account in `lecture/lecture.md` ("three pairs yield nothing") names only the three written out; ten pairs fall away.

## c13 (page051, page052, page053, page054)

claims listed 57; PASS 37; FAIL 14; not checkable 6; repairs shown in the ink 11 tokens (12 FAIL lines; the other 2 FAILs concern page 22, not in the folder)

**FAIL**

* L02 51 r03.2+ [reading] The inference from r02 to r04 has a second premise, which the row leaves untyped || claim: -(M & ~P) => +(S & P), without and with +(S & M) || repair: after r03.2 nothing → $+(S \& M)$ bzw $+(S \& M)$ || holds with a change || first: right; without the premise the inference is false (nothing need exist)
* L03 51 r02.1, r03, r04.1 [step] From 'all M are P' and +(S & M) follows the conclusion in r04, left || claim: M -> P, +(S & M) => not +(S & P) || repair: $\overline{+(S \& P)}$ → $+(S \& P)$ || holds with a change || the long stroke is the inference line between premise and conclusion, not a negation bar; the first reader said so too but let the typed bar stand; the other passing change (minus under a bar) is only the same sentence twice negated
* L04 51 r02.2, r03, r04.2 [step] The same inference with the major premise as a negative existence sentence || claim: -(M & ~P), +(S & M) => not +(S & P) || repair: $\overline{+(S \& P)}$ → $+(S \& P)$ || holds with a change || the long stroke is the inference line between premise and conclusion, not a negation bar; as L03
* L08 51 r08.1, r09.1, r11.4 [axiom] First simplest inference: from -(A & B) and +(A) the sentence below the stroke || claim: -(A&B), +A => not +(A & ~B) || repair: $\overline{+(A \& \overline{B})}$ → $+(A \& \overline{B})$ || holds with a change || the long stroke is the inference line between premise and conclusion, not a negation bar; the short bar over B stays; token r11.4 runs to r11.6
* L09 51 r08.2, r11.1, r13.1 [axiom] Second simplest inference: from -(A & B) and -(A & ~B) the sentence below the stroke || claim: -(A&B), -(A&~B) => not -A || repair: $\overline{-(A)}$ → $-(A)$ || holds with a change || the long stroke is the inference line between premise and conclusion, not a negation bar; full stop and closing bracket of the parenthesis follow
* L10 51 r10.1, r12.1 [axiom] Third simplest inference: from -A the sentence below the stroke || claim: -A => not -(A&B) || repair: $\overline{-(A \& B)}$ → $-(A \& B)$ || holds with a change || the long stroke is the inference line between premise and conclusion, not a negation bar; token r12.1 runs to r12.3
* L11 51 r12.4, r14.1 [axiom] Fourth simplest inference: from +(A & B) the sentence below the stroke || claim: +(A&B) => not +A || repair: $\overline{+ A}$ → $+ A$ || holds with a change || the long stroke is the inference line between premise and conclusion, not a negation bar; the A is thickened
* L12 51 r26.1 [arithmetic] The algebraic identity || claim: (x+y)(x-2) = x^2 - y^2 || repair: $(x + y)(x - 2) = x^2 - y^2$ → $(x + y)(x - y) = x^2 - y^2$ || holds with a change || of x, y, z, 0, 1, 2, 3 in this place only y makes it an identity
* L18 52 r02.1 [reading] The three signs form the series of formula variables with 0, 1, 2 arguments || claim: each member is a prime formula || repair: $A, A(a), A(a,b,$ → $A, A(a), A(a,b)$ || holds with a change || first: a question of form only; the last sign stands at the height of the letters, the commas hang below the line
* L23 53 r01.2 [provable] The formula substituted into is an identical one (contraposition) || claim: (A->B) -> (~B -> ~A(a)) || repair: $(A \seq B) \seq (\overline{B} \seq \overline{A(a)})$ → $(A \seq B) \seq (\overline{B} \seq \overline{A})$ || holds with a change || A and A(a) are different variables (p. 52 r03); logic.py cannot hold both, first version replaced by a truth table over the different prime formulas
* L24 53 r03.1 [provable] The result of the substitution is an identical formula || claim: (A(a)->B(a)) -> (~B(a) -> ~A) || repair: $(A(a) \seq B(a)) \seq (\overline{B(a)} \seq \overline{A})$ → $(A(a) \seq B(a)) \seq (\overline{B(a)} \seq \overline{A(a)})$ || holds with a change || formalisation as in L23
* L25 53 r01.2, r03.1 [step] r03 comes from r01 by substitution || claim: A := A(a), B := B(a) at every place || repair: both rows as in L23 and L24 || holds with a change || the (a) of the transcription belongs one row lower
* L34 53 r20, r21.2 [step] The chain inference comes from I 4) as p. 22 is typed || claim: (B->C)->((A->C)->(B->C)) || repair: p. 22, I 4): $((A \seq C) \seq (B \seq C))$ → $((A \seq B) \seq (A \seq C))$ || open || page 22 is not in this folder, its ink not seen; two letters differ; the machine reading of the same page has the right form
* L44 54 r04.7 [step] The putting together comes from IV 3) as p. 22 is typed || claim: (A->B)->((B->A)->(A~C)) || repair: p. 22, IV 3): $(A \sim C)$ → $(A \sim B)$ || open || page 22 is not in this folder, its ink not seen; the typed form is no identical formula

**not checkable**

* L52 51 r07.2+ [reading] The heading of the four figures calls them the simplest inferences || claim: - || repair: - || not checkable || first: a word; no calculation depends on it
* L53 51 r07.1 [reading] (struck out) + M || claim: - || repair: - || not checkable || first: an abandoned beginning, asserts nothing
* L54 51 r18, r19 [other] Without naming the subject relations between several things cannot be expressed || claim: - || repair: - || not checkable || informal: a claim about all possible notations of the kind
* L55 51 r28 [other] Mathematics has a notation for variable values and one for variable functions || claim: - || repair: - || not checkable || first: a word doubt (r28.4, r28.8); convention, not calculable
* L56 52 r03, r04 [other] A is another variable than A( ), and A( ) than A( , ) || claim: - || repair: - || not checkable || first: a word doubt; L23 shows only that the two must be kept apart
* L57 54 r17 [other] Leaving out the formula variables gives a domain that suffices for various theories || claim: - || repair: - || not checkable || informal

**proofs.md on the lecture account**

Nothing in `lecture/lecture.md` on these pages is contradicted by the calculation.

## c14 (page055, page056, page057, page058)

claims listed 63, PASS 57, FAIL 3, not checkable 3, repairs shown in the ink 2 (three tokens: 57 r16.1, 58 r03.2+, 58 r03.5+)

**FAIL**

* L29 056 r19.4-r19.11 [step] The formula used next is got from (9) by exchanging c and d || claim: (9) with c and d exchanged = p. 57 r01-r02 (order of conjuncts and importation free) || repair: r19.7-r19.9: c und d → a und b sowie c und d || fails on the paper || slip or abbreviation: he names one of the two exchanges; a and b are exchanged as well. The one word Vertauschung and the letters c, d are plain in the ink; nothing about a, b is written
* L40 057 r16.1 [reading] What is put for A(r) in the first substitution || claim: the sign string before the colon is a formula A(r) || repair: r16.1: A)r) : r = c → A(r) : r = c || holds with a change || first: slip of the typed text, not of the pen; the bracket before r opens to the right in the ink, like those of r18 and r20
* L45 058 r02-r03 [reading] With free variables only we still lack the particular judgment, the universal judgment … antecedent, and the … universal judgment || claim: as transcribed: ∃xA(x), ∀xA(x), ∀xA(x) are none of them expressible by a formula with free variables (test: truth is not kept in subdomains) || repair: r03: insert im before Vorderglied, negierte before the second allgemeine || holds with a change || first: the universal judgment itself is expressed by A(a), as r07-r08 presuppose. The program tried im and negierte singly and together: only both together pass (next line). Ink: two outlines between Urteil and Vorderglied and between das and allgemeine have no word in the transcription; the first equals the cuttings of im (um is alike but gives no sense), the second begins as Negation and ends as definierte

**not checkable**

* L33 056 r09.1 [reading] First reader: struck beginning of r10 || claim: a struck formula, broken off after the arrow || repair: - || not checkable || first: no claim depends on it; its middle term is the one of r10
* L34 056 r23.1 [reading] First reader: struck beginning of p. 57 r01-r02 || claim: a struck formula, broken off in the conclusion || repair: - || not checkable || first: no claim depends on it; its letters agree with p. 57 r01-r02
* L50 058 r08.5 [reading] First reader: brackets round a omitted by him || claim: Aa read as A(a) or as a name of its own || repair: - || not checkable || first: a way of writing; the program has no notion of it. The sentence of r08 needs the same formula as r07

**proofs.md on the lecture account**

## The lecture account

## c15 (page059, page060, page061, page062)

claims listed 60, PASS 53, FAIL 6, not checkable 1, repairs shown in the ink 2 (60 r05.2; 60 r19.1–r19.2)

**FAIL**

* L11 60 r05.2 [other] The formula given as an example of a combination of quantifiers is a formula. || claim: wff((x)(Ex)(x<y)) || repair: r05.2: $(x)(Ex)(x < y)$ → $(x)(Ey)(x < y)$ || holds with a change || T row: doubt. (y)(Ex)(x<y) would also pass but the first letter is a plain x. Computed: formation rule of 63: refused: x bound twice, y free
* L14 60 r06.3 [other] The initial formula given is that for the all-sign. || claim: the quantifier of r06.5 is the all-sign || repair: r06.3: allzeichen → seinszeichen || fails on the paper || first (kept as slip) and on record at the top of the page: slip of the pen, not entered again; ink not looked at a third time. Computed: the quantifier in the formula is E, not the all-sign
* L19 60 r13.7–r15.3 [step] Putting 1 for b and 0 for a gives r15. || claim: r12[b:=1, a:=0] = r15 || repair: r13.7, r14.1: 1 für b, 0 für a → 0 für b, 1 für a || fails on the paper || slip of the pen, harmless: he meant 0 for b, 1 for a. Seen in the ink: the 1 has its up-stroke, the 0 a closed oval, b a tall loop, a its hook. Computed: substitution as noted gives (ex x. x = one) -> (one = zero), the page has (ex x. x = zero) -> (zero = one)
* L24 60 r18.4–r19.2 [step] From r18 and 0=0 the lower formula of r19 is detached. || claim: mp(0=0, r18, r19.2) with r19.2 as it stands || repair: r19.2: $\overline{(Ex)(x = 0)}$ → $(Ex)(x = 0)$ || holds with a change || T row: doubt; the line is an inference stroke. Computed: 3: no detachment
* L25 60 r15.3–r19.2 [step] So 0=1 follows. || claim: mp(r19.2, r15, 0=1) with r19.2 as it stands || repair: r19.2: $\overline{(Ex)(x = 0)}$ → $(Ex)(x = 0)$ || holds with a change || same repair as L24. Computed: 3: no detachment
* L35 61 r16.1 [other] r16 is a formula. || claim: parse r16.1 as it stands || repair: r16.1: \mathfrak{C} x) → \mathfrak{C}(x) || fails on the paper || slip of the pen: the opening bracket before the last x is not written, the closing one is. Seen in the ink. Nothing else can be meant. Computed: ill-formed: wanted ), found x

**not checkable**

* L60 59 r24–r26 [other] A symbol of the kind Pi(A) would allow no substitution for predicates not represented by a symbol. || claim: - || repair: - || not checkable || remark about a notation not introduced; nothing to compute

**earlier decisions the calculation contradicts**

* L14 60 r06.3 [other] The initial formula given is that for the all-sign. || claim: the quantifier of r06.5 is the all-sign || repair: r06.3: allzeichen → seinszeichen || fails on the paper || first (kept as slip) and on record at the top of the page: slip of the pen, not entered again; ink not looked at a third time. Computed: the quantifier in the formula is E, not the all-sign
* L19 60 r13.7–r15.3 [step] Putting 1 for b and 0 for a gives r15. || claim: r12[b:=1, a:=0] = r15 || repair: r13.7, r14.1: 1 für b, 0 für a → 0 für b, 1 für a || fails on the paper || slip of the pen, harmless: he meant 0 for b, 1 for a. Seen in the ink: the 1 has its up-stroke, the 0 a closed oval, b a tall loop, a its hook. Computed: substitution as noted gives (ex x. x = one) -> (one = zero), the page has (ex x. x = zero) -> (zero = one)

**proofs.md on the lecture account**

## The lecture account
`lecture/lecture.md` agrees with the calculation on all these points (inference stroke, both slips on 60, the link of 62 with 66).
To add: its reference for the necessity of the condition covers only the case that a stands in the other member (L16).

## c16 (page063, page065, page066, page067)

claims listed 71, PASS 61, FAIL 9, not checkable 1, repairs shown in the ink 7

**FAIL**

* L01 063 r04.1, r05.2 [step] Schema: from A and A -> B one infers what stands under the line. || claim: premises A, A -> B; conclusion: the formula under the line in r05.2 as read || repair: r05.2: \underline{A -> B} with nothing below -> A -> B over the line, B under it || holds with a change || as read the schema has no conclusion; the first reader names the B in argument.md S3 but entered no change; computed: under the line as read: nothing; with B follows=True, B is the only one of A,B,~A,~B new and following
* L03 063 r08.2-r09.1 [step] The two schemata lead from a formula with free a to the quantified formula; r10 demands a in the first formula. || claim: first formulas A -> B(x), B(x) -> A as read: are they formulas by r21 (x only bound), and does a occur in them? || repair: r08.2: B(x) twice -> B(a) twice || holds with a change || the reading is computed in the next line; closed loop with tail in both brackets, crosses only in r09; computed: formula by r21: False, False; a occurs in it: False; with a for x: True
* L22 065 r13.2, r14.3 [equivalence] A ~ B may also be replaced by (not-A v B) & (not-B v A). || claim: A <-> B against r14.3 as read || repair: r14.3: last closing bracket missing -> added || holds with a change || as read not a formula (three brackets open, two close); computed: brackets 2 open, 1 closed; with the bracket equivalent: True
* L41 066 r13.3-r14.1 [step] By renaming one gets r14 from r13. || claim: swap(x, y) in (x)A(x) -> A(b) compared with (y)A(y) -> A(c) as read || repair: r14.1: A(c) -> A(b) || holds with a change || as a formula A(c) is valid too, but it does not come from r13 by renaming; ink: tall loop and closed bowl, same letter as in r13; computed: renaming gives (all y. A(y)) -> A(b), not A(c)
* L43 066 r15.1 [step] Under 'Ferner:' a statement for other variables is proved; as transcribed it has no hypothesis on b. || claim: the derivation r16-r25 with b also in A, or also elsewhere in B(b) || repair: r15.1+: nothing -> es kommt in A -> B(b) die Variable b nur an der Argumentstelle || holds with a change || the token Ferner is right; the rest of the row is untranscribed. y foreign to B(b) stands in r17; computed: without the hypothesis: a stands elsewhere: the schema is not allowed; and the result is false in 2 things
* L49 066 r22 (cancelled) [step] Cancelled: A* -> (x)B*(x) directly from r20. || claim: derivation without the exchange, for B* with x and for B* without x || repair: - || fails on the paper || as a general step it fails, so the cancellation is right; row 22 carries strokes in the text already. FAIL here confirms the cancelling, nothing to repair; computed: x in B*: refused in 63 of 63 cases; x not in B*: allowed in 237 of 237
* L50 066 r23-r24.6, r25.1 [step] Exchange of x and y by renaming inside the formula named in the insertion leads from r20 to r25. || claim: unread formula in r24.2; candidates A*, the whole formula A* -> B*(a), B*(a): which gives A* -> (x)B**(x) with A* unchanged? || repair: r24.2: unread -> B*(a) || holds with a change || as read (nothing named, so the whole row) A* changes when it has bound x or y; computed: named A*: False; the whole formula: False; B*(a): True (76 cases with x or y in A*)
* L52 066 r24.7-r24.11 [step] Then x occurs in B* (as read). || claim: after the exchange: does x occur in the formula? || repair: r24.10-11: in B* -> in B* nicht vor || fails on the paper || slip: the sentence breaks off after B*, no sign for nicht or vor, the rest of the row is empty. He means: then x does not occur in it (which the schema needs); computed: x occurs after the exchange in 0 of 300 cases; before it in 63
* L56 067 r01.11 [step] In place of the thing named there may be several antecedents. || claim: is the letter named (a, as read) something that can stand as antecedent of the schema A -> B(a)? || repair: r01.11: a -> Fraktur A || holds with a change || a mismatch of kinds, not a computed countermodel: a is the free individual variable, it has no place as an antecedent; computed: a is an individual letter and stands only inside B(a); the antecedent is the formula letter

**not checkable**

* L10 063 r16 [other] An exact account of substitution introduces a neutral variable. || claim: - || repair: - || not checkable || a remark on method; the checks here use exactly such a variable (r); computed: remark on method

**proofs.md on the lecture account**

## The lecture account
Nothing in `lecture/lecture.md` on these pages is contradicted. Two of its points gain support: the missing renaming rule (L55) and the need of the hypothesis of r15 (L43).

## c17 (page068, page069, page070, page071)

claims listed 70, PASS 64, FAIL 4, not checkable 2, repairs shown in the ink 1

**FAIL**

* L04 068 r08.3 [other] The formula represents the inference of r06-r07 schematically || claim: under all x. (A(x)->B(x)): (ex x. B(x)) <-> (ex x. (A(x) & B(x))) || repair: r08.3: last member (Ex)B(x) -> would be (Ex)A(x) or (Ex)(A(x)&B(x)) || fails on the paper || the last letter is a plain B; the struck draft in r05 had the letter that fits; T row; loose drafting, the point of r09 is untouched
* L34 069 r24 [step] Under the bars: r24 follows from what stands above it (as the text has it) || claim: chain among r22, r23 only || repair: r20.0+: nothing -> \mathfrak{A}(a) \to \mathfrak{B}(a) || holds with a change || the text as it stands has no premise; ink: Fraktur A(a), arrow, Fraktur B(a), left of the marginal remark; T row, hence doubt
* L54 071 r05-r08 [equivalence] If A is a propositional part of S and T arises by putting B for A everywhere, S is transformable into T || claim: S <-> S[B/A] for all S in A, C with up to two layers of connectives || repair: r06: before the clause a condition 'A in B überführbar' would be needed || fails on the paper || the condition 'if A is transformable into B' is not in the ink of r05-r09 (one struck passage before r09.1 not read); evidently understood from r02; an omission, not a misreading
* L67 071 r26.1-r26.4 [step] The second half of the example: derivability the other way || claim: r26 read 'not-A from A' with r25 'from A not-A': do they give both directions? || repair: r26.2, r26.4: \overline{A}, A -> would be A, \overline{A} || fails on the paper || first: bars as read. The bar is plainly over the first A and there is none over the second: slip of the pen for 'A from not-A'. The sign r26.1 (und or aus, nearly alike) does not change the letters; if both signs are aus, 'from not-A' stands first, the right direction, and the second aus is the slip

**not checkable**

* L52 070 r19 [provable] ... and with its provability || claim: - || repair: - || not checkable || needs completeness of the propositional calculus, p. 24
* L70 069 r26 (below) [other] A row cut off by the photograph names a and x once more || claim: - || repair: - || not checkable || not readable, so nothing to compute

**proofs.md on the lecture account**

## The lecture account
Nothing in `lecture/lecture.md` on these pages is contradicted. Its entry for page 071 r26 agrees with L67. It says transformability is preserved under all connectives and quantifiers: true, but the page omits the condition of the replacement statement and the case (Ex).

## c18 (page072, page073, page074, page075)

92 claims listed; 88 PASS; 3 FAIL; 1 not checkable; 2 repairs shown in the ink (page 75, r04.1+ and r23.6+)

**FAIL**

* L19 page072 r25.1 [reading] The same row taken literally from left to right, since it carries no bracket. || claim: ((all x. A(x)) -> B) -> (A(a) & B) || repair: r25.1: no bracket after the first arrow → bracket before B and at the end || fails on the paper || first: keep, with the remark that a bracket is missing. Slip or abbreviation of the pen: brackets left out, the row meant with nested antecedents. r22 has the bracket. Computed: countermodel with 1 element(s): {A: set(), B: False} {a: 0}.
* L21 page072 r26.1 [reading] The same row taken literally from left to right, since it carries no bracket. || claim: ((all x. A(x)) -> B) -> (all x. A(x) & B) || repair: r26.1: no bracket after the first arrow → bracket before B and at the end || fails on the paper || first: keep, with the remark that a bracket is missing. Slip or abbreviation of the pen: brackets left out, the row meant with nested antecedents. Computed: countermodel with 1 element(s): {A: set(), B: False} .
* L56 page074 r23.1 [reading] The same row taken literally from left to right, since it carries no bracket. || claim: ((all x. B(x)) -> (all x. A(x))) -> (all x. A(x) & B(x)) || repair: r23.1: no bracket after the first arrow → bracket before (x)A(x) and at the end || fails on the paper || first: keep, with the remark that a bracket is missing. Slip or abbreviation of the pen: brackets left out, the row meant with nested antecedents. r22 has the bracket. Computed: countermodel with 1 element(s): {A: set(), B: set()} .

**not checkable**

* L02 page072 r01.4 [other] The connection with free variables is essential in general. || claim: - || repair: - || not checkable || General statement about derivations (deduction theorem for premises without free variables); no single formula decides it. Computed: informal.

**earlier decisions the calculation contradicts**

* L19 page072 r25.1 [reading] The same row taken literally from left to right, since it carries no bracket. || claim: ((all x. A(x)) -> B) -> (A(a) & B) || repair: r25.1: no bracket after the first arrow → bracket before B and at the end || fails on the paper || first: keep, with the remark that a bracket is missing. Slip or abbreviation of the pen: brackets left out, the row meant with nested antecedents. r22 has the bracket. Computed: countermodel with 1 element(s): {A: set(), B: False} {a: 0}.
* L21 page072 r26.1 [reading] The same row taken literally from left to right, since it carries no bracket. || claim: ((all x. A(x)) -> B) -> (all x. A(x) & B) || repair: r26.1: no bracket after the first arrow → bracket before B and at the end || fails on the paper || first: keep, with the remark that a bracket is missing. Slip or abbreviation of the pen: brackets left out, the row meant with nested antecedents. Computed: countermodel with 1 element(s): {A: set(), B: False} .
* L56 page074 r23.1 [reading] The same row taken literally from left to right, since it carries no bracket. || claim: ((all x. B(x)) -> (all x. A(x))) -> (all x. A(x) & B(x)) || repair: r23.1: no bracket after the first arrow → bracket before (x)A(x) and at the end || fails on the paper || first: keep, with the remark that a bracket is missing. Slip or abbreviation of the pen: brackets left out, the row meant with nested antecedents. r22 has the bracket. Computed: countermodel with 1 element(s): {A: set(), B: set()} .

**ledger lines that name the lecture account**

* L33 page073 r11.1, r13.1 [domain] Both rules for (Ex) rest on the domain not being empty (lecture account, p. 68; not said on the page). || claim: r11, r13 evaluated in the empty domain: must fail; r07, r08 there: must hold || repair: - || holds as read || No claim of the page itself; it checks the lecture account, line on the non-empty domain, which is confirmed. Computed: r11 and r13 fail in the empty domain, r07 and r08 hold.

**proofs.md on the lecture account**

**∃x(B → A(x)) ↔ (B → ∃x A(x))** (r12–r13, L32): from r11 with ¬B for B. *Complete, given r11.* Both rules for ∃ fail in the empty domain, those for ∀ hold there (L33); this confirms the lecture account. Renaming (r14): L34.
Nothing in `lecture/lecture.md` on these pages is contradicted.

## c19 (page076, page077, page078, page079)

76 claims listed, 74 PASS, 0 FAIL, 2 not checkable, 1 repair shown in the ink (p. 76 r06.4+, missing formula)

**not checkable**

* L75 077 r05 [other] A struck remark of three outlines after r04. || claim: - || repair: - || not checkable || not read by anybody; the step r04-r06 goes through without it (L26) | computed: no text
* L76 079 r16.1+ [reading] Bildung or Bindung der Negation. || claim: - || repair: - || not checkable || first: a choice between two words, one outline; the rule computed in L72 is the same | computed: a word, not a formula

**proofs.md on the lecture account**

## The accounts in `lecture/` and `first/`

## c20 (page080, page081, page082, page083)

claims listed 46, PASS 40, FAIL 3, not checkable 3, repairs shown in the ink 3

**FAIL**

* L15 page081 r14.1 [axiom] Axiom of the joining line, as transcribed. || claim: all x. all y. (Pu(x) & Gr(y) -> ex x. (Inc(x,z) & Inc(y,z)))   [last bracket supplied] || repair: r14.1: as transcribed → $(x)(y)({\it Pu}(x)\,\&\,{\it Pu}(y) \seq (Ez)({\it Inc}(x,z)\,\&\,{\it Inc}(y,z)))$ || holds with a change || transcribed row; three signs differ: second predicate, bound letter, last bracket. None of these changes alone is enough; computed: free variables of the formula as transcribed: ['z']; closed by (z) it is false in triangle and Fano plane; brackets as transcribed do not close
* L17 page081 r16.1–r17.1 [axiom] Uniqueness of the joining line, as transcribed over two rows. || claim: all x. all y. all z. all u. (~ x = y & Inc(x,z) & Inc(y,z) & Inc(x,u) & Inc(y,u) -> z = u || repair: r17.1: … z = u → … z = u) || holds with a change || transcribed row; only the closing bracket is missing; computed: bracket opened before x is never closed: not a formula
* L30 page083 r07.2+ [reading] An example is announced whose replacement is r08; the text has no formula after the colon. || claim: unknown F with outer expansion ((all y. A(e1,y)) | (all y. A(e2,y))) -> ((ex x. A(x,e1)) & (ex x. A(x,e2))) || repair: after r07.2: (nothing) → $(Ex)(y)A(x,y) \seq (y)(Ex)A(x,y)$ || holds with a change || transcribed row; the formula was worked out from r08 by a search over 64 prefix forms; computed: no formula in the text; of 64 prefix forms the outer expansion equals r08 only for: ['(ex x. all y. A(x,y)) -> all y. ex x. A(x,y)']

**not checkable**

* L44 page082 r04.3–r04.9 [other] The proof has no great bearing. || claim: - || repair: - || not checkable || informal; L24 shows one reason: the map also passes a formula that fails for two things
* L45 page082 r06 [other] Division of the formulas into classes of equal deductive strength by k-valued identity. || claim: - || repair: - || not checkable || heading without assertion; L25–L28 give formulas that separate k = 1, 2, 3
* L46 page082 r12–r17 [other] The axioms come from the propositional calculus by a passage to the limit, so finite application must lead back. || claim: - || repair: - || not checkable || heuristic; the finite half is L29

**ledger lines that name the lecture account**

* L34 page083 r11.1 [equivalence] Negated all-sign and existence of a negative case are equivalent. || claim: ~(all x. A(x)) <-> ex x. ~A(x) || repair: - || holds as read || no countermodel up to 4; derivable (K-list of the lecture); computed: no countermodel up to 4 (bar over the sign alone taken as negation of the whole)

**proofs.md on the lecture account**

**Against the lecture account.** `lecture/lecture.md`, section G (Theories), says that irreflexivity is derived here
too. It is not on these pages, and it does not follow: in a domain with the one thing 0 and 0+0=0 all three axioms
hold and 0<0 (L05).

## c21 (page084, page086, page087, page088)

50 claims listed, 42 PASS, 5 FAIL, 3 not checkable, 5 repairs shown in the ink

**FAIL**

* L04 084 r05.2–r06 [provable] As transcribed: every formula is k-fold identical for any number k. || claim: for all F, k: T_k(F) is a tautology || repair: r05.8+: (nothing) → solche || holds with a change || first; refuted by (x)A(x), and by r07-r08 themselves; the outline between jede and Formel is written and agrees with the four cuttings
* L09 084 r13.2 [reading] The example is a formula (as transcribed). || claim: bracket count of the transcribed row || repair: r13.2: B(x) & (Ex) → B(x)) & (Ex) || holds with a change || first; two closing brackets after the first B(x), plain in the ink
* L11 084 r15.1 [reading] The two-fold transform is a formula (as transcribed). || claim: from_tex of the row || repair: r15.1: B_2 & ) → B_2) || holds with a change || first; no & stands there, one tall closing bracket
* L40 087 r24.2 [reading] The transitivity formula is a formula (as transcribed). || claim: bracket count of r23-r24 || repair: r24.2: (x,z) → (x,z)) || holds with a change || first; a small and a tall closing bracket
* L42 087 r22.2–r23.1, r25–r27 [step] As transcribed: the premises are satisfiable (erfüllbar) for <, so the conclusion for < would follow. || claim: premise satisfiable, formula valid => conclusion for the given relation || repair: r23.1: erfüllbar → erfüllt || holds with a change || first; satisfiable is a property of the form, not of the relation <, and does not carry the step

**not checkable**

* L48 088 r12.6 [reading] The logical function is named Phi, not psi. || claim: no claim depends on the letter || repair: - || not checkable || first; a name only; no program can decide it
* L49 087 r16–r21 [step] Were the formula derivable, it could be applied to < among the numbers. || claim: - || repair: - || not checkable || soundness of the calculus in an infinite domain; the rules are sound (L03, L05 are the finite form)
* L50 088 r02 [other] Tacit presupposition: the infinite number series is not contradictory. || claim: - || repair: - || not checkable || a presupposition, infinite domain

**earlier decisions the calculation contradicts**

* L12 084 r15–r16 [equivalence] The row is the two-fold transform of the example. || claim: 1st: (A1&B1) v ((A2&B2)&(A1&~B1)) v (A2&~B2) -> A1&A2 (fails); 2nd: ((A1&B1)v(A2&B2)) & ((A1&~B1)v(A2&~B2)) -> A1&A2 || repair: - || holds as read || first: outer brackets called a slip; formalisation corrected once: the checker lets & bind closer, he lets v bind closer (L13), so nothing is missing; the reading holds after the change of L11
* L20 086 r09.1 [axiom] The clause is an instance of transitivity and needed in the premise. || claim: (x,y,z) = (1,2,1); k = 3 without the clauses (i,j,i) || repair: - || holds as read || first: brackets called left out; by L13 they are not needed; without clauses of this form the theorem is false for k = 3
* L35 087 r07–r13 [step] A_(r+1,j) is false for all j < r. || claim: from r03, r05 and the single clause (r,r+1,j) || repair: - || holds as read || first (loop.tsv, on r05.1): said that the induction needs more than r03; his route does, the result does not: r03 and r05 are enough

**proofs.md on the lecture account**

## The lecture account
`lecture/lecture.md`, section H, is confirmed by L05, L07, L21, L42–L44. Nothing in it is contradicted.

## c22 (page089, page090, page092, page093)

claims listed 55; PASS 50; FAIL 0; not checkable 5; repairs shown in the ink 0

**not checkable**

* L08 089 r16-r17 [other] Validity is not decidable without further ado here; from case to case it is a problem || claim: - || repair: - || not checkable || a remark on the state of the question; the undecidability theorem is later and not a computation
* L20 090 r15-r17 [equivalence] S derivable from A1..Ak by the predicate calculus is equivalent to derivability of A1 & ... & Ak -> S || claim: - || repair: - || not checkable || a statement about all derivations (deduction theorem); its semantic counterpart is the next line, the need for the condition the one after
* L24 090 r25-r26 [other] Completeness of the rules is only tried out empirically || claim: - || repair: - || not checkable || a question the page leaves open; no finite computation decides it
* L28 092 r09-r11 [other] Validity of formulas is an elementary theory of sets, also of sets of pairs, triples and so on || claim: - || repair: - || not checkable || a description; its exact parts are the lines for page 89
* L32 092 r19 [equivalence] Instead of derivability one may ask whether the formula is identically true || claim: - || repair: - || not checkable || derivable = valid is the completeness question that page 90, r25 leaves open; only 'derivable implies valid' was available

**ledger lines that name the lecture account**

* L18 090 r06-r10 with r23 [other] Not on the page (first reader and lecture account): with = replaced by a variable the five axioms do not give the symmetry of =; adding x=y -> (x=z -> y=z) does || claim: five axioms in A,B,C,D without D(x,y) -> D(y,x): model on 2 elements; with the sixth axiom none on 1..3 || repair: - || holds as read || confirms the remark; the page does not call the list complete, so this is an incompleteness of the example, not an error; the program finds the model by itself; formalisation corrected once: first version left the quantified antecedent unbracketed (scope to the end of the formula) and failed for that reason
* L55 093 r08 against lecture.md [other] Not on the page: the table in lecture/lecture.md files r07-r18 under the case of existence signs only, criterion '1-zaehlig identisch' || claim: (ex x. A(x)) -> all x. A(x): 1-fold expansion a tautology, formula not valid; its prenex form r10 has all-signs only || repair: - || holds as read || PASS means: the example r08-r12 cannot belong to that case; it is the second example of the case of all-signs, and the existence case begins at r13. r19-r23 is the example of the existence case, not of the mixed one; formalisation corrected once: first version left the quantified antecedent unbracketed (scope to the end of the formula) and failed for that reason

**proofs.md on the lecture account**

1. Basic relations and equality axioms (page 90, r05–r10): L13–L17, each true when = is identity. In r08–r10 the antecedent is understood from r07; without it each would be false (L15–L17).
2. The list lacks x=y→(x=z→y=z). With = as a variable (r23), symmetry does not follow; with the sixth axiom it does (L18). An incompleteness of the example. The lecture account is confirmed here.
3. Drawing (r12–r13): agrees with the figure of Pappus (L19); the page does not name it.
4. 𝔖 derivable from 𝔄₁…𝔄ₖ iff 𝔄₁&…&𝔄ₖ→𝔖 derivable (r15–r17): L20, not decided by computation; the counterpart for truth values holds, L21.
5. The condition "no free variables" is needed (r18): L22.
6. Basic relations replaced by variables of the same number of places (r20–r23): L23.
7. Axioms with free variables may be replaced by their closures (page 92, r17): L30, same models. Hence the implication with the marked axioms (r18): L31; the mark is a tilde, and negation bars would destroy the statement.
8. Derivability replaced by validity (page 92, r19): L32. This is completeness, left open on page 90, r25–r26 (L24).
9. Dependence is validity of 𝔄→𝔖 (page 92, r20): L34. Independence is satisfiability of 𝔄&¬𝔖 (r21): L35. The page does not name the formula; 𝔄→𝔖 itself would be wrong.
*Against the lecture account:* its table of decidable cases files page 93, r07–r18 under "only existence signs". r08 is 1-zählig identisch and yet not valid (L55); its prenex form has all-signs only. r07–r12 belong to this section, r13–r23 to the next; the mixed case begins on page 94.

## c23 (page094, page095, page096, page097)

claims 47, PASS 41, FAIL 5, not checkable 1, repairs shown in the ink 2 (L17, L24)

**FAIL**

* L08 94 r11.1, r12.1 [other] The members are formulas with five arguments. || claim: the six members of r11, r12 parsed with the commas as typed || repair: r11.1, r12.1: a comma put in before the third, before the fifth argument || fails on the paper || slip of the pen in the middle member of each row, meaning not in doubt
* L24 95 r05.2–r05.5 [reading] Every formula is reduced to one whose all-signs follow the existence sign (singular) in front. || claim: number of existence signs in front of the result of p. 96 r03 is at most 1 || repair: r05.2: das → die; r05.4: stehende → stehenden; r05.5: Eins-Zeichen → Seinszeichen || holds with a change || first: the construction of p. 96 gives five; the calculation shows the method does not give one, not that no other method could
* L31 96 r17.1 [other] The second member of r17 is A with four arguments. || claim: r17 parsed with the bracket as typed || repair: r17.1: (A x,y,u_1,v_1) → A(x,y,u_1,v_1) || fails on the paper || slip of the pen: the bracket plainly stands before the letter
* L44 97 r17.2 [step] A Disjunktionsglied can be brought to the form r20 (first sense: a member of the disjunctive form). || claim: (x)A & (y)B & (Ev)C & (Ev)not-C ~ (x)(y)(Ev)(A & B & C & not-C) || repair: r17.2: Disjunktionsglied → Konjunktionsglied || fails on the paper || first formalisation; the word is meant differently or is a slip: see L45. What fails is the uniting of the existence signs, not every formula of the form r20
* L47 97 r05–r21 [other] The method is stated without a restriction on the letters. || claim: the same claim for a formula with a two-place letter || repair: r05: (nothing) → a restriction to one-place letters || fails on the paper || omission of the writer, stated on p. 100; the program shows no countermodel up to 3, the infinite countermodel is by hand

**not checkable**

* L35 97 r04 [other] The theorem of Löwenheim follows. || claim: - || repair: - || not checkable || needs infinite domains and p. 98

**proofs.md on the lecture account**

## The lecture account
My calculations contradict nothing in `lecture/lecture.md` on these pages. They confirm its remarks that both readings of 94 r04 serve the argument (L03), that the lemma fails without the proviso (L17), and that the method needs one-place letters (L47).

## c24 (page098, page099, page100, page101)

43 claims listed; 40 PASS; 1 FAIL; 2 not checkable; repairs shown in the ink: 3 (formulas missing from the transcription, already on record), the repair for the FAIL is not in the ink

**FAIL**

* L21 099 r19–r21 [step] if no further number were needed the formula would be identical for k things || claim: correlation closed in {1..k} => formula valid in every structure with k things || repair: r21.11: identisch → erfüllbar || fails on the paper || first keeps identisch as the ink has it and suspects a slip: right on both. The word is that of 101.12 and unlike erfüllbar in 99.17, looked at once; slip of the pen for erfüllbar, as in r17. Decision column: the reading identisch is contradicted by the calculation, not by the ink; computed: counterexample for k = 2: all x. ex u.((A(x) & A(u))); of four wordings only ['erfüllbar'] pass; k = 4 with erfüllbar: True

**not checkable**

* L09 098 r14, r16–r18 [step] to every triple a definite pair is correlated for which the matrix is true || claim: - || repair: - || not checkable || axiom of choice for an infinite domain; computed: infinite domain, choice
* L26 100 r13–r16 [other] it is already proved that every such formula is even derivable || claim: - || repair: - || not checkable || refers to the proof of p. 97, outside these pages; computed: refers to another page

**earlier decisions the calculation contradicts**

* L21 099 r19–r21 [step] if no further number were needed the formula would be identical for k things || claim: correlation closed in {1..k} => formula valid in every structure with k things || repair: r21.11: identisch → erfüllbar || fails on the paper || first keeps identisch as the ink has it and suspects a slip: right on both. The word is that of 101.12 and unlike erfüllbar in 99.17, looked at once; slip of the pen for erfüllbar, as in r17. Decision column: the reading identisch is contradicted by the calculation, not by the ink; computed: counterexample for k = 2: all x. ex u.((A(x) & A(u))); of four wordings only ['erfüllbar'] pass; k = 4 with erfüllbar: True

**proofs.md on the lecture account**

## 5. Identity (101 r13-r17)
1. r13 (formula only in the ink): valid exactly for 2 or more things, L39.
2. r14: valid exactly for at most 2 things, L40.
3. r15-r16: both together valid for exactly 2 things, L41. This confirms the conjecture of `lecture/lecture.md` that the sentence fits the conjunction; no & is seen between the formulas.
4. r17: valid in every domain, L42; the page says nothing of it.
`lecture/lecture.md` is contradicted by none of the computations; it too takes identisch in 99 r21 for a slip.

## c25 (page102, page103, page104, page105)

claims listed 55, PASS 45 (5 of them checks of repairs), FAIL 7, not checkable 3, repairs shown in the ink 1 (102 r21.6+); 1 place open (104 r18.3)

**FAIL**

* L09 102 r21.6 [equivalence] The definition of categorical as the row stands (only the first half) agrees with p. 103 r04 || claim: for all sets A, F of structures: A&F empty <-> (A->F valid or A->~F valid) || repair: r21.6: first half only → second half with the negated formula added || holds with a change || the row was cut off, not the paper; see L10
* L30 104 r10.1 [axiom] The axiom of infinity demands a thing y in no set z and yet in x || claim: ex x. (ex y. ((all z. ~E(y,z)) & E(y,x)) & all y. (E(y,x) -> ex z. ((all u. (E(u,z) <-> u = y)) & E(z,x)))) || repair: r10.1: y ε z → z ε y under the bar || fails on the paper || slip of the pen: refuted by z := x; the ink has y, epsilon, z under the bar; pp. 108-109 have the right order
* L37 104 r18–r20 [provable] Complete induction, bracket by bracket as read || claim: A(o) & (all x. all y. (A(x) & Z(x) & S(x,y) -> A(y)) -> (Z(a) -> A(a)) || repair: r18.15: A(y) → A(y)) || fails on the paper || the closing bracket after A(y) is not on the paper; meaning not in doubt (L38)
* L39 104 r18.3 [reading] Induction with no bracket at all before A(x) || claim: ((A(o) & (all x. all y. A(x)) & Z(x) & S(x,y)) -> A(y)) -> (Z(a) -> A(a)) || repair: r18.3: with opening bracket | without || open || first: taken literally the formula fails; the slanting stroke can be bracket or insertion mark; the sense needs the bracket either way
* L42 105 r05 [provable] Every number has a predecessor || claim: for the numbers 0, (0), ((0)), ...: some p with m = (p) || repair: r05: nothing → an exception for 0 || fails on the paper || omission: false for 0, contradicts p. 104 r17; no sign of an exception in the ink
* L45 105 r12.1 [axiom] The pair determines its members || claim: F(a,b,c) & F(d,e,c) -> a = d & b = c || repair: r12.1: b = c → b = e || fails on the paper || slip of the pen: e was put above a struck b in the premise and the conclusion left; last letter is plainly c; p. 109 has b = b'
* L49 105 r18.1 [other] Second condition of the definition of a function in b || claim: all u. (X(u) -> (ex v. ex y. F(u,v,y)) & B(y)) || repair: r18.1: (Ev)(Ey) Φ(u,v,y) & y ε b → (Ev)(Ey)(Φ(u,v,y) & y ε b) || fails on the paper || slip: a bracket after (Ey) and one after b are missing on the paper; y is unbound as written

**not checkable**

* L53 102 r15–r16 [other] Consistency is the same as satisfiability || claim: - || repair: - || not checkable || depends on what consistency means; for derivability it is the completeness theorem, over infinite domains
* L54 103 r05–r06 [other] Whether every valid formula is derivable || claim: - || repair: - || not checkable || a question on the page, no claim
* L55 105 r11.1 [reading] The struck beginning of a formula || claim: - || repair: - || not checkable || first: breaks off, no complete formula

**earlier decisions the calculation contradicts**

* L39 104 r18.3 [reading] Induction with no bracket at all before A(x) || claim: ((A(o) & (all x. all y. A(x)) & Z(x) & S(x,y)) -> A(y)) -> (Z(a) -> A(a)) || repair: r18.3: with opening bracket | without || open || first: taken literally the formula fails; the slanting stroke can be bracket or insertion mark; the sense needs the bracket either way

**proofs.md on the lecture account**

## Against the lecture account
Nothing in `lecture/lecture.md` on these pages is contradicted. Its list of slips (104 r10, 105 r05, 105 r12) is confirmed by calculation. The missing brackets of 104 r18 and 105 r18 could be added to it.

## c26 (page106, page107, page108, page109)

claims listed 49; PASS 44; FAIL 1; not checkable 4; repairs shown in the ink 2 (106 r15.7, 107 r03.1+)

**FAIL**

* L22 page108 r03–r04 [axiom] axiom of replacement, (z) before A(x,z) ~ z=y without a bracket of its own || claim: ALL x.(E(x,a) -> EX y.((ALL z. A(x,z)) <-> z0=y)) -> EX u. ALL v.(E(v,u) <-> EX w.(E(w,a) & A(w,v))), A(w,v) := not E(v,v) || repair: r03.1: (z) A(x,z) \sim z = y → (z)(A(x,z) \sim z = y) || fails on the paper || slip of the pen: as written z stays free, the premise is empty and the scheme is contradictory (Russell). Ink: big bracket opens before (z) and closes after y, none after (z)

**not checkable**

* L10 page106 r05.2 [reading] closing bracket and stop after b(x) = y || claim: - || repair: - || not checkable || first: change; punctuation, no calculation decides
* L20 page107 r19 [count] a Dedekind cut is a set of fractions with four properties || claim: - || repair: - || not checkable || properties not listed
* L21 page107 r05.9 [reading] closing bracket after the letter A || claim: - || repair: - || not checkable || first: change; the bracket opened in r05.5 must close somewhere
* L38 page109 r04, r06 [axiom] such a set exists || claim: - || repair: - || not checkable || infinite domain

**proofs.md on the lecture account**

## 6. Replacement (108 r03, r04)
Statement meant: if for each x ∈ a there is exactly one z with A(x,z), there is u with v ∈ u iff A(w,v) for some w ∈ a. L23.
As written the quantifier (z) covers A(x,z) only, and z in z = y is free. Then, with two things in the domain, the premise is true of every A: if (z)A(x,z) is true take y = z, if false take y ≠ z. The instance "v ∉ v" for A(w,v), with a not empty, gives a set of all v with v ∉ v: contradiction (Russell). L22, L24.
Verdict: *fails* as written, by a slip of one pair of brackets; the ink has no such bracket. This agrees with the lecture account, which calls it a real slip; the calculation shows that it is not a harmless one.

## c27 (page110, page111, page112, page114)

claims listed 36, PASS 28, FAIL 3, not checkable 5, repairs shown in the ink 2

**FAIL**

* L10 111 r11–r16 [axiom] Replacement: if the domain of a class of pairs is that of a set and each first member occurs once, the range is that of an A-thing b. || claim: all single-valued R from sets with at most 2 of the things 0, (0), pair (0,0); x e b requires A(x) (p.108) || repair: r14.12: Dinge → A-Dinge, or a clause that second members are A-things || fails on the paper || omission, not a slip of a sign: r11, r13, r14 looked at, no such clause; harmless once pairs are sets (L11); single-valued condition is there
* L26 114 r04.1 [reading] The formula of p.63 as transcribed. || claim: x)A(x) -> A(a) || repair: r04.1: $x)A(x) \seq A(a)$ → $(x)A(x) \seq A(a)$ || holds with a change || first: text as it stands, no formula
* L29 114 r07.2, r09.1 [reading] The rule as transcribed, its premise untranscribed. || claim: no premise => 𝔄 -> (X)𝔅(X) || repair: r07.2: ⟨…⟩ → haben wir eine Formel $\mathfrak{A} \to \mathfrak{B}(A)$ || holds with a change || first: text as it stands

**not checkable**

* L02 110 r03–r11, r14–r16 [axiom] Axioms 2) to 6) and 8) for the classes demand the existence of the classes they name. || claim: - || repair: - || not checkable || infinite domain; true if every collection of sets and pairs is a class; their use is computed in L03, L18-L20
* L05 110 r05.11 [reading] First reader: struck letters after token 11, repeated in r06. || claim: - || repair: - || not checkable || first: no claim is sensitive to it
* L09 111 r08 [other] Struck beginning of the formula. || claim: - || repair: - || not checkable || incomplete
* L25 112 r18.9 [reading] First reader: another word in the clause defining vollzaehlig. || claim: - || repair: - || not checkable || first: a word, not a formula; the calculation presupposes elements of c are elements of the set, which favours the proposal
* L28 114 r05–r06 [other] The formula cannot be carried over because a formula variable is not admitted as argument. || claim: - || repair: - || not checkable || a remark on the formation of formulas

**proofs.md on the lecture account**

Verdict: fails as worded within the three-sorted system; holds after supplement 1). `lecture/lecture.md` states the axiom without the restriction, but lists the omission in its table of slips; the calculation agrees with that table.

## c28 (page115, page116, page117, page118)

claims 60, PASS 49, FAIL 7, not checkable 4, repairs shown in the ink 5

**FAIL**

* L08 115 r06.1 [equivalence] Distribution of the all-sign over a conjunction, as the line has it. || claim: the formula of r06.1 verbatim; both Fraktur letters = sample contexts || repair: r06.1: right side $(X)(\mathfrak{A}(X) \& X \mathfrak{B}(X))$ -> $(X)\mathfrak{A}(X) \& (X)\mathfrak{B}(X)$ || fails on the paper || Not a formula: a bare X stands before Fraktur B. The ink shows exactly this: opening bracket after the second (X), X without brackets, two closing brackets at the end. Slip of the pen for the distribution the text announces (L09). Computed: also the smallest repair, brackets round that X only, giving (X)(A(X) & (X)B(X)), is true, so the calculation alone does not decide what he meant; r05 does. No change of the reading.
* L16 115 r14.5 [other] The formula from which the other order of binding starts is F(A(a)). || claim: r14.5 verbatim || repair: r14.5: $\mathfrak{A} A(a)$ -> $\mathfrak{A}(A(a))$ || fails on the paper || As written the bracket of the argument is missing; the ink has it so (Fraktur letter, space, script A(a), no outer bracket). An abbreviation or slip; r11.1 has the full form and L17 goes through with it. No change of the reading.
* L38 117 r11.4 [reading] Dedekind takes the formula 'for the definition of the number one'. || claim: Z(a) of r16.3 holds of the successor of 0 and of nothing else || repair: r11.4: eins -> Seins || holds with a change || first. The formula holds of 0 and of all numbers, so it does not define the number one (in a model of the axioms 0 is not a successor, r06, but Z(0) is derivable, L40); with 'des Zahl-Seins' the sentence says what L37 computes, and r14 ('Zahl sein') repeats it.
* L42 117 r19.2 [reading] Or: the same with free variables. || claim: r19.2 verbatim || repair: r19.2: $Z(a)\,\&\, Sq(a,b) \seq Z(b))$. -> $Z(a)\,\&\, Sq(a,b) \seq Z(b)$. || holds with a change || first. Of all one-bracket deletions the program finds only this formula well formed.
* L45 118 r02.5 [reading] The formula whose validity is considered. || claim: r02.5 verbatim || repair: r02.5: $(x)(A(x) \lor \overline{A(x)}$ -> $(x)(A(x) \lor \overline{A(x)})$ || holds with a change || first. One closing bracket is missing in the transcription; the ink has the long closing bracket after the negation bar.
* L46 118 r03.6 [reading] The formula that represents this validity. || claim: r03.6 verbatim || repair: r03.6: $(X)(x)(X(x) \lor \overline{X(x)}$ -> $(X)(x)(X(x) \lor \overline{X(x)})$ || holds with a change || first. One closing bracket is missing in the transcription; the ink has the long closing bracket after the negation bar.
* L47 118 r10.1 [reading] The formula that then stands on the left. || claim: r10.1 verbatim || repair: r10.1: $(y)(A(y) \lor \overline{A(y)}$ -> $(y)(A(y) \lor \overline{A(y)})$. || holds with a change || first. One closing bracket is missing in the transcription; the ink has the long closing bracket after the negation bar. The point after it is in the ink too.

**not checkable**

* L19 115 r01 [other] The rules are entirely the same as for the calculus of things. || claim: - || repair: - || not checkable || Every rule he lists afterwards passes.
* L20 115 r17 [other] The former lemma holds again (which lemma is not said). || claim: taken as Skolem's lemma of page 095: (x)A(x) ~ (X)[(x)(A(x) -> X(x)) -> (x)X(x)] || repair: - || not checkable || The page names no formula; the identification comes from the first reader. Computed for it: the lemma is a provable equivalence, derived in the checker, so nothing speaks against the identification.
* L33 116 r20 [other] Such definitions are unsatisfactory in content; standpoint of set theory; totality of the logical functions. || claim: - || repair: - || not checkable || -
* L56 118 r12-r14 [other] In place of the assertion of validity or satisfiability we now have the provability of the corresponding formula with bound formula variables. || claim: (Ex)A(x) & (Ex)~A(x): satisfiable; (EX)[(Ex)X(x) & (Ex)~X(x)] false in one thing, so not provable || repair: - || not checkable || A programme, not an equivalence he asserts. Computed as a limit: provable implies satisfiable, but not conversely; a formula can be satisfiable while the corresponding formula is unprovable.

**proofs.md on the lecture account**

## Against the lecture account
Nothing in `lecture/lecture.md` on these pages is contradicted. Against `first/`: its reason for b instead of e in page 118,
r17 (that the sign (y) would be left without a variable) does not hold; the calculation allows both letters (L58).

## c29 (page119, page120, page121, page122)

78 claims listed; 59 PASS, 16 FAIL, 3 not checkable; 8 repairs shown in the ink (119: 3, 120: 5), 1 open (121 r22)

**FAIL**

* L01 119 r01 (left column, struck, no token) [provable] first line of the derivation, struck by him: a sentence implies its conjunction with any other || claim: A -> A & B || repair: - || fails on the paper || he struck it himself; it is the deduction-equality misput as an implication, r02-r06 do it with the bound variable | computed: truth table: false for A true, B false
* L07 119 r09.1 [step] as transcribed: the negation of (X)(Y)(X&Y) -> A, concluded from r07 and r08 || claim: ~((all X. all Y. (X & Y)) -> A) || repair: r09.1: bar over the whole formula -> no bar (the stroke is the inference line under r07 and r08) || holds with a change || the negated formula is a contradiction, since the formula itself is valid; without the bar see the next line; a new repair, not in first/ | computed: countermodel with 1: {'A': []}
* L18 119 r12.1 [reading] the struck false start as the first reader reads it: the provable disjunction before an arrow (completed with r13's second member) || claim: (all x. (~A(x) | A(x))) -> (all X. all x. X(x)) || repair: r12: \to -> \lor, which is what r13 has || fails on the paper || first; not valid, which is why he struck it and wrote r13 with v | computed: countermodel with 1: {'A': []}
* L20 119 r14.2 [step] r13 rewritten as an implication, as transcribed (with v) || claim: (ex x. (A(x) | ~A(x))) -> (all X. all x. X(x)) || repair: r14.2: \lor -> \& || holds with a change || a provable antecedent and a refutable consequent; it would make the calculus inconsistent | computed: countermodel with 1: {'A': []}
* L22 119 r15.7 [step] chain inference from r11 and r14, as transcribed: the premises must both hold || claim: (all X. ex x. X(x)) -> (ex x. (A(x) | ~A(x))), (ex x. (A(x) | ~A(x))) -> (all X. all x. X(x)) / (all X. ex x. X(x)) -> (all X. all x. X(x)) || repair: r11.1, r14.2: \lor -> \& || holds with a change || the form is right with either sign; the second premise is false with v | computed: form of the chain correct; countermodel with 1: {'A': []}
* L27 120 r03.1 [provable] example of a formula with mixed second-stage prefix, brackets exactly as transcribed || claim: (all X. ex Y. all x. (~X(x) | ~Y(x))) & (X(a) | Y(a)) || repair: r03.1: X(a) \o9r Y(a) -> X(x) \lor Y(x), and the whole in one more pair of brackets || holds with a change || the page says only that this is the kind of formula one asks about; as transcribed X, Y are not bound in the second member and the prefix has nothing to do there | computed: countermodel with 1: {'X': [], 'Y': [], 'a': 0}
* L30 120 r03.1 [reading] proposal of the first asked reader: the same without the second opening bracket || claim: brackets of (X)(EY)(x)(\overline{X(x)} \lor \overline{Y(x)}) \& (X(x) \lor Y(x))) || repair: a second opening bracket after (x) || holds with a change || asked (first reader); the ink has a doubled opening stroke before the barred X | computed: ) closes nothing
* L34 120 r10-r12 [other] brackets of the formula as transcribed || claim: brackets(r10 + r12) || repair: r12.1: Y(x,y))] -> Y(x,y)] || holds with a change || r11 only repeats the end of r10 | computed: ) meets [
* L36 120 r13-r15 [domain] one-to-one mapping on a proper part, as transcribed with the transitivity clause: must exclude finite domains || claim: ex Y. ((ex x. all y. ~Y(y,x)) & (all x. all y. all z. (Y(x,y) & Y(y,z) -> Y(x,z))) & (all x. ex y. Y(x,y))) || repair: r14.1: (x)(y)(z)[Y(x,y)\&Y(y,z) \seq Y(x,z)] -> (x)(y)(u)(v)[Y(x,u)\&Y(y,u)\&Y(v,x) \seq Y(v,y)] || holds with a change || satisfied by two things: Y(1,2), Y(2,2); no mapping is described either | computed: model with 2: {}
* L40 120 r14-r15 [other] brackets of the formula as transcribed || claim: brackets(r14 + r15) || repair: r15.1: Y(x,y))\} -> Y(x,y)\} || holds with a change || computed: ) meets <
* L46 120 r16-r17 [other] brackets as transcribed || claim: brackets(r16 + r17) || repair: r17.6: X -> X] || holds with a change || computed: unclosed [
* L49 121 r04-r06 [provable] struck, with both insertions: every irreflexive relation is contained in an irreflexive transitive one || claim: all X. ((all x. ~X(x,x)) -> ex Y. ((all x. all y. (X(x,y) -> Y(x,y))) & (all x. ~Y(x,x)) & (all x. all y. all z. (Y(x,y) & Y(y,z) -> Y(x,z))))) || repair: - || fails on the paper || false for a cycle of two; no change of one sign mends it, the hypothesis would have to exclude cycles; he struck it | computed: countermodel with 2: {}
* L58 121 r18-r19 [domain] struck definition (heading r17 by the first reader: of finiteness): must fail in infinite domains || claim: all X. ((all Y. ((all x. (Y(x) -> X(x))) & (ex x. ~Y(x)) -> ex x. (~Y(x) & X(x)))) -> all x. X(x)) is not valid in every domain || repair: - || fails on the paper || it defines nothing; no change of a sign can help: with one-place bound variables only, a formula cannot tell a large finite domain from an infinite one (game argument, not computed); struck by him | computed: true in every domain of 1 to 4 things, and everywhere (put X for Y)
* L62 121 r20-r22 [other] brackets as read || claim: brackets(r20 inserted into r21 + r22) || repair: r22.1: Z(w)] -> Z(w)]\}) || open || the edge of the photograph cuts the row behind the square bracket; the & at the end of r21 and at the head of r22 is one & | computed: unclosed (<
* L63 121 r22.1 [reading] proposal: a curly bracket after the square one || claim: brackets(... ]\}) || repair: r22.1: still one round bracket for (EY)( || open || asked (both readers, one as r22.1, one as r22.1+); the curly bracket is required by (Ex){, but one more round bracket stays open; lecture.md reports the curly one seen from the back of the leaf | computed: unclosed (
* L74 122 r02-r06 [other] brackets as read || claim: brackets(r02..r06) || repair: r06.1: ...U(x))] -> ...U(x))]] || fails on the paper || slip: the last bracket, that of (EY)[, is not written; first/ says the same | computed: unclosed [

**not checkable**

* L26 119 r21-r22 [other] these relations cannot be one general formula, only a scheme, from case to case || claim: - || repair: - || not checkable || a statement about the means of expression (no variables for functions of predicates)
* L31 120 r04-r08 [other] question: is a first-stage formula provable on the second stage provable on the first || claim: - || repair: - || not checkable || a question about derivability; answered yes by the completeness theorem and soundness, not by a finite calculation
* L42 120 r09-r15 (121 r02) [equivalence] question: are the two definitions of infinity equivalent (all domains) || claim: (ex Y. ((all x. ~Y(x,x)) & (all x. all y. all z. (Y(x,y) & Y(y,z) -> Y(x,z))) & (all x. ex y. Y(x,y)))) <-> (ex Y. ((ex x. all y. ~Y(y,x)) & (all x. all y. all u. all v. (Y(x,u) & Y(y,u) & Y(v,x) -> Y(v,y))) & (all x. ex y. Y(x,y)))) || repair: - || not checkable || infinite domains, and one half needs dependent choice; in domains of 1 to 4 things both are false, so they agree there

**earlier decisions the calculation contradicts**

* L30 120 r03.1 [reading] proposal of the first asked reader: the same without the second opening bracket || claim: brackets of (X)(EY)(x)(\overline{X(x)} \lor \overline{Y(x)}) \& (X(x) \lor Y(x))) || repair: a second opening bracket after (x) || holds with a change || asked (first reader); the ink has a doubled opening stroke before the barred X | computed: ) closes nothing

**ledger lines that name the lecture account**

* L44 120 r16-r17 [equivalence] the untied formula says the same as the tied one of p. 121 || claim: (all y. ~Y(y,a)) & (all Z. (Z(b) & (all u. all v. (Z(u) & Y(u,v) -> Z(v))) -> all w. Z(w))) -> a = b || repair: - || holds as read || general proof: if a is not b, put for Z everything except a; so the abbreviation is no gap once some start is supplied; against lecture.md J 5 and first/ | computed: no countermodel up to 3

**proofs.md on the lecture account**

* With the transcribed transitivity clause the domain {1,2} with Y(1,2), Y(2,2) is a model (L36); there are 2, 33, 804 such relations on 2, 3, 4 things, the numbers lecture.md gives.
* With the clause of the ink there is none on 1–4 things (L37). General (first reader's proof, which I checked by reading): call things equivalent if they have the same predecessors. By the clause all predecessors of one thing u are equivalent, so the class of u determines one class, that of its predecessors. Every thing is a predecessor (totality), so the classes of things that have predecessors are mapped onto all classes; but the class of things without predecessors is not empty and is not among them. Impossible for finitely many classes.
* Every one-to-one mapping on a proper part satisfies it (L38); the clause is properly weaker than one-to-one-ness (L39).
p. 120 abbreviates the induction. **Against lecture.md J 5 and first/ (S6):** that ∃x does not reach the induction is no error of content. If a has no predecessor and induction holds from b, then a = b: otherwise put for Z everything except a; it contains b and is closed (L44, up to 3 and by this argument). So "some first thing, and induction from some thing" already says what p. 121 says (L43). Only when no start is named, that is, induction from every thing, does the formula become contradictory (L45). The rewriting on p. 121 makes the start explicit; it does not correct a false formula. *Correct with the bracket of L47, given a start for the induction.*

## c30 (page123, page124, page125)

claims listed 49, PASS 40, FAIL 3, not checkable 6, repairs shown in the ink 3 (p. 123 r11.1, r18.1; p. 124 r16.2+)

**FAIL**

* L04 123 r11.1 [other] r11 as transcribed is a relation between predicates. || claim: same test, string as transcribed || repair: r11.1: $(x)(y)(ABx,y) \sim A(x,y))$ → $(x)(y)(B(x,y) \sim A(x))$ || holds with a change || Not a formula. Repair searched among: ABx,y) → A(x,y): no relation between two predicates; → B(x,y) only: repeats r10 as transcribed; B(x,y) ~ A(x): new relation, passes. Computed: not a formula: expected ), found B at sign 9.
* L08 123 r17–r18 [equivalence] One-valued and everywhere defined is equivalent to (sign) A(x,y). || claim: r17 r18 joined, as transcribed || repair: r18.1: $\sim F(x,y)\,A(x,y)$ → $\sim \mathfrak{F}_{(x,y)}A(x,y)$ || holds with a change || Two predicates side by side without a connective. F(x,y) alone in place of it leaves x,y free on one side only. As a sign with lowered variables it is a definition (L12). Computed: not a formula: sign 35 (A) left over.
* L17 124 r01.1 [reading] first: r01 ends with a further &. || claim: right side of r01 with & at the end || repair: - || fails on the paper || first. No formula with it; without it r01 holds (L16). The & is on the paper, under the quantifier, with nothing after it: a third member begun and dropped (it is the connexity of r05). Better kept as a note than inside the formula. Computed: with the lone & at the end: expected more, found None at sign 27.

**not checkable**

* L05 123 r12–r13 [other] Every axiom system of the first level can be regarded as a relation between its variable predicates. || claim: - || repair: - || not checkable || General statement on all axiom systems; holds for finitely many axioms by putting variables for the basic predicates.
* L09 123 r06.4 [reading] first: the sign after 'Prädikate' is '=.' or a word for equality. || claim: - || repair: - || not checkable || first (open). The sentence breaks off; no formula to test.
* L24 124 r09–r13 [domain] Every infinite domain satisfies r10 and r12–r13. || claim: - || repair: - || not checkable || Infinite domains; needs a choice principle (proofs.md).
* L27 124 r20–r23 [other] The passage from the second definition to the first amounts to introducing < in Dedekind's number theory. || claim: - || repair: - || not checkable || Concerns infinite domains; its finite pieces are in L35, L36.
* L42 125 r08–r09 [domain] In the infinite r09 holds exactly for countable domains. || claim: - || repair: - || not checkable || Infinite domains; argument in proofs.md.
* L44 125 r10 [other] Numbers are properties of predicates. || claim: - || repair: - || not checkable || A remark on concepts.

**earlier decisions the calculation contradicts**

* L17 124 r01.1 [reading] first: r01 ends with a further &. || claim: right side of r01 with & at the end || repair: - || fails on the paper || first. No formula with it; without it r01 holds (L16). The & is on the paper, under the quantifier, with nothing after it: a third member begun and dropped (it is the connexity of r05). Better kept as a note than inside the formula. Computed: with the lone & at the end: expected more, found None at sign 27.

**ledger lines that name the lecture account**

* L34 124 r12–r17 [count] Lecture account: with transitivity as p. 120 is transcribed there are finite models, with r17 none. || claim: relations counted in domains of 2, 3, 4 || repair: - || holds as read || Confirms the numbers in lecture/lecture.md. Computed: models with transitivity [2, 33, 804], with r17 [0, 0, 0] (domains 2,3,4).

**proofs.md on the lecture account**

**8. The demand without identity (r14–r17).** In place of Umkeind only
 W: Y(x,u) & Y(y,u) & Y(v,x) → Y(v,y).
 1. Umkeind cannot be expressed without =: doubling every thing leaves every formula without = unchanged, but not Umkeind. L28.
 2. [R] Umkeind gives W: x = y by the common successor u. L29. The object of "statt" must be Umkeind: L33.
 3. The converse fails, also together with the other two members: L29, L31.
 4. [R] The weakened formula has no finite model. Let P(x) be the set of predecessors of x. By W (used for x,y and y,x) things with a common successor have the same P. Put things with the same P into one class. If P(u) is not empty, all its members lie in one class, which depends only on the class of u; call it g(class of u). Every class is a value of g, because every thing has a successor. The class of the things without predecessor exists and g is not defined there. So the classes but one are mapped onto all classes: impossible for finitely many. L30.
 5. L32: every single change of an argument in W breaks 2 or 4. L34: with transitivity, as p. 120 is transcribed, finite models exist (2, 33, 804), with W none; this confirms `lecture/lecture.md`.
*Complete with the change of L33.* The transcribed participle in r14.5 fits steps 1–3 badly, "weakened" fits; this is a word and not computed.

