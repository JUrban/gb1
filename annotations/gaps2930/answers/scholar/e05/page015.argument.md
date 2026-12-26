Supplement: conjunctive normal form of a truth function phi(A,B,C) with undetermined coefficients.
r02/r03: phi = (alpha v A v B v C) & (beta v A v B-bar v C) & (gamma v ...) ... & (zeta v A-bar v B-bar v C-bar).
Coefficients alpha, beta, gamma, ..., zeta are determined by inserting truth values (f = false, w = true):
phi(f,f,f) = alpha (A, B, C all unbarred), phi(f,w,f) = beta (only B barred), ..., phi(w,w,w) = zeta (all barred).
So the last factor r03.1 must have three bars, and r06.2 must be phi(w,w,w) = the same last coefficient as in r03.
r06.1 is the vertical omission between the phi(f,w,f) line and the phi(w,w,w) line.
Only factors with coefficient f remain in the conjunctive normal form.
r08-r10: expansion with respect to one variable: phi(A,B,C) = (psi_1(B,C) v A) & (psi_2(B,C) v A-bar), dual for the disjunctive form.
Then: formal execution of inferences: start from an identical formula, substitute, use the inference schema;
example contraposition (A -> B) -> (B-bar -> A-bar).
The last coefficient need not be the sixth letter: with eight factors the list alpha, beta, gamma, ... zeta is only schematic; check letter shape.
