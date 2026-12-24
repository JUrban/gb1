#!/bin/bash
# Runs with the large Faulhaber sets (from 24 Dec 2026): pre-train on the second hand, fine-tune on the first.
# Continues scripts/more_data_runs.sh (kept apart because that file must not be edited while a run started
# from it is still going: bash reads a script as it executes it).
set -e
cd /project
PY=rocm-venv/bin/python
COMMON="--bs 24 --wd 0.01 --drop 0.1 --aug 0.8 --ema 0.999 --steps-per-epoch 100 --eval-every 5 --synth 0.35 --mem-frac ${MEMFRAC:-0.6}"
BANK="--bank data/wordbank_b4a --bank-prob 0.8"

case "$1" in
pretrain)      # $2 = Faulhaber round, $3 = seed, $4 = epochs (default 150): second hand + dictionary, from scratch, no Bernays material
  $PY src/htr/train.py --out models/p1_fh_$2_s$3 --no-bernays --epochs ${4:-150} --lr 4e-4 --warmup 0.05 $COMMON \
     --extra data/ruess/train_AB.jsonl:0.03 --extra data/fh/train_$2.jsonl:1.0 --seed $3 ;;
finetune)      # $2 = name, $3 = pre-trained model, $4 = seed, $5 = learning rate, $6 = epochs, $7 = Faulhaber file:weight (or "none")
  EX=""; [ "$7" != "none" ] && EX="--extra $7"
  $PY src/htr/train.py --out models/p2_ft_$2_s$4 --init $3 --epochs $6 --lr $5 --warmup 0.05 $COMMON $BANK \
     --extra data/ruess/train_AB.jsonl:0.03 $EX --seed $4 ;;
joint)         # $2 = Faulhaber round, $3 = seed, $4 = weight per line: the production recipe with the second hand mixed in (as in more_data_runs.sh)
  $PY src/htr/train.py --out models/f2_joint_$2_s$3 --init models/b4_bank/ep40_snapshot.pt --epochs 150 --lr 4e-4 --warmup 0.02 $COMMON $BANK \
     --extra data/ruess/train_AB.jsonl:0.03 --extra data/fh/train_$2.jsonl:$4 --seed $3 ;;
pretrain2)     # $2 = Faulhaber file tag, $3 = seed, $4 = epochs: as pretrain, fewer dictionary-only steps (the diary set is large now)
  $PY src/htr/train.py --out models/p1_fh_$2_s$3 --no-bernays --epochs ${4:-200} --lr 4e-4 --warmup 0.05 ${COMMON/--synth 0.35/--synth 0.25} \
     --extra data/ruess/train_AB.jsonl:0.03 --extra data/fh/train_$2.jsonl:1.0 --seed $3 ;;
pretrain3)     # $2 = Faulhaber file tag, $3 = seed, $4 = epochs: the larger network (29.5 M), padding-independent normalisation,
               # auxiliary CTC after layers 4 and 8, batch 16 (about 20 GiB at batch 24: does not fit beside a second run)
  $PY src/htr/train.py --out models/p1_big_$2_s$3 --no-bernays --epochs ${4:-400} --lr 4e-4 --warmup 0.03 --bs 16 --wd 0.01 --drop 0.1 --aug 0.8 \
     --ema 0.999 --steps-per-epoch 100 --eval-every 5 --synth 0.25 --mem-frac ${MEMFRAC:-0.5} \
     --norm masked --rnn 384 --layers 12 --heads 6 --inter 4,8 --inter-w 0.3 ${EXTRA:-} \
     --extra data/ruess/train_AB.jsonl:0.03 --extra data/fh/train_$2.jsonl:1.0 --seed $3 ;;
joint2)        # $2 = name, $3 = start model, $4 = seed, $5 = epochs, $6 = Faulhaber file:weight: the production recipe, start model and length free
  $PY src/htr/train.py --out models/f2_joint_$2_s$4 --init $3 --epochs $5 --lr 4e-4 --warmup 0.02 $COMMON $BANK \
     --extra data/ruess/train_AB.jsonl:0.03 --extra $6 --seed $4 ;;
score)         # $2 = model [$3 = check file]: dev figures by exposure, and the Faulhaber check lines
  $PY src/htr/buckets.py --model $2 --pages dev --lm models/lm --out reports/data/buckets_dev_$(basename $(dirname $2)).json
  # $3 = check file of the diary lines: check_v1z (cut at 1.35 x) for models trained on the zoomed lines (train_rNz), check_v1 otherwise
  $PY src/htr/eval_jsonl.py --model $2 --data data/fh/${3:-check_v1z}.jsonl --lm models/lm_fh ;;
*) echo "usage: $0 pretrain ROUND SEED [EPOCHS] | pretrain2 TAG SEED [EPOCHS] | pretrain3 TAG SEED [EPOCHS] | joint2 NAME MODEL SEED EPOCHS FILE:WEIGHT | finetune NAME MODEL SEED LR EPOCHS FILE:WEIGHT|none | joint ROUND SEED WEIGHT | score MODEL" ;;
esac
