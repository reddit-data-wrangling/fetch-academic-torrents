#!/usr/bin/env bash
set -euo pipefail
study_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd -- "$study_dir/../.." && pwd)"
output_dir="${1:-$repo_root/data/derived/wikipedia-protection}"
python_bin="${PYTHON:-$study_dir/.venv/bin/python}"
"$python_bin" "$study_dir/retrieve.py" --out "$output_dir"
julia --project="$study_dir" -t "${JULIA_STUDY_THREADS:-8}" "$study_dir/fit.jl" "$output_dir"
julia --project="$study_dir" "$study_dir/diagnose.jl" "$output_dir/lda"
"$python_bin" "$study_dir/report.py" "$output_dir"
