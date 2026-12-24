#!/bin/bash
# The runs behind reports/more_data.md, in the order they were made.  Not meant to be run in one go
# (each training run takes 1.5-2.5 hours on the GPU); kept so that every figure has its command.
set -e
cd /project
PY=rocm-venv/bin/python
RECIPE="--init models/b4_bank/ep40_snapshot.pt --epochs 150 --bs 24 --lr 4e-4 --wd 0.01 --drop 0.1 --aug 0.8 --ema 0.999 \
 --steps-per-epoch 100 --eval-every 5 --warmup 0.02 --synth 0.35 --mem-frac 0.6 --bank data/wordbank_b4a --bank-prob 0.8"

case "$1" in
baseline)      # production recipe, other seeds (models/b5_bank2 is seed 1)
  for s in 2 3; do $PY src/htr/train.py --out models/b5_seed$s $RECIPE --extra data/ruess/train_AB.jsonl:0.03 --seed $s; done ;;
rescale)       # dictionary outlines at the manuscript's size
  $PY src/ruess_rescale.py
  for s in 1 2; do $PY src/htr/train.py --out models/b7_scale_s$s $RECIPE --extra data/ruess/train_AB_s.jsonl:0.03 --synth-jsonl data/ruess/train_s.jsonl --seed $s; done ;;
faulhaber)     # $2 = round tag (r0, r1, ...), $3 = recogniser used for the alignment
  $PY src/fh_parse.py && $PY src/fh_pages.py
  $PY src/fh_align.py --tag $2 --model $3 && $PY src/fh_export.py --tag $2 ;;
boot)          # production model continued with the Faulhaber lines of round $2 -> recogniser for the next alignment
  $PY src/htr/train.py --out models/f1_boot_$2 --init models/final/best.pt --epochs 40 --bs 24 --lr 2e-4 --wd 0.01 --drop 0.1 --aug 0.8 --ema 0.999 \
     --extra data/ruess/train_AB.jsonl:0.03 --extra data/fh/train_$2.jsonl:2.0 --steps-per-epoch 100 --seed 1 --eval-every 5 --warmup 0.05 \
     --synth 0.35 --mem-frac 0.6 --bank data/wordbank_b4a --bank-prob 0.8 ;;
joint)         # production recipe + Faulhaber lines of round $2, seed $3 [, weight per line $4, default 1]
  $PY src/htr/train.py --out models/f2_joint_$2_s$3 $RECIPE --extra data/ruess/train_AB.jsonl:0.03 --extra data/fh/train_$2.jsonl:${4:-1.0} --seed $3 ;;
signs)         # as joint, with sign-level targets: Faulhaber lines of round $2, seed $3 [, weight $4]
  $PY src/htr/train.py --out models/s1_signs_$2_s$3 $RECIPE --extra data/ruess/train_AB.jsonl:0.03 --extra data/fh/train_$2.jsonl:${4:-1.0} --signs --seed $3 ;;
fhonly)        # no Bernays line, no Bernays word, no model that has seen him: Faulhaber lines of round $2 + dictionary, from scratch
  $PY src/htr/train.py --out models/f4_fhonly_$2_s$3 --no-bernays --epochs 150 --bs 24 --lr 4e-4 --wd 0.01 --drop 0.1 --aug 0.8 --ema 0.999 \
     --steps-per-epoch 100 --eval-every 5 --warmup 0.05 --synth 0.35 --mem-frac 0.6 \
     --extra data/ruess/train_AB.jsonl:0.03 --extra data/fh/train_$2.jsonl:1.0 --seed $3 ;;
score)         # $2 = model: dev figures, by exposure, and the Faulhaber check lines
  $PY src/htr/buckets.py --model $2 --pages dev --lm models/lm
  $PY src/htr/eval_jsonl.py --model $2 --data data/fh/check_v1.jsonl ;;
*) echo "usage: $0 baseline|rescale|faulhaber TAG MODEL|boot TAG|joint TAG SEED [WEIGHT]|signs TAG SEED [WEIGHT]|fhonly TAG SEED|score MODEL" ;;
esac
