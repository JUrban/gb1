# Could the two spellings produce the same sign sequence?

26 December, before running the sign encoder on H39 or reading a
score. The [71 pairs](plan.md) are defined by a common prefix. This
is a second, independent definition of a potentially ambiguous pair.
It changes no prompt, vote, score, or primary stratum.

I checked the scan in the [local collection](../../../gbres1/Gabelsberger-Catalog.md),
1902 *Systemurkunde*, printed p. 35 (PDF p. 39, heading
*Mitschreiben von Endungen*). Declensional, conjugational and
comparative endings can be omitted when recoverable without doubt
from prior or **immediately following** text. The book requires
endings for eight pronoun families, names five function words with
compulsory omission and requires distinctive subjunctive e. We do
not know the part of speech, whether the clause disambiguates it,
or which convention Bernays actually followed. A common production
is an opportunity for further investigation.

## Primary comparison

Use the existing project b1 encoder from the work on short forms
recorded in [the notebook](../../../notes/NOTEBOOK.md) on 25 December.
Work on sign **tokens**, preserving boundaries, height and pressure
distinctions. Compare only alphabetic German words. Take the first
form in each table or the full mechanical analysis. For a non-table
word with a recognized inflectional ending allow exactly one
additional sequence, deleting that ending in the encoder. Do not
allow that deletion for a surface form of mein, dein, sein, unser,
euer, ihr, welch or solch. Include the reduced spelling eur- in the
matcher. Conservatively block such deletions even for homographs.
Retain existing short-form table entries as given.

Classify unordered pairs in turn by equal first sequences, equal
after one or both endings drop, no match under these operations,
or outside the alphabet. Report the first two separately, including
the number needing both to drop. The five special function words and
distinctive subjunctives cannot be reliably identified by surface
alone. As a sensitivity, block deletion on every final e. Separately
count the wider intersection of all forms from unmodified b1.
No loose vowel substitutions, compacted strings or manuscript
transcriptions. Check sensitivity of the primary count to removing
each physical page and to counting each distinct spelling pair once.

**Prediction.** The first two classes together cover more than half
of the 71 and less than one quarter of the other 64. If the first
condition fails, stop treating the entire prefix stratum as a proxy
for ambiguous production. A miss can also reflect an encoder error.

## Subsequent test on the two fresh Qwen passes

Before the two full replays, predict fewer stable ink choices on
the potentially shared sign sequences than on the remaining
encodable pairs within the 71. On that same subset test whether
German decides more frequently than ink. Keep stable neither and
unclear, unstable and missing separate. Report the two directions of
a coverage change and conflicts where both choose. Use only locked
aggregate output. A reader willing to decide can still be wrong.
