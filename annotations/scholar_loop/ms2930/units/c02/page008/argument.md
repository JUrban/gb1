# Page 8: every truth function has a disjunctive normal form; De Morgan; duality

S1 (r01-r02). Square of the values of A (columns wahr, falsch) and B (rows wahr, falsch), fields numbered 1 2 / 3 4. `holds`.

S2 (r04-r07 left). A&B is wahr in the first field [only], Ā&B in the second, A&B̄ in the third, Ā&B̄ in the fourth. `holds`: field 2 is A falsch, B wahr; field 3 is A wahr, B falsch. "Only" is understood and needed.

S3 (r08-r10). Theorem: every truth function of A, B can be formed by a disjunction of the given four truth functions. `holds`.

S4 (r10-r14). Proof: take as members those of the four in whose field the function has the value wahr. `holds`; the ink says "die darstellende Wahrheitsfunktion", meant is the function *to be represented* (`slip?`).
Written out: let f be given and S the set of fields where f is wahr; D is the disjunction of the K_i with i in S. In field j only K_j is wahr (S2), so D is wahr there iff j is in S iff f is wahr there. Hence D and f are the same truth function. (Also unique up to order; 2^4 = 16 functions. Reconstruction, not in the text.)

S5 (r03, r04-r05 right; insertion). Only the always false truth function appears here as a disjunction with *no* members. Another representation: A&Ā. `holds`: S is empty; the empty disjunction is wahr nowhere. This closes the one exception in S3.

S6 (r13 left, r16-r20). The same with three variables: A&B&C; three with one bar; three with two bars; Ā&B̄&C̄: all 8 are there. "8 Felder." Every truth function of A, B, C can be represented as a disjunction of these special truth functions. Disjunctive normal form. `conflict` in the transcription ("Erstes Feld."); `holds` in the ink. The proof is S4 word for word with 8 fields. The full version with every variable in each member is called "ausgezeichnete" disjunctive normal form on p. 9 and p. 11.

S7 (r21-r23). The negation of A&B&C is the same truth function as (negation of A&B)∨C̄, and this the same as Ā∨B̄∨C̄. `holds`: the two-member De Morgan law applied twice (with associativity). The law itself is not stated separately.

S8 (r24). Likewise the negation of A∨B∨C, (negation of A∨B)&C̄, Ā&B̄&C̄. `holds`. These are the laws that step 2) of p. 7 needs.

S9 (r25). Catchword: derivation of the one *distributive* law from the other. `gap`: only announced. Reconstruction: in (A&B)∨C = (A∨C)&(B∨C) put Ā, B̄, C̄ for A, B, C and negate both sides. Left, by S7/S8 and double negation: (A∨B)&C. Right: (A&C)∨(B&C). This is the second law of p. 6. With "disjunktiven" (transcription; already doubted on record) the line would refer to nothing on these pages.

S10 (r26). Catchword: transition from the disjunctive to the conjunctive normal form. `gap`: only announced. Two ways fit: multiply out with the first distributive law as on p. 7; or take the disjunctive normal form of the negation of f (the fields where f is falsch) and negate it by S7, S8. The second way is the remark on complementary members on p. 10.
