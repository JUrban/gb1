# Pages 55-58: a formal proof in the theory of betweenness, and the step to bound variables

**In short.** Bernays shows by an example what the calculus with free individual variables can do: he takes Huntington's axioms for "between", simplifies them, and derives a theorem line by line. He then shows by reading three simple formulas what free variables cannot express, and introduces bound variables, the universal quantifier, its axiom and its schema.

"Text" marks what is written, "reconstruction" what I supply. German letters are written here as **A**, **B**, **U**, **V**.

## 1. The axioms (p. 55, text)

Zw(a,b,c): b is between a and c.

* (A) Zw(a,b,c) → Zw(c,b,a)
* (B) a,b,c distinct → one of the six orders holds
* (C) a,b,c distinct → (Zw(a,b,c) → ¬Zw(a,c,b))
* (D) Zw(a,b,c) → a,b,c distinct
* (9) a,b,c,d distinct → {Zw(a,b,c) → (Zw(a,b,d) ∨ Zw(d,b,c))}
* Equality: a=a; a=b → (a=c → b=c); a=b → (Zw(a,c,d) → Zw(b,c,d)); a=b → (Zw(c,a,d) → Zw(c,b,d))

Simplified:

* (B') a,b,c distinct → Zw(b,a,c) ∨ Zw(c,b,a) ∨ Zw(a,c,b)
* (C') Zw(a,b,c) → ¬Zw(a,c,b)
* (D') ¬Zw(a,b,a)
* (9') a≠d & b≠d & c≠d → {Zw(a,b,c) → (Zw(a,b,d) ∨ Zw(d,b,c))}

The page does not prove that the systems are equivalent. They are (reconstruction):

1. (B)↔(B') by (A).
2. (C') from (C), since (D) supplies the hypothesis; (C) from (C') trivially.
3. (D') from (D) with c:=a.
4. (D) from (A), (C'), (D') and equality: a≠c by (D'); (C') with c:=b gives ¬Zw(a,b,b), hence b≠c; (A) gives ¬Zw(b,b,a), hence a≠b.
5. (9') from (9), since (D) supplies a≠b, b≠c, a≠c; the converse is trivial.

Replacement in the third place of Zw is not listed; it follows from the first place by (A).

## 2. The theorem (pp. 56-57)

**Zw(a,b,c) & Zw(b,a,d) → Zw(c,a,d).** If c, b, a and b, a, d are each in this order, then a lies between c and d.

| step | formula | reason | rows |
|---|---|---|---|
| 1 | Zw(a,b,c) → Zw(c,b,a) | (A) | 56.2 |
| 2 | Zw(b,a,d) → Zw(d,a,b) | (A) | 56.3 |
| 3 | c=d → (Zw(c,b,a) → Zw(d,b,a)) | equality | 56.10 |
| 4 | Zw(d,b,a) → ¬Zw(d,a,b) | (C') | 56.12 |
| 5 | c=d & Zw(c,b,a) → Zw(d,b,a) | 3, importation | 56.13 |
| 6 | c=d & Zw(c,b,a) → ¬Zw(d,a,b) | 5, 4, chain | 56.15 |
| 7 | Zw(d,a,b) → c≠d ∨ ¬Zw(c,b,a) | 6, contraposition | 56.16 |
| 8 | Zw(d,a,b) → (Zw(c,b,a) → c≠d) | 7 | 56.17 |
| 9 | Zw(c,b,a) & Zw(d,a,b) → c≠d | 8, importation | 56.18, announced 56.5 |
| 10 | Zw(a,b,c) & Zw(b,a,d) → c≠d | 1, 2, 9 | 56.7 |
| 11 | Zw(a,b,c) & Zw(b,a,d) → all six inequalities | (D) twice, 10 | 56.20-21 |
| 12 | Zw(a,b,c) → ¬Zw(b,a,c) | 1, (C'), (A) contraposed; "durch Kettenschluss" | 56.22, 24 |
| 13 | a≠b & ... & Zw(b,a,d) → Zw(b,a,c) ∨ Zw(c,a,d) | (9), renamed | 57.1-2, 56.19 |
| 14 | a≠b & ... & Zw(b,a,d) & ¬Zw(b,a,c) → Zw(c,a,d) | 13 | 57.3 |
| 15 | Zw(a,b,c) & Zw(b,a,d) → Zw(c,a,d) | 11, 12, 14; "durch den Syllogismus" | 57.4-5 |

The formulas are text; the reasons in steps 1-11, 13 and 14 are mostly mine. The text names (9) with a renaming, the chain in 12 and the syllogism in 15. Every step holds.

What carries the proof is step 10. Axiom (9) needs four distinct points; five inequalities come from (D), but c≠d has to be proved, and that uses equality and (C'). Axiom (B) is not used. A machine check of all relations on four points that satisfy (A) and (D) finds no counterexample to the theorem from (C') and (9); it does find some when (9) is replaced by (B), and when (C') is replaced by (B).

"Syllogismus" in step 15 is exact: it is Hertz's rule from p. 31, in which several lower sentences together feed one upper sentence. Step 12 is a plain chain and is called so.

## 3. Formula variables again (p. 57)

The proof used no formula variables. To state the *logical laws* of the domain he brings back A, A(a), A(a,b) as different variables (reference to p. 52). The gain: the equality axioms become a=a and a=b → (A(a) → A(b)). The three special ones come back by substitution; a "neutral" variable r marks the argument place:

* A(r): r=c; A(r): Zw(r,c,d); A(r): Zw(c,r,d).

## 4. What free variables cannot say (p. 58)

A free variable is read universally in front of the whole formula. The text reads three forms:

* **A**(a) → **B**, a not in **B**: if **A**(a) for any one a, then **B**. That is (Ex)**A**(x) → **B**.
* **A**(a) → **B**(a): if **A**(a) for an a, then *for the same* a also **B**(a).
* ¬**A**(a): for no a is **A**(a).

So three things are missing, and the opening sentence names them: the particular judgment, the universal judgment *in the antecedent*, and the *negated* universal judgment. The transcription lacks the words "im" and "negierte" and has "doch" for "noch"; the ink has them, and only with them does the sentence agree with the three examples.

## 5. The universal quantifier (p. 58)

* We need a variable that admits no substitution: a bound variable.
* Rule: **A**(a), when it stands by itself, may be replaced by (x)**A**(x), and conversely. The restriction is needed: inside a formula the two are not interchangeable. This is the later distinction between deduktionsgleich and überführbar (pp. 71-72).
* Axiom, by analogy with A & B → A: (x)A(x) → A(a).
* Schema: from **A** → **B**(a) to **A** → (x)**B**(x). The analogy to the schema of conjunction (p. 40) is mine.
* With two antecedents: **U** → (**V** → **B**(a)); **U** & **V** → **B**(a); **U** & **V** → (x)**B**(x); **U** → (**V** → (x)**B**(x)).
* From **A**(a) → **B**(a) one derives (x)**A**(x) → (x)**B**(x). Reconstruction: (x)**A**(x) → **A**(a); chain: (x)**A**(x) → **B**(a); schema.

The condition of the schema (a only at the argument place) is not on this page; it is on pp. 60 and 63. The margin notes the wider notion of formula and the avoidance of collisions, with a reference to p. 59. There he derives the rule **A**(a) / (x)**A**(x) from the schema by putting A ∨ ¬A in front.

## 6. Sources and departures

The axioms are Huntington's A-D and 9 (1924), the theorem is, up to names and symmetry, postulate 1 of the older lists of Huntington and Kline (1917). I give this from memory. Bernays adds the equality axioms and the primed forms; whether the primed forms are his own I cannot say. The rules for the quantifier are those of Hilbert and Ackermann 1928.

## 7. Slips and open places

* 56.19 names only the exchange of c and d; a and b are exchanged too.
* 58.24 has **U** → **V** → **B**(a) without brackets. 58.8 has **A**a without brackets.
* 55.3: the word after b ("liegt"?) is not secured. Another place with "liegt zwischen" would settle it.
* 55.10: a loop exchanges c≠d and a≠c; whether the edition should carry it out is a question of its rules.
* 58.14: "Einsetzen" or "Einsetzung" before "Regel". The sense asks for replacing; the ink has the short form.
* 58.21: "da" or "daraus" before "ableiten".
