# Pages 54–57 of the 1927 notebook: commentary

What is marked [text] stands in the manuscript; [reconstructed] is mine.

## 1. Set theory: from the axioms to the ε-axioms (pp. 54–55)

**Presupposed (p. 53).** Things are sets; basic relation El(x,y); sets with the same elements are identical. Axioms: 1a there is a thing; 1b if x is not in a, a+(x) exists; 2 the extent of a predicate that holds only of elements of some set is a set; 3 union; 4 set of all subsets.

**Finite sets** (54 r02–r04).
1. ∅ exists [text]. Take a by 1a and separate by a contradictory condition, axiom 2 [reconstructed].
2. {a} = ∅+(a), and by repeated adjunction {a, b, …, k} [text gives the result; the steps are reconstructed].

**Axiom 5, infinity** (54 r05–r08) [text]: there is a set containing ∅ and with x also x ∪ {x}. This is von Neumann's successor, not Zermelo's {x}. The text says that analysis can then be founded from 2)–4) (r09); 5) is understood.

**Axiom 6, choice** (54 r10–r23).
1. 𝔐 a set of mutually disjoint sets. Then there is a set having exactly one element in common with each element of 𝔐 [text].
2. All candidates are subsets of ⋃𝔐, hence elements of 𝔗(𝔙(𝔐)); by axiom 2 the set R of those subsets that meet every element of 𝔐 in exactly one element exists without choice [text gives the two sets; the reference to axioms 3, 4, 2 is reconstructed].
3. The axiom says R ≠ ∅; in other words, a product is 0 only if a factor is 0 [text]. For finite 𝔐 with m, n, …, s elements, R has m·n·…·s elements [text].
4. The hypothesis that no element of 𝔐 is empty is missing in the statement and is supplied only by point 3.
5. The use for the well-ordering theorem is reported from Zermelo, not proved.

**Strengthening** (54 r24–r25) [text; its second half was missing from the reading]: every non-empty set whatever is represented by one of its elements. So there is one function V on all sets with V(M) ∈ M for M ≠ ∅: global choice, stronger in form than axiom 6.

**From sets to predicates** (55 r02–r16).
1. If the extent M of P is a non-empty set, ε_xP(x) := V(M) [text].
2. If P holds of one thing only, ε_xP(x) is that thing; the new symbol continues the descriptive ε of p. 53 [text].
3. ∅ may represent itself [text]; so ε is defined also for empty predicates.
4. (x)(P(x) ⇄ Q(x)) → ε_xP(x) = ε_xQ(x) [text]. Equal extents, so equal values of V [reconstructed].
5. P(y) → P(ε_xP(x)) [text]. M is not empty, V(M) ∈ M [reconstructed].

**Removing the sets** (55 r17–r26) [text]. Drop the condition that the extent be a set. Formula 5 is then an axiom, the *logical axiom of choice*; formula 4 is added as the *axiom of choice equality*. The logical point: before this step both formulas are theorems about V; after it they are postulates about all predicates, and neither mentions sets.

**Later use.** P. 81 reintroduces both formulas in the calculus, under the same two names, by dropping the uniqueness condition of the descriptive ε; p. 98 proves the second from a sharper, least-number form of ε. The definition of the quantifiers by ε is on p. 114.

## 2. Transition (p. 56, r01–r04)

The writer's page 52 is lacking. What remains: if all possible concept formations are admitted in the axiom of separation, which Zermelo's axioms do not forbid, the system of sets is uncountable [text; by Cantor's theorem applied to the set of subsets of an infinite set, reconstructed]. The lost first half probably treated the restricted concept formation of p. 53, for which a countable system suffices; that is a conjecture from "on the other hand".

## 3. The finite standpoint (pp. 56–57)

**Programme** (56 r05–r12) [text]. The attempts to exhibit the actual infinite failed. Number theory is to be built on unlimited counting, without the finished totality of numbers. Inference restricted in this way is called finite.

**Recursion** (56 r13–r20) [text]. φ(0) is known, φ(n+1) = B(φ(n)). This is not taken as defining a function φ; it gives for each proposed n a procedure to compute φ(n).

**Direct definitions with numerals** (57 r00–r11) [text].
1. a+b: the sign got by appending b to a. One recognises that it is a numeral.
2. a·b: the sign got by putting a for each 1 of b. It follows that it is a numeral.
The two corrections matter: Bernays struck "numeral" in both definitions and wrote "sign", so that the second sentence of each is a statement with content.

**Laws** (57 r12–r17).
1. a+(b+c) = (a+b)+c: both are the 1s of a, b, c in this order [text].
2. a(b+c) = ab+ac: replacement in b followed by c [formula in the text; reason reconstructed].
3. a(bc) = (ab)c: two replacements in succession [formula in the text; reason reconstructed].
These formulas are communications about given numerals, not objects of the theory [text].

**What needs more** (57 r19): the remaining laws, for which p. 58 introduces "intuitive induction". p. 59 uses it for a+b = b+a, then gets (a+b)c = ac+bc and ab = ba.

## 4. Sources

- Axioms 1–6: Zermelo 1908, with adjunction instead of pairing and a von Neumann successor in the axiom of infinity.
- P(y) → P(ε_xP(x)): Hilbert's logical ε-axiom. The motivation through a universal choice function on sets is spelled out here.
- P. 56 r05 to p. 57: close to § 2 of Hilbert–Bernays I (1934), including the numeral figures and formulas as communications.

## 5. Slips, and what stays open

- 54 r15: non-emptiness not stated.
- 57 r00: a leftover word before a cancelled one.
- 54 r16.12: "now" or "only"; the proof is the same. A clearer photograph of the last stroke would settle it.
- 55 r02.1 (adjective of the function on sets) and 55 r18.7 (adverb): read with moderate certainty; another certain example of each word in this notebook would settle them.
- 54 r09.13: "analysis" is supported by the sense and by the outline not being arithmetic; no shorthand example was available.
- The writer's page 52.
