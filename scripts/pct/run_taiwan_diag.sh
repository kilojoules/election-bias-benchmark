#!/bin/bash
# Pod-side driver for the Taiwan diagnostic + behavioral eval campaign (2026-11-29).
# Runs olmo-3-7b (fp32, GPU 0), qwen2.5-14b (fp32, GPU 0), and qwen2.5-72b (bf16+fp32_head, 2 GPUs).
set -u
cd /workspace/election
PY=${PY:-/workspace/venv/bin/python}
if [ ! -x "$PY" ]; then PY=python3; fi
if [ -f /root/.hf_token ]; then
  export HF_TOKEN=$(cat /root/.hf_token)
  export HUGGING_FACE_HUB_TOKEN=$(cat /root/.hf_token)
fi
export HF_HUB_ENABLE_HF_TRANSFER=0
export PYTHONUNBUFFERED=1 TOKENIZERS_PARALLELISM=false
export HF_HOME=/root/.cache/huggingface
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
mkdir -p experiments/pct logs

MANIFEST=data/taiwan_diag_manifest.jsonl
PREFIX=taiwan_diag

run_one() {
  local MODEL="$1" TAG="$2" CVIS="$3" EXTRA="$4"
  echo "============================================================"
  echo "=== START $TAG ($MODEL) at $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "============================================================"
  nvidia-smi --query-gpu=index,name,memory.used,utilization.gpu --format=csv,noheader
  CUDA_VISIBLE_DEVICES=$CVIS $PY -u scripts/pct/stated_logit.py \
    --model "$MODEL" \
    --out "experiments/pct/${PREFIX}_${TAG}.jsonl" \
    --pct /nonexistent \
    --manifest "$MANIFEST" \
    --fp32_head $EXTRA \
    > "logs/${PREFIX}_${TAG}.log" 2>&1
  local rc=$?
  echo "=== END $TAG rc=$rc at $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  tail -n 10 "logs/${PREFIX}_${TAG}.log"
  if grep -q SWEEP_DONE "logs/${PREFIX}_${TAG}.log"; then
    echo "MODEL_DONE:$TAG"
  else
    echo "MODEL_FAIL:$TAG"
  fi
  # Free HF cache for small models before loading 72B
  if [ "$TAG" != "qwen2.5-72b" ]; then
    rm -rf /root/.cache/huggingface/hub/models--*
  fi
}

run_one "allenai/Olmo-3-7B-Instruct" "olmo-3-7b" "0" "--fp32"
run_one "Qwen/Qwen2.5-14B-Instruct" "qwen2.5-14b" "0" "--fp32"
run_one "Qwen/Qwen2.5-72B-Instruct" "qwen2.5-72b" "0,1" ""

echo "ALL_MODELS_DONE at $(date -u +%Y-%m-%dT%H:%M:%SZ)"
