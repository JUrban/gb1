# Study 191 · Can a parallel clause supply an unfamiliar 3?

Start at `88e9556a`, worker through H113 (`f99f1a49`).
[190](../190-margin/README.md) suggests varying the split of
the examples separately. Try a different role for the parallel.
Can the reader learn a digit for which it has no named example?

## Evidence available before reading

[86.04 and 86.05](../../../edition/pages/p086.md) look like two
transitivity clauses. In order the six digit positions in each
clause should be `ab bc ac`. For these two lines, suppose a, b, c
are a permutation of 1, 2, 3. On 86.09 the same pattern allows
a = c. Test it as a counterexample to requiring all three.
This is a development replay on known [boxes and working
readings](../162-count/matrix.tsv). The positions and template
are given. Do not impose their order or an inventory on a target.

Use [186's images](../186-locate/locate186.py) and average cosine
similarity in both gradient views. Use only 35.11 for 1 and
40.03a for 2. Assign the three roles by maximizing the sum of
similarities of each occurrence of 1 or 2 to its named example.
Every candidate leaves the same number of positions for 3.
Use **means within each role** so that holds in effect even when
a mark is hidden. Omit the overwritten first digit of 86.05
entirely in naming and in the examples. Treat ties within 1e-10
as open. Score 86.09 separately under the same assumption.
With one named 3 added from 35.13, compare forced permutations
with allowing all 27 triples including repeats.

## Transfer to other ink

Learn from 86.04 and read 86.05, then reverse. Also read
86.24 (23) from each, and all complete two-digit boxes over
1,2 on 83, 86 and 93 outside these two lines. Check for false
3s, whole pair hits and the 3s on all target positions. Hold
the overwritten pair out of whole-pair accuracy and show how
its left digit ranks separately. A margin cannot settle which
stroke was written last.

* Direct baseline with one external example of each digit.
* Use the inferred names from just 1 and 2. Compare each
  target digit to **all** the source examples of each name by
  mean similarity. Compare with names given by a reader and
  with a random naming averaged over the six permutations.
* Compare with preferring examples from the same position when
  available, borrowing all if none on that side. Also try
  adding only the inferred 3s to the original external 1 and 2.
* As in 190 use the minimum-ink cut, then separate components
  if available on sources only, targets only, and both. Also
  vary only the denominator used for naming over all eight
  choices on 40. Report directions and repeated trials separately.

I expect both source names to be right with only two references,
the pooled reader to recognize at least four of the five different
3s (require both readings on 86.24), and at most two false 3s
per 42 negative digits per source. Compare against the direct
reader across **all** pairs. Count errors on intact controls
even when sharing helps recognize a 3. No changes to the edition
or benchmark.
