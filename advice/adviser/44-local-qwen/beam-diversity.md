# Which nine candidates should the short Qwen reader see?

[Fold 2](segments.md) has 217 word errors if an oracle chooses
the best displayed line and 199 if it can choose from the full
recogniser beam. Keep first, the number of options and the reader
budget in rows unchanged. Can we recover at least a third of that
gap by showing a more varied set?

## Registered before selecting new options

Use the identical 25 historical fold 2 pages, 334 eligible lines,
189 scored rows and 1,093 words of the previous study. No access
to other folds, notebooks, held-out tests or new Qwen answers.
Select from first followed by distinct alternatives using the
original punctuation-insensitive deduplication in recogniser
order. Apply the established formula spacing repair to the variants
for word comparisons. Report how much of the 18-error gap is still
reachable after deduplication. No reference material in selection.

* **Top** keeps the original first nine, fewer if exhausted.
* **Cover**, the primary proposal, keeps the first five and
  greedily adds up to four more. Represent a word in a line as
  a pair of its exact whitespace-delimited spelling and occurrence
  number within that line, starting at one. Give each pair a
  weight equal to the sum of reciprocal one-based candidate ranks
  containing that pair. At each step take the candidate with the
  greatest total weight of pairs still absent from the selected
  set. Ties go to the earlier original rank. Present the nine
  selected candidates in original rank order. This can spend slots
  on implausible words. It gives repeated alternatives some weight.
* **Spread**, a control, keeps the same five and takes the last
  member of each of four consecutive groups of the remaining list
  with boundaries at floor(j × remaining / 4). If there are at
  most nine choices use them all in each condition.

Seal the selected ranks for all three conditions before scoring.
For each, give minimum word errors and exact rows, reference-word
inventory deficits, best rank and original Qwen choice retention,
and gains and losses of row minima compared with Top. Include page
wins and losses. Report how many raw alternatives are displaced
on all eligible rows and how much text they contain. Prior Qwen
choices can be lost when a proposed list omits the line it picked.

To justify a subsequent reader trial require Cover to save at least
six net errors relative to Top, improve more pages than it worsens,
beat Spread by at least two errors, and leave the earlier Qwen
selection available on at least 95% of eligible rows. Do not select
an alternative from these outcomes. A success licenses a fresh
comparison on these development pages. It says nothing about the
effect on live notebook readings.
