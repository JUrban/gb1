# Page 97, r17.2: "Ein Disjunktionsglied aber lässt sich auf die Form bringen"

**Item.** Does the ink have "Disjunktionsglied" where the argument needs a member of the conjunctive form, and what hangs on it?

**Outcome.** One reading: the ink has *Disjunktionsglied*. No result changes status. The word means "the member, which is a disjunction". The ledger's line L44 goes too far: the sentence is not false in the other sense either, but it is then idle.

## What each reading would mean

A *unit* is (x)(A(x) v B̄(x) v …) or (Ex)(Ā(x) & …). All letters are one-place. r20 is (x)(y)…(u)(Ev)F(x,y,…,u,v), F without quantifiers.

**1. A member of the conjunctive form of r15, itself a disjunction of units** (also the sense of "Konjunktionsglied", if that were the word). True, and what r21 needs. By hand, each step decided by program:

1. Barred units become units of the other kind (K05).
2. Rename the all-variables apart and draw the all-signs forward: (x)A(x) v p ~ (x)(A(x) v p) (K02).
3. Unite the existence units: (Ex)A(x) v (Ex)B(x) ~ (Ex)(A(x) v B(x)) (K03). So the one (Ev) of r20 is right.
4. Draw (Ev) forward (K04). If a sign is missing, put it in idle (K06).

Induction on the number of units gives the general case; the induction is my argument. Up to three units the whole statement is decided directly (K07). Page 94 then decides each member.

**2. A member of a disjunctive form, a conjunction of units.** Here step 3 is wrong (K08), and L44 therefore says "fails on the paper". But the sentence itself claims only that the form can be reached, and it can:

(Ev)C₁ & … & (Ev)C_k ~ (x₁)…(x_{k−1})(Ev)G,
where G is the conjunction over i = 1…k of: "if each C_j with j < i is true of some x, and C_i of none, then C_i(v)".

Proof.
* Left to right: given x₁,…,x_{k−1}, at most one i has a true "if" part, the first C_i true of none of the x. Choose v with C_i(v); if there is no such i, any v.
* Right to left: suppose some C_i is empty, and let i be the first. Choose x_j with C_j(x_j) for j < i, and the remaining x at will. The first unhit number is i, so G demands C_i(v), which no v satisfies.

For k = 1 there are no x. All-units go in as further members of the matrix (K11). Decided completely for k = 1, 2, 3 (K10) and k = 4 (K12). The ledger's own counterexample has the form r20 with another matrix: (x)(y)(Ev)(A(x) & B(y) & (C(x) ~ C̄(v))) (K09).

This sense still does not fit. The page has just made a conjunctive form and asks for the validity of its members. In a disjunction the members cannot be asked singly: (x)A(x) or its negation is valid, neither member is (K13).

**3. A single unit** as member of the disjunction. True but trivial: one sign suffices, and the row (x)(y)…(u) of r20 has no purpose.

So the choice of word decides no result; only the explanation of the step differs.

## The ink

*r17.2.* The word begins low with a narrow upright loop; at its foot a small closed loop is joined on; then a straight rising stroke, a zigzag, a long rising stroke with a round head and a small knotted ending. Apart from it stands the short sign for *glied*.

*Compared* (`checks/sheet.png`):
* The same double-looped beginning: "disjunktive" in r07, "Disjunktionsgliedes" p. 65, "Disjunktionsglieder" p. 84, "Disjunktion" p. 74.
* "Konjunktions-" in r14, "konjunktive" in r15, and the words on pp. 41, 65, 84 begin with a wide open arch and have no loop at all.

Nothing at r17.2 is struck out, written over or inserted. The two words cannot be confused here. The transcription is right. r17.1 "Ein", a long wave, agrees with "ein" elsewhere (`checks/sheet2.png`).

## Is it a slip?

The ink cannot say what he intended. Three things favour sense 1:

* r19, struck out below the sentence, begins A v B̄ v … v. He seems to have started to write the member down, as a disjunction.
* r14 "Konjunktions-" is an insertion over "glied" in r15. He kept the two words apart, and it is the Konjunktionsglied that must be valid.
* The example of page 98 (machine reading, `whole.md`) does just this: a disjunction of three units becomes (x)(Ey){…}. The formulas are equivalent and valid (K15).

Against it: on page 65 the word is transcribed in lists where it seems to have the usual sense, member of a disjunction. So the expression is loose or a slip; it is not a false statement.

## For the tables

* R226 stays "proved on the page with a repair". The repair is only the missing restriction to one-place letters. Suggested note: "Disjunktionsglied (r17.2, certain in the ink) = the member of the conjunctive form, itself a disjunction".
* Ledger c23 L44: "fails on the paper" should be withdrawn. What fails is one way of proving it (K08), not the sentence (K09–K12).
* Edition: keep the word, with a note. No `changes.tsv`, since no token changes or is doubted.

## Open

Only the writer's intention: loose wording or slip.
