# Page 104: intersection from separation; infinity; the numbers

* **S1** (r01–r05) The last formula of p. 103 follows from the separation axiom. Put (u)(A(u) → y ε u) for A(y): (Ex)(y)[y ε x ~ y ε a & (u)(A(u) → y ε u)]. *holds*
* **S2** (r04, r06–r07) and use the formula A(a) → [b ε a & (u)(A(u) → b ε u) ~ (u)(A(u) → b ε u)]. *holds*: from (u)(A(u) → b ε u) and A(a) follows b ε a, so the first conjunct is superfluous.
* **S3** Conclusion, not written out (reconstruction): from S1, S2 A(a) → (Ex)(y)[y ε x ~ (u)(A(u) → y ε u)]; a occurs only in A(a), so the schema for (Ex) gives the formula of p. 103 r24.
* **S4** (r08) With all this one does not get beyond the finite. *holds* (reconstruction): the hereditarily finite sets fulfil all axioms of p. 103, and every one of them is finite.
* **S5** (r09–r11) Axiom of infinity. As written:
  (Ex){(Ey)((z) not(y ε z) & y ε x) & (y)(y ε x → (Ez)[(u)(u ε z ~ u = y) & z ε x])}. *conflict*, slip of the writer: y would belong to no set and yet to x (take z = x). Needed is (z) not(z ε y): y is the null set. The ink has y ε z. Pages 108–109 have it right: "0" is the x with (y) not(y ε x), and the axiom demands 0 ε x. The second part is right: with y the set (y) belongs to x. This is Zermelo's form.
* **S6** (r12) Margin: axioms of first order. *holds*: only individuals are quantified; A in the separation axiom is a free formula variable.
* **S7** (r13–r15) The series 0, (0), …: 𝔇 is the intersection of all sets with this property 𝔈. 𝔈(u): 0 ε u & (y)(y ε u → (y) ε u) (reconstruction from S5). A set is called a "finite number" if it belongs to 𝔇. *holds*: 𝔇 exists by p. 103 r24 with A := 𝔈, whose hypothesis (Ex)𝔈(x) is the axiom of infinity.
* **S8** (r16) "Next" to a is (a). *holds*
* **S9** (r17) (a) ≠ 0; (a) = (b) → a = b. *holds*: a ε (a) but not a ε 0; if (a) = (b), then a ε (b), so a = b.
* **S10** (r18–r20) Complete induction: A(0) & (x)(y)(A(x) & ℨ(x) & (z)(z ε y ~ z = x) → A(y)) → (ℨ(a) → A(a)). The brackets round the scope of (x)(y) are not (or not completely) written. *holds* with them; ℨ(a) means a ε 𝔇.
* **S11** (r21–r23) Proof idea ("heuristic"): form the set M of the elements of 𝔇 with the property A; it *has* the property 𝔈. So 𝔇 is contained in M. *holds* with "besitzt"; with the transcribed "ersetzt" the proof has a *gap*. In detail (reconstruction): M exists by separation; 0 ε M since 0 ε 𝔇 and A(0); if x ε M, then (x) ε 𝔇 and by the hypothesis A((x)), so (x) ε M. Hence 𝔈(M), hence every a in 𝔇 is in M, that is A(a). That (x) is *the* set with x as only element needs extensionality, first stated on p. 108.
