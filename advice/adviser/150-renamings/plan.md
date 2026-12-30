# Study 150 · Can the scholar find a change of name without being told the row?

[149](../149-binders/README.md) used an explicit cue and two known
letters on 66. This replay searches the diplomatic rows of 1929/30.
The task is to select useful places to ask for letters, given prose
and the rest of the formula. No image scores or new labels. This
development corpus is familiar. Separate 66 as a known example.

## Freeze before counting cases

* Use the worker's `edition_rows` on pages 1–125 after excluding all
  six reserved photos, including their facing pages. Require balanced
  dollar signs. Read the German and math in block D, excluding notes,
  translations and all adviser materials. Keep the T layer (transcribed)
  separate from M (machine supplied) and mixed windows. The archived
  540-row machine comparison lacks 66.13. Test cue recovery separately
  on overlapping development rows if there are positives.
* Hide every lower-case Latin letter in math, except TeX commands.
  Skip math containing text commands or marked doubt for the primary
  comparison. Keep masks independent even when names repeat. Normalize
  whitespace and the arrow variants `\seq`, `\to` and `\rightarrow`.
* Look for a repeated formula on the same page up to three numbered
  rows ahead. Require at least two masked positions, and the same
  visible skeleton including operators and upper-case names. Give
  each later expression its nearest such predecessor. No matching on
  equality of the hidden letters. Check separately the subset with
  a single declaration followed by a unary application as in 149.
* In the intervening prose alone, look for forms of `umbenenn`,
  `umbenan` and `umzubenenn`. Also test a broader family including
  `einsetz`, `einzusetz`, `ersetz`, `ersätz`, `substitu` and `vertausch`.
  Compare the first stem set, the union and no cue requirement.
  Count cue rows even when the skeleton search cannot use them. Report
  the actual addresses and inspect any candidates outside 66.
* After selection count changed letter strings and changes explainable
  by a single injective mapping of old lower-case names to new ones.
  This is consistency of spelling across positions. It cannot by
  itself establish a legal substitution or the writer's intention.
  For the teaching use case check whether both declarations have
  different names and each agrees with its own argument.
* Independently count all direct unary pairs and test copying the
  declaration at its own argument vs always guessing x. Use the first
  such pair per expression for matching a **prefix** as a less strict
  alternative to a whole formula. Match by quantifier kind and predicate.
  Keep the same distance, nearest rule and cue test. Report direct
  pairs on pages outside 149's five positive pages (63, 66, 118, 122,
  123) separately, removing their entire photos. Give the number of
  distinct supporting photos, including for successes with non-x.
