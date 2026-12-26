# Page 28, r04: I 1 is independent while II 3 stands, and dispensable once A→(B→A&B) replaces it

**Item.** Give a model for the independence that belongs to "then the formula A→(B→A) is dispensable" [R071].

**What is to be shown.** Page 28, r01–r04: in place of the third formula of II one can take A→(B→A&B); *then* I 1 is dispensable. So there are two halves:

1. I 1 does not follow from I 2, I 3, I 4, II 1, II 2, II 3 (I also add III, IV, V);
2. I 1 follows from I 2, I 3, I 4, II 1, II 2 and the new formula.

**Outcome.** Both hold, with & in r03. The first half holds even beside all of III, IV and V, if V 2 is (A→¬A)→¬A.

## 1. The table

Values 0, 1, 2; the distinguished value is 2. The value 1 counts as true in an antecedent and as false in a consequent:

    A→B = 0 if A is 1 or 2 and B is 0 or 1; otherwise 2
    A&B = 2 if A = B = 2; otherwise 0
    A∨B = 0 if A = B = 0; otherwise 2
    A~B = 2 if A = B = 0 or A = B = 2; otherwise 0      (so 1~1 = 0)
    ¬0 = 2, ¬1 = 2, ¬2 = 0

* I 2–4, II 1–3, III 1–3, IV 1–3, V 1, V 2, V 3 always have the value 2 (K01, all assignments).
* If A and A→B have the value 2, so has B (K01). A formula that is always 2 stays so under substitution. So everything derivable has always the value 2.
* A→(B→A) with A = 1, B = 2: 2→1 = 0, and 1→0 = 0 (K02). Hence I 1 is not derivable.
* The new formula fails in the table too (K03), as it must by part 2.

With ¬ = 2, 1, 0 the same table satisfies (¬A→¬B)→(B→A), the formula of page 26 that replaces V (K06). Three values are the least number: no two-valued table separates I 1 from I 2–4 (K08).

## 2. The derivation

1. A&B→A (II 1)
2. (B→A&B)→(B→A) (I 4, 1)
3. (A→(B→A&B))→(A→(B→A)) (I 4, 2)
4. A→(B→A) (3 and the new formula)

Checked line by line (K09). II 2 with I 3 serves as well as II 1 (K10), but one of the two is needed: with A&B constantly 2 all other formulas hold and I 1 fails (K07). II 3 comes back from the new formula and I 2–4, without I 1 (K11), so the shortened system is as strong as the old one.

## 3. What I 1 does in the old system

The table also refutes A→A (K05). This is all that is missing: from I 3, I 4, II 1, II 3, III **and A→A**, I 1 follows (K12, 127 lines checked). Outline:

* For a derivable X→Y one gets (Y→Y)→(X→X) by II 1, II 3 and (X→X)→(Y→Y) by III. With X→X∨Z and Z→X∨Z this gives (A→A)→(C→C) for any A, C.
* I 3 on A→A gives C→((C→C)→C); hence C→(T→C), T being A→A.
* II 1, II 3 give (T→B)→((T→C)→(T→B)); hence B→(C→(T→B)); and (T→B)→B holds because T is derivable. So B→(C→B).

**Consequence for page 22.** By the lecture account (`lecture_v3.md`) that page allows A→¬¬A "also" for V 2. With it A→A follows from V alone by the chain (K13), and then I 1 follows from the remaining formulas (K14). So:

* with (A→¬A)→¬A, I 1 is independent of all the other formulas (K01, K02);
* with A→¬¬A it is **not**; no table can exist.

The account says I 2 behaves the other way round. This touches R055 (each formula independent, one exception), which my item does not cite; page 22 is not in my folder, so I propose no status for it.

## 4. The ink of r03

Between the last A and B stands a sign with a closed loop, a second bow below it, and a stroke running out to the right: the & of this hand. The ∨ in r07 and r18 of the same page is a small open angle without a loop. So r03.1 reads A→(B→A&B); the row is marked T, hence a doubt. In r04 the formula is clearly A→(B→A).

The choice matters: A→(B→A∨B) always has the value 2 in the table (K04). Even if it were *added* to all the other formulas, II 3 included, I 1 would remain independent. This strengthens ledger line L54, whose table did not satisfy III 3.

## 5. The new list

In the list I 2, I 3, I 4, II 1, II 2, A→(B→A&B), together with III and IV, tables show that each of I 2, I 3, II 1, II 2 and the new formula is independent of all the others (K15–K19).

## What remains open

* Whether I 4 is independent in the new list. A complete search of the two- and three-valued tables found none that refutes I 4 alone; that proves nothing. It is not needed for the item. (Exploratory program, not kept.)
* The page gives neither the derivation nor the independence; both are supplied here. R071 keeps its status "stated, proof supplied by a reader", now with both halves.
