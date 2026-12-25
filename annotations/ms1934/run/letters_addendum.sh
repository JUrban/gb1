#!/bin/bash
# The sealed addendum of the 1934 reading: blind verdicts applied to a copy of the collated lists.  Counts only on the screen.
set -e
cd /project
S=/tmp/claude-1001/s/330651796628/scratchpad; O=data/ms1934/letters_v3
rm -rf $O && mkdir -p $O/lists $O/judges
cp $S/m34/applied/*.json $O/lists/
cp $S/h15d_key/KEY.json $O/KEY.json
for j in $S/h15d/j*; do
  b=$(basename $j); mkdir -p $O/judges/$b; cp $j/answers.tsv $O/judges/$b/
  for q in $j/q*; do mkdir -p $O/judges/$b/$(basename $q); cp $q/question.md $q/refs.md $O/judges/$b/$(basename $q)/; done
done
GB_NO_1927=1 rocm-venv/bin/python -W ignore scripts/ms1927/letters.py apply $O/KEY.json $O/judges $O/lists --by claude-opus-5-6
rocm-venv/bin/python -I -B advice/adviser/49-letters/original_places.py $O/lists; echo "audit exit $?"
(cd $O && find . -type f ! -name SHA256SUMS | sort | xargs sha256sum > SHA256SUMS); wc -l < $O/SHA256SUMS; sha256sum $O/SHA256SUMS | cut -c1-64
