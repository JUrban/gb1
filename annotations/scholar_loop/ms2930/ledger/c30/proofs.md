# Proofs of pages 123–125

[P] is said on the page, [R] is reconstructed here. L.. are lines of `ledger.tsv`.
Verdict words: "complete as read" means that every asserted step holds; most of these pages are definitions, and the proofs that they define what they should are [R].

## Page 123

**1. Relations between things (r01–r05).** [P] ∀X(X(a)→X(b)) is a relation between a and b. [R] It is a = b: put X(c) := (a = c) and detach a = a; conversely substitute. L01. *Complete as read.*

**2. Relations between predicates on the first level (r06–r11).** [P] Examples: ∀x(A(x)→B(x)), L02; ∀x∀y(A(x,y)↔B(y,x)), L03, L10, L13; ∀x∀y(B(x,y)↔A(x)), L04, L11, L14. *Complete with the change of L04* (r11). r10 also passes as transcribed, but then only says that A and B coincide. r06: open, L09.

**3. Axiom systems as relations of predicates (r12–r13).** [P] stated. [R] For finitely many axioms: take the conjunction and put variables for the basic predicates. L05. Not checkable in general.

**4. Properties defined with identity (r13–r18).**
 1. Trans, Eind are named (r14, r15). After Eind a colon and no definition: *gap*, filled from p. 121, L06, L12. Eind and Umkeind need identity; Trans does not (L06).
 2. Umkeind A ↔ Eind A(x,y) & Eind A(y,x) (r16), L07.
 3. Eind A & ∀x∃y A(x,y) ↔ 𝔉 A (r17–r18), L08, L12, L15.
*Complete with the change of L08.*

## Page 124

**5. Order and cut (r01–r08).** Ord A: irreflexive and transitive (L16); the lone & under r01 begins a member that was dropped (L17). 𝔖(B,C;A) is the conjunction of
 (1) Ord A, (2) connexity (r05), (3) ∃xB, (4) ∃xC, (5) ∀x(B(x)↔¬C(x)), (6) B(x)&C(y)→A(x,y), (7) C(x)&A(x,y)→C(y).
 L18, L19, L22. *Complete as read.*
 [R] (7) follows from (1), (5), (6): let C(x), A(x,y), not C(y). Then B(y), so A(y,x), so A(x,x), against Ord. L20.
 [R] (6) follows from (2), (5), (7): let B(x), C(y). Then x ≠ y. If A(y,x), then C(x) by (7), against (5). So A(x,y) by connexity. L21.
 So either of the last two may go, not both; (1)–(5) are all needed (L21). The earlier account names only (7) as superfluous.

**6. Infinity, first definition (r09–r10).** ∃Y[Ord Y & ∀x∃yY(x,y)].
 [R] No finite model: from any thing go on to a Y-later thing again and again; in a finite domain one thing returns, and transitivity gives Y(x,x). L23.
 [R] Every infinite domain is a model: needs a countable part (choice), ordered as the numbers, all other things below it. L24. *Complete as read; the second half is not said on the page.*

**7. Infinity, second definition (r11–r13).** ∃Y(Umkeind Y & ∀x∃yY(x,y) & ∃y∀x¬Y(x,y)): a one-one mapping of the domain onto a proper part. L25. [R] A one-one mapping of n things into themselves has n values, so no finite model. L26. *Complete as read.*

**8. The demand without identity (r14–r17).** In place of Umkeind only
 W: Y(x,u) & Y(y,u) & Y(v,x) → Y(v,y).
 1. Umkeind cannot be expressed without =: doubling every thing leaves every formula without = unchanged, but not Umkeind. L28.
 2. [R] Umkeind gives W: x = y by the common successor u. L29. The object of "statt" must be Umkeind: L33.
 3. The converse fails, also together with the other two members: L29, L31.
 4. [R] The weakened formula has no finite model. Let P(x) be the set of predecessors of x. By W (used for x,y and y,x) things with a common successor have the same P. Put things with the same P into one class. If P(u) is not empty, all its members lie in one class, which depends only on the class of u; call it g(class of u). Every class is a value of g, because every thing has a successor. The class of the things without predecessor exists and g is not defined there. So the classes but one are mapped onto all classes: impossible for finitely many. L30.
 5. L32: every single change of an argument in W breaks 2 or 4. L34: with transitivity, as p. 120 is transcribed, finite models exist (2, 33, 804), with W none; this confirms `lecture/lecture.md`.
*Complete with the change of L33.* The transcribed participle in r14.5 fits steps 1–3 badly, "weakened" fits; this is a word and not computed.

**9. Footnote: from the second definition to the first (r18–r23).** [P] It amounts to introducing "<" as Dedekind does. [R] Let f be the mapping, e no value, K(z) the chain of z, N = K(e); x < y iff y ∈ K(f(x)).
 1. Transitive: y ∈ K(f(x)) gives K(f(y)) ⊆ K(f(x)).
 2. Irreflexive on N by induction: e ∉ K(f(e)), which has only values. If f(x) ∈ K(f(f(x))) = f[K(f(x))], then x ∈ K(f(x)), f being one-one.
 3. x < f(x): no last thing in N. L35.
 4. Things outside N: < may fail there (a loop), so put each of them below all of N and leave them unordered among themselves. L36.
*Gap at step 4:* the page is silent on the things outside N; otherwise complete as read (L27).

## Page 125

**10. Chain (r02–r07).** 𝔎(a,b;A) ↔ ∀X{X(a) & ∀u∀v(X(u)&A(u,v)→X(v)) → X(b)}. L37–L39. [R] The set of things reached from a in finitely many steps contains a and is closed, so 𝔎 implies "reached"; conversely every such X contains each thing reached, by induction. *Complete as read.*

**11. At most countable (r08–r09).** ∃Y∃x(Eind Y & ∀y𝔎(x,y;Y)). L40–L43.
 [R] If it holds, x, its successor, the successor of that, and so on form a closed set, hence everything: finite or countable. Conversely number the things and let Y be "next". Without Eind the formula is true everywhere (L41). *Complete as read; the infinite part is by this argument, not by program.*

**12. Predicates with the same properties (r12–r15).**
 1. ∀𝔛(𝔛(A)→𝔛(B)) (struck), L45, L46.
 2. M(A)→M(B), L47.
 3. M(C) := C(a): A(a)→B(a); M(C) := ¬C(a): ¬A(a)→¬B(a), L48.
 4. A(a)↔B(a), generalised ∀x(A(x)↔B(x)), L49.
*Complete as read*; the converse is extensionality and is not claimed.

r10 and r16–r18 are remarks and a list of subjects: nothing to prove (L44).
