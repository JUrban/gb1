# Proofs of pages 54–57

Notation: x+(x) = x ∪ {x}; 𝔙(𝔐) = ⋃𝔐; 𝔗(a) = set of subsets of a; V = the function that gives every non-empty set its representative. *[supplied]*: not in the text. Program checks over small domains or short numerals are evidence, not proofs; the reasons given here are the proofs.

## Page 54

**1. The null set exists** (r02).
1. There is a thing a (1a) *[supplied]*.
2. "x in a and not x in a" holds only of elements of a, so by 2) its extent is a set; it is empty *[supplied]*. L01.

Verdict: complete as read (result in the text, reason supplied).

**2. For things a, b, …, k there is the set with just these elements** (r03–r04).
Adjoin a to the null set, then b, and so on; skip a thing already present. L02.
Verdict: complete as read. Axioms 1b) and 2) together have no model with 1 to 3 things (L03), so an infinite *set* is what is lacking, not infinitely many things.

**3. Axiom 5, infinity** (r05–r08). No set of finite rank satisfies it (L04, searched below rank 5).

**4. Analysis from 2), 3), 4)** (r09).
Verdict: fails if taken by itself: the sets of finite rank are closed under the three axioms and contain no infinite set (L05). Meant is: 5) being given (L41, not checkable). The ink names only the three. `lecture/lecture.md` judges the same; the calculation agrees.

**5. Axiom 6, choice, and its reformulation** (r14–r21).
1. 𝔐 a set of disjoint sets; then there is a set of representatives (r15). L07: false when the null set is in 𝔐, and in the searched range only then. L08: right with "not empty". L09: "disjoint" is needed.
2. Every set of representatives is a subset of 𝔙(𝔐), so an element of 𝔗(𝔙(𝔐)) (r16, r18). L10.
3. The set of those elements of 𝔗(𝔙(𝔐)) that have exactly one element in common with each member of 𝔐 exists (r16, r19). L10, L16.
4. The axiom: this set is not empty; a product is 0 only if a factor is 0 (r20–r21). L11.
5. Finite case: the number is m·n·…·s (r22–r23). L12.

Verdict: gap at step 1: non-emptiness of the members is not written; step 4 supplies it. No reading of the ink removes the gap.

**6. Well-ordering theorem** (r11–r13). Cited from Zermelo, not proved. L06 shows the use of the choices for finite sets only.

**7. Strengthening** (r24–r25). Every non-empty set is represented by one of its elements.
It implies axiom 6 for non-empty members: {V(m) : m in 𝔐} is a set of representatives, by disjointness *[supplied]*. L13. "Not empty" is needed (L14), "an element" is needed on page 55 (L15).
Verdict: complete with the change of L15.

## Page 55

**8. Definition** (r02–r08, r11–r12). M the extent of P, M ≠ ∅: ε_xP(x) := V(M). For M = ∅ one may put V(∅) = ∅. L17, L19.

**9. If P holds of one thing only, that thing is ε_xP(x)** (r09–r10). The extent has one element and V(M) is in M. L18. Verdict: complete as read.

**10. (x)(P(x) ⇄ Q(x)) → ε_xP(x) = ε_xQ(x)** (r13).
Equal extents are the same set by the uniqueness axiom, so V has the same value *[supplied]*. L20; the brackets are required as read, L26.
Verdict: complete as read (the reason is supplied).

**11. P(y) → P(ε_xP(x))** (r14–r16).
If P(y), then M ≠ ∅, so V(M) is in M, that is P(ε_xP(x)) *[supplied; the text notes "explain"]*. L21; sentence and formula agree, L22.
Verdict: complete with the change of L15.

**12. Removal of the sets** (r17–r26). The condition that the extent of P be a set is dropped (reading L25). Formula 11 is then an axiom without the element relation (L23). Formula 10 does not follow from it (L24: two things, two predicates of equal extent, different choices), so that it has to be *added*, as r24 says.
Verdict: complete with the change of L25.

## Page 56

**13. With all concept formations the system is uncountable** (r01–r02).
5) gives an infinite set a; 𝔗(a) contains every subset; if a map of a into 𝔗(a) is given, the set of all x not in their image is missed *[supplied]*. L27 is the finite kernel.
Verdict: gap: only the result is in the text; the infinite case is not checkable (L42).

**14. Recursion as a procedure** (r15–r20). φ(0) known, φ(n+1) = B(φ(n)).
For a given n use the second formula n times downwards, then the first. L28: the value is unique and n+1 uses suffice; L29: both formulas are needed.
Verdict: complete as read.

## Page 57 (numerals 1, 11, …)

**15. a+b is a numeral** (r03–r06): every 1 of b is appended as in forming a numeral. L30. Complete as read.

**16. a·b is a numeral** (r09–r11): a row of copies of a, by 15. L31. Complete as read.
Whether the definitions say "sign" or "numeral" makes no difference to the calculation (L37).

**17. a+(b+c) = (a+b)+c** (r12–r14): both are the signs of a, b, c in this order. L32, L33. Complete as read.

**18. a(b+c) = a·b + a·c** (r15): replacement in b followed by replacement in c *[supplied]*. L34. Complete as read.

**19. a·(b·c) = (a·b)·c** (r17): putting b for each sign of c and then a for each sign of the result is putting a·b for each sign of c *[supplied]*. L35. Complete as read.

**20. The further laws need another way of inference** (r19). L36 supports this: 17–19 hold for arbitrary figures under the two definitions, whereas a+b = b+a, a·b = b·a and (a+b)·c = a·c+b·c fail there, although they hold for numerals. Their proof has to use that every sign of a numeral is the same. The proofs are on pages 58–59.

Context rows from page 58: L39, L40; both hold.
