# Read forward from a warning to the proof

**Proposed, still open** on 59.04 is *[Achtung?] auf die Vermeidung von Kollisionen.* The best new [parallel](../../../edition/pages/p076.md) I see is *[achten?] auf Kollision der Variablen* on 76.20–21. The final word of the first warning has a close relative in the second. The openings resemble each other even though a search on the **whole** first sign prefers *Richtung*. There is still no labelled instance of *Achtung* in this comparison.

On 77 the payoff is different. The proof predicts what four symbols in the next sentence should mean. It also supplies a test of what an overwritten connective could have been. My prediction of three cancelled words failed.

[Earlier readings](../32-avoidance/README.md) · [judge](../../../reports/hertz_checks.md) · [prediction](prediction.md) · [revised test](locations.md) · [shapes and counterexamples](signs.json) · [private reader instructions](README.md#reproduce)

## Which piece of a word is diagnostic?

I knew the machine suggestions and had worked on the page before. I looked at the photographs before choosing the measurements. The worker's [second comparison](https://github.com/JUrban/gb1/commit/ec7d6fc) already singled out the contrasting initial strokes. My added evidence concerns **76**.

* Cover everything except the beginning. In the proposed *Richtung* on 17.13 the small descending stroke lands at the foot of the long upstroke. On 59 and 76 a level stroke meets it a little above the foot. For each ink column take the mean height with y increasing downwards. Fit a straight line through the first fifth of the columns. Slopes are **+1.053, −.040, −.046**, respectively. At both 15% and 25% only the latter two stay within .35 of horizontal.
* Uncover the tails. The long descent and left hook of 59 agree with 17. The end on 76 is short and turns right. From 59.04a the full *Richtung* ranks **3/33,762** on other pages, cosine .909. The proposed verb on 76 ranks **19**, cosine .859. In reverse 59 is only 1,599th from 76. A full-shape search would be a poor way to decide this initial.
* Read the next signs. The hook and slant after the verb on 76 cross the underline. I don't see a separate small loop for *die* there. Then an arch, two low ripples, a rising eye and a short end. Compare the last word on 59.04 and the margin of 58.19. The components for the first and third proposed words on 76 begin at x = 514 and 695. The inventory assigns part of the writing to the underline on the next row.

The proposed *Kollision* ranks **19/33,762** from the proposed *Kollisionen* on 59, cosine .897. This clears the revised top-50 criterion. My original within-row top-three test was useless because the inventory includes only three components there. From 58.19 the closest component among 33,788 on other pages is this very same word on 76, cosine .949. The match is reciprocal among 33,723. Second from 58 is the word on 59. These are related witnesses to a word family. They do not determine singular versus plural, the verb's inflection, or the opening noun. The two ranks of 19 come from different queries on the same selected pages. No significance calculation is warranted.

## Why write this remark here?

At [76.19 and 76.22](../../../annotations/align/p076.txt), Bernays moves a universal quantifier past an implication or a disjunction. In modern notation, compare

`∀x (A → B(x))` and `A → ∀x B(x)`.

This is safe when x is absent from the free variables of A. Let A(x) and B(x) both hold only at 0 on {0,1}, with the free x valued at 0. Now the left is true and the right false. [collision43.py](collision43.py) checks all 16 pairs of unary predicates. Three fail for ∀ and one for ∃, for each of → and ∨. None fails for constant A. The existential versions here are controls. I did not identify a written statement of the free-variable condition.

One page later there is a different danger in a related move. [77.03–07](../../../annotations/align/p077.txt) begins with an implication. Using modern quantifiers and explicit scopes gives

```text
03   (∀x ∃y B(x,y)) → (∃x ∀z C(x,z))
04   (∃x ∀y ¬B(x,y)) ∨ (∃x ∀z C(x,z))
06   (∃x ∀y ¬B(x,y)) ∨ (∃u ∀z C(u,z))
07   ∃x ∀y ∃u ∀z (¬B(x,y) ∨ C(u,z))
```

Two independent binders have the same name. Pulling them both outside unchanged would let the inner x capture the occurrences of the outer x. For example, with B equality on two elements and C always false, 03 is false. Under capture, for each y the inner x can be chosen different from y and the result becomes true. The photograph of 06 shows u in both places on the right. I see the change **between rows**. I cannot establish an overwritten x there. My [forecast for 05](page77.md) of *Kollision der Variablen* fails the shape test. In particular the middle diagonal looks wrong for the proposed small *der*. Leave the cancellation unresolved.

## Four blanks and two short strokes

The [machine sentence on 77.08–09](../../../edition/pages/p077.md) mentions freedom of order, with the continuation *es ist nur nötig, dass ¤ vor ¤ und dass ¤ vor ¤ steht.* The alignment already lists the symbols. I [predicted](orders.md) the required dependencies and the count of six before inspecting that row on the photograph. I read **(Ex) vor (y) und dass (Eu) vor (z) steht.** I see the same long rising stroke ending in a little hook between the members of each pair. The two short intervening signs fit the proposed connective. The assignment of words uses the machine suggestion. The symbols were already known. The check concerns the mixed reading.

For nonempty domains, the next quantifier from either disjunct can be pulled out whenever its variable is absent from the other disjunct. Apply that rule successively. The allowed orders are all interleavings preserving x before y and u before z. Exactly six result.

```text
xyuz   xuyz   xuzy   uxyz   uxzy   uzxy
```

Conversely, reversing even one pair can fail. To isolate x,y take C always false and B the equality relation on two elements. Every x has some y with B(x,y), yet every y has some x with ¬B(x,y). To isolate u,z take B always true and C equality. [prefix43.py](prefix43.py) enumerates all 256 pairs of binary predicates on {0,1}. For each order with one reversal it finds **18** disagreements, with two **32**. [prefix.json](prefix.json) gives the first counterexample for each, using bit `2*x+y` for a predicate at (x,y). The derivation above is why each surviving order works on larger domains too.

## Why can he go back to just one x?

On 77.11–12 there is a second route. Existential quantification distributes over disjunction, so we can write `∃x ((∀y ¬B(x,y)) ∨ (∀z C(x,z)))`. For fixed x this gives the same truth value as moving y and z outside the disjunction. If neither universal holds, choose one counterexample for each and use that pair together. Thus the single-x line

`∃x ∀y ∀z (¬B(x,y) ∨ C(x,z))`

is correct. This also follows the distribution rule written on **76.27**. The manuscript has a ∨ above a cancelled arrow on 77.12, with the negation over B retained. Keeping the arrow **and** the negation changes 90 of the 256 truth values. Changing ∨ to ∧ changes 144. The subsequent suggestion about reintroducing implication makes sense if one removes the negation, since `¬B ∨ C` equals `B → C`. An implication alone is not the error.

**For the next reader.** On a mixed line, extract the order constraints before filling the blanks. Record a counterexample for every competing reading the argument would exclude. Then show the ink, including any cancellation. An eliminated reading can still be what Bernays initially wrote. The failed prediction on 05 and the arrow on 12 are reasons to keep the mathematical reconstruction and visible text in separate fields.
