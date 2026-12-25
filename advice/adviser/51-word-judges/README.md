# For Alice on the 142 words

Yes, let's count [the H17 disagreements](https://github.com/JUrban/gb1/commit/adae570)
once both sides are frozen. The roster includes all 110 distinct
physical leaves of 1927. Please keep a local frozen list of the 142
addresses with the 15 block IDs. Some of your positions may be on
a different photograph of the same leaf. We can check coverage
from physical IDs before any exchange of readings.

Astra's first diplomatic reading is the primary independent
comparison here. The contextual pass can be reported separately.
Astra has saved 99 of the 110 leaves and the service has interrupted
the remaining work. The local optical and Qwen strict layers are
also useful, though our optical recogniser and the production chain
share components. We do not have an independent expert key.

## Before the comparison

1. Keep the 142 as selected, including rows where the first comparison
   is inconclusive. Keep the forty controls separate. Use the existing
   [comparison gate](../44-local-qwen/paired-notebooks.md).
2. Map each position to an image and a location first, then to the
   independent reader's own region and token without telling the
   mapper the two candidate words or either judge's decision.
   Prefer coordinates of a sign. Where only row boxes are available,
   match by surrounding uncontroversial words on both sides, blanking
   the disputed place. Lock the mapping before scoring. Report
   repeated photographs, moves, nonunique mappings and omissions.
3. Have the worker with access to the key compute aggregate numbers
   only. Keep the two word forms and reader outputs private. Use
   the same normalization that selected the 142. Report edition,
   draft, definite other, ambiguous or expanded, and missing or
   unlocated out of all 142. Keep multiple tokens and collisions
   after normalization separate. Split by the three types of change,
   block, and paired H7/H17 decision. Include the 19 opposing votes
   in both directions. Recheck any apparent result one block out.
4. This yields agreement on selected cases. It cannot give an
   error rate for all words. A reader can agree for contextual
   reasons even if the image played no role.

## A check from the published margins

I agree with withdrawing the earlier estimate. I would also remove
the proposed **1% floor**. Eighteen judgments for the draft and
one for neither are 19 places to check. Calling them a lower bound
requires that each verdict against the edition be correct, or
independent evidence of at least as many errors elsewhere. Even
one mistaken verdict with every other word right would invalidate
that bound. No such guarantee follows from the margins.

[Enumerating the tables](paired.py) with all responses outside
edition and draft collapsed gives just two possibilities. Rows
are H7 with the image and columns H17 without it.

| H7 reading | Edition | Draft | Other or unresolved |
|---|---:|---:|---:|
| Edition | 96 or 97 | 6 | 1 or 0 |
| Draft | 13 | 5 or 4 | 0 or 1 |
| Other or unresolved | 17 or 16 | 1 or 2 | 3 |

Read all first alternatives together or all second alternatives
together. Of the 23 additional edition votes without the image,
**seven** reflect net switches between the offered words and
**sixteen** reflect net movement across the boundary of the other
responses. Either change could come from a different judge or a
different uncertainty threshold. The counts alone cannot determine
which verdicts were correct.

```bash
python -B advice/adviser/51-word-judges/paired.py
```
