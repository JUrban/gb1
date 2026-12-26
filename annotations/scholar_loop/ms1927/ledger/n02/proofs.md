# Pages 22-25: the arguments, with their ledger lines

The pages hold no formal derivation. Five pieces carry mathematical content.

## 1. Least number of a non-empty set (22 r00-r06)
**Statement.** If M is a non-empty set of numbers, there is k in M with k <= j for all j in M.
1. For any P: either no n has P, or there is n with P(n). [r00-r02; L01]
2. By induction on n: every set containing n has a least number (proof on p. 7). [r02-r03; L02]
3. M is not empty, so by 1 there is an n in M; apply 2. [L02]
4. Step 1 is evident for a definite totality [r04-r05; L03]; without one it is a new principle [r06; L04: not forced when the domain grows, even with P decided for every thing present].

**Verdict:** complete as read, with the induction of p. 7. L03 and L04 use a modern reading (two-stage models) of remarks he makes in words.

## 2. The divided segment (22 r16-r19, 23 r04-r09)
**Statement.** 1/2 + 1/4 + ... + 1/2^k = 1 - 1/2^k; the parts are unequal, fill the length 1 in the limit, and take a finite time.
1. Each term is half of what is left. [22 r18; L08, L10, L11]
2. The parts are positive and unequal. [22 r16-r17; L07]
3. The whole time is finite. [22 r19; L09]
4. The same parts make up the length 1. [23 r04-r05; L15, L16]
5. Every finite initial part leaves a remainder, so observation never reaches the whole decomposition. [23 r07-r09; L17]

**Verdict:** complete as read. That nature divides so is what he denies; not checkable.

## 3. The tones (22 r13-r15, 23 r17-r18, 24 r07-r15)
1. In an infinite series of tones the octave recurs without end. [L12]
2. Frequencies then pass every bound, so the series is not realisable for hearing. [L18]
3. Transposition keeps the octave. [L22]; that it is a recognised quality, and that generalising to unbounded heights is false, are not checkable [L21, L23].

**Verdict:** arithmetic complete as read; the rest is informal.

## 4. The numerals as a closed totality (25 r03-r10)
1. Geometry gives no independent support: its consistency goes back to arithmetic. [r03-r04; L26, incidence and parallels only; L27]
2. The numerals 1, 11, ... are never exhausted at a finite stage. [r08-r09; L28]
3. No finite domain satisfies the successor axioms, so the closed totality is a genuine assumption. [r07-r09; L29]
4. With it the axioms are back. [r10; L30, without induction]

**Verdict:** complete as read for steps 2 and 3; gap at step 1 (only named, a known theorem) and step 4 (stated, not argued).

## 5. The reals as normal sets or dual fractions (25 r11-r18 and the insert, image p. 32)
**Statement A.** Normal sets of pairs, with sum, product and order defined directly, satisfy axioms 1)-7) of pp. 13-14.
1. x corresponds to {(p,m) : p/m < x}, a set with the four properties. [r13, r16-r17; L31, L35, L37]
2. M+N = {(pn+qm, mn)} and MN = {(pq, mn)}. [r14; L32]
3. M < N if M is a proper subset of N. [r14, below the line; L34, L42]
4. The axioms hold. [r15; L33]

**Verdict:** complete with the changes of L42, provided equal pairs (pn = qm) are identified. Taken sign for sign, the sets of step 2 are not normal: with M = N = 1 the product contains (9,16) but not (1,2). Page 12 calls such pairs equal, page 13 does not say that the definitions use this. This confirms the reader's remark on pp. 12-13 in `lecture/lecture.md`. The check is on 9 positive reals, no general proof. The general step is short: for r < x+y take s = rx/(x+y), t = ry/(x+y); if x or y is irrational take rational s in the open interval from max(0, r-y) to min(r, x) and t = r-s. For r < xy take rational s between r/y and x, and t = r/s.

**Statement B.** The reals x with 0 < x <= 1 correspond one to one to the infinite sets S of numbers: n is in S iff the n-th dual digit of x is 1.
1. The figure before the point is 0. [p. 32 r13-r14; L38; 1 itself is 0,111..., L41]
2. Digit row and set determine each other, and so do the row without period 0 and the real. [r14-r18; L39]
3. No period 0 means that S is not finite. [r19-r20; L40]

**Verdict:** complete as read; uniqueness of the expansion is used, not proved. The real 0 has to be left out, as everywhere in pp. 9-18 (positive reals).

Nothing computed contradicts `lecture/lecture.md`.
