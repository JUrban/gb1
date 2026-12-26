# Digest of the unit ledgers (made by a script)

## d01 (page001, page002, page003)

claims listed 5; PASS 1; FAIL 0; not checkable 4; repairs shown in the ink 0

**not checkable**

* L02 page001 r14–r15 [other] Dedekind and Frege aimed to derive the principles of number theory from general logic. || claim: - || repair: - || not checkable || Report of an aim; no axioms or derivation on the page.
* L03 page002 r03–r05 [other] The new axiomatic theories cover analysis and set theory as well as number theory. || claim: - || repair: - || not checkable || About whole theories, infinite domains, no axioms given here.
* L04 page002 r12–r15 [other] Rigorous analysis eliminates the infinitely small and large but still operates with infinite totalities. || claim: - || repair: - || not checkable || Informal statement on method. Open place after r14.8 concerns the next sentence, not this claim.
* L05 page003 r10–r12 [other] Restriction to the countable, exclusion of the axiom of choice, and Brouwer's treatment of the excluded middle are forms of the finite standpoint. || claim: - || repair: - || not checkable || Historical examples; no independence or derivability is asserted. The unread noun r12.4 cannot be decided by calculation.

**ledger lines that name the lecture account**

* L01 page001 r16–r18 [other] The theories of Dedekind and Frege, built on the actual infinite of set theory, proved untenable through the paradoxes of set theory. || claim: my formalisation, core only: ex y. all x. (E(x,y) <-> ~E(x,x)) has no model; instance x:=y is P <-> ~P || repair: - || holds as read || The page names no paradox and writes no formula; Russell's is supplied by the reader (the lecture treats it on page 41). The instance is a refutation in every domain, the search up to 3 only a cross-check. Not checked: that both theories assume unrestricted comprehension (history). Insensitive to the open token r17.8.

**proofs.md on the lecture account**

**Against `lecture/lecture.md`:** its section 1 is contradicted by no calculation.

## d02 (page004, page005, page006)

claims listed 53, PASS 50, FAIL 1, not checkable 2, repairs shown in the ink 0

**FAIL**

* L21 006 r12-r13 [provable] The possibility of recursive definition follows from complete induction and 3) || claim: 1) (function), 3), 4) => for each c, g exactly one f with f(1)=c, f(n')=g(f(n)) || repair: r12.12: 3) -> 2) and 3) || fails on the paper || first formalisation, only what r12 names; fault of it: 2) left out, which is in force on page 5. The ink has only the two small signs und, aus and then 3); no slip of the pen but an unmentioned premise. Corrected version: L22

**not checkable**

* L52 005 r03-r04 [other] The axioms of geometry usually start from several kinds of things || claim: - || repair: - || not checkable || a statement about usage in another subject
* L53 006 r12-r20 [provable] In the full infinite series every recursion has exactly one solution || claim: - || repair: - || not checkable || needs an infinite domain; segments in L22, proof in proofs.md

**proofs.md on the lecture account**

Verdict: *gap at two places*.
* **2) is not named.** From 3) and 4) alone (with ' a function) the general statement fails: in the cycle 1'=2, 2'=1 the recursion f(1)=1, f(n')=2 has no solution (L21 FAIL). It needs k != 1, that is 2) (L27). The ink of r12 names only induction and 3). As 1)-4) are in force together, this is an unnamed premise, not a false theorem (L22).
* **"Defined" is used as a predicate while the function is being built.** What is shown is that the values are determined. The lecture account says the same.
## Against the lecture account
No contradiction. One addition: "from them come recursive definition" is right for all four axioms; the page itself names only two.

## d03 (page007, page008, page009, page010)

claims listed 102; PASS 88; FAIL 1; not checkable 13; repairs shown in the ink 0

**FAIL**

* L44 008 r11.9-r11.15 [other] 3) holds for every infinite ordered set || claim: omega+1 = {(0,n)} + {(1,0)}: is there to every element a greater one? || repair: r11.13: unendliche → a word for "without last element" || fails on the paper || slip or loose expression: the ink has "unendliche", the same outline as in page 10 r02.3 and in the gallery; true would be the converse (L of the next line) or sets without last element. The formalisation needs no correction. Computed: countermodel: the numbers followed by one more element are infinite and have a greatest element; also the negative integers

**not checkable**

* L51 008 r25-r26 [other] Exercises 1) and 2): axioms and definitions when the numbers begin with 0 || claim: - || repair: - || not checkable || a question, nothing is asserted
* L55 008 r26.9 [reading] The formula is read rightly || claim: a+b, a*b, a<b || repair: - || not checkable || first: kept; three names in a question, nothing is asserted of them
* L71 009 r06.9 [reading] The formula is read rightly || claim: a+b=c || repair: - || not checkable || first: kept; names the three-place relation, nothing is asserted of it
* L72 009 r09.7 [reading] The formula is read rightly || claim: a+b || repair: - || not checkable || first: kept; introduces the sign
* L83 010 r02-r04 [other] The cut axiom guarantees a magnitude for every numerically determinable ratio || claim: - || repair: - || not checkable || 'numerically determinable' is informal and the claim needs an infinite domain
* L84 010 r04-r07 [other] The two components can be expressed separately if the notion of number is used || claim: - || repair: - || not checkable || informal; which means of expression are needed is no calculation
* L86 010 r12-r15 [axiom] 6b) The system cannot be extended by ideal elements with 1)-6a) preserved || claim: - || repair: - || not checkable || speaks of all extensions of an infinite system; true for the positive reals by a known theorem (Hoelder), not computed
* L88 010 r17 [equivalence] The completeness axiom can be divided into two axioms || claim: - || repair: - || not checkable || the second, 6**), is on page 12, and 6b) speaks of all extensions
* L93 010 r10.1 [reading] The formula is read rightly || claim: a+a+...+a || repair: - || not checkable || first: kept; writes out the sum named in r09
* L95 010 r12.1 [reading] The formula is read rightly || claim: 6b) || repair: - || not checkable || first: kept; the number of an axiom
* L97 010 r18.2 [reading] The formula is read rightly || claim: 6*) || repair: - || not checkable || first: kept; the mark of an axiom
* L99 010 r21.3 [reading] The formula is read rightly || claim: m || repair: - || not checkable || first: kept; a name, any letter would do; r21-r23 agree on m
* L100 010 r22.6 [reading] The formula is read rightly || claim: m || repair: - || not checkable || first: kept; a name, any letter would do; r21-r23 agree on m

**proofs.md on the lecture account**

**P8. Where the axioms hold in general** (r11–r12). 1), 2) for every ordered set: L43. 4) for every well-ordered set: L46. 3) for every *infinite* ordered set: L44, **fails on the paper**: the numbers followed by one more element are infinite and have a greatest element. The ink has the word plainly. Perhaps meant: the converse (L45), or ordered sets without a last element. The lecture account says the same; nothing later rests on it.

## h01 (page011, page012, page013)

claims listed 61; PASS 54; FAIL 4; not checkable 3; repairs shown in the ink 2

**FAIL**

* L08 011 r19.10-r19.17 [other] Induction is needed only for the third equation. || claim: strict form: 1) and 2) hold wherever the recursion equations of multiple and sum hold (tested in a structure with a non-standard number) || repair: r19.14-r19.15: die dritte -> die drei ersten || fails on the paper || the ink has the ordinal: tall d-r-loop over a small loop with foot, as the gallery dritten; meant differently: 1) and 2) count as mere regrouping of a sum (naive number concept named just before); see L09. This is the first formalisation; computed: non-standard number, recursion equations hold; 1) holds: False, 2) holds: False
* L32 013 r02-r03.11 [equivalence] M+N is the set of all pairs (pn+qm, mn) with (p,m) in M and (q,n) in N. || claim: literal set of pairs = measure of the sum || repair: no one-token repair of the formula; needed is an addition: pairs equal in the sense of page 12, r07 || fails on the paper || ink plain: every sign of the pair and the word aller are clear; inaccuracy, equal pairs are meant as one; first formalisation, corrected in L33; computed: M=N=3/5: the pair (1, 1) belongs to 6/5 but is not of the form; fails for 81 of 81 sample pairs
* L35 013 r05-r06 [equivalence] M.N is the set of the pairs (pq, mn). || claim: literal set of pairs = measure of the product || repair: as L32 || fails on the paper || ink plain; same inaccuracy as L32; first formalisation, corrected in L36; computed: M=N=3/5: the pair (1, 3) belongs to 9/25 but is not of the form; fails for 81 of 81 sample pairs
* L59 012 r26.7+ [reading] First reader left open an extra outline: zahl, zu or gamma; tested: gamma. || claim: gamma = magnitude with measure N (r25): M*N = N || repair: r26.7+: - | zahl | zu || open || first: the candidate gamma is refuted, the two words are not a matter of calculation; computed: gamma has measure N by r25; M.N = N fails unless M = 1

**not checkable**

* L56 013 r03.3, r03.10, r05.4 [reading] First reader: two commas and a full stop are not on the paper. || claim: - || repair: - || not checkable || first: punctuation, no claim is sensitive to it
* L57 013 r20.5 [reading] First reader left open: sein kann or eintritt. || claim: - || repair: r20.5: sein kann | eintritt || open || first: a word; both give the claim of L45
* L61 012 r08.18 [reading] First reader left open the letter of the page reference: u. or o. || claim: - || repair: r08.18: u. | o. || open || first: a reference, no calculation decides it

**earlier decisions the calculation contradicts**

* L59 012 r26.7+ [reading] First reader left open an extra outline: zahl, zu or gamma; tested: gamma. || claim: gamma = magnitude with measure N (r25): M*N = N || repair: r26.7+: - | zahl | zu || open || first: the candidate gamma is refuted, the two words are not a matter of calculation; computed: gamma has measure N by r25; M.N = N fails unless M = 1

**ledger lines that name the lecture account**

* L09 011 r19.10-r19.17 [other] The same sentence, taken so that 1) and 2) are granted as regrouping: 3) then still needs induction. || claim: a structure with 1), 2) and p*(q+1)=p*q+p in which 3) is false || repair: - || holds as read || corrected formalisation of L08; that 4)-8) need no further induction is argued in proofs.md. In this structure pq=qp holds, so the need for induction does not come from pq=qp alone, against lecture.md line 95; computed: structure with 1), 2) and recursion for the product: 3) holds there: False; so 3) does need induction

**proofs.md on the lecture account**

*Against the lecture account* (`lecture/lecture.md`, "no slip": the third is the only law with pq=qp). In the structure of L09 multiplication of numbers is commutative and 3) is still false. Already p(qα)=(pq)α needs induction. The distinction holds only if 1) and 2) are granted.
**Verdict: gap at step 3.** The words "up to equal pairs" are missing on the paper; the formulas are clear in the ink. The remark on this in the lecture account is confirmed.

## h02 (page014, page015, page016)

claims listed 46; PASS 41; FAIL 2; not checkable 3; repairs shown in the ink 0 (3 tokens open)

**FAIL**

* L05 14 r14–r15 [step] The same, taken as a consequence of 7) alone. || claim: ordered set a+b*eps: do sqrt2 and sqrt2-eps have the same fractions below them? || repair: - || holds as read || first formalisation, too narrow: 'hiernach' stands after all seven axioms, and 6) is needed; corrected in L04. No fault on the page
* L26 16 r18–r19 [step] The clause of r19 taken alone fixes the sequence. || claim: M_n' a free name with 0<M_n'<=1, tied to M_2 only for n=1; are the digits forced? || repair: r19.2, r19.4: M_n' → M_{n'} || open || first formalisation, too narrow: 'auf diese weise' and 'usw.' carry the link M_n' = M_(n+1); corrected in L24. With M_{n'} the clause suffices alone. In the ink the stroke is right of n but at the height of the top of M, higher than the prime of k in r01

**not checkable**

* L44 14 r27–r29 [other] 1)-7) are possible as an independent axiom system. || claim: - || repair: - || not checkable || needs an infinite model (the normal sets themselves); L09 checks a part
* L45 14 r29–r30 [other] The preceding considerations reduce 1)-7) to the axioms of the theory of magnitudes. || claim: - || repair: - || not checkable || informal, and rests on pages 9-13
* L46 14 r29 left [other] Advantage: independence of the way the reals are introduced. || claim: - || repair: - || not checkable || remark on method; would need categoricity of 1)-7)

**proofs.md on the lecture account**

## Against the lecture account
Nothing in `lecture/lecture.md` on these pages is contradicted. `lecture/notation.md` lists M_{n'} as settled; the calculation supports the meaning (next remainder), not the place of the stroke. The first reader's S4 of page 14 names density; it should also name axiom 6).

## n01 (page017, page018, page019)

claims 48, PASS 41, FAIL 3, not checkable 4, repairs shown in the ink 4 tokens (p. 17 r12.12, r16.5, r17.4; p. 18 r15.7)

**FAIL**

* L09 page017 r08.11-r08.14 [other] The same for literally every bounded set, the empty one included. || claim: M empty: is there a least positive y with no member > y? || repair: - || fails on the paper || Tacit condition: M not empty. The predicate form has it (P holds of certain reals), page 12 has it for normal sets. No repair of the reading. Computed: M empty: every positive y is a bound and so is y/2, there is no least one
* L24 page018 r04.14 [other] The definition of the real number by the compound in -folge makes that normal set the number itself. || claim: is a sequence of pairs (page 15) for the number 1 equal to its normal set? || repair: r04.14: normalfolge -> normalmenge || fails on the paper || Formalised with the sequences of pages 15-16, the only ones defined so far. The ink has -folge(n) beyond doubt, not -menge: slip or loose word for the normal set. With normal set the step is L23. Computed: taken as the sequences of pages 15-16: two different sequences belong to the number 1 and neither is the normal set
* L27 page018 r15.1-r15.6 [other] In the development a0 is some whole number (row without its unread bracket). || claim: digits(x)[0] >= 1 for all x || repair: r15.7: unread -> (eventuell $0$) || holds with a change || Whole numbers begin with 1 (page 14). The bracket r15.7 is what is missing. Computed: a0 a whole number (from 1 on, page 14) as the row stands without its bracket: fails for every x <= 1, there a0 = 0

**not checkable**

* L15 page017 r03 [other] The third representation is the simplest, but sum and product are harder to define. || claim: - || repair: - || not checkable || Informal comparison.
* L35 page018 r21-r23 [other] The definition can be brought into the form of a recursion. || claim: - || repair: - || not checkable || Postponed by the text to a later page.
* L36 page019 r01-r04 [other] The theorem is the basis of the existence theorems of analysis; avoiding it means repeating its proof. || claim: - || repair: - || not checkable || Informal.
* L37 page019 r05-r07 [other] The restriction to positive reals is no difficulty of principle. || claim: - || repair: - || not checkable || Informal; what follows from r10 on is checked.

**proofs.md on the lecture account**

## The lecture account
Nothing in `lecture/lecture.md` on these pages is contradicted. Its "every bounded set" needs "not empty" (L09).
In `first/page018/argument.md` S7, "exceeds or equals" should be "exceeds".

## n02 (page022, page023, page024, page025)

claims listed 42; PASS 31; FAIL 0 (one first formalisation failed, L32a); not checkable 11; repairs shown in the ink 2 words (1 ledger line, L42)

**not checkable**

* L05 22 r10–r12 [other] On the infinite line a segment can be laid off infinitely often, and the line is a finished whole. || claim: - || repair: - || not checkable || Intuitive example, infinite domain; the notes themselves dispute it.
* L13 23 r03–r04 [other] The validity of Euclidean geometry for real space is disputed in recent physics. || claim: - || repair: - || not checkable || Physical and historical.
* L14 23 r10–r15 [other] Recent physics gives up carrying ordinary magnitudes over to the very large and the very small. || claim: - || repair: - || not checkable || Physical and historical.
* L20 24 r02–r07 [other] It is doubtful whether the infinite line or a scale on it, or the series of tones, is an intuitive figure. || claim: - || repair: - || not checkable || Question of intuition.
* L21 24 r08–r13 [other] The octave is given to hearing as an absolutely recognisable quality. || claim: - || repair: - || not checkable || Psychological.
* L23 24 r14–r15 [other] It is a false generalisation that octaves at unbounded heights are still musical. || claim: - || repair: - || not checkable || Psychological; the arithmetical side is L18.
* L24 24 r25–r28 [other] A qualitative way of representing is joined to the representation of the finished number series. || claim: - || repair: - || not checkable || Informal diagnosis.
* L25 24 r16–r20 [other] Arithmetic should not rest on musical or spatial evidence, on which there is moreover no agreement. || claim: - || repair: - || not checkable || Methodical remark.
* L27 25 r03–r05 [step] So an appeal to axiomatic geometry would be circular. || claim: - || repair: - || not checkable || Follows informally from L26 and the aim stated in r04–r05. The words r03.10 and r04.12 are not formulas and no calculation depends on them.
* L43 25 r17.4–r18.2 [step] If these sets are taken as the real numbers the axioms are not needed. || claim: - || repair: - || not checkable || Methodical; L33 is its mathematical content.
* L44 25 r18.3–r18.10 [other] A difficulty like the former one arises. || claim: - || repair: - || not checkable || Announces p. 26; no definite claim here.

**proofs.md on the lecture account**

**Verdict:** complete with the changes of L42, provided equal pairs (pn = qm) are identified. Taken sign for sign, the sets of step 2 are not normal: with M = N = 1 the product contains (9,16) but not (1,2). Page 12 calls such pairs equal, page 13 does not say that the definitions use this. This confirms the reader's remark on pp. 12-13 in `lecture/lecture.md`. The check is on 9 positive reals, no general proof. The general step is short: for r < x+y take s = rx/(x+y), t = ry/(x+y); if x or y is irrational take rational s in the open interval from max(0, r-y) to min(r, x) and t = r-s. For r < xy take rational s between r/y and x, and t = r/s.
Nothing computed contradicts `lecture/lecture.md`.

## n03 (page026, page027, page028, page029)

claims 44, PASS 34, FAIL 0, not checkable 10, repairs shown in the ink 0

**not checkable**

* L03 026 r04–r05 [provable] There can be no normal sets other than those determined by a magnitude. || claim: - || repair: - || not checkable || needs an infinite domain and axiom 6** of page 12; see L04; the open word r04.6 does not touch the content
* L08 026 r09–r10 [provable] Every normal set can be represented by such a condition. || claim: - || repair: - || not checkable || same statement as L03, same reason
* L13 027 r02–r03 [other] Postulate: the subsets of the set of numbers can be treated as a system of mathematical things. || claim: - || repair: - || not checkable || a postulate about an infinite totality
* L14 027 r05 [other] Every subset of the number series is characterised by a mathematical condition. || claim: - || repair: - || not checkable || informal; if a condition is a finite expression, the statement contradicts Cantor's diagonal argument (pages 33–41). He gives it as an attempt, not as his thesis
* L17 027 r10 [other] Each such law is a finite mathematical object. || claim: - || repair: - || not checkable || informal
* L18 027 r19.11 [reading] The set of dyadic fractions is called M. || claim: - || repair: - || not checkable || first: keep. No claim depends on the letter; it agrees with page 18
* L30 028 r02–r07 [other] The existence of a law with certain properties may not be a constituent of the law of a dyadic fraction. || claim: - || repair: - || not checkable || a requirement on definitions; L31 and L32 compute what stands behind it
* L35 028 page 33 r01–r03 [other] There is no general procedure for replacing the inadmissible definition by an admissible one. || claim: - || repair: - || not checkable || a statement about all definitions; no finite search decides it
* L41 029 r17.6 [reading] The relation is called R. || claim: - || repair: - || not checkable || first: keep. The same letter as in r11 to r14; no claim depends on it
* L43 029 r19.1 [reading] The letter R above the cancelled line belongs to that line. || claim: - || repair: - || not checkable || first: change to nothing. Nothing is computed with it

**proofs.md on the lecture account**

Verdict: *gap at step 3*: the conclusion about the upper bound is not drawn on the page. Nothing computed contradicts the lecture account; its “no law of the admitted sort” is to be taken of the rule, not of the number b (L34).

## n04 (page030, page031, page032, page033)

claims listed 37; PASS 31; FAIL 1; not checkable 5; repairs shown in the ink 0

**FAIL**

* L02 030 r03.$x$ (struck) [step] By fixing x one gets from A(x,y) a predicate A(x,c), as the property of being smaller than c || claim: giving x the value c in x<y yields {x : x<c} || repair: r03: $x$ (after 'fixierung von') -> $y$ || fails on the paper || slip on the cancelled sheet: x is plain in the ink. He first wrote A(x_0,y) (struck in r03) and in r05 a phrase ending in x_0 (struck, not in text.md), where fixing x is right; both were changed to c in the second place, and the x of 'Fixierung von x' was left. Meant: y

**not checkable**

* L13 030 r11.4 [reading] The letter y of 'fulfilled for one y' stands on the cancelled sheet and is no valid text || claim: - || repair: - || not checkable || first: $y$ -> removed; a question of layers, not of value. The letter belongs to the clause computed in L04, which needs it; that agrees with the first reader's placing it in the cancelled clause
* L34 031 r01.1 [reading] The sign read as F before 'zu S. 21' is a formula letter || claim: - || repair: - || open || first: open, - | $F$; no formula or statement of the page uses an F, so no calculation bears on it
* L35 031 r11-r13 [other] Numbers as given by the axioms and by the present standpoint have the character of ordinal numbers || claim: - || repair: - || not checkable || informal
* L36 033 r17-r18 [other] The two works are of 1884 and 1888 || claim: - || repair: - || not checkable || a fact of bibliography, not a calculation
* L37 033 r10-r14 [other] Without a circle the realm of the abstract can only be general logic || claim: - || repair: - || not checkable || informal

**ledger lines that name the lecture account**

* L12 030 r23-r24 [domain] The same holds of the characteristic of cardinal number || claim: equinumerosity (one-one correspondence) on the subsets of 4 things: sym, trans, 5 kinds || repair: - || holds as read || carried out in the lecture on page 035

**proofs.md on the lecture account**

## The account in lecture/lecture.md

## n05 (page034, page035, page036, page037, page038)

claims listed 46; PASS 37; FAIL 3; not checkable 6; repairs shown in the ink 1

**FAIL**

* L06 034 r14.1-8 [step] Axiom 2 (one and only one number follows on none) follows from a being no image. || claim: for every chain s with a in s: the only thing of s without predecessor in s is a || repair: r14: reason 'secondly' alone -> would need also minimality of K || fails on the paper || existence half holds, uniqueness half does not follow from the reason given: countermodel a chain with a second beginning; read in r14, nothing more stands there; no slip of the pen but a short proof: it follows by L39 (p. 5 says the same of its variant with a distinguished 1)
* L09 034 r19.10-15 [step] As the letters stand: to an object corresponds the thought a of the object f(a). || claim: f sends a thought to its object; f defined on all objects and all its values thoughts || repair: r19.11: a after 'thought' -> would be after 'object' (r19.7) || fails on the paper || p. 33 wants f defined on the whole system and r20 wants thoughts as values: both fail; ink: small a above the end of the thought-word, long insertion stroke directly after it, no mark at r19.7: slip of the pen in placing the insertion
* L24 037 r02.1-2 [reading] As read, a minus stands after P in the clause 'falls P auf ein ding a zutrifft'. || claim: clause with ~P(a) & F(a,b) -> P(b); same relation as L23? || repair: r02.2: - -> nothing || holds with a change || first: standing reading fails, L40 passes; if the dash were only punctuation no claim would be sensitive to it; ink: bare paper between P and the next stroke

**not checkable**

* L41 034 r03-r12 [provable] Theorem 1 as a whole. || claim: - || repair: - || not checkable || needs an infinite domain; its steps are L01-L07, L39
* L42 034 r17-r18 [provable] Theorem 2 as a whole. || claim: - || repair: - || not checkable || about a non-mathematical totality, and refuted as a set on p. 40; its logical step is L08
* L43 034 r20.1-5 [other] The relation of object and thought is one-one. || claim: - || repair: - || not checkable || informal, asserted without a reason
* L44 034 r21.5-13 [other] There are objects of thought that are no thoughts. || claim: - || repair: - || not checkable || informal
* L45 038 r15-r18 [step] The same procedure applied to the most general concept of number gives a number exceeding all. || claim: - || repair: - || not checkable || a heuristic question; exact form on pp. 39-40
* L46 038 r20 [other] Such a contradiction does come about. || claim: - || repair: - || not checkable || depends on pp. 39-40

**proofs.md on the lecture account**

## The lecture account
Nothing in `lecture/lecture.md` on these pages is contradicted. It could add that the uniqueness half of axiom 2 is missing
in the proof of theorem 1.

## n06 (page039, page040, page041, page042)

claims listed 40; PASS 33; FAIL 2; not checkable 5; repairs shown in the ink 2 (both page 041, both words the reading had passed over)

**FAIL**

* L24 041 r11.5-r11.10, r13.1-r13.2 [other] Cantor's theorem as the clause states it, comparing the set of subsets with the set. || claim: no predicate of comparison: nothing to evaluate || repair: r11.8+: nothing read -> grössere mächtigkeit || holds with a change || fails as incomplete, not as false; mended by L25
* L32 041 r26.7-r27.11 [other] By the statute this member would have to belong to the club if it does not belong to it. || claim: main clause without a finite verb || repair: r26.8+: nothing read -> vereinsstatut müsste || holds with a change || fails as incomplete, not as false; mended by L33

**not checkable**

* L14 040 r09-r11 [other] This is the consistent generalisation of Frege's method of proof, which therefore cannot be accepted. || claim: - || repair: - || not checkable || judgement about a method
* L15 040 r12-r13 [other] If all numbers together are contradictory, all objects of thought are so all the more. || claim: - || repair: - || not checkable || informal comparison; the page gives a proof of its own next (L16-L18)
* L34 042 r00-r03 [other] The paradoxes show that unrestricted operating with sets, and an ideal realm of all objects of thought, are inadmissible. || claim: - || repair: - || not checkable || conclusion of method from L12, L18, L22; the adjective in r02 is not touched by any calculation
* L35 039 r11-r13 [other] Cantor's theorem and its proof can be put into Frege's vocabulary. || claim: - || repair: - || not checkable || claim about a formal system not written down here
* L40 042 r10-r11 [equivalence] Every statement about a set is a transformed ordinary predication. || claim: three sample forms, domains up to 2 || repair: - || not checkable || samples pass; the general claim is about all statements. It fits statements in which M occurs only after 'belongs to', not those in which M is itself an element

**proofs.md on the lecture account**

## The lecture account
No calculation contradicts `lecture/lecture.md` on these pages.

## n07 (page043, page044, page045, page046, page047)

claims listed 41, PASS 34, FAIL 1, not checkable 6, repairs shown in the ink 1

**FAIL**

* L34 047 r21.1 [reading] The fragment stands in the running text as a formula. || claim: parse R(x,y || repair: r21.1: as read -> struck out || holds with a change || first: struck, with the field r13-r22; standing reading is no formula, the proposal removes it. The same diagonals take r17.1 (a word, no calculation)

**not checkable**

* L36 043 r13-r19 [other] A predicate is a mutilated statement; "red" as a quality independent of us. || claim: - || repair: - || not checkable || informal
* L37 044 r12-r16 [other] One may not assume that every statement is a thing existing in itself; it is the same mistake as with the part-segments. || claim: - || repair: - || not checkable || philosophical; only the segments (L05) can be computed
* L38 045 r01-r09 [other] The reduction to logic is only apparent; nothing is gained for the existence of the number series. || claim: - || repair: - || not checkable || philosophical; the figure is checked in L06-L08
* L39 045 r13-r14 [other] Order of the notations: algebraic, Peano, Frege, Russell. || claim: - || repair: - || not checkable || history
* L40 047 r04-r11 [other] On the basis of number theory the reals can be tried; the predicates won from Seq and = as a fixed totality. || claim: - || repair: - || not checkable || programme, infinite domain; carried out on page 50
* L41 047 r21 (struck) [other] Definition by recursion: scheme for R(x,y,1). || claim: - || repair: - || not checkable || the right side is only dots, the second line broken off

**proofs.md on the lecture account**

Against `lecture/lecture.md`: my calculations contradict nothing that it says about these pages.

## n08 (page050, page051, page052, page053)

claims 45, PASS 39, FAIL 1, not checkable 5, repairs shown in the ink 1

**FAIL**

* L32 053 r06.11 [reading] Zermelo originally admitted also things that are not (r06.11). || claim: ex x.(Ding(x)&~Ding(x)); ex x.(Ding(x)&~Menge(x)) || repair: r06.11: dinge -> mengen || holds with a change || first: left open between the two; the standing word makes the sentence contradictory

**not checkable**

* L01 050 r00-r02 [other] Definitions by recursion do not fit the formalism without more; already addition and multiplication take trouble. || claim: - || repair: - || not checkable || undefinability over the infinite domain; no finite check decides it
* L42 050 r22 [other] No formula of the earlier class defines V. || claim: - || repair: - || not checkable || strong form of L15; needs the infinite domain
* L43 052 r19 [other] The two restrictions are enough to avoid the paradoxes. || claim: - || repair: - || not checkable || a consistency claim; no finite model exists to test it
* L44 052 r11-r14 [other] The axioms for integers and reals can be united in one system. || claim: - || repair: - || not checkable || programme, needs infinite models
* L45 050 r14.11 [reading] Example of a relation between two predicates; name open. || claim: - || repair: - || not checkable || first: a name only, no formula stands beside it, so no candidate can be computed

**proofs.md on the lecture account**

## Against the lecture account

## n09 (page054, page055, page056, page057)

45 claims listed, 37 PASS, 2 FAIL, 6 not checkable, 5 repairs shown in the ink (all repeat changes of the first reader; 1 required by calculation)

**FAIL**

* L05 054 r09.2–r09.5 [provable] from 2), 3), 4) the foundation of analysis results || claim: is a set with property 5) obtainable from 2),3),4)? closure of the sets of finite rank || repair: r09.5: 4) → 4), 5) (or 5) named beside them) || fails on the paper || sets of finite rank are closed under 2),3),4) (checked up to rank 4) and none satisfies 5): no number set without 5). first formalisation, 5) not used: fails. The ink has plainly 2), 3), 4) and no further figure. Not a slip of the pen but short speech: 'dann' takes axiom 5), just stated, as given; that version is L41
* L07 054 r15 [axiom] to every set of mutually disjoint sets there is a set of representatives || claim: all disjoint families over 4 things: some subset of the union meets each member in exactly one thing || repair: r15.7: elementfremden → elementfremden, nicht leeren || fails on the paper || 52 disjoint families have none, e.g. the family whose only element is the null set; all contain the null set: True. fails exactly for the families that contain the null set; no outline between r15.7 and r15.8 nor after r15.8. An omission of the writer, made good in r20–r21; no change entered

**not checkable**

* L25 055 r17.13 [reading] the condition dropped is that the extent of P be a set || claim: - || repair: r17.13: ¤ → $P$ || holds with a change || first: no calculation distinguishes the letter; P is the only predicate for which r03–r08 made the condition; decided by the ink
* L41 054 r09 [provable] given 5), axioms 2) to 4) suffice for analysis || claim: - || repair: - || not checkable || corrected version of L05; infinite sets
* L42 056 r01–r02 [other] with all possible concept formations the system of things is uncountable || claim: - || repair: - || not checkable || infinite system; Cantor, see L27
* L43 056 r02.4 [reading] the axioms are Zermelo's (Z. with an ending) || claim: - || repair: r02.4: ¤- → zermeloschen || holds with a change || first: a name, no calculation; Latin Z with a small shorthand ending is in the ink; left to the first reader's change
* L44 054 r16.12 [reading] 'nun' or 'nur' before the second set || claim: - || repair: - || open || first left it open: nun | nur; the construction is the same with both
* L45 056 r10–r11 [other] all of elementary number theory is obtained finitely || claim: - || repair: - || not checkable || programme, informal

**proofs.md on the lecture account**

**4. Analysis from 2), 3), 4)** (r09).
Verdict: fails if taken by itself: the sets of finite rank are closed under the three axioms and contain no infinite set (L05). Meant is: 5) being given (L41, not checkable). The ink names only the three. `lecture/lecture.md` judges the same; the calculation agrees.

## n10 (page058, page059, page060, page061)

claims listed 55, PASS 50, FAIL 3, not checkable 2, repairs shown in the ink 0

**FAIL**

* L13 059 r22.1 [arithmetic] In the second case a = bq+r < bq+q. || claim: a==b*q+r < b*q+q for q, r with bq<a<b(q+1) || repair: r22.1: bq+q -> bq+b || fails on the paper || formalisation unchanged. Slip of the pen for b: r21.2 gives b(q+1) = bq+b. The last sign has the round head and long descender of q, unlike the b with high loop in the same row. The struck start of r21 (q.b<) shows him passing between the two orders. The small low sign after r is not in the reading; it does not affect the claim. Computed: 1238 counterexamples with a<60, first a=3 b=2 q=1 r=1
* L14 059 r22.1 [arithmetic] The remainder satisfies r < q. || claim: r<q for the same q, r || repair: r22.1: r<q -> r<b || fails on the paper || same slip as L13; the underlined second formula also has q with descender. r<b is the correct bound. Computed: 1238 counterexamples with a<60, first a=3 b=2 q=1 r=1
* L42 059 r22.1 [reading] The reading with q twice stands (called a slip by the first reader). || claim: a==b*q+r<b*q+q and r<q || repair: r22.1: q -> b in both places || fails on the paper || first: kept, no other reading proposed. the calculation contradicts the formula and confirms the first reader's note on the slip; the ink keeps the reading. Computed: reading kept (q, q): False; b in both places: True

**not checkable**

* L54 059 r15.1-r15.21 [other] The hypothetical statement 'if n has the property, so has n+1' is admissible in finite reasoning. || claim: - || repair: - || not checkable || informal: a thesis about the finite standpoint
* L55 061 r14.4-r14.10 [other] Every transfinite proof can be turned into a finite one (put as what would have to be shown). || claim: - || repair: - || not checkable || informal; the page only demands it. No other claim on page 061

**earlier decisions the calculation contradicts**

* L42 059 r22.1 [reading] The reading with q twice stands (called a slip by the first reader). || claim: a==b*q+r<b*q+q and r<q || repair: r22.1: q -> b in both places || fails on the paper || first: kept, no other reading proposed. the calculation contradicts the formula and confirms the first reader's note on the slip; the ink keeps the reading. Computed: reading kept (q, q): False; b in both places: True

**proofs.md on the lecture account**

## The lecture account
`lecture/lecture.md` calls r22 on page 059 a real slip "without consequence". The slip is confirmed. No later step on
these pages uses the bound, but the uniqueness noted beside it does need r < b (L16). Nothing else is contradicted.

## n11 (page062, page063, page064, page065)

claims listed 37, PASS 30, FAIL 2, not checkable 5, repairs shown in the ink 0

**FAIL**

* L29 065 r15 [provable] The law of double negation no longer holds for the negations just stipulated. || claim: ~~F -> F, negations of quantified sentences replaced by the stipulated opposites, is refused for F = all x. P(x), ex x. P(x); P decidable || repair: r15.12–13: doppelten verneinung → ausgeschlossenen dritten || fails on the paper || The stipulated double negations return to F at once. Ink: 'doppelten' and 'verneinung' as in the struck r20, not the outline of r17. Not a misreading: either left from the struck formulas or meant as in L28
* L30 065 r11, struck part [provable] Struck: double negation of the general statement cannot be inferred. || claim: ~~(all x. P(x)) -> (all x. P(x)) is refused, P decidable, ordinary negation || repair: - || fails on the paper || first read the struck formula with two bars; the ink agrees. The writer struck it: for decidable P it can be inferred; only for arbitrary P is it refused. Not a slip in the valid text

**not checkable**

* L36 062 r12–r15 [other] The interpretation as conjunction and disjunction is kept transfinitely and is impossible finitely, since the numbers are no finished totality. || claim: - || repair: - || not checkable || Informal, infinite domain
* L19 063 r15.1 [reading] The sign in front of the two formulas is a label. || claim: - || repair: - || not checkable || first: German capital or small a; a label enters no calculation; the ink shows a corrected letter in brackets
* L22 063 r20–r28 [other] To deny a general judgement would mean that a theorem cannot be set up, which is no precise mathematical statement. || claim: - || repair: - || not checkable || Informal: speaks of what can be established
* L23 064 r15–r21 [other] An existential statement over an infinite domain only alludes to a known example, as with the continuous nowhere differentiable function. || claim: - || repair: - || not checkable || Informal; the example needs analysis
* L37 064 r02–r08 [other] A finding corresponds to an experimental fact, a hypothetical sentence to a law of nature; also page 065 r00–r04. || claim: - || repair: - || not checkable || Informal comparison

**proofs.md on the lecture account**

## Against earlier accounts
* `first/page065` calls r15 a conflict and `lecture/lecture.md` calls it a probable leftover. L28 shows that it can also stand as a remark about the laws; the calculation does not decide which was meant.
* `first/page065` (closing remark) says that under both stipulations double negation is trivially valid for decided P: confirmed by L29.
* Nothing else in the lecture account is contradicted.

## n12 (page066, page067, page068, page069)

claims listed 37; PASS 31; FAIL 0; not checkable 6; repairs shown in the ink 0

**not checkable**

* L50 068 r03.6-r06.10 [other] All consistency proofs so far exhibit a system, directly or by reduction. || claim: - || repair: - || not checkable || a survey, not a theorem
* L51 068 r19.4-r20.10 [other] The consistency of the pairs follows from that of the positive reals. || claim: - || repair: - || not checkable || needs all proofs from the axioms; what it rests on is L30 to L34
* L52 069 r04.10-r08.2 [other] In general: consistency is to be proved by exhibiting a system. || claim: - || repair: - || not checkable || needs infinite domains
* L53 069 r15.1-r15.12 [other] The principle is a transfinite one. || claim: - || repair: - || not checkable || about method; the finite side is L44
* L54 069 r18.14 [reading] The relation is named $\mathit{Seq}$ (also page 068 r12.15). || claim: - || repair: - || not checkable || first keep (both pages); a name, no claim depends on it
* L55 066 r15.7 [reading] The prime is named $p$. || claim: - || repair: - || not checkable || first keep; a name, no claim depends on it

**proofs.md on the lecture account**

## The lecture account
`lecture/lecture.md`, section 6, says nothing the calculation contradicts.

## n13 (page070, page071, page072, page073)

34 claims listed; 26 PASS, 1 FAIL, 7 not checkable; 1 repair shown in the ink

**FAIL**

* L14 070 r07.1–r07.2 [reading] The formula of r07 with the further closing bracket as read. || claim: bracket balance of (Ind)(R)~A(R)) || repair: r07.2: ) → nothing || holds with a change || One bracket too many.

**not checkable**

* L28 070 r17 [other] The transition is on a much higher level of abstraction. || claim: - || repair: - || not checkable || informal; that the quantifiers range over relations and domains is seen, not computed
* L29 070 r08 [other] The opposite of r07 is the consistency. || claim: - || repair: - || not checkable || identifies unsatisfiability with contradiction; whether it agrees with the notion of p. 71 r02–r04 is a question of completeness, for the number axioms with induction not decidable by this checker
* L30 071 r08–r12 [other] A finite proof of consistency is possible in principle if and only if two conditions hold. || claim: - || repair: - || not checkable || informal
* L31 071 r13–r15 [other] The axioms can be written down in the logical formula language. || claim: - || repair: - || not checkable || informal as a general statement; for the number axioms carried out on pp. 46–47
* L32 071 r16–r18 [other] Inference is reducible to a restricted, enumerable series of processes. || claim: - || repair: - || not checkable || informal here; needs the calculus of pp. 74 ff. and 86
* L33 071 r07 [other] Hilbert's Heidelberg lecture was in 1904. || claim: - || repair: - || not checkable || historical; no calculation
* L34 072 r02–r03 [other] The problem thereby becomes a finite one. || claim: - || repair: - || not checkable || informal; L19 shows only that the single figure can be tested finitely

**proofs.md on the lecture account**

## The lecture account
No calculation contradicts `lecture/lecture.md`. Its remark that "contradiction" changes its meaning between pages 70 and 71 agrees with L29.

## n14 (page074, page075, page076, page077)

claims 52, PASS 50, FAIL 0, not checkable 2, repairs shown in the ink 0

**not checkable**

* L51 074 r07–r09 [other] With all valid combinations and a method of detaching premisses all elementary inferences are obtained. || claim: - || repair: - || not checkable || Informal: 'elementary inference' is not defined apart from this. One case is L03.
* L52 074 r10 [other] The question of the valid combinations is completely solved. || claim: - || repair: - || not checkable || Statement about the state of research; the method behind it is checked in L15 and L16.

**proofs.md on the lecture account**

## Against the lecture account
No contradiction. Its inference that either pair of negation formulas serves for the exercises of 076 is confirmed (L25, L26).

## n15 (page078, page079, page080, page081)

83 claims listed: 79 PASS, 2 FAIL, 2 not checkable; repairs shown in the ink: 2 (78 r05.1, 81 r15.5); 1 fault on the paper (78 r23.1); 1 open (78 r24.1)

**FAIL**

* L04 78 r05.1 [step] In the same way one finds the formula for the second member. || claim: as read: bracket after A not closed || repair: r05.1: $(a)(A(a \& Ba) \to (a)Ba$ → $(a)(A(a) \& Ba) \to (a)Ba$ || holds with a change || not a formula: expected ), found &, at sign 8. as read not a formula; after a stands a small inked-over sign where the closing bracket belongs
* L24 78 r23.1 [equivalence] The corresponding law for a conclusion without a. || claim: all a.(fB(a) -> fA) <-> ex a.(fB(a) -> fA) || repair: r23.1: $(Ea)(\mathfrak{B}a \to \mathfrak{A})$ → $((Ea)\mathfrak{B}a \to \mathfrak{A})$ || fails on the paper || countermodel (2, {'fB': {(1,)}, 'fA': False}, {}). left to right holds, right to left fails with two things. Slip of the pen: the large bracket stands plainly, though squeezed in, between (Ea) and B; meant is the bracket before (Ea), as in r21 and as the rule for (Ea) requires (L25)

**not checkable**

* L82 81 r01-r02 [other] The term with epsilon is a function of a predicate, beta a function of a statement. || claim: a remark on what the signs apply to || repair: - || not checkable || informal
* L83 81 r25 [other] The term shall be determined by the extent of the predicate. || claim: a demand, met by the axiom r28.1 (see the claim on both axioms) || repair: - || not checkable || informal

## n16 (page082, page083, page084, page085)

claims listed 64, PASS 56, FAIL 5, not checkable 3, repairs shown in the ink 11

**FAIL**

* L10 82 r21.1–r21.5 [provable] With Za & Zb presupposed in the equality axiom the system still serves, so a'=b' -> a=b should hold for numbers. || claim: r16-r20, a=a, Za & Zb -> (a=b -> (Aa -> Ab)) |- Za & Zb -> (a'=b' -> a=b) || repair: drop the premise, or add Za → Zδ(a) || fails on the paper || the page does not state this consequence, it is the counterpart of r11; the ink of r21.5 is clear; page 115 has the premise struck, which mends it (L11); computed: countermodel of 4 things: all axioms r16-r21 hold, yet 0'=2' without 0=2 (d(0') need not be a number)
* L24 83 r21–r22 (struck) [step] From this the description of the least number may be formed. || claim: Sol G without hypothesis || repair: - || fails on the paper || rule 2)) needs Sol outright; it fails for an empty A; struck by the writer and repaired on page 84; computed: Sol without the hypothesis fails for an empty predicate, so rule 2)) does not give the description
* L30 84 r10.1 [reading] The formula as read: Sol of the least-number formula with hat and index. || claim: exactly one a with Ga, all A on 0..5 || repair: r10.1: $(Sol \hat{\mathfrak{A}}_A)$ → $(Sol \mathfrak{K}_A)$ || holds with a change || first: change; the letter with the hat is taken as the letter of 83 r12; it fails for the empty A; computed: Sol of the least-number formula: fails for the empty predicate (63 of 64 predicates pass)
* L35 84 r15.1 [reading] The formula as read, with the least-number letter under a hat. || claim: all a.(Aa <-> Ba) -> G(kappa B) || repair: r15.1: $(a)(A a \rightleftarrows B a) \to \hat{\mathfrak{A}}_A(\kappa_a B a)$ → $(a)(A a \rightleftarrows B a) \to \mathfrak{K}_A(\kappa_a B a)$ || holds with a change || first: change; fails for empty A and B; the repaired formula is L36; computed: with the plain least-number formula the line fails for empty A and B
* L52 85 r13–r15 [provable] The least-number principle can be the axiom in place of induction, with the formula of r15 added. || claim: least-number principle, r15, a' != 0, recursion equations, order comparable and transitive |- induction || repair: r15: add $a < a'$ || open || first formalisation, order defined as on page 116: a countermodel exists; r15 alone is not enough; whether he took a<a' for granted (it is among the order facts of page 8) the page does not say; see L53; computed: countermodel: numbers and one thing w with w'=w above them; least-number principle, r15, a'!=0, d and order all hold, induction fails (a<a' fails at w)

**not checkable**

* L62 82 r14–r15 [other] No predicate for being a number is needed as long as nothing else can be substituted. || claim: - || repair: - || not checkable || informal: about the range of substitution
* L63 83 r06 [other] With the formula of r05 the introduction of the schema becomes superfluous. || claim: - || repair: - || not checkable || depends on the system with function variables of pages 101-102
* L64 82 r25 [other] The same for several parameters. || claim: - || repair: - || not checkable || no formula given; the one-parameter form is L13

**ledger lines that name the lecture account**

* L11 82 r21.5 [provable] With the equality axiom as on page 115, or with d(a) a number, the derivation goes through. || claim: instances written out, propositional consequence || repair: - || holds as read || supports Q15 of lecture.md by calculation; computed: goes through with Za -> Zd(a) added, and with the equality axiom of page 115 (premise dropped, Za -> a=a)
* L59 85 r16, r22.2–r22.5 [other] The assumption is weaker than the least-number principle and a sharpening of the choice axiom. || claim: least => second line of r21, not conversely ; choice axiom does not give it || repair: - || holds as read || needs b<b'; contradicts the wording of lecture.md, section 7, that this function gives the least number; computed: the least number has the property of r21 (given b<b'); not conversely: A={0,2}, chosen 2; and the choice axiom alone does not give it: A={0,1}, chosen 1

**proofs.md on the lecture account**

**Against the lecture account.** `lecture/lecture.md`, section 7, says that induction is obtained from an ε "whose value is the least number" (page 085, S7-S11). The second property asks only that the predecessor of the chosen number lack A; for A = {0, 2} the value 2 is admitted (L59). The least-number ε belongs to page 98.

## n17 (page086, page087, page088, page089, page090)

claims 68, PASS 59, FAIL 6, not checkable 3, repairs shown in the ink 9 tokens (page 88: 3, page 89: 6; 1 of them new: page 88 r08.12)

**FAIL**

* L19 88 r08.3–r08.12 [step] For the remaining variables one makes any number replacement (as read), and then all variables are gone. || claim: B→B, (B→B)→0=0 / 0=0: remaining formula variable B, only numerals allowed || repair: r08.12: zahlersetzung → spezielle ersetzung || holds with a change || A number cannot be put for a formula variable (86 r18–r19). The repair also closes the gap the first reader noted at 88 S4 and agrees with the account in lecture.md (its Q6).
* L25 88 r15–r16 (r16.1) [reading] As read ("ja"): the start formulas do not arise from an axiom by substitution. || claim: no leaf after step 3 is an axiom instance || repair: r16.1: ja → eventuell || holds with a change || first: "ja" fails, most leaves remain instances. The sign is a long J with a head stroke, as in the gallery for "eventuell"; "ja" has a foot loop.
* L39 89 r18–r21 (r21.8) [reading] As read ("ersten"), taken as first in the proof: one goes back to a first end formula of the induction schema. || claim: two inductions one above the other: number term of the topmost is a numeral? || repair: r21.8: ersten → letzten || holds with a change || first: "ersten" fails if it means the order of the proof, but passes if it means the first one met going back; so the calculation allows and does not force the change. Ink: no loop at the foot, which every "ersten" of the gallery and the struck word in the same row have.
* L45 89 r22.1, r23.1, r24.5, r24.10, r24.12; 90 r00.6 [reading] As read: the chain is written with one letter (𝔄), the step proved on page 90 with another (𝔎). || claim: are the formulas proved on page 90 the second premises of the chain? || repair: r22.1, r23.1, r24.5, r24.10, r24.12: 𝔄 → 𝔎 || holds with a change || first: the letter has the tall stem with a hook to the right, as on 90 r00; the 𝔄 of 90 r10 is an open loop without hook. 𝔄 on both pages would pass too; the ink of 90 r00 excludes it.
* L51 90 r02–r03 [step] The same, taken to the letter for the replacement of one single induction. || claim: two inductions of equal length side by side, one replaced || repair: - || fails on the paper || Not a fault of reading: the measure falls only when all lowest inductions of greatest length are treated. The first reader says page 92 adds this. The page is short, not wrong.
* L58 90 r11–r20 [step] (struck) The b may contain variables, and still a:=b1 in the premise gives A~→B~b1. || claim: Ba=(x)R(a,x), b1=a', b2=0: is the translated premise with a:=b1 equal to the translation with b1? || repair: - || fails on the paper || It is not: the substitution also changes b1 inside the translated formula (R(a',a'') for R(a',a')). This is a reason why the draft had to be given up; the first reader had supposed it. The page is crossed out.

**not checkable**

* L66 87 r20.1 [reading] Unread place, taken for a formula. || claim: - || repair: - || not checkable || first: a drawing, not writing. The ink shows one line with end bars and a V: one predecessor, two predecessors, just the cases of L13.
* L67 88 r04.13 [reading] Unread place at the row end. || claim: - || repair: - || not checkable || first: a drawing, one line with end bars and an arrow upwards; it fits L16.
* L68 90 r06 [provable] The signs (a), (Ea) can be removed from a proof of 0≠0. || claim: - || repair: - || not checkable || Announced only; the argument is on pages 91–92, not in this folder.

**ledger lines that name the lecture account**

* L38 89 r13.5–r13.7 [other] An order is necessary in removing the functions. || claim: f1(f2(0)) and f2(f1(0)): neither function can be removed first throughout; the procedure of r14–r17 does both || repair: - || holds as read || lecture.md says "in reverse order of introduction". Right only as the order of the outer induction: inside each pass the earlier functions in the arguments are computed first.

**proofs.md on the lecture account**

Verdict: **complete as read**; the inner computation in step 3 is left to the reader. The account in `lecture/lecture.md` ("in reverse order of introduction") holds for the outer induction only: neither the order of introduction nor its reverse can be carried out one function at a time (L38).

## n18 (page091, page092, page093, page094)

claims listed 54; PASS 43; FAIL 4; not checkable 7; repairs shown in the ink 1

**FAIL**

* L11 92 r13–r17, r24–r25 (with 91 r23–r27) [step] Going on above the obstacle one meets again a proof of the same kind, so that in the end all starting formulas are right numerical formulas. || claim: proof of 0=0: (x)(x=0)->a'=0; (x)(x=0)->(a)(a'=0); (a)(a'=0)->0'=0; 0' not 0; not (x)(x=0); 0=0. End-piece list {0}; truth of every starting formula || repair: no single sign repairs it || fails on the paper || Not a slip of the pen, a gap of the method. The end piece contains only the functional 0; then the axiom above the obstacle becomes 0=0 -> 0'=0, which is wrong. S06: with one common list {0..n} the axiom formula is never a propositional identity for all a in the list (n up to 12). S01: in this example a longer common list makes the formulas true, S02: a list for each quantifier separately repairs the example; the page has neither. The list is confined to the end piece in underlined words (91 r23
* L15 92 r13.7 [reading] We have to go back from the formulas with z1 to zn. || claim: F->B1,..,F->Bn give F->B1&..&Bk for k,n up to 5 || repair: r13.7: last index n → k || fails on the paper || first: kept n as a slip. For n<k the conclusion does not follow, for n=k it does (S03). The ink has a double hump, no tall stroke, unlike k in r07 and r11: slip of the pen, k is meant; or n is a fresh name for the same number. No change.
* L22 93 r17 (r14.2) [arithmetic] eps_b(B a,b) is the least divisor of a other than 1, given as an example where Sol_b B(a,b) holds with a as parameter. || claim: a=1..120: a least divisor other than 1 exists || repair: r17.5: 1 → 0 tried, or 'a other than 1' added || fails on the paper || Fails only at a=1; passes for a=2..120 (S04). With 0 for 1 Sol_b holds for all a, but then r19 fails (S05), so 1 is right. Tacit condition a other than 1; the 1 is plain in the ink.
* L25 93 r18.1 [reading] eps_a A(a,c) is the least common divisor other than 1 of a and c: a at once the bound variable and the number divided. || claim: number of a in 2..120 with a = least common divisor of a and its least divisor || repair: r18.1: bound letter other than a || fails on the paper || first: kept as a loose notation. Taken to the letter every prime satisfies it, so there is no unique a and the nested eps would not be allowed. The ink has a in index, bracket and at the row end: loose notation on the paper, a new letter x is meant for the bound place.

**not checkable**

* L48 91 r11–r12 [other] A proof can be resolved into a tree as before. || claim: - || repair: - || not checkable || Informal; depends on pages 87-88.
* L49 91 r18–r19 [other] Between the lowest obstacles and the end formula the free variables can be removed. || claim: - || repair: - || not checkable || Informal; depends on the procedure of page 88.
* L50 91 r27.6–r27.15 [other] Within the end piece the functionals can be reduced to numerals. || claim: - || repair: - || not checkable || Depends on the recursions of pages 88-89.
* L51 92 r19–r22 [other] Combined with the procedure for induction each round cuts off a treatable end piece. || claim: - || repair: - || not checkable || Informal; the length count is L18, the gap L11.
* L52 93 r07–r08 [other] In the proof of Sol A only eps with Sol already proved may be used. || claim: - || repair: - || not checkable || A rule, laid down and not asserted; it gives the order for 'last introduced' (r22).
* L53 94 r05 [other] The substitution of eps is avoided; at most an earlier eps is substituted. || claim: - || repair: - || not checkable || A statement about the whole proof; L28 shows it for an instance.
* L54 92 r10 (struck) [other] (B & C) & D stands under r09 and is struck. || claim: - || repair: - || not checkable || A fragment, nothing is asserted.

**proofs.md on the lecture account**

With the list {0} the premise of the obstacle becomes 0=0 -> 0'=0: a wrong starting formula, although the thread length has dropped. A common list {0..n} never makes this axiom formula a propositional identity (S06, tried to n=12): it produces the functional n+1. In this example a longer list happens to make the formula true (S01), and a list for each quantifier repairs it (S02); neither is on the page. The first reader and `lecture/lecture.md` name this gap; the calculation confirms it with an instance.

## n19 (page095, page096, page097, page098)

98 claims listed, 88 PASS, 8 FAIL, 2 not checkable, 3 repairs shown in the ink (page 95 r08.1, page 97 r13.2, page 98 r22.3)

**FAIL**

* L06 95 r04.5 [other] The formula of r04 is what the scheme puts in place of T(eps): it must be equivalent, under Sol, to T of the thing described. || claim: ((ex a. D(a)) & (all a. all b. (D(a) & D(b) -> a = b))) -> ((ex a. T(a)) <-> (all a. (D(a) -> T(a)))) || repair: r04.5: $(Ea)\mathfrak{T}a$ -> $(Ea)(\mathfrak{A}a \& \mathfrak{T}a)$ || fails on the paper || abbreviation or slip of the writer: first conjunct dropped; the full form stands in r03; the program finds that the full form passes; nothing between the quantifier and T in the ink; same in r05.5
* L12 95 r08.1 [reading] Control: a' instead of 0 as second argument of the first premiss. || claim: K(e,a') for all a, K(e,a)->K(e,a') give K(e,0) || repair: r08.1: $\mathfrak{K}(\varepsilon, a')$ -> $\mathfrak{K}(\varepsilon, 0)$ || holds with a change || first: this is the rejected alternative, listed so that the choice of 0 rests on a computation
* L15 95 r14.1 [other] The antecedent of the chain is a well-formed formula. || claim: brackets of '(Eb)(Ab & K(b,a)' balance || repair: r14.1: $(Eb)(\mathfrak{A}b \& \mathfrak{K}(b, a) \to$ -> $(Eb)(\mathfrak{A}b \& \mathfrak{K}(b, a)) \to$ || fails on the paper || slip of the pen: one closing bracket before the arrow where two are needed; r18 has the same formula complete; also the unbalanced typed formula
* L45 96 r26.4 [equivalence] The first formula of r26 is the replacement of the premiss of the rule in r25. || claim: ((ex a. Du(a)) & (all a. all b. (Du(a) & Du(b) -> a = b))) & (all z. ((ex a. D(a,z)) & (all a. all b. (D(a,z) & D(b,z) -> a = b)))) -> (((ex a. ex b. Du(a)) & D(b,v) & (B(a) -> C(a,b,v))) <-> (all a. all b. (Du(a) & D(b,v) -> (B(a) -> C(a,b,v))))) || repair: r26.4: $(Ea)(Eb) \mathfrak{A} (a,u) \& \dots \& (\mathfrak{B} a \to \mathfrak{C} a,b,v)$ -> $(Ea)(Eb)(\mathfrak{A} (a,u) \& \dots \& (\mathfrak{B} a \to \mathfrak{C} a,b,v))$ || fails on the paper || taken sign for sign the existential signs govern only the first conjunct; slip of the pen: the bracket pair is not written, r04 and r17 have it; with the bracket the next line passes
* L48 96 r27.6 [reading] From the first formula of r26 one gets the formula of r27, as it stands with c as last letter. || claim: ((ex a. Du(a)) & (all a. all b. (Du(a) & Du(b) -> a = b))) & (all z. ((ex a. D(a,z)) & (all a. all b. (D(a,z) & D(b,z) -> a = b)))) & (all v. (ex a. ex b. (Du(a) & D(b,v) & (B(a) -> C(a,b,v))))) -> (ex a. (Du(a) & (B(a) -> (ex b. (D(b,v) & C(a,b,c)))))) || repair: r27.6: $\mathfrak{C} a,b,c$ -> $\mathfrak{C} a,b,v$ || open || first: c or v was left open. c fails, v passes (next line); a, b and u in the last place are no candidates: r28 and r26 have v there. The ink is a thick filled hook with an arm up to a dot, a correction; it can be v written over c, but does not show v plainly
* L60 97 r10.6 [equivalence] The formula abbreviated in r10 is the one behind the existential sign in r08. || claim: ((E -> F) & (~E -> Z)) <-> (((E -> F) & ~E) -> Z) || repair: r10.6: $\dots \& \overline{(Eb)} Ab \to a=0$ -> $\dots \& (\overline{(Eb)} Ab \to a=0)$ || fails on the paper || read by his own rule that the arrow separates more than &; slip of the pen: the bracket pair round the second member is missing, r08 has it; the row ends right after the 0
* L89 98 r25.6 [step] The second equation of r25 follows from the recursion equations for the difference without induction (as the claim of r19 needs). || claim: in the numbers with one more element w, w'=w, delta w=w, d(w,w)=d(n,w)=0, d(w,n)=w: axioms (I)-(III) for all sets, a/=0 -> a=(delta a)', the recursions of delta, d and + hold; does d((delta a)',delta a)=d(1,0) hold? || repair: none in the reading || fails on the paper || gap in the argument, no fault of reading: the general law d(a+c,b+c)=d(a,b), proved by induction on page 116, is needed. Even d(a',b')=d(a,b) added as an axiom does not help, for it holds in this model (against the note of the first reader on S16). Limit: a model for these functions only; the general recursion schema excludes it (L91)
* L90 98 r19 [provable] The induction schema can be dispensed with if the axiom of r19 is added (to the three axioms and the recursions of delta, difference and sum). || claim: in the same model: is every set with A0 and Aa -> Aa' the whole? || repair: none in the reading || open || A = the numbers without w is the counterexample, also A: a' /= a. The claim holds as soon as r27 is available (L96). Page 85 has a way without the difference: from eps = b' to not-Ab (L98). With the general recursion schema the model falls away, and the question is open

**not checkable**

* L35 96 r12.1 [reading] The term put for u is written k; German or Latin letter was left open. || claim: the substitution of the line above with either letter || repair: r12.1: Latin k -> German k || not checkable || first: no calculation depends on the script of the letter; the ink was looked at once and does not decide
* L36 96 r13.1 [reading] The term put for u is written k; German or Latin letter was left open. || claim: the substitution of the line above with either letter || repair: r13.1: Latin k -> German k || not checkable || first: no calculation depends on the script of the letter; the ink was looked at once and does not decide

**ledger lines that name the lecture account**

* L63 97 r13.2 [reading] Existence and uniqueness together are the condition named in r13, which the rule for the restricted epsilon asks for. || claim: for all A exactly one a has K_A a || repair: r13.2: $\mathfrak{Vol} \mathfrak{K} _A$ -> $\mathfrak{Sol} \mathfrak{K} _A$ || holds with a change || first: V to S. What is computed is that K_A satisfies Sol; the sign V is defined nowhere in the lecture. First letter like the German S of page 95: hook at the top right
* L91 98 r19 [other] Control for the two lines before: the general recursion schema cannot be satisfied in that model. || claim: f(0)=0, f(a')=d(1,f(a)) needs a value x at w with x = d(1,x): there is none || repair: - || holds as read || PASS means that the model is excluded by the schema; so the refutation concerns the derivation from the recursions named, not the whole system of the lecture

**proofs.md on the lecture account**

## Against the lecture account
`lecture/lecture.md` says that the three axioms yield equality of choice and induction. The first is confirmed. The second holds only
with the law of the difference used in r25. The first reader names δ(a',b')=δ(a,b) as an alternative support for r25; L89 refutes this.

## n20 (page099, page100, page101, page102)

claims listed 56, PASS 49, FAIL 2, not checkable 5, repairs shown in the ink 1 (already the first reader's; allowed, not required)

**FAIL**

* L39 102 r12.1 [step] (Ef)A(f,n) -> A(g_{f,n},n'). || claim: for every free f on the right, all cases || repair: $(Ef) \mathfrak{A} f, n \to$ → $\mathfrak{A} f, n \to$, or $\mathfrak{A} \mathfrak{g}_{f,n}, n'$ → $(Ef) \mathfrak{A} \mathfrak{g}_{f,n}, n'$ || fails on the paper || f bound on the left, free on the right. Slip of the pen or loose writing; r11 and r16 say what is meant; nothing later uses r12
* L45 102 r18–r21 [step] Put a' for n, drop the premise a<a', and the formula without n results. || claim: same step with S(f(a'),f(a)) for the equation: S = descending; and a structure with 2 things || repair: no change of one sign repairs it || fails on the paper || the letter put for n is caught by (a). What is proved is an f for each n, what is claimed one f for all. The result is true (L47), the step is not valid; an error of the argument, not of the reading

**not checkable**

* L52 099 r11 [other] All free variables have been removed by the earlier procedure. || claim: - || repair: - || not checkable || depends on pages 87–88, which are not mine
* L53 101 r01 [other] In this way the theory of well-ordering and of the second number class can be founded. || claim: - || repair: - || not checkable || informal, infinite domain
* L54 101 r02–r03 [other] An independent formalisation of the numbers of the second class is possible too. || claim: - || repair: - || not checkable || informal
* L55 101 r04–r06 [other] A well-ordering of the functions can be postulated. || claim: - || repair: - || not checkable || needs an infinite domain
* L56 101 r05, r07 [other] The recursion schema can be dispensed with. || claim: - || repair: - || not checkable || the theorem itself is L22, L47; but < was introduced by the recursion for delta (page 116), so < or delta has to be kept as basic: whether that counts, no program decides

**proofs.md on the lecture account**

## Against the lecture account
Nothing is contradicted. It calls the same passage of page 102 faulty; L45 confirms this. The first reader's remark that the properness clause was simply forgotten is made sharper by L19.

## n21 (page108, page109, page110, page111, page112)

claims 53, PASS 43, FAIL 2, not checkable 8, repairs shown in the ink 3 (first reader's words, confirmed; no formula)

**FAIL**

* L02 108 r15.11–r16.7 [step] If a, a' are corresponding things, Seq(a,b) gives Seq(a',b') and conversely, as worded (only a, a' announced). || claim: for corresponding a, a' and arbitrary b, b': Seq(a,b) iff Seq(a',b') || repair: r15.13: a' → a'; b, b' || fails on the paper || slip of the pen: the second pair is not announced; the ink has a comma, a, comma, a-prime and then the article; b, b' are meant to correspond too (see L03)
* L31 112 r19.1 [reading] first: the outer bracket is missing (slip?); taken the other way, grouped to the left. || claim: ((B -> C) -> (A | B)) -> (A | C) || repair: r19.1: (B→C)→(A∨B)→(A∨C) → (B→C)→((A∨B)→(A∨C)) || fails on the paper || first: grouped to the left it is false for A, C false and B true; the ink has no outer bracket; slip of the pen, the text stays

**not checkable**

* L46 108 r06–r11 [other] That Zermelo's system of things exists is no easier to see than that the number axioms can be satisfied. || claim: - || repair: - || not checkable || informal
* L47 108 r17–r18 [domain] The axioms of magnitudes and of the reals are categorical. || claim: - || repair: - || not checkable || infinite domain, second-order
* L48 108 r18–r21 [domain] Zermelo's axioms have models that are not in one-one correspondence. || claim: - || repair: - || not checkable || infinite domain
* L49 108 r20–r22 [domain] Skolem: Zermelo's axioms have a countable model. || claim: - || repair: - || not checkable || infinite domain; theorem of 1922, conditional on satisfiability
* L50 109 r09–r12 [other] The alternative, general convergence theorems and the division into rational and irrational have no finite sense. || claim: - || repair: - || not checkable || a statement about method
* L51 110 r14–r18 [other] A transfinitely provable assertion could be sharpened to a finitely provable one (framed insertion, text on page 61). || claim: - || repair: - || not checkable || conjectural and informal; its rows are not in this page's text
* L52 112 r00–r02 [other] Truth values and normal forms solve the decision problem for propositional logic. || claim: - || repair: - || not checkable || rests on page 75; the tables used in this ledger are that method
* L53 112 r24.5 [reading] first: open, whether the cross is a preposition or a plus sign. || claim: - || repair: - || not checkable || first: a word, not a formula; no calculation is sensitive to it

**ledger lines that name the lecture account**

* L45 112 r18–r25 [provable] The arrow formulas are those of positive inference. || claim: three-valued table: K,W,C,B hold, ((A->B)->A)->A fails || repair: - || holds as read || the lecture account's remark (positive formulas only) is confirmed; the purely positive but not derivable formula needs the bar formulas (derived in deriv.py)

**proofs.md on the lecture account**

## Against the lecture account
Nothing in `lecture/lecture.md` on these pages is contradicted. Its inference that each pair suffices is confirmed (L22, L42). `lecture/notation.md` 5.5 reports a unit that took one formula from each pair: L43 shows that such a choice is not sufficient.

## n22 (page113, page114, page115, page116, page117)

80 claims listed; 69 PASS, 3 FAIL, 8 not checkable; repairs shown in the ink: 5 (L14, L32, L40, L46, L74); 1 slip on the paper (L77)

**FAIL**

* L40 115 r20.1 [reading] The equality axiom of the variant || claim: -> (a=b -> (A(a) -> A(b))) as read; then without the first arrow; then with the struck premise || repair: r20.1: $\to (a = b \to (Aa \to Ab))$ -> $a = b \to (Aa \to Ab)$ || holds with a change || first: change. An arrow with nothing before it is no formula. Correct for all figures without the premise and also with the struck premise Za & Zb: the premise is superfluous, not wrong. Computed: as read no formula (no term at ->); without the arrow correct in 3600 of 3600 cases, figures that are no numerals included
* L46 116 r08.7, r08.8 [count] One proves for delta(a,b) the following theorem (singular) || claim: number of rows with a theorem after r08 = 1 || repair: r08.7-8: folgenden satz -> folgende sätze || holds with a change || first: change (no formula). The outline is the same for both numbers and the ending -n is not written; the count decides. Computed: 13 rows with theorems; one only: NO
* L77 117 r24.1 [reading] The formula of r24 as written || claim: (all a. A(a eps(b, A(a,b)))) -> exf f. all a. A(a, f(a)) || repair: r24.1: comma wanting before the epsilon || fails on the paper || first: keep, with 'slip?'. German A has two arguments everywhere else; the ink plainly has no comma: slip of the pen, meant is A a, eps_b(...). Text unchanged. Computed: no formula as written (expected ), found a at sign 3); with the comma it is r22 after substitution

**not checkable**

* L37 115 r14-r15 [other] The tree contains besides the starting formulas only repetitions and inferences, so the end formula is correct and unchanged || claim: - || repair: - || not checkable || about the shape of an arbitrary proof (pages 87-88); given that, the conclusion is the line of r13, repeated
* L43 115 r22.1, r23.4 [reading] Definitions of correct for a=b and Za (first: keep) || claim: - || repair: - || not checkable || definitions; they are the ones under which r17-r21 come out
* L65 116 r02-r05 [other] Every epsilon can be removed in turn; this gives the consistency proof for the unrestricted epsilon || claim: - || repair: - || not checkable || about arbitrary proofs, by the procedure of pages 93-96
* L66 116 r05.4 [reading] The term eps_a A a, named only (first: keep) || claim: - || repair: - || not checkable || nothing is asserted of it that a calculation reaches
* L70 117 r13.1 [reading] f a as example of a function variable with its argument (first: keep) || claim: - || repair: - || not checkable || an example of notation
* L78 117 r12-r15 [other] For a function variable only a functional may be put in which its variable occurs || claim: - || repair: - || not checkable || a rule laid down; its use in r23 is checked
* L79 117 r20.4-r21, r26-r27 [other] Choice out of a countable set of sets of numbers; for sets of reals a higher variable is needed || claim: - || repair: - || not checkable || needs infinite domains and higher types
* L80 117 r09 [other] Ackermann has a proof || claim: - || repair: - || not checkable || reference to another work

**proofs.md on the lecture account**

**Variant with Z.** r17-r23, L38-L42. With "a = b is correct if both are the same numeral" and "Za is correct if a is a numeral", all six axioms are correct, also for figures that are no numerals. *Complete with the change of L40.* The premise Za is needed for a = a and d(a') = a, not for a' != 0. The struck premise Za & Zb is superfluous, not wrong. `lecture/lecture.md` reports that page 115 is the version its proof requires: the proof requires the premise at a = a, but it would also go through with Za & Zb left standing.

