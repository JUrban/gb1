# Study 138 · When a parallel can repeat or be absent

Freeze before scoring. [137](../137-hertz/README.md) used seven
axioms once each. Here use the two photographs of the syllogism
examples on 49 and 50–51 in reciprocal folds. All 57 binary formulas
from [132](../132-proof-bars/centres.txt) are targets once. I know
these pages and the reference. This is development work. Absence
means no identical ordered formula in the marked binary examples
on the other photograph. No claim about the rest of either leaf.

Supply centres, arity and operators. Hide both letters and both
negation bars in every target. No individual letter boxes, target
reading, hand proof links, given figure or existence assumptions.

1. Copy a formula with the same operator from the other photograph.
   Compare the sum of two letter similarities, either using each
   source occurrence at most once (maximum cardinality, then sum)
   or allowing reuse. Without a candidate return no match.
2. Reuse individual letters from either side of any source formula.
   Take the best visual match per site. Predict bars separately by
   [133](../133-joint/reader133.py) trained on that source photograph.
3. Find two-premise steps from long strokes as in 132. In each
   three-formula binary step maximize the sum of six letter scores
   requiring the three pairs to form a triangle on three distinct
   letters, in any orientation. Fall back to independent readings
   elsewhere. Then separately test requiring the predicted syllogism
   to be valid, choosing bars by summed log odds among consistent
   possibilities (132 semantics). Keep the visual bars if impossible.
   No constraints between steps. Check that triples are disjoint.

Use 133 offsets at half scale. Compare fixed 45 × 31 masks centred
on each offset, Gaussian blur σ 1.5, maximum cosine allowing relative
shifts up to 10 horizontally and 5 vertically in single pixels. Use
zero outside the masks. Round to millionths. Break ties in lexical
order except for the one-use assignment (SciPy on sorted keys).

Count exact ordered signed formulas, including by photograph and by
source multiplicity (0, 1, many). Also score exact retrieval or a
correct refusal if the formula is absent. Treat a proposed reading
outside the source catalogue as a refusal for this second task only.
Count false matches and missed parallels separately. Measure how many
one-use vs reuse disagreements flag a bad one-use decision.

I expect reuse to improve on one-use copying, and the proof reader
to beat unrestricted copying by at least five exact formulas with
at least three correct readings missing from the source. Check the
role of the ink by shuffling letter score vectors among target
positions within photograph, operator and side 200 times, keeping bar
evidence and geometry fixed. No change to the edition or benchmarks.
