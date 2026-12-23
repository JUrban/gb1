#!/bin/bash
# The steps from a trained split model to the edition, in the order they were run.
# Usage: bash scripts/final_sequence.sh <step>     (steps below; each is idempotent)
#
# SPLIT = model that has never seen the dev and test pages (all reported numbers come from it)
# PROD  = model trained on all transcribed lines except those under examination (reads the
#         untranscribed lines for the edition)
set -euo pipefail
cd "$(dirname "$0")/.."
PY=rocm-venv/bin/python
SPLIT=${SPLIT:-models/b5_bank2/best.pt}
PROD=${PROD:-models/final/best.pt}
DEV=30,53,89,118
TEST=25,45,64,85,91,113
export HTR_THREADS=${HTR_THREADS:-8}

case "${1:-}" in
tune)        # decoder settings on the dev pages
  $PY src/htr/tune.py --model $SPLIT --alpha 0.6,0.9 --beta 1.5,3.0 --oov-base=-8 --general-top 20000 --beam 96 \
      --out data/eval/tune_split.json
  ;;
read_blind)  # dev and test pages, no transcription used as context
  $PY src/htr/read_pages.py --model $SPLIT --pages $DEV,$TEST --blind --out data/readings_blind
  ;;
rescore_dev) # large language model re-ranks the 20-best lists; weights chosen on dev
  $PY src/htr/rescore.py --readings data/readings_blind --out data/readings_blind_rs --pages $DEV,$TEST --tune dev
  $PY src/htr/read_pages.py --model $SPLIT --pages $DEV,$TEST --out data/readings_blind_rs --realign
  ;;
test)        # run once: calibration fitted on dev, evaluated on test; recognition scores of the test pages
  R=${2:-data/readings_blind}
  $PY src/htr/score.py --readings $R --pages dev  --out reports/data/score_dev.json
  $PY src/htr/score.py --readings $R --pages test --out reports/data/score_test.json
  $PY src/htr/calibrate.py --readings $R --fit dev --test test --out reports/data/calibration_dev_to_test.json
  ;;
calibrate)   # the calibration that is used: fitted on dev and test pages together
  R=${2:-data/readings_blind}
  $PY src/htr/calibrate.py --readings $R --fit $DEV,$TEST --out models/lm/calibration.json
  ;;
train_prod)  # production model: same recipe, all pages, lines under examination left out
  $PY src/htr/wordbank.py --model $SPLIT --pages all --out data/wordbank_prod0
  $PY src/htr/train.py --out models/b6_all --init $SPLIT --all-pages --exclude-lines annotations/examine/lines.tsv \
      --ema 0.999 --epochs ${EPOCHS:-40} --steps-per-epoch 100 --bs 24 --eval-every 5 --lr ${LR:-2e-4} --warmup 0.05 --drop 0.1 --aug 0.8 \
      --seed 2 --mem-frac ${MEMFRAC:-0.46} --extra data/ruess/train_AB.jsonl:0.03 --synth 0.35 --bank data/wordbank_prod0 --bank-prob 0.8
  mkdir -p models/final && cp models/b6_all/last.pt models/final/best.pt
  ;;
bank_split)  # word crops of the training pages cut with the split model (cut-and-paste lines; known outlines for blind review sheets)
  $PY src/htr/wordbank.py --model $SPLIT --pages train --out data/wordbank_b5
  ;;
train_check) # the same recipe with the dev and test pages held out: does continuing the training this way hurt?
  $PY src/htr/train.py --out models/b6_check --init $SPLIT \
      --ema 0.999 --epochs ${EPOCHS:-40} --steps-per-epoch 100 --bs 24 --eval-every 5 --lr ${LR:-2e-4} --warmup 0.05 --drop 0.1 --aug 0.8 \
      --seed 2 --mem-frac ${MEMFRAC:-0.46} --extra data/ruess/train_AB.jsonl:0.03 --synth 0.35 --bank data/wordbank_b5 --bank-prob 0.8
  ;;
read_all)    # every page with the production model and the language model that includes all transcribed text
  $PY src/htr/wordbank.py --model $PROD --pages all --out data/wordbank_all
  $PY src/htr/read_pages.py --model $PROD --pages all --lm models/lm_all --out data/readings_ngram
  # re-ranking with the weights chosen on dev (config/rescore.json), then positions and optical support of the changed lines
  $PY src/htr/rescore.py --readings data/readings_ngram --out data/readings --pages all
  $PY src/htr/read_pages.py --model $PROD --pages all --out data/readings --realign
  ;;
conjectures) # alternative wordings of lines under examination, scored by a model that has not seen those lines
  $PY src/htr/compare.py --model $PROD --table annotations/examine/conjectures.tsv --out reports/data/conjectures.json
  ;;
edition)
  $PY src/edition/proposals.py
  $PY src/edition/lexicon.py
  $PY src/edition/unresolved.py
  $PY src/edition/build.py
  ;;
*)
  grep -E '^[a-z_]+\)' "$0" | sed 's/)\s*#/\t/'
  ;;
esac
