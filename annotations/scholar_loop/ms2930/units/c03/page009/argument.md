# Page 9

**S1** (r01-r02) Task: a method for finding out whether an expression *always* has the value "true". `holds` with the word *immer*, which stands in the ink and is missing in the transcription; without it `gap`, since an expression has a value only for given values of its variables.
The method itself is not written down here. Reconstruction from p. 7: bring the expression into conjunctive normal form; it is always true if and only if every conjunct contains some variable together with its negation. (If a conjunct has no such pair, make each of its terms false: the conjunct and so the whole is false.)

**S2** (r03-r04) Question which signs can be spared. &, v, negation suffice, because every truth function has a disjunctive normal form (p. 8). The always false function, there an empty disjunction, is A & A-bar. `holds`

**S3** (r05-r07) $A\lor B=\overline{\overline A\,\&\,\overline B}$; $A\,\&\,B=\overline{\overline A\lor\overline B}$; $A\lor B=\overline A\to B$. De Morgan, and the definition of ->. `holds`

**S4** (r08) So each of {v, negation}, {&, negation}, {->, negation} suffices. From S2 and S3; for the third pair v is got by the third equation, then & by the second. `holds`

**S5** (r09-r11 left) Sheffer's symbol: $A|B$ stands for $\overline A\lor\overline B$ (not both), $A\circ B$ for $\overline A\,\&\,\overline B$ (neither). `holds` (definitions)

**S6** (r10-r13 right) $\overline A=A|A$; $A\,\&\,B=(A|B)|(A|B)$; $A\lor B=(A|A)|(B|B)$; $A\to B=A|(B|B)$. The long stroke is the main one. `holds`. Check: $X|X=\overline X$; hence line 2 is not-not(A&B); line 3 is $\overline{\overline A}\lor\overline{\overline B}$; line 4 is $\overline A\lor\overline{\overline B}$. All four also checked by the table. The stroke alone therefore suffices.

**S7** (r14) Expansion of $(A\lor\overline A)\,\&\,(B\lor\overline B)\,\&\,(C\lor\overline C)$. Reconstruction: by distribution it becomes the disjunction of the eight elementary conjunctions of p. 8; it is always true; a given disjunctive normal form is completed by conjoining these factors to the terms that lack a variable. `holds`

**S8** (r15-r16) Names: distinguished disjunctive normal form; distinguished conjunctive normal form (the second name is in the ink at the head of r16, not in the transcription). `holds` with the added words.

**S9** (r16-r17) Decision whether two expressions represent the same truth function. Reconstruction: write both with the same variables; the distinguished form is determined by the truth function up to order and repetition, because its terms are exactly the true fields (or, for the conjunctive form, the negated false ones). So compare the forms. `holds`

**S10** (r18) Terms "identical formula" and "identical equivalence": a formula, or an equivalence, that is always true. Not explained in the text; the use on pp. 12-14 fixes the sense. `holds`
