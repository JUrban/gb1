# Finite reasoning and the readers' staged models (R142–R145)

**Verdict: sound with a supplement.** The page refuses certain inferences and gives a reason in words. The reason becomes a proof when one principle is added:

> **F.** Every form of inference that is finitely admitted preserves truth in staged models (at a stage and all later ones).

The results reader is right that the staged models are not in the lecture. But the readers need less than "finite reasoning *is* what the models represent". They need only F, one half of it. The lecture supports that half and nowhere states it. The other half is needed for none of the four lines, and pages 63 and 65 speak against it.

## 1. The claim

For numbers, on the finite standpoint:

* (a) from ¬(x)P(x) one cannot (yet) infer (Ex)¬P(x) (p63 r28, p64 r01; again p70 r15–r16);
* (b) if (Ex)¬P is stipulated as the opposite of (x)P, and (x)¬P as that of (Ex)P, the pairs may not be taken as contradictories, and neither alternative can be inferred (p64 r09–r12, p65 r05–r14);
* (c) "that means" double negation no longer holds (p65 r15).

"Finite" has two possible senses:

1. **the same as intuitionistic**. Page 61 describes intuitionism as admitting only what can be carried out finitely. Page 65 r16 says Brouwer described this same state of affairs, though misleadingly.
2. **narrower**. Denying a general judgement is "no precise mathematical assertion" (p63 r25–r28), and denying an existential one has no precise finite content (p65 r03–r04). Intuitionistic logic, and with it the staged models, denies such judgements freely.

Page 3 says the finite standpoint is put forward in different forms, some granting more and some less. Page 56 defines it only as not using the actual infinite. I find sense 2 closer to pages 63–65, but nothing decides. F holds in both senses.

## 2. The page's own argument (S1–S10)

The numbers are no finished totality, so "all" is no conjunction and "there is" no disjunction. A general judgement speaks of any presented numeral. Its denial says only that a theorem cannot be set up. An existential judgement alludes to something known and definite. The denial supplies no such thing, so no counterexample can yet be concluded. One may define opposites, but a definition does not make them contradictories, so excluded middle does not follow.

This is an argument from sense, and I find no wrong step in (a) or (b). It is not a proof of non-inferability, because it does not say which inferences there are. The lecture has no list of finite inferences at this point.

## 3. The proof with F (S12–S16)

**F for the usual rules.** A staged model has stages, a stock of things that may grow, and facts that persist. "All" and the arrow speak of all later stages; "there is" and "or" of the present one; a denial says "at no later stage". By induction over formulas, what holds persists. By induction over derivations, chain inference, the rules for the connectives, and the quantifier rules of page 76 preserve truth. So does excluded middle for findings, if P is settled for each thing once it is present.

**(a)** First stage: one thing, with P. Second: another, without P. At the first stage (x)P is denied, but no counterexample is present (K01). By F the step is not a finite form.

**(b)** The same model refuses (Ex)¬P ∨ (x)P; its mirror image refuses the other (K04). That the two exclude each other needs no model: a presented a with ¬P(a) refutes the judgement about any presented numeral.

**For numerals.** The two-stage model refutes only the *form*; its things are not numbers. If the domain does not grow and P is settled, the step is never refused (K02). "Numerals presented so far" (stage n has 1, …, n) is near the wording of pages 56 and 63. It keeps induction and refuses the step, but it also refuses "every number has a successor" (K07), so it is too strict.

A correct model is this. The first stage is the numerals, with P true of all. The second is a model M of classical number theory, with induction also for P, in which P is true of every numeral but not of everything. M exists by compactness: finitely many of the conditions are met by the ordinary numbers with P = "not k", k large. Induction holds at the first stage: if A(1) and A(n)→A(n+1) hold there, A holds of each numeral there, and of everything in M. The recursion equations hold at both stages. (x)P is denied at the first stage, and no counterexample is there.

## 4. What the lecture does not name

* **F.** Supported by pages 61 and 65, stated nowhere.
* **Staged models.** Much later (Beth, Kripke; from memory). Intuitionistic logic was formalised about 1930 (from memory).
* **Compactness**, only for the numerals (Gödel 1930; from memory).

**A route without models or F for the alternative.** A method that knows P only through single findings, and answers "all" when P is always true, has asked finitely many numbers. Change P at a later number: the answer stays and is false (K08). This was within reach in 1927.

**That route does not give (a).** If P is settled and ¬(x)P is granted, a search ends at a counterexample; only no bound comes with the denial (K09). Whoever accepts such a search as "there is" accepts the step (Markov's principle, from memory). The page does not: there must be something *known* (p64 r15–r16). So R142 depends on the sense of "there is" more than R143 does. If the denial means only "not established", as page 63 says, the refusal is plainer still (K03).

## 5. The four lines

| line | what it owes to F |
|---|---|
| R142 | Refusal needs F, or the page's sense of "there is". If the stipulated opposite is put in, the step becomes F→F (K05); it concerns the unstipulated denial. |
| R143 | Exclusion: direct, no models. "Neither need hold": F, or K08. |
| R144 | For the stipulated opposites double negation is trivial if P is settled (K05), without any models. For the plain denial of "there is" it is refused (K05). It is the same step as (a): the derivation on pages 78–79 is harmless up to ¬¬(Ea)¬Aa, and only dropping the two bars is transfinite (K10). |
| R145 | "Not inferable" is on the page (r10–r14). "No instance can be refuted" is **not**; it is the ledger reader's gloss on "misleading". For these alternatives it is provable directly: if (Ex)¬P is excluded, every presented a has P, so (x)P holds. |

No status changes. The notes should say "needs only F" instead of "stand-in for the finite standpoint", and R145 should mark its second half as the reader's.

## 6. Rounds between argument and ink

1. *Asked:* is the step rejected outright, or only not available? *Ink, p63 r28.7:* a small wave at the foot, a tall round loop, a slanting stroke through it. The plain "nicht" in r27 is a bare stroke; the gallery's "noch" has the foot and the loop. *Result:* "noch nicht", as the first reader had it. The refusal says that no example is known now; it does not claim the contrary. The proof does not depend on it.
2. *Asked:* does r15 of page 65 really say double negation? *Ink:* the d-p outline of the struck r20, not the word of r17. *Result:* kept; the tension in R144 is the writer's.
3. *Asked:* do the refusals and their premise stand? *Ink:* bare stroke in p64 r11 and p70 r16; "anspielung" underlined in p64 r16; "keine" in p63 r27; "Br." in Latin letters. *Result:* all kept.

The hole that remains, no account of which inferences are finite, is not a misreading. I think it is deliberate: these pages explain a standpoint.

## 7. Open

* Whether Bernays in 1927 took finite and intuitionistic reasoning to coincide. Page 61 suggests it, pages 63 and 65 pull the other way. I had page 61 only as running text, without a photograph.
* F for every possible finite inference cannot be proved while "finite" has no closed definition.
* The checks cover at most 3 stages and 3 things (K07: 5 stages); the general statements rest on the hand proofs.
