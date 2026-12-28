# Does the physical size help?

I have seen [the planned scores](results.json) and the addresses and
spellings behind the 11 gains and 10 harms from agreement. All five harms
on punctuated tokens move to *eine* or *wie*. The feature extractor
stretches every mark to 48 by 24, regardless of its original dimensions.
I have not compared physical sizes across those failures. This is a
follow-up on the same development cases.

Use the median width, height and black pixel count over the query's full
reference bank, all words pooled. For each candidate in the supplied box,
sum the absolute log ratios to those three medians in rectified pixels.
Use no query label, punctuation, index confidence or similarity to any
particular word to measure this distance.

* First choose the component with the smallest distance (largest area
  wins ties). On this fixed location read the top word by all four
  examples. Also check both proposed words with the same judges as before
  while keeping this location fixed. Count changes from the largest mark.
* Separately veto any proposed move from the planned agreement rule
  unless the new component has a strictly smaller distance than the
  largest. Score word recovery again.

No fitted weights or thresholds. The first rule might discard large chunks
of a nearby line. The veto might keep the reader from promoting isolated
punctuation. Neither will help if what we need is a tiny interlinear word.
Check both rules on the same four examples on page 89 separately.
