#!/bin/bash
# 1934, step 2: the layout readers' answers into the run folder, `passes text` (writer's order), seven reader folders.
cd /project
S=/tmp/claude-1001/s/330651796628/scratchpad; M=$S/m34
export GB_NO_1927=1 HF_HOME=/project/.cache/hf HF_HUB_OFFLINE=1 OPENCV_FOR_THREADS_NUM=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 HIP_VISIBLE_DEVICES= CUDA_VISIBLE_DEVICES=
PY=rocm-venv/bin/python; R=data/ms1934/R1; NAMES=$(cat $M/names.txt)
for d in $M/lay_?; do cp $d/answers/p*.json $R/passes/layout/answers/; done
echo "layout answer files: $(ls $R/passes/layout/answers/p*.json | wc -l) (of the pages kept)"
$PY -W ignore pipeline.py passes text --out $R --only $NAMES 2>&1 | grep -v "^  note" | tail -n 4 | cut -c1-220
cmp $R/passes/text/INSTRUCTIONS.md data/ms1927/N79/passes/text/INSTRUCTIONS.md && echo "text instruction identical to that of the 72 pages of 1927"
mkdir -p $M/keys; cp $R/passes/text/keys.json $M/keys/keys.json
$PY - <<'PYEOF'
import json, os, shutil
M='/tmp/claude-1001/s/330651796628/scratchpad/m34'; R='/project/data/ms1934/R1'
g=json.load(open(M+'/groups.json'))
for t,ks in g['text'].items():
    D=f'{M}/{t}'
    if os.path.isdir(D): shutil.rmtree(D)
    os.makedirs(D+'/answers'); os.makedirs(D+'/pages'); shutil.copyfile(R+'/passes/text/INSTRUCTIONS.md', D+'/INSTRUCTIONS.md')
    rows=other=size=0
    for k in ks:
        txt=open(f'{R}/passes/text/pages/p{k:03d}.txt',encoding='utf-8').read(); open(f'{D}/pages/p{k:03d}.txt','w',encoding='utf-8').write(txt)
        L=txt.split('\n'); rows+=sum(1 for l in L if l.startswith('row ')); other+=sum(1 for l in L if l.startswith('row p')); size+=len(txt.encode())
    print(f'{t}: {len(ks)} page files, {rows} rows, {size} bytes; rows of other pages shown: {other}')
PYEOF
