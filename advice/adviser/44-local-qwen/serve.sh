#!/usr/bin/env bash
# Start the private reader after verifying both pinned GGUFs.
set -euo pipefail
umask 077
bin=$(realpath "${1:?path to llama-server}")
dir=$(realpath "${2:?model directory}")
cd "$dir"
sha256sum --check <<'DIGESTS'
77b6d9473c21d3071476250f93e4e582efc025b800e0c50af394812232838ea8  Qwen4-35B-A3B-Q5_K_M.gguf
2cbab98319622627295d8bc182e79e504e5417c868633119fe1c0037561f1855  mmproj-Qwen4-35B-A3B-F16.gguf
DIGESTS
# Limit inherited settings. In particular do not inherit API credentials,
# network options, or arbitrary LLAMA_ARG_* options from the caller.
exec env -i HOME="$HOME" PATH="$PATH" LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" \
  ROCM_PATH="${ROCM_PATH:-}" HIP_PATH="${HIP_PATH:-}" OMP_NUM_THREADS=1 \
  "$bin" --offline --host 127.0.0.1 --port 18765 --no-webui --no-slots --cors-origins localhost \
  -m Qwen4-35B-A3B-Q5_K_M.gguf --mmproj mmproj-Qwen4-35B-A3B-F16.gguf \
  --alias gb1-qwen4-q5 -ngl 99 -fa on -c 32768 -np 2 -t 12 -tb 16 \
  --no-context-shift --cache-ram 4096 --jinja --reasoning off
