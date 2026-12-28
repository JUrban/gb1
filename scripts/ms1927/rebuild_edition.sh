#!/bin/bash
# The published 1927 pages from the collators' lists: apply -> second reading of the formulas -> third look at
# single letters -> formula marks left, settled where two readers of the ink and a reader of the argument agree -> of two typed formulas the one the argument requires -> such formulas typed a third time, blind -> a difference in the style of letters alone is no doubt -> pages -> continuous text.  Builds into a new folder (a copy of edition/ms1927 with the pages
# written again); compare it with edition/ms1927 and copy what changed (rsync -ac OUT/edition/ edition/ms1927/).
#   scripts/ms1927/rebuild_edition.sh OUT          as the pages are built now
#   scripts/ms1927/rebuild_edition.sh OUT old      as they were built until 26 Dec 2026 (moved words, formulas
#                                                  below the cutoff, formulas one row apart): the pages of commit 634acb62
cd "$(dirname "$0")/../.." || exit 1
O=$1
[ -z "$O" ] && { echo "usage: rebuild_edition.sh OUT [old]"; exit 1; }
[ -e "$O" ] && { echo "$O exists"; exit 1; }
mkdir -p "$O"
export GB_NO_1927=1 HF_HOME=$PWD/.cache/hf HF_HUB_OFFLINE=1 OPENCV_FOR_THREADS_NUM=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 HIP_VISIBLE_DEVICES= CUDA_VISIBLE_DEVICES=
NB="--neighbours"; [ "$2" = old ] && { export GB_COLLATE_MOVES=none GB_KEEP_BELOW_CUTOFF=0 GB_COLLATE_RULINGS=none GB_SAME_AS_PRINTED=0 GB_SAME_DIVIDED=0; NB=""; }
P="rocm-venv/bin/python -W ignore -B"; D=annotations/ms1927/collation; F=annotations/ms1927/formulas_second
for n in 79 20; do
  $P scripts/ms1927/collate.py apply data/ms1927/N$n $(paste -sd, $D/n${n}_dirs.txt) --out $O/a$n --map $D/edition_map.json > $O/apply$n.log 2>&1 || { echo "apply $n failed"; tail -3 $O/apply$n.log; exit 1; }
  $P scripts/ms1927/formula_check.py data/ms1927/N$n $O/a$n $(paste -sd, $F/n${n}_dirs.txt) --map $D/edition_map.json --out $O/a$n --by claude-sonnet-5-6 $NB > $O/second$n.log 2>&1 || { echo "formula_check $n failed"; tail -3 $O/second$n.log; exit 1; }
  cp -r $O/a$n $O/v$n
done
$P scripts/ms1927/letters.py apply annotations/ms1927/letters/KEY.json annotations/ms1927/letters $O/v79 $O/v20 --by claude-opus-5-6 > $O/letters.log 2>&1 || { echo "letters failed"; tail -3 $O/letters.log; exit 1; }
MK=annotations/ms1927/unread_marks_h91/outcome.json            # the formula marks the collation left: two readers of the ink (H90) and a reader of the argument (H91)
if [ -f $MK ] && [ "$2" != old ]; then
  $P scripts/ms1927/marks.py apply $MK $O/v79 $O/v20 --by "two readers of the ink and a reader of the argument (H90, H91)" > $O/marks.log 2>&1 || { echo "marks failed"; tail -3 $O/marks.log; exit 1; }
fi
AR=annotations/ms1927/arbiter_h92/outcome.json                # formulas that the two readers typed differently, before a reader of the argument (H92)
if [ -f $AR ] && [ "$2" != old ] && grep -q '"applied_to_the_edition": true' $AR; then
  $P scripts/ms1927/arbiter.py apply $AR $O/v79 $O/v20 > $O/arbiter.log 2>&1 || { echo "arbiter failed"; tail -3 $O/arbiter.log; exit 1; }
fi
TH=annotations/ms1927/third_h94/outcome.json                  # such formulas typed a third time by a reader who saw neither typing (H94): the doubt mark off where it is the printed formula
if [ -f $TH ] && [ "$2" != old ]; then
  $P scripts/ms1927/third.py apply $TH $O/v79 $O/v20 > $O/third.log 2>&1 || { echo "third failed"; tail -3 $O/third.log; exit 1; }
fi
ST=annotations/ms1927/keyed_h95/outcome.json                  # a second reading that differs only in the style of letters is no doubt (H95: the draft, letter by letter)
if [ -f $ST ] && [ "$2" != old ]; then
  $P scripts/ms1927/style_rule.py apply $ST $O/v79 $O/v20 > $O/style.log 2>&1 || { echo "style rule failed"; tail -3 $O/style.log; exit 1; }
fi
# the two typings before a reader who had the argument and the photograph: H99 (a sign, the alphabet of a name), H100 (where the formula ends)
# GB_INK_ROUNDS: the rounds to apply (default: all; "none" gives the lists as they were before the first of them, H103).
# The decisions of these rounds that a reader of another make did not confirm are taken back (H103).
CONF=${GB_INK_CONFIRM:-annotations/ms1927/arbiter_ink_h103/confirm.json}
for R in ${GB_INK_ROUNDS:-h99 h100}; do
  [ $R = none ] && continue
  AI=annotations/ms1927/arbiter_ink_$R/outcome.json
  [ $R = h99 ] && [ -n "$GB_ARBITER_INK" ] && AI=$GB_ARBITER_INK
  if [ -f $AI ] && [ "$2" != old ] && grep -q '"applied_to_the_edition": true' $AI; then
    RN=$(echo $R | tr h H)
    $P scripts/ms1927/arbiter.py apply $AI $O/v79 $O/v20 --by "a reader who had both typings, the argument and the photograph ($RN)" --without $CONF --as-round annotations/ms1927/arbiter_ink_$R/outcome.json > $O/arbiter_ink_$R.log 2>&1 || { echo "arbiter with the ink failed ($R)"; tail -3 $O/arbiter_ink_$R.log; exit 1; }
  fi
done
cp -r edition/ms1927 $O/edition
V1=$(cat $D/n79_v1_names.txt)
$P scripts/ms1927/collate.py edition data/ms1927/N79 $O/edition --applied $O/v79 --note edition/ms1927/note_collated.txt --skip $V1 > $O/edition79.log 2>&1 || { echo "edition 79 failed"; tail -3 $O/edition79.log; exit 1; }
$P scripts/ms1927/collate.py edition data/ms1927/N79 $O/edition --applied $O/v79 --note edition/ms1927/note_collated_v1.txt --only $V1 > $O/edition79v1.log 2>&1 || { echo "edition 79 v1 failed"; tail -3 $O/edition79v1.log; exit 1; }
$P scripts/ms1927/collate.py edition data/ms1927/N20 $O/edition --applied $O/v20 --note edition/ms1927/note_collated.txt > $O/edition20.log 2>&1 || { echo "edition 20 failed"; tail -3 $O/edition20.log; exit 1; }
$P scripts/ms1927/running_text.py $O/edition > $O/text.log 2>&1 || { echo "running text failed"; tail -3 $O/text.log; exit 1; }
echo "built in $O (${2:-as now}); files that differ from edition/ms1927: $(diff -rq edition/ms1927 $O/edition | wc -l)"
