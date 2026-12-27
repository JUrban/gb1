# Finite reasoning and the readers' staged models (R142–R145)

**Verdict: sound with a supplement.** The page refuses certain inferences and gives a reason in words. The reason becomes a proof when one principle is added:

> **F.** Every form of inference that is finitely admitted preserves truth in staged models (at a stage and all later ones).

The staged models are indeed not in the lecture. But the readers need less than "finite reasoning *is* what the models represent": only F, one half of it. The lecture supports that half and nowhere states it. The other half is needed for none of the four lines, and pages 63 and 65 speak against it.

One part, the page's sentence on double negation, is true only for plain denial, not for the opposites the page has just stipulated.

## 1. The claim

For numbers, on the finite standpoint:

* (a) from ¬(x)P(x) one cannot (yet) infer (Ex)¬P(x) (p63 r28, p64 r01; again p70 r15–r16);
* (b) if (Ex)¬P is stipulated as the opposite of (x)P, and (x)¬P as that of (Ex)P, the pairs may not be taken as contradictories, and neither alternative can be inferred (p64 r09–r12, p65 r05–r14);
* (c) "that means" double negation no longer holds (p65 r15).

"Finite" has two possible senses:

1. **the same as intuitionistic**. Page 61 describes intuitionism as admitting only what can be carried out finitely. Page 65 r16 says Brouwer described this same state of affairs, though misleadingly.
2. **narrower**. Denying a general judgement is "no precise mathematical assertion" (p63 r25–r28), and denying an existential one has no precise finite content (p65 r03–r04). Intuitionistic logic, and with it the staged models, denies such judgements freely.

Page 3 says the finite standpoint comes in different forms. Page 56 defines it only as not using the actual infinite. Sense 2 seems closer to pages 63–65; nothing decides. F holds in both senses.

## 2. The page's own argument (S1–S10)

The numbers are no finished totality, so "all" is no conjunction and "there is" no disjunction. A general judgement speaks of any presented numeral. Its denial says only that a theorem cannot be set up. An existential judgement alludes to something known and definite. The denial supplies no such thing, so no counterexample can yet be concluded. One may define opposites, but a definition does not make them contradictories, so it gives no ground for excluded middle.

I find no wrong step in (a) or (b). But this is an argument from sense, not a proof of non-inferability, because it does not say which inferences there are. "One may not presuppose" (S6, S7) is weaker than "one cannot infer" (S8). The page states both and gives no further reason for the second. Page 109 r05–r10 likewise says that such an alternative has no sense finitely (read without a photograph).

## 3. The proof with F (S8, S9, S12–S16)

**F for the usual rules.** A staged model has stages, a stock of things that may grow, and facts that persist. "All" and the arrow speak of all later stages; "there is" and "or" of the present one; a denial says "at no later stage". By induction over formulas, what holds persists. By induction over derivations, chain inference, the rules for the connectives, and the quantifier rules of page 76 preserve truth. So does excluded middle for findings, if P is settled for each thing once it is present.

**(a)** First stage: one thing, with P. Second: another, without P. At the first stage (x)P is denied, but no counterexample is present (K01). By F the step is not a finite form.

**(b), S8.** The stipulations only abbreviate; they add no premise. In the model of (a), at the first stage, neither (Ex)¬P nor (x)P holds. In its mirror image (first a thing without P, later another with P) neither (x)¬P nor (Ex)P holds (K11). So by F neither alternative, as a form for arbitrary P, is finitely inferable. For a particular P it may be.

Exclusion needs no model: a presented a with ¬P(a) refutes the judgement about any presented numeral.

**(c), S9.** Take the mirror model and let "not A" be plain denial: A is excluded. At the first stage (Ex)P is not true, but its denial is excluded: a thing with P comes later. So ¬¬(Ex)P holds and (Ex)P does not (K12). By F the law "from ¬¬A infer A" is not a finite form.

This is a formula the writer first put at p65 r14 and struck. The struck note r19–r20 gives his link: if the law of contradiction is presupposed, excluded middle and double negation are equivalent. As general laws of plain denial they are (K14). The restriction to plain denial is mine, not the page's. The stipulated opposite of the stipulated opposite of (x)P is (x)¬¬P, and that of (Ex)P is (Ex)¬¬P; if P is settled, these are (x)P and (Ex)P again (K13). For them r15 is false.

**For numerals.** The two-stage model refutes only the *form*; its things are not numbers. If the domain does not grow and P is settled, the step is never refused (K02). "Numerals presented so far" (stage n has 1, …, n) is near the wording of pages 56 and 63. It keeps induction and refuses the step, but also "every number has a successor" (K07): too strict.

A correct model is this. The first stage is the numerals, with P true of all. The second is a model M of classical number theory, with induction also for P, in which P is true of every numeral but not of everything. M exists by compactness: finitely many conditions are met by the ordinary numbers with P = "not k", k large. Induction holds at the first stage: if A(1) and A(n)→A(n+1) hold there, A holds of each numeral there, and of everything in M. The recursion equations hold at both stages. (x)P is denied at the first stage, and no counterexample is there.

## 4. What the lecture does not name

* **F.** Supported by pages 61 and 65, stated nowhere.
* **Staged models.** Much later (Beth, Kripke; from memory).
* **Compactness**, only for the numerals (Gödel 1930; from memory).

**A route without models or F for the alternative.** A method that knows P only through single findings, and answers "all" when P is always true, has asked finitely many numbers. Change P at a later number: the answer stays and is false (K08).

**That route does not give (a), S18.** Let P be settled. If one grants (i) that the denial of (x)P makes a search for the exception end, and (ii) that a search which ends is already a "there is", then one has granted the step. So whoever refuses the step refuses (i) or (ii) (K15). Refusing (i) is refusing Markov's principle (from memory) and need involve no demand for a bound; in the model of (a) it fails. The page's "there is", which must allude to something *known* (p64 r15–r16), tells against (ii). If the denial means only "not established", as page 63 says, the refusal is plainer still (K03).

## 5. The four lines

| line | what it owes to F |
|---|---|
| R142 | Refusal needs F, or the page's sense of "there is". If the stipulated opposite is put in, the step becomes F→F (K05); it concerns the unstipulated denial. |
| R143 | Exclusion: direct, no models. "Neither need hold": F, or K08. |
| R144 | For the stipulated opposites double negation is trivial if P is settled (K13), without any models. For plain denial the law is refused by F, at "there is" (K12). It is the same step as (a): the derivation on pages 78–79 is harmless up to ¬¬(Ea)¬Aa, and only dropping the two bars is transfinite (K10). |
| R145 | "Not inferable" is on the page (r10–r14). "No instance can be refuted" is **not**; it is the ledger reader's gloss on "misleading". For these alternatives it is provable directly, the first only if P is settled: if (Ex)¬P is excluded, no presented a has ¬P, so every one has P, and (x)P holds. |

No status changes. The notes should say "needs only F" instead of "stand-in for the finite standpoint", and R145 should mark its second half as the reader's.

## 6. Rounds between argument and ink

1. *Is the step rejected outright, or only not available?* p63 r28.7: foot, tall loop and a slanting stroke through it: "noch nicht". The proof does not depend on it.
2. *Does p65 r15 really say double negation?* Yes: the d-p outline of the struck r20, not the word of r17. The conflict in R144 is the writer's.
3. *Do the refusals stand?* Bare stroke in p64 r11, p65 r10 and r13, p70 r16. All kept.
4. *Which double negation did the writer mean?* The struck formulas in p65 r11 and r14 have two bars over the quantifier; whether plain or stipulated, the rows do not say.

## 7. Open

* Whether r15 was meant of plain denial, or was left over from the struck formulas.
* Whether Bernays in 1927 took finite and intuitionistic reasoning to coincide. Page 61 suggests it, pages 63 and 65 pull the other way (read without a photograph).
* F for every possible finite inference: unprovable while "finite" has no closed definition. So it is unproved that no finite reasoning whatever gives these steps.
* The checks cover at most 3 stages and 3 things (K07: 5 stages); the general statements rest on hand proofs.
