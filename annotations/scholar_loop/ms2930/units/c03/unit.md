# Pages 9-12: truth functions, distinguished normal forms, and why identical formulas are principles of inference

Marks: **[text]** the page says it; **[rec]** reconstructed here. All equations were recomputed, the finite ones also by table.

## 1. What is defined

* *Immer wahr*, later *identische Formel*, *identisch wahr*: value true for every assignment to the variables (p. 9 r01-r02, r18; p. 12 r08).
* Sheffer's stroke $A|B:=\overline A\lor\overline B$ and its dual $A\circ B:=\overline A\,\&\,\overline B$ (p. 9 r10-r11).
* Distinguished disjunctive and conjunctive normal form (p. 9 r15-r16): every term contains every variable once, plain or negated. The definition is only implied by the example of p. 9 r14.
* Complementary terms: those of the $2^n$ possible terms that do not occur (p. 10 r14-r15).
* Fraktur $\mathfrak S,\mathfrak T,\dots$: sentences with fixed truth value; $\mathfrak A,\dots,\mathfrak K$: given truth-functional relations between $\mathfrak S_1,\dots,\mathfrak S_n$ (p. 11).

## 2. Claims and proofs

**Theorem 1 (sufficient connectives), p. 9 r03-r13.** Each of {v, negation}, {&, negation}, {->, negation} and the stroke alone suffices.
1. &, v, negation suffice: disjunctive normal form, p. 8 [text r04].
2. $A\lor B=\overline{\overline A\&\overline B}$, $A\&B=\overline{\overline A\lor\overline B}$, $A\lor B=\overline A\to B$ [text r05-r07]; so the three pairs suffice [text r08].
3. $\overline A=A|A$, $A\&B=(A|B)|(A|B)$, $A\lor B=(A|A)|(B|B)$, $A\to B=A|(B|B)$ [text r10-r13]; each by $X|Y=\overline X\lor\overline Y$ [rec].

**Theorem 2 (decision), p. 9 r01-r02, r14-r17.** One can decide whether an expression is always true and whether two expressions give the same truth function.
1. Conjunctive normal form; always true iff each conjunct contains a variable and its negation [rec; the page only announces the method].
2. Missing variables are supplied by $B\lor\overline B$ conjoined to a conjunction [rec from r14], or by $C\&\overline C$ disjoined to a disjunction [text p. 10 r12-r13].
3. The terms of the distinguished form are determined by the truth function, so equal functions have equal forms [rec].

**Contraposition and three identical formulas, p. 10 r06-r09.**
$A\to B=\overline B\to\overline A$. Since $A\&B\to A$ is identically true, *so is* $\overline A\to\overline A\lor\overline B$, and so is $A\to A\lor B$. The double "also" is essential and was lost in the transcription ("sowie"): Bernays does not list three formulas, he derives the disjunction laws from the conjunction law, a first instance of duality.

**Exercise, p. 10 r02-r05.** The two cycles of implications are the same function. Solution [rec]: both mean that A, B, C have equal values; or by the example of r11-r13, both have the same six terms (all but $A\lor B\lor C$ and $\overline A\lor\overline B\lor\overline C$).

**Theorem 3 (negation by complementary terms), p. 10 r14 - p. 11 r04.**
1. For each assignment exactly one elementary disjunction is false [rec].
2. So the conjunction of a set of them is false iff the conjunction of the remaining ones is true [rec]; dually for elementary conjunctions.
3. Example: $\overline{A\to B}=(A\lor B)\&(A\lor\overline B)\&(\overline A\lor\overline B)=A\&(\overline A\lor\overline B)=(A\&\overline A)\lor(A\&\overline B)=A\&\overline B$ [text r16-r19]. The disjunctive form gives $A\&\overline B$ at once [text p. 11 r02-r04].

**Remark (implication and dependence), p. 11 r08-r11.** From "if S and T, then U" follows that $\mathfrak S\&\mathfrak T\to\mathfrak U$ is true. Conversely the truth of this implication gives U whenever S and T are true, but no real hypothetical dependence [text].

**Theorem 4 (inference = identical formula), p. 11 r12 - p. 12 r21.** Let $\mathfrak A,\dots,\mathfrak K$ be given of $\mathfrak S_1,\dots,\mathfrak S_n$. $\mathfrak S_1$ follows purely logically, without regard to content, iff
$$\mathfrak A(A_1\dots A_n)\,\&\dots\&\,\mathfrak K(A_1\dots A_n)\to A_1$$
is identically true.
1. Let it follow. Then the implication with $\mathfrak S_1,\dots,\mathfrak S_n$ is true, whichever sentences are taken [text p. 12 r03-r06].
2. Every assignment of values is realised by suitable sentences [rec, unspoken]; so the formula with variables is identically true [text r06-r08].
3. Conversely let the formula be identically true [text r10]. If the falsity of $\mathfrak S_1$ were compatible with the relations, some combination of truth values with $\mathfrak S_1$ false would make $\mathfrak A,\dots,\mathfrak K$ true [text r10-r15].
4. Then the formula would be false for it, against the assumption [text r15-r16]. Hence $\mathfrak S_1$ is true.
5. The same holds for any consequent $\mathfrak C(A_1,\dots,A_n)$ [rec]. So every principle of inference about whole sentences is represented by an identical formula, and to each identical formula belongs a principle [text r17-r21].

In present terms: consequence by truth values coincides with validity of the implication. The step uses that the premisses are finite in number. "Purely logically" is explained by independence of content, not by derivability; no deductive system exists yet (it begins on p. 15). It is not a completeness theorem for a calculus.

## 3. Connections

Needed from before: definition of -> (pp. 5-6), distributive laws and normal forms (p. 7), fields (p. 8).
Used later: pp. 13-14 apply Theorem 4 to two proofs; p. 15 gives the coefficients of the conjunctive form and turns the theorem into a procedure (identical formula, substitution, schema); p. 30 takes the conjunctive form of a non-derivable formula; pp. 82-84 repeat the idea for finite domains; p. 90 has the analogue $\mathfrak A_1\&\dots\&\mathfrak A_k\to\mathfrak S$ for the predicate calculus.
Source: the first chapter of Hilbert and Ackermann (1928) in content and order (from memory). Theorem 4 with its two-way proof is worked out more explicitly than I recall it there.

## 4. Readings that matter for the mathematics

* p. 9 r02 *immer* added; r16 *Ausgezeichnete konjunktive Normalform* added.
* p. 10 r07 *wahr* (not war); r08, r13, r17 *also* (not sowie, sowohl, sowie); r09 formula $A\to A\lor B$ added; r12 $\overline A\lor B\lor(C\&\overline C)$ (not $\&(C\lor\overline C)$).
* p. 11 r08 S *und* T; r10 *dieses*; r14 last letter K; r19 *entnehmen* (not entlegen); r08, r09, r11 the consequent is probably $\mathfrak U$.
* p. 12 r13 no "falsch" after $\mathfrak S_2$; r15 only "$\mathfrak S_n$ ="; r19 *durch* added; r21 *für* and *darstellt* probable. The machine reading of the proof is otherwise confirmed.

## 5. Slips of the writer

p. 10 r14 "normal" for Normalform. p. 10 r12-r13 brackets left out (a closing bracket struck, the opening one never written). p. 12 r21 does not construe.

## 6. Open

* p. 12 r15.5, the verb after "den Wert wahr": meaning clear, word not. A cutting of *erteilen*, *hätten* or *geben* from another page would settle it.
* p. 12 r21, first word and construction: a reader of the shorthand should look at "Wenn/Dann ... für jede ... darstellt".
* p. 10 r07, the blot before "identisch": *ist* or a full stop.
* p. 11, letter U or A: a look at securely identified U's on pp. 17-19 would settle it.
