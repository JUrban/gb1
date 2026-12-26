# Page 7: absorption; normal forms

S1 (r00-r01). A&A is the same truth function as A; likewise A∨A. `holds`.

S2 (r02-r04). Example: (A&B&C)∨(B&C&D) is multiplied out into
(A∨B) & B & (C∨B) & (C∨A) & C & (D∨A) & (D∨B) & (D∨C). `holds`.
Reconstruction: by the first law of p. 6 a disjunction of two conjunctions is the conjunction of all 3·3 = 9 disjunctions X∨Y with X from A,B,C and Y from B,C,D. With Y = B: A∨B, B∨B = B, C∨B; with Y = C: C∨A, C∨C = C, B∨C; with Y = D: D∨A, D∨B, D∨C. By S1 B∨B and C∨C are written B and C; B∨C is C∨B again and is not repeated. So 8 members remain, exactly his.

S3 (r05-r06). Absorption: (A∨B)&B has the same truth value as B; (A&B)∨B too. `holds`. Reconstruction from the page before: B = B∨falsch, so (A∨B)&(falsch∨B) = (A&falsch)∨B = falsch∨B = B; the second is dual.

S4 (r03-r04 underlining, r07). The underlined members A∨B, C∨B, C∨A, D∨B, D∨C are those which contain B or C as a member and are absorbed by the members B or C. What remains is B&C&(A∨D). `holds` in the ink; `conflict` in the transcription (garbled formula). Check: also directly by the second distributive law, (A&(B&C))∨(D&(B&C)) = (A∨D)&(B&C).

S5 (r08-r09 right). New heading: connection with the laws of negation: A&Ā always falsch, A∨Ā always wahr. `holds`. The laws for negating & and ∨, needed below, follow only on p. 8.

S6 (r08 right-r12). Production of the conjunctive and disjunctive normal form: 1) remove →, ~; 2) shift negation on to the single variables; 3) apply the laws of calculation for &, ∨. `gap` in the text as it stands: "die rechten Gesetze" are never named. `holds` with the ink: "die Rechengesetze für &, ∨", the very title of p. 6 r10. Why the procedure ends: 1) replaces A→B by Ā∨B and A~B by (A→B)&(B→A); 2) De Morgan and double negation; 3) distributive laws in one direction or the other.

S7 (r13-r15). Example A~B; (A→B)&(B→A); (Ā∨B)&(B̄∨A), conjunctive normal form. `holds`. The rewriting of → as Ā∨B is used, not proved: both are falsch only for A wahr, B falsch.

S8 (r16-r17). Multiplying out: (Ā&B̄)∨(B&B̄)∨(Ā&A)∨(B&A); the two middle members are marked "falsch". `holds`: 2·2 members, by S5 the middle ones are always falsch.

S9 (r18). There remains (A&B)∨(Ā&B̄): „A, B both wahr or both falsch“. `holds` (A∨falsch = A, p. 6). So the disjunctive normal form can be read off as the truth condition of ~; this prepares p. 8.
