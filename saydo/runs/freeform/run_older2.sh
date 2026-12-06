#!/bin/bash
# Second older-model batch (2026-12-07): o3 and GPT-5 first (both shut down 2026-12-11), then the other four.
cd "$(dirname "$0")/../../.."
for g in o3,gpt5 gpt6sol,gpt61sol,opus46,fable5; do
  for k in asked free fact base options; do
    uv run saydo/src/freeform.py run --kind $k --models $g >> saydo/runs/freeform/full_run_older2_$k.log 2>&1
  done
  echo "GROUP DONE $g $(date -u +%FT%TZ)" >> saydo/runs/freeform/full_run_older2_progress.log
done
echo ALL DONE >> saydo/runs/freeform/full_run_older2_progress.log
