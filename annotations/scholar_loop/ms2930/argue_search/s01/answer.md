# Löwenheim's theorem, pages 98 r08 - 100 r08

## 1. The claim

The page never writes the theorem out. Two senses:

* **A (argued, on an example).** If (x)(y)(z)(Eu)(Ev)𝔄(x,y,z,u,v), 𝔄 without quantifiers, is satisfiable but in no finite domain (98 r09-r13), it is satisfiable in the domain of the numbers 1, 2, 3, … (100 r07-r08).
* **B (announced: 97 r04, 98 r08).** Every satisfiable first-order formula is satisfiable in a finite domain or in that of the numbers. It is to follow from A by Skolem's lemma, dual form (96-97).

R228 is A together with the trivial finite case.

## 2. The page's argument

Take satisfying functions in an infinite domain; call one individual 1. Correlate with every triple of things a pair u,v making 𝔄 true ("bestimmte Auswahl", underlined). Order the number triples by greatest number, then by the first difference. The pair of 1 1 1 is not (1,1), else the formula would be satisfiable for one thing. A new thing gets the smallest unused number. Go through 1 1 2 to 3 3 3: a 4 is needed, "else the formula would be satisfiable for three". With 4 to k used, go through 1 1 4 to k k k: a further number is needed, "else k-zählig identisch". So every number comes to name a thing. Carry the functions over to the numbers: "then we see" that they satisfy the formula.

## 3. The complete proof

**Closure (S11).** Let C be a set of things containing the pair of each of its triples. The value of 𝔄, having no quantifiers, depends only on the values of the functions for the things put in. So the functions restricted to C satisfy the formula in C. This is the reason behind 99 r05-r07, r16-r17 and r21.

**Every number is used (S15).** Induction: after each stage exactly 1, …, k name k different things. The next stage names the pairs of all triples from 1, …, k. If it used no new number, these k things would be closed, and the formula satisfiable for k things, against the assumption. Hence the numbers used grow beyond every bound, and each triple of numbers has its pair named at some stage.

**The numbers are a model (S18).** Given k,l,m, let p,q be the numbers of the pair of the things they name. By definition of Φ₁,Ψ₁,Χ₁, 𝔄 has for k,l,m,p,q its value for the things: true. ∎

**General (S19, S1, S2).** For m all-signs and n being-signs read m-tuples and n-tuples. For Skolem's step a direct reason is: (x)(Eu)(v)𝔅 is satisfied in D iff, with a new letter A, (x)(u)(v)(Ew)[A(x,w) & (A(x,u) → 𝔅(x,u,v))] is. From left to right let A(x,u) be (v)𝔅(x,u,v); the converse is immediate. The domain stays the same and nothing is chosen. Repetition gives the normal form, hence B.

Different numbers name different things, so the proof also holds with identity. Without identity the finite case need not be set apart (S20).

## 4. What it needs that the page does not name

1. **Choice.** The page performs and underlines the act but states no principle. Dependent choice suffices: each stage treats finitely many triples and depends on the last. For this *route*, a countable part of the given domain, it cannot be avoided. If R is a relation with (x)(Eu)R(x,u) and every such R has a non-empty, at most countable part closed in this sense, then enumerating that part and always taking the first successor gives a sequence for R; that is dependent choice. The axiom was available since 1904 (from memory). In the lecture it occurs, as far as I found, only at 110 r19, as an axiom about classes, with "Auswahl" itself a doubtful reading.
2. Induction over the stages: used freely in the lecture (86-87).
3. Excluded middle for an infinite totality: covered by the set-theoretical interpretation of 88-89.

**The bare conclusion needs no choice.** Name without testing for equality: every new triple gets two fresh numbers. A *table of stage n* assigns truth values to the letters for the numbers named by stage n so that 𝔄 is true for every triple treated, with its pair. Each stage has a table: map its numbers into D by finitely many selections (induction on n) and read off the values. Each stage has finitely many tables, and each restricts to one of the stage before. Order the tables of a stage lexicographically. Always take the first extension that itself extends to all later stages; one exists, since finitely many candidates cover infinitely many stages. The union satisfies the formula in the numbers. This is, from memory, Skolem's way of 1922; the page's is that of 1920. The page does not have it.

## 5. Rounds between argument and ink

1. *99 r21.* The step fails with "identisch": (x)(Eu)(H(x)&H(u)) is satisfiable, not identical, for k things (K03). "erfüllbar" would make it right. Ink: low start, small loop, tall crossed final stroke, nothing below the line; it is the word of 98 r07. "erfüllbar" in 99 r17 starts with a long stroke under the line. No correction. The reading stays and the slip is the lecturer's: "k-zählig identisch" is his standing phrase (82, 84, 90).
2. *98 r18.* Is a choice really named? Ink: two underlined outlines; the second begins like *Auswertung* in the gallery and closes in the thick point of *Zahl*. Unlike *zugeordnet* beside it. "Auswahl" stands, as probable, not certain. The V after "zugeordnet" returns before the marginal note, so "sodass 𝔄 … wahr" belongs to the correlation.
3. *98 r09.* The formula missing from the transcription is in the ink as proposed.
4. *99 r22, 100 r07.* Is a reason given for "every number" or "we see"? The rows hold only what is read. These are steps left to the audience.

## 6. Verdict

**Sound with a supplement**: the axiom of (dependent) choice. The rest supplied is routine, and the slip has its correction four rows above. R228 keeps its status. Sense B has no line of its own; it would be "proved on the page with a repair" only together with 96-97.

Checks: nine, all on finite instances (closure on random four-membered models, order up to 8, three stages of numbering, Skolem's step on 1-3 things). They support the steps and do not prove the theorem.

## What the search changed

* A principle of choice before 98: none found; only 110 r19. As expected.
* The theorem elsewhere: only 97 r04 and the literature (4 r13). No second proof found. As expected.
* A non-empty domain: found, 68 r02. New; it supports "one of the individuals".
* Satisfiability passing to larger domains: 94 r07-r09, as expected.
* "k-zählig identisch": 82 r06, 84 r05-r09, 90 r03. New; it explains the slip.

The view of `first.md` did not change; two steps gained a source. All these rows are readings I could not check against ink.

**Prediction.** 98 r18.6 is the same outline as the bracketed word at the end of 110 r19.

**Strongest objection.** The page openly makes the choice and underlines it. For a reader of 1930 that *is* the appeal to the axiom, so "sound as written" would be fair, the slip aside. I answer that the act is named, not the principle, and that nothing earlier in the lecture supplies it.

**Open.** Whether he told the audience that this was the axiom of choice, or that a proof without it exists.
