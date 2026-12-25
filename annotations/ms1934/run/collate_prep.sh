#!/bin/bash
# 1934, step 6: the editors' lists merged; collator packets (packet v2 with notation sheets and the 1929/30 gallery), two pages each.
cd /project
S=/tmp/claude-1001/s/330651796628/scratchpad; M=$S/m34
export GB_NO_1927=1 HF_HOME=/project/.cache/hf HF_HUB_OFFLINE=1 OPENCV_FOR_THREADS_NUM=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 HIP_VISIBLE_DEVICES= CUDA_VISIBLE_DEVICES=
PY=rocm-venv/bin/python; R=data/ms1934/R1
mkdir -p $M/ed_all; cat $M/ed_?/places.tsv > $M/ed_all/places.tsv
$PY - <<'PYEOF'
import json, glob
M='/tmp/claude-1001/s/330651796628/scratchpad/m34'; rows=[]
for i in range(1, 8): rows += json.load(open(f'{M}/ed_{i}_rows.json', encoding='utf-8'))
json.dump(rows, open(f'{M}/ed_all_rows.json','w',encoding='utf-8'), ensure_ascii=False, indent=0); print(len(rows), 'rows of the editors; places', sum(1 for _ in open(f'{M}/ed_all/places.tsv', encoding='utf-8')))
man=[m['name'] for m in json.load(open('/project/data/ms1934/R1/pages.json'))]
keep=json.load(open(f'{M}/groups.json'))['order']; names=[man[k-1] for k in keep]; packs=[]; i=0
photo=lambda n: n.rsplit('_',1)[0]; side=lambda n: n.rsplit('_',1)[1]
while i < len(names):                                        # the two sides of an opening together; two single leaves in a row together
    a=names[i]; b=names[i+1] if i+1 < len(names) else None
    alone=lambda n: n is not None and (side(n)=='S' or sum(photo(x)==photo(n) for x in names)==1)
    if b and (photo(a)==photo(b) or (alone(a) and alone(b))): packs.append([a,b]); i+=2
    else: packs.append([a]); i+=1
open(f'{M}/packs.txt','w').write('\n'.join(','.join(p) for p in packs) + '\n'); print(len(packs), 'packets')
PYEOF
i=0; while read pair; do i=$((i+1)); n=$(printf "%02d" $i); rm -rf $M/c$n $M/c${n}_index.json
  $PY -W ignore scripts/ms1927/collate.py packet $R $M/c$n --names $pair --editor $M/ed_all/places.tsv --editor-rows $M/ed_all_rows.json --map $R/map.json --gallery data/ms1927/gallery --notation config/notation 2>&1 | tail -1 | cut -c1-160 | sed "s/^/c$n ($pair): /"
done < $M/packs.txt
cmp $M/c02/BRIEF.md $S/h2/h10/c1/BRIEF.md && echo "collation brief identical to that of the rehearsal on 1929/30"
( cd $M && find c?? -type f | sort > $M/packet_files.txt ); echo "packet files as handed out: $(wc -l < $M/packet_files.txt)"   # what a packet held before its collator worked in it
du -sh $M | cut -f1
