# Referee report, item 20 (R196, R198, R199)

**Verdict: stands.** No step fails to follow. Two remarks on wording, neither a gap.

## The statement

- **R199.** The schema in `answer.md` is that of page 82 r22-r25: same equations, same arguments, parameters included. "A value for a given numeral, found uniquely" is page 83 r00-r02. The page only announces existence as a formula (r03-r06), and the answer says it does not prove it. So the statement is the page's.
- **R196.** Three axioms; "nothing to prove" is right.
- **R198.** A list of axioms and a premise; "nothing to prove" is right.

I compared the formulas with the photographs of pages 82 and 83. I did not look at the photograph of page 115 and used its text as given.

## The steps

**1, uniqueness.** The step names only the equality axiom, not a = a, which page 82 does not mention. I tested whether that hides a premise. It does not: from s = t the equality axiom gives t = t (put w = t for Aw), then s = s (put not w = w), then t = s. Every term used stands in one of the recursion equations, so the base and the step follow from those equations and the equality axiom alone (J04, J07). Parameters are carried unchanged; I ran one and two (J05), so the "argument, not run" for several parameters is sound.

**2, numerals.** The induction on the numeral is correct, and each transfer is one instance of the equality axiom (J09). *Remark:* what is derived is y(k) = t_k with t_k a term without y. That is not yet a numeral, and the page (contentual number theory) means a number. If a is a number and b gives numbers for numbers, t_k evaluates to a number, by the same induction (J08). Step 3 also gives this directly: exactly one sequence of numbers up to k. So nothing is missing from the proof as a whole.

**3, existence in the numbers.** Correct. *Remark:* it uses that 0 follows no number and that different numbers have different successors. Induction and equality alone do not give existence: on the cycle 0→1→1, with b(u,n) = 1-u and a = 0, there is no solution (J03). The answer covers this by "in the intended numbers", without naming the two properties.

**4, δ as part of a recursion.** Correct; an instance of the schema.

**R196 extra.** Correct. Base by 0 = 0, step by the δ-axiom, with symmetry of equality.

**R198 extra.** The four-element countermodel is a model; I checked its clauses by reading, and my own search found further ones (J12). Under page 115 the derivation with the predicate "not Zw" is valid (J14). Adding Za → Zδ(a) also works: the two transfers at δ(a') and δ(b') then have their premises.

## The first reader's programs

11 of 11 pass. I read them.

- K01, K02, K06, K07, K09, K10 check real derivations line by line: axiom instances are compared literally, and propositional steps by full truth table.
- K03 is a sample (0..30), and the answer says so.
- K05 is complete for the sizes named.
- K08 tests every clause of page 82 r16-r21 with all 16 predicates.
- K11 shows only that one particular set of lines is insufficient. It is labelled as a control.

None tests less than is claimed for it.

## My own programs

14 checks, no code shared with the first reader; 14 of 14 pass.

- J01, J02: for all a and b, in all 33 structures of size 1 to 4 with induction, no two solutions; without induction two exist.
- J04 to J07: base and step from written-out instances, with a control.
- J03, J08 to J10: the cycle, 8200 evaluations, all tables of two small sizes.
- J11: the R196 remark in 10 structures.
- J12 to J14: 384 models of page 82 with three numbers and one non-number lose injectivity (finitely many numbers force this, so the count shows only that countermodels exist); page 115 derived.

The finite searches are evidence. My verdict rests on having followed the written inductions.
