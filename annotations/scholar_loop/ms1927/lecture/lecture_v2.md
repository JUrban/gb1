# The lecture of 1927 as one argument

**How to read this.** *Text*: stated in the notebook. *Reader*: reconstructed by the reader of the unit named. *Inference*: mine, from the whole. References are to unit, folder page and step in the `argument.md` of that page. "ms 52" is the writer's own page number; the table is in `order.tsv`. I have seen no photographs. Statements about published work come from the readers' memory and mine; nothing was looked up.

*Second version.* Passages changed after the first round of answers from the ink end with the number of the question, for example [Q4]; see `revision.tsv`. Questions still open have not changed the text.

The notebook has 108 numbered leaves, and with the leaves set in the right order none is missing. One earlier version of ms 33 survives (page 029, probably continued on the loose sheet of page 030).

## Overview

*Inference.* The lecture is a single argument in five moves.

1. The usual axioms of number theory and analysis are set out and shown to be enough (ms 1–19).
2. Three attempts to do without the assumption of a system satisfying them all fail: figures and intuition, logic, set theory (ms 20–52).
3. A narrower, "finite" way of reasoning needs no such assumption, but it is too narrow for analysis (ms 53–67).
4. So the task changes. One no longer exhibits a system; one shows, in finite reasoning, that formalised proofs never lead to a contradiction (ms 68–73).
5. Logic and number theory are formalised, and the consistency proof is carried as far as it goes (ms 74–108).

The introduction announces this plan itself: part I is axiomatics, its replacement by an "intuitive" foundation (so the page calls it), criticism of it and the finite standpoint [Q19]; part II is the construction with the consistency proofs, in stages (*text*, d02, page 004, S3–S7).

## 1. Introduction (ms 1–4; pages 001–004)

*Text.* The new foundation does not arise from doubt about mathematical practice, where inference is sharp and teachable. It concerns the methods of inference as a question of principle (d01, page 001, S1–S3). Dedekind and Frege wanted to derive number theory from logic. Contradictions forced a retreat: from Dedekind's theory came Zermelo's axioms, from Frege's that of Russell and Whitehead, and the derivation from logic was given up (d01, page 001, S4–S6; page 002, S1–S2). One party now rejects whatever is not evident finitely; the other sees no point in marking off finite inference. Hilbert's foundation is a settlement between them (d01, page 003, S1–S6). A second motive is the tendency of axiomatics itself (S7).

*Used later.* The "settlement" is made precise in sections 5 and 6: the finite party supplies the method, the other party the object.

## 2. The axiomatic foundation (ms 5–19; pages 005–019)

**Number theory.** *Text.* The basic relation is that of a number to the next. Four axioms: exactly one successor; exactly one number that is no successor; different numbers have different successors; complete induction (d02, page 005, S6). Small models show what each excludes (d02, page 006, S1–S5). From them come recursive definition, sum and product, the order, and the least number of a non-empty set (d02, page 006, S6–S14; d03, page 007, S2–S7).

The argument for recursion (page 006, S8–S10) shows that a+n is determined for each n. *Inference:* it does not show that there is a function. The lecture itself draws this distinction 50 leaves later (n09, page 056, S8) and again on page 083, and returns to it in its last proof.

**Order first.** *Text.* One may instead start from < with five axioms, among them the least number as an axiom (d03, page 008, S1). This is not idle: page 085, S8 refers back to it, and it is the germ of the least-number ε.

*Text.* A bracket adds that the third of these axioms, that there is no last element, holds for every *infinite* ordered set (page 008, S4). The page has it so, and the word is certain. It is false: the numbers in their order, followed by one more thing, are infinite and have a last element. *Inference:* the writer may have meant sets without a last element, or have had only the number series in mind. Nothing later rests on the remark. [Q11]

**Magnitudes.** *Text.* The natural way to analysis is a theory of magnitudes with addition as the one basic operation (d03, page 009, S1–S4). Axioms 1–5 are followed by Dedekind's cut axiom (S13). This splits, after Hilbert, into Archimedes and completeness (d03, page 010, S1–S5), and completeness splits again into divisibility and cuts among commensurable magnitudes (page 010, S6–S7; h01, page 012, S2). *Reader (d03):* the second splitting goes beyond Hilbert's *Grundlagen der Geometrie*.

**Normal sets.** *Text.* If a unit is fixed, a magnitude is determined by the pairs (p,m) with p·α/m below it. A set of pairs is *normal* if it has at least one pair, not all pairs, no greatest pair, and with each pair every smaller one (h01, page 012, S4). Magnitudes and normal sets correspond one to one (S5–S8); the normal set is the measure. This is Dedekind's cut, reached from the theory of proportions. Sum, product and order are then defined on normal sets alone (h01, page 013, S2–S4).

*Reader (h01):* read literally, the formulas for sum and product give too few pairs, unless equal fractions are identified. The repair is easy, but it is needed: page 025, S5 relies on just this direct definition for the reals. The notebook does not make the repair: neither page 012 nor the struck remark on page 013 says that equal pairs count as the same. *Inference:* page 012, S1 does define when a pair is *called equal* to another, and the writer may have taken this as leave to put one for the other. [Q13]

**Axioms for positive reals.** *Text.* Seven axioms: laws of calculation, order, unit, division, Archimedes, and existence of a real for each normal set (h01, page 013, S8–S13; h02, page 014, S1, S3). They may stand on their own; conversely the considerations above reduce them to a deeper layer (h02, page 014, S6–S7). Other representations follow: fundamental sequences, decimal and dyadic fractions (h02, pages 015–016). Compared formally, a real is a function with values 0 and 1 of two variables, a sequence of pairs, or a function of one variable (page 016, S10; n01, page 017, S1–S2).

**The least upper bound.** *Text.* Every bounded set of reals has a least upper bound; the theorem is given for sets and for predicates (n01, page 017, S4–S6). Three proofs: by axiom 7; more simply, as the union of the normal sets; by dyadic fractions, digit by digit (n01, page 018, S1–S7). How the digit rule can be brought into the form of a recursion is postponed (S8). The theorem is the basis of the existence theorems of analysis (n01, page 019, S1).

*Inference.* Two of these proofs are the hinges of the next part. The union becomes the formula V on page 050; the digit rule becomes Weyl's circle on pages 027–028. The postponed question is never taken up under that name. The function β on pages 080–081, which gives 0 or 1 according as a statement holds, is the tool that answers it.

## 3. Without axioms, by intuition (ms 20–31; pages 020–032)

*Text.* The axiomatic foundation starts from an assumed system of things and leaves open whether there can be one (h03, page 020, S3–S4). Could one say what the system is? Take the figure 1 and the operation of putting another 1 behind (page 020, S9; page 021, S1–S2). The axioms then seem evident.

For a single numeral, that is right. An insertion for this place shows why induction holds for a *given* numeral, since it was built by appending 1, and why the number of a given collection does not depend on the order of counting (n04, page 031, S2–S9; page 032, S1–S5). The proof stops one sentence short of its conclusion (n04, page 032, S6).

But the completed series is not reached. It must be added as a postulate (h03, page 021, S6–S8). It is used wherever one says that there is a number with a property (S9–S10), even in the statement that a set of numbers is empty or has a member (S11; n02, page 022, S1–S4). Lines, motions and tones do not provide it: not physically, and doubtfully even for pure intuition (n02, pages 022–024). An appeal to axiomatic geometry would be circular (n02, page 025, S1).

*Text.* For the reals the same happens in a stronger form. Now the totality of all divisions of the number series must be thought of as definite (n03, page 026, S6–S9). The postulate is that the *subsets* of the numbers form a system of mathematical things (n03, page 027, S2). Can it be made clear by saying that every dyadic fraction has a law? Then the rule for the upper bound contains the condition that a law of a certain kind exists; so it is itself no law of the admitted sort (n03, page 027, S7–S10; page 028, S1–S3). This is Weyl's *circulus vitiosus* (S4). It affects only the attempt to make the postulate evident (S5).

*Inference.* This limitation governs all that follows. The lecture does not call the theorem of the upper bound faulty. It says that intuition does not justify its presupposition. The two postulates are named together on page 052, S3, where one axiom system is to contain both.

## 4. Without axioms, by logic and by sets (ms 31–52; pages 033–055 and 108)

**Dedekind and Frege.** *Text.* The system might be found among abstract concepts, that is, in logic (n04, page 033, S1–S3). Dedekind: a system is infinite if it maps one-one onto a proper part; the chain of a suitable element is the number series (n04, page 033, S5–S6; n05, page 034, S2–S8). The existence of an infinite system rests on the totality of objects of thought (S10–S13). Frege: number is said of a concept; equinumerosity is prior to number; the number of B is the extension of "equinumerous with B" (n05, page 035, S3–S10; page 036, S1). The ancestral of "next number" gives finite number and makes induction nearly a tautology (n05, page 037, S1–S3, S8). That every number has a successor is stated without the proof (S4). The two definitions are compared: Frege's Φ corresponds to Dedekind's chain (S9–S10).

**The contradictions.** *Text.* If the infinite can be drawn from mere thought, the procedure can be repeated beyond every number (n05, page 038, S7). With Cantor's theorem, the union V of representatives of all numbers gives the contradiction (n06, page 039, S2, S7–S8; page 040, S1–S3). Dedekind's totality falls in the same way (page 040, S6–S9). Following Cantor's proof leads to Russell's set and to the three assumptions that produce it (n06, page 041, S1–S4). A joke makes this vivid: clubs whose honorary members need not belong to them (S5–S9).

**Sets as a way of speaking.** *Text.* After Russell, a set is only a dependent part of a statement (n06, page 042, S4–S8). Passing from a property to its set expresses an *invariance*: the statement stays true if the property is replaced by an equivalent one (n07, page 043, S1–S3). The comparison is with differentials (S4–S5). Predicates are mutilated statements. If one takes all of logic as an existing realm, one makes the mistake of thinking that the parts of a segment are there before the division (n07, page 044, S5–S9). If predicates are formal constructions, they stand on a level with numerals, and nothing is gained (n07, page 045, S1–S6).

**The logical notation and its limit.** *Text.* The signs of logic are introduced, and one asks whether analysis can be built on number theory by logical formation of predicates (n07, page 045, S7–S13; page 046; page 047, S1–S7). A real is a relation R with S(R), a set of reals a predicate P of relations. The upper bound is

V(x,y): (ER)(P(R) & S(R) & R(x,y)) (n08, page 050, S4–S13).

This does not belong to the relations that had been formed, however the boundary is drawn (S14; page 051, S1). *Inference:* it is the circle of page 028 once more, now readable from a formula, since a quantifier ranges over the totality to which the defined thing should belong.

Russell's axiom of reducibility either is not to be expected true, or puts into the basic domain the very manifold that was to be derived (n08, page 051, S3–S10). *Text:* so the logical foundation gives no more than the axiomatic one (page 052, S1).

Before this, the text notes that recursions do not fit the formalism directly (page 050, S1–S2). A note begun at the foot of page 055 and ended at the head of page 108 says which recursions are meant (n21, page 108, S1). Two readers judged this line differently (see `notation.md`, 5.2).

**Zermelo's system.** *Text.* What remains is a gain in method: one axiom system can cover both postulates (n08, page 052, S2–S3). Two restrictions are named, and are said to be enough to avoid the paradoxes (S6–S7; page 053, S1–S2). *Inference:* "enough" is an expectation; at this point the lecture has no means to prove it. The axioms: extensionality, a first thing, adjunction of one element, separation, union, power set, infinity, choice (n08, page 053, S11–S17; n09, page 054, S1–S10).

*Text.* After the axiom of infinity the page says that the foundation of analysis then results from axioms 2), 3) and 4), that is from separation, union and power set (n09, page 054, S5). It names these three singly and does not name 5). *Inference:* alone they do not suffice, for they give no infinite set. The sentence comes directly after axiom 5, so the writer may take infinity as given and list only what has to be added. This also fits page 052, S3, where the number series and its subsets are two postulates. [Q14]

*Text.* The axiom of choice is then strengthened. A universal function assigns to every non-empty set one of its elements (n09, page 054, S12; page 055, S1). Transferred from sets to predicates, it gives ε_x P(x). If the condition that the extent be a set is dropped, the axiom has nothing set-theoretic in it (page 055, S2–S7). This is the *logical axiom of choice*, P(y) → P(ε_x P(x)); with it goes equality of choice for equivalent predicates (S8–S9).

*Inference.* This is where the two halves of the lecture are joined. The ε of the formal part is introduced as what remains of a set-theoretic axiom when sets are removed.

**The verdict.** *Text (page 108, ms 52).* Arithmetic now has one systematic form, but in principle nothing is gained: we again stand at an axiom system (n21, page 108, S3–S4). There is even a drawback. Peano's axioms fix their system up to correspondence, and so do those for magnitudes and reals; Zermelo's do not (S5–S7). By Skolem they have a countable model (S8). If on the other hand every possible concept is allowed in separation, the system is uncountable (n09, page 056, S1).

*Inference.* This leaf was thought lost by the reader of page 056, who conjectured its content closely. It is in the folder under another number. With it the first half of the contrast on page 056 is no longer a conjecture, and the reason is Skolem's theorem.

## 5. The finite standpoint (ms 53–67; pages 056–066 with 109 and 110)

**Finite number theory.** *Text.* All attempts to exhibit the infinite failed. Can one do without it (n09, page 056, S4–S6)? A recursion then does not define a function as a completed whole; it gives a procedure for each given number (S8). Sum and product of numerals are defined by appending and replacing (n09, page 057, S2–S4), and associative and distributive laws are seen directly (S6–S9). For the others there is *intuitive induction*: the given numeral contains the steps of its construction (n10, page 058, S1–S2; page 059, S6–S7). Commutativity, division, least divisor and Euclid's theorem follow (page 058, S4; page 059, S1–S18).

*Inference.* The remark on page 011, S6, that one law needs induction, looked like a slip to its reader. It is none. The equation is the one numbered 3) on the paper, p(qα) = (pq)α = q(pα), and the words "third equation" are underlined. It is the only one of the laws that contains pq = qp. This agrees with the present section: laws that only regroup are seen directly, while pq = qp needs induction. So the writer had the distinction of section 5 in mind already in the axiomatic part. [Q12]

**Where it cramps.** *Text (page 109, ms 57).* In analysis one is hindered at every step. That an increasing sequence is bounded or unbounded is no finite alternative; there are no general convergence theorems and no division into rational and irrational (n21, page 109, S1–S4). Many proofs can be recast. Euler's proof that there are infinitely many primes becomes finite if one takes finite products and sums (n21, page 109, S5–S8; n10, page 060, S1–S8). It then gives more: among the numbers up to an explicit N, namely 2 to the power 2^(k+1), there is one divisible by a prime beyond the first k (S9). But one is driven into estimates foreign to the theorem (S10; page 061, S1).

*Text.* So the freer reasoning of analysis must be justified, not avoided. It is an evasion to ask only how far analysis can be done finitely, unless one shows that every transfinitely provable assertion can be sharpened to a finite one, which would justify the transfinite method (n10, page 061, S5–S9). An insertion says this precisely (n21, page 110, S6).

*Inference.* Euler's proof is the model for that insertion: a transfinite proof, recast, yields a bound.

**The meaning of "all" and "there is".** *Text.* Over a finite range they are conjunction and disjunction. For all numbers this interpretation is no longer possible, because their totality cannot be thought of as something finished *at all*; still less can that of the reals (n11, page 062, S1–S6). The refusal is one of principle, not of degree. [Q8] Finitely there are findings, such as 2 < 3, and hypothetical judgements about any presented numeral (n11, page 063, S1–S2). The negation of the second has no clear sense, and no counterexample may be inferred from it (S5–S6; page 064, S1). The comparison is with a single experimental fact and a law of nature (page 064, S2–S3). An existential judgement is an *incomplete communication* of something one has (page 064, S7–S8; page 065, S1–S2). One may stipulate negations, but then excluded middle cannot be expected (page 065, S3–S6). Brouwer's way of saying this is called somewhat misleading (S8). Nested quantifiers are explained through procedures (n12, page 066, S1–S5).

*Text.* That finite reasoning feels strange does not count against it (n12, page 066, S6–S8). Transfinite inference was not original in mathematics: Euclid has postulates of construction, not existence axioms. The habit came with certain philosophical views and with axiomatics (n12, page 067, S1–S8).

## 6. The task transformed (ms 67–73; pages 067–073)

*Text.* Problem: to found transfinite analysis from finite thought, that is, to recognise its axioms as consistent (n12, page 067, S9; page 068, S1). Known proofs exhibit a system, directly or by reduction (page 068, S2–S8). For number theory the system would be infinite, which is just what is not to be assumed (n12, page 069, S4–S5).

*Text.* The way out is to see that the principle "consistent means existing" is itself transfinite (page 069, S6). A contradiction would mean that all systems fail to satisfy the axioms; the opposite is turned into "some system satisfies them" only by the step from "not all" to "there is one not", which the finite standpoint had refused (n13, page 070, S2–S7). So the identification is given up. Consistency is taken in a purely negative sense: inference from the axioms does not lead to a contradiction (n13, page 071, S1–S3). This is a finite question if axioms are finite figures and inference is a finite set of rules; both conditions are met by logical notation and by the analysis of inference (S5–S7). A proof is a sequence of figures formed by rules, like moves of a game (S8; page 072, S1–S2).

*Inference.* Between pages 070 and 071 "contradiction" changes its meaning: from unsatisfiability in every domain to derivability by rules. The text does not remark on it. That the two agree for first-order inference is the completeness theorem, not yet available in 1927.

*Text.* A comparison with Kant closes the part. Kant wants to found principles in whose absolute truth he does not believe, and so does Hilbert. The solution contains a renunciation: not that there is such a system, only that using the principles does no harm (n13, page 072, S3–S8; page 073, S1–S3). Mathematics and metamathematics are distinguished, as system and critique (page 073, S4–S6). Two tasks follow: formalise inference, and formalise axioms (S7).

## 7. The formal system (ms 73–91; pages 111, 074, 075, 112, 076–079, 113, 080, 081, 114, 082–085)

**Propositional logic.** *Text.* It is made a calculus by truth values and normal forms, which decide validity (n21, page 111, S3–S6; n14, page 075, S1–S11; n21, page 112, S1). For actual inference a single schema is enough: from 𝔖 and 𝔖→𝔗 to 𝔗 (page 112, S2–S5). The axioms separate the arrow from negation, against the usual four axioms in which they are interwoven (page 112, S7–S9). For negation two pairs of formulas are offered as alternatives: A→(¬A→B) with (¬A→A)→A, or else (A→B)→((A→¬B)→¬A) with ¬¬A→A. *Inference:* added to the four arrow formulas, each pair is enough for all valid formulas in arrow and negation. So the two calculi agree, the exercises on page 076 (S3) can be done in either, and the unit that mixed the pairs did no harm. Page 076, S2 uses the first formula of the first pair directly; with the second pair it has to be derived. [Q16]

**Quantifiers.** *Text.* Stage 1: the axioms (a)Aa → Ab and Ab → (Ea)Aa with the two rules for a variable not free on the other side (n14, page 076, S9–S13; page 077, S1–S2). They determine the quantifiers uniquely. Distribution and exchange laws follow; "all" and "there is" cannot be exchanged with each other (n15, page 078, S1–S10; page 079, S1–S7).

**Description.** *Text (page 113, ms 81).* Stage 2: identity is universal replaceability, given by a = a and a = b → (Aa → Ab) (n22, page 113, S2–S3). If exactly one thing has 𝔄, written Sol(𝔄), the term ε_a 𝔄a may be introduced (S11–S12). With 0 and 1 this gives β(𝔄), which is 0 if 𝔄 and 1 if not (n15, page 080, S4–S8). A contradiction occurs just when 0 ≠ 0 is provable (n15, page 081, S5–S7).

**Choice.** *Text.* Stage 3: the condition Sol is dropped. Only the possibility of a choice is postulated: Ab → A ε_a Aa, with equality of choice for equivalent predicates (n15, page 081, S8–S11). By this the quantifiers can be defined, and their rules become substitutions (n22, page 114, S1–S7).

**Number theory.** *Text.* The successor becomes an operation, and the first axiom falls away (page 114, S9–S12). Then a′ ≠ 0 and δ(a′) = a take the place of the second and third, induction is a formula or a schema, and recursion is a schema (n16, page 082, S1–S9). If a predicate Z, "is a number", is used, page 082, S8 asks for the premise Za & Zb in the equality axiom. The premise stands there untouched, and a = a is not mentioned. Page 115, S8 has the same premise struck and gives a = a the premise Za instead. The two leaves therefore disagree, and the first was not corrected. *Reader (n22):* the version of page 115 is the one its proof requires. [Q15] In finite number theory recursion was *proved*; formally one would need function variables, so the schema is admitted for now and its removal promised (n16, page 083, S1–S3). *Inference:* the promise is taken up in the last two leaves.

*Text.* From order one gets the least number with a property, and by the rule of stage 2 the term κ_a Aa. It satisfies all that stage 3 demands of ε. So for numbers the axioms of choice are dispensable (n16, page 084, S2–S9). Conversely induction can be obtained from an ε whose value is the least number (n16, page 085, S7–S11).

*Inference.* This is the most productive thought of the formal part. For numbers, choice, least number and induction are three forms of one principle, and one may choose the form best suited to a consistency proof. Pages 097 to 099 make that choice.

## 8. Consistency (ms 89–105; pages 086–099 with 115, 116, 117)

**Without quantifiers.** *Text.* Functional, formula and proof are defined exactly (n17, page 086, S2–S10; page 087, S1). Assume a proof of 0 ≠ 0. Three steps change it: resolve it into threads, so that each formula is used once; remove the variables, from the end upwards; compute δ (page 087, S3, S7–S9; page 088, S2–S7). In the second step a variable that occurs only in the first premise of an inference may get any "special" replacement (page 088, S4). [Q6] All starting formulas become correct, inference preserves correctness, and so the end formula is correct; 0 ≠ 0 is not (page 087, S5–S6; page 088, S9; n22, page 115, S1–S7). Recursive functions are computed in the same way, in reverse order of introduction. A use of induction is replaced by as many inferences as its numeral requires (n17, page 089, S8–S12; page 090, S1–S3).

*Reader (n17, n22):* sound. The reader of page 088 had noted one omission, because the text seemed to allow only numerals, which does not help with formula variables. The page does not speak of numerals there. *Inference:* if "special replacement" means putting something definite and free of variables, a numeral for an individual variable and a numerical formula for a formula variable, the step is complete. The page does not explain the word. [Q6]

*Inference.* The whole is a finite consistency proof for what is now called primitive recursive arithmetic.

**With quantifiers.** *Text.* Here the elimination of variables is blocked. The new method: take the last piece of the proof below the lowest obstacle; collect the terms 𝔟₁, …, 𝔟ₖ put in quantifier axioms there; replace "all" by the conjunction and "there is" by the disjunction over them; compute; then remove the obstacle by copying the proof above it k times (n18, page 091, S3–S7; page 092, S1–S6). The unreduced thread length drops by one (S7). With induction the two procedures are to be combined (S8–S10).

*Reader (n18):* there is a gap. When one goes above the obstacle, new terms may appear for a quantifier already expanded, and thread length does not control this. Some gap of this kind must exist, for a complete proof covering induction for all formulas would conflict with Gödel's second theorem (1931). *Inference:* the crossed-out draft on page 090, S6 collected the terms from the whole proof, so the change from "whole proof" to "end piece" is where the difficulty was moved. The restriction is no afterthought: it belongs to the first writing of page 091, it is underlined, and nothing is added about terms above the obstacle. The gap is therefore in the argument and not in the reading. [Q2]

A marginal note with an exclamation mark stands by the passage on induction (page 092, r19). Its reading is still open.

**Removing the description operator.** *Text.* Take the last ε introduced under Sol, and replace every formula 𝔅ε by (Ea)(𝔄a & 𝔅a) (n18, page 093, S7–S9; page 094, S1–S6). It is shown that axioms, inference, induction and the quantifier rules survive (page 094, S7–S13; n19, page 095, S1–S19), first without and then with parameters (n19, page 096, S1–S25).

*Reader (n18, n19):* correct with small additions. *Inference:* uniqueness is used only in the transfer formula of page 094, S8 and page 096, S7. So the proof shows exactly why the same method does not remove a free choice.

**What is claimed from this.** *Text (page 116, ms 101).* All ε are removable; since κ satisfies the axioms of choice, this gives at once the consistency of the unrestricted ε (n22, page 116, S1–S2). The facts on order that κ needs are derived from the recursion for δ(a,b) (S3–S16), and page 097 carries out κ (n19, page 097, S1–S15).

*Inference.* This claim has the gap of pages 091–092 in its premises. The step from κ to ε is right, but only for numbers, as page 084, S9 says expressly. The elimination of ε is right relative to number theory with quantifiers. What is missing is the consistency of the latter.

**A second route.** *Text.* The least-number ε is now taken as basic, with three axioms (n19, page 098, S1). They yield equality of choice and induction (S2–S20). The calculus with quantifiers is obtained by adding two *axioms*, the equivalences of A ε_a Aa with (Ea)Aa and of A ε_a(¬Aa) with (a)Aa (n20, page 099, S1).

*Inference.* This differs from page 114, S2, where the same is introduced as mere notation. As axioms they leave the quantifiers in the calculus as signs of their own. The proof that follows treats only the axioms for ε. To apply it, one must first write the ε-formulas for the quantifiers; the two equivalences then become trivial. Page 114 supplies this step, page 099 does not mention it. [Q20]

*Text.* Then a consistency proof is given for the simplest case. If just one term ε_a Aa occurs, put 0 for it. If all is correct, stop; otherwise some axiom gives a numeral with A, and the least such numeral makes everything correct (n20, page 099, S2–S9). Page 117 names what this uses: the value of A𝔷 must not depend on the ε. With several or nested ε this fails, and the lecture refers to Ackermann (n22, page 117, S1–S4).

*Inference.* The lecture thus has two proofs with one aim. If the first were complete, the second would be superfluous for numbers. The text does not say why it is given. That it breaks off with an open reference is honest about the state of the matter in 1927. The first claims more than it proves.

## 9. Beyond number theory (ms 105–108; pages 117, 100–102)

*Text.* Analysis needs functions as variables. For a function variable one may put only a term in which its argument occurs (n22, page 117, S5–S6). By this the ε for numbers gives the choice of a function: from (a)(Eb)𝔄(a,b) to (Ef)(a)𝔄(a,f(a)) (S7–S11). Choice from sets of reals needs a higher variable still (S13). With choice for functions and its equality axiom (n20, page 100, S1–S2), orderings of sets of numbers can be coded as functions, and well-ordering expressed (S4–S8; page 101, S1). Whether a well-ordering of the functions may be postulated is raised in a marginal box, cut at the edge (page 101, S3).

*Text.* Finally the recursion schema is shown to be dispensable. A case function φ is added (page 101, S5). By induction on n there is, for each n, an f that satisfies the recursion below n (page 101, S7–S9; page 102, S1–S10). From this the lecture passes to one f for all n, and defines it by ε_f (page 102, S11–S12).

*Reader (n20):* the last passage is faulty: the letter put for n is caught by a quantifier. The page has it so beyond doubt: the letter is clean, the phrase is underlined, and there is no correction, query or later note down to the foot of the leaf. *Inference:* the writer did not see the fault when he wrote this leaf, or did not mark it there. He may have meant that, since n is arbitrary, the bound a < n can be dropped. [Q4]

*Inference.* what is proved is "for every n there is an f"; what is claimed is "there is an f for every n". The lecture has the distinction three times over: on page 056, S8 a procedure for each number is not a function; on page 079, S7 the two quantifiers may not be exchanged; on page 083, S2 the formal existence claim is set against the finite proof for a given numeral. It also has the means of repair. By page 117, S7–S11 choose for each n a function f_n, and put F(x) = f_x(x). Two functions right below n agree up to n, by induction; so F satisfies the recursion. One caution: order was itself introduced by recursion for δ (page 116, S3–S4), so these recursions must be kept as basic, or order obtained otherwise.

The text ends here, without a closing remark.

## Theses of the lecture as a whole

1. *Text.* The axioms of arithmetic are in order; what they lack is a proof that they can be satisfied, and neither intuition, nor logic, nor set theory supplies it.
2. *Text.* The number series and the totality of its subsets are two separate postulates, the second stronger.
3. *Text.* Finite reasoning is clear and enough for elementary number theory, and too narrow for analysis.
4. *Text.* That consistency means existence is a transfinite principle; consistency must therefore be understood negatively and proved finitely.
5. *Inference, from page 114, S1–S7.* Formally, the transfinite part of inference comes down to one principle, the logical axiom of choice. Page 099, S1 is weaker support than I had thought, since it adds the quantifiers by axioms. [Q20]
6. *Inference.* For numbers this principle is replaceable by the least number. The hard core of the task thus lies in functions, that is, in analysis; the lecture's order of proofs shows this more than it says it.

## What is new or unusual for its date

All of this is judged from memory and should be checked against the publications.

- The adjunction axiom in set theory, with n′ = n + (n) for infinity. It resembles Bernays' later axiom system (1937 ff.); the successor set is von Neumann's.
- The motivation of ε from a universal choice function on sets, and by it the wording "logical axiom of choice".
- The elimination of the description operator by (Ea)(𝔄a & 𝔅a), close in subject to the ι-rule in Hilbert–Bernays I, with a direct treatment of induction.
- The three least-number axioms for ε with derivations of extensionality and induction.
- Euler's proof in finite form with an explicit bound, and the demand that transfinite proofs should be sharpened to finite statements. Both recall later work on extracting bounds from proofs.
- Categoricity of Peano's axioms set against Skolem's countable models as an objection to founding arithmetic on sets.
- Existence statements as "incomplete communications"; near to Hilbert's "Partialaussage" and Weyl's "Urteilsabstrakt".
- The separation of the axioms for the arrow from those for negation, a step towards the positive logic of Hilbert–Bernays.

## Slips of the writer, seen from the whole

| place | reported | judgement from the whole |
|---|---|---|
| page 102, S11 | variable caught, quantifiers exchanged | **Real, and serious.** The conclusion is right, the proof is not. Repairable with the lecture's means. The ink is clean and uncorrected [Q4] |
| pages 091–092 | terms collected from the end piece only | **Real gap, not a slip of the pen.** Cannot be closed by these means for full induction. The restriction is original and underlined [Q2] |
| page 116, S2 | consistency of the unrestricted ε | Follows only if the gap is closed. Perhaps limited to numbers; asked |
| page 059, S12 | r < q for r < b | Real slip of the pen, without consequence |
| page 078, S9 | (a)(𝔅a → 𝔄) for ((Ea)𝔅a → 𝔄) | Real slip: page 077, S1 has the right form as a rule |
| page 008, S4 | axiom 3 for every "infinite" ordered set | **Real slip**, without consequence. The word is certain [Q11] |
| page 065, S7 | "double negation" where excluded middle is shown | Probably left from the struck formulas around it; the next sentence speaks of excluded middle |
| page 011, S6 | "third" equation | **No slip**: the equation numbered 3), the only one with pq = qp [Q12] |
| page 013, S2–S3 | sum and product sets too small | Real inaccuracy; needs identification of equal fractions, which is nowhere stated on pages 012–013 [Q13] |
| page 054, S5 | analysis from axioms 2)–4), infinity not named | Inexact as written; axiom 5 has just been stated [Q14] |
| page 082, S8 | premise Za & Zb in the equality axiom | Superseded on page 115, not corrected here [Q15] |
| page 095, S4–S5 | (Ea)𝔗a for (Ea)(𝔄a & 𝔗a) | Abbreviation: page 095, S3 has the full form |
| page 054, S7 | sets not said to be non-empty | Omission; the remark on products (S10) supplies it |
| page 018, S3 | a compound in -folge for normal set | A similar compound is typed on page 028, so perhaps a habit |
| page 092, S5 | index n for k | Real slip of the pen |
| page 102, S7 | f bound on the left and free on the right | Loose writing; S8 has the correct formula |

## Weighing the parts

*Inference.* The first four parts are complete and closely joined; almost every example returns with a function. The finite standpoint and the change of task (sections 5 and 6) are the philosophical centre and are free of serious gaps. The formal part is firm in three pieces: the calculus, the consistency proof without quantifiers, and the elimination of descriptions. It is not firm in two: the quantifiers with induction, and the last step on recursion. In both the lecture claims more than is proved. For the second it had itself stated the relevant caution, on page 079.
