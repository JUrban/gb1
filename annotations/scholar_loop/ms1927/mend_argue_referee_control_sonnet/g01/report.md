# Referee report, item g01

**Verdict: stands, with a gap** (certainty 75).

## Statement
In part the page's. Page 116 claims a consistency proof; the reader proves only consistency relative to number theory with quantifiers and induction, and says so. Page 14 only says the separate system is possible. Page 52 is not proved. The order of page 116 (removal, difference function, kappa of page 97) is rendered correctly. I looked at the photographs of pages 14, 116, 117; pages 84-108 only as text.

## Doubtful steps
- **S2**: only 6) and 7) are on the cited rows; 1)-5) are on page 13.
- **S3**: checked by hand; correct. Easy halves are omitted.
- **S10**: says each contradiction of pages 39-41. The ordinal one (page 40) is not treated.
- **S12**: false as written. Axiom 6) on page 54 lacks "non-empty"; for the set whose one element is the null set there is no representative set in the digit model (J03). With the clause it holds (J04). The reader's K06 adds the clause silently; the reader should have said so.
- **S17/S18** (the one gap in the main argument): the reader writes that an epsilon is removed by turning B into (Ea)(Aa & Ba), and that parameters bound outside are admitted by page 93. Page 93 speaks of nesting; pages 94-96 treat no parameter or a free one. If a quantifier inside B binds the parameter, the replacement at the top is wrong: the provable (a)(a = eps_b(b=a)) becomes false (J05). **Closed** as follows: replace at each prime formula P containing the term, inside all binders, by (Ec)(K(c,u) & P(c)). Sol K holds with u free, so this is equivalent to (c)(K(c,u) -> P(c)); connective and quantifier rules and induction commute with it, and quantifier axioms with an epsilon term follow by instantiating the witness c (J06 on small cases).
- **S20**: the reader's five-line figure is a correct proof and line 1 does reduce to a false formula (J07). A list {0,1} repairs that figure; the second example defeats every finite list (J08).

## Left unsaid by the reader
Page 99 gives a direct consistency argument for a single epsilon, and page 117 (in the reader's folder) says several bring difficulties and names Ackermann. Neither is mentioned. This changes no verdict: page 116's route still rests on pages 91-92.

## Principles
Excluded middle, induction and consistency of the number theory are needed as stated. The bound-parameter translation above is the one unnamed need.

## Reader's programs
All 13 pass. Seven test less than their text says:
- K01, K02: one inclusion each.
- K03: the third formula is not the union of all representatives; sizes up to 3.
- K06: choice only without the null set.
- K07: "equal for equal extent" cannot fail.
- K08: the "induction step" is no induction; no parameters.
- K11: trivial arithmetic, no proof figure.

## My checks (checks/run_all.py, 10, all pass)
Rational-cut inclusions (J01, J02), choice in the digit model (J03, J04), bound parameters (J05, J06), the page 92 figures (J07, J08), the difference laws (J09), kappa (J10). All finite instances.

## Verdict word and table
"gap" is the right word. "fails as written" (R225), "stated, proof supplied by a reader" (R040) and "stated, tested only" (R106; only some paradoxes shown blocked) are acceptable.
