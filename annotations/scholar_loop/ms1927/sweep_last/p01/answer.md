# R106: are the two restrictions enough to avoid the paradoxes?

**Outcome.** Yes, in this sense: set formation under the two restrictions is consistent, and so is the axiom system of page 053 (uniqueness, 1a, 1b, 2, 3, 4) that carries them out. The proof is by hand, with a model in the natural numbers; its calculations are checked on small cases. With axiom 5) of page 054 the proof needs set theory itself (step 6).

## What is claimed

Page 052 r19: the restrictions are enough. Page 052 r20 to 053 r01, restriction 1: the things with a predicate P may be made a set if they all already lie in some set. Page 053 r02-r04, restriction 2: sets may be united if they are the elements of a set. Page 053 r05: this is carried out axiomatically. To be shown: no contradiction follows from

- (S1) for every a and P there is b with El(x,b) <-> El(x,a) & P(x);
- (S2) for every a there is b with El(x,b) <-> (Ey)(El(y,a) & El(x,y));

nor from these with uniqueness, 1a, 1b and 4. (2 is S1; 3 is S2.)

## Proof

**1. The restrictions alone.** Take one thing, with no element. S1 and S2 hold (K01). So they are consistent by a finite model. (L43 says no finite model exists; that is right only with 1b, step 5.)

**2. The system of page 053.** Let the things be the numbers 0, 1, 2, ..., and let El(x,y) mean: the binary expansion of y contains 2^x. Every finite set of numbers x1, ..., xk is then the set of elements of exactly one number, 2^x1 + ... + 2^xk, and every number has finitely many elements. (*) Hence:

- Uniqueness: a number is the sum of its powers of two (K08).
- 1a: 0 is a thing; it has no element (K09).
- 1b: if x is not in a, a+(x) is a + 2^x (K10).
- 2: the elements of a with P are finitely many, so by (*) they form a set. This holds for every P whatever, with or without parameters (K11).
- 3: the elements of the elements of a are finitely many; use (*) (K12).
- 4: z is a part of a exactly if its powers of two are among those of a. So z <= a, there are finitely many such z; use (*) (K13).

The rules of logic lead from true statements to true ones, so everything derived from the axioms is true of the numbers, and a contradiction is not. This proves the claim for page 053. Descriptions add nothing: they name a thing that exists and is unique.

Axiom 6) of page 054, for disjoint non-empty sets, holds there too: collect the least elements (K14).

**3. How the paradoxes are stopped.** Suppose a contradiction follows from "the things with P form a set". Under restriction 1 the same argument proves only that no set contains all things with P. For Russell's predicate: b = {x in a : x not in x} is not in a (K03), so no set contains everything. The same holds for all numbers, all ordinals, all objects of thought. In the model every element of a is smaller than a (K15).

**4. Both restrictions are needed.** Without 1, x = r in Russell's set is contradictory (K02). Without 2 (any sets may be united), let s unite all sets and let r be the set of the x in s with x not in x. If r is not in r, then r lies in r+(r) by 1b, hence in s, hence in r. If r is in r, then r is not in r. Contradiction (K04). This uses 1b as well as the free union (K05).

**5. No finite model with 1b.** In a finite domain, adjoining the things one after another by 1b would give a set of all things, against step 3. K06 confirms it for 1 to 4 things.

**6. With axiom 5), infinity.** It fails in the numbers, since no number has infinitely many elements. Take instead the sets of rank below omega+omega. Uniqueness: elements of such sets are such sets. Parts and unions do not raise the rank; adjunction and the set of all parts raise a rank below omega+omega by finitely much; omega is the set 5) asks for; a set of representatives is a part of a union. So all of 1) to 6) hold, 6) for non-empty sets. This is no independent safeguard: it assumes more sets than the axioms it secures.

## What rests on what

By program, completely: K01-K05. K06, K07: all relations on 1 to 4 things. K08-K15: small cases only; the general statements rest on (*) and the argument of step 2. By argument alone: steps 3 (general form) and 6.

## The ink

I looked at 052 r19 and both overviews. The claim turns on no doubtful sign: the first reader's change at r19.11 (plural for singular) leaves the sense alone. I propose no reading.

## Status

R106: `stated, proof supplied by a reader`. (Limit: step 6.)

**Open:** nothing for page 053. A proof of consistency with 5) by finite means is not given here. A "predicate" without a definite extension is not covered: the proof takes P to be true or false of each thing.
