# Referee's report: page 96, induction r14–r24 and the rule for "all" r25–r29

**Verdict: stands.** No step fails, no gap. D is the German A.

## The statement

Compared with the photographs of r15–r20 and r24–r29.

* (b) r15 is the induction step K(ε(u),u) → K(ε(u'),u'); r17 is its replacement. The answer proves the replacement of K(ε(u),u) from the replaced
  start and r17. The start is not on page 96; the answer says so and takes the form of page 95, r10.
* (a) r25 is the passage from B(ε(u)) → C(ε(u),ε(v),v) to B(ε(u)) → (v)C(ε(u),ε(v),v). The answer goes from the first formula of r26 to the second
  (r26, r28). The bracket pair it adds in r26.4 is the repair already in the table, and needed (J09). The condition "v not in B" is that of page 95, r22.

The rules are those of the lecture's calculus. The statement is the page's.

## The steps

(b) 1–3 follow. Step 2 uses uniqueness and equality only. In step 3 only the one direction of r23 is used, which is the right one. Step 4: a is not free on
the right of r19; correct. Step 5: the formula of step 4 is S(u) → S(u') sign for sign, and the assumption at 0 is S(0); correct. That the existence
half of Sol is not used is right (K08; J01 and J04 also do without it).

(a) 1 follows, also when B(a) is false, since both D-parts come from the premiss. 2 is the transfer formula with M(a), v free in it; allowed. 3 is the
critical step: after r29 the left side is D(c,u) & B(c), without v, and r26 is assumed for every v, so the generalisation is allowed. 4 and 5 follow.
I read the lines of this derivation from r29 on one by one.

The remark on several descriptions is marked in the answer as argument only. The page has one ε(u) and one ε(v), so it is no gap here.

*Ink of r27.6.* I agree that it is open: a thick body like c with an arm and a blot. The result does not depend on it.

## The programs

As delivered, `proof/checks/run_all.py` stops with an import error: it looks for `logic.py` in `proof/tools`, which was not handed over. With the given
`tools/` on the path all 19 checks pass.

I read `kernel.py` rule by rule. Capture is refused in substitution; the two quantifier rules test their condition on variables; renaming compares by depth;
induction tests both premisses; `check` re-tests every line, the goal and the list of assumptions. I found no unsound rule. K01–K12 are derivations, as claimed. K15 is a sample and is called one. K16 is complete for the size it names.

One check tests a little less than the sentence it supports: K17 has a countermodel for a single pair u, u', while the answer speaks of a model in which r17
is assumed for every u. The sentence is true: let D hold always and K only for (1,0) on the things 0, 1. Then the start and r17 hold for every u, and r19
fails at u = 0; even the end formula fails (J03).

## My own checks (`checks/run_all.py`, 11, all pass)

* J01, J05: the two central steps, r17 → r19 and r26 → the formula that is generalised, by a second route. A countermodel needs only three named things, all
  other demands being universal; so the complete search on 1–3 things decides **every** size. None exists.
* J02, J06: without uniqueness both have countermodels.
* J04: the whole induction, all cases on 2 things with 4 numbers and 3 things with 3 numbers.
* J07: r26 → r28, all cases on 2 things; it fails when v is in B.
* J08: r27 with c, u, a or b as last letter does not follow.
* J10, J11: each line of the first reader's two derivations is true in every 2-thing model of its assumptions (16 and 2080 models), by my own evaluator.

The notes on small domains (R222, R223) can go, as the answer proposes.
