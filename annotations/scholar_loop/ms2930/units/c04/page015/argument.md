# Page 15: addition on normal forms; the formal carrying out of an inference

S1 (r01) Let phi(A, B, C) be a truth function of three variables. *holds* (formula missing in the transcription)
S2 (r02-r03) Write it as a conjunction of eight clauses with coefficients: (alpha v A v B v C) & (beta v A v B-bar v C) & (gamma v ...) ... & (zeta v A-bar v B-bar v C-bar). *holds*. Eight coefficients alpha, beta, ...; the last is called zeta (counted out it would be theta: loose naming).
S3 (r04-r06, left) phi(f,f,f) = alpha, phi(f,w,f) = beta, ..., phi(w,w,w) = zeta. *holds*. Reconstruction: in a given distribution of values exactly one clause has only false members besides its coefficient (A unbarred for A = f, barred for A = w); all others are true; so the conjunction has the value of that coefficient.
S4 (r05-r07, right) "Determination of the coefficients. In the conjunctive normal form only the members with the coefficient f remain." *holds*: w v X is always true and drops out of a conjunction, f v X is X. What remains is the ausgezeichnete conjunctive normal form (pp. 9-11).
S5 (r08) The same for one variable: phi(A,B,C) : psi1(B,C) v A & psi2(B,C) v A-bar. *holds* (v before &).
S6 (r09-r10) phi(f,B,C) = psi1(B,C); phi(w,B,C) = psi2(B,C). *holds*: put f and w for A. Reconstruction: applied to B and then C as well this gives S2, with the eight values of phi as coefficients; so every truth function has such a normal form.
S7 (r11) Correspondingly, dually, for the disjunctive normal form. *holds*: (phi(w,B,C) & A) v (phi(f,B,C) & A-bar); there the members with coefficient w remain.
S8 (r13-r14) Below a rule, a new subject: formal carrying out of the inference. "Hierzu Regel" (for this the rule): start from an identical formula; substitution; inference schema. *holds* with this reading; `conflict` with "Hilfsregel" (no auxiliary rule follows, and p. 17 calls the three "unsere Regeln").
S9 (r15) Identical formula: (A->B) -> (B-bar -> A-bar), p. 14 r14. *holds*
S10 (r16) Substitution of S for A and T for B. *holds*
S11 (r17) The schema with the premise S -> T: T-bar -> S-bar. *holds*. Written shortly: premise above the rule, conclusion below, the major premise r16 not repeated.
S12 (r18) The schema again with the premise T-bar: S-bar. *holds*. This is the example of p. 13, now with nothing but substitution and schema; the exported form is needed because the schema takes one premise at a time.
