# Referee report, item g06 (pages 38 and 40)

**Verdict: stands, with a gap (S15, a side step). Certainty 85.** Both main results are correct.

## The statement

Page 38 says that *striking out* fails to give an independent inabundant system (r11–r16). The proof shows that *no* inabundant system is independent. That is stronger than the page's words, and it is what the item asks. answer.md admits this; verdict.tsv says "R097: stated", which should read "suggested". Page 40 only asks a question. The reader answers "no" under both senses (S8/S12; the system T). So "in part": neither universal proof is on the page, and T is not on any page.

## Steps

- **S1–S8 (page 38): follow.** The one-premise reduction and the separating sets {1..k−1,k+1} and {0..m0} are right. r14 shows index k+1 clearly. answer.md overstates slightly in "This is what r14 says": r14 says what remains after striking, not that every inabundant system contains these sentences.
- **S9–S12: follow.** The page asserts independence of the whole abundant system but shows the set only for a0…a4→a5 (and satisfaction of the a_{k+1}→a_k).
- **S13:** the reader left it unchecked. It is true. From x one climbs through x's right neighbour, and pairs give every midpoint. For independence: {0} for a0→a1; {m} for a_m→a_r; {l}∪[r,1] for a_l a_r→a_m.
- **S14:** I cannot decide the shorthand myself. The reading agrees with the second reading already recorded in page040/text.md.
- **S15: does not follow from its reason.** "Finiteness; striking out ends" gives an independent system, but striking from the whole closed system can end with abundant sentences (J11; p. 38 itself shows such a system). Repair: every sentence arises by adding premises from an inabundant one (antecedents are finite), so the finitely many inabundant sentences generate; strike among these only. Also, p37 r17 states existence *without* a finiteness condition; the restriction comes from the heading "Endlich viele Elemente" on page 31, which is not cited.
- **S17–S20 (T): follow.** I found no hole. {x_n,…} respects T; {z,x_N,…} forces a crossing axiom above every N; so each crossing axiom is superfluous.
- **S21:** true; commentary, not used by the proof.

## Principles

No choice or compactness is needed. One thing is used silently: answer.md *defines* derivability as the least set respecting the axioms, whereas the lecture's calculus is trivial sentences, adding premises and syllogism (pp. 31–32). They agree: the rules preserve truth in a set; conversely, if K→p is derived for all p in P and P→c is an axiom, the syllogism gives K→c. S2, S8, S18 and S20 are read through this. It should be stated (J01).

## The reader's programs

All eleven pass. Two test less than claimed:

- **K10:** sentences true in a set that falsifies B can never derive B, so the main assertion cannot fail; "must contain a crossing sentence" is inferred by hand.
- **K11:** 400 random strikings; "without a last one none can stay" is not tested.

K01–K09 are finite truncations, honestly described. answer.md says T was checked with 5 x-elements; K11 uses 4.

## My checks (checks/run_all.py, J01–J11, all pass)

Derivability against the page's rules; the closed system and one-premise reduction; S6/S8 on random generating sets; S9/S10 to index 40; page 40's dyadic system to depth 6; S12; S17, S19, and S20 on 200 random generating systems of truncated T; the S15 counterexample. Finite cuts cannot show the infinite "no"; that rests on the hand argument, which I checked.

## Not verified

The attribution to Gentzen (1932) is from memory in answer.md and is not part of the proof.

## Verdict word

"posed as a question" is right for R100. For R097 alone the word would be "sound with a supplement".
