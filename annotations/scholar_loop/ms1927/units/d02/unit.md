# Commentary on pages 4-6

T = the text says it. R = my reconstruction.

## 1. The plan (p. 4)

T: The lecture is to lead to collaboration on open problems. Part I (four points, r08-r14): axiomatic foundation; its replacement by an intuitive one, with the finite standpoint; Russell's logical theory; Hilbert's approach. Part II (r17-r19): the construction and the proofs of consistency, with as much of the logical calculus as is needed. Six stages (right column): elementary stage; induction and recursion; quantifiers and "the one which"; higher variables; new basic variables and the second number class; principle of choice. A second column lists theories: calculating, finite number theory, usual number theory, analysis, Cantor's and Zermelo's set theory.

R: The two columns are probably meant to correspond, theory against means of proof; the two words between them that could say so are not read (r23.9-10).

Ink shows how the plan grew: "des einleitenden Teils" is a later pencil insertion (r07), and "1. der Aussagenkalkül" was struck as first item of part II (r16).

Used later: point 1 = pp. 5-19, point 2 = section 2 from p. 20 and section 3 from p. 56; p. 76 repeats stages 3 and 6 as "three stages: all / there is; the one which; choice".

## 2. The axioms (p. 5)

T, in modern notation, one sort (numbers), one basic relation "m follows n":

    1)  for every n exactly one m follows n          (name: n')     r16
    2)  exactly one number follows no number         (name: 1)      r17
    3)  n != k  ->  n' != k'                                        r18
    4)  P(1) and, for all n, P(n) -> P(n')  give P(x) for all x     r19-r20
    4') the same for sets of numbers                                r21-r22

T: 1) and 2) each contain an existence and a uniqueness claim (r23-r24). If the relation is replaced by a basic operation, uniqueness in 1) is self-evident (box r10-r15).

**Claim A (T, r25-r28).** If 1 is introduced as an individual with only "1 follows no number", then 4) proves that 1 is the only such number.

Proof (R; the text names only axiom 4):
1. Let P(x): x = 1, or x follows some number.
2. P(1) by the first alternative.
3. P(n') for every n, as n' follows n; so in particular P(n) -> P(n').
4. By 4), P(x) for all x. A number following none is therefore 1.

## 3. Independence of the axioms (p. 6, r00-r11)

T gives the examples; the checks are R.

| axiom dropped | example in the text | what holds |
|---|---|---|
| 1) | "evident" (r00) | R: a finite series 1, ..., k, whose last member has no follower, satisfies 2)-4) with 4) stated for the followers that exist |
| 2) | one number following itself; or the cycle 1 2 (r02) | 1), 3), 4) hold; every number follows one |
| 3) | 1 -> 2 -> 2; or 1 -> 2 -> 3 -> 2 (r03-r04) | 1), 2), 4) hold; two numbers share a follower |
| 4) | ... -2', -1', 0', 1', 2' ..., 1, 2, 3 ... (r11) | 1), 2), 3) hold; "is unprimed" is a counterexample to 4) |

In the last example the primes distinguish a second copy of the integers; they are not the successor sign. Because the second part has no first element, 1 remains the only number without predecessor, so even the uniqueness half of 2) survives. That is why a copy of the integers is chosen and not a second copy of 1, 2, 3 ... (R).

T: the word "independence" is not used; the text says "meaning of the axioms".

## 4. Recursive definition (p. 6, r12-r20)

**Claim B (T, r12-r13).** From 3) and 4) follows the possibility of recursive definition. Example: a+1 = a', a+n' = (a+n)' (r14).

Proof as given (T unless marked):
1. Fix a (r15).
2. a+1 is defined (r16).
3. Suppose a+m is defined; let k = m' (r17).
4. By 3), k determines m: if n' = k, then n = m (r18).
5. So the clause a+n' = (a+n)' assigns to a+k exactly the one value (a+m)' (r18-r20).
6. By 4), a+n is defined for every n (R: the conclusion is left unsaid).

Three comments (R):
* Step 5 also needs k != 1, otherwise the clause for a+1 would compete. This is axiom 2), which the text does not mention.
* "a+m is defined" is used as a predicate for induction although the function is being built at the same time. A full proof first shows that for every m there is exactly one function on the numbers up to m satisfying the clauses (Dedekind's way, 1888), or uses sets of pairs. Bernays comes back to it: on pp. 81-83 the solvability of the recursion equations is called a proposition still to be proved formally, and "contentual" number theory is said to have shown only that a value is found for each given numeral.
* For addition and multiplication themselves 3) is not indispensable: they can be introduced with 1) and 4) alone, by proving the existence of the function n -> a+n by induction on a (published in this form later, in Landau 1930). The text uses 3) for recursion in general and takes a+b only as an example, so there is no error.

**Claim C (T, r20, in brackets).** Conversely, if every recursion defines a unique function, 3) follows. No proof in the text.

Proof (R):
1. Define f(1) = 1, f(n') = n.
2. If m' = k', then m = f(m') = f(k') = k.

This f is, up to the first value, the function delta of pp. 81-83. There the text says (T, p. 83) that once the recursion schema is admitted the axiom delta(a') = a becomes superfluous, because delta0 = 0, delta(a') = a is itself a recursion. That is the same argument as Claim C and supports the reconstruction.

## 5. Product and laws (r21-r23)

T: a.1 = a, a.n' = a.n + a. Further inductions yield the associative, commutative and distributive laws; the inductions are listed on p. 7 with their variables. Equality is introduced as a sign for communication, "the same number is given on both sides" (p. 7): a contentual, not a formal, equality.

## 6. Source

Peano's and Dedekind's axioms in a wording of Bernays' own. Dedekind is cited on p. 33. He departs from Dedekind by taking induction as an axiom instead of deriving it from the chain concept, and by discussing each axiom through a model in which only it fails. I recognise no single text that is being followed.

## 7. Slips of the writer
* p. 6 r06: "die" left standing before the struck phrase.
* p. 6 r19: "soll" missing after "gleichbedeutend sein".

## 8. Changes and open places
* p. 5 r13: "ist" at the page edge, read by nobody: added (82).
* p. 6 r23: the dot after "Rechengesetze" is "ab": added (75). A pure full stop would look the same.
* p. 5 r07.12: not "es" as a sentence; "deshalb" likely (45). A second, certain "deshalb" of this writer would settle it.
* p. 4 r23.9-10: heading between the two lists not read. A second occurrence of the outline, or a view of the paper under the blot, would settle it.
* p. 4 r09.7 "intuitive": kept (68), rests partly on the same reading on p. 20.
* Row order p. 4: r17 follows r18; r23.1-3 belongs to item 2 of the right column; r23.9-10 stands alone in the centre; "i." of r07 is the label of the brace over r08-r14.
