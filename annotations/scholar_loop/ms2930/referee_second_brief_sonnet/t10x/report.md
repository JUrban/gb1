# Referee report: R061 (II, III, IV add nothing in → alone)

**Verdict: stands, with a gap.** The gap is step 3(d): its conclusion is true, the reason given for it is wrong. It can be closed (below).

## Statement

Page 24, r05–r08 and r11: by adding II, III, IV no further formulas built with implication alone become derivable than from I. `answer.md` proves exactly this, for substitution and detachment (page 23). It assumes the ink readings of group I's fourth formula (r05.1/r06: (B→C)→((A→B)→(A→C))) and of r12.1 (A∼B); on the photographs r12 ends in B. It is the page's statement.

## Step 3(d)

The text says: from X∨Y we have d_p = (T(X)⇒p)→((T(Y)⇒p)→p) for every p in P, "and so, with z put for the variable p, also (T(X)⇒z)→((T(Y)⇒z)→z)". This does not follow.

* In III 3, X∨Y is a premise (removed later by the deduction theorem). One may not substitute into a premise (J05).
* Substitution also changes every p occurring inside T(X) and T(Y). With X=A, Y=B, Z=A→B and P={A,B}, no choice of p yields the claimed formula (J04). P need not contain an unused variable.

**Repair** (uses only the last sentence of step 2, which the text states but does not use here). Let z be c₁,…,cₖ ⇒ q, with q in P, and take c₁…cₖ as premises. Assume T(X). The member T(X)⇒z of T(X→Z) gives z, and the cᵢ then give q. Removing the premise gives T(X)⇒q. Likewise T(Y)⇒q. Detach both from d_q (no substitution), which gives q. Removing the cᵢ gives z. With this, step 4 (III 3) and step 5 go through.

`conserv.py` (`cases`) does exactly this: it takes d_q for the final variable of z. So the program proves something by an argument the text does not contain.

## Other steps

0, 1, 2, 3(a)–(c), 4, 5 follow. Two small omissions, neither affecting the result:

* Step 1: T has no clause for a bar, yet a substituted formula might contain one. Replace each maximal barred part by a new variable; I–IV instances stay instances and F is unchanged.
* Step 4: II and IV also need lemma (a), not only "parts of the list".

The addition that V 1 and V 2 give nothing new either is right, given the repair. It is marked as not being on the page.

## The first reader's programs

11 of 11 pass (33 s). `conserv.py` looks for `tools/` under `proof/`, which this copy lacks; I put `../tools` on the path without editing anything.

The checker accepts only axiom instances and detachment, and the derivations are really checked. K03 and K05 are offered as "step 4 carried out", but for III 3 they carry out the repaired argument, not 3(d) as written (2 checks). "Resting on the argument alone" for all lengths therefore rests on a faulty sentence at this point. The other checks test what they say, on samples.

## My own checks (`checks/run_all.py`, 7 of 7 pass, 6 s)

* J01: all rooted Kripke frames up to 4 points keep I–IV, and V 1 and V 2.
* J02: the statement itself, on all 34491 implication formulas in three variables with at most 5 arrows: 11502 are derivable from I (decision by proof search), 22989 are refuted in such a model, none is left over. No counterexample.
* J03: step 4 on 303 random compound axiom instances (704 translated formulas).
* J04, J05: the two failures of 3(d) as written.
* J06: the repaired 3(d) on 250 random X, Y, Z.
* J07: d_q is the formula needed; the other d_p alone do not suffice.
