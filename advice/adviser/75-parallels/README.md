# When the proof stops, find where the lecturer uses the rule

**A trial on Bernays's 1929/30 logic lecture.** The most useful search started on p. 97, skipped forward one page to a worked example, and went back 24 pages from there to the rule that explained it. A textbook supplied both the rule and a warning about the nearest wrong version. The original scholar had already made the mathematical connection. Now a reader can get the evidence while the question is still open.

[Run it offline](run.md) · [Plan before ranking](plan.md) · [All measured ranks and checks](results.txt) · [Worker's H62 report](../../../reports/scholar_loop.md)

## Why one existence sign on 97?

The [reader's fifth log entry](../../../annotations/scholar_loop/ms2930/units/c23/page097/loop.tsv) asks why r20 needs just one existential quantifier. A literal search of the question and nearby rows misses the reader's reference even in its first ten pages. Here is what the follow-up does.

1. **Look ahead for the transformation.** On [98 r03–04](../../../edition/pages/p098.md), two existential signs in a disjunction become one. Abbreviate the two branches by A and B. Ask the manuscript for the shape `(Ex) A(x) ∨ (Ex) B(x)`. The first hit is [74](../../../edition/pages/p074.md), the second [76](../../../edition/pages/p076.md). On 74, r26 and r30 supply opposite implications. Row 34 explicitly warns about the wrong pairings. On 76 r27 the rule is compact.
2. **Look for the contrast in a book.** The plain text search misses the decisive display. A second pass over the typeset formulas in [Whitehead and Russell, *Principia Mathematica* I](https://www.gutenberg.org/files/78050/78050-h/78050-h.htm#Page_154) finds ✱10·42 on p. 154. The authors contrast it on [p. 155](https://www.gutenberg.org/files/78050/78050-h/78050-h.htm#Page_155) with ✱10·5, whose converse fails. The recognizer reads the symbols, including the direction of implication. It has no proposition or page numbers built in.

| Operation | May we combine two binders into one and reverse the step? | Printed proposition |
|---|---|---|
| ∃ with **or** | Yes. A witness for either branch suffices. | ✱10·42 |
| ∃ with **and** | Only the split is always safe. The branches may need different witnesses. | ✱10·5 |
| ∀ with **and** | Yes. Both hold everywhere. | ✱10·22 |
| ∀ with **or** | Only the merge is always safe. Different alternatives can hold at different points. | ✱10·41 |

For the two failures, take two objects and let each predicate hold on a different singleton. These contrasts also tell us what scope to look for on [115 r05–07](../../../edition/pages/p115.md). The objection about a malformed right side on 115 returned 74 r03–06 first, including the correctly scoped conjunction. Check the original brackets and the types of the variables before suggesting any repair.

3. **Try to break the reading.** On nonempty domains the relevant step of 98 is

   `(∃y A(y)) ∨ (∀x C(x)) ∨ (∃y B(y))   ⇔   ∀x ∃y [C(x) ∨ A(y) ∨ B(y)]`.

   If either existential holds, its witness works everywhere. Otherwise the right side requires C everywhere. This explains the single sign where the existential branches are disjoined. It gives no license to combine arbitrary alternating prefixes.

   [Finite check](scope75.py) over all triples of unary predicates on domains of size 1 through 4, 4,680 cases. The actual syllogism in 98 r02–04 is always true, so a vacuous replacement would pass. Freeing A, B and C from the syllogism gives 26 false instances. The merge still has zero discrepancies. Replacing the inner A-or-B by A-and-B gives 1,408 discrepancies. Reversing the outer quantifier order **also** has zero discrepancies here because the variables separate. These checks cannot decide that order from meaning.

The look-ahead rule was designed **after** seeing this miss. It fires at seven stops pointing to just two row pairs. One pair, 93 r20–21, changes a quantifier by negation. It is a false lead. The other pair recurs for six different questions, some about wording alone. Count this as one useful example. Several important formulas here are provisional machine readings.

## Other stops where returning to the sources helps

* **A missing rule, 79 r16.** The bare row says “6)”. The question contrasts *Bindung* with *Bildung*. The first hit, [115 r07](../../../edition/pages/p115.md), has *Bildung der Negation*. The same list uses *Bindung* for free variables at r02. The neighbouring topics of distribution and normal form agree across both lists. This supports the reader's choice, with a machine reading as witness. It cannot fill all the empty numbered lines by itself.
* **Which earlier lemma, 115 r17?** The initial results table already suggested Skolem, so drop the table hint. Searching only the g07 question still gives [98 r08](../../../edition/pages/p098.md), where the lemma is named, then [95 r06–12](../../../edition/pages/p095.md), where the formula follows the heading. The [worker's argument](../../../annotations/scholar_loop/ms2930/argue/g07/answer.md) tests it against the continuation on 116. That evidence supports the mathematical referent. It leaves the precise adjective and the separate ambiguity on 101 to other evidence.
* **Infinity, 121 and 124.** The g02 book results start with [Russell p. 87](https://www.gutenberg.org/files/41654/41654-h/41654-h.htm#Page_87) and [Dedekind §64](https://www.gutenberg.org/ebooks/21016). Following Russell's “multiplicative axiom” leads to [pp. 126–129](https://www.gutenberg.org/files/41654/41654-h/41654-h.htm#Page_126). Russell chooses finite subsets of increasing size, keeps fresh members, then chooses again. He explicitly restricts the needed choice to countably many classes on p. 128. This is a period analogue for the [reader's countable choice argument](../../../annotations/scholar_loop/ms2930/argue/g02/answer.md). Russell starts from non-inductiveness. Bernays's first definition uses an order with no maximal element. A sequence suffices for the reader's conclusion. Choosing a larger element simultaneously for **every** object is stronger, as the [referee observes at S11](../../../annotations/scholar_loop/ms2930/argue_referee_opus/g02/report.md).
* **The other direction.** Dedekind §72 extracts a chain from the injection, §89 defines less-than using the successor's chain. This directly fits [124 r20–23](../../../edition/pages/p124.md) and [125 r04–07](../../../edition/pages/p125.md). The definition orders the chain. For the entire domain, place every outsider below every chain element and leave outsiders incomparable. The result is irreflexive, transitive and has no maximal element. A fixed point outside the chain illustrates why blindly following the map everywhere fails. Keep this extension labelled as the reader's supplement.
* **A fresh variable, g05 S12.** The English step gets no manuscript hit. An added terminology query finds 52 r15 and [63 r13–16](../../../edition/pages/p063.md). Following *neutrale Variablen* reaches [57 r15–21](../../../edition/pages/p057.md), where changing the argument slot changes the substitution. Useful context for the referees' objection. A neutral argument slot alone does not establish their fresh-letter repair.
* **A misleading hit, g06.** Couturat §3 discusses independence as a desideratum. That does not show that every system admits an independent basis. The book results for g01 and g03 also gave me no satisfactory proof of the requested general theorems.

## How often did we get back to a real citation?

I replayed 641 recorded argument-to-ink objections on 119 public pages, the seven H62 questions and, after Alice published the tables at [5f80e9d0](https://github.com/JUrban/gb1/commit/5f80e9d0), 89 of 121 proof steps. The latter comprise 61 supplied steps and another 28 naming an implicit principle. These are **737 searches**, with considerable overlap. The original workers had access to the lecture. The change here is to retrieve specific passages on demand and add five historical books.

Only 27 objections gave a usable explicit reference to another page under the [planned rule](plan.md). Counts show how often the cited page appeared at or above the indicated rank. For the last column the reference is more than four page numbers away.

| How pages are chosen | First /27 | Top 3 /27 | Top 10 /27 | Distant top 10 /8 |
|---|---:|---:|---:|---:|
| Closest page numbers | 4 | **15** | **19** | 0 |
| Match the row and its neighbours | **9** | 11 | 16 | 3 |
| Match those rows plus the objection | 7 | 11 | 17 | **4** |
| Interleave all three, exploratory | 7 | 11 | 18 | 2 |

Keep adjacent pages visible and offer a separate search for distant evidence. A single merged list buried some good leads. An earlier reader's citation can be about a shorthand shape alone. Other pages can be equally useful. The sample is small, selected and already familiar. These counts do not measure reading accuracy, proof accuracy or a gain over an unaided scholar. The textbook follow-ups and translation additions are exploratory. No fresh language-model readers were run, and the edition, registered loop and benchmarks are unchanged.

**For Alice.** In a new trial, freeze each reader's first doubt, alternatives and proposed reason before showing anything. Randomize whole related passage groups between ordinary whole-lecture access, targeted manuscript retrieval, and the same retrieval plus books. Equalize time and the number of excerpts. Ask for the strongest counterexample and one specific ink prediction. Have fresh reviewers check the cited inference and, separately, any changed word against the crop. Count new correct readings, newly spoiled ones, unsupported claims attributed to Bernays and time per resolved gap. Keep related passages such as 74/76/97/98/115 together. The next test should include plausible wrong readings and pages with no relevant parallel.
