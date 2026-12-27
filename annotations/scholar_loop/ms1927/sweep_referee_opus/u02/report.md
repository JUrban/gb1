# Referee's report on R017 (unit d03, page 8, r11-r12)

**Verdict: stands.** One remark should go into the record: the lecture has its own definition of well-ordering on page 100, and there 4) is not the defining clause. The missing argument is short and is given below.

## The statement

It is the page's. Rows r03, r04, r07 give 1), 2), 4); r08-r10 restrict 4) to non-empty sets; r11-r12 assign 1), 2) to every ordered set and 4) to every well-ordered set. I looked at the photographs of r11 and r12: the numerals 1), 2), 3), 4) stand there in this order. The claim about 3), in the same bracket, is false; it is R016, and the answer rightly leaves it out.

Page 8 defines neither notion, as the answer says. It supplies the usual definitions and says so.

## The steps

* **Main definition.** 1) and 2) are clauses of it. Follows.
* **Asymmetry form.** Put b=a. Follows. 2) is assumed.
* **"Exactly one of" form.** Follows. That 2) must be assumed separately is right: a three-cycle satisfies this form and violates 2) (J05).
* **Reflexive form.** With c=a, b≤c becomes b≤a; antisymmetry gives a=b, against a<b. Follows. "Antisymmetry is needed" is true: two elements, each ≤ the other (J04).
* **4).** Follows from the definition the answer states.
* **Two wordings of "first".** They agree. This needs comparability in one direction, irreflexivity and transitivity in the other, all contained in "ordered set". Without comparability they differ (J07).
* **Three elements suffice.** Correct: premises and conclusion are universal, and the strict part is defined without quantifiers, so cutting down keeps everything. K04 needs no such argument, since it only exhibits a counterexample. K05's reduction to one pair (m, x) is correct.
* **"Earlier tests covered only small finite orders."** True of the program, though line L46 also announces an infinite order.

## The remark on 4)

Page 100 (`whole.md`) explains well-ordering of a set of numbers differently: to every segment that does not exhaust the set there is an element a such that the elements outside the segment are exactly a and those after a. The answer does not mention this. Its sentence "4) is the defining clause" is right for its own definition, not for that one. I do not count this as a gap, because the answer names its definition and page 8 has none. The claim holds under the page 100 definition too:

Let S be non-empty, and let h be the set of all x with x<s for every s in S.

1. h is a segment, by 2).
2. No s of S lies in h, by 1). So h does not exhaust the set.
3. Let a be the element belonging to h. Every s in S lies outside h, so s=a or a<s.
4. a itself is outside h, so for some s in S not a<s. By step 3, s=a.
5. So a is in S and below every other element of S.

J08 and J09 test this on small domains; the argument is general.

## The first reader's programs

All six print PASS. K01-K05 test what is said, over all relations on 1 to 3 elements. Two weak spots:

* **K06 cannot fail**: it asks whether an empty list contains something. I count this one as testing less than claimed.
* The second half of K01 derives transitivity from transitivity. The answer says openly that 2) is assumed there, so I do not count it.

## My own programs

`checks/run_all.py`, ten checks, all PASS, written without the first reader's code:

* J01-J03: on 1 to 4 elements, the four definitions of "ordered set" single out the same relations.
* J04, J05, J07: counterexamples and controls.
* J06: the two wordings of "first", for every set S in every order on 1 to 4 elements.
* J08, J09: the page 100 definition against 4), over all irreflexive transitive relations on 1 to 4 elements, and the segment argument above.
* J10: cutting an order down leaves an order.

These are finite samples as far as well-ordered sets go; 4) for infinite sets rests on the definition or on the argument above.
