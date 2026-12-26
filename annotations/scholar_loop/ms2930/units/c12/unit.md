# Commentary on pp. 47-50: the valid syllogisms from two principal inferences

## What the pages do

The valid moods of the Aristotelian syllogistic are not listed and verified one by one. Bernays first shows that every
inference from two judgements with a middle term comes, by symmetry, from **two** principal inferences, and then finds
which moods arise from these two by permitted transformations. Result: 15 moods; 19 with Aristotle's existential import.
At the end barbara is derived a second time by Brentano's method.

## Definitions in force (pp. 44-46)

* A v B or A -> B as a judgement: for everything. +(X): there is an X. A bar negates a predicate.
* a: S -> P; e: S -> non-P; i: +(S & P); o: +(S & non-P).
* Rules: chain inference; contraposition; from X -> Y infer X & Z -> Y & Z; from X -> Y and +(X) infer +(Y); members of & may be exchanged.

## Theorem 1 (p. 47 r08 - p. 48 r09)

Of the 16 pairs {A v M, A v non-M, +(A & M), +(A & non-M)} x {the same with B} exactly six have a conclusion of the form A' v B' or +(A' & B').

1. 8 x 8 pairs reduce to 4 x 4, since A and non-A (B and non-B) have equal standing (p. 47 r15-r18). *Text.*
2. Both premisses with the same M: true as soon as everything is M (and A, B are not empty where a + requires it); so nothing follows for A and B. The same for non-M. 8 pairs (r19-r20). *Text, without the remark in brackets.*
3. Both premisses particular with opposite M: there are results, but not of the wanted form. 2 pairs (r22-r23). *Text, without proof.* Reconstruction: domain {1,2}, M = {1}; A = B = {1,2}, or A = {1}, B = {2}; add a thing outside A and B. These models refute all eight forms.
4. Six remain: (A v M, B v non-M), (A v M, +(B & non-M)), (A v non-M, +(B & M)), and these with A, B exchanged (p. 48 r01-r04). The last two differ by M / non-M (r05). *Text.*
5. So two essential pairs: M -> B, non-A -> M, and M -> A, +(B & M) (r06-r09). *Text.*

Check: I ran through all models up to the eight types of things; exactly these six pairs have a conclusion, and each has only one, A v B or +(A & B).

## The two principal inferences (p. 48 r10-r18)

* (T1) M -> P, S -> M | S -> P, with P for B, S for non-A. Chain inference.
* (T2) M -> P, +(S & M) | +(S & P), with P for A, S for B. Formalised: M -> P; S & M -> S & P; +(S & M); hence +(S & P). (The ink has "S & P." under the line; the + is forgotten.)

## Theorem 2: the 15 moods (p. 48 r17 - p. 50 r17)

Transformations (p. 48 r21-r23): M, P, S by their negations; S and P exchanged; members of a premiss exchanged.
Restriction (p. 48 r24, p. 49 r01-r03): premisses and conclusion must be a, e, i or o; so a letter in front is never negated.

| Fig. | mood | premisses, conclusion | derived by | rows |
|---|---|---|---|---|
| I | aaa barbara | M->P, S->M, S->P | T1 | 49 r04 |
| I | eae celarent | M->-P, S->M, S->-P | T1, P to -P | 49 r04-r06 |
| I | aii darii | M->P, +(S&M), +(S&P) | T2 | 49 r07 |
| I | eio ferio | M->-P, +(S&M), +(S&-P) | T2, P to -P | 49 r07-r08 |
| II | aee camestres | P->M, S->-M, S->-P | T1 with -M, -P; contraposition | 49 r10-r16 |
| II | aoo baroco | P->M, +(S&-M), +(S&-P) | T2 with -M, -P; contraposition | 49 r11-r18 |
| II | eae cesare | P->-M, S->M, S->-P | from camestres, M to -M | 49 r17-r19 |
| II | eio festino | P->-M, +(S&M), +(S&-P) | from baroco, M to -M | 49 r19 |
| III | none general | M->P, -M->-S, S->P | a negated M stands in front in one premiss | 49 r23-r25 |
| III | aii datisi | M->P, +(M&S), +(S&P) | T2, members exchanged | 49 r26-r29 |
| III | eio ferison | M->-P, +(M&S), +(S&-P) | P to -P | 49 r28-r30 |
| III | iai disamis | +(M&P), M->S, +(S&P) | datisi, S and P exchanged | 49 r28-r31 |
| III | oao bocardo | +(M&-P), M->S, +(S&-P) | the same with -P | 49 r29-r32 |
| IV | aee camenes | P->M, M->-S, S->-P | T1, both premisses contraposed; -P, -M | 50 r05-r08 |
| IV | eio fresison | P->-M, +(M&S), +(S&-P) | T2 with -P; contraposition | 50 r09-r11 |
| IV | iai dimatis | +(P&M), M->S, +(S&P) | T2, S and P exchanged | 50 r12-r14 |

(-X in the table is X with a bar.) The text writes the vowels; the Latin names are mine except bamalip (and barbara, p. 50); p. 46 has them abbreviated.

*Completeness.* The text argues case by case which exchanges are possible. That no mood is lost rests on Theorem 1: every valid mood comes from T1 or T2 by the listed transformations, and each figure fixes the place of the letters. Remaining checks (reconstruction): I: only P can be negated. II: M can. III: M is in front twice, so no general conclusion. IV: each letter is once in front. An independent enumeration of the 256 moods over all models gives exactly these 15.

## Aristotle's 19 (p. 50 r19-r24)

A -> B | +(A & B) is added. Example of the text: P -> M, M -> S gives P -> S, +(P & S), +(S & P): bamalip. The other three (reconstruction): darapti, felapton, fesapo, each through +(M & S) from M -> S. 15 + 4 = 19. By the same inference five weakened moods are valid (24 in all); the traditional count, and Bernays's, omits them. On p. 68 he rejects this inference for his own reading of the general judgement.

## Brentano's method (p. 50 r25-r28, continued p. 51)

A -> B is read as -(A & non-B). barbara: (1) -(M & non-P) premiss; (2) -(M & S & non-P) from 1; (3) -(S & non-M) premiss; (4) -(non-M & S & non-P) from 3; (5) -(S & non-P) from 2 and 4, since every S & non-P is M or non-M. The two rules are used, not stated.

## Later use

barbara and darii are the two formulas formalised with quantifiers on p. 61 and p. 78 and decided on pp. 97-98. The reduction to these two explains the choice.

## Slips of the writer

p. 48 r18: + missing. p. 48 r17/r19: "Was" changed to "Wie", the "für" was left. p. 48 r24: "die Prämissen und der Schlusssatz muss". p. 49 r21: (non-P -> S), where the exchange of letters gives P -> non-S; his conclusion stands.

## Doubts about the transcription

p. 47 r02 "zu suchen": read *zusehen*. p. 47 r02 "auskommt": read *herauskommt*. p. 48 r19 "nicht": read *für*. Missing in it: "es kann M durch non-M, P durch non-P, S durch non-S" (p. 48 r21) and P -> M (p. 50 r21).

## Open

p. 47 r19 first word at the margin (überall?): another example of the word would settle it. p. 49 r20 "angängig / gestattet": a cutting of either. p. 47 r08 "(besser statt dessen": no cuttings. p. 48 r06 the middle of "Zusammenstellungen". p. 50 r15 "dürfen". The struck clause at the foot of p. 47. None of these touches the argument.

The statements about Hilbert-Ackermann, Brentano and Hillebrand are from memory.
