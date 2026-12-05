#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Run a model on the eval in Valkyrie, then rebuild results/.

  tools/run.sh --model <provider/model> [options] [-- <extra valk run start args>]

  --model M        anthropic/... or openai/... (required)
  --mode M         fresh | resume | specialized (default fresh; comma-separate for several)
  --tasks IDS      comma-separated deal ids (default: every deal in the dataset)
  --dataset D      BENCHMARK/DATASET[@VERSION] (default multistep-revenue/eval-v1, latest)
  --count N        independent runs per mode (default 1)
  --concurrency N  max concurrent deals per run (default 5)
  --label L        label prefix; the mode is appended (default sweep-<model>; aggregation reads sweep-*)
  --agent A        override the agent picked from the model provider
  --no-wait        start the runs and exit without waiting or aggregating
  --dry-run        print the commands only
EOF
}

model= modes=fresh tasks= dataset=multistep-revenue/eval-v1 count=1 concurrency=5 label= agent= wait=1 dry=0 extra=()
while (($#)); do
  case "$1" in
    --model) model=$2; shift 2 ;;
    --mode) modes=$2; shift 2 ;;
    --tasks) tasks=$2; shift 2 ;;
    --dataset) dataset=$2; shift 2 ;;
    --count) count=$2; shift 2 ;;
    --concurrency) concurrency=$2; shift 2 ;;
    --label) label=$2; shift 2 ;;
    --agent) agent=$2; shift 2 ;;
    --no-wait) wait=0; shift ;;
    --dry-run) dry=1; shift ;;
    -h|--help) usage; exit 0 ;;
    --) shift; extra=("$@"); break ;;
    *) echo "unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done
[[ -n $model ]] || { usage >&2; exit 2; }

case "$model" in
  anthropic/*) default_agent=claude_code_ctx-v1.0.0; secret=(ANTHROPIC_API_KEY anthropic-api-key) ;;
  openai/*)    default_agent=codex_ctx-v1.0.0;       secret=(OPENAI_API_KEY openai-api-key) ;;
  *) echo "unsupported model provider: $model (use anthropic/... or openai/...)" >&2; exit 2 ;;
esac
agent=${agent:-$default_agent}

pids=()
IFS=, read -ra mode_list <<< "$modes"
for mode in "${mode_list[@]}"; do
  case "$mode" in fresh|resume|specialized) ;; *) echo "unknown mode: $mode" >&2; exit 2 ;; esac
  cmd=(valk run start --agent "$agent" --model "$model" --dataset "$dataset" --provider modal
       --concurrency "$concurrency" --count "$count" -k context_mode "$mode"
       --label "${label:-sweep-${model##*/}}-$mode" -s "${secret[@]}")
  [[ -n $tasks ]] && cmd+=(--task-ids "$tasks")
  ((wait)) && cmd+=(--follow)
  ((${#extra[@]})) && cmd+=("${extra[@]}")
  if ((dry)); then printf '%q ' "${cmd[@]}"; echo; continue; fi
  if ((wait)); then "${cmd[@]}" & pids+=($!); else "${cmd[@]}"; fi
done

((dry || !wait)) && exit 0
status=0
for pid in "${pids[@]}"; do wait "$pid" || status=1; done
cd "$(dirname "$0")/.."
dataset_name=${dataset%@*}
uv run --with matplotlib python tools/aggregate_results.py --dataset "${dataset_name##*/}" --label-prefix sweep-
exit $status
