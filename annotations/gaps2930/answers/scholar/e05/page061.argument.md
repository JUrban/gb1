Simplest derivations in the predicate calculus; German A, B, C are formulas with one argument, a a free variable.
First example (r03-r09): from (x)(A(x) -> B(x)) and (x)(B(x) -> C(x)) come A(a) -> B(a), B(a) -> C(a),
by chain inference A(a) -> C(a), and by generalisation (x)(A(x) -> C(x)).
Second example (r10-r17): from (x)(A(x) -> B(x)) and (Ex)(A(x) & C(x)) to (Ex)(B(x) & C(x)).
r13.1: instance of the first premiss: A(a) -> B(a).
r13.2: from it A(a) & C(a) -> B(a) & C(a) (the inference A -> B / A & C -> B & C).
r14: B(a) & C(a) -> (Ex)(B(x) & C(x)); r15 the chain of r13.2 and r14: A(a) & C(a) -> (Ex)(B(x) & C(x)).
r16: then (Ex)(A(x) & C(x)) -> (Ex)(B(x) & C(x)), and with the second premiss the conclusion r17.
So r13.2 must have left side = left side of r15 and right side = left side of r14, all with argument a.
r20, r21: the same inferences as provable formulas with predicate variables A, B, C.
