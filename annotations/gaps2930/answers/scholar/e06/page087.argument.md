The page finishes the proof that a formula about a relation (irreflexive, transitive, every x has a successor y;
or its negation) is valid in every finite domain, and then shows that it is not derivable.
A_{rs} stands for the truth value / prime formula A(r,s) over the individuals 1, ..., k.
Induction step: suppose A_{r1}, ..., A_{rr} false, r < k. Since for every r some A_{rs} must be true, there is an s
with A_{rs} true; this s is > r, and without loss of generality s = r+1 (r04). So A_{r,r+1} is true.
Then A_{r+1,r} is false (else with transitivity A_{rr} true); A_{r+1,r-1} false, since otherwise with A_{r-1,r}
transitivity would give A_{r+1,r}; A_{r+1,r-2} false, and so on.
Hence r14: A_{r+1,1}, A_{r+1,2}, ..., A_{r+1,r+1} are false: the row of index r+1 up to the diagonal, that is, the
induction claim for r+1. The first index is r+1 throughout, the second runs 1, 2, ..., r+1.
Finally A_{k1}, ..., A_{kk} false, against the assumption.
On the other hand the relation < on the numbers satisfies irreflexivity and transitivity, and derivability would
give (Ex)(y) not <(x,y): a greatest number.
Marked: r04.1 = A_{rs}, r04.2 = s = r+1, r14.1 = A_{r+1,1}, A_{r+1,2}, ..., r14.2 = A_{r+1,r+1}.
