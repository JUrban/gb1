# Page 34: a normal form with one common antecedent; complexes in the succedent

Notation: a sentence U → v (U a finite set of elements, order and repetition irrelevant, p. 32). Syllogism: from
U_i → r_i (minors, Untersätze) and r_1 … r_m Z → v (major, Obersatz) infer (∪U_i) ∪ Z → v; Z is accessory. Trivial: v ∈ U.

* **S1** (r01–r05) Example of a syllogism: ab → r, bcd → s; rs → w ⊢ abcd → w. The antecedents of the two minors differ.
  Union of ab and bcd is abcd, b counted once. `holds`. (A third letter in r01 is cancelled.)
* **S2** (r06–r11) "Statt dessen": abcd → a, abcd → b (trivial); ab → r ⊢ abcd → r. `holds`: both minors have antecedent abcd.
* **S3** (r12–r17) abcd → b, abcd → c, abcd → d (trivial); bcd → s ⊢ abcd → s. `holds`.
* **S4** (r18–r21) abcd → r, [abcd → s, r17]; rs → w ⊢ abcd → w. `holds`. abcd → s is not repeated; it stands directly above in r17.
* **S5** (S2–S4 together; announced on p. 33, last rows) Every minor in the figure has the same antecedent, that of the
  sentence to be proved, and every major is a given sentence. *Reconstruction of the general claim:* given U_i → r_i with
  U = ∪U_i ∪ Z, use the trivial U → x for x ∈ U_i to get U → r_i, use the trivial U → z for z ∈ Z, then
  the major gives U → v. No accessory elements are left. `holds`.
* **S6** (r22–r23) Now admit complexes as succedent: U → V with V a set. *Reconstruction of the rules used:* collecting
  (from U → x for all x ∈ V infer U → V) and the simple chain inference (U → V, V → w ⊢ U → w). `holds`; the rules are
  shown by example, not stated.
* **S7** (r24–r28) abcd → a, abcd → b ⊢ abcd → ab; with ab → r: abcd → r. `holds`.
* **S8** (r29) "ebenso ergibt sich" abcd → s: via abcd → bcd and bcd → s. `holds` (steps omitted by the text).
* **S9** (r30–r34) abcd → r, abcd → s ⊢ abcd → rs; rs → w ⊢ abcd → w. `holds`. So the syllogism is a chain
  inference plus collecting: this is the point promised on p. 33 ("Beziehung des Syllogismus zum Kettenschluss").
