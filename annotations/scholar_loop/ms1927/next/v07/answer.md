# Pages 91-92: lists for each quantifier (R214)

**Item.** Remove the quantifiers with a list of terms for each quantifier; find the first proof on which this does not end.

**Outcome.** The repair with lists is not enough: E2 below has two obstacles, and *no* finite lists make its starting formulas right. Yet the theorem is true for proofs without the induction schema (91 r11): the elimination below always ends. With induction the gap stays.

K01-K13: `checks/run_all.py`; K01 checks all proofs by the rules alone.

## 1. The procedure

Two quantifier signs are *one quantifier* if an inference forces it (cut formula of a detachment, same letter of an identity, Ka and Kb of an axiom). Each has a list of numerals; an empty list counts as {0}.

- Axiom (x)Kx -> Kb or Kb -> (Ex)Kx: the value of b goes into the list of that quantifier.
- Obstacle A -> Ba / A -> (a)Ba, or its dual: one copy of the upper part for each z in the list of that quantifier (92 r06-r15).
- If a list grows after its quantifier was expanded, begin again.

**If it ends, all is right (by hand).** Expanded axioms are instances of B1&..&Bk -> Bi or its dual, identities stay identities, detachments stay detachments, the copies give the conjunction as on page 92.

**It ends if there is no circle (by hand).** Write e -> c if a term for c contains the eigenvariable of e. Without a circle the lists are finite, one after the other; so for n18's example E0 (K02).

## 2. Where it does not end

**E1, one list for each quantified *formula*.** C(x): x' not 0. From (x)Cx -> C(a') and C(a') -> C(a) follows (x)Cx -> C(a), by the rule (x)Cx -> (x)Cx; then 0=0. The list takes in a' for each a: endless (K03). One rule, one quantifier axiom: the fewest possible. With lists for each quantifier it ends (K04).

**E2, one list for each *quantifier*.** A = (x)(Ew) w=x'.

    0=0 -> A                    from x'=x' -> (Ew)w=x', rule
    A -> (Ew)w=0'               axiom
    A -> (Ew)w=y'               axiom, y free
    y=0' -> (A -> 0=0)          from the last line
    (Ew)w=0' -> (A -> 0=0)      rule
    0=0                         identity

Let X, Y be the lists of (x), (Ew). The first line needs x+1 in Y for x in X. Then A is right, and the third line needs y+1 in Y for each y in Y: impossible for a finite Y that is not empty. So no choice of lists helps (K05; K06 tries all X, Y in {0..5}). Lists for each *value* of x save E2 (K13).

**E3, no quantifier inside another**: D = (x) x' not 0, B = (x) x'' not 0, C = 0=0, with D & not-C -> B (uses D at a') and B & C -> D (uses B at y'), joined by an identity. Endless (K07). K08: the identities in E1-E3 identify no more than they must.

**Is E2 the first?** A single obstacle G -> (a)Ba with (a)Ba also inside G forces no circle if it stands there outside other quantifiers: the two can be split (K09, with one side letter). Nested occurrences with one obstacle are undecided.

## 3. An elimination that ends (no induction schema)

"All" is not-there-is-not. For each closed (Ex)B take a constant c, named by it. *Rank*: depth of quantifiers in (Ex)B, names not counted.

**Lemma 1.** Each closed instance of a proved formula follows by propositional logic from finitely many formulas: (S) (Ex)B -> B(c); (K) B(t) -> (Ex)B; (N) quantifier-free formulas right for all numerals. *Proof* by induction on the proof. Detachment: unite the sets, other variables become 0. Rule for there-is: put c for the eigenvariable, add S. Equality axioms with quantified A: induction on A.

**Lemma 2.** Let N be numerical and follow from D. Then it follows from a D' of kind (N) only. *Step:* among the constants of highest rank n in D take c, named by (Ex)B, lying inside no other of rank n; let t1..tk be its terms in K, and D0 the rest.
1. Put B(c) for (Ex)B. D0 is unchanged, since only a formula of higher rank could contain (Ex)B. N follows from D0 and all B(ti) -> B(c).
2. So N follows from D0 and not-B(t1), .., not-B(tk).
3. Put ti for c, also inside names. c is not in B, so N follows from D0[ti] and B(ti).
4. By cases, N follows from D0, D0[t1], .., D0[tk].
5. These are again S, K, N. No rank rises, and the other constants of rank n are unchanged: their number falls by 1. Induction on (n, number).

**End.** Put 0 for constants left over and compute the terms: right numerical M1..Mm with M1 -> (.. -> (Mm -> N)) an identity; m detachments give N.

K10-K12 confirm this on E0-E5; the lemmas rest on my argument.

## 4. What remains

- **Induction (92 r19-r25).** Lemma 1 has no case for it. By Goedel's second theorem no bound as simple as the thread length can work for induction with all formulas. Quantifier-free induction: not treated.
- **R214:** without induction `stated, proof supplied by a reader`; with induction `fails as written`. The line should be split.
- `ITEM.md` cites slip S02 (page 8), unrelated: S02 of n18's `run_all.py` was meant; the slip is S31.
