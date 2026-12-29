# Study 140 · Does the proposed bar actually end?

Before scoring. No new worker result since H113. I know these
development pages and earlier errors, especially 51.12a, where
[139](../139-one-example/README.md) recovered A and B and added two
bars. In [135](../135-contrast/README.md) erasing a strip fixed
and spoiled equal numbers of signs in the direct method. Here leave
the pixels in place and ask if the candidate stroke has two local ends.

On each original warped page find 8-connected ink components with the
repository mask and separately at darkness above 0.15, 0.25, 0.35 and
0.45. In full pixels require width 14–90, height at most 20, aspect
at least 2.5 and area at least 28. Score a bounding box by a Gaussian
on centre x, elevation above the letter and width. Use means 0, 30
and 44 and standard deviations 26, 14 and 24. Search within ±44
horizontally and elevations 10–54. Average the five best scores,
one per mask with zero for no match. Use the same term offsets as
133 and 134. Control for the importance of seeing the ends by
cutting all masks to the 73 columns centred on the letter before
finding components. Keep full height in this control.

Add this one feature to [133](../133-joint/reader133.py). Keep its
regularization, fold scaling, geometry and proof solver fixed.
Compare original, original plus full feature, original plus cut
feature, and side plus full feature alone.

* On 49–51 hold out each photograph in turn. Report signs and exact
  formulas before and after proof constraints, complete proofs,
  genuine bars found and bars invented. Split out conclusions with
  a detected long line. Check 51.12a, 50.06b, 49.29d and 51.02b/04b.
  Predict at least two more independent signs than 100/114, fewer
  spurious bars, and no loss from 107/114 with proof constraints.
  Expect the full feature to beat the cut control independently.
* Apply the same four readers trained only on 50–51 to the 44
  positions on 47–48 from [134](../134-cases/README.md). Preserve
  zero evidence on the clipped M and compare the local constraints.
  No tuning or target labels in fitting. Predict no drop from 32/44
  independent decisions.
* Replay [139](../139-one-example/plan.md) with its original Recurring
  questions and correct ordered replies. Keep its letter scores and
  three-formula constraints. Change only bar evidence. Exclude the
  two requests and count exact ordered formulas before and after the
  replies. Does the result at 51.12a survive when letters are hidden?

Count fixes and harms. No changes to readings or benchmark data.
