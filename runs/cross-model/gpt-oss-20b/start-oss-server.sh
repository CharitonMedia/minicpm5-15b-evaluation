#!/usr/bin/env bash
set -euo pipefail
root=/home/patrick/benchmarks/minicpm5-15b-evaluation
dest=/home/patrick/models/gpt-oss-20b-GGUF/gpt-oss-20b-mxfp4.gguf
sha=be37a636aca0fc1aae0d32325f82f6b4d21495f06823b5fbc1898ae0303e9935
url=https://huggingface.co/ggml-org/gpt-oss-20b-GGUF/resolve/99af43c4d8bba16002d00e662dc17316860ca651/gpt-oss-20b-mxfp4.gguf
if ! test -f "$dest"; then
  curl -fL --retry 2 --connect-timeout 20 -C - "$url" -o "$dest.partial"
  printf '%s  %s\n' "$sha" "$dest.partial" | sha256sum -c
  mv "$dest.partial" "$dest"
else
  printf '%s  %s\n' "$sha" "$dest" | sha256sum -c
fi
export CUDA_VISIBLE_DEVICES=0
exec /home/patrick/inference-lab/gpt-oss-120b-parity/build-cuda/bin/llama-server \
    --model "$dest" --alias gpt-oss-20b --host 127.0.0.1 --port 18826 \
    --n-gpu-layers 999 --ctx-size 131072 --parallel 1 --jinja --reasoning-format deepseek --reasoning-budget -1
