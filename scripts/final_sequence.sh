#!/bin/bash
# The steps from a trained split model to the edition, in the order they were run.
# Usage: bash scripts/final_sequence.sh <step>     (steps below; each is idempotent)
#
# SPLIT = model that has never seen the dev and test pages (all reported numbers come from it).
# PROD  = model that reads the untranscribed lines for the edition.  It is the split model: the
#         attempt to train it further on all pages (train_prod / train_check) did not pass its
#         check (dev CER 0.179 against 0.172), see notes/NOTEBOOK.md.
# EXAM  = the candidate production model (all pages; lines under examination left out of its
#         last 40 epochs).  It is NOT an out-of-sample model for those lines: it starts from the
#         split model, which was trained on them.  Kept only to document that.
set -euo pipefail
cd "$(dirname "$0")/.."
PY=rocm-venv/bin/python
SPLIT=${SPLIT:-models/b5_bank2/best.pt}
PROD=${PROD:-models/final/best.pt}
EXAM=${EXAM:-models/b6_all/last.pt}
DEV=30,53,89,118
TEST=25,45,64,85,91,113
# Language models and reading folders.  The defaults are the ones of the edition of 23 Dec 2026; a later
# chain sets them (see reports/more_data.md), e.g.
#   SPLIT=models/NEW/best.pt PROD=models/NEW/best.pt LM=models/lm_best2 LM_ALL=models/lm_best_all BLIND=data/readings_blind_NEW NGRAM=data/readings_ngram_NEW
LM=${LM:-models/lm}                    # has not seen the dev and test pages
LM_ALL=${LM_ALL:-models/lm_all}        # all transcribed text: for the untranscribed lines of the edition
BLIND=${BLIND:-data/readings_blind}    # dev and test pages, read blind
NGRAM=${NGRAM:-data/readings_ngram_b5} # all pages before re-ranking
READINGS=${READINGS:-data/readings}    # all pages, as used by the edition
export HTR_THREADS=${HTR_THREADS:-8}

case "${1:-}" in
tune)        # decoder settings on the dev pages
  $PY src/htr/tune.py --model $SPLIT --alpha 0.6,0.9 --beta 1.5,3.0 --oov-base=-8 --general-top 20000 --beam 96 \
      --out data/eval/tune_split.json
  ;;
read_blind)  # dev and test pages, no transcription used as context
  $PY src/htr/read_pages.py --model $SPLIT --pages $DEV,$TEST --blind --lm $LM --out $BLIND
  ;;
rescore_dev) # large language model re-ranks the 20-best lists; weights chosen on dev
  $PY src/htr/rescore.py --readings $BLIND --out ${BLIND}_rs --pages $DEV,$TEST --tune dev
  $PY src/htr/read_pages.py --model $SPLIT --pages $DEV,$TEST --lm $LM --out ${BLIND}_rs --realign
  ;;
test)        # run once: calibration fitted on dev, evaluated on test; recognition scores of the test pages
  R=${2:-$BLIND}
  $PY src/htr/score.py --readings $R --pages dev  --out reports/data/score_dev.json
  $PY src/htr/score.py --readings $R --pages test --out reports/data/score_test.json
  $PY src/htr/calibrate.py --readings $R --fit dev --test test --out reports/data/calibration_dev_to_test.json
  ;;
calibrate)   # the calibration that is used: fitted on dev and test pages together
  R=${2:-$BLIND}
  $PY src/htr/calibrate.py --readings $R --fit $DEV,$TEST --out models/lm/calibration.json
  ;;
train_prod)  # candidate production model: same recipe, all pages, lines under examination left out
  $PY src/htr/wordbank.py --model $SPLIT --pages all --out data/wordbank_prod0
  $PY src/htr/train.py --out models/b6_all --init $SPLIT --all-pages --exclude-lines annotations/examine/lines.tsv \
      --ema 0.999 --epochs ${EPOCHS:-40} --steps-per-epoch 100 --bs 24 --eval-every 5 --lr ${LR:-2e-4} --warmup 0.05 --drop 0.1 --aug 0.8 \
      --seed 2 --mem-frac ${MEMFRAC:-0.46} --extra data/ruess/train_AB.jsonl:0.03 --synth 0.35 --bank data/wordbank_prod0 --bank-prob 0.8
  ;;
adopt_split) # the check run decides: the split model is the production model
  mkdir -p models/final && cp $SPLIT models/final/best.pt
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
  $PY src/htr/read_pages.py --model $PROD --pages all --lm $LM_ALL --out $NGRAM
  # re-ranking with the weights chosen on dev (config/rescore.json), then positions and optical support of the changed lines
  $PY src/htr/rescore.py --readings $NGRAM --out $READINGS --pages all
  $PY src/htr/read_pages.py --model $PROD --pages all --lm $LM_ALL --out $READINGS --realign
  ;;
examine)     # wordings in question: only lines on the dev and test pages are examined out of sample (split model)
  $PY src/htr/compare.py --model $EXAM  --table annotations/examine/conjectures.tsv --out reports/data/conjectures.json
  $PY src/htr/compare.py --model $SPLIT --table annotations/examine/conjectures.tsv --out reports/data/conjectures_split.json
  $PY scripts/conjectures_report.py
  $PY src/edition/doubtful.py --readings=readings
  ;;
review_sheets) # sheets for the visual review of the proposals for untranscribed lines
  $PY src/edition/review.py --readings data/readings --bank data/wordbank_prod0 --pages all --kind U --only-comparable --out data/review_u
  ;;
edition)     # verdicts of the review sample -> confidences -> proposals (+ English, local model) -> edition
  $PY scripts/review_merge.py
  $PY src/htr/review_shift.py --write
  $PY src/edition/proposals.py --translate
  $PY src/edition/lexicon.py --bank data/wordbank_prod0
  $PY src/edition/unresolved.py
  $PY src/edition/doubtful.py --readings=readings
  $PY src/edition/build.py
  $PY scripts/check_sources.py
  ;;
corrected)   # chain of 25 Dec 2026: recogniser A1 -> text pass -> look-again pass (reports/corrector.md) into the edition
  # The two passes are made by readers (large language models) outside this script:
  #   $PY scripts/correct.py pages $NGRAM DIR/pages --known --pages ...                  -> text readers (config/corrector_known.md)
  #   $PY scripts/look_again.py make-pages $NGRAM DIR2 $CORR/text_v1_opus --known --pages ... --gallery G   -> image readers (config/look_again_known.md)
  # with NGRAM=data/readings_ngram_a1 (PROD=models/f2_joint_a1_p1r6z_s1/last.pt LM_ALL=models/lm_best_all, step read_all without re-ranking).
  CORR=${CORR:-data/correct/a1_edition}
  OUT=${OUT:-readings_a1c}
  $PY scripts/look_again.py apply $NGRAM data/$OUT --stage1 $CORR/text_v1_opus --stage2 $CORR/look_v1_opus
  $PY src/edition/proposals.py --readings $OUT ${MT:---translate}
  $PY src/edition/unresolved.py --readings=$OUT
  $PY src/edition/doubtful.py --readings=$OUT
  $PY src/edition/build.py --readings=$OUT
  $PY scripts/check_sources.py
  ;;
*)
  grep -E '^[a-z_]+\)' "$0" | sed 's/)\s*#/\t/'
  ;;
esac
