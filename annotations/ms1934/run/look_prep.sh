#!/bin/bash
# 1934, step 3: the text readers' answers into the run folder, a text-only apply kept apart, `passes look` with the 1929/30 gallery,
# one shared reader folder.
cd /project
S=/tmp/claude-1001/s/330651796628/scratchpad; M=$S/m34
export GB_NO_1927=1 HF_HOME=/project/.cache/hf HF_HUB_OFFLINE=1 OPENCV_FOR_THREADS_NUM=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 HIP_VISIBLE_DEVICES= CUDA_VISIBLE_DEVICES=
PY=rocm-venv/bin/python; R=data/ms1934/R1; NAMES=$(cat $M/names.txt)
for d in $M/t?; do cp $d/answers/p*.json $R/passes/text/answers/; done
echo "text answer files: $(ls $R/passes/text/answers/p*.json | wc -l) (of the pages kept)"
rm -rf $R/passes/look
( time $PY -W ignore pipeline.py passes look --out $R --gallery data/ms1927/gallery --only $NAMES ) 2>&1 | tail -n 8 | cut -c1-200
cmp $R/passes/look/INSTRUCTIONS.md data/ms1927/N79/passes/look/INSTRUCTIONS.md && echo "image-pass instruction identical to that of the 72 pages of 1927"
diff -rq $R/passes/look/gallery data/ms1927/N79/passes/look/gallery > /dev/null && echo "gallery identical to that of the 72 pages of 1927"
rm -rf $M/look; cp -r $R/passes/look $M/look
echo "pages: $(ls $M/look/pages | wc -l); sheets $(ls $M/look/sheets | wc -l), row folders $(ls $M/look/rows | wc -l), answers $(ls $M/look/answers | wc -l)"; du -sh $M/look | cut -f1
# the text-only result, kept apart (no image answers are in the run folder yet)
[ -d $R/readings_text_only ] || { $PY -W ignore pipeline.py passes apply --out $R --only $NAMES 2>&1 | grep -v "^  note" | tail -n 2 | cut -c1-200; mv $R/readings_corrected $R/readings_text_only; rm -rf $R/readings_corrected_layout_* $R/passes/corrected; rm -f $R/IMG_*.md; }
ls $R | tr '\n' ' '; echo
