# The two definitions of infinity (R280; pages 121, 124)

## 1. The claim

**D1** (p120 r10–r12, p124 r09–r10): ∃Y[Y irreflexive & transitive & ∀x∃yY(x,y)].
**D2** (p124 r11–r13; in words p120 r13): ∃Y[Y one-to-one & ∀x∃yY(x,y) & ∃y∀x¬Y(x,y)].
**D2w** (p120 r14–r15 in the ink, p124 r14–r17): D2 with only W: Y(x,u)&Y(y,u)&Y(v,x)→Y(v,y) in place of "one-to-one".

p121 r02 reads "Question of the equivalence of the different definitions." That is a question. No row says that they are equivalent. p124 r18–r23, a footnote whose sign stands after D2 (r13), says that the *passage from the second definition to the first* amounts to introducing "<" in Dedekind's number theory. This asserts D2→D1 and names the idea. **Nothing on either page speaks of D1→D2.**

Two senses stay open:
* *By content*: do D1 and D2 hold in the same domains?
* *Formally*: is D1↔D2 derivable by the rules of the second stage? The neighbouring rows (p118; p120 r04–r08; the struck p121 r03 "Beweisbarkeit der Formel") favour this one.

"Different definitions" may also include D2w. I treat all three.

## 2. The page's own argument

For D2→D1, one sentence: introduce "<" as Dedekind does. No definition of "<", no proof. For D1→D2, nothing.

The struck rows p121 r03–r06 directly under the question look like a first attempt (my conjecture): "every irreflexive relation is contained in an irreflexive transitive one" would lead from a successor relation to an order. It is false: exactly the relations with a cycle fail (K07, up to 3 things). The footnote's chain avoids cycles.

## 3. Proofs

### D2→D1 (and D2w→D1), without choice

One-to-one implies W (K02), so let Y satisfy W, be total, and let e have no predecessor. W, used twice, says: *things with a common successor have the same predecessors* (*). K(a,b) is "b is in the chain of a" (p125 r04–r07; for the first thing already p117), N the chain of e.

For x,y in N put x<y :↔ ∃z(Y(x,z) & K(z,y)).

* *Transitive*: chains are closed under Y.
* *Irreflexive on N*, by induction along the chain. Not e<e: everything except e contains each successor of e and is closed under Y. Step: let Y(x,x′) and x′<x′, so Y(x′,z), K(z,x′). The last step into x′ on this way comes from some v (v = x′ if z = x′) with Y(v,x′), and v is x′ or later than x′. By (*) v and x have the same predecessors. v has a predecessor w on this way, and w is x′ or later; so Y(w,x). Hence x→x′→…→w→x, that is x<x, against the hypothesis. (For one-to-one Y simply v=x.)
* *No last thing in N*: x<x′ for each successor x′.
* **Supplement**: D1 speaks of the whole domain. Outside N there may be loops (a thing mapped on itself), where "<" fails. Put every thing outside N below every thing of N and leave them otherwise unordered. This is irreflexive, transitive, and nothing is last.

Finite pieces: K03, K04, K06; control K05. Everything is a substitution for a bound formula variable, so this half is derivable on the second stage, provided formulas with bound formula variables may be substituted, as p117 already needs.

### D1→D2, with choice

Let Y be as in D1. The needed principle can be written with the page's own 𝔉 ("is a function", p121 r07–r11):

(AC) ∀x∃yX(x,y) → ∃F[𝔉(F) & ∀x∀y(F(x,y)→X(x,y))].

Apply it to Y: x<f(x) for all x. Take any a (the domain is not empty) and its chain N under f. Any two things of N are comparable (induction). f is one-one on N: if x<y in N, then y is in the chain of f(x), so f(x)≤y<f(y). a is no value on N, since a≤x<f(x). Let the mapping be f on N and the identity elsewhere. It is one-one, total, and a is no value. (K08, finite pieces.) D2→D2w is trivial.

**The item's "needs dependent choice" is too strong.** Dependent choice is *sufficient* (only the sequence a, f(a), f(f(a)), … is used). Countable choice is also sufficient: D1 gives, without choice, ascending n-tuples for every n; choose one for each n, string them together, omit repetitions, and shift along the resulting sequence. What can be shown is that *some* choice is needed:

### Without choice D1→D2 is not derivable

*Even D1→D2w.* Domain: the rational numbers. Let the formula variables range only over relations unchanged by all order-preserving permutations that fix some finite set E (E depends on the relation). Every relation defined by a formula from such relations is again such a relation, because the permutations carry this whole range into itself. So the rules for bound formula variables hold here. D1 is true: "<" itself. D2w is false: given Y with W, total, and a thing without predecessor, let L₀ be the things without predecessor, Lₙ₊₁ the successors of things in Lₙ. All are non-empty. They are disjoint: whether a thing is in Lₖ depends only on its predecessors, so by (*) a thing in L_m and L_n (m<n) leads back to one in L₀ and L_{n−m}; but L₀ has no predecessors. Each Lₙ is unchanged by the permutations fixing E, and these leave only 2|E|+1 smallest unchanged sets. Contradiction with infinitely many layers. (All 8192 relations with one parameter: K09.)

*D2w→D2 also fails.* Domain: pairs (n,0),(n,1); allowed relations: unchanged by exchanges within all but finitely many pairs. Joining (n,i) to both (n+1,j) gives D2w. A one-one f allowed with finitely many exceptional pairs maps every other pair onto itself, hence the finite rest onto itself: every thing is a value. (K10.)

So without choice D2 ⇒ D2w ⇒ D1 and neither arrow can be turned round. The weakening on p124 is harmless only where choice is admitted.

## 4. What the pages do not name

| needed | where the lecture has it |
|---|---|
| things outside the chain (D2→D1) | nowhere; in Dedekind's number theory the domain *is* the chain (p117), so the matter does not arise there |
| chain, induction | p117; p125 (after the footnote) |
| choice (D1→D2) | used in Löwenheim's theorem, p98–99; an axiom for classes, p110; **not** among the rules p114–115 as read. Page 113 is held back |
| models with restricted relations (independence) | nowhere |

From memory: Dedekind's 1888 treatise (§§ 5–6 chains, no. 64 D2, no. 159 a silent use of choice); Fraenkel 1922 had a permutation argument; Mostowski's ordered model is of 1939; Bernays himself formulated dependent choice in 1942. So the proof was to be had in 1929/30, the independence argument hardly.

## 5. Rounds between argument and ink

1. *Is there an unread word on choice or on the outside things in p124 r19, r21?* r19: zigzag, high loop, long rise with end hook, the same as both cuttings of "gleichbedeutend". It is r20.9, set above the line; the upright with the long stroke beneath it is an insertion guide. r21, under heavy strokes: low wave, rising stroke, crossing arc, as in "Einführung" r20 and two cuttings. So no further word. Changed: nothing; the silence is the lecturer's.
2. *Is the direction read rightly?* "zweiten" has the long descending z-loop, "ersten" the short crossed stem; both like their cuttings. Kept.
3. *Which second definition?* The circled cross stands directly after the bracket of r13, before the weakening is mentioned. So the footnote belongs to D2, though the proof works for D2w.
4. *Question or claim?* p121 r02.1 is the outline of the four cuttings of "Frage"; a full stop ends the row, no verb. This decided the verdict.
5. *p121 r03, struck*: "Beweisbarkeit", "der", "Formel" match cuttings; before them an outline like "Problem". Supports the formal sense, not certain.
6. *W*: read again on p120 r14 and p124 r17; clear.

## 6. Verdict

**Posed as a question.** The lecture settles one half by a pointer (D2→D1; sound after the supplement for the things outside the chain) and is silent on the other. Answer: yes with choice; without it, no. I think the omitted outside things are a tacit simplification, not an error. Whether Bernays noticed the need for choice cannot be seen from the pages.

R280 keeps "left open by the page". Its note should read "some choice is needed; dependent (even countable) choice suffices", with the proof of both halves supplied here.

Open: page 113 (whether a choice rule was given there); what was said aloud.
