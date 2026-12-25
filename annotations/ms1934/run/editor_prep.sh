#!/bin/bash
# 1934, step 5: the editor's packets (text only), seven groups of nine pages; the page map is the position in the run.
cd /project
S=/tmp/claude-1001/s/330651796628/scratchpad; M=$S/m34
export GB_NO_1927=1 HF_HOME=/project/.cache/hf HF_HUB_OFFLINE=1 OPENCV_FOR_THREADS_NUM=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 HIP_VISIBLE_DEVICES= CUDA_VISIBLE_DEVICES=
PY=rocm-venv/bin/python; R=data/ms1934/R1
$PY - <<'PYEOF'
import json
R='/project/data/ms1934/R1'; man=[m['name'] for m in json.load(open(R+'/pages.json'))]
keep=set(json.load(open('/tmp/claude-1001/s/330651796628/scratchpad/m34/groups.json'))['order'])
json.dump({n: i+1 for i, n in enumerate(man) if i+1 in keep}, open(R+'/map.json','w'), indent=0)        # the page's number is its position; second photographs have none
PYEOF
for i in 1 2 3 4 5 6 7; do
  lo=$(( (i-1)*9+1 )); hi=$(( i*9 )); rm -rf $M/ed_$i $M/ed_${i}_rows.json
  $PY -W ignore scripts/ms1927/collate.py editor-packet $R $M/ed_$i --map $R/map.json --numbers $lo-$hi 2>&1 | tail -1 | sed "s/^/ed_$i (pages $lo-$hi): /"
done
cmp $M/ed_1/BRIEF.md config/editor.md && echo "editor brief is config/editor.md"
