#!/bin/bash
# 1934, last steps, all of it local (data/ms1934, not in git).  usage: finish.sh apply | formulas | edition
#   apply     the collators' changes applied from certainty 60 -> $M/applied
#   formulas  the second formula reading set beside them (in $M/applied)
#   edition   page files with the collated running text, the running text of the whole manuscript, positions 24 and 42
#             as layout-only entries, the provenance record
cd /project
S=/tmp/claude-1001/s/330651796628/scratchpad; M=$S/m34
export GB_NO_1927=1 HF_HOME=/project/.cache/hf HF_HUB_OFFLINE=1 OPENCV_FOR_THREADS_NUM=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 HIP_VISIBLE_DEVICES= CUDA_VISIBLE_DEVICES=
PY=rocm-venv/bin/python; R=data/ms1934/R1; E=data/ms1934/edition
case "$1" in
apply)
  CD=$(ls -d $M/c?? | paste -sd,)
  rm -rf $M/applied; $PY -W ignore scripts/ms1927/collate.py apply $R $CD --out $M/applied --map $R/map.json 2>&1 | awk '{e+=$2; a+=$4; n+=$6} END{print NR " pages: " e " edit lines, " a " applied, " n " not applicable"}'
  ls $M/applied | wc -l ;;
formulas)
  FD=$(ls -d $M/f?? | paste -sd,)
  $PY -W ignore scripts/ms1927/formula_check.py $R $M/applied $FD --map $R/map.json --out $M/applied --by claude-sonnet-5-6 2>&1 | tail -5 ;;
edition)
  grep -q "@" $M/note_collated.txt && { echo "note_collated.txt still has places to fill"; exit 1; }
  rm -rf $E; $PY -W ignore scripts/ms1927/publish_pages.py $R $E --pages $(cat $M/pages_spec.txt) --photos photos/PB-Lect34LogKalk --note $M/note.txt --title "1934 manuscript (Logikkalkül)" --numbers $M/numbers.json 2>&1 | tail -2 | cut -c1-200
  $PY -W ignore scripts/ms1927/collate.py edition $R $E --applied $M/applied --note $M/note_collated.txt 2>&1 | tail -1
  $PY -W ignore scripts/ms1927/running_text.py $E 2>&1 | tail -1
  $PY $M/stopped.py $E | cut -c1-200
  $PY $M/facts.py $M/provenance_facts.json | cut -c1-300
  $PY scripts/provenance.py $E --facts $M/provenance_facts.json | cut -c1-200
  mkdir -p $E/lists; cp $M/applied/*.json $E/lists/
  ls $E | grep -c "^p[0-9]"; du -sh $E | cut -f1 ;;
*) echo "usage: finish.sh apply | formulas | edition"; exit 1 ;;
esac
