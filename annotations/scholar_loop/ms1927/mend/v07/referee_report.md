# Referee v07: pages 91-92, R214

**Verdict: stands, with a gap.** The main result (section 3) is right, with small repairs that I give. One side claim (section 2, "Is E2 the first?") is false. Nothing in section 3 rests on it, but it answers the item's question wrongly.

## The statement

The page claims that *its* procedure (lists from the end piece, copies, thread length) turns every proof of a numerical formula into one with right numerical starting formulas, also with the induction schema (92 r19-r25). Proved is: for proofs without that schema *some* such figure exists, found by another elimination. So: the page's in part. `answer.md` says so openly.

## The false claim

"A single obstacle G -> (a)Ba with (a)Ba also inside G forces no circle if it stands there outside other quantifiers: the two can be split (K09)."

K09 tests only G *rising* in A = (a)Ba, a condition the text omits. Without it the splitting fails, e.g. for G = not-A (J04). The conclusion fails too. Take

    G = (F -> A) & ((F & E) v not-A),   F, E, N all 0=0,   Ba: a' not 0

    A -> Ba'                                         axiom
    (A->Ba') -> ((E->(Ba'->Ba)) -> ((not-F->Ba) -> (G->Ba)))    identity
    G -> Ba                                          detachments
    G -> A                                           the only rule
    (G->A) -> ((F->N) -> ((A->N) -> N))              identity
    N

J01 runs through all ways of telling the five places apart: each one that leaves both identities valid keeps the axiom's A and the rule's A together. Hence the list takes in a' for each a. The first reader's own checker accepts the proof, finds one rule, one quantifier axiom and a circle, and reaches no end in 40 rounds (J03).

So **one obstacle and one quantifier axiom, nothing nested, already suffice** for lists for each quantifier not to end; this is the fewest possible. As with E3, the starting formulas here are right for any lists; E2 remains the example where no finite lists can be right.

## Lemma 2

- **Choice of c, step 1, step 5.** "The constants of highest rank n in D" does not work literally. A set with only B(t) -> (Ex)B contains no constant, yet is not of kind N. And ti may contain c, so that c still occurs after the round and the number does not fall (J08). *Repair:* count the constants whose S or K stands in D. Then n is the highest rank of any (Ex)B there, step 1 holds, all S and K for c disappear, and those of the other constants of rank n stay as they are, because c lies in none of them. The program counts this way; the text does not say so.
- **Step 3** does not follow from step 2, which has not-B(ti) as premise (J09). *Repair from step 1:* B(c) gives every B(ti) -> B(c), so N follows from D0 and B(c); now put ti for c. This is right also if ti contains c.
- Steps 2 and 4 follow.

## Lemma 1

The rules, both axioms, detachment and the equality axioms go through (J10, J11). Not mentioned: putting formulas for formula letters, which the calculus has (91 r20-r21). *Repair:* in the resolved tree move these substitutions up to the starting formulas, renaming eigenvariables.

## The rest

"If it ends, all is right" leaves out the equality axioms with quantifiers. They are harmless: both sides have the same lists and the same values. E1, E2 and E3 are right (J05, J06).

## The programs

All 13 checks pass. K01 really checks the proofs by the rules; K10-K12 run the elimination on six proofs only, as the text says. K03, K05 and K07 stop at 40 rounds, but the circle and the hand argument carry the claim. Less than claimed: K09 (rising G only, not said in `answer.md`).

## My program

11 checks, all pass. J07 is a separate implementation of Lemma 2, on 300 random minimal contradictory sets (83 with rank 2 or more, 135 rounds with c inside a ti, 494 rounds in all). The consequence was never lost, and the repaired measure fell by exactly 1 each time. A sample, no complete search.
