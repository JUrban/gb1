# Paul Bernays, *Mathematische Logik*, winter 1929/30: commentary on the whole lecture, third version

**How to read this.** The commentary rests on the reports of thirty readers (c01 to c30), each of whom saw four pages, and on the joined transcription. I have seen no photograph. Three marks are used throughout:

* **[T]** the page says it, according to the transcription or to a unit reader who looked at the ink;
* **[R]** a unit reader reconstructed it;
* **[W]** I infer it from the lecture as a whole, or checked it myself.

References have the form unit, page, rows: `c08, page 030, r06–r18`. Notation is modernised: ¬ for his bar, ∀ and ∃ for (x) and (Ex), 𝔄, 𝔅 for his Gothic letters. Everything said about printed books, by the readers and by me, is **from memory**; no book was in the folder. Pages 25, 45, 64, 85, 91 and 113 are held back and are not reconstructed here; where the argument needs them, this is said.

**What is new in this version.** Ninety of my questions were taken to the ink; two readers of one kind answered each (answers_round1.md). They count as one witness. The mark **[doubt Qn]** stands wherever a passage rests on such an answer *against the expert's transcription*, either because the answer replaces something transcribed or because it supplies words or formulas the transcription leaves out. If the doubt falls, the passage falls with it. **[answer Qn]** marks an answer that concerns only a row read by machine, or that confirms or adds nothing against the expert. "(open)" means that the two readers differed or were not sure. For formula signs such answers have proved reliable; for shorthand words they have not. Most of these readings were already used in the first version on the word of a unit reader; what is new for the argument is said at the place.

**What is new in the third version.** Thirty readers have since computed what the pages claim. [R017] refers to a line of results.tsv, [S03] to a fault of the paper in slips.tsv, X03 to a line of cross.tsv. The text is changed only where corrections.tsv requires it; what the calculation changed is told at the end. "Proved", "tested up to n" and "sampled" are kept apart in results.tsv; a number behind a sentence does not by itself say that the sentence is proved.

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

[T] Mathematical logic is both the theory of a domain of its own and a formula language in which inference is turned into the application of rules [doubt Q38] (c01, page 001, r05–r14). Three reasons are given why mathematicians received it coolly: ordinary inference gains nothing from it, its beginnings were rather playful, and the third concerns the formalism itself (c01, pages 002–004). The literature named runs from Boole and Schröder through Frege and Peano to Whitehead and Russell and to Hilbert and Ackermann; Lewis, Löwenheim and Hertz are mentioned. Bernays says that he does not want to leave the philosophical points of view undiscussed [doubt Q39]; the first version had left this sentence aside as unread. Aristotelian logic has systematised only a narrow domain, that of predicates of *one* subject (c02, page 005, r01–r04) [R002].

[W] Three remarks here are programme. The philosophical one is kept in short asides, for instance on pages 068 and 116; as transcribed it would say nearly the opposite. The limitation to one subject is taken up when the syllogistic is criticised (page 051, r18–r29). And the three names return as three topics: Hertz on pages 31–44, Lewis on page 42, Löwenheim on pages 98–100. This makes a reference to Hertz's *investigations* the natural sense of page 004, r18, but the reader of that page finds another prefix in the ink (questions.tsv, weight 1).

## B. Truth functions and normal forms (pages 5–15)

**Definitions [T].** Implication has the value "false" only for true antecedent and false consequent [R003, R004]; likewise ∨, &, ~ and the bar (c02, pages 005–006). An expression is *identically true* if it has the value "true" for all values of its variables.

**Laws [T].** The laws of calculation are proved by cases; the first distributive law in full (c02, page 006, r12–r14) [R005, R006]. The remark that there are *two* distributive laws [doubt Q40] [R007], hence a double analogy with + and · (r18–r19), is the origin of the duality used throughout.

**Normal forms [T].** Conjunctive and disjunctive normal forms are produced in three steps: remove → and ~; move negation inwards; apply the distributive laws (c02, page 007, r08–r18) [R010, R011]. Every truth function is a disjunction of "field" conjunctions (page 008, r01–r20) [R013, R014]. The proof is complete, including the empty disjunction. The *distinguished* forms contain every variable in every member (c03, page 009) [R021]. The task is to find out whether an expression *always* has the value "true" [doubt Q41]. It does exactly if each conjunct contains a variable together with its negation. [R018] A missing variable is supplied by adding the false member C&¬C with ∨ and distributing (page 010, r12–r13) [doubt Q42, Q43] [R025]. As transcribed, a true member C∨¬C is joined with &; that is also an equality, but the next row does not follow from it by distribution. With the answer the step goes through. The negation of a distinguished form consists of the missing members (page 010, r14–r18) [R026].

**Inference [T].** Bernays then asks what it means that something can be drawn [doubt Q45] "purely logically" from given sentences, without regard to their content (c03, page 011, r18–page 012, r01). The theorem: 𝔖₁ follows from 𝔄(𝔖₁…𝔖ₙ), …, 𝔎(𝔖₁…𝔖ₙ) exactly if 𝔄 & … & 𝔎 → 𝔖₁, with variables for the sentences, is identically true (page 012, r02–r16) [R028]. Conversely, to every identical formula there belongs a principle of inference (r21) [doubt Q46] [R029]. In the introductory rows (page 011, r08–r11) the letter of the conclusion is in any case not the one used for combinations of sentences below; whether it is 𝔘 is likely but open [doubt Q44]. [R] The step from "always" to "identically" uses that for every distribution of truth values there are sentences that have it (c03, page 012, S4). [W] This is a definition of consequence by variation of content, not a completeness theorem. The same idea returns for predicates on page 090, r19–r23, where the basic relations are replaced by variables, and on page 102 in the definition of "categorical".

**Examples.** Euler's proof of the infinity of primes and the altitudes of a triangle (c04, pages 013–014) illustrate contraposition and inference by cases. In the first the word is "reciprocals", the same outline at three places [doubt Q2]; only so is the first premise a known theorem, and the example goes through [R030]. In the second the premise names all three cases, acute, obtuse and right-angled [doubt Q47] [R032]; as transcribed one case is missing; the inference by cases is valid even then, but its premise is false, since obtuse triangles fall under neither case.

**Importation, exportation [T].** A→(B→C) is the same truth function as A&B→C (c04, page 014, r10–r12) [doubt Q48] [R033]; the two names stand above the row with arrows, one for each direction. The law is used on pages 027, 065 and 067.

**Coefficients and rules [T].** Every function is a sum of coefficients times fields, with the dual form (c04, page 015, r01–r11) [R035, S01]. Then comes the turn to formal inference: begin with an identical formula, substitute, apply the inference schema (r13–r17) [R036].

[W] In print this part corresponds to chapter I of Hilbert and Ackermann (1928). It departs in putting the concept of consequence, with proof, at the centre.

## C. The propositional calculus as a deductive system (pages 16–30, 40–42)

### C1. Which axioms? (pages 16–21)

[T] Frege's six formulas; the third is dispensable [R037, R038], and the last three can be replaced by the single formula (¬B→¬A)→(A→B) (c04, page 016, r10–r11) [doubt Q3] [R039]. [R] Both are proved in c04 (D2, D3). [W] The whole confirms the reading: S III on page 021 is Frege's first two formulas with exactly this one, and page 026 proves the replacement within the system of the lecture. "Necessity" instead of "dispensability" would be false.

[T] Rules are sound (c05, page 017) [R042]. Nicod's one axiom and one rule are described: from A and A|(B|C) infer C [R043]. The grouping is shown by a longer first stroke, and C stands alone under the line as conclusion [doubt Q49].

**Reduction to one axiom [T].** Let 𝔄, 𝔅 be formulas, 𝔘 a variable not in them. From 𝔉 = [𝔄→(𝔅→𝔘)]→𝔘 and K = A→(B→A) one gets both 𝔄 and 𝔅 (c05, page 018, r03–r18) [R044]. From 𝔊 = {(C→(D→C))→(𝔉→𝔙)}→(𝔘→𝔙) one gets K and 𝔉 (page 019, r05–page 020, r06) [R045, S02]. So from one axiom one gets any finite number of given formulas [R046]. The converse, that the given formulas yield 𝔊, is not claimed and does not hold for every system containing K; it holds if the system is strong enough to derive 𝔊, as every complete one is. c05 checked the derivations by machine. [R] The long formula of page 016, r17–r22 has the outer form of 𝔊, but what stands in it for 𝔉 is not built from two formulas 𝔄, 𝔅 as on page 017; the steps of page 019 yield K and this formula from it [R041]; the readers take it for Łukasiewicz's single axiom, from memory. [W] This row group belongs with pages 17–20 and not with the list before it.

**Finitely many formulas suffice [T, sketch].** Page 020, r08–r18 gives the idea of a completeness proof: if the equivalences used in the reduction to normal form are derivable, and equals may be replaced by equals, every identical formula is derivable. [R] c05 lists [R047] the laws needed; the page does not. [W] It is the only general argument for the claims "it suffices" on pages 021 and 024.

**Three sufficient systems [T]** (c06, page 021): S I with rules for the connectives, S II and S III for → and ¬ [R049, R050, R051]; besides them the system for → alone (K, the chain formula, Peirce's formula) [R052]. Each is said to suffice *for* the formulas in its own signs [doubt Q4]; as transcribed, "every system … suffices", the claim would be false. Not proved.

### C2. The groups I–V (page 22)

[T] The main system (c06, page 022, r01–r14):

* **I** 1 A→(B→A) [R053]; 2 (A→(A→B))→(A→B); 3 exchange of antecedents; 4 (B→C)→((A→B)→(A→C)) [doubt Q5].
* **II** A&B→A; A&B→B; (A→B)→((A→C)→(A→B&C)).
* **III** the dual three for ∨.
* **IV** (A~B)→(A→B); (A~B)→(B→A); (A→B)→((B→A)→(A~B)) [doubt Q6].
* **V** contraposition; (A→¬A)→¬A, "or also A→¬¬A"; ¬¬A→A.

As transcribed, I 4 is an instance of I 1 and the third formula of IV is not even identical; with the two answers the system is sound and does what the later pages ask of it.

The demand is that each formula be independent of the others [R055]; this is said to hold with one exception, I 2. The count is wrong: I 3 also depends on the others [R057, S04], for it follows from I 1, I 4 and V 1–3, and then so does I 2, so that both could be left out together.

[W] **A point no single page shows.** That I 2 is dependent holds for one form of V 2 only. With (A→¬A)→¬A, I 2 follows from the rest (c06) [R056]. With A→¬¬A it does not: the three-valued table 0, ½, 1 of page 029, with ¬A = 1−A, satisfies I 1, I 3, I 4, II, III, IV, contraposition, A→¬¬A and ¬¬A→A, and refutes I 2 (I recomputed this) [S05]. Pages 026–027 agree: the passage from A→¬¬A to (A→¬A)→¬A is made with I 2 (c07, page 027, r05). So "or also" on page 022 is harmless for what can be derived from all axioms, but not for the statement on independence made six rows later. The text does not remark on it.

### C3. The range of each group (pages 23–24)

[T] A proof is *normal* if it uses only premises and the inference schema, substitution having been done in the premises. If 𝔓₁,…,𝔓ₖ lead by the schema alone to the end formula 𝔈 [doubt Q7], then 𝔓₁→(𝔓₂→…→(𝔓ₖ→𝔈)) is an *eigentliche Implikationsformel*, a formula of implication proper (c06, page 023, r05–r14) [R058, S06]. The formulas derivable from I are exactly these [R059, R060], extended by substitution and by the omission of premises that are themselves such formulas (r15–r22 [doubt Q8] and a last line at the cut edge [doubt Q9]). Without the last line the class would be too small: ((A→A)→B)→B is derivable from I but would not belong to it. With it the characterisation is right. The text gives the start of the induction; [R] c06 supplies the rest. [W] It is the deduction theorem for implication, used here as a characterisation of a calculus.

[T] Adding II, III and IV gives no new formula in → alone (page 024, r05–r11) [R061]; V does, for instance Peirce's formula [R062]. [R] c06 gives a semantic proof by sets of formulas closed under inference. **The proof in the lecture, if there was one, must be on the held-back page 025.** [T] I–V yield all identical formulas (r13–r15; claimed) [R063]. A three-valued table shows that Peirce's formula and A∨(A→B) are not derivable from I–IV (r19–r28) [R064]. [R] The table announced for ~ is not given, but is forced.

### C4. Negation, conjunction, disjunction (pages 26–28)

[T] (¬A→¬B)→(B→A) alone gives all of V, on the basis of I (c07, page 026, r15–r33) [R067]. V 2 and A→¬¬A can be exchanged [R066, R068, S07] (pages 026–027; page 027 is an insertion). II 3 can be replaced by A→(B→A&B) [doubt Q10] [R070], and I 1 then becomes dispensable (page 028, r01–r08) [R071]. Two connectives which both satisfy III *in one calculus* are equivalent (r14–r22) [R073]: B→B∘C and C→B∘C give B∨C→B∘C, and conversely. Hence there cannot be a stronger "or" beside the given one [R074]. [W] The proviso "in one calculus" is essential and is written in the box at the margin: the schemata must admit formulas containing the other connective. Bernays knows that a connective is fixed by its rules only relative to a language. The table on page 041 shows the reverse side: with II 3 weakened, conjunction loses its hold on implication.

### C5. Independence of I 2, and finite tables (pages 29–30)

[T] Values from 0 to 1, distinguished value 0; A→B = max(B−A, 0) [doubt Q11], & = max, ∨ = min, ~ = |A−B|. Then all formulas of I–IV except I 2 always take the value 0, and the schema preserves this (c07, page 029) [R075]. III 3 is among the formulas tested [doubt Q12]. With the transcribed B for 0 not even A→A would take the value 0, and with the transcribed formula in r18 one axiom would be left untested; with the answers the independence proof is complete. Three values 0, ½, 1 are enough (c08, page 030, r01) [R076].

[T, without proof] No valuation with finitely many values characterises I–IV, or I–III, in the sense that exactly the derivable formulas always take the distinguished value (c08, page 030, r02–r05) [R077]. [R] c08 proves it by the disjunction of all equivalences Aᵢ~Aⱼ. [W] The best known publication is Gödel's of 1932. Here the claim is stated in the winter of 1929/30, and for the *positive* calculus. I regard this row group as one of the most notable of the manuscript; a look at the ink of r02–r05 for any trace of a reason would be worth while (open.md).

**Completeness in Post's sense [T, proof on the page]** (c08, page 030, r06–r18): if a formula that is not identical is added to the full system, every formula becomes derivable [R078, S08]. Take a conjunct of its normal form without opposite members; put for the unnegated variables one letter and for the negated ones its negation; a single variable becomes derivable. [W] Page 072, r05–r07 uses this result: in the propositional calculus there are only two classes of deductively equal formulas [R170]. Page 082, r06 then shows by contrast that the predicate calculus has many.

### C6. Axiom or rule for "and" and "or" (pages 40, r15–42, r19)

This stands between Hertz's theory and its supplement but belongs here. [T] May the third formulas of II and III be replaced by the rules "from 𝔄→𝔅 and 𝔄→ℭ infer 𝔄→𝔅&ℭ" and "from 𝔅→𝔄 and ℭ→𝔄 infer 𝔅∨ℭ→𝔄"?

* For ∨: **yes** (c10, page 041, r02) [R101, S14], by proving B∨C→{(B→A)→((C→A)→A)} and exchanging antecedents.
* For &: **no**. A rule with one more side premise would do (r03–r08) [R102]. That the simple one does not is shown by five values w, f, a, b, c: the lattice in which a, b, c lie side by side between f and w, with x→x = f→x = w and otherwise x→y = y (r15–r22). All of I, II 1, II 2, III keep the value w, both rules preserve it, but II 3 fails for A=w, B=a, C=b, and the distributive laws fail for a, b, c [R103]. I recomputed this table.
* It stays so if w and f are admitted as signs and a negation ¬a=b, ¬b=c, ¬c=a is added with the two laws A∨¬A and A&¬A→f (page 041, r23–page 042, r01) [R104].
* With V, II 3 becomes derivable (page 042, r02–r03) [R105].
* Without c the distributive laws hold, yet II 3 still fails (r04–r14) [R106]. This "shows itself" by the calculation that follows [doubt Q53]; as transcribed the sentence denies what the calculation proves.
* So "in this respect there is no duality" (r19) [R107].

[W] **A hidden presupposition.** The result needs group IV to be absent [S15]. c11 noticed that from I, II 1, 2, the simple rule and IV one obtains II 3: put C := (A~(A→B)). Then C yields A and B, and A→(B→C) by IV 3, so A→(B→A&B). I verified the derivation, and also that in the five-valued table no value for a~b satisfies IV. The equivalence sign thus contains a conjunction of implications in the strong sense. The text speaks of "the formulas I" on page 041, r02 and does not mention IV.

[R] A remark on Lewis closes the section: strict implication is ∼(p & −q), "impossible that p and not q", against the material −(p & −q) (page 042, r20–r24) [doubt Q54] [R108].

[W] The section is the clearest case of the theme *rule against formula*. An axiom of the form "if, if, then" says more than the rule, since the rule allows only one common antecedent. In the predicate calculus he again asks whether schemata may carry several antecedents (page 067, r01–r03), this time with a positive answer, because full conjunction allows importation and exportation. In part J the whole calculus is founded on reversible rules.

**Print.** Groups and discussion are those later in Hilbert and Bernays I (1934), § 3; there is also relation to Bernays's paper of 1926 on the propositional calculus of the *Principia*. The implication axioms resemble those of Hilbert's lectures of the 1920s.

## D. Hertz's systems of sentences (pages 31–40, r14; 43–44)

**Simple sentences [T]** (c08, page 031, r02–r16). Sentences a→b, the chain inference, closed systems. Claim: a finite closed system has different axiom systems if and only if it contains a cycle [R080, S09]. No proof. [R] c08 shows that the claim needs "independent" axiom systems, and that a cycle of two elements unconnected with anything else is an exception. Sharp form: more than one independent axiom system exists exactly if there is a cycle of three or more elements, or a cycle of two connected with a further element (tested on all systems up to four elements; not proved). [W] The page gives "axiomatisches System" as a bare term. Page 037, r17 speaks of an *independent* inabundant axiom system, so independence is not part of his word "Axiomsystem" as such. A second look at the row confirms that neither a definition nor the word "independent" is written there [answer Q50]. The gap is in the manuscript and not in its transcription.

**Complexes [T]** (page 031, r17–r29). Sentences (a₁…aₙ)→b; trivial sentences such as ab→a; the *immediate inference*, which adds a superfluous element to the antecedent [R081]; the *syllogism*, which replaces several elements of a major premise by the antecedents of minor premises [R082].

**Three eliminations [T]** by examples (c08, pages 032–033): the immediate inference, accessory elements, and trivial major premises can all be avoided [doubt Q51] or absorbed into the syllogism with the help of trivial minors [R084, R085, R086]. All minors can be given the same antecedent (c09, page 034) [R087]. The syllogism then decomposes into collecting (a common antecedent, a complex of consequents) and one chain.

**Place in the calculus [T]** (c09, page 035): every syllogism is represented by an *eigentliche* formula of implication [R089, S10]. [W] This links the two halves of the lecture's first third: Hertz's theory is the theory of the range of group I with conjunctive antecedents. For this reason the word in page 035, r04 must be the term of page 023, r14, which is used again in page 035, r24; the ink agrees [doubt Q13].

**Two normal forms of proof [T]** (c09, pages 036–037). Derived major premises can be eliminated, so that all majors are axioms [R090]; or all minors are axioms, which gives one linear chain [R091]. The second was present in the original *arrangement* of page 036 [doubt Q52]. The supplement on page 043 calls the two *Aristotelian* and *Goclenian* [R109, R110] and carries out the second on the example abcdghi→s [R111] (c11, pages 043–044; r11 and r20 completed by [doubt Q55]). [R] c09 proves the general claim for finite proofs.

**Abundance [T]** (page 037, r13–r24). A sentence is *abundant* [doubt Q14] if it comes from another sentence of the system by adding elements to the antecedent [R092]. Two theorems are stated without proof: an independent inabundant axiom system exists [R093, S12], and abundant sentences can be avoided in proofs of inabundant ones [R094]. [R] Proofs in c09, for systems with finitely many elements; the page does not state this condition, and the first example of page 038 shows that the first theorem needs it. Then: a dependent system A, B, … in which A follows from B [doubt Q15] can be made independent trivially, by A, A→B; the second axiom is abundant [R095, S13]. This needs two provisos which the page omits: A must not follow from the other axioms, nor B from them together with A. [W] So the point is that independence *without* restriction is cheap. The word is not "evident", which the transcription and c10 still have; the definition, the examples on pages 037–040 and the contrast with "logically self-evident" (page 031, r19) agree on "abundant", and so does the ink at all places compared. The direction "A from B" matters: only so does the replacement of B by A→B remove the dependence.

**Infinite systems [T]** (c10, pages 038–040). The closed system consists of a₀→a_k, a_{k+n}→a_k [doubt Q16], the trivial sentences *and* what the immediate inference gives [doubt Q17] [R096]. Generated by a₀→a_k and a_{k+1}→a_k [doubt Q18], it has no independent axiom system among its inabundant sentences: of the sentences a₀→a_k any one can be left out if later ones are kept [R097]. If abundant sentences are allowed, a₀…a_{k−1}→a_k does it. The independence proof is by a *model*: a sentence is read as a statement about sets of numbers, and for k=5 the set {0,1,2,3,4} satisfies all others, among them a₀…a_{k−1}→a_k for k = 1,…,4 [doubt Q19], but not a₀…a₄→a₅ (page 039, r01–r19) [R098]. As transcribed the page calls the same sentence satisfied and not satisfied; with the answer the independence proof goes through. A dyadic example from London follows (page 040, r01–r08) [R099]. Question: can an independent system always be obtained by giving up *abundance*? (r09–r14) [doubt Q20] [R100]. [R] It is the problem which Gentzen answered in 1932, as the readers recall. [W] That it is here a *question* helps to date the matter. I had expected the noun with the prefix "in-"; the ink has none, detached or joined. **The sentence as written does not fit the argument.** Page 038 has just shown a system that has no independent axioms as long as abundant ones are excluded; literally taken, the question would already be answered with no. What the examples give up is *in*abundance. I therefore take the word for a slip of the writer, or for a loose name of the whole requirement concerning abundance; it must not be corrected in the text.

## E. The syllogism in the propositional calculus (pages 44–51)

[T] Letters A, B, M stand for predicates of one unnamed subject; +(A) says "there is an A". The forms are A→B, A→¬B, +(A&B), +(A&¬B) (c11, page 046) [R113, R114]. **Page 045, held back, must contain what a predicate standing alone is to mean.** It is to be seen in each case whether a valid inference results [doubt Q56, open for the second verb]. 256 cases are reduced to 16 pairs of premises and these to six (c12, page 047) [R116]. Ten of the sixteen fall away. For the pairs he names, a middle term that is always fulfilled satisfies the premises, provided that A and B are not empty, which he does not say [S16]; the pair +(A&M), +(B&¬M) has a result, but not one of the wanted form. Two principal inferences remain, *barbara* and *darii* (page 048) [R117, S17]. He asks what *further* figures can be derived from them [doubt Q57]; as transcribed, with "not", the question contradicts the derivations that follow. From these 15 moods follow by substitution and conversion [R118, R119, R120, R121, R122, S18]; with existential import, Aristotle's 19 (pages 048–050) [R115, R123]. c12 confirmed the number by enumeration. Brentano's method, all universal judgments being negative existential ones, reduces everything to four rules (page 050, r25–page 051, r16) [R124, R125].

[T] The defect: the subject is not expressed, so relations between several objects cannot be stated (page 051, r18–r24). [W] That is the restriction announced on page 005. The two principal inferences are then the test pieces of every later method: derived in the predicate calculus on page 061, listed on page 078, and decided by the method for prefix ∀∃ (page 097, r12–r13, and page 098, r01–r07). Existential import is withdrawn on page 068, where only the non-empty domain is retained.

## F. Free variables with arguments (pages 51–57)

[T] As one passes from numbers to functions in algebra, one passes from A∨¬A to A(a)∨¬A(a) (c13, page 051, r25–r29, with the insertion of page 054, r14–r20). How the remark on mathematical notation in page 051, r28 distinguishes values and functions is open: the ink has the same word twice, not the transcribed one, but the readers differ about which [doubt Q58, open]. Nothing in the proofs depends on it. A, A(a), A(a,b) are different variables: the same letter with different numbers of places is not the same letter (page 052, r01–r04) [R127]. [W] The adjective is "other", not "lower" [doubt Q59]. Page 057 cites "S. 52" for this *distinction*, and page 081, r21 replaces "variables with different numbers of arguments by different variables". No ranking of variables occurs before page 114. c14 still speaks of lower and higher variables; c13, who saw the ink, is right.

[T] *Derived rules* are taken from identical formulas (page 053, r16–page 054, r12) [R130], among them the forming of the negation [doubt Q60]. He notes that this reverses the usual order: ordinarily the rule is first and a formula corresponds to it (page 054, r09–r12) [R131].

**Example of an elementary proof** (c14, pages 055–057). Betweenness, after Huntington: axioms A–D, 9, their simplified forms, and equality [R132, R133]. Theorem: Zw(a,b,c) & Zw(b,a,d) → Zw(c,a,d) [R134]. The proof first shows c≠d and then applies (9). c14 found a slight inaccuracy in the announced substitution (page 056, r19): exchange of c and d alone is not enough, a and b must be exchanged as well [S19]. [W] The example shows how far one gets with free variables only. Existence axioms are missing in it, and page 058 opens with just this deficiency.

## G. The predicate calculus (pages 58–82)

**Foundation [T]** (c14, page 058; c15, pages 059–062; survey c16, page 063). Free variables express a universal judgment that stands alone, but not one in the antecedent and not a negated one [doubt Q21] [R136]. As transcribed, the sentence only says that the universal judgment is missing, which is not true of free variables. Hence bound variables:

* (x)A(x)→A(a); rule: from 𝔄→𝔅(a) infer 𝔄→(x)𝔅(x) [R138, S20];
* A(a)→(Ex)A(x); rule: from 𝔅(a)→𝔄 infer (Ex)𝔅(x)→𝔄 [R142, S21]; the premises of both rules have the free variable a, also in the survey page 063, r08 [doubt Q23];
* a only at the place indicated; renaming; substitution without collisions [R140, R148].

The rule for (x) is justified by the analogy with conjunction, one antecedent and many consequents. It is the very schema of page 040, now for infinitely many members [W]. The condition on a is shown necessary by a derivation of 0=1 (c15, page 060, r10–r19) [R143, S22]; the example concerns only the case that a stands in the other member. That a must not remain in 𝔅 either is stated on page 063 and is also necessary. The line between 0=0 and (Ex)(x=0) is an inference stroke [doubt Q22]; read as a negation bar it would break the derivation, and with the stroke it goes through. *Barbara* and *darii* are derived on page 061 [R144, R145, S23], exchange of like quantifiers on page 062 [R147]. **The survey on page 063 lacks renaming; it is presumably on page 064, which is held back.**

**The letters a and x are not special [T]** (c16, page 066, r11–r25, continued on page 062, r13–r20). The schema holds with any other free variable and any other bound one [R154, S25]. The hypothesis, b only at its argument place, is written on page 066, r15 [doubt Q62]; without it page 062, r15 has nothing to refer to. Equality of formulas is used in the form: from 𝔄~𝔅 and 𝔄~ℭ follows 𝔅~ℭ (page 066, r06) [doubt Q61] [R152]. Formulas such as (x)𝔄(x)→𝔄(a) are taken from 𝔄(a)→𝔄(a) (page 067, r18) [doubt Q63] [R157]. [W] The continuation is confirmed by the letters c and 𝔅**, introduced only on page 066. The two passages must be printed together or linked.

**Non-empty domain [T]** (c17, page 068): (x)A(x)→(Ex)A(x) is derivable [R159]; so the calculus presupposes at least one thing. (A→(Ex)B(x))→(Ex)(A→B(x)) is derived [R161]. [W] The same presupposition carries K5 and K6 on page 073, k≥1 on page 082 and the first step of the decision method on page 093.

**Two relations between formulas [T].** 𝔄 is *transformable* (überführbar) into 𝔅 if 𝔄~𝔅 is derivable (c17, pages 070–071) [R167]. It is reflexive, symmetric, transitive, and preserved under all connectives and quantifiers, so a part of a formula may be replaced by one into which it is transformable [R168, S28] (page 071, r05–r08 omits this condition; page 065 has it). Signs may be prefixed on both sides of an implication [R165, R166]; the premise 𝔄(a)→𝔅(a) of this step stands in page 069, r20 [doubt Q24]. *Deduktionsgleich* means that each is derivable from the other (c18, page 072). They differ: A(a) and (x)A(x) are deductively equal but not transformable, and likewise A and ¬A (page 071, r15–r26) [R169, S29]. The cause is the presence of *free* variables, on which substitution and generalisation act (page 072, r01). [W] Three consequences run through the rest: a theorem follows from axioms exactly if the implication is derivable, *provided the axioms have no free variables* (page 090, r17–r18, and page 092, r17) [R214]; decision methods and Skolem's normal form need only deductive equality (pages 092–097); and page 118 removes the second notion altogether by binding the formula variables.

**The transformations [T]** (c18, pages 072–075), K1–K10 in notation.md: quantifiers across &, ∨, → [R171, R172, R173, R174, R175, R176, S30], distribution of (x) over & and (Ex) over ∨ [R178, R179, S31], negation. All are derived in the calculus, several twice, the second proof being chosen because it can be dualised [R164, S27]. The term for (Ex) is one and the same throughout, "Seinszeichen" [doubt Q64]. Two examples on page 075 are formulas missing in the transcription: ∃x∃y over a disjunction [R181], and ¬∀x∃y𝔄 ~ ∃x¬∃y𝔄 [doubt Q65] [R183]. **Prenex normal form** (c19, page 077), which is shown *not* to be unique by two ways of treating one example [R187]. Important formulas on pages 077–078 [R189, R190, R191, R194]; six rules on page 079 [R195]: binding; prefixing on both sides, whence transformations can be *carried out* behind quantifiers [doubt Q67]; exchange of like signs; distribution over members with separate variables; distribution over & and ∨; forming the negation [doubt Q66]. The claim that these rules bring every formula to the normal form needs renaming as well [R196, S32], which is not in the list; page 059 has it and page 077 uses it.

**Theories [T]** (c20, pages 080–081). Order is defined from addition, a<b as (Ex)(a+x=b), and transitivity is derived [R197]; commutativity is not needed. Irreflexivity is not derived and does not follow from these axioms: one thing with 0+0=0 satisfies them. Axioms of incidence geometry illustrate existence and uniqueness: any two points x, y have a line z with which both are incident (page 081, r14) [doubt Q25] [R198]. As transcribed the formula speaks of a point and a line and leaves z free. **Consistency of the calculus [T]** (page 081, r20–page 082, r04): delete all arguments and quantifiers; axioms and rules go over into identical formulas and rules of the propositional calculus, so 𝔄 and ¬𝔄 are not both derivable [R199]. Bernays adds that this has no great bearing: it amounts to a domain of one thing. [W] That comment is the hinge to part H: one thing is replaced by k things.

**Print.** Hilbert and Ackermann (1928), ch. III; Hilbert and Bernays I (1934), §§ 4–5, where the term *deduktionsgleich* and the distinction recur.

## H. Validity, decision, completeness (pages 82–103)

**k-zählig identisch [T]** (c20, pages 082–083; c21, page 084). Replace (x) by a conjunction over 1…k and (Ex) by a disjunction, and prime formulas by propositional variables. A formula is *k-zählig identisch* if the result is identical. (1) Every derivable formula is so for every k (page 084, r02–r06) [doubt Q26] [R202]; as transcribed *every* formula is so, which r07 and page 086 refute. (2) What holds for k+1 holds for k (r07–r20) [R203], by substituting the variable with index 1 for the one with the last index [doubt Q68]. **Page 085, held back, must state the formula with which the next pages deal.**

**The converse of (1) fails [T]** (c21, pages 086–088). The formula says, in substance: a relation that is irreflexive and transitive has a thing without successor [R205]. (3) It is k-zählig identisch for all k; the proof on page 086 is by the exhaustion of a finite set. (4) It is not derivable, for otherwise it would hold for < among the numbers, where its antecedent is *satisfied* [doubt Q69] and its consequent false (page 087) [R206]. [T] The underivability can also be shown without the "intuitive use" of the number series (page 088, r03–r05) [R208]; no proof follows. [R] This amounts to the consistency of "irreflexive, transitive, every thing has a successor". [W] It is a finitist demand, and it takes back nothing: the lecture had shown consistency only for calculi with finite models. The notes break off exactly at the first system without one. What is announced corresponds to a topic of Hilbert and Bernays I.

[W] From here "identical in the finite" and "derivable" are known to be different [R207], and the concept of *validity* (allgemeingültig) must be introduced with infinite domains. This is why pages 088–089 now explain logical functions and sets, with & as intersection, ∨ as union [R210], and why a remark on page 089, r13 says that "identical" here means: for all logical functions [doubt Q27, open: one group of signs before the last two words is read by one reader only]. The logical function is defined as a course of values, two-valued by stipulation: (x)Φ(x) has *one* determinate value (c21, page 088, r09–r16) [doubt Q70] [R209].

**Axiomatics as decision problem [T]** (c22, page 090). First question: is a theorem 𝔖 derivable from axioms 𝔄₁…𝔄ₖ? With closed axioms this is the derivability of 𝔄₁&…&𝔄ₖ→𝔖. Second: is this implication *valid* when the meaning of the basic *relations* is switched off [doubt Q71] and they are replaced by variables? Do the two coincide, are our rules complete? "Only tried out empirically" (r25–r26). 𝔉 is valid exactly if ¬𝔉 is not satisfiable [R211], the "dual relation" of page 092, r20; and axioms without free variables *can* always be put for the given ones (r17) [doubt Q72] [R215].

[W] The equality axioms on page 090, r06–r10 lack x=y→(x=z→y=z) [R213, S33], which he has on pages 055, 057 and 103; c22 shows that symmetry does not follow without it. Since "=" is there itself replaced by a variable, the omission is not harmless; but the other three lists show what he meant.

**Decidable cases [T].**

| prefix | criterion | place |
|---|---|---|
| ∀…∀ (n) | n-zählig identisch [R217, R218] | c22, page 092, r01–r05 and page 093, r01–r12 |
| ∃…∃ | 1-zählig identisch [R219] | page 093, r13–r23 |
| ∀…∀ (m) ∃…∃ | m-zählig identisch [R220] | c23, page 094 |
| one-place predicates | reduction to ∀…∀∃ [R226] | c23, page 097, r05–r24 |
| ∃∀ | Ackermann, see below [R230] | c24, page 101 |

In each of the first four the formula is not only decided but **derived** if it satisfies the criterion. [T] For the one-place calculus page 100 says so itself: it has been proved that every such formula identical in the finite is "even derivable". [W] It holds of the other three as well: for these classes the rules are proved complete. So page 090, r26 is answered piece by piece, and the general question of page 103 stands on a real basis. **Page 091, held back, lies between the question and the first case.**

[T, machine row] *The step from any domain to two things* (page 094, r02–r05). For m=2 he applies the formula to a domain of two things, "or to functions whose values do not change" when certain things are put for one another. I had supposed "all things except one". One reader sees instead "from the third on", the other cannot read it [answer Q73, open]. [W] The argument goes through on either reading, but by different ways. Functions blind to all things but one behave as on two things. Functions blind to differences among the things from the third on behave as on three; then the formula is 3-zählig identisch, and by the theorem of page 084 also 2-zählig. "From the *second* on" would give two things directly.

**Skolem normal form [T]** (c23, pages 095–097). Lemma: (x)(𝔄(x)→A(x))→(x)A(x) and (x)𝔄(x) are deductively equal, provided the letter A does not occur in 𝔄 [answer Q28] [R222]. One direction is substitution of 𝔄 for A, the other the inference (x)(𝔄→A) → ((x)𝔄→(x)A). With it every formula is brought to the form ∃…∃∀…∀ for provability [R224, S35], and dually to ∀…∀∃…∃ for satisfiability [R225]. [W] The proviso stands in the ink at the right of page 095, r06, seen by both readers. Without it the lemma is false; with it it holds. It takes on page 118, r17–r18 the shape of a bound variable, which can no longer clash.

**One-place calculus [T]** (page 097). Quantifiers can be driven inwards to elementary formulas, by *transformations* in the sense of page 071 [doubt Q75]; the conjunctive form consists of members with prefix ∀…∀∃. The restriction to one-place letters is not stated here, but on page 100 [S36]. A second look confirms that nothing of the kind is written on page 097, r05–r06 or at the edges [answer Q74]. [W] So it is an omission of the writer. c23 is right to miss it: the method fails for two-place letters, since quantifiers cannot then be separated.

**Löwenheim's theorem [T]** (c24, pages 098–100). For the example (x)(y)(z)(Eu)(Ev)𝔄 [doubt Q76]: if it is satisfiable in some domain, it is so in a finite or countable one [R228]. To each triple u, v are correlated by choice; triples are numbered; things get numbers in the order in which they are needed; the values of the original functions are carried over. If the correlation closes among 1…k, the formula is k-zählig satisfiable. [W] The word "identisch" in page 099, r20–r21 is a slip for "erfüllbar" [S37], since r17 has the correct phrase in the same argument. He uses choice openly, which is the older of Skolem's proofs, as far as I remember. For one-place predicates with k letters, 2ᵏ things are enough (page 100, r09 ff.) [R229].

**Ackermann [T]** (c24, page 101). If (Ex)(y)A(x,y) is valid for a domain of at least four things, then so is the formula obtained by striking all members with two different variables from the distinguished conjunctive form; this reduces the case to the one-place calculus [R230]. [R] c24 proves it and shows by computation that four is the exact bound [R231], using Bernays's own examples of r09 [doubt Q77] and r11. As transcribed, r08 ("with fewer than 4 this is no longer right") has an announced example without a formula; with (Ex)(y)(F(x,y)∨¬F(y,x)) it is proved. I confirmed the first example (true for one and two things, false for three) and the second up to three things.

**Identity [T]** (c24, page 101, r13–r17; c25, page 102). With identity one can count. The formula of r13, ∃x∃y(x≠y & ∀z(A(x)&A(y)→A(z))) [doubt Q77], is identical exactly for domains of at least two things; that of r14 for at most two [R232]. There is no brace dividing the sentence of r15 between them [answer Q78]. [W] I therefore change my view of it: he first wrote "identical for at least two" for r13, struck the last word, added r14 in square brackets and "and also at most two". The whole sentence then fits the *conjunction* of the two formulas, which is identical for exactly two things. An & between r13 and r14 would prove this; none is reported (questions_v2.tsv). For satisfiability identity can be eliminated by a predicate I(x,y) with the axioms of equality written out for the predicates that occur [R233]. Why not simply add the one axiom with a variable P(x)? The page leaves this as a question to the class (r11–r13) [R234]. [R] Under satisfiability P is itself chosen, so a trivial P would do. [W] Page 116 gives in effect the full answer: what is wanted is "for *all* P", and this can only be said with a bound formula variable.

**Categorical, complete [T]** (c25, page 102, r14–page 103, r06). An axiom system is called categorical if of 𝔉 and ¬𝔉 only one is satisfiable together with it, the basic predicates being left variable [doubt Q29] [R235]; the second half of the disjunction, "or 𝔄&¬𝔉 is not satisfiable", stands at the cut edge [doubt Q30]. Without it the definition is a fragment. [R] This is not isomorphism of models but what Fraenkel and Carnap called non-forkability. [T] Then: is every formula valid in this sense provable? Open [R236]. [W] A comparison with Gödel's work: the dissertation was completed in 1929 and printed in 1930. The lecture shows no knowledge of its result on page 090, page 103 or page 120.

## I. Set theory (pages 103–112)

**First version [T]** (c25, pages 103–105; c26, pages 106–108, r04). ε and =; separation, stated *with a formula variable*; intersection proved from it [R237]; pair and adjunction; infinity; numbers as 0, (0), ((0)), … [R238, S38]; the set 𝔇 of numbers as intersection of all sets with the property 𝔈 [R239]; induction (page 104, r19–r23) [R240, S39], by the remark that the set of the numbers with the property A *has* the property 𝔈 and so contains 𝔇 [doubt Q31]; as transcribed, "replaces", the proof does not go through; every number differs from its successor [R241]; ordered pairs by a basic relation Φ(a,b,c) [R243, S41]; functions as sets of pairs [R244, S42]. **Recursion theorem** (page 106) [R246]: statement complete, proof by reference to Dedekind; [R] complete proof in c26. For the sum one takes z=(y) as the condition 𝔄(x,y,z) (page 107, r03) [doubt Q79] [R247]. Sum, product, order, fractions, Dedekind cut (page 107) [R248, R249], replacement (page 108, r01–r04) [R250, S44].

[W] The proof of induction and the recursion theorem rest on one idea, intersection of all sets closed under a step. It returns twice without sets: for the number concept on page 117 and for the general chain on page 125. The lecture thereby shows the same construction once in an axiomatic set theory of the first stage and once in pure logic of the second.

**"First stage": my earlier argument is withdrawn.** Page 108, r07–r08 announces a "reduction". In the first version I held that the wording was "*on* the first stage", as transcribed, and argued against c26 and c27. Both readers of the ink find "reduction *to* the first stage" [doubt Q32]. My argument was also weak in itself. I had said that the note "Axiome erster Stufe!" on page 104, r12 stands beside axioms with a free formula variable. It stands directly after the axiom of infinity, which has none.

[W] The apparent contradiction with page 120, r04–r05, where first-stage formulas have free formula variables, can be resolved from the lecture itself. For a formula that is to be *proved*, a free variable A means "valid for every A", and such formulas belong to the first stage. An *axiom* with a free A is a premise. By the rules of page 114 it is interderivable with its closure by (X), and so says as much as a sentence of the second stage. Separation and replacement in the first version are premises of this kind. To get rid of their variable, by putting Γ-things in its place, is then truly a reduction to the first stage. With the answer the heading says what pages 108–112 do, and this step now goes through. It rests on one word ending and one small article, and so on the weaker kind of answer.

**Second version [T]** (c26, pages 108–109; c27, pages 110–112). Three sorts: *A-things* (sets that are things), *B-things* (pairs), *Γ-things* ("Mengen", today classes). Three basic relations: ε with identity; Φ(x,y,z), z is the pair of x and y; η, the "proper" element relation to Γ-things. Each is named beside the heading of its group [doubt Q80]. Groups: I sets (0, adjunction, union, power set, infinity) [R251]; II pairs; III construction of Γ-things [R252, R253] (unit class, Boolean operations, identity, ε, domain and converse, product, re-bracketing, choice); IV the link: a Γ-thing whose members lie in a set belongs to a set (separation) [R254], and the range of a single-valued Γ-thing whose domain is a set belongs to a set (replacement) [R255, S45].

[T] **Supplements** (page 111, r18–page 112, r11): the pair as the set {{x},{0,{y}}} [R256]; identity by extensionality [R257]; union, range and two further axioms made redundant [R258]. [W] So the lecture contains two states of the system. Page 108 itself points ahead to page 111 as the improvement. They should be edited as two states and not harmonised.

[R] c27: replacement (IV 2) taken literally with pairs as separate things would produce a set containing a pair, against group I. The clause "second members are sets" is missing. [W] It is a real omission, and supplement 1 heals it, since pairs then are sets. Whether that was the motive cannot be seen.

[T] Von Neumann's axiom (foundation) and two definitions of the ordinals, one without and one with it (page 112, r12–r20) [R259]. The clause that defines a transitive set, with every element c it has the elements of c *as elements*, is complete only by [doubt Q81]. [R] c27 proves that they are right.

**Print.** This is, seven years earlier, the system of Bernays, "A System of Axiomatic Set Theory" (from 1937). The later group III lacks the pairs as a sort, as already proposed on page 111. That the system is present in a lecture of 1929/30 is known from Bernays's own later remark, as I remember; here is the evidence in detail.

## J. The second stage (pages 114–125)

**Page 113, held back, must introduce bound formula variables** and perhaps the lemma cited on page 115, r17.

**Rules [T]** (c27, page 114). (x)A(x)→A(a) cannot be copied, for then a formula variable would have to stand as an argument. Instead there is a rule in both directions: from 𝔄→𝔅(A) [doubt Q33] to 𝔄→(X)𝔅(X), A occurring nowhere else, and back; likewise for (EX) [R260]. From (X)𝔄(X)→(X)𝔄(X) one then gets (X)𝔄(X)→𝔄(A) [R261]. The transcription lacks the premise of the rule; with the answer the rule is complete. [R] With substitution for free formula variables this contains full comprehension; the page does not say so. [W] The remark on page 116, r20, "content unsatisfactory in such definitions … totality of logical functions", shows that he saw the impredicativity.

Page 115 repeats the rules of page 079 [R262, S46], adds exchange with individual quantifiers [R263, S47], and says "our earlier lemma holds again" [R264]. [W] Most probably Skolem's lemma: it is the only one so called (page 098, r08), and page 118, r17–r18 gives it in the new form. No page number or name stands beside the words [answer Q82], so this remains an inference; page 113 could overturn it.

**What can now be defined [T].**

1. *Identity*: (X)(X(a)→X(b)); reflexivity, substitution and the equivalence with = are proved (c28, page 116) [R265, R266].
2. *Number*: Z(a), "being a number" [doubt Q34], a has every property that belongs to the first thing and passes to successors; induction and Z(a)&Sq(a,b)→Z(b) (page 117) [R267, R268]. Neither uniqueness of the first element nor Peano's axioms are assumed in full.
3. *Validity and satisfiability*: 𝔉(A,B) valid becomes (X)(Y)𝔉(X,Y), satisfiable (EX)(EY)𝔉(X,Y) [R269], so that both are formulas that may be *provable* (page 118). Provability takes the place of satisfiability but does not mean the same: a formula that is satisfiable only in domains of two or more things gives an unprovable one. Deductive equality becomes equivalence and can be dispensed with [R270] (r12–r18; example page 119, r02–r14: (X)(Ex)X(x) and (X)(x)X(x), that is, the contradiction, are equivalent) [R273]. In this proof the contradiction is A(x)&¬A(x) in both rows [doubt Q35]; with the transcribed ∨ the last implication would make the calculus inconsistent, with & the proof goes through. The general statement on the replacement cannot be one formula; it is expressed "from case to case" with a given 𝔄 (page 119, r21–r22) [doubt Q83], because there are no variables for functions of predicates.
4. *Infinity* (c29, page 120, r09–r15): D1, there is an irreflexive transitive relation in which everything has a successor; D2 [R277], there is a one-to-one mapping on a proper part [R278].
5. *Countability*. On page 120, r16–r17 the sign (Ex) has no bracket of its own and binds the first thing in one member only [answer Q85]; the induction in the last member is not tied to it. This is no error of content: if induction holds from some thing, that thing is of itself the one without predecessor, so the formula says the same as the later one. What the abbreviated row lacks is only the mention of a start; induction from *every* thing would be contradictory [S50]. On page 121, r20–r22 a curly bracket after (Ex) runs to the end. In the first version its closing sign was reported as unwritten. It is there, visible from the back of the leaf [answer Q87]. **So page 121 goes through as written [R281]:** first element, successor and induction speak of the same x. It makes the start explicit and corrects no error. Only a last bracket for (EY) is missing.
   *Equivalence of two sets* is to be given "as a formula" for their predicates (page 120, r18) [doubt Q84]; it is not written there. *Function* [R283]; *existence of the sum* [doubt Q86] [R284] as a formula to be proved (page 121, r12–r16).
6. *Order* and at most countable order (page 122) [R286, S53]; order, cut, continuity (c30, pages 122–124) [R291, S54]; *chain* and, "herewith" [doubt Q90], "at most countable" (page 125) [R292, R293]. Relations of predicates on page 123 [R288]: converse A(x,y)~B(y,x), a two-place predicate that depends on x only, B(x,y)~A(x), and the sign for "A is a function" [doubt Q88].

[W] **The completeness question a last time** (page 120, r04–r08): if a first-stage formula with free formula variables is provable on the second stage, is it already provable on the first? [R276] This is the question of page 103 with "valid" replaced by "provable on the second stage", a purely formal question. The word before "free" in r05 is struck out [doubt Q36]. "With *no* free formula variables", as the transcription supposes, would exclude just the formulas in question; with the cancellation the question makes sense. One reader sees under the strokes not a negation but the beginning of the following noun: then the writer only inserted the forgotten adjective. The answer is yes, by Gödel's theorem and the soundness of the second stage [R, c29].

[W] **Infinity without identity: a disagreement between two readers settled.** c30 (page 124) reports that page 120 had transitivity where one-to-oneness was announced, and that page 124 improves on it. c29, who saw page 120, and now two further readers [doubt Q37] read there W: Y(x,u) & Y(y,u) & Y(v,x) → Y(v,y), and this is the clause that page 124, r14–r17 states with the explanation "the demand can be weakened [doubt Q89] so that it can be expressed without identity [R279]". The mathematics decides against transitivity, as transcribed. The formula with transitivity is satisfied by two things with Y(1,2), Y(2,2); I found 2, 33 and 804 such relations on domains of two, three and four things, but none with W. So the identity-free definition stands complete on page 120, and page 124 comments on it.

[T] Page 121 announces the equivalence of the definitions of infinity [R280]. The footnote on page 124 gives D2⇒D1: it is Dedekind's introduction of "<" by chains [S55]. [R] The converse needs dependent choice; the page does not mention it. [W] D1 is the negation, with bound relation, of the formula of page 086. The formula that separated "identical in the finite" from "derivable" has become the definition of infinity.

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
| 022 r14 with r18–r21 [S05] | "or also A→¬¬A" beside the claim of dependence of I 2 | real, a looseness; see C2 |
| 022 r20 [S04] | only one dependence claimed | wrong: I 3 depends as well; see C2 |
| 030 r13 [S08] | 𝔉 for the normal form 𝔑 | real |
| 031 r13–r16 [S09] | independence and the exception of isolated 2-cycles not mentioned | omission in the manuscript [answer Q50] |
| 035 r20 [S10] | 7, 8, 9 for 6, 7, 8 | real |
| 040 r12 | "Abundanz" where inabundance is given up | probable slip: the ink has no prefix [doubt Q20] |
| 041–042 [S15] | absence of group IV not stated | omission of substance |
| 048 r18 [S17] | sign + missing | real; pages 048 r14–r16, 050 |
| 056 r19 [S19] | second exchange (a, b) not mentioned | harmless |
| 060 r06 [S21] | "all-sign" for existence sign | real |
| 060 r13–r15 [S22] | 0 and 1 interchanged in the note of the substitution | real, harmless |
| 071 r26 [S29] | bar on the wrong letter | real; r25 has the other direction |
| 090 r06–r10 [S33] | third equality axiom missing | omission; pages 055, 057, 103 have it |
| 097 r05 [S36] | restriction to one-place letters not stated | omission, confirmed [answer Q74]; page 100 has it |
| 099 r21 [S37] | "identisch" for "erfüllbar" | real; r17 |
| 104 r10 [S38] | y ε z for z ε y in the axiom of infinity | real; pages 108–109 correct |
| 105 r05 [R242, S40] | "every number has a predecessor", without excepting 0 | omission |
| 105 r12 [S41] | b=c for b=e | real; page 109 correct |
| 108 r03 [S44] | bracket after (z) | real, and not harmless: as bracketed the axiom is contradictory; (z) must reach over the whole equivalence |
| 111 (IV 2) [S45] | second members must be sets | omission, removed by supplement 1 |
| 115 r06 [S46] | a bare variable where the first conjunct should stand | real; r05 announces what is meant |
| 115 r14 [S47] | a bracket | trivial |
| 120 r16–r17 [S50] | the start of the induction is not named | an abbreviation, no error of content [answer Q85]; explicit on page 121 [answer Q87] |
| 121 r22 [S53] | no bracket closing (EY) | trivial [answer Q87] |
| 124 r01 [S54] | lone "&": connexity left out of "Ordnung" | intended change: it stands in the cut, r02–r08 |

Added by the calculation (formulas in the syntax of the checker; full list in slips.tsv):

| place | what stands there | kind; what would be right |
|---|---|---|
| 015 r03.1, r06.6 [S01] | the coefficients of the eight members are lettered from alpha to zeta (the sixth letter) | slip of the pen; eight letters, alpha to theta; harmless |
| 019 r05-r06 [S02] | the letter U is used for the new variable of G although the F of p. 17 already contains a variable U; taken as one variable, G = ((C->(D->C))->(F->V))->(U->V) is identical for arbitrary parts of F and yields nothing | slip of the pen; another letter for one of the two; his own condition (U not in F) demands it |
| 020 r13.4-r13.6 [S03] | replacement of A <-> B by A | struck by the writer himself; the line breaks off; no replacement is asserted |
| 023 r16.1 [S06] | P1->(P2->...->(Pk->Ph) with three opening and one closing bracket | slip of the pen; two closing brackets more; grouping as in r13 |
| 027 r05.1 [S07] | A->(A->B)->(A->~B), without outer bracket and without a bar over the first B | slip of the pen; (A->(A->~B))->(A->~B), an instance of I 2 |
| 035 r26 [S11] | P1->(P2->(P3->P4)), refuted by a valuation | struck by the writer himself; with the conclusion K added: r24 |
| 037 r17 [S12] | there is an independent axiom system without abundant sentences | unstated condition; for closed systems with finitely many elements; the first example of p. 38 has none |
| 037 r20-r24 [S13] | if A is derivable from B, the axioms A, B can be replaced by the independent A, A -> B | unstated condition; A must not follow from the other axioms, nor B from them with A; if A and B are equivalent the new pair is dependent |
| 040 r25.5 [S14] | a round bracket too many before the brace (four opening, five closing) | slip of the pen; (B\|C)->((B->A)->((C->A)->A)) |
| 047 r20.7 [S16] | if M holds of everything the four forms A \| M, +(B & M), +(A & M) hold | unstated condition; for the forms with + also A and B must not be empty; the consequence he draws is right |
| 049 r20-r21 [S18] | in figure II S and P must not be exchanged since no sentence of the four forms would result | step does not follow; for the general mood the exchange gives P -> ~S, a sentence of the forms and the mood eae already found; the reason holds if S is exchanged with ~P |
| 058 r24 [S20] | schema from A -> B(a) to A -> all x. B(x) without a condition | unstated condition; a must not occur in A, nor remain in B |
| 061 r16.1 [S23] | an opening bracket before the last x is missing | slip of the pen; C(x) |
| 066 r22 [S24] | A -> all x. B(x) directly from the preceding row | struck by the writer himself; fails when x is already bound inside B; the exchange of x and y must come first |
| 066 r24.7-r24.11 [S25] | "then x occurs in B*", where the sentence breaks off | slip of the pen; then x does not occur in it |
| 068 r08.3 [S26] | a formula ending in ex x. B(x) is to picture the inference to "some A is B" | slip of the pen; ex x. (A(x) & B(x)), or ex x. A(x) as an equivalent under the premise |
| 069 r18-r21 [S27] | duality: exchange the sides of the implication and the two quantifiers | unstated condition; in formulas with & and \| these two must be exchanged as well |
| 071 r05-r08 [S28] | if B is put for A everywhere in S, the result is transformable into S | unstated condition; if A is transformable into B; already S = A refutes it otherwise |
| 072 r25.1, r26.1 [S30] | ((all x. A(x)) -> B) -> (A(a) & B) if read from the left; the rows have no bracket after the first arrow | slip of the pen; (all x. A(x)) -> (B -> (A(a) & B)) |
| 074 r23.1 [S31] | the same omission of brackets | slip of the pen; (all x. B(x)) -> ((all x. A(x)) -> all x. (A(x) & B(x))) |
| 079 r17 [S32] | with the six rules every formula can be brought to normal form | unstated condition; renaming of bound variables is needed as well: (all x. A(x)) \| (all x. B(x)) has no form with one letter |
| 094 r11.1, r12.1 [S34] | a comma is missing in the middle member of each row | slip of the pen; five arguments |
| 096 r17.1 [S35] | the bracket stands before the letter A instead of after it | slip of the pen; A(x,y,u1,v1) |
| 104 r18-r20 [S39] | the bracket opened before A(x) is not closed | slip of the pen; closed after A(y) |
| 105 r18.1 [S42] | (ex v. ex y. F(u,v,y)) & B(y): y is not bound in the second member | slip of the pen; ex v. ex y. (F(u,v,y) & B(y)) |
| 106 r04-r06 [S43] | two definitions of the value are given as equivalent | unstated condition; only for x in the domain; outside it the second holds of every y |
| 119 r01 (left) [S48] | A -> (A & B) | struck by the writer himself; the way over bound formula variables, r02-r10 |
| 119 r12.1 [S49] | a provable disjunction followed by an arrow | struck by the writer himself; a disjunction with the second member, r13 |
| 121 r04-r06 [S51] | every irreflexive relation is contained in an irreflexive transitive one | struck by the writer himself; false for a <-> b in a cycle of two; cycles would have to be excluded |
| 121 r18-r19 [S52] | a definition of finiteness that is true in every domain (put X for Y) | struck by the writer himself; no change of one sign helps |
| 124 r18-r23 [S55] | the second definition of infinity leads to the first by Dedekind's order | unstated condition; the order must be completed for the things outside the chain of the first thing, e.g. by placing them below it |

Not slips, though the transcription suggests errors: pages 016 r10, 021 r01, 022 r05 and r12, 029 r09, 058 r01–r03, 081 r14, 084 r05, 119 r11 and r14, 120 r05 and r14. In all these places the readers of the ink, now also those of round 1, report a correct text, and the rest of the lecture agrees with them (Q3–Q6, Q11, Q21, Q25, Q26, Q35–Q37). These are doubts about the transcription, not corrections of it.

## What the calculation changed

Most of the account stands. The lecture is sound to a degree that its transcription hides: nearly every failure as typed goes away with a sign that is in the ink. Fifty-five faults remain on the paper, seven of them struck out by the writer himself. None of them destroys a main result.

**Where the account was wrong.** On page 22 two axioms are dependent, not one [S04]. Irreflexivity of "less" is not derived on pages 80–81 and does not follow. The example of page 93, r07–r12 belongs to the case of all-signs, not of existence signs. The formula for countability on page 120 has no error of content: a thing from which induction reaches everything is of itself the first [S50]. In the triangle example of pages 13–14 the inference holds as transcribed; its premise does not.

**Where it said too much.** One axiom yields any finite number of formulas, but not every such system yields the axiom. The long formula of page 16 has the form given on page 19 only outwardly. The theorems on abundance need finitely many elements, and the trivial independence needs two provisos [S12, S13]. The replacement of page 71 and the normal form of page 79 need a condition and a further rule [S28, S32].

**What is new.** The completeness of groups I–V, which three units could not check, follows from the derivations of c06 [R063]; the page only claims it. The cycle theorem of page 31 has a sharp form without exception up to four elements [R080]. The definition of "at most countable" on page 125 is satisfied in every finite domain, that of "countable" on page 121 in none [R281, R293]. The axiom of replacement on page 108 is contradictory as bracketed [S44], and the axiom of infinity on page 104 as written has no model [S38].

**What the calculation could not do.** Completeness of the predicate calculus, conservativity of the second stage and the equivalence of the two definitions of infinity lie outside a finite computation. Many general statements were only tested on small domains; results.tsv says which were proved by a reader. What depends on pages 25, 45, 64, 85, 91 and 113 stays conditional. Repairs that rest on the ink remain doubts about the transcription until an expert has confirmed them.
