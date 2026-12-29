# Study 137 · Read a Hertz derivation from the preceding page

Latest worker result through f99f1a49 is H113. Study 136 asked
which occurrence to recheck. Here use different development pages,
43 and 44. I have seen the images, both earlier readings, alignment
and the scholar's argument. Freeze the test before scoring.

* Give the solver the seven axioms in the two columns of 43.15–18
  in column order, the start on 43.21 and goal on 43.19. Supply the
  [locations](boxes.txt) of the seven live axiom uses on 44 and
  the proof layout. The first line is canceled. Treat 12 with 13
  and 15 with 16 as one expression each. Check the shared ink of
  the short and long row boxes against the other adjacent pairs
  in 44.01–17. Use the pinned rectangles at full resolution.
* Hide **all** letters of the seven uses and all intermediate
  conclusions on 44. Assign each axiom once. For a cut, replace
  the axiom's consequent in the current antecedent set by its
  antecedents. Leave the goal letter fixed. Model the four steps
  as blocks of 1, 1, 4 and 1 simultaneous replacements. As a
  sensitivity check apply those four cuts in written order. No
  constraints from target letter counts. Score axiom identities and
  intermediate antecedent sets at 05, 08 and 14. Report how many
  assignments work and how much is forced without any target ink.
* Nearest visual examples from 43 using the existing ink mask.
  Crop each side to its ink extent, resize to 64 by 32 pixels,
  smooth with a Gaussian of sigma 1.5 and sum cosine similarities
  of the two sides. Compare left alone, right alone, both, and
  negative absolute log ratio of antecedent ink widths alone.
  Compare independent best matches, one-to-one and legal assignment.
  Break ties by source order. For the joint two-sided method also
  shuffle which source picture goes with each axiom, all 5040 ways.
  I expect at least five of seven correct with both sides and the
  proof, and at least one more than nearest matches independently.
* Simulate a reader who can reliably identify one requested axiom
  at a time. Start with every legal assignment. Ask where a correct
  identification minimizes expected remaining possibilities under a
  uniform distribution, ties by page order. Compare with reading
  straight down and all random orders, counting requests to resolve
  the assignment. I expect at most four active questions. This is
  a ceiling on review efficiency.
* Independently check the scholar's necessity claims at 44.13 and
  44.16. Without the page 43 list, leave all other rows visible and
  allow any two distinct antecedents and a different head from the
  example alphabet. Count exact cut completions. I suspect the proof
  alone permits several. No edition or reference changes.
