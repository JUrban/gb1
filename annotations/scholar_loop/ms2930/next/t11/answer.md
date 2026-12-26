# Page 26, r30: the step without I 3

**Item.** Can r30, (A→B)→(¬¬A→¬¬B), be reached from I 1, I 2, I 4 and the new formula N (r16) alone, without I 3?

**Outcome: yes.** The derivation is below. A program checked it line by line: 98 lines, each an instance of I 1, I 2, I 4 or N, or a detachment. I 3 itself also follows from these four formulas, so on this page I 3 is never indispensable.

Formulas (rows of page 26; I as on page 22):

* I 1 A→(B→A); I 2 (A→(A→B))→(A→B); I 4 (B→C)→((A→B)→(A→C)); N (¬A→¬B)→(B→A).
* Rules: substitution and detachment.

## The derivation

"Chain" is the derived rule of r05–r07 (I 4 and two detachments). "Prefix" means: from X→Y infer (Z→X)→(Z→Y), by I 4.

1. ¬B→(B→A). Chain of I 1 and N (r17).
2. ¬¬A→A. As on the page, r19–r25, with I 2.
3. A→¬¬A. As on the page, r26–r29.
4. Rule: from X→Y infer ¬Y→¬X. By 2 and 3 and the chain, ¬¬X→X→Y→¬¬Y; then N.

Now the exchange that I 3 would have supplied. Put
c := A→B, d := c→B, e := A→d, that is, e = A→((A→B)→B).

5. c→e. Prefix A to B→(c→B), which is I 1.
6. ¬e→¬c. Rule 4 on step 5.
7. ¬c→d. Step 1, since d = c→B.
8. d→e. I 1.
9. ¬e→e. Chain of 6, 7, 8.
10. e. From 9 and 3, ¬e→¬¬e. By 1, ¬¬e→(¬e→¬t), with t any theorem. The chain and I 2 give ¬e→¬t, N gives t→e, and t is detached. Hence **A→((A→B)→B)**.

With this, r30:

11. ((¬¬A→A)→X)→X. Put ¬¬A→A for A in 10 and detach step 2.
12. (A→B)→(¬¬A→B). I 4 gives (A→B)→((¬¬A→A)→(¬¬A→B)); chain with 11.
13. (¬¬A→B)→(¬¬A→¬¬B). Prefix ¬¬A to step 3.
14. **(A→B)→(¬¬A→¬¬B)**. Chain of 12 and 13. This is r30.

r31 and r33 then follow as on the page, so N with I 1, I 2, I 4 gives V 1.

**I 3 as well.** With T for step 10 and B for I 4, the detachments B(T(BBT))(BBT) (Church's term for exchange) give (A→(B→C))→(B→(A→C)). The program checked this too (202 lines).

## What cannot be left out

Suppose r25 and r29 are already granted. Three four-valued tables show that r30 still fails when one of the following is missing. In each, the formulas named are always distinguished, detachment preserves this, and r30 is not always distinguished.

| granted besides r25, r29 | missing | r30 |
|---|---|---|
| I 1, I 2, I 4 | N | fails |
| I 1, I 2, N | I 4 | fails |
| I 1, I 4, N | I 2 | fails |

So the reference "with the help of I 4)" is not the whole of the step:

* I 4 is needed, but I 4 with r25 and r29 is not enough, even with I 1 and I 2 added.
* Something must do the exchange: either I 3 (the short way, found by the ledger reader) or N used a second time together with I 2 (steps 5–10).
* The first table also shows that I 3 does not follow from I 1, I 2, I 4 alone. If it did, r30 would follow there, by the ledger reader's derivation.

## What this means for the page

r30 is right as it stands. Since group I is presupposed throughout, using I 3 is legitimate and is not circular; naming only I 4 is a shortened reference. That Bernays had the short way by I 3 in mind is likely, but the page does not say so.

The ink of r30 agrees with the earlier change: a capital I with head and foot stroke, then "4).". Nothing in this item puts a reading at stake.

## Matters touched

* X66: settled. I 3 may be used and may also be spared.
* Ledger line L24 of c07: its remark "whether I 3 can be spared is not decided" can be replaced by "it can be spared".
* The account's remark that I 3 depends on I 1, I 4 and V is not contradicted. The new fact beside it is that I 3 follows from I 1, I 2, I 4 and N. V is not presupposed, so there is no circle on page 26.

## How far the checks go

The derivations are complete: the lines are generated from short proof terms, and a separate routine accepts each line only by the rules. `tools/logic.py` accepts the lines of r30 as well. The tables are checked for all values. No step rests on my argument alone.

**Left open.** Whether I 1 could also be spared, with r25 and r29 granted. All three-valued tables were tried, and a bounded search was made with four and five values; no table was found. That proves nothing, and the item does not ask it.
