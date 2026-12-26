# Proofs and rules of pages 63, 65, 66, 67, with their ledger lines

Notation: r is a hole that marks the argument place, B(a) = B[r:=a]. "Sound" = no violation in 300 random cases over all structures of 1 and 2 things with one unary and one binary predicate: evidence, not a proof.

## 1. Page 63: the system
1. Detachment, A and A -> B give B (r04-r05): L01. As transcribed there is no conclusion; the ink has it.
2. Ax A(x) -> A(a), A(a) -> Ex A(x) (r07): L02.
3. A -> B(a) / A -> Ax B(x); B(a) -> A / Ex B(x) -> A (r08-r09): L03, L04.
4. a only at the marked place or places (r10-r11): L05. The condition cannot be dropped.
5. x not in B(a) is not said in r10; it follows from the formula concept r21: L06, L09.
6. Substitution (r13-r15): L07, L08. The neutral variable (r16): L10, not checkable.

Verdict: *complete with the changes of L01, L03*. Renaming is missing here and is not derivable from these rules read literally with the letter x (L55); it is a rule of page 59.

## 2. Page 65: propositional rules
* Part I, replacement in both directions: L11-L28 for the single equivalences, L29 for replacement inside any formula (contexts of depth 1 and 2).
* Part II, one direction only: adding (L30), the same member on both sides (L31-L33), dropping conjunction members (L34, which confirms his restriction to the consequent).

Verdict: *complete with the change of L22* (a bracket). He gives no proofs here; it is a recapitulation, and every item is correct.

## 3. Page 66, r02-r06: several premises
Conjunction L35, disjunction L36 (only named), chain inference L37, equivalences L38 (transcribed order) and L39 (order of the ink). Both orders are valid; only the ink decides for A ~ B, A ~ C; B ~ C.

Verdict: *complete as read*.

## 4. Page 66, r08-r14: the initial formula with other letters
1. Substitution of b for a (r11-r13): L40.
2. Renaming x to y (r13-r14): L41, L42. It gives A(b), not the transcribed A(c).

Verdict: *complete with the change of L41*.

## 5. Theorem, page 66 r15-r25, ended on page 62
**If b stands in A -> B(b) only at the argument place and y does not occur in B(b), then from A -> B(b) follows A -> Ay B(y).**
1. Hypothesis on b (r15): L43, L44. It is untranscribed; without it the theorem is false.
2. Hypothesis on y (r16-r17): L46. Needed.
3. Put a new c for a, if a occurs (r16, r18): L45. Needed, and c must be new.
4. Put a for b: A* -> B*(a) (r19-r20): L47.
5. a stands only at the argument place (r21): L48.
6. Cancelled: A* -> Ax B*(x) at once (r22): L49. Fails as soon as x is bound in B*; the cancellation is right.
7. Exchange x and y inside B*(a) (r23-r24): L50, L51. The unread formula must be B*(a); taken in the whole row, A* would change too.
8. Then x does not occur in it (r24): L52. The paper says "dann kommt x in B*" and stops: slip.
9. Schema: A* -> Ax B**(x) (r25): L53.
10. Page 62: a back for c, x and y exchanged: A -> Ay B(y); likewise for the being-sign: L54.

Verdict: *complete with the changes of L43, L50*; at step 8 the sentence is unfinished on the paper, the step itself holds. The derivation was run sign for sign on 300 random pairs A, B, for both schemata.

## 6. Page 67: further rules
1. Several antecedents (r01-r03): L56, L57. Importation, schema, exportation (his proof is not on the page).
2. No antecedent: B(a) / Ax B(x) (r03-r06): L58, both conditions needed L59; with b, y (r07): L60. Proof by an identical antecedent, not on the page.
3. Ax A(x) / A(a) (r08-r10): L61, his proof L62.
4. A(a) / Ex A(x), no condition on a (r11-r12): L63, condition on x needed L64.
5. B -> A(a) / B -> Ex A(x) (r13-r14): L65, L64.
6. A(a) -> B / Ex A(x) -> B only under the sharper condition (r15-r17): L66.

Verdict: *complete with the change of L56*; the proofs of 1, 2 and 4 are left to the hearer.

## 7. Example, page 67 r18-r20
From A(a) -> A(a) (untranscribed; L71) one may take A(a) -> Ex A(x) (L67) and Ax A(x) -> A(a) (L68), but not Ex A(x) -> A(a) (L69) nor A(a) -> Ax A(x) (L70): both fail in a domain of two things.

Verdict: *complete as read*; the dual of rule 5, needed for the second formula, is not stated on the page.

## The lecture account
Nothing in `lecture/lecture.md` on these pages is contradicted. Two of its points gain support: the missing renaming rule (L55) and the need of the hypothesis of r15 (L43).
