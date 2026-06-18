#!/usr/bin/env bash
# Runs every non-server, non-GPU-required practical in sequence and prints a
# summary at the end. Skips:
#   - FastAPI servers (need uvicorn + a client)
#   - Streamlit apps (need a browser)
#   - TF CIFAR transfer learning (multi-minute on CPU)
# Run from the repo root:
#   bash scripts/run_all_lightweight.sh
set -u
cd "$(dirname "$0")/.."

PASS=()
FAIL=()

run() {
    local label="$1"; shift
    echo
    echo "=========================="
    echo "RUN: $label"
    echo "=========================="
    if "$@"; then
        PASS+=("$label")
    else
        FAIL+=("$label")
    fi
}

run "01 modern-python: typing"        uv run python 01-modern-python/practicals/01_typing_and_dataclasses.py
run "01 modern-python: stdlib"        uv run python 01-modern-python/practicals/02_stdlib_tour.py
# 03_async_io.py hits the public internet (httpbin); skipped here.

run "02 numpy: fundamentals"          uv run python 02-numpy/practicals/01_fundamentals.py
run "02 numpy: broadcasting"          uv run python 02-numpy/practicals/02_broadcasting_and_axes.py
run "02 numpy: problems"              uv run python 02-numpy/practicals/03_problems.py

run "03 pandas: fundamentals"         uv run python 03-pandas/practicals/01_fundamentals.py
run "03 pandas: groupby/joins"        uv run python 03-pandas/practicals/02_groupby_and_joins.py
run "03 pandas: case study"           uv run python 03-pandas/practicals/case_study.py

run "04 matplotlib: anatomy"          uv run python 04-matplotlib/practicals/01_anatomy.py
run "04 matplotlib: chart zoo"        uv run python 04-matplotlib/practicals/02_chart_zoo.py
run "04 matplotlib: storytelling"     uv run python 04-matplotlib/practicals/03_storytelling.py

run "05 seaborn: axes-level"          uv run python 05-seaborn/practicals/01_axes_level.py
run "05 seaborn: figure-level"        uv run python 05-seaborn/practicals/02_figure_level.py
run "05 seaborn: polish"              uv run python 05-seaborn/practicals/03_polish.py

run "06 sklearn: pipeline basics"     uv run python 06-scikit-learn/practicals/01_pipeline_basics.py
run "06 sklearn: cv + tuning"         uv run python 06-scikit-learn/practicals/02_cv_and_tuning.py
run "06 sklearn: full workflow"       uv run python 06-scikit-learn/practicals/03_full_workflow.py

# TF MNIST is a few minutes on CPU; uncomment if you have the time.
# run "07 tensorflow: mnist basics"   uv run python 07-tensorflow/practicals/01_mnist_basics.py
# run "07 tensorflow: custom loop"    uv run python 07-tensorflow/practicals/03_custom_loop.py

echo
echo "=========================="
echo "SUMMARY"
echo "=========================="
echo "PASSED (${#PASS[@]}):"
printf '  - %s\n' "${PASS[@]}"
if [ "${#FAIL[@]}" -gt 0 ]; then
    echo "FAILED (${#FAIL[@]}):"
    printf '  - %s\n' "${FAIL[@]}"
    exit 1
fi
