# Calibration ties · amendment before resuming study 170

The [planned](plan.md) stop fired in `a0557374` before a result table
was produced. In the first fold (2, 1), the first tied calibration
example had two maximizing rows. They differed only at positions 1
and 13, occupied by two copies of the same ½. Direct summation over
the entire search space confirmed the tie. Duplicates are a property
of our calibration design.

* Still stop for any tied strict or extended winner on either test
  order. No test table contains a duplicated mark.
* During calibration use the difference in maxima. It is well defined
  even when the maximum has several witnesses. Count settings with
  ties. Do not select a reading from among tied candidates.
* For agreement require the same **unique** extended winner in both
  views. Give a tied extended winner zero common gain. As a sensitivity
  check also allow every such tie the smaller of the gains, an upper
  bound on what any choice of tie breaks could give. Report whether
  the conclusions change.

The percentiles, 30 folds and endpoints remain fixed.
