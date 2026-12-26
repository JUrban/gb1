# Page 16: deductive form of the propositional logic; axiom systems

S1 (r01-r02) New task: to derive all identical formulas from a few. *holds* as a problem; that it is soluble is claimed on pp. 20-24.
S2 (r03) "Separation of formulas and rules. Hence lack of clarity (Unübersichtlichkeit)." `gap`: the ink has the negative word; what is found unclear is not said. One possible sense: a rule (schema) and the formula corresponding to it stand side by side.
S3 (r04) "Further, negation only as *contrary*." `gap`: catchword. One possible sense: in the deductive form no truth values occur, so non-A is not "A has the value false" but only the opposite sentence.
S4 (r05-r09) Frege's system, Begriffsschrift 1879: F1 A->(B->A); F2 (A->(B->C))->((A->B)->(A->C)); F3 (A->(B->C))->(B->(A->C)); F4 (A->B)->(B-bar->A-bar); F5 A->A-bar-bar; F6 A-bar-bar->A. *holds* (all tautologies; checked)
S5 (r10, first half) The third formula is **dispensable**. *holds* (derivation D2 in unit.md); `conflict` with "Notwendigkeit".
S6 (r10, second half, r11) The three **last** formulas can be replaced by the one (B-bar->A-bar)->(A->B). *holds* (D3 in unit.md; Bernays gives the proof on p. 26). "To be brought only later."
S7 (r12-r14) System of Łukasiewicz: (A->B)->((B->C)->(A->C)); A->(A-bar->B); (A-bar->A)->A. *holds*; = S II on p. 21. The bracket missing in r13 of the transcription is in the ink.
S8 (r15) To these the formulas for & and v have to be added (cf. p. 22, groups II and III). *holds*
S9 (r16; r18, r20, r21 left) System of Whitehead and Russell with v and negation: non-(AvA) v A; A-bar v (BvA); non-(AvB) v (BvA); non-(A-bar v B) v (non-(CvA) v (CvB)). With X->Y for X-bar v Y: AvA->A, A->BvA, AvB->BvA, (A->B)->(CvA->CvB). *holds*. The fifth proposition of Principia, the associative law, is not listed; Bernays himself had shown it to be dispensable (1926).
S10 (r16, r17) Nicod's one axiom with the Sheffer stroke: (A|(B|C)) | {(D|(D|D)) | ((E|B) | ((A|E)|(A|E)))}. *holds*; nesting read from the length of the strokes. The schema belonging to it is on p. 17.
S11 (r19, r22, right) A single axiom in -> and negation: {(A->(B->A)) -> [((C-bar->(Q->P-bar)) -> {(C->(Q->R)) -> ((P->Q)->(P->R))}) -> T]} -> (U->T). *holds* (tautology, checked). No name stands beside it; it is Łukasiewicz's. How such a formula works is shown on pp. 17-20.
