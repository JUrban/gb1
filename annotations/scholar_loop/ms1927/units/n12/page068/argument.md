# Page 68 (notebook page 67): what a consistency proof was until now

**S1** (r02). To found analysis = to recognise the axiomatically built system of analysis as consistent. Completes page 67 r18. `holds`.

**S2** (r03–r04). All methods successful so far for proving consistency consist in some kind of exhibition (*Aufweisung*, underlined). `holds` as a survey, not a theorem.

**S3** (r05–r06). Two kinds: direct exhibition, or indirect, by the method of reduction (*Zurückführung*). `holds`.

**S4** (r07–r11). Example of direct exhibition. Axioms of page 5: (1) each $n$ has exactly one successor $n'$; (2) exactly one thing, 1, follows on nothing; (3) $a\neq b$ implies $a'\neq b'$; (4) induction. Drop (3). Take the domain $\{1,2\}$ with $1'=2$, $2'=2$. Verification (mine; the text says "trivially"):
 - (1): the table gives each element one successor.
 - (2): the successors are 2 and 2; so 1, and only 1, is no successor.
 - (4): a set containing 1 and closed under $'$ contains $1'=2$, hence everything.
 - (3) fails: $1\neq2$ but $1'=2'$.
So (1), (2), (4) are consistent and, as a by-product not stated here, (3) is independent of them. "Earlier" (r07) is page 6. `holds`; every formula checked in the ink. r08.12 "hat" is written oddly (`slip?`).

**S5** (r12–r13). Here one recognises directly the existence of a system of (two) things and of a relation $\mathit{Seq}$ with all the required properties. $\mathit{Seq}(x,y)$: $y$ follows on $x$; extension $\{(1,2),(2,2)\}$. `holds`; finite, since everything is checked on two elements.

**S6** (r14–r18). Example of reduction: negative and complex numbers. The system of positive reals is presupposed and from it another system is derived constructively: pairs, with definitions of addition, multiplication, equality. From page 19:
 - signed reals: $(A,B)+(C,D)=(A+C,B+D)$; $(A,B)(C,D)=(AC+BD,AD+BC)$; equal iff $A+D=B+C$;
 - complex: same sum; product $(AC-BD,AD+BC)$; equal iff components are equal.
`holds`.

**S7** (r18–r20). The new system satisfies the laws of the negative resp. complex numbers; its consistency follows from the presupposed consistency of the positive reals. Reason (mine): every law for pairs translates into a law for positive reals, so a contradiction would translate back. A relative consistency proof. `holds`.

**S8** (r21–r22). Another example: consistency of the geometrical axioms by analytic geometry (points as number tuples). `holds`; this is the method of Hilbert's Grundlagen der Geometrie.

Rounds: 1 checked all formulas and the doubtful row end r04; 2 returned to r08.12. Nothing further.
