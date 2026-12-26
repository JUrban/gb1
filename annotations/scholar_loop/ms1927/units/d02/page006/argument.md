# Page 6: meaning of the axioms; recursion, sum and product (last version)

S1 (r00) **holds.** The meaning of 1) is evident (without it the series could break off; my gloss).

S2 (r00-r02) **holds.** Without 2) there need be only one number, following itself; or a cycle such as 1 2. Check: {1}, 1'=1, and {1,2}, 1'=2, 2'=1 satisfy 1), 3), 4) and violate 2), since every number follows one.

S3 (r03-r04) **holds.** Without 3) two numbers would do: 1'=2, 2'=2; or cyclic 1 2 3 2 3 ..., i.e. 1'=2, 2'=3, 3'=2. Check: both satisfy 1), 2), 4); 3) fails, as 1 and 2 (resp. 1 and 3) have the same follower.

S4 (r07, r09, boxed) **holds.** 3) yields the unique inverse of the function n' (on the numbers other than 1).

S5 (r05, r06.1, r08, r10, r11) **holds; one leftover word.** Without 4) we could have the schema
 ... -3', -2', -1', 0', 1', 2', 3' ..., 1, 2, 3, 4, ...
 Check: domain = a copy of the integers (primed) together with 1, 2, 3, ...; follower = right neighbour in each part. 1) and 3) hold; 1 is the only number that follows none, so 2) holds. 4) fails for "is unprimed". Here the prime only marks the second copy; read as the successor sign, "-1', 0'" would make no sense with numbers starting at 1. The text gives the picture without this explanation. "die" (r06.1) belongs to a struck phrase ("die Zahlenreihe ...", r06, and 1 2 3 ..., 1', r07) and was left standing.

S6 (r12-r13) **holds as stated.** Main consequences. 1. From complete induction and 3) follows the possibility of recursive definition. Example: a+b.

S7 (r14) **holds.** a+1 := a'; a+n' := (a+n)'.

S8 (r15-r16) **holds.** Let a be a number. If n is 1, a+1 is defined.

S9 (r17) **holds.** Let a+m be defined and let k be the number following m (= m').

S10 (r18-r20) **holds, with a word left out.** By 3), k determines m uniquely; so the condition that a+n' be synonymous with (a+n)' gives for a+k exactly the value (a+m)'. In full: the clause applies to k for every n with n' = k; by 3) the only such n is m. Grammar: after "gleichbedeutend sein" a "soll" is missing; I found no ink for it.
 Not said in the text: that k != 1, so that the first clause does not interfere. This needs 2).
 Not said: that the values "defined so far" fit together into one function (see unit.md).

S11 (r20, in brackets) **holds.** Conversely, if one presupposes that every recursion defines a unique function, 3) follows. The text gives no proof. Reconstruction: take f(1)=1, f(n')=n. If m'=k', then m = f(m') = f(k') = k.

S12 (r21) **holds.** Product: a.1 := a; a.n' := a.n + a.

S13 (r22-r23) **holds after the ink check.** 2. By further use of induction one derives ("leitet ... ab") for sum and product the laws of calculation: associative, commutative, distributive. The separable "ab" is the dot after "Rechengesetze": this writer writes ab- as a dot.

S14 (r23, runs on to p. 7) **holds.** Here the sign of equality is introduced as a sign for communication (same number on both sides). A struck phrase stands before "das Gleichheits-".
