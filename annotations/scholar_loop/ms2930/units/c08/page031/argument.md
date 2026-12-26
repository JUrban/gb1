# Page 31: argument

**S1** (r02, r04) Hertz's problem. Objects: sentences a -> b, where a, b are "elements" (for example events). Holds (definition).

**S2** (r05-r07) Rule of Kettenschluss: from a->b and b->c infer a->c. Holds (definition). Read the arrow as a transitive relation between elements.

**S3** (r08-r10) A system of sentences is "closed" if the Kettenschluss applied to its sentences gives nothing new. Holds: closed = transitive relation.

**S4** (r11) "Axiomatisches System": only the term is written. Status: gap. Reconstruction from p. 37-39: a set of sentences from which exactly the sentences of
the closed system follow by Kettenschluss; for the next claim it must also be independent (no axiom follows from the others).

**S5** (r12) Assumption: finitely many elements.

**S6** (r13-r16) *Theorem, no proof given:* a closed system has different axiom systems if and only if it contains a cycle a1->a2, a2->a3, ..., a(n-1)->an, an->a1.
Status: gap: "independent" is not said (without it every derivable sentence could be added and the claim is empty). With it:
 *Necessary* (reconstruction). Let there be no cycle through two different elements. Call a->b of S (a, b different) irreducible if no c of S lies between, i.e. never a->c and c->b.
 An irreducible sentence is no conclusion of others, so it is in every axiom system. As S is finite and without cycles, every a->b is composed of irreducible ones.
 (A sentence a->a, if it is counted at all, follows from others only through a cycle, so here it is in every axiom system.) Hence just one independent axiom system.
 *Sufficient* (reconstruction, with an exception). In a class of mutually connected elements with n >= 3 members S contains all a_i->a_j; the cycle in one
 direction and in the other are two independent axiom systems of the class. With n = 2 and a further element c, say a<->b, both ->c, the sentence to c may start from a or from b.
 *Exception:* if every cycle is of just two elements a<->b which have no connection to any other element, the independent axiom system is unique: {a->b, b->a}.
 (Checked by enumeration: 2-cycle alone 1 system, 3-cycle 5, 2-cycle with one further element 2.) So the sufficiency needs a cycle of at least three elements,
 or a two-cycle linked to something else. The page writes a1, a2, a3 before the dots, which fits n >= 3, but states no condition.

**S7** (r17-r18) More general problem: complexes as antecedents, (a b c) -> d. Holds (definition). Meaning: if a, b and c, then d.

**S8** (r19-r20) Logically self-evident ("trivial") sentences: the consequent is one of the antecedent's elements: ab->a, abc->b, and so on. Holds.

**S9** (r20-r22) Unmittelbarer Schluss: from ab->c infer abd->c. Status: with the transcription's abc->c **conflict** (that sentence is trivial and needs no premise);
the ink has abd->c. Holds.

**S10** (r23-r29) "Syllogismus", shown in an example: ab->r, bcd->s, ref->t, and rstu->v; conclusion abcdrefu->v. Holds: r, s, t in the last premise are
replaced by ab, bcd, ref; the b that occurs twice is written once; u stays. The r on the left comes from ref->t, not from the last premise.
General form: A1->b1, ..., An->bn, b1...bn C -> d give A1...An C -> d.
