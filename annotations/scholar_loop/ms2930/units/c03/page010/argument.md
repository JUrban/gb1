# Page 10

**S1** (r02-r05) Exercise: $(A\to B)\,\&\,(B\to C)\,\&\,(C\to A)$ is the same truth function as $(B\to A)\,\&\,(C\to B)\,\&\,(A\to C)$. `holds`. Reconstruction: if two letters differ in value, going round the circle one must pass from true to false somewhere, so one implication is false, in either direction; if all are equal, all implications are true. Both say "A, B, C have the same value".

**S2** (r06) $A\to B$ is the same function as $\overline B\to\overline A$: both are $\overline A\lor B$. `holds`

**S3** (r07) $A\,\&\,B\to A$ is identically *true*. The transcription has *war*; the ink has the outline of *wahr*. `holds` after correction.

**S4** (r08) *Hence also* $\overline A\to\overline A\lor\overline B$. Contraposition (S2) gives $\overline A\to\overline{A\,\&\,B}$, De Morgan the formula. "Anwendung" in r07 means just this. With *sowie* the connection is lost; the ink has *also*. `holds`

**S5** (r09) Hence also $A\to A\lor B$. The formula and two ditto marks are missing in the transcription. From S4 by putting $\overline A,\overline B$ for A, B and dropping double negations. `holds`

**S6** (r10-r11) Making the distinguished conjunctive (or disjunctive) normal form. Example $(\overline A\lor B)\,\&\,(\overline B\lor C)\,\&\,(\overline C\lor A)$, that is, the first formula of S1. `holds`

**S7** (r12) $\overline A\lor B$ is the same function as $\overline A\lor B\lor(C\,\&\,\overline C)$. The transcribed $(C\lor\overline C)$ joined by & is true as an equation too, but makes the next line inexplicable: `conflict`; the ink has v outside and & inside. `holds` after correction.

**S8** (r13) *Hence* the same as $(\overline A\lor B\lor C)\,\&\,(\overline A\lor B\lor\overline C)$, by distribution. He leaves out the brackets. "sowohl wie" of the transcription: `conflict` (no second member); ink *also wie*. `holds`

**S9** (reconstruction, not in the text) Treating the other two factors alike gives six terms, all three-place disjunctions except $A\lor B\lor C$ and $\overline A\lor\overline B\lor\overline C$. The second formula of S1 gives the same six. So the method solves the exercise. (Checked by table: false in exactly six of the eight cases.)

**S10** (r14-r15) In a distinguished normal form, disjunctive or conjunctive, the complementary terms give the negation of the expression. `holds`. Reason: the conjunction of all $2^n$ elementary disjunctions is always false, and for each assignment exactly one of them is false; so a conjunction of some is false exactly when the conjunction of the rest is true. Dually for the other form. "normal" stands for "Normalform": `slip?`

**S11** (r16-r17) Example: negation of $A\to B$, i.e. of $\overline A\lor B$. For two variables this is itself a distinguished conjunctive form with one term; the other three terms give $(A\lor B)\,\&\,(A\lor\overline B)\,\&\,(\overline A\lor\overline B)$. "also", not "sowie". `holds`

**S12** (r18-r19) Simplification: the first two factors give A; $A\,\&\,(\overline A\lor\overline B)=(A\,\&\,\overline A)\lor(A\,\&\,\overline B)=A\,\&\,\overline B$. `holds` (the expected negation of an implication)
