# Page 27: (A->-A)->-A from A->--A
Assumed: group I, contraposition V1 (A->B)->(-B->-A), and A->--A. The page is inserted after p. 26 r14.

S1 (r02, r01) Heading: derivation of (A->-A)->-A from A->--A. holds.
S2 (r03) -A->(A->-B). Not justified in the text. rec.: -A->(B->-A) [I1]; (B->-A)->(--A->-B) [V1]; so -A->(--A->-B); compose with A->--A in the inner antecedent (I4, I3): -A->(A->-B). holds. Note that A->--A is used here; that explains why the conclusion is -B and not B.
S3 (r04) (A->-A)->(A->(A->-B)): I4 with A prefixed to S2. holds.
S4 (r05) needed: (A->(A->-B))->(A->-B), I2. Written: A->(A->B)->(A->-B). conflict of notation only: slip (bracket and bar left out).
S5 (r06) (A->-A)->(A->-B) by chain. holds.
S6 (r08) (A->-B)->(--B->-A): V1 with -B for B. holds.
S7 (r09) (A->-A)->(--B->-A) by chain. holds.
S8 (r10-r14, cancelled) Detour: (--B->-A)->((B->--B)->(B->-A)); hence (A->-A)->((B->--B)->(B->-A)); by exchange I3 and detaching B->--B: (A->-A)->(B->-A). Correct, but superfluous; cancelled by a big X, a line leads from it straight to r15.
S9 (r15, r16) Exchange I3 applied to S7 and modus ponens: --B->((A->-A)->-A). holds.
S10 (r17, r19) B->--B (hypothesis), chain: B->((A->-A)->-A). holds.
S11 (r20) Put for B the provable formula A->--A. rec.: modus ponens then gives (A->-A)->-A. holds; the last line is not written out.
S12 (r21) Heading only: "union of I, II; importation and exportation", i.e. from I and II one obtains (A&B->C) <-> (A->(B->C)). rec.: exportation: B->(A->A&B)-type formula plus chaining; importation: A&B->A, A&B->B, chaining and I2. The page gives no derivation. gap (announcement only).
