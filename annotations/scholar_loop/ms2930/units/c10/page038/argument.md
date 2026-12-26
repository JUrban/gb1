# Page 38: first infinite example

S1 (r01-r05) definition. Elements a_0, a_1, a_2, ...; sentences a_0->a_k and a_{k+1}->a_k for k=1,2,3,... The drawing has arrows from 0 to 1,2,3,4 and from 4 to 3, 3 to 2, 2 to 1. Nothing leads back to a_0. holds
S2 (r06-r10) claim. The closed system consists of 1) a_0->a_k, a_{k+n}->a_k (k,n>=1) and 2) the trivial sentences and the sentences got from 1) by the immediate inference (adding premises). As transcribed ("die aus") a conflict; with "und" for "die aus" it holds.
   Reconstruction: call a set M of indices closed if 0 in M implies M = all, and k+1 in M implies k in M (k>=1). The least closed set containing K is everything if 0 is in K, and otherwise {1,...,max K}. So K->a_k follows exactly when k is in K, or 0 is in K, or some j>k (k>=1) is in K. These are the sentences of 2) and 1).
S3 (r11-r13) claim. Striking out: a_0->a_k depends on a_0->a_{k+l} and a_{k+l}->a_k. holds (one chain inference), for every k and l.
S4 (r14) claim. Only a_{k+1}->a_k remain. holds with the index 1; with the transcribed l a conflict, since a_{k+2}->a_k is the chain of two others. They cannot be struck: the set {k+1} respects every other linear sentence of the system.
S5 (r15-r16) claim. The remainder is incomplete: a_0->a_1 is not derivable. holds: {0} respects all a_{k+1}->a_k, k>=1. Each sentence can be struck one at a time, but not all of them together.
   Reconstruction (not in the text): no independent system of LINEAR sentences exists. It would have to contain some a_0->a_m; finitely many of them do not yield a_0->a_k for large k, so there are infinitely many, and then the smaller ones are superfluous.
S6 (r16-r22) claim. If abundant sentences are admitted (sentences with a superfluous premise; transcribed "evidenter"), there is an independent system: a_0...a_{k-1}->a_k and a_{k+1}->a_k, k=1,2,... holds.
S7 reconstruction, complete: a_0->a_1 is the case k=1; from a_0->a_1,...,a_0->a_{k-1} and a_0...a_{k-1}->a_k the syllogism gives a_0->a_k. The chains give a_{k+n}->a_k.
S8 reconstruction, sound: a_0...a_{k-1}->a_k comes from a_0->a_k by the immediate inference; it is therefore "evident" in the sense of p. 37.
S9 independence: proof on p. 39.
