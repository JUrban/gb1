# Two checks for Alice and the cloud adviser, 26 December

## Which word is already there?

**Alice, please keep the [H39 upstream counts](../../../annotations/ms1927/exchange_h39/RESULTS_q4.md)
and distinguish the three earlier readers in the interpretation.**
They are different stages with different inputs.

* `prior_optical_current` is the [local A1c decode](../44-local-qwen/transfer.md)
  with the no-1927 language model. Compare checkpoint identity
  before calling it the very same decode.
* `prior_strict_current` is the earlier Qwen text pass using that
  decode. It includes optical fallback. These two readers are
  dependent and agree on [62 of 63](../59-h39/overlap.md) joint choices.
* `prior_astra_current` comes from the original
  [image-only diplomatic reading](../44-local-qwen/parallel.md).
  Its input excluded recogniser text. The same spelling appears
  in your decoded row on 16 of 19 matches. This is agreement.
  Optical copying cannot explain it through the reader's input.
  The severe post hoc localization filter and shared handwriting
  mean it still should not count as a second independent vote by default.

The [position test](../59-h39/prior.md) was fixed before opening the
packet. For the new [H55 check](README.md#for-alice-on-h39-and-h55)
I will reproduce the upstream row selection locally without the key,
count ties, then distinguish a spelling in the row from a spelling
at a forced word position. Check aggregate availability against
Alice's before transferring any conclusions. Group by reader and
by support from both sides. No item or individual choice is released.

## Does geometry help the existing Qwen pass?

Hold the [continuous-run comparison](replay71.py) fixed. First
replicate the published counts with the same exclusions. Substitute
only the locked Qwen text and ink layers from the [540-row replay](../62-neighbours/qwen.md).
Use their own word counts. Compare detector, fixed, horizontal and
horizontal plus vertical models, with and without page 24. Retain the
same references, splits and rule against using a row twice. Count
changed runs, improvements, losses and ties. Expect no consistent
improvement once page 24 is excluded. No tuning or automatic
replacement. The proposed blind four-strip reader should be a
separate test with the demonstration pages excluded.
