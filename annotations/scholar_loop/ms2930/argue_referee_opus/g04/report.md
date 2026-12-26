# Referee report, g04: group III (pp. 109-110) and the consistency of I-IV

**Verdict: stands, with a gap.** All 23 listed steps hold. One conclusion in `answer.md` that has no line in `steps.tsv` does not follow and is false.

## The statement

It is the page's. I compared the nine demands, with their restrictions, with the text and the photographs; they agree. Group III is a list of axioms, and pages 109-110 neither state nor argue consistency. The reader says so and marks the rest as supplied. "Stated without proof" is the right word.

## The gap: end of 3.4

> "So it is infinity, power set and replacement *together* that ask for the strong assumption, not group III."

The reader shows that dropping infinity, IV 2) or the power set gives a weaker system. He never tries dropping III. By the same test III is just as indispensable. Take the sets of rank below omega+omega, pairs as on p. 111, and the empty class as the only class. Then I and II hold, IV 1) holds because 0 is a set, and IV 2) holds likewise. So I, II, IV without III have a model in ordinary set theory, with no inaccessible number. Group IV speaks only about classes that exist, and III supplies them. The reader's own converse (S23) uses the class theorem, hence III.

What 3.2 proves is that III is harmless *added to I and II*. Mended sentence: "each of infinity, power set, IV 2) and group III is needed for the strength; III adds none to I and II alone." Nothing else depends on it. J06 shows the mechanism.

## Other findings

* **3.1, purpose of III.** The reader says "the page does not say so" and lists as open whether the audience was told. Page 108 r07-r08, heading this very codification, reads "Reduktion auf der ersten Stufe. Kodifikation des Axiomensystems der Mengenlehre", directly after replacement with a formula variable. That is very nearly the purpose he supplies; the open point is largely answered.
* **S13 (class theorem).** I went through the induction and it holds. Constants are treated only in "x eps a"; "a eps x", "x = a" and constants in Phi are missing. They follow by bounding a variable and cutting with {a} (J02).
* **S16.** True, but the argument is not written out. If R is included in a set, IV 1) gives a set r with the members of R; r is a thing, so r eps r if and only if not r eps r.
* **S18.** Correct, and rightly conditional: disjoint sorts are only in the words of p108 r11. The same argument with {0} x ({x} x {y}) covers every pair of A-things (J08).
* **S19-S22.** Each model does what is said (by hand).
* **S23.** Correct. Its last clause needs "if consistent"; `answer.md` has it, `steps.tsv` does not.
* **Ink.** On p111 r14 there is an A before "Ding b" and none before "Dinge": confirmed.

**Principles.** Those named are needed for the proofs given. I found none used silently in the 23 steps. The inaccessible number is dispensable (S22), as the reader says.

## The first reader's programs

All 8 pass. K01-K05 test what is said. Three test less:

* **K06**: the assertions for IV 1) and IV 2) cannot fail. They compare a coded set with itself, or a subset with its superset.
* **K07**: `answer.md` cites it for "all of III", but 9) is not in it. The claim is true (J05).
* **K08**: it is cited for S7 and S10, but never forms a converse and never uses the second half of 8). K01 and K02 do use both.

S4 cites K01 for the union, which K01 never forms.

## My own programs

`checks/run_all.py`, 10 checks, all pass, under a second, own code:

* J01, J02: the class theorem for an arbitrary relation on three things in place of epsilon.
* J03, J04: the pair relation; second halves of 7) and 8).
* J05-J09: as cited above; J07 the pair of p. 111, J09 Russell's class.
* J10: what K08 and K01 leave out.

The historical dates were not checked.
