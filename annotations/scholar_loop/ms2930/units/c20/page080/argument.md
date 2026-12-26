# Page 80: application to theories; transitivity of < from the laws of addition

S1 (r02, r03). *Heading and basic relation.* The predicate calculus is now applied to theories with non-logical axioms. First example: addition, written not as a function but as a three-place relation α(a,b,c), read a + b = c. **holds**

S2 (r04, r05). *Definition.* „a < c“ is defined by (Ex)α(a,x,c). Reading order: r04.1, r05.1, r04.2, r04.3. **holds.** (Reconstruction: with a zero in the domain this would be ≤; the proof below does not mind.)

S3 (r06 to r09, joined by a brace). *Axioms.*
- (Ass) α(a,b,c) & α(c,d,r) & α(b,d,s) → α(a,s,r). From a+b=c, c+d=r, b+d=s follows a+s=r, i.e. (a+b)+d = a+(b+d). **holds** (the r in the second member is a correction from e and is the letter needed)
- (Kom) α(a,b,c) → α(b,a,c).
- (Ex) (x)(y)(Ez)α(x,y,z): the sum exists. Uniqueness of the sum is not demanded and is not used.

S4 (r10 to r12). *Theorem.* a<b & b<c → a<c; by S2 this is (Ex)α(a,x,b) & (Ey)α(b,y,c) → (Ez)α(a,z,c). **holds** as unfolding of the definition.

S5 (r13, r14). *Instance of (Ass)*, by the substitution b:=r, c:=b, d:=s, r:=c, s:=d:
α(a,r,b) & α(b,s,c) & α(r,s,d) → α(a,d,c). **holds**

S6 (r15, r16). Third member to the front, then exportation:
α(r,s,d) → {α(a,r,b) & α(b,s,c) → α(a,d,c)}. **holds** (propositional calculus)

S7 (r17). *Bind d by (Ez) on both sides* (rule of p. 69/70, 79: from 𝔄(d) → 𝔅(d) to (Ez)𝔄(z) → (Ez)𝔅(z)). Condition: d occurs only at the marked places; it does.
Result, not written out: (Ez)α(r,s,z) → (Ez)(α(a,r,b) & α(b,s,c) → α(a,z,c)). **holds**

S8 (r18). (Ez)α(r,s,z) is obtained from axiom (Ex) by dropping the two universal signs (x:=r, y:=s). **holds**

S9 (r19, r20). Modus ponens on S7, S8: (Ez)(α(a,r,b) & α(b,s,c) → α(a,z,c)). **holds.** The proof goes on on p. 81.
