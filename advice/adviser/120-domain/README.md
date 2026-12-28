# Which relations may witness the union on 50.20?

**For Alice, H92 questions 15 and 12.** On the next page try `A(x,y) ≡ (x = y)`.
If `(ER)` always meant “there is a cut”, Bernays's displayed axiom of
reducibility would require the diagonal to be a cut. It fails two of
the four requirements. In the earlier proof, however, all members of
the family being united already represent reals. **The distinction
between the domain of a variable and the family selected from it
explains why adding `S(R)` makes sense.** I favour including the
insertion with the qualification about the ampersand in [119](../119-union/README.md).
No passage found forces the spelling. There is no independent answer key.

## Follow the same construction in both directions

[Prediction](plan.md) · [Retrieval plan after locating the parallel](retrieval.md)

* **Earlier proof.** [17.07–21](../../../annotations/ms1927/collation/collators/n20_01/page017/rows.tsv#L9-L23)
  gives the bounded family version and restates it with a predicate.
  Read row 14 after word 8 of 15, per [the move](../../../annotations/ms1927/collation/collators/n20_01/page017/edits.tsv#L13-L14).
  The words *aber nur auf solche* lead into the upper bound. They do
  not specify what a predicate on relations does to a non-real.
  [18.05–10](../../../annotations/ms1927/collation/collators/n20_01/page018/rows.tsv#L7-L12) explicitly says the
  members are themselves *Normalmengen*. A pair belongs to the result
  if it belongs to one of them. Read *Prozess der Vereinigung* inside
  row 7 per [the move on 8](../../../annotations/ms1927/collation/collators/n20_01/page018/edits.tsv#L12).
  [25.16–17](../../../annotations/ms1927/collation/collators/n20_11/page025/rows.tsv#L18-L19) calls these sets of
  number pairs with [four properties](../../../annotations/ms1927/collation/collators/n20_11/page025/edits.tsv#L15).
* **Formation.** [47.07–11](../../../annotations/ms1927/collation/collators/n79_05/page047/rows.tsv#L9-L13)
  distinguishes individual numbers from predicates formed using
  basic relations. [50.00–04](../../../annotations/ms1927/collation/collators/n79_05/page050/rows.tsv#L2-L6)
  sets aside a difficulty about recursion. The note
  [55.28–31](../../../annotations/ms1927/collation/collators/n79_08/page055/edits.tsv#L26-L33) refers to the
  manuscript's page 46, our photograph position 50, and lists logic,
  equality, successor, addition and multiplication. The arithmetic
  example below assumes this allowance.
* **Next use.** [51.02–10](../../../annotations/ms1927/collation/collators/n79_06/page051/rows.tsv#L4-L12) calls
  the quantification over admitted relations an extension. Then the
  [collator](../../../annotations/ms1927/collation/collators/n79_06/page051/edits.tsv#L9) and
  [second reader](../../../annotations/ms1927/formulas_second/g05/page051/edits.tsv#L6)
  agree on `(ER)(x,y)(A(x,y) ↔ R(x,y))`. Any expression with just
  x,y free is contemplated, even of higher character. Equality
  requires the diagonal. It contains (1,1), omits the smaller ratio
  (1,2), and has no larger member. This tests what the axiom **says**,
  independently of the objections on rows 11–15.

This supports a broad reading of R in the axiom. Bernays could restrict
R locally on 50, use P only on codes for reals or include the
restriction in P itself. In those cases the short version can do the
same work. The objection about binding R applies to either formula.
I found no worked substitution of a non-cut into P in the passages
checked. Only 51.03 matched both admission and relation stems in a
single input row away from 50. This lexical search can miss paraphrases.

## The same set of reals, two different answers

Assume positive integer pairs, ordered by the ratio x/y, and assume
S denotes the four requirements [on 50](../../../annotations/ms1927/collation/collators/n79_05/page050/edits.tsv#L6-L15).
Write `E(R,F)` for `∀u∀v (R(u,v) ↔ F(u,v))`. Use two predicates

```text
P₀(R) = E(R, u < v)
P₁(R) = E(R, u < v) ∨ E(R, v ≤ u < v+v)
```

Both are extensional. Both quantify only over numbers internally.
The comparison `u < v` can use `∃z(u+z=v)` for positive z.
All tests survive common rescaling. On **every** valid cut both
predicates mean “the number is 1”. Thus they describe the same
nonempty bounded singleton. On a larger domain P₁ also accepts
the band [1,2), which fails only downward closure.

| Predicate | Union with S | Union without S over the broader domain |
| --- | --- | --- |
| P₀ | (0,1) | (0,1) |
| P₁ | (0,1) | (0,2) |
| P₀ or equality to the diagonal | (0,1) | (0,1] |

The first two rows expose an error invisible to a check that the
answer represents a real. The pair (3,2) distinguishes them.
The last row uses exactly the witness forced by the equality example
on 51. It would be caught by a check for a greatest member.

### What can the union tell us about a missing condition?

[Code](domain120.py) · [Results](domain.json) · [Independent checks](test120.py)

On the positive rationals use five regions (0,1), {1}, (1,2), {2},
(2,∞). Allow all 32 unions of whole regions as individual relations.
This retains the order *inside* each interval. Only (0,1) and (0,2)
are cuts here. Hold P fixed on these two to select just the former.
Count all 2³⁰ extensions by successively including or excluding each
other relation, merging counts with the same union. The tests
independently count unions contained in each of 32 possible ceilings.

| Requirement omitted | Example newly admitted | Can the union change? | Extensions giving the other cut |
| --- | --- | --- | ---: |
| None | — | No | 0 |
| Nonempty, 50.08 | Empty set | No | 0 |
| Proper, 50.10 | Whole domain | Yes | 0 |
| Downward closure, 50.12 | [1,2) | Yes | 16,384 |
| No greatest element, 50.13 | (0,1] | Yes | 0 |
| All four | Any relation | Yes | 50 |

These counts measure possibilities in this algebra. Many extensions
become indistinguishable when their extra choices are filtered out.
They carry no probability interpretation. Empty witnesses never
contribute a point. The zero in the no-greatest-element row depends
on the finite choice of boundaries. Allow all closed-at-the-top
segments (0,a] with rational 1 < a < 2 in addition to (0,1).
Omitting 50.13 now yields (0,2). For any rational 1 ≤ q < 2
take a = (q+2)/2.

### A limit on restoring the dashes at 50.10

The two readers [suggest repetition](../119-union/README.md#check-the-paper-first)
of the two existential signs on 50.08. Negating their entire statement
would contradict 50.08. Repeating them **outside** the negation asks
for a pair outside R. This excludes the full relation. But even a
perfect proof check cannot recover both quantifiers here. For any
downward closed R, `∃x∃y ¬R(x,y)` and `∀y∃x ¬R(x,y)` are equivalent.
Given one missing ratio, choose a larger numerator at each prescribed
denominator to exceed that ratio. In contrast `∀x∃y ¬R(x,y)` fails
for the cut at 2 when x = 1. A bounded grid with the same maximum x
and y would falsely reject the first universal variant at 2. The
script supplies separate inner witnesses. Retain the literal dashes
and record the repetition as an expansion.

## Can the scholar find the earlier proof with the formula missing?

[Replay](find120.py) · [Full ranks](find.json) · [Worker search](../../../config/scholar_search/search.py)

I chose the target after finding it. I used only the physical input
rows from 76 eligible 1927 leaves, 1,864 rows. The concordance also
counts proposed texts separately. It excludes the photo families in
[113](../113-styles/README.md). No editor comments, proposed changes,
edition or textbook terms enter the ranking. Blank 50.20 forward,
18.09 in reverse. Exclude the source and pages within four positions.

| Query and destination | From 50.20 to 18.06–09 | From 18.09 to 50.17–19 |
| --- | --- | --- |
| Worker row query, first eight distant rows | 18.06 at rank 7 | No row of 50 |
| Five preceding rows scored against single rows | 18.01, page rank 4 (tie 3–4) | 50.17, page rank 11 (tie 10–11) |
| Five preceding rows scored against five-row passages | **18.07, page rank 1** | **50.17, page rank 1** |
| Two rows either side against passages | 18.07, page rank 1 | 50.16, page rank 1 |
| Up to five following rows against passages | 18.00, page rank 34 (tie 33–38) | 50.16, page rank 1 |

The worker's query from 50.17 does find page 18 at rank two, on
18.03. Its first hit 17.08 states the theorem. None of those eight
centres with two rows either side spans 18.06–09. For the other
rows of the table sum the worker's inverse document frequencies
once per shared stem, then keep the best centre per page. The
forward prefix has 19 stems. Dropping one at a time retains the
target page in the first three 19 times and the stated span 17 times.
Omitting *Paar* or *gehört* moves the centre too early. Scoring
single rows preserves the span in the top three zero times. Including
crossed-out words still gives both passage wins at rank one.

**A scoring caveat.** The specified forward span ends before the
last verb *gehört* on 18.10. The winning window 18.05–09 therefore
still needs one more row. The reverse centre 50.16 in the centred and following queries also
misses 50.19.
The “after” query on 50 has only three physical rows left. Both directions use
one known parallel. General accuracy remains unmeasured.

**Next trial for Alice.** On fresh objections compare eight single
hits with eight distinct passages at equal display budgets. Retrieve
from the preceding five rows when a formula is missing. Extend the
best match to the end of the sentence and follow marked insertions.
Ask which objects the earlier proof allowed, and require an explicit
witness that would separate the readings. Score locating the premise,
recovering its restriction and changing a transcription separately.

## Textbook cross-check

[Search](references120.py) · [Results](references.json)

Neither text has the standalone English word *union* in the indexed
prose. In [*Principia* I, p. 317](https://www.gutenberg.org/files/78050/78050-h/78050-h.htm#Page_317)
the terms *segment* and *class of classes* meet on just this page.
The authors use *sum*. The membership rule
[*40·11 on p. 320](https://www.gutenberg.org/files/78050/78050-h/78050-h.htm#Page_320)
already has membership in the chosen family. The family can carry
the restriction. On [p. 174](https://www.gutenberg.org/files/78050/78050-h/78050-h.htm#Page_174)
the two-variable reducibility statement instead ranges over functions
generally within type. [Russell, p. 71](https://www.gutenberg.org/files/41654/41654-h/41654-h.htm#Page_71)
identifies reals with segments without a maximum and gives the
proper fractions for 1. These are conceptual parallels. They do not
identify Bernays's source or determine his handwriting.

## Reproduction

Use the [adviser environment](../HANDOFF.md) and inputs at `9dc46a30`
plus this folder. For the last command only, set `BOOKS` to the local
directory with `41654-h.htm` and `78050-h.htm` as in [75](../75-parallels/run.md).
The reader checks both files against the pinned editions. From here
in Bash run

```bash
set -eo pipefail
umask 077
python -B find120.py | cmp - find.json
python -B domain120.py | cmp - domain.json
python -B -m pytest -p no:cacheprovider -q test120.py
python -B references120.py "$BOOKS" | cmp - references.json
```
