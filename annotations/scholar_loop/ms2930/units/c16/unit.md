# Pages 63, 65, 66, 67: the predicate calculus set up, and its first derived rules

Rows are cited as page.row. [T] = said in the text, [R] = my reconstruction. Page 64 is held back.

## 1. The system (page 63) [T]
* Initial formulas: every identical formula of the propositional calculus (63.r03); (x)A(x) -> A(a) and A(a) -> (Ex)A(x) (63.r07).
* Rules: modus ponens (63.r04-05); **(U)** A -> B(a) / A -> (x)B(x); **(E)** B(a) -> A / (Ex)B(x) -> A (63.r08-09), where a occurs in the premise only at the marked place or places (63.r10-11); substitution for individual variables (by free variables or proper names) and for formula variables (63.r12-16).
* Formulas: prime formulas are A, A(a), ... and predicate symbols with arguments; closure under ->, &, v, bar, ~; and if A(a) is a formula without x, then (x)A(x) and (Ex)A(x) are formulas (63.r17-21).
The transcription prints the premises of (U) and (E) with B(x); the ink has B(a), and only that is a formula.
Not in the survey: renaming of bound variables, which page 59 states as a rule and page 66 uses.

## 2. Derived propositional rules (page 65, page 66 top) [T]
Sorted by strength, which is the point of the recapitulation:
* **I. Replacement** (both directions, inside any formula): laws for & and v, de Morgan, double negation, exchange of antecedents, importation and exportation, contraction A -> (A -> B), distribution of -> over & and v, definitions of -> and ~, contraposition, adding or dropping a true conjunct or a false disjunct. All the equivalences are correct (checked).
* **II. One premise, one direction**: add an antecedent or a disjunct; add the same conjunct, disjunct or antecedent on both sides of an implication; drop conjuncts in a whole formula or in a consequent.
* **III. Several premises**: A, B / A & B and its analogue for disjunction, also for more members; chain inference; A ~ B, A ~ C / B ~ C (66.r06, in the order of the ink).

## 3. Theorem: a and x are not special (page 66, ended on page 62)
Formulas: (x)A(x) -> A(b) by substitution, (y)A(y) -> A(b) by renaming (66.r11-14) [T].

**Claim.** If b occurs in A -> B(b) only at the argument place and y does not occur in B(b), then from A -> B(b) follows A -> (y)B(y).
1. A -> B(b). Hypothesis (66.r15-17) [T, r15 read from the ink].
2. Put a new free variable c for a, if a occurs (66.r16, r18) [T].
3. Put a for b: A* -> B*(a) (66.r19-20) [T].
4. a stands only at the argument place (66.r21) [T]: its old occurrences are now c.
5. Exchange the bound variables x and y within B*(a): A* -> B**(a) (66.r23-24) [T]. y was not in B*(a), so x is not in B**(a) [R; the sentence in the text breaks off after 'dann kommt x in B*'].
6. By (U): A* -> (x)B**(x) (66.r25) [T].
7. Put a for c again; exchange x and y inside (x)B**(x) (page 62) [T]: A -> (y)B(y).
He first wrote A* -> (x)B*(x) after step 4 and cancelled it (66.r22): that is correct only if x is foreign to B*(a). The cancelled row shows why step 5 exists. The same holds for (E) (page 62) [T, without proof]; the proof is the same with the sides exchanged [R].

## 4. Rules without and with the condition on a (page 67)
| rule | condition on a | condition on x | ground |
|---|---|---|---|
| A1 -> (A2 -> B(a)) / A1 -> (A2 -> (x)B(x)) (r01-03) | only at the place | x not in B(a) | importation, (U), exportation [R] |
| B(a) / (x)B(x) (r03-06) | only at the place | x not in B(a) | antecedent A v not-A added, (U), dropped [R, after page 59] |
| (x)A(x) / A(a) (r08-10) | none | - | initial formula, modus ponens [T] |
| A(a) / (Ex)A(x) (r11-12) | none | x not in A(a) | initial formula, modus ponens [R] |
| B -> A(a) / B -> (Ex)A(x) (r13-14) | none | x not in A(a) | chain inference [T] |
| A(a) -> B / (Ex)A(x) -> B (r15-17) | only at the place | x not in A(a) | this is (E) [R] |

Test case (r18-20): from A(a) -> A(a) one may take A(a) -> (Ex)A(x) and (x)A(x) -> A(a), but not (Ex)A(x) -> A(a) or A(a) -> (x)A(x) [T]. In the last two, a would stand on both sides of the premise. That they are not derivable [R]: they fail in a domain of two things of which one has the property, and derivable formulas hold in all finite domains (pages 83-84).

## 5. Dependence and use
From before: renaming (59), counterexample (60), chain inference and propositional rules (53-54), end of the proof (62). Later: page 69 prefixes all-signs by the rule B(a) / (x)B(x); pages 70-76 use the rules for transformations behind quantifiers; page 71 explains that (x)A(x) and A(a) are mutually derivable but not equivalent, which is the test case of page 67.

## 6. Relation to published work
System and conditions are those of Hilbert and Ackermann 1928, chapter III (from general knowledge, not checked against the book). Proving that other variables may take the place of a and x, with the detour over c, is more explicit than one would expect in a textbook; Hilbert and Bernays I, paragraph 4, later presents derived rules in the same spirit.

## 7. Slips and open places
* 66.r24: unfinished sentence; 'nicht ... vor' is missing in the ink.
* 66.r09: 'Zu den Ausschaltung' for 'Zur'.
* 63.r10: no word that x must not occur in B(a).
* 65.r18: the small sign before Ersetzung (die or für); harmless for the sense. A second clear example of each in this hand would settle it.
* 66.r16: the cancelled words to the right of the insertion are not read; 66.r21: cancelled 'so(mit) bekommen wir'.
* Page 64 might contain the missing renaming rule.
