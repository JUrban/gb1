# Referee: page 31, r13-r16 (R080), the sharp cycle theorem

**Verdict: stands** (certainty 95). No step fails and no gap was found.

## The statement

The page (r13-r16) says: a system of sentences a->b over finitely many elements has different axiom systems if and only if it contains a cycle a1->a2, ..., an->a1. The rule is the chain inference (r05-r07), and closed systems are defined in r08-r10.

The answer proves R080's "holds instead": more than one **independent** axiom system exists iff there is (i) a cycle of three or more different elements, or (ii) a two-element cycle joined to a further element. The calculus, rule and finiteness are the page's. It is exactly the item's statement, but only **in part** the page's: "independent" is added and the sufficient condition is narrowed. The answer says so openly and keeps `fails as written`. The necessary half (n >= 2, independent systems) is the page's. Both changes are needed: a<->b alone has one independent axiom system, although it has four axiom systems.

## Steps (all in steps.tsv)

Each was tested against what it cites.

- **Case (i).** (P) confines paths between class members to H. Without c_i->c_{i+1}, H gives no other way out of c_i, so T keeps exactly H inside C. m >= 3 gives H different from H'.
- **Case (ii).** a->d is in R by closure, so dropping every b->d loses nothing. A path from a to c must leave the class from a, because T has no exit at b. Reversing arrows is legitimate.
- **(alpha), (beta), (gamma).** Each follows from (P) or from "nothing between". In (gamma), x differs from y, so removing loop steps leaves a path.
- **Induction.** z is alone in its class, w differs from y (and x), and z is not between x and itself or itself and y, so both counts strictly drop.
- **Conclusion.** "Every axiom system contains M" does give independence of M: if p followed from M without p, that set would be an axiom system lacking p.
- **"Delete (beta)".** Correct. One unsaid point: in step 0 take a shortest path, so no intermediate conclusion is a->a. This is not a gap.

If a->a is instead a trivial sentence, free for all (in the spirit of r19-r20), the theorem is the same as with a->a not counted (J03, J04).

## The first reader's programs

All 13 checks pass on my run. They test what answer.md says:

- K04 lists all independent axiom systems of the 3994 closed systems on 4 elements, a->a counted.
- K07 does the same for the 6942 systems on 5 elements, a->a not counted.
- K05, K06 and K08 test the constructions on the same systems.
- K09 is a random sample and is called one.
- K13 only compares two closures; the rest of its sentence is evident from the literals.

None tests less than claimed.

## My own checks (checks/run_all.py, 8 of 8 pass)

- 4 elements, derivation by the rule itself, condition searched word for word: the theorem holds with a->a counted (J01) and free (J03). Where the condition fails, M is the only independent system (J02, J04).
- The induction lemma on 5813 random closed systems without the condition, 7891 instances (J05, sample).
- 120 random systems on 6 to 8 elements with all subsets listed, no exception (J06, sample).
- The a<->b example (J07).
- **Complete listing on 5 elements with a->a counted**, which the first reader had not done: 154303 closed systems, no exception (J08).

## Remaining

Only the historical question whether Bernays (Hertz) meant independent axiom systems. The proof does not decide it, and does not claim to.
