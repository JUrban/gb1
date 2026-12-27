# Referee report, g06

**Verdict: stands, with a gap** (certainty 80).

## The statement
C1-C4 are what pages 021, 025 r07-r10 and 069 r09-r11 say (pages 020-021 as text only). C2 is taken in the sense "the construction does not supply the totality", which is what the pages argue.

## Steps
* **S13, the gap.** "A further b" excludes only m>k. The case m<k (b runs out first) is not treated, and "interchanges bring b1..bk" presumes m>=k. Closing it: exchange the two arrangements, or note that after m interchanges the thing numbered m+1 is none of the b's, although b lists the whole collection (J05). S14 uses only m>k, so the no-finite-model result is unaffected.
* **S8 and section 2.** The rows are reported correctly, but p024 r13-r15 is dropped: in such examples a qualitative idea is joined with the idea of the completed number series. This is a further reason, hedged on the page, why the examples cannot supply that series (J07). The line's "essentially mental construction" (r06-r07) is also missing.
* **The word "daraus" (p031 r07).** There is an inserted sign on the photograph; I do not judge its reading. The reason given for needing it is wrong. The row already says "the *following* numeral arising by appending 1", so {1, 11} with "1 always appended to the figure 1" is not a reading of the page without the word. K05 models a premise that omits "following".
* **S2.** The page hedges ("it seems") about the axioms, induction included, not about three of them.
* **S3, S9, S10, S12.** Their reasons stand in neighbouring steps. No harm.
* **S6.** The empty stock is closed under appending; say nonempty.
* **Citation.** The name of the finite induction is "anschauliche Induktion" on page 58, not page 59 (J06).
* **S16.** The algebra is right. Page 009 itself already says that each magnitude has a greater one (J08). It is the positive reals and magnitudes that are covered, which are the lecture's axioms here.
* **Principles.** Independence of number from order, or Dedekind's definition, is needed for the finite-model half and is named. I found no silent use of axiom 4.

## The reader's programs (all 13 pass)
* **K06 cannot fail.** "one-to-one" is `len(set(f))==n` and "omits" is `len(set(f))<n`, so their conjunction is false for any tuple (J02). It is offered as the small-case test of S14 and S15 and tests nothing there. J01 does that test.
* **K08 cannot fail.** k+1 draws from range(k) always repeat. It says nothing about the interchange procedure, and the step it names (S10) should be S13.
* **K05** tests a premise that is not the page's (above).
* K01, K02, K03 and K13 are true by construction of Python strings and sums; they illustrate only. K12's "no unit" is a hard-coded constant. K07, K09 and K11 are real tests.

## My checks (checks/run_all.py, 8 lines, all pass)
A relational search for models of axioms 1-3 (1-4 things, with and without axiom 3); the K06 tautology; no commutative associative table with x+y differing from x on 1-4 things; S16's map in a second model; the interchange procedure with unequal lengths; three look-ups in the text.

## Verdict word and table
"Sound with a supplement" is the right word.
* **R058: the proposed status is wrong.** "With a repair" repairs nothing on the page. The never-exhausted clause is proved on the page. The finite-domain clause is not on pages 021 or 025; it is stated on page 069 and its proof is supplied by a reader (the R152 status).
* **R068, R152:** unchanged statuses are right.
