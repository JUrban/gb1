# Building the local server on the R9700

This host has the ROCm 10.2 Python packages for PyTorch and a working gfx1201 GPU. The server requires the matching headers as well. These commands keep the development package outside the shared Python environment and outside the repository. They assume Bash, `uv`, CMake 3.28, GNU C++ 13 and the existing Python 3.12 environment. Set `ROOT` to the checkout and `WORK` to a new private build directory.

```bash
set -eo pipefail
umask 077
export VENV=/project/rocm-venv
export PATH="$VENV/bin:$PATH"
mkdir -p "$WORK"
cd "$WORK"
git clone --depth 1 --branch b13710 https://github.com/ggml-org/llama.cpp.git
test "$(git -C llama.cpp rev-parse HEAD)" = 5090ef2882aa8c665218b633b840ef48afd186c0
export PYTHONPATH="$PWD/build-python"
uv pip install --target "$PYTHONPATH" --no-deps \
  --index-url https://download.pytorch.org/whl/rocm10.2/ 'rocm-sdk-devel==10.2.0'
for name in _rocm_sdk_core _rocm_sdk_libraries; do
  ln -s "$VENV/lib/python3.12/site-packages/$name" "$PYTHONPATH/$name"
done
python -m rocm_sdk init
```

Wait for installation and expansion to finish. On this host the compiler otherwise selects a GCC 14 directory missing its matching C++ headers. Use the complete GCC 13 installation for HIP.

```bash
ROCM_PATH=$(python -m rocm_sdk path --root)
export ROCM_PATH
export HIP_PATH="$ROCM_PATH"
export PATH="$ROCM_PATH/bin:$ROCM_PATH/llvm/bin:$ROCM_PATH/lib/llvm/bin:$PATH"
export HIPCXX="$ROCM_PATH/llvm/bin/clang++"
export LD_LIBRARY_PATH="$ROCM_PATH/lib:$VENV/lib/python3.12/site-packages/_rocm_sdk_core/lib:$VENV/lib/python3.12/site-packages/_rocm_sdk_libraries/lib"
# The development wheel has the shared objects, but not their kernel directories.
for name in rocblas hipblaslt; do
  target="$VENV/lib/python3.12/site-packages/_rocm_sdk_libraries/lib/$name/library"
  test -d "$target"
  mkdir -p "$ROCM_PATH/lib/$name"
  if [ ! -e "$ROCM_PATH/lib/$name/library" ]; then
    ln -s "$target" "$ROCM_PATH/lib/$name/library"
  fi
done
cmake -S llama.cpp -B hip-build -DCMAKE_BUILD_TYPE=Release \
  "-DCMAKE_HIP_FLAGS_RELEASE=-O3 -DNDEBUG" \
  -DGGML_HIP=ON -DGPU_TARGETS=gfx1201 -DCMAKE_HIP_FLAGS=--gcc-install-dir=/usr/lib/gcc/x86_64-linux-gnu/13 \
  -DCMAKE_HIP_COMPILER_ROCM_ROOT="$ROCM_PATH" -DCMAKE_PREFIX_PATH="$ROCM_PATH" \
  -DLLAMA_BUILD_UI=OFF -DLLAMA_USE_PREBUILT_UI=OFF -DLLAMA_BUILD_EXAMPLES=OFF \
  -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_APP=OFF -DLLAMA_OPENSSL=OFF -DGGML_HIP_RCCL=OFF
grep '^HIP_FLAGS' hip-build/ggml/src/ggml-hip/CMakeFiles/ggml-hip.dir/flags.make
taskset -c 0-35 cmake --build hip-build -j 28 --target llama-server
hip-build/bin/llama-server --list-devices
```

The build above lists `ROCm0: AMD Radeon AI PRO R9700 (32624 MiB, 32548 MiB free)`. The first service start loaded both files but failed its first artificial text request. The HIP runtime looked for Tensile kernels next to the development libraries. The two directory links above fix that in this private SDK installation. No change to the shared venv. The relaunched server also restricts CORS to localhost. Both GGUF digests passed before the restart. The immediate retry checked that both files were unchanged by device, inode, size and modification time.

Check that the generated HIP compilation flags include `-O3`. On this host the original Release configuration had `-O3` for C and C++ but **empty HIP release flags**. After resolving the missing libraries the first build passed synthetic text and image checks but generated only 1.54 and 1.55 tokens/s. One of the initial page prompts had processed only 950 tokens after 66 s. Both pending requests were stopped during prefill. No manuscript answer was returned or cached. We repeated the checks with the explicit HIP release flags above, leaving the model, projector, prompts, slots and generation settings fixed.

## Weights and startup

Use [the pinned GGUF revision](https://huggingface.co/abacusai/Qwen4-35B-A3B-GGUF/tree/2d00a7d9237310d0fd10af801655b164720c65ce). Place `Qwen4-35B-A3B-Q5_K_M.gguf` and `mmproj-Qwen4-35B-A3B-F16.gguf` in a private directory `MODELS`. Ignore the size of the model name when budgeting memory. The weights alone occupy 40,837,766,432 bytes. In this build the large per-layer token embedding is an input tensor. Leave it memory-mapped on the host.

The [launcher](serve.sh) checks both SHA-256 digests and binds the offline server on loopback. Keep the port local. No credentials, remote download, public UI or on-disk prompt cache are required. Server logs may contain input material.

```bash
D="$ROOT/advice/adviser/44-local-qwen"
taskset -c 0-35 "$D/serve.sh" "$PWD/hip-build/bin/llama-server" "$MODELS" >server.log 2>&1 &
server_pid=$!
until curl -q --noproxy '*' -sf -m 5 http://127.0.0.1:18765/health >/dev/null; do
  kill -0 "$server_pid"
  sleep 3
done
python "$D/smoke.py"
```

The smoke check sends a small arithmetic problem and an artificial image. After both pass, run the [prepared passes](README.md) from the checkout. Use `kill "$server_pid"` from the launching shell to release memory when finished.

## First measured use on this machine

The explicitly optimised build of the same upstream revision passed the two synthetic checks in **1.453 and 1.403 seconds** respectively (previous build 13.695 and 21.362). The server reported 26.38 and 29.84 generated tokens/s on those short requests after prefill. The first cold page requests were slower than later requests on the same pages. With two simultaneous slots the actual page comparison gave

| Arm | Calls | Prompt tokens | Reused prefix | Prefill | Generated | Median generation rate per request | Elapsed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Whole page | 17 | 81,981 | 58,008 | 23,973 | 6,982 | 40.64 tokens/s | 119.3 s |
| Target group | 17 | 31,120 | 16,150 | 14,970 | 6,661 | 40.74 tokens/s | 97.9 s |

The whole page took about 30 seconds per page including replies, averaged over this batch of four. The per-request generation rate excludes prompt processing and cannot be summed over slots to obtain elapsed time. All requests were sent to the server. Reused prefix here means llama.cpp's prompt cache. The reader's own disk cache started empty. There was no active model training or other GPU inference at the same time. Speed is specific to these page sizes and this server build.

The configuration used in the live test was [946fa84](https://github.com/JUrban/gb1/commit/946fa84). It uses the default image token budget. The server warned that direct depthwise convolution was unavailable and disabled that optimisation. The server also suggested at least 1,024 visual tokens per image for grounding. We did not change the preset for the four-page test.
