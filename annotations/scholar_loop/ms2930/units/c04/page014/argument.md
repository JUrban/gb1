# Page 14: the formula of the proof by cases; importation and exportation

S1 (r01-r03) The identical formula for the second example: ((A->D) & (B->D) & (C->D) & (A v B v C)) -> D. It comes from the figure on p. 13 with A, B, C, D for S1, S2, S3, T. *holds*
S2 (r04) Replace every X -> D by X-bar v D: (A-bar v D) & ... *holds*
S3 (r05) Distributive law, backwards: the three factors give (A-bar & B-bar & C-bar) v D. So ((A-bar & B-bar & C-bar) v D) & AvBvC -> D. *holds*. He writes no brackets round A v B v C: v binds closer than & here.
S4 (r06-r07) De Morgan (p. 8): A-bar & B-bar & C-bar is the negation of A v B v C. Distribute over &: (non-(AvBvC) & (AvBvC)) v (D & (AvBvC)) -> D. *holds*
S5 (r08) The first member has the form X-bar & X, always false (p. 7), and drops out: D & (AvBvC) -> D. *holds*
S6 (r09) This is indeed identically true (X & Y -> X, p. 10). *holds*
S7 (r10-r11) "Another verification": A -> (B -> C) is the same truth function as A & B -> C. This claim stands in the ink and is missing from the transcription. Passing from left to right is called importation, from right to left exportation. *holds*
S8 (r12) Proof: both are the same as A-bar v B-bar v C. Reconstruction: A -> (B -> C) = A-bar v (B-bar v C); A & B -> C = non-(A & B) v C = (A-bar v B-bar) v C. *holds*
S9 (r13-r14) Hence one may take (A -> B) -> (B-bar -> A-bar) in place of (A -> B) & B-bar -> A-bar. By exportation with A->B, B-bar, A-bar for A, B, C. *holds*
S10 (r15-r16) Likewise (A->D) & (B->D) & (C->D) -> (AvBvC -> D). *holds*
S11 (r17) In both cases the equivalence too is identically true (underlined). Reconstruction: A -> B and B-bar -> A-bar are both A-bar v B (p. 10); the conjunction (A->D)&(B->D)&(C->D) and AvBvC -> D are both (A-bar & B-bar & C-bar) v D by S2-S4. This is why it is "another verification": after exportation both sides of the arrow are the same truth function, so the implication is identical. The text does not say this last sentence. *holds*
S12 (r18) Names of the two principles of inference: contraposition; disjunctive inference. *holds* with the plural Schlussprinzipien.
