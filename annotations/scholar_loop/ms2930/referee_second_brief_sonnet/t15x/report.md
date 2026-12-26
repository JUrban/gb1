# Referee report: sharp cycle theorem (page 31, r13–r16, R080)

**Verdict: stands, with a gap** (certainty 92). The gap is in step 1, case (i), and closes in one line.

## The statement

Page: a finite closed system has different axiom systems iff it contains a cycle a1→a2, …, an→a1. The theorem proved replaces "a cycle" by "(i) a cycle of three or more elements, or (ii) a two-element cycle joined to a further element", and reads "different axiom systems" as "more than one independent one". So it is the page's statement only **in part**. Calculus and rule are the page's (r04–r10). The answer says this openly, and the item asks for the sharp form; the page's sentence stays "fails as written". I looked at the page overview for r04–r16 and agree with the reading used. "Independent" is an added word, declared as such.

## The gap: 1(i)

Claim: after replacing the sentences inside the class C by the cycle H and thinning to T, the sentences of T inside C are exactly H. Reason given: (P), and "no c_i→c_{i+1} comes by the rule from two other sentences of H".

The second part excludes only one application of the rule. A derivation may chain several: in 0→1→2→3 together with 0→3, the sentence 0→3 follows from no two others and is still derivable (J05). So the reason does not give the claim.

Closure: in H each c_i has exactly one outgoing sentence, c_i→c_{i+1}. Without it no sentence of H starts at c_i. By (P) a path from c_i to c_{i+1} stays in C and so uses only H. Hence there is no such path, c_i→c_{i+1} is underivable from the rest, and thinning keeps it. The claim is true (J04).

## The other steps

All follow (see `steps.tsv`). Checked in particular:

* 1(ii): the dropped b→d are recovered from b→a, a→d, which are kept. A path from a to c first leaves {a,b} from a, since T has no exit from b. Reversal covers links into the class.
* 2 (γ): a path without loops from x to y has a first step x→z, and z would lie between.
* 2, induction: w≠y holds, z itself is not between x and z, so the number between falls strictly. The case z→y is indeed symmetric.
* Conclusion: independence of M uses that M generates R, proved just before.
* The three statements about n and the page's sentence hold.

No case is left out: both conventions on a→a are covered.

## The first reader's programs

`run_all.py` prints 13 of 13. Read against the text, none tests less than its line says. K09 is labelled a sample. K05 and K08 test the outcome of the constructions, not each inner reason, so they cannot see the gap above. "Complete listing up to 5 elements" is, at 5, only with a→a not counted (the Checks section says so); J02 adds the other convention.

## My own programs (8 of 8 pass)

The test used beyond J01: an axiom system is unique iff the sentences that no generating set can do without already generate R.

* J01: that test against brute-force counting and the condition, 3 points.
* J02, J03: the theorem on all closed systems of 5 points (both conventions) and of 6 points (a→a not counted). No counterexample.
* J04, J06: the lemmas of 1(i) and 1(ii), up to 5 points.
* J07: M and the strict fall of the induction measure, up to 6 points.
* J08: the two counterexamples to the page's sentence.

The general case rests on the written argument, not on these listings.
