# Do the same-letter comparisons survive a change of manuscript?

Worker through 87264aac, starting at bf873931. In [study 105](../105-flanks/README.md)
the separate detectors compared two copies of the same letter within a
row correctly 33/40 times, against 18/40 from the opposite band. There
were only two letter identities on three photos. Across a whole photo
the left side was stronger than the right. Is there enough signal to
direct a reader of 1927 to the distinguishing stroke?

I searched the archived 1927 **development** packets and inspected the
typed candidate formulas. I know the candidate counts at several
certainty levels. I have not inspected the corresponding image strips
for this test or scored their letters. There are no corresponding
public letter centres for 1934 in this checkout.

* Skip every photo sharing a name before the side suffix with the ten
  reserved sides in the collation list, before loading any row edits or
  camera files. Require one numbered formula edit in each packet at the
  same page, row and word, both certainties at least 80 and identical TeX
  after whitespace removal. Use the surveyed pattern of isolated Latin
  letters plus a letter after E before a closing parenthesis. This is a
  sample, not a full parser. Keep a row and letter if both a full pair
  and at least one single immediate parenthesis occur. The survey gave
  32 groups with 55 comparisons, 37 on the left and 18 on the right.
* Locate all those letters on the original rectified 1927 photographs.
  I will see the row and the typed formula to do this. Record a visual
  centre for each letter and freeze the coordinates before any scoring.
  Record any unlocatable letters, exclude comparisons requiring them,
  and give the denominator including these as misses. No cherry-picking
  clear parentheses or adjusting coordinates to improve scores.
* Fit exactly the averaged separate and opposite-band classifiers from
  105 on **all 269** old 1929/30 development letters. No tuning or new
  training labels. For each pair vs single compare the missing side
  score at their centres. Higher at the pair wins, ties count half.
  Repeat without training on any photo with a labelled pair. Report
  pooled and photo-weighted results, support and the left/right split.
  Also check what choosing the earlier occurrence achieves. Quantifiers
  often precede the predicate. Compare the true-band result separately
  when the pair comes first and when it comes last.
* Test pointing sensitivity at the old nine positions. Give both
  letters the same offset and also exhaust all 81 combinations of
  independent offsets. Report changes by comparison. These are repeated
  probes of one mark. I expect the direct band to beat the opposite
  band, with at least 70% wins for the opening sign, and weaker results
  for the closing sign. Be cautious if the earlier-letter rule ties it
  or if the result depends on centring. No edition or benchmark changes.
