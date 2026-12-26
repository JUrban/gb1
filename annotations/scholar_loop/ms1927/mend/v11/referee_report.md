# Referee's report: do 6a), 6\*), 6\*\*) give back 6)?

**Verdict: stands, with a gap.** The proof of the item itself (sections A and B) stands without reserve. The gap is in the supplement E, first point. It is closed below.

## The statement

It is the page's. I compared the readings of 1)–5) and 6) (page 9, r11–r28), 6a), 6b) and 6\*) (page 10, r08–r20) and 6\*\*) (page 11, r05–r10) with the answer's use of them.

- K (all p·α/m) is the page's "commensurable with α" (page 11, r01–r04).
- "Between" is taken strictly.
- Non-empty classes are an addition, openly stated and necessary: with the first class empty, 5) refutes 6).
- The page's own claim (r17), that 6b) splits into 6\*) and 6\*\*), is covered by section E.

## The steps

**A.** Sound. 6a) is applied to δ and to u, 6\*) to α only. Strictness comes from u<δ.

**B.** Sound. Step 1 also uses the monotony of multiples, given in the conventions. In step 3 the c between β and γ falls into the class of γ, because classes are closed towards their own side. The two cases are true mirror images.

**C.** The three models do what is said. In the third, α=Gπ with π primitive, so α/n exists just when n divides G, and the commensurable magnitudes are the multiples of π.

**D.** Sound, with two things left unsaid.
- In 6\*), the class {x: mx≤α} is non-empty by the small ε, and the rest contains 2α.
- In the case mβ>α, ε must satisfy mε<δ strictly. "Arbitrarily small" allows this, and K16 uses it.

**E, first point: the gap.** "Both classes are non-empty by 6a)" does not follow from 6a). 6a) gives an old nα above c, but only some m with mc>α. That puts an old magnitude below c only if α has small old parts.

*Situation in which the cited premises hold and the claim fails:* old system the positive whole numbers, which satisfy 1)–4), 6a) and 6). The extension is the positive rationals, which satisfy 1)–6a). For c=1/2 the lower class is empty (J13). So 5) in the old system, or 6\*), is used and not named.

*Closing it:* by D, 6) gives 6\*) in the old system, so α/m is old, and mc>α gives α/m<c. Or directly: by 5) there is an old ε with mε≤α<mc.

The same point applies "A in the extension with an old α". A needs α/m, but the extension is only assumed to satisfy 1)–6a). Again D supplies it, and the α/m so obtained is old, as the conclusion requires.

**E, second point.** Sound. f is finite and positive by 6a), superadditive by common multiples, and subadditive up to 2/N. It is strictly increasing because f(δ)>0.

**Two remarks.** "Only the last part of E presupposes the real numbers" is inexact: the second model of C is built from pairs of reals. "Every calculation and order step checked by program" is too strong: the non-emptiness in E and the second half of D's last point (β least of II) are in no check.

## The first reader's programs

19 of 19 pass. The order checks K07–K11, K17 and K18 run through all weak orders of the named points and can fail; K13 and K14 call themselves samples.

One check tests less than it says. K19 announces additivity. Its upper bound is a real refutation, but its lower bound is a sample of whole numbers with α=6, not called a sample.

K18 tests only the last order step of its point. It cannot see the gap, because it presupposes a β that generates the cut.

## My own checks

`checks/run_all.py`: 15 of 15 pass, without the first reader's code.

- Lemma A in Q(√3), and its failure without 6a) (J01, J02).
- Steps B2 and B3 in all order worlds of four and three points (J03–J05).
- The statement on 1892 pairs of a cut point and a false candidate (J06).
- The three models (J07–J11); 6)⇒6a) on a sample (J12).
- The gap and its closing (J13, J14); additivity (J15).

No counterexample to the statement was found.
