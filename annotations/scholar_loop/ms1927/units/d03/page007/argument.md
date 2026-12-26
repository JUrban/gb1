# Page 7

S1 (r01-r03, continuing p. 6). The equality sign is introduced as a sign *for communication*: a = b is to say that the same number is given on both sides. Equality is thus not a further basic relation with axioms. **holds**

S2 (r04-r15). The laws of arithmetic, in an order in which each can be proved by induction on the variable at the right in brackets (r06-r07). Bernays gives only order and variable; the proofs are mine and confirm both.
 1. a+(b+c) = (a+b)+c, on c: c=1 is the definition a+b' = (a+b)'; step: apply ' to both sides. **holds**
 2. 1+a = a+1, on a: 1+a' = (1+a)' = (a+1)' = a'+1. **holds**
 3. a+b = b+a, on a: a=1 is 2; a'+b = a+(1+b) = a+(b+1) = (a+b)' = (b+a)' = b+a'. **holds**
 4. a(b+c) = ab+ac, on c: a(b+c') = a(b+c)+a = ab+ac+a = ab+ac'. **holds**
 5. a(bc) = (ab)c, on c: a(bc') = a(bc+b) = a(bc)+ab = (ab)c+ab = (ab)c', by 4. **holds**
 6. 1·a = a·1, on a: 1·a' = 1·a+1 = a+1 = a'. **holds**
 7. a'b = ab+b, on b: a'b' = a'b+a' = ab+b+a+1 = ab+a+b+1 = ab'+b', by 1 and 3. **holds**
 8. ab = ba, on a: a=1 is 6; a'b = ab+b = ba+b = ba', by 7. **holds**
 9. "Directly from this" (b+c)a = ba+ca: 4 with 8, no new induction. **holds**

S3 (r11, r15-r16, r18). Definition: a<b (b>a) if there is a number c with a+c = b. As 0 is not a number, this is the strict order. **holds**

S4 (r17). Transitive: a+c=b, b+d=e give a+(c+d)=e. Stated without proof ("man beweist"). **holds**

S5 (r18-r24). Irreflexive: never a<a. Induction, with the mark at the end of r18 leading to r19.
 - a=1: 1<1 would be 1+c=1; but 1+c = c+1 = c', and c' is different from 1 (axiom 2 of p. 5). (r19-r20)
 - step: suppose not a<a. From a'+c = a' follows c+a' = a', that is (c+a)' = a', hence c+a = a by axiom 3 of p. 5, that is a<a (with commutativity). So not a'<a'. (r22-r24) **holds**

S6 (r25-r30). Every non-empty set of numbers contains a least number. It is enough to prove by induction on n: every set that contains n contains a least number.
 Reconstruction: n=1: 1 is least, every other number being a successor c' = 1+c. Step: let M contain n'. M with n added has a least element k. If k is in M, done. If not, k=n is not in M and every element of M is >n, so at least n'; n' is least. **holds** (the induction itself is not carried out in the text)

S7 (r30). In particular, of two different numbers one is always the smaller: apply S6 to {a,b}. Comparability comes from the least number principle, not from a separate induction. (My proof of S6 has to use only that n<x implies n' <= x: n+c = x with c=1 or c=d'.) **holds**

S8 (r32-r37). As < comes from addition, divisibility comes from multiplication: a divides b if a·c = b for some c. Reflexive (c=1), transitive (associativity). **holds**

S9 (r38-r39). Here the usual number theory joins on, "with its whole wealth of thoughts and problems", which one would not suspect from so harmless beginnings. **holds**

No gap and no conflict remains. The struck letter before c+a' in r23 and the struck c+1 in r20 are false starts.
