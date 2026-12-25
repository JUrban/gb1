#!/bin/bash
# 1934: the view with stage 10 applied, beside the frozen reading (which is not touched).  Local, not in git.
set -e
cd /project
S=/tmp/claude-1001/s/330651796628/scratchpad; M=$S/m34
export GB_NO_1927=1 HF_HOME=/project/.cache/hf HF_HUB_OFFLINE=1 OPENCV_FOR_THREADS_NUM=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 HIP_VISIBLE_DEVICES= CUDA_VISIBLE_DEVICES=
PY=rocm-venv/bin/python; R=data/ms1934/R1; E=data/ms1934/edition_v3; A=data/ms1934/letters_v3/lists
rm -rf $E; $PY -W ignore scripts/ms1927/publish_pages.py $R $E --pages $(cat $M/pages_spec.txt) --photos photos/PB-Lect34LogKalk --note $M/note.txt --title "1934 manuscript (Logikkalkül)" --numbers $M/numbers.json 2>&1 | tail -1 | cut -c1-120
$PY -W ignore scripts/ms1927/collate.py edition $R $E --applied $A --note $M/note_collated_v3.txt 2>&1 | tail -1
$PY -W ignore scripts/ms1927/running_text.py $E 2>&1 | tail -1
$PY $M/stopped.py $E | cut -c1-120
$PY scripts/provenance.py $E --facts $M/provenance_facts_v3.json | cut -c1-260
mkdir -p $E/lists; cp $A/*.json $E/lists/
ls $E | grep -c "^p[0-9]"
