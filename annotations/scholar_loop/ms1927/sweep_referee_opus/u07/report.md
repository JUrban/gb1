# Referee's report, item 7 (R067, R070, R071)

**Verdict: stands.** Two side remarks in the answer are worded too strongly; neither is used in the proof.

## The statement

**R067.** Page 30, r12-r24 (cancelled sheet): if A(x,y) has "the two important properties", the predicates A(x,u) are the kinds of a characteristic; the examples are parallel lines with direction, and, after Frege, cardinal number. The page does not name the two properties. The answer says so and proves reflexivity, symmetry and transitivity. That covers both readings in X11, symmetry with transitivity and the pair of page 29. By J11 the page-29 pair and the three properties are the same thing. The passage from the properties to the kinds is R066, cited and not proved again. The definition of equinumerosity used is that of page 35.

Two additions are declared: the parallel axiom, and that a line counts as parallel to itself. The second is a convention without which the example is false. I count the statement as the page's.

**R070, R071.** Rows r19-r21 and r22-r24 of page 33 read "a set is called infinite if" and "a totality is called a chain if". Both are definitions, and "nothing to prove" is right.

## The steps

*Parallels.* Steps 1 and 2 are immediate from premise (i). In step 3 the split is complete: if neither equality holds, (i) gives "no common point" for both pairs. A common point P of l and n is on l, hence not on m, so premise (ii) applies to P and m and gives l = n. Only "at most one" is used, as stated.

*Equinumerosity.* The four clauses are preserved by converse and composite, each by the clauses cited. T is defined with y in G, so the uniqueness clauses apply to b and d. F, G and H may overlap or be empty.

*Aside to R070.* The exchange also works when c = n+1, where nothing is exchanged.

**Two remarks that go too far.**

1. "It is the smallest addition under which the example is true" cites only one pair of parallels a, b. For all lines one also needs that every line has a parallel. A system in which one line has none does not force it (J05). In the plane every line has a parallel, so the remark is true there (J04, for planes over 2, 3, 5).
2. "The only assumption beyond the definition is that the converse and the composite relation exist": step 1 also needs the identity on F as a relation. Step 1 gives it by a formula, so nothing is missing.

## The first reader's programs

All 15 checks pass. K01-K03 and K08-K14 are full truth tables showing that named ground instances entail the ground conclusion. I read the instances. Each is an instance of a stated premise, of a definition, or of equals for equals, with a witness only where an existence claim supplies one.

K04 shows only that this list of instances does not suffice without the axiom. The answer claims no more, and K07 supplies the counterexample. K05 and K15 are called instances and samples in the answer. I found no check that tests less than claimed.

## My own checks

Twelve, all passing, without the first reader's code:

* J01, J02: all systems of up to 5 lines on 1-3 points and up to 4 lines on 4 points. With the axiom (3225 systems) parallelism is always symmetric and transitive; among the others it fails in 3050.
* J03-J06: finite planes, the "smallest addition" remark, a sample of 144 rational lines.
* J07-J10: pairings within 3 things. J09 takes all composites where there are at most 400 for a triple of sets, otherwise a random sample. J10 goes through all relations on up to 2 things, clause by clause.
* J11, J12: the page-29 pair against the three properties; the exchange step.

No counterexample was found.

## Limits

I looked at the overview photographs of pages 30 and 33 but did not re-read the shorthand; the wording rests on the text as read. In `whole.md` page 29 is mostly unread, so its pair of properties is taken from X11.
