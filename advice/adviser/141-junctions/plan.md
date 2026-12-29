# Study 141 · Can the bar touch the letter?

Before computing results. Latest other worker revision f99f1a49.
I know the earlier results and these development pages. On page
49 a real bar above P can join the letter and even the long inference
line. [140](../140-endpoints/README.md) missed both 49.29d and 49.32.

Use the full-page masks, thresholds, offsets, component scoring and
photo splits of 140. First keep the original components as a control.
Then take the union of five morphological openings, each a 31-pixel
wide line with a total rise of −8, −4, 0, 4 or 8 pixels. The idea is to
follow the horizontal stroke through an intersection while discarding
the stem of the letter. A long horizontal line should remain too wide.

## Physical check

I marked a point near the middle of every reference bar with a usable
window on 47–51, snapping each click to the darkest pixel within
two pixels on both axes. [Probes](probes.txt) are evaluation only.
Include all 29 on 49–51 and 14 on 47–48, omitting the clipped M
at 47.13d as in 134. Call the patch tall if the component containing
the point in the original hysteresis mask is taller than 20 pixels,
the 140 height limit. This includes mergers with neighboring strokes.

A hit requires a component winning the 140 score at the right site
and containing the marked pixel in at least one of five masks.
Count hits separately for tall and other patches. At unbarred sites
report nonzero features and scores at least 0.5 averaged over masks.
Check both barred Ps, the plain P at 49.29c and the long rule
at 51.12a. I expect recovery of at least half of the tall patches
and more false candidates.

## Reading

Compare the original study 133 features, adding the 140 component
score, adding the opened score instead and adding both. Use the same
regularized logistic regression with no target labels. Also compare
the 140 positive update (raise the baseline log odds only for
nonzero component evidence) to taking the maximum of that result
and the opened model when its feature is nonzero. No thresholds
chosen from the results.

* Use each proof photograph to train for the other. Score 114 signs
  and 57 whole expressions, separately and after validity constraints.
  Count fixes and harms, complete proofs and false bars.
* Repeat the 139 hidden-letter comparison before and after its two
  Recurring replies, excluding both questions. I predict at least
  42/55 after replies with both positive updates, beating 40/55.
* Use only the 50–51 photograph to train for 47–48. Report 44 signs
  and local list scores with ties. Retain zero evidence for 47.13d M.
  Do not assume the perfect 140 list score will hold.

No new edition or benchmark readings.
