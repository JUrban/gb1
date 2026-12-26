# Referee report: verdict "stands" (certainty 87)

## The statement

The rows 055 r28-r32 and 108 r00-r01 (photographs and running text) are a definition: which relations are admitted. The page asserts no theorem here. So the theorems A, B, C are the reader's own questions about that definition, not statements of the page. The answer says so openly ("The note is a definition"). I enter "in part" for that reason only. The hypotheses (Seq, =, the listed logical operations, functions by elementary recursion) and the four conditions of S(R) as used agree with the running text of page 50. The joining of the two pages is borne out by the photographs.

## Steps (all in steps.tsv)

No step found that does not follow from what it cites.

* A, existence: removing (b',z) from the least set is justified by axioms 2 and 3 and the uniqueness of w. The base case is right too.
* A, tame functions: the three closure cases hold, with parameters and constants included.
* A, earlier function for the product: the argument covers the product's own recursion, which is what the sentence says. The paragraph on the sum speaks of whole chains, this one does not. The stronger form also holds and can be closed: if every step term is x+c or c (x a parameter, b or the own value), then w+c gives g(a)+c(b-1) and the other choices give x+c, so by induction over chains and substitution every function is linearly bounded, and a.b is not.
* B, lemma: both witness cases check, including i = the prefixed 1, d being a number, and the unrecorded sign of large differences (harmless, the language has no order).
* B, consequence 2: follows from the lemma and conditions two to four.
* C1, irrationals: rests on Presburger's elimination, cited and declared as not proved. It is standard, and the use of it (multiples of the moduli, cone about an irrational ray) is right.
* C3: the coprimality step is compressed but right (p divides i-j, which divides n!, which divides v).

"Remains": I did not judge the grammatical remark on r28.

## The first reader's programs

All of K01-K18 pass. Two test less than their lines say:

* K05 says the tuples differ for <, + and . . It asserts only equality of types and k<2k. That + and . differ is never evaluated (it is immediate by hand).
* K10: "not for the next number" is tried only with the one constructed pair u,v, although the formula is existential. Its second assertion (last remainder 8) follows syntactically from the filter and cannot fail.

K03 and K15 test only the shape x+c and take the term lemma as given. K08 is labelled an illustration and tries one point on each side. None of these carries a step by itself.

## My own checks (checks/run_all.py, J01-J07, all pass)

J01: exact rank types (ranks 1-3, small tuples) confirm the lemma of B. J02: far pairs on both sides of a cut have one type. J03: no table from a bounded family of chains without own value equals a+b (sample). J04: no term x+c is a step of the product. J05: an actual search over u,v finds only the right value for one recursion. J06: conditions of S(R) on a box for rational cuts by addition and for one irrational cut. J07: successor-only recursions stay linear (sample of the closing argument above).
