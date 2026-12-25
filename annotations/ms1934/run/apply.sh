#!/bin/bash
# 1934, step 4: the image readers' answers into the run folder, `passes apply`, the run's own figures.
cd /project
S=/tmp/claude-1001/s/330651796628/scratchpad; M=$S/m34
export GB_NO_1927=1 HF_HOME=/project/.cache/hf HF_HUB_OFFLINE=1 OPENCV_FOR_THREADS_NUM=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 HIP_VISIBLE_DEVICES= CUDA_VISIBLE_DEVICES=
PY=rocm-venv/bin/python; R=data/ms1934/R1; NAMES=$(cat $M/names.txt)
[ -d $R/readings_text_only ] || { echo "no text-only result: stop"; exit 2; }
echo "answer files of the image pass: $(ls $M/look/answers/p*.json | wc -l) (of the pages kept)"
mkdir -p $R/passes/look/answers; cp $M/look/answers/p*.json $R/passes/look/answers/
$PY -W ignore pipeline.py passes apply --out $R --only $NAMES 2>&1 | grep -v "^  note" | tail -n 4 | cut -c1-220
ls $R | tr '\n' ' '; echo
for sub in readings readings_text_only readings_corrected; do echo "== $sub"; $PY -W ignore scripts/ms1927/indicators.py $R $sub --pages $(cat $M/pages_spec.txt) --json $M/ind_$sub.json 2>&1 | tail -n 1; done
