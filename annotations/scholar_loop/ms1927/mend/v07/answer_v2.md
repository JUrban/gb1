# Pages 91-92: lists for each quantifier (R214)

**Item.** Remove the quantifiers with a list of terms for each quantifier; find the first proof on which this does not end.

**Outcome.** The repair with lists is not enough: E2 below has two obstacles, and *no* finite lists make its starting formulas right. Yet the theorem is true for proofs without the induction schema (91 r11): the elimination below always ends. With induction the gap stays.

K01-K21: `checks/run_all.py`; K01 checks all proofs by the rules alone (E6: K15).

## 1. The procedure

Two quantifier signs are *one quantifier* if an inference forces it (cut formula of a detachment, same letter of an identity, Ka and Kb of an axiom). Each has a list of numerals; an empty list counts as {0}.

- Axiom (x)Kx -> Kb or Kb -> (Ex)Kx: the value of b goes into the list of that quantifier.
- Obstacle A -> Ba / A -> (a)Ba, or its dual: one copy of the upper part for each z in the list of that quantifier (92 r06-r15).
- If a list grows after its quantifier was expanded, begin again.

**If it ends, all is right (by hand).** The starting formulas are of four kinds.
- Quantifier axioms: the lists are closed, so the value of b is in the list, and the expanded axiom is an instance of B1&..&Bk -> Bi or its dual.
- Identities stay identities: the places of one letter have the same quantifiers, hence the same lists.
- Equality axioms t=u -> (At -> Au). At and Au are one formula with two arguments, like Ka and Kb of an axiom, so by the definition above corresponding quantifiers in them are one and have the same list. After the expansion At and Au therefore differ only in having t for u. If t and u have different values, the premise is wrong and the formula right; if they have the same value, At and Au are both right or both wrong, and the formula is right (K14; with two different lists it can be wrong).
- Axioms without quantifiers (a=a, a' not 0, delta a' = a) are right for all numerals.

Detachments stay detachments, and the copies give the conjunction as on page 92.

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

**Is E2 the first?** No. One obstacle and one quantifier axiom suffice, with one list for each quantifier and no quantifier inside another. **E6**: let Ba be a' not 0, A = (a)Ba, let F, E, N all be 0=0, and G = (F -> A) & ((F & E) v not-A).

    (1) A -> Ba'                                                               axiom, a free
    (2) E -> (Ba' -> Ba),  not-F -> Ba                                         from Ba
    (3) (A -> Ba') -> ((E -> (Ba' -> Ba)) -> ((not-F -> Ba) -> (G -> Ba)))     identity
    (4) G -> Ba                                                                (1), (2), (3)
    (5) G -> A                                                                 rule, the only one
    (6) F -> N,  A -> N                                                        from N
    (7) (G -> A) -> ((F -> N) -> ((A -> N) -> N))                              identity
    (8) N                                                                      (5), (6), (7)

*The A of (1) and the A of the rule are one quantifier, and no choice of finer identities avoids it.* Call the A of (1) A1, the two in G A2 and A3, the A of the rule A4; the detachment of (5) makes the G of (3) and (7) the same.
- If A2, A3 are told apart, (3) is no identity: F, A2, Ba' right, E, A3, Ba wrong.
- If A1, A2 are told apart, (3) is no identity: F, E, A2 right, A1, Ba', Ba wrong.
- Let A5 be the A of A -> N. If A4, A5 are told apart, (7) is no identity: A4 right, A5, F, N wrong. If A4, A5 are one and A3 is told apart from them, (7) is no identity: A3 right, A4, A5, F, N wrong (then G is wrong).

So A1 to A4 are one (K16 tries all splittings). By (1) its list takes in the value of a' for every a in it, since a is the eigenvariable of its rule. An empty list counts as {0}; so the list never closes (K15: a circle, one new numeral in each of 40 rounds).

Fewer do not suffice: without a rule there is no eigenvariable, without a quantifier axiom no term goes into a list; in both cases there is no circle, and the procedure ends (section 1). E6 does not do what E2 does: Ba is right for every numeral, so A is right for any list, and all starting formulas of E6 are right for any lists (K17). Only in E2 is it shown that no finite lists can be right.

## 3. An elimination that ends (no induction schema)

"All" is not-there-is-not. For each closed (Ex)B take a constant c, named by it. *Rank*: depth of quantifiers in (Ex)B, names not counted.

**Lemma 1.** Each closed instance of a proved formula follows by propositional logic from finitely many formulas: (S) (Ex)B -> B(c); (K) B(t) -> (Ex)B; (N) quantifier-free formulas right for all numerals. *Proof* by induction on the proof.

*All cases covered.* The calculus has starting formulas, putting in (formulas for formula letters, terms for free variables), renaming of bound variables, detachment and the two quantifier rules. Two of these are removed first.
- Renaming: formulas that differ only in the names of bound variables count as one formula, with one constant. Then renaming is no step.
- Putting in: resolve the proof into a tree, each formula used once (87-88, 91 r11-r12). Take an uppermost step that goes from X to X* by putting in; the tree above X has no such step. In that tree give each eigenvariable a new name that occurs neither in the tree nor in what is put in, and rename bound variables so that nothing put in is caught. Now put in throughout this tree. (P -> Q)* is P* -> Q*, so detachments stay. In a rule A -> Ba / A -> (a)Ba, or its dual, A* does not contain the new eigenvariable, so the rule stays. An instance of an identity or of an axiom stays one. So X* is proved without this step, and there is one such step fewer. Go on until none is left (K18; without the new names the condition on the eigenvariable breaks). Formula letters that are left become 0=0, in the same way.

There remain: identities (they follow from nothing), the two quantifier axioms (K), axioms without quantifiers (N), equality axioms, detachment and the two rules. Detachment: unite the sets, other variables become 0. Rule for there-is: put c for the eigenvariable, add S. Equality axioms with quantified A: induction on A.

**Lemma 2.** Let N be numerical and follow from D. Then it follows from a D' of kind (N) only.

*Choice of c.* Say that the constant c named by (Ex)B *has a line* in D if (Ex)B -> B(c) or some B(t) -> (Ex)B is in D, whether or not c itself stands there. If no constant has a line, D is of kind (N) only, and we are done. If not, let n be the highest rank of a constant that has a line. Among the finitely many constants of rank n that have a line take c, named by (Ex)B, lying inside no other of them; let t1..tk be its terms in K, and D0 the formulas of D that are not lines of c.
1. Put B(c) for (Ex)B, but not inside names. D0 is unchanged: by the choice of n its lines S and K belong to other formulas (Ex)C of rank at most n, (Ex)B is not (Ex)C, and only a formula of higher rank could contain (Ex)B; its formulas N have no quantifier. The lines of c become B(c) -> B(c) and B(ti) -> B(c), since B has lower rank than (Ex)B. N is numerical and unchanged. So N follows from D0 and all B(ti) -> B(c) (K19).
2. So N follows from D0 and not-B(t1), .., not-B(tk).
3. B(c) gives every B(ti) -> B(c); so by 1. N follows also from D0 and B(c). In this put ti for c, also inside names. c is not in B, since B stands inside the name of c; so B(c) becomes B(ti). N has no constants. So N follows from D0[ti] and B(ti). (ti may contain c; then c stands in D0[ti] again, which does no harm.) (K20)
4. By cases, N follows from D0, D0[t1], .., D0[tk].
5. These are again S, K, N: a line of (Ex)C becomes a line of (Ex)C[ti], whose constant is the old one with ti for c in its name; a formula right for all numerals stays so. Names do not count for the rank, so no rank rises. The other constants of rank n that have a line do not have c in their names, by the choice of c, so they are unchanged. The lines of c were all in D minus D0 and are gone; no new one arises, because lines of rank n come only from lines of rank n, and those keep their (Ex)C. So the number of constants of rank n *that have a line* falls by exactly 1 (K21), even if c itself still stands somewhere. When the number is 0, n falls. Induction on (n, number); at the end no constant has a line.

**End.** Put 0 for constants left over and compute the terms: right numerical M1..Mm with M1 -> (.. -> (Mm -> N)) an identity; m detachments give N.

K10-K12 confirm this on E0-E5; the lemmas rest on my argument.

## 4. What remains

- **Induction (92 r19-r25).** Lemma 1 has no case for it. Quantifier-free induction: not treated.
- **R214:** without induction `stated, proof supplied by a reader`; with induction `fails as written`. The line should be split.
- `ITEM.md` cites slip S02 (page 8), unrelated: S02 of n18's `run_all.py` was meant; the slip is S31.
