# Referee's report: the two definitions of infinity (R277–R279)

**Verdict: stands.**

## The statement

It is the page's. I compared both photographs. 120 r10–r12 and 124 r10 give D1: irreflexive, transitive, everything has a successor; "Ord" on 124 r01 has no connexity. 124 r12–r13 gives D2. 120 r14–r15 and 124 r17 both show W, Y(x,u) & Y(y,u) & Y(v,x) → Y(v,y). The pages only state the definitions; the comparison is the reader's answer to the open matter. R279 (Umkeind implies W) is section 1.

## The steps

* **2.1–2.4** follow.
* **2.5** follows from 2.2 and 2.3. If w≡u, then x≡u, so J(x,x) and K(x,x). If K(u,w), then K(u,x), because by 2.3 and 2.2 K does not change when its second argument is replaced by an ≡ thing; with K(x,u), transitivity gives K(x,x). I also took ≡, J, K as arbitrary relations with only the cited properties: no counter-situation with 2 or 3 things (J04). Without 2.2 there is one (J05).
* **2.6** follows. For transitivity only "N is closed under K" is named. For x in N the transitivity of K is used too; it stands in 2.3, so this is a missing mention, not a gap (J06).
* **3** and **4** follow; only countable choice is used.
* **5, first model.** Successors of outside things lie in F, so F is not empty and has a last thing. Its successor a is outside F, and the successor of a lies in F and follows m by transitivity. Correct.
* **5, second model.** Disjointness of the levels: Lₙ is closed under ≡; a common member of two levels gives, by 2.2, a common member of the levels before, down to E, whose members have no predecessor. The levels are not empty by totality and are definable from Y, so F fixes each. Correct.
* **5, third model.** The page's "Umkeind" is one-one in both directions, so f is a function. A value in F, or in another free pair, contradicts the exchange within one pair; a thing of F cannot have a value outside F. Correct.
* Jech–Sochor is cited, not proved. It is standard and covers statements about relations on one set.

**One claim is wrong as worded, and nothing rests on it:** the remark after 2.6 that for a one-one Y the order "is the passage of the footnote, Dedekind's <". This needs a single thing without predecessor. With two starts, 0→2→4→6 and 1→3→5→7, the things 0 and 1 are ≡, so J joins 0 to 3 and the order puts 0 before 3; Dedekind's chain of 0 does not contain 3 (J09). The order is still irreflexive and transitive and has no last thing, so D2W → D1 is untouched.

## The programs

`proof/checks/run_all.py` prints K01–K14, all PASS. K02 does check 27 separate steps, each from named earlier ones, with the predicates put for Z written out.

Two test less than their lines suggest:

* **K08** says that transitivity fails for y = x+1 and y = 2x, but asserts it only for x+1. It is true for 2x as well (1, 2, 4).
* **K12** cannot fail: it looks for an irreflexive, transitive, total relation on a finite sample, and by section 3 there is none, symmetric or not. The hand argument carries this case. J10 tests its real step, that outside things have no outside successors.

## My own program

`checks/run_all.py` prints 14 checks, J01–J14, all PASS. It uses none of the first reader's code. It tests:

* the three definitions on all 66066 relations on 1–4 things: no finite model;
* every claim of 2.1–2.6 on all 1374 relations with W;
* 200 random structures of blocks with cycles beside the chain, cut to a window;
* the levels, and the exchange arguments of section 5 on small samples;
* the rule structures on the numbers below 40, and section 4 on samples.

No counterexample to the statement was found. The infinite cases rest on the hand proofs, which I checked.
