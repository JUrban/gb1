# Paul Bernays, *Mathematische Logik*, winter 1929/30: commentary on the whole lecture, second version

**How to read this.** The commentary rests on the reports of thirty readers (c01 to c30), each of whom saw four pages, and on the joined transcription. I have seen no photograph. Three marks are used throughout:

* **[T]** the page says it, according to the transcription or to a unit reader who looked at the ink;
* **[R]** a unit reader reconstructed it;
* **[W]** I infer it from the lecture as a whole, or checked it myself.

References have the form unit, page, rows: `c08, page 030, r06–r18`. Notation is modernised: ¬ for his bar, ∀ and ∃ for (x) and (Ex), 𝔄, 𝔅 for his Gothic letters. Everything said about printed books, by the readers and by me, is **from memory**; no book was in the folder. Pages 25, 45, 64, 85, 91 and 113 are held back and are not reconstructed here; where the argument needs them, this is said.

**What is new in this version.** Ninety of my questions were taken to the ink; two readers of one kind answered each (answers_round1.md). They count as one witness. The mark **[doubt Qn]** stands wherever a passage rests on such an answer *against the expert's transcription*, either because the answer replaces something transcribed or because it supplies words or formulas the transcription leaves out. If the doubt falls, the passage falls with it. **[answer Qn]** marks an answer that concerns only a row read by machine, or that confirms or adds nothing against the expert. "(open)" means that the two readers differed or were not sure. For formula signs such answers have proved reliable; for shorthand words they have not. Most of these readings were already used in the first version on the word of a unit reader; what is new for the argument is said at the place.

## Plan of the lecture

| part | pages | subject |
|---|---|---|
| A | 1–5 | introduction |
| B | 5–15 | truth functions, normal forms, inference as identity |
| C | 16–30, 40–42 | propositional calculus as a deductive system |
| D | 31–40, 43–44 | Hertz's systems of sentences |
| E | 44–51 | the syllogism in the propositional calculus |
| F | 51–57 | arguments and free variables; betweenness |
| G | 58–82 | predicate calculus and its derived rules; theories |
| H | 82–103 | validity, satisfiability, decision, Löwenheim, completeness |
| I | 103–112 | set theory, first with schemata, then with classes |
| J | 114–125 | bound formula variables, the "second stage" |

[W] The parts are held together by a question that is put again at each level: *can the formal rules reach everything that is true by content, and what is the least one must lay down for that?* It is settled for propositions (part C), shown to be harder than it looks for predicates (part H, the formula of infinity), settled there for special classes, left open in general, and restated in part J as a question about two formal systems.

## A. Introduction (pages 1–5)

[T] Mathematical logic is both the theory of a domain of its own and a formula language in which inference is turned into the application of rules [doubt Q38] (c01, page 001, r05–r14). Three reasons are given why mathematicians received it coolly: ordinary inference gains nothing from it, its beginnings were rather playful, and the third concerns the formalism itself (c01, pages 002–004). The literature named runs from Boole and Schröder through Frege and Peano to Whitehead and Russell and to Hilbert and Ackermann; Lewis, Löwenheim and Hertz are mentioned. Bernays says that he does not want to leave the philosophical points of view undiscussed [doubt Q39]; the first version had left this sentence aside as unread. Aristotelian logic has systematised only a narrow domain, that of predicates of *one* subject (c02, page 005, r01–r04).

[W] Three remarks here are programme. The philosophical one is kept in short asides, for instance on pages 068 and 116; as transcribed it would say nearly the opposite. The limitation to one subject is taken up when the syllogistic is criticised (page 051, r18–r29). And the three names return as three topics: Hertz on pages 31–44, Lewis on page 42, Löwenheim on pages 98–100. This makes a reference to Hertz's *investigations* the natural sense of page 004, r18, but the reader of that page finds another prefix in the ink (questions.tsv, weight 1).

## B. Truth functions and normal forms (pages 5–15)

**Definitions [T].** Implication has the value "false" only for true antecedent and false consequent; likewise ∨, &, ~ and the bar (c02, pages 005–006). An expression is *identically true* if it has the value "true" for all values of its variables.

**Laws [T].** The laws of calculation are proved by cases; the first distributive law in full (c02, page 006, r12–r14). The remark that there are *two* distributive laws [doubt Q40], hence a double analogy with + and · (r18–r19), is the origin of the duality used throughout.

**Normal forms [T].** Conjunctive and disjunctive normal forms are produced in three steps: remove → and ~; move negation inwards; apply the distributive laws (c02, page 007, r08–r18). Every truth function is a disjunction of "field" conjunctions (page 008, r01–r20). The proof is complete, including the empty disjunction. The *distinguished* forms contain every variable in every member (c03, page 009). The task is to find out whether an expression *always* has the value "true" [doubt Q41]. It does exactly if each conjunct contains a variable together with its negation. A missing variable is supplied by adding the false member C&¬C with ∨ and distributing (page 010, r12–r13) [doubt Q42, Q43]. As transcribed, a true member C∨¬C is joined with &; that is also an equality, but the next row does not follow from it by distribution. With the answer the step goes through. The negation of a distinguished form consists of the missing members (page 010, r14–r18).

**Inference [T].** Bernays then asks what it means that something can be drawn [doubt Q45] "purely logically" from given sentences, without regard to their content (c03, page 011, r18–page 012, r01). The theorem: 𝔖₁ follows from 𝔄(𝔖₁…𝔖ₙ), …, 𝔎(𝔖₁…𝔖ₙ) exactly if 𝔄 & … & 𝔎 → 𝔖₁, with variables for the sentences, is identically true (page 012, r02–r16). Conversely, to every identical formula there belongs a principle of inference (r21) [doubt Q46]. In the introductory rows (page 011, r08–r11) the letter of the conclusion is in any case not the one used for combinations of sentences below; whether it is 𝔘 is likely but open [doubt Q44]. [R] The step from "always" to "identically" uses that for every distribution of truth values there are sentences that have it (c03, page 012, S4). [W] This is a definition of consequence by variation of content, not a completeness theorem. The same idea returns for predicates on page 090, r19–r23, where the basic relations are replaced by variables, and on page 102 in the definition of "categorical".

**Examples.** Euler's proof of the infinity of primes and the altitudes of a triangle (c04, pages 013–014) illustrate contraposition and inference by cases. In the first the word is "reciprocals", the same outline at three places [doubt Q2]; only so is the first premise a known theorem, and the example goes through. In the second the premise names all three cases, acute, obtuse and right-angled [doubt Q47]; as transcribed one case is missing, and the inference by cases fails.

**Importation, exportation [T].** A→(B→C) is the same truth function as A&B→C (c04, page 014, r10–r12) [doubt Q48]; the two names stand above the row with arrows, one for each direction. The law is used on pages 027, 065 and 067.

**Coefficients and rules [T].** Every function is a sum of coefficients times fields, with the dual form (c04, page 015, r01–r11). Then comes the turn to formal inference: begin with an identical formula, substitute, apply the inference schema (r13–r17).

[W] In print this part corresponds to chapter I of Hilbert and Ackermann (1928). It departs in putting the concept of consequence, with proof, at the centre.

## C. The propositional calculus as a deductive system (pages 16–30, 40–42)

### C1. Which axioms? (pages 16–21)

[T] Frege's six formulas; the third is dispensable, and the last three can be replaced by the single formula (¬B→¬A)→(A→B) (c04, page 016, r10–r11) [doubt Q3]. [R] Both are proved in c04 (D2, D3). [W] The whole confirms the reading: S III on page 021 is Frege's first two formulas with exactly this one, and page 026 proves the replacement within the system of the lecture. "Necessity" instead of "dispensability" would be false.

[T] Rules are sound (c05, page 017). Nicod's one axiom and one rule are described: from A and A|(B|C) infer C. The grouping is shown by a longer first stroke, and C stands alone under the line as conclusion [doubt Q49].

**Reduction to one axiom [T].** Let 𝔄, 𝔅 be formulas, 𝔘 a variable not in them. From 𝔉 = [𝔄→(𝔅→𝔘)]→𝔘 and K = A→(B→A) one gets both 𝔄 and 𝔅 (c05, page 018, r03–r18). From 𝔊 = {(C→(D→C))→(𝔉→𝔙)}→(𝔘→𝔙) one gets K and 𝔉 (page 019, r05–page 020, r06). So any finite system containing K can be replaced by one axiom. c05 checked the derivations by machine. [R] The long formula of page 016, r17–r22 is of this form; the readers take it for Łukasiewicz's single axiom, from memory. [W] This row group belongs with pages 17–20 and not with the list before it.

**Finitely many formulas suffice [T, sketch].** Page 020, r08–r18 gives the idea of a completeness proof: if the equivalences used in the reduction to normal form are derivable, and equals may be replaced by equals, every identical formula is derivable. [R] c05 lists the laws needed; the page does not. [W] It is the only general argument for the claims "it suffices" on pages 021 and 024.

**Three sufficient systems [T]** (c06, page 021): S I with rules for the connectives, S II and S III for → and ¬; besides them the system for → alone (K, the chain formula, Peirce's formula). Each is said to suffice *for* the formulas in its own signs [doubt Q4]; as transcribed, "every system … suffices", the claim would be false. Not proved.

### C2. The groups I–V (page 22)

[T] The main system (c06, page 022, r01–r14):

* **I** 1 A→(B→A); 2 (A→(A→B))→(A→B); 3 exchange of antecedents; 4 (B→C)→((A→B)→(A→C)) [doubt Q5].
* **II** A&B→A; A&B→B; (A→B)→((A→C)→(A→B&C)).
* **III** the dual three for ∨.
* **IV** (A~B)→(A→B); (A~B)→(B→A); (A→B)→((B→A)→(A~B)) [doubt Q6].
* **V** contraposition; (A→¬A)→¬A, "or also A→¬¬A"; ¬¬A→A.

As transcribed, I 4 is an instance of I 1 and the third formula of IV is not even identical; with the two answers the system is sound and does what the later pages ask of it.

The demand is that each formula be independent of the others; this is said to hold with one exception, I 2.

[W] **A point no single page shows.** The exception depends on which form of V 2 is taken. With (A→¬A)→¬A, I 2 follows from the rest (c06). With A→¬¬A it does not: the three-valued table 0, ½, 1 of page 029, with ¬A = 1−A, satisfies I 1, I 3, I 4, II, III, IV, contraposition, A→¬¬A and ¬¬A→A, and refutes I 2 (I recomputed this). Pages 026–027 agree: the passage from A→¬¬A to (A→¬A)→¬A is made with I 2 (c07, page 027, r05). So "or also" on page 022 is harmless for what can be derived from all axioms, but not for the statement on independence made six rows later. The text does not remark on it.

### C3. The range of each group (pages 23–24)

[T] A proof is *normal* if it uses only premises and the inference schema, substitution having been done in the premises. If 𝔓₁,…,𝔓ₖ lead by the schema alone to the end formula 𝔈 [doubt Q7], then 𝔓₁→(𝔓₂→…→(𝔓ₖ→𝔈)) is an *eigentliche Implikationsformel*, a formula of implication proper (c06, page 023, r05–r14). The formulas derivable from I are exactly these, extended by substitution and by the omission of premises that are themselves such formulas (r15–r22 [doubt Q8] and a last line at the cut edge [doubt Q9]). Without the last line the class would be too small: ((A→A)→B)→B is derivable from I but would not belong to it. With it the characterisation is right. The text gives the start of the induction; [R] c06 supplies the rest. [W] It is the deduction theorem for implication, used here as a characterisation of a calculus.

[T] Adding II, III and IV gives no new formula in → alone (page 024, r05–r11); V does, for instance Peirce's formula. [R] c06 gives a semantic proof by sets of formulas closed under inference. **The proof in the lecture, if there was one, must be on the held-back page 025.** [T] I–V yield all identical formulas (r13–r15; claimed). A three-valued table shows that Peirce's formula and A∨(A→B) are not derivable from I–IV (r19–r28). [R] The table announced for ~ is not given, but is forced.

### C4. Negation, conjunction, disjunction (pages 26–28)

[T] (¬A→¬B)→(B→A) alone gives all of V, on the basis of I (c07, page 026, r15–r33). V 2 and A→¬¬A can be exchanged (pages 026–027; page 027 is an insertion). II 3 can be replaced by A→(B→A&B) [doubt Q10], and I 1 then becomes dispensable (page 028, r01–r08). Two connectives which both satisfy III *in one calculus* are equivalent (r14–r22): B→B∘C and C→B∘C give B∨C→B∘C, and conversely. Hence there cannot be a stronger "or" beside the given one. [W] The proviso "in one calculus" is essential and is written in the box at the margin: the schemata must admit formulas containing the other connective. Bernays knows that a connective is fixed by its rules only relative to a language. The table on page 041 shows the reverse side: with II 3 weakened, conjunction loses its hold on implication.

### C5. Independence of I 2, and finite tables (pages 29–30)

[T] Values from 0 to 1, distinguished value 0; A→B = max(B−A, 0) [doubt Q11], & = max, ∨ = min, ~ = |A−B|. Then all formulas of I–IV except I 2 always take the value 0, and the schema preserves this (c07, page 029). III 3 is among the formulas tested [doubt Q12]. With the transcribed B for 0 not even A→A would take the value 0, and with the transcribed formula in r18 one axiom would be left untested; with the answers the independence proof is complete. Three values 0, ½, 1 are enough (c08, page 030, r01).

[T, without proof] No valuation with finitely many values characterises I–IV, or I–III, in the sense that exactly the derivable formulas always take the distinguished value (c08, page 030, r02–r05). [R] c08 proves it by the disjunction of all equivalences Aᵢ~Aⱼ. [W] The best known publication is Gödel's of 1932. Here the claim is stated in the winter of 1929/30, and for the *positive* calculus. I regard this row group as one of the most notable of the manuscript; a look at the ink of r02–r05 for any trace of a reason would be worth while (open.md).

**Completeness in Post's sense [T, proof on the page]** (c08, page 030, r06–r18): if a formula that is not identical is added to the full system, every formula becomes derivable. Take a conjunct of its normal form without opposite members; put for the unnegated variables one letter and for the negated ones its negation; a single variable becomes derivable. [W] Page 072, r05–r07 uses this result: in the propositional calculus there are only two classes of deductively equal formulas. Page 082, r06 then shows by contrast that the predicate calculus has many.

### C6. Axiom or rule for "and" and "or" (pages 40, r15–42, r19)

This stands between Hertz's theory and its supplement but belongs here. [T] May the third formulas of II and III be replaced by the rules "from 𝔄→𝔅 and 𝔄→ℭ infer 𝔄→𝔅&ℭ" and "from 𝔅→𝔄 and ℭ→𝔄 infer 𝔅∨ℭ→𝔄"?

* For ∨: **yes** (c10, page 041, r02), by proving B∨C→{(B→A)→((C→A)→A)} and exchanging antecedents.
* For &: **no**. A rule with one more side premise would do (r03–r08). That the simple one does not is shown by five values w, f, a, b, c: the lattice in which a, b, c lie side by side between f and w, with x→x = f→x = w and otherwise x→y = y (r15–r22). All of I, II 1, II 2, III keep the value w, both rules preserve it, but II 3 fails for A=w, B=a, C=b, and the distributive laws fail for a, b, c. I recomputed this table.
* It stays so if w and f are admitted as signs and a negation ¬a=b, ¬b=c, ¬c=a is added with the two laws A∨¬A and A&¬A→f (page 041, r23–page 042, r01).
* With V, II 3 becomes derivable (page 042, r02–r03).
* Without c the distributive laws hold, yet II 3 still fails (r04–r14). This "shows itself" by the calculation that follows [doubt Q53]; as transcribed the sentence denies what the calculation proves.
* So "in this respect there is no duality" (r19).

[W] **A hidden presupposition.** The result needs group IV to be absent. c11 noticed that from I, II 1, 2, the simple rule and IV one obtains II 3: put C := (A~(A→B)). Then C yields A and B, and A→(B→C) by IV 3, so A→(B→A&B). I verified the derivation, and also that in the five-valued table no value for a~b satisfies IV. The equivalence sign thus contains a conjunction of implications in the strong sense. The text speaks of "the formulas I" on page 041, r02 and does not mention IV.

[R] A remark on Lewis closes the section: strict implication is ∼(p & −q), "impossible that p and not q", against the material −(p & −q) (page 042, r20–r24) [doubt Q54].

[W] The section is the clearest case of the theme *rule against formula*. An axiom of the form "if, if, then" says more than the rule, since the rule allows only one common antecedent. In the predicate calculus he again asks whether schemata may carry several antecedents (page 067, r01–r03), this time with a positive answer, because full conjunction allows importation and exportation. In part J the whole calculus is founded on reversible rules.

**Print.** Groups and discussion are those later in Hilbert and Bernays I (1934), § 3; there is also relation to Bernays's paper of 1926 on the propositional calculus of the *Principia*. The implication axioms resemble those of Hilbert's lectures of the 1920s.

## D. Hertz's systems of sentences (pages 31–40, r14; 43–44)

**Simple sentences [T]** (c08, page 031, r02–r16). Sentences a→b, the chain inference, closed systems. Claim: a finite closed system has different axiom systems if and only if it contains a cycle. No proof. [R] c08 shows that the claim needs "independent" axiom systems, and that a cycle of two elements unconnected with anything else is an exception. [W] The page gives "axiomatisches System" as a bare term. Page 037, r17 speaks of an *independent* inabundant axiom system, so independence is not part of his word "Axiomsystem" as such. A second look at the row confirms that neither a definition nor the word "independent" is written there [answer Q50]. The gap is in the manuscript and not in its transcription.

**Complexes [T]** (page 031, r17–r29). Sentences (a₁…aₙ)→b; trivial sentences such as ab→a; the *immediate inference*, which adds a superfluous element to the antecedent; the *syllogism*, which replaces several elements of a major premise by the antecedents of minor premises.

**Three eliminations [T]** by examples (c08, pages 032–033): the immediate inference, accessory elements, and trivial major premises can all be avoided [doubt Q51] or absorbed into the syllogism with the help of trivial minors. All minors can be given the same antecedent (c09, page 034). The syllogism then decomposes into collecting (a common antecedent, a complex of consequents) and one chain.

**Place in the calculus [T]** (c09, page 035): every syllogism is represented by an *eigentliche* formula of implication. [W] This links the two halves of the lecture's first third: Hertz's theory is the theory of the range of group I with conjunctive antecedents. For this reason the word in page 035, r04 must be the term of page 023, r14, which is used again in page 035, r24; the ink agrees [doubt Q13].

**Two normal forms of proof [T]** (c09, pages 036–037). Derived major premises can be eliminated, so that all majors are axioms; or all minors are axioms, which gives one linear chain. The second was present in the original *arrangement* of page 036 [doubt Q52]. The supplement on page 043 calls the two *Aristotelian* and *Goclenian* and carries out the second on the example abcdghi→s (c11, pages 043–044; r11 and r20 completed by [doubt Q55]). [R] c09 proves the general claim for finite proofs.

**Abundance [T]** (page 037, r13–r24). A sentence is *abundant* [doubt Q14] if it comes from another sentence of the system by adding elements to the antecedent. Two theorems are stated without proof: an independent inabundant axiom system exists, and abundant sentences can be avoided in proofs of inabundant ones. [R] Proofs, for finite systems, in c09. Then: any dependent system A, B, … in which A follows from B [doubt Q15] can be made independent trivially, by A, A→B; the second axiom is abundant. [W] So the point is that independence *without* restriction is cheap. The word is not "evident", which the transcription and c10 still have; the definition, the examples on pages 037–040 and the contrast with "logically self-evident" (page 031, r19) agree on "abundant", and so does the ink at all places compared. The direction "A from B" matters: only so does the replacement of B by A→B remove the dependence.

**Infinite systems [T]** (c10, pages 038–040). The closed system consists of a₀→a_k, a_{k+n}→a_k [doubt Q16], the trivial sentences *and* what the immediate inference gives [doubt Q17]. Generated by a₀→a_k and a_{k+1}→a_k [doubt Q18], it has no independent axiom system among its inabundant sentences: of the sentences a₀→a_k any one can be left out if later ones are kept. If abundant sentences are allowed, a₀…a_{k−1}→a_k does it. The independence proof is by a *model*: a sentence is read as a statement about sets of numbers, and for k=5 the set {0,1,2,3,4} satisfies all others, among them a₀…a_{k−1}→a_k for k = 1,…,4 [doubt Q19], but not a₀…a₄→a₅ (page 039, r01–r19). As transcribed the page calls the same sentence satisfied and not satisfied; with the answer the independence proof goes through. A dyadic example from London follows (page 040, r01–r08). Question: can an independent system always be obtained by giving up *abundance*? (r09–r14) [doubt Q20]. [R] It is the problem which Gentzen answered in 1932, as the readers recall. [W] That it is here a *question* helps to date the matter. I had expected the noun with the prefix "in-"; the ink has none, detached or joined. **The sentence as written does not fit the argument.** Page 038 has just shown a system that has no independent axioms as long as abundant ones are excluded; literally taken, the question would already be answered with no. What the examples give up is *in*abundance. I therefore take the word for a slip of the writer, or for a loose name of the whole requirement concerning abundance; it must not be corrected in the text.

## E. The syllogism in the propositional calculus (pages 44–51)

[T] Letters A, B, M stand for predicates of one unnamed subject; +(A) says "there is an A". The forms are A→B, A→¬B, +(A&B), +(A&¬B) (c11, page 046). **Page 045, held back, must contain what a predicate standing alone is to mean.** It is to be seen in each case whether a valid inference results [doubt Q56, open for the second verb]. 256 cases are reduced to 16 pairs of premises and these to six (c12, page 047). Three pairs yield nothing, since a middle term that is always fulfilled satisfies them. Two principal inferences remain, *barbara* and *darii* (page 048). He asks what *further* figures can be derived from them [doubt Q57]; as transcribed, with "not", the question contradicts the derivations that follow. From these 15 moods follow by substitution and conversion; with existential import, Aristotle's 19 (pages 048–050). c12 confirmed the number by enumeration. Brentano's method, all universal judgments being negative existential ones, reduces everything to four rules (page 050, r25–page 051, r16).

[T] The defect: the subject is not expressed, so relations between several objects cannot be stated (page 051, r18–r24). [W] That is the restriction announced on page 005. The two principal inferences are then the test pieces of every later method: derived in the predicate calculus on page 061, listed on page 078, and decided by the method for prefix ∀∃ (page 097, r22–page 098, r07). Existential import is withdrawn on page 068, where only the non-empty domain is retained.

## F. Free variables with arguments (pages 51–57)

[T] As one passes from numbers to functions in algebra, one passes from A∨¬A to A(a)∨¬A(a) (c13, page 051, r25–r29, with the insertion of page 054, r14–r20). How the remark on mathematical notation in page 051, r28 distinguishes values and functions is open: the ink has the same word twice, not the transcribed one, but the readers differ about which [doubt Q58, open]. Nothing in the proofs depends on it. A, A(a), A(a,b) are different variables: the same letter with different numbers of places is not the same letter (page 052, r01–r04). [W] The adjective is "other", not "lower" [doubt Q59]. Page 057 cites "S. 52" for this *distinction*, and page 081, r21 replaces "variables with different numbers of arguments by different variables". No ranking of variables occurs before page 114. c14 still speaks of lower and higher variables; c13, who saw the ink, is right.

[T] *Derived rules* are taken from identical formulas (page 053, r16–page 054, r12), among them the forming of the negation [doubt Q60]. He notes that this reverses the usual order: ordinarily the rule is first and a formula corresponds to it (page 054, r09–r12).

**Example of an elementary proof** (c14, pages 055–057). Betweenness, after Huntington: axioms A–D, 9, their simplified forms, and equality. Theorem: Zw(a,b,c) & Zw(b,a,d) → Zw(c,a,d). The proof first shows c≠d and then applies (9). c14 found a slight inaccuracy in the announced substitution (page 056, r19): exchange of c and d alone is not enough, a and b must be exchanged as well. [W] The example shows how far one gets with free variables only. Existence axioms are missing in it, and page 058 opens with just this deficiency.

## G. The predicate calculus (pages 58–82)

**Foundation [T]** (c14, page 058; c15, pages 059–062; survey c16, page 063). Free variables express a universal judgment that stands alone, but not one in the antecedent and not a negated one [doubt Q21]. As transcribed, the sentence only says that the universal judgment is missing, which is not true of free variables. Hence bound variables:

* (x)A(x)→A(a); rule: from 𝔄→𝔅(a) infer 𝔄→(x)𝔅(x);
* A(a)→(Ex)A(x); rule: from 𝔅(a)→𝔄 infer (Ex)𝔅(x)→𝔄; the premises of both rules have the free variable a, also in the survey page 063, r08 [doubt Q23];
* a only at the place indicated; renaming; substitution without collisions.

The rule for (x) is justified by the analogy with conjunction, one antecedent and many consequents. It is the very schema of page 040, now for infinitely many members [W]. The condition on a is shown necessary by a derivation of 0=1 (c15, page 060, r10–r19). The line between 0=0 and (Ex)(x=0) is an inference stroke [doubt Q22]; read as a negation bar it would break the derivation, and with the stroke it goes through. *Barbara* and *darii* are derived on page 061, exchange of like quantifiers on page 062. **The survey on page 063 lacks renaming; it is presumably on page 064, which is held back.**

**The letters a and x are not special [T]** (c16, page 066, r11–r25, continued on page 062, r13–r20). The schema holds with any other free variable and any other bound one. The hypothesis, b only at its argument place, is written on page 066, r15 [doubt Q62]; without it page 062, r15 has nothing to refer to. Equality of formulas is used in the form: from 𝔄~𝔅 and 𝔄~ℭ follows 𝔅~ℭ (page 066, r06) [doubt Q61]. Formulas such as (x)𝔄(x)→𝔄(a) are taken from 𝔄(a)→𝔄(a) (page 067, r18) [doubt Q63]. [W] The continuation is confirmed by the letters c and 𝔅**, introduced only on page 066. The two passages must be printed together or linked.

**Non-empty domain [T]** (c17, page 068): (x)A(x)→(Ex)A(x) is derivable; so the calculus presupposes at least one thing. (A→(Ex)B(x))→(Ex)(A→B(x)) is derived. [W] The same presupposition carries K5 and K6 on page 073, k≥1 on page 082 and the first step of the decision method on page 093.

**Two relations between formulas [T].** 𝔄 is *transformable* (überführbar) into 𝔅 if 𝔄~𝔅 is derivable (c17, pages 070–071). It is reflexive, symmetric, transitive, and preserved under all connectives and quantifiers, so parts of a formula may be replaced. Signs may be prefixed on both sides of an implication; the premise 𝔄(a)→𝔅(a) of this step stands in page 069, r20 [doubt Q24]. *Deduktionsgleich* means that each is derivable from the other (c18, page 072). They differ: A(a) and (x)A(x) are deductively equal but not transformable, and likewise A and ¬A (page 071, r15–r26). The cause is the presence of *free* variables, on which substitution and generalisation act (page 072, r01). [W] Three consequences run through the rest: a theorem follows from axioms exactly if the implication is derivable, *provided the axioms have no free variables* (page 090, r17–r18, and page 092, r17); decision methods and Skolem's normal form need only deductive equality (pages 092–097); and page 118 removes the second notion altogether by binding the formula variables.

**The transformations [T]** (c18, pages 072–075), K1–K10 in notation.md: quantifiers across &, ∨, →, distribution of (x) over & and (Ex) over ∨, negation. All are derived in the calculus, several twice, the second proof being chosen because it can be dualised. The term for (Ex) is one and the same throughout, "Seinszeichen" [doubt Q64]. Two examples on page 075 are formulas missing in the transcription: ∃x∃y over a disjunction, and ¬∀x∃y𝔄 ~ ∃x¬∃y𝔄 [doubt Q65]. **Prenex normal form** (c19, page 077), which is shown *not* to be unique by two ways of treating one example. Important formulas on pages 077–078; six rules on page 079: binding; prefixing on both sides, whence transformations can be *carried out* behind quantifiers [doubt Q67]; exchange of like signs; distribution over members with separate variables; distribution over & and ∨; forming the negation [doubt Q66].

**Theories [T]** (c20, pages 080–081). Order is defined from addition, a<b as (Ex)(a+x=b), with transitivity and irreflexivity derived; commutativity is not needed. Axioms of incidence geometry illustrate existence and uniqueness: any two points x, y have a line z with which both are incident (page 081, r14) [doubt Q25]. As transcribed the formula speaks of a point and a line and leaves z free. **Consistency of the calculus [T]** (page 081, r20–page 082, r04): delete all arguments and quantifiers; axioms and rules go over into identical formulas and rules of the propositional calculus, so 𝔄 and ¬𝔄 are not both derivable. Bernays adds that this has no great bearing: it amounts to a domain of one thing. [W] That comment is the hinge to part H: one thing is replaced by k things.

**Print.** Hilbert and Ackermann (1928), ch. III; Hilbert and Bernays I (1934), §§ 4–5, where the term *deduktionsgleich* and the distinction recur.

## H. Validity, decision, completeness (pages 82–103)

**k-zählig identisch [T]** (c20, pages 082–083; c21, page 084). Replace (x) by a conjunction over 1…k and (Ex) by a disjunction, and prime formulas by propositional variables. A formula is *k-zählig identisch* if the result is identical. (1) Every derivable formula is so for every k (page 084, r02–r06) [doubt Q26]; as transcribed *every* formula is so, which r07 and page 086 refute. (2) What holds for k+1 holds for k (r07–r20), by substituting the variable with index 1 for the one with the last index [doubt Q68]. **Page 085, held back, must state the formula with which the next pages deal.**

**The converse of (1) fails [T]** (c21, pages 086–088). The formula says, in substance: a relation that is irreflexive and transitive has a thing without successor. (3) It is k-zählig identisch for all k; the proof on page 086 is by the exhaustion of a finite set. (4) It is not derivable, for otherwise it would hold for < among the numbers, where its antecedent is *satisfied* [doubt Q69] and its consequent false (page 087). [T] The underivability can also be shown without the "intuitive use" of the number series (page 088, r03–r05); no proof follows. [R] This amounts to the consistency of "irreflexive, transitive, every thing has a successor". [W] It is a finitist demand, and it takes back nothing: the lecture had shown consistency only for calculi with finite models. The notes break off exactly at the first system without one. What is announced corresponds to a topic of Hilbert and Bernays I.

[W] From here "identical in the finite" and "derivable" are known to be different, and the concept of *validity* (allgemeingültig) must be introduced with infinite domains. This is why pages 088–089 now explain logical functions and sets, with & as intersection, ∨ as union, and why a remark on page 089, r13 says that "identical" here means: for all logical functions [doubt Q27, open: one group of signs before the last two words is read by one reader only]. The logical function is defined as a course of values, two-valued by stipulation: (x)Φ(x) has *one* determinate value (c21, page 088, r09–r16) [doubt Q70].

**Axiomatics as decision problem [T]** (c22, page 090). First question: is a theorem 𝔖 derivable from axioms 𝔄₁…𝔄ₖ? With closed axioms this is the derivability of 𝔄₁&…&𝔄ₖ→𝔖. Second: is this implication *valid* when the meaning of the basic *relations* is switched off [doubt Q71] and they are replaced by variables? Do the two coincide, are our rules complete? "Only tried out empirically" (r25–r26). 𝔉 is valid exactly if ¬𝔉 is not satisfiable, the "dual relation" of page 092, r20; and axioms without free variables *can* always be put for the given ones (r17) [doubt Q72].

[W] The equality axioms on page 090, r06–r10 lack x=y→(x=z→y=z), which he has on pages 055, 057 and 103; c22 shows that symmetry does not follow without it. Since "=" is there itself replaced by a variable, the omission is not harmless; but the other three lists show what he meant.

**Decidable cases [T].**

| prefix | criterion | place |
|---|---|---|
| ∀…∀ (n) | n-zählig identisch | c22, page 092, r01–r05 and page 093, r01–r06 |
| ∃…∃ | 1-zählig identisch | page 093, r07–r18 |
| ∀…∀ (m) ∃…∃ | m-zählig identisch | page 093, r19 ff., c23, page 094 |
| one-place predicates | reduction to ∀…∀∃ | c23, page 097, r05–r24 |
| ∃∀ | Ackermann, see below | c24, page 101 |

In each of the first four the formula is not only decided but **derived** if it satisfies the criterion. [T] For the one-place calculus page 100 says so itself: it has been proved that every such formula identical in the finite is "even derivable". [W] It holds of the other three as well: for these classes the rules are proved complete. So page 090, r26 is answered piece by piece, and the general question of page 103 stands on a real basis. **Page 091, held back, lies between the question and the first case.**

[T, machine row] *The step from any domain to two things* (page 094, r02–r05). For m=2 he applies the formula to a domain of two things, "or to functions whose values do not change" when certain things are put for one another. I had supposed "all things except one". One reader sees instead "from the third on", the other cannot read it [answer Q73, open]. [W] The argument goes through on either reading, but by different ways. Functions blind to all things but one behave as on two things. Functions blind to differences among the things from the third on behave as on three; then the formula is 3-zählig identisch, and by the theorem of page 084 also 2-zählig. "From the *second* on" would give two things directly.

**Skolem normal form [T]** (c23, pages 095–097). Lemma: (x)(𝔄(x)→A(x))→(x)A(x) and (x)𝔄(x) are deductively equal, provided the letter A does not occur in 𝔄 [answer Q28]. One direction is substitution of 𝔄 for A, the other the inference (x)(𝔄→A) → ((x)𝔄→(x)A). With it every formula is brought to the form ∃…∃∀…∀ for provability, and dually to ∀…∀∃…∃ for satisfiability. [W] The proviso stands in the ink at the right of page 095, r06, seen by both readers. Without it the lemma is false; with it it holds. It takes on page 118, r17–r18 the shape of a bound variable, which can no longer clash.

**One-place calculus [T]** (page 097). Quantifiers can be driven inwards to elementary formulas, by *transformations* in the sense of page 071 [doubt Q75]; the conjunctive form consists of members with prefix ∀…∀∃. The restriction to one-place letters is not stated here, but on page 100. A second look confirms that nothing of the kind is written on page 097, r05–r06 or at the edges [answer Q74]. [W] So it is an omission of the writer. c23 is right to miss it: the method fails for two-place letters, since quantifiers cannot then be separated.

**Löwenheim's theorem [T]** (c24, pages 098–100). For the example (x)(y)(z)(Eu)(Ev)𝔄 [doubt Q76]: if it is satisfiable in some domain, it is so in a finite or countable one. To each triple u, v are correlated by choice; triples are numbered; things get numbers in the order in which they are needed; the values of the original functions are carried over. If the correlation closes among 1…k, the formula is k-zählig satisfiable. [W] The word "identisch" in page 099, r20–r21 is a slip for "erfüllbar", since r17 has the correct phrase in the same argument. He uses choice openly, which is the older of Skolem's proofs, as far as I remember. For one-place predicates with k letters, 2ᵏ things are enough (page 100, r09 ff.).

**Ackermann [T]** (c24, page 101). If (Ex)(y)A(x,y) is valid for a domain of at least four things, then so is the formula obtained by striking all members with two different variables from the distinguished conjunctive form; this reduces the case to the one-place calculus. [R] c24 proves it and shows by computation that four is the exact bound, using Bernays's own examples of r09 [doubt Q77] and r11. As transcribed, r08 ("with fewer than 4 this is no longer right") has an announced example without a formula; with (Ex)(y)(F(x,y)∨¬F(y,x)) it is proved. I confirmed the first example (true for one and two things, false for three) and the second up to three things.

**Identity [T]** (c24, page 101, r13–r17; c25, page 102). With identity one can count. The formula of r13, ∃x∃y(x≠y & ∀z(A(x)&A(y)→A(z))) [doubt Q77], is identical exactly for domains of at least two things; that of r14 for at most two. There is no brace dividing the sentence of r15 between them [answer Q78]. [W] I therefore change my view of it: he first wrote "identical for at least two" for r13, struck the last word, added r14 in square brackets and "and also at most two". The whole sentence then fits the *conjunction* of the two formulas, which is identical for exactly two things. An & between r13 and r14 would prove this; none is reported (questions_v2.tsv). For satisfiability identity can be eliminated by a predicate I(x,y) with the axioms of equality written out for the predicates that occur. Why not simply add the one axiom with a variable P(x)? The page leaves this as a question to the class (r11–r13). [R] Under satisfiability P is itself chosen, so a trivial P would do. [W] Page 116 gives in effect the full answer: what is wanted is "for *all* P", and this can only be said with a bound formula variable.

**Categorical, complete [T]** (c25, page 102, r14–page 103, r06). An axiom system is called categorical if of 𝔉 and ¬𝔉 only one is satisfiable together with it, the basic predicates being left variable [doubt Q29]; the second half of the disjunction, "or 𝔄&¬𝔉 is not satisfiable", stands at the cut edge [doubt Q30]. Without it the definition is a fragment. [R] This is not isomorphism of models but what Fraenkel and Carnap called non-forkability. [T] Then: is every formula valid in this sense provable? Open. [W] A comparison with Gödel's work: the dissertation was completed in 1929 and printed in 1930. The lecture shows no knowledge of its result on page 090, page 103 or page 120.

## I. Set theory (pages 103–112)

**First version [T]** (c25, pages 103–105; c26, pages 106–108, r04). ε and =; separation, stated *with a formula variable*; intersection proved from it; pair and adjunction; infinity; numbers as 0, (0), ((0)), …; the set 𝔇 of numbers as intersection of all sets with the property 𝔈; induction (page 104, r19–r23), by the remark that the set of the numbers with the property A *has* the property 𝔈 and so contains 𝔇 [doubt Q31]; as transcribed, "replaces", the proof does not go through; every number differs from its successor; ordered pairs by a basic relation Φ(a,b,c); functions as sets of pairs. **Recursion theorem** (page 106): statement complete, proof by reference to Dedekind; [R] complete proof in c26. For the sum one takes z=(y) as the condition 𝔄(x,y,z) (page 107, r03) [doubt Q79]. Sum, product, order, fractions, Dedekind cut (page 107), replacement (page 108, r01–r04).

[W] The proof of induction and the recursion theorem rest on one idea, intersection of all sets closed under a step. It returns twice without sets: for the number concept on page 117 and for the general chain on page 125. The lecture thereby shows the same construction once in an axiomatic set theory of the first stage and once in pure logic of the second.

**"First stage": my earlier argument is withdrawn.** Page 108, r07–r08 announces a "reduction". In the first version I held that the wording was "*on* the first stage", as transcribed, and argued against c26 and c27. Both readers of the ink find "reduction *to* the first stage" [doubt Q32]. My argument was also weak in itself. I had said that the note "Axiome erster Stufe!" on page 104, r12 stands beside axioms with a free formula variable. It stands directly after the axiom of infinity, which has none.

[W] The apparent contradiction with page 120, r04–r05, where first-stage formulas have free formula variables, can be resolved from the lecture itself. For a formula that is to be *proved*, a free variable A means "valid for every A", and such formulas belong to the first stage. An *axiom* with a free A is a premise. By the rules of page 114 it is interderivable with its closure by (X), and so says as much as a sentence of the second stage. Separation and replacement in the first version are premises of this kind. To get rid of their variable, by putting Γ-things in its place, is then truly a reduction to the first stage. With the answer the heading says what pages 108–112 do, and this step now goes through. It rests on one word ending and one small article, and so on the weaker kind of answer.

**Second version [T]** (c26, pages 108–109; c27, pages 110–112). Three sorts: *A-things* (sets that are things), *B-things* (pairs), *Γ-things* ("Mengen", today classes). Three basic relations: ε with identity; Φ(x,y,z), z is the pair of x and y; η, the "proper" element relation to Γ-things. Each is named beside the heading of its group [doubt Q80]. Groups: I sets (0, adjunction, union, power set, infinity); II pairs; III construction of Γ-things (unit class, Boolean operations, identity, ε, domain and converse, product, re-bracketing, choice); IV the link: a Γ-thing whose members lie in a set belongs to a set (separation), and the range of a single-valued Γ-thing whose domain is a set belongs to a set (replacement).

[T] **Supplements** (page 111, r18–page 112, r11): the pair as the set {{x},{0,{y}}}; identity by extensionality; union, range and two further axioms made redundant. [W] So the lecture contains two states of the system. Page 108 itself points ahead to page 111 as the improvement. They should be edited as two states and not harmonised.

[R] c27: replacement (IV 2) taken literally with pairs as separate things would produce a set containing a pair, against group I. The clause "second members are sets" is missing. [W] It is a real omission, and supplement 1 heals it, since pairs then are sets. Whether that was the motive cannot be seen.

[T] Von Neumann's axiom (foundation) and two definitions of the ordinals, one without and one with it (page 112, r12–r20). The clause that defines a transitive set, with every element c it has the elements of c *as elements*, is complete only by [doubt Q81]. [R] c27 proves that they are right.

**Print.** This is, seven years earlier, the system of Bernays, "A System of Axiomatic Set Theory" (from 1937). The later group III lacks the pairs as a sort, as already proposed on page 111. That the system is present in a lecture of 1929/30 is known from Bernays's own later remark, as I remember; here is the evidence in detail.

## J. The second stage (pages 114–125)

**Page 113, held back, must introduce bound formula variables** and perhaps the lemma cited on page 115, r17.

**Rules [T]** (c27, page 114). (x)A(x)→A(a) cannot be copied, for then a formula variable would have to stand as an argument. Instead there is a rule in both directions: from 𝔄→𝔅(A) [doubt Q33] to 𝔄→(X)𝔅(X), A occurring nowhere else, and back; likewise for (EX). From (X)𝔄(X)→(X)𝔄(X) one then gets (X)𝔄(X)→𝔄(A). The transcription lacks the premise of the rule; with the answer the rule is complete. [R] With substitution for free formula variables this contains full comprehension; the page does not say so. [W] The remark on page 116, r20, "content unsatisfactory in such definitions … totality of logical functions", shows that he saw the impredicativity.

Page 115 repeats the rules of page 079, adds exchange with individual quantifiers, and says "our earlier lemma holds again". [W] Most probably Skolem's lemma: it is the only one so called (page 098, r08), and page 118, r17–r18 gives it in the new form. No page number or name stands beside the words [answer Q82], so this remains an inference; page 113 could overturn it.

**What can now be defined [T].**

1. *Identity*: (X)(X(a)→X(b)); reflexivity, substitution and the equivalence with = are proved (c28, page 116).
2. *Number*: Z(a), "being a number" [doubt Q34], a has every property that belongs to the first thing and passes to successors; induction and Z(a)&Sq(a,b)→Z(b) (page 117). Neither uniqueness of the first element nor Peano's axioms are assumed in full.
3. *Validity and satisfiability*: 𝔉(A,B) valid becomes (X)(Y)𝔉(X,Y), satisfiable (EX)(EY)𝔉(X,Y), so that both are formulas that may be *provable* (page 118). Deductive equality becomes equivalence and can be dispensed with (r12–r18; example page 119, r02–r14: (X)(Ex)X(x) and (X)(x)X(x), that is, the contradiction, are equivalent). In this proof the contradiction is A(x)&¬A(x) in both rows [doubt Q35]; with the transcribed ∨ the last implication would make the calculus inconsistent, with & the proof goes through. The general statement on the replacement cannot be one formula; it is expressed "from case to case" with a given 𝔄 (page 119, r21–r22) [doubt Q83], because there are no variables for functions of predicates.
4. *Infinity* (c29, page 120, r09–r15): D1, there is an irreflexive transitive relation in which everything has a successor; D2, there is a one-to-one mapping on a proper part.
5. *Countability*. On page 120, r16–r17 the sign (Ex) has no bracket of its own and binds the first thing in one member only [answer Q85]; the induction in the last member is not tied to it, so that formula does not yet define countability. On page 121, r20–r22 a curly bracket after (Ex) runs to the end. In the first version its closing sign was reported as unwritten. It is there, visible from the back of the leaf [answer Q87]. **So the correction goes through as written:** first element, successor and induction speak of the same x. Only a last bracket for (EY) is missing.
   *Equivalence of two sets* is to be given "as a formula" for their predicates (page 120, r18) [doubt Q84]; it is not written there. *Function*; *existence of the sum* [doubt Q86] as a formula to be proved (page 121, r12–r16).
6. *Order* and at most countable order (page 122); order, cut, continuity (c30, pages 122–124); *chain* and, "herewith" [doubt Q90], "at most countable" (page 125). Relations of predicates on page 123: converse A(x,y)~B(y,x), a two-place predicate that depends on x only, B(x,y)~A(x), and the sign for "A is a function" [doubt Q88].

[W] **The completeness question a last time** (page 120, r04–r08): if a first-stage formula with free formula variables is provable on the second stage, is it already provable on the first? This is the question of page 103 with "valid" replaced by "provable on the second stage", a purely formal question. The word before "free" in r05 is struck out [doubt Q36]. "With *no* free formula variables", as the transcription supposes, would exclude just the formulas in question; with the cancellation the question makes sense. One reader sees under the strokes not a negation but the beginning of the following noun: then the writer only inserted the forgotten adjective. The answer is yes, by Gödel's theorem and the soundness of the second stage [R, c29].

[W] **Infinity without identity: a disagreement between two readers settled.** c30 (page 124) reports that page 120 had transitivity where one-to-oneness was announced, and that page 124 improves on it. c29, who saw page 120, and now two further readers [doubt Q37] read there W: Y(x,u) & Y(y,u) & Y(v,x) → Y(v,y), and this is the clause that page 124, r14–r17 states with the explanation "the demand can be weakened [doubt Q89] so that it can be expressed without identity". The mathematics decides against transitivity, as transcribed. The formula with transitivity is satisfied by two things with Y(1,2), Y(2,2); I found 2, 33 and 804 such relations on domains of two, three and four things, but none with W. So the identity-free definition stands complete on page 120, and page 124 comments on it.

[T] Page 121 announces the equivalence of the definitions of infinity. The footnote on page 124 gives D2⇒D1: it is Dedekind's introduction of "<" by chains. [R] The converse needs dependent choice; the page does not mention it. [W] D1 is the negation, with bound relation, of the formula of page 086. The formula that separated "identical in the finite" from "derivable" has become the definition of infinity.

The last rows (page 125, r11–r18) look to formulas with predicates of predicates (the first word of the heading r11 is still unread [doubt Q91, open]) and list subjects not reached: the cut, the second number class, well-ordering, isomorphism.

**Print.** Hilbert and Ackermann (1928), ch. IV; Hilbert and Bernays II, supplement IV, in part.

## Theses of the lecture as a whole

1. **A rule and the formula corresponding to it are different things, and the difference can be measured.** Pages 040–042 (tables), 054 (derived rules), 071–072 (deductive equality against equivalence), 114 (rules instead of axioms), 118 (the difference removed). [W] I see this as the main thread; no single page states it.
2. **Derivability is to be compared with a notion of content at each level.** Proved for propositions; refuted for "identical in every finite domain"; open for validity.
3. **Partial systems deserve study for themselves.** The range of I, the positive calculus I–IV, uniqueness and strength of connectives.
4. **Independence is a question of tables and models**, and it is trivial without a condition of simplicity (page 037).
5. **Set theory can be a finitely axiomatised theory of the first stage**, and much of arithmetic can alternatively be had in logic of the second stage.
6. **Finitist reserve.** The remarks on pages 082, 088 and 116 separate what is proved by content from what is proved about formulas.

## New or unusual for the date (all comparisons from memory)

* the non-existence of a finite characteristic table for the positive calculus (page 030);
* the five-valued non-distributive table with the comparison of axiom and rule (pages 041–042);
* the uniqueness of a connective satisfying given axioms (page 028);
* the range of the implication axioms by a deduction theorem (page 023);
* Hertz's theory treated in detail, with infinite systems without inabundant independent axioms (pages 038–040);
* set theory with sets and classes, finitely axiomatised (pages 108–112);
* infinity expressed without identity by the weakened condition W (pages 120, 124);
* completeness as conservativity of the second stage over the first (page 120).

## The writer's slips, seen from the whole

"Real" means that another page or the mathematics shows what was meant. All should stay in the text and be annotated.

| place | slip | verdict |
|---|---|---|
| 022 r14 with r18–r20 | "or also A→¬¬A" beside the claim of dependence of I 2 | real, a looseness; see C2 |
| 030 r13 | 𝔉 for the normal form 𝔑 | real |
| 031 r13–r16 | independence and the exception of isolated 2-cycles not mentioned | omission in the manuscript [answer Q50] |
| 035 r20 | 7, 8, 9 for 6, 7, 8 | real |
| 040 r12 | "Abundanz" where inabundance is given up | probable slip: the ink has no prefix [doubt Q20] |
| 041–042 | absence of group IV not stated | omission of substance |
| 048 r18 | sign + missing | real; pages 048 r14–r16, 050 |
| 056 r19 | second exchange (a, b) not mentioned | harmless |
| 060 r06 | "all-sign" for existence sign | real |
| 060 r13–r15 | 0 and 1 interchanged in the note of the substitution | real, harmless |
| 071 r26 | bar on the wrong letter | real; r25 has the other direction |
| 090 r06–r10 | third equality axiom missing | omission; pages 055, 057, 103 have it |
| 097 r05 | restriction to one-place letters not stated | omission, confirmed [answer Q74]; page 100 has it |
| 099 r21 | "identisch" for "erfüllbar" | real; r17 |
| 104 r10 | y ε z for z ε y in the axiom of infinity | real; pages 108–109 correct |
| 105 r05 | "every number has a predecessor", without excepting 0 | omission |
| 105 r12 | b=c for b=e | real; page 109 correct |
| 108 r03 | bracket after (z) | real; (z) must reach over the whole equivalence |
| 111 (IV 2) | second members must be sets | omission, removed by supplement 1 |
| 115 r06, r14 | brackets | trivial |
| 120 r16–r17 | first thing not bound throughout | real [answer Q85]; corrected by him on page 121 [answer Q87] |
| 121 r22 | no bracket closing (EY) | trivial [answer Q87] |
| 124 r01 | lone "&": connexity left out of "Ordnung" | intended change: it stands in the cut, r02–r08 |

Not slips, though the transcription suggests errors: pages 016 r10, 021 r01, 022 r05 and r12, 029 r09, 058 r01–r03, 081 r14, 084 r05, 119 r11 and r14, 120 r05 and r14. In all these places the readers of the ink, now also those of round 1, report a correct text, and the rest of the lecture agrees with them (Q3–Q6, Q11, Q21, Q25, Q26, Q35–Q37). These are doubts about the transcription, not corrections of it.
