# Page 96: the rule for "all" on any number of things, and the closing induction

**The item.** (a) Rows r26–r28 had been checked on two elements only. (b) The induction that r14–r24 prepare is not on the page.

**Outcome.** Both proved. A program checks each derivation line by line by the rules of the calculus alone, so the results hold for domains
of every size and all numbers. Ink stays open at one letter, r27.6.

D is the German A. *Sol D* gives two provable formulas: (Ea)D(a,z) and D(a,z) & D(b,z) → a=b.
Rules: propositional tautologies, detachment, (x)F→F(t), F(t)→(Ex)F, the two rules for the quantifiers with their conditions on variables, x=y→(F(x)→F(y)),
substitution for a free variable, renaming of bound ones, induction. The checker is `checks/kernel.py`, the derivations `checks/derive.py`.

## (b) The induction

*To show.* From the replaced start (1₀) (Ea)(D(a,0) & K(a,0)) and the replaced step (1) (Ea)(Eb)(D(a,u) & D(b,u') & (K(a,u)→K(b,u'))), r17,
follows (Ea)(D(a,u) & K(a,u)), the replacement of K(ε(u),u). (1₀) is not written on page 96; page 95, r10 has it for the case without parameter.

1. r20 from (1): b is not in D(a,u), so (Eb) is drawn inwards (K01).
2. r18 from uniqueness and equality. With the inner (Eb)-formula for A it gives r22 (K02).
3. r23 by a tautology behind (Eb) (K03). r24: K(c,u) is brought in front, b not being in it (K04). Exchange and renaming give the framed r19 (K05).
4. *Not on the page:* a is not free on the right of r19, so (Ea)(D(a,u) & K(a,u)) → (Eb)(D(b,u') & K(b,u')). Rename b to a (K06).
5. *Not on the page:* this is S(u)→S(u') for S(u) = (Ea)(D(a,u) & K(a,u)), and (1₀) is S(0). The schema of induction gives S(u) (K07, 50 lines in all).

Only the uniqueness half of Sol is used (K08); existence is already in (1₀) and (1). Uniqueness is needed: without it, r19 fails in a model
of two things (K17).

## (a) The rule for "all"

*To show.* From r26, first formula, with the bracket pair of [S37], (Ea)(Eb)(D(a,u) & D(b,v) & (B(a)→C(a,b,v))),
follows r26/r28, (Ea)[D(a,u) & (B(a)→(v)(Eb)(D(b,v) & C(a,b,v)))]. Condition: v is not in B(a), nor a further parameter of D(a,u).

1. r27, with v as last letter, from r26: a tautology, then (Eb) and (Ea) are brought in. No use of Sol (K09).
2. r29, first formula, with M(a) = B(a)→(Eb)(D(b,v) & C(a,b,v)) for A; with step 1:
   D(c,u) → D(c,u) & M(c).
3. *Not on the page:* hence D(c,u) & B(c) → (Eb)(D(b,v) & C(c,b,v)). The variable v is not free on the left, so (v) may be put before (Eb).
4. *Not on the page:* hence D(c,u) → D(c,u) & (B(c)→(v)(Eb)(…)); (Ec) on both sides.
5. (Ec)D(c,u), r29 end, removes the premiss; rename c to a. This is r28 (K10, 37 lines in all).

Step 2 shows what r29 is for: v can be generalised only after (Ea) has been opened to a free c.

That these are the right replacements is now proved too. Under Sol,

* the first formula of r26 is equivalent to (a)(b)(D(a,u) & D(b,v) → (B(a)→C(a,b,v))) (K11);
* the second is equivalent to (a)(b)(v)(D(a,u) & D(b,v) → (B(a)→C(a,b,v))) (K12).

If v occurs in B, the derivation breaks at exactly one line, the generalisation (K14).

*Controls.* The checker refuses four wrong steps (K13). Samples on 3 and 4 things (K15) and a complete run on 3 things and numbers 0–2 (K16) agree.
They are not part of the proof.

## The ink

**r26.4.** After (Eb) the German A follows at once, and one bracket closes at the end, that of the implication. The pair is not written;
taken sign for sign, the formula is not the replacement of the premiss (K19). The repair stands.

**r27.6, last letter.** I see a thick stroke down to the left with a short foot to the right, open to the right. From its upper end an arm rises
to a thick blot with a small tick. The plain v of the same row is an open cup with two upright arms; the c of r29 is a small hook open to the
right. The body looks more like c; the blot can come from a correction to v. Both remain possible. With c the step fails, and so it does with
u, a or b; with v it holds (K18). It is the mathematics that prefers v. If c stands there, it is a slip that r26 and r28 correct, since both have v
in that place. The derivation of r28 does not depend on what is read.

## The table

No status changes. R222 stays *proved on the page*: its statement is the framed r19. The note "small domains" can go; the closing induction is
supplied here. R223 stays *proved on the page with a repair*; the note "2 things only" can go.

**Open.** Only the letter in r27.6. The derivations treat one ε(u) and one ε(v), as the page does. With several descriptions the same steps are
repeated; that remark rests on my argument alone.
