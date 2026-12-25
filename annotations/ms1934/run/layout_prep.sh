#!/bin/bash
# 1934, step 1: `passes layout` on the first reading of the pages named by the reader groups given as arguments,
# and one folder per layout reader (as for the 72 pages of 1927).  usage: layout_prep.sh a b c ...
cd /project
S=/tmp/claude-1001/s/330651796628/scratchpad; M=$S/m34
export GB_NO_1927=1 HF_HOME=/project/.cache/hf HF_HUB_OFFLINE=1 OPENCV_FOR_THREADS_NUM=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 HIP_VISIBLE_DEVICES= CUDA_VISIBLE_DEVICES=
PY=rocm-venv/bin/python; R=data/ms1934/R1
$PY - "$@" <<'PYEOF'
import json, sys, os
M='/tmp/claude-1001/s/330651796628/scratchpad/m34'; R='/project/data/ms1934/R1'
man=[m['name'] for m in json.load(open(R+'/pages.json'))]; g=json.load(open(M+'/groups.json'))
open(M+'/names.txt','w').write(','.join(man[k-1] for k in g['order']))
want=[]
for k in sys.argv[1:]:
    v=g['layout'][k]; open(f'{M}/lay_{k}.names','w').write(','.join(man[x-1] for x in v)); want += [man[x-1] for x in v]
missing=[n for n in want if not os.path.exists(f'{R}/readings/{n}.json')]
assert not missing, missing
for n in want: json.load(open(f'{R}/readings/{n}.json', encoding='utf-8'))          # complete files only
open(M+'/names_now.txt','w').write(','.join(want)); print(len(want), 'pages for readers', ' '.join(sys.argv[1:]))
PYEOF
[ $? = 0 ] || exit 2
$PY -W ignore pipeline.py passes layout --out $R --only $(cat $M/names_now.txt) 2>&1 | tail -n 2 | cut -c1-200
cmp $R/passes/layout/INSTRUCTIONS.md data/ms1927/N79/passes/layout/INSTRUCTIONS.md && echo "layout instruction identical to that of the 72 pages of 1927"
for g in "$@"; do
  [ -e $M/lay_$g ] && { echo "lay_$g exists: left alone"; continue; }
  $PY -B scripts/layout_pass.py make $R $M/lay_$g --sub readings --only $(cat $M/lay_$g.names) | tail -n 1 | cut -c1-120
  cmp -s $M/lay_$g/INSTRUCTIONS.md $R/passes/layout/INSTRUCTIONS.md || echo "INSTRUCTION DIFFERS in lay_$g"
  for f in $M/lay_$g/pages/p*.txt; do cmp -s $f $R/passes/layout/pages/$(basename $f) || echo "page file differs: $f"; done
  echo "lay_$g: $(ls $M/lay_$g/pages | grep -c txt) pages: $(ls $M/lay_$g/pages | grep txt | tr '\n' ' ')"
done
du -sh $M | cut -f1
