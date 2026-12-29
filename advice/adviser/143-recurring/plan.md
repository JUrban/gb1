# Study 143 · Which handwritten letter should a scholar name?

After [142](../142-contraposition/findings.md). Worker through f99f1a49,
master at 4fa824ac. [139](../139-one-example/README.md) found a useful
A,B example in one passage. Try a single letter on a broader set of
formula photographs from 1929/30. I know the locations, distribution
of labels and prior results on neighboring marks. This is a new task
on familiar development material.

## Fixed before computing the similarities

Take the 269 alphabetic formula locations of [105](../105-flanks/README.md).
Exclude the entire photograph containing 24 because it also contains 25,
and check every camera ID against the six reserved pages before
loading images. That leaves 246 positions on 16 photographs. Score
case-sensitive agreement with the archived symbols. Positioning came
from two readers agreeing, except for the hand locations on 122–123.
No new transcript or benchmark. Keep crops out of Git.

Use the [138](../138-repeats/read138.py) patch and shifted cosine on
half-scale masks, at the supplied centres. No character list from the
target, no formula context. For each of 16 targets use each of the
other 15 photos in turn as the sole labeled gallery. Also compare
with all 15 together. Read by nearest example, ties by source order.
The 240 trials reuse 16 targets. Count distinct target photographs.

## One request per target and gallery

* Unfamiliar asks for the shape least similar to the gallery.
* Recurring asks for the shape whose addition raises the sum of
  best similarities to the other sites most. Do not count itself.
  Use inventory order on ties. Both see positions and images only.
* Reveal only the queried letter name. It wins elsewhere only if it
  strictly beats that position's initial similarity. For the main
  comparison remove **both** questions from all scores. Repeat removing
  their entire rows. Count fixes, harms, correct readings of letters
  absent from training and losses of already familiar letters. Show
  ties, wins and losses by target photo after adding over galleries.
* Can guessing a common new letter explain the result? Keep the
  chosen question, answer and initial readings. Randomly permute the
  similarities to this example over the scored recipients. Compute
  the exact expected score over all permutations. Also report the
  mean net benefit of a uniformly random request, scoring each policy
  on every other site except its own request.

I expect Recurring to beat Unfamiliar in the one-photo condition,
with a smaller advantage off the requested rows. I expect at least
half its net gain to disappear when the new similarities are shuffled.
With a full gallery the new example may spoil more than it repairs.
These are tests of letter naming at known positions. No inference
about end-to-end word error or a new hand.
