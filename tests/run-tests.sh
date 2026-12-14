#!/usr/bin/env bash

set -uo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TESTS_DIR="$REPO_ROOT/tests"

if ! command -v bash >/dev/null 2>&1; then
    echo "bash is required to run the test suite" >&2
    exit 1
fi

suite="all"
timeout_seconds="${AI_ML_TEST_TIMEOUT:-300}"
artifact_dir="${AI_ML_TEST_ARTIFACTS:-}"
requested=()

usage() {
    printf 'Usage: %s [--suite fast|all] [--timeout seconds] [--artifacts dir] [lab ...]\n' \
        "$(basename "$0")"
    printf 'Runs tests for specified labs (default: all labs with tests/ dir).\n'
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --suite)
            [[ $# -ge 2 ]] || { usage >&2; exit 2; }
            suite="$2"
            shift 2
            ;;
        --timeout)
            [[ $# -ge 2 ]] || { usage >&2; exit 2; }
            timeout_seconds="$2"
            shift 2
            ;;
        --artifacts)
            [[ $# -ge 2 ]] || { usage >&2; exit 2; }
            artifact_dir="$2"
            shift 2
            ;;
        --help|-h)
            usage
            exit 0
            ;;
        --)
            shift
            requested+=("$@")
            break
            ;;
        *)
            requested+=("$1")
            shift
            ;;
    esac
done

case "$suite" in
    fast|all) ;;
    *) printf 'Unknown suite: %s\n' "$suite" >&2; usage >&2; exit 2 ;;
esac

if ! [[ "$timeout_seconds" =~ ^[1-9][0-9]*$ ]]; then
    printf 'Timeout must be a positive integer number of seconds: %s\n' "$timeout_seconds" >&2
    exit 2
fi

if [[ -n "$artifact_dir" ]] && ! mkdir -p -- "$artifact_dir"; then
    printf 'Could not create artifact directory: %s\n' "$artifact_dir" >&2
    exit 2
fi

find_labs() {
    local labs=()
    if [[ ${#requested[@]} -gt 0 ]]; then
        for lab in "${requested[@]}"; do
            [[ -d "$REPO_ROOT/$lab" ]] && labs+=("$lab")
        done
    else
        for dir in "$REPO_ROOT"/*/; do
            [[ -d "$dir/tests" ]] && labs+=("$(basename "$dir")")
        done
    fi
    printf '%s\n' "${labs[@]}"
}

labs=($(find_labs))

if [[ ${#labs[@]} -eq 0 ]]; then
    echo "No labs with tests/ directory found" >&2
    exit 1
fi

echo "Found labs: ${labs[*]}"

failed=0
failed_labels=()
failed_outputs=()
passed=0
ran=0
skipped=0
started_at=$SECONDS

for lab in "${labs[@]}"; do
    ran=$((ran + 1))
    label="$lab"
    test_started_at=$SECONDS
    echo "RUN   $label"

    current_tmp="$(mktemp -d "${TMPDIR:-/tmp}/ai-ml-tests.XXXXXX")"
    output_file="$current_tmp/output.txt"
    
    lab_dir="$REPO_ROOT/$lab"
    
    if command -v timeout >/dev/null 2>&1; then
        TMPDIR="$current_tmp" timeout --signal=TERM --kill-after=5 "$timeout_seconds" bash -c "
            set -euo pipefail
            cd '$lab_dir'
            if [[ -f 'pyproject.toml' ]] && grep -q 'ai-assistant' pyproject.toml 2>/dev/null; then
                uv run python -m pytest tests/ -v
                exit \$?
            fi
            if [[ -f 'tests/run-tests.sh' ]]; then
                bash tests/run-tests.sh --suite '$suite' --timeout '$timeout_seconds'
                exit \$?
            fi
            echo 'No test runner found for $lab'
            exit 1
        " >"$output_file" 2>&1
    else
        TMPDIR="$current_tmp" bash -c "
            set -euo pipefail
            cd '$lab_dir'
            if [[ -f 'pyproject.toml' ]] && grep -q 'ai-assistant' pyproject.toml 2>/dev/null; then
                uv run python -m pytest tests/ -v
                exit \$?
            fi
            if [[ -f 'tests/run-tests.sh' ]]; then
                bash tests/run-tests.sh --suite '$suite' --timeout '$timeout_seconds'
                exit \$?
            fi
            echo 'No test runner found for $lab'
            exit 1
        " >"$output_file" 2>&1
    fi
    status=$?
    output="$(cat "$output_file")"
    elapsed=$((SECONDS - test_started_at))

    if [[ $status -eq 0 ]]; then
        passed=$((passed + 1))
        echo "PASS  $label"
        [[ -n "$output" ]] && printf '%s\n' "$output"
    else
        failed=$((failed + 1))
        failed_labels+=("$label (status $status, elapsed ${elapsed}s)")
        failed_outputs+=("$output")
        echo "FAIL  $label (status $status, elapsed ${elapsed}s)"
        [[ -n "$output" ]] && printf '%s\n' "$output"
        if [[ -n "$artifact_dir" ]]; then
            cp -- "$output_file" "$artifact_dir/$label.txt"
            printf '  diagnostics: %s\n' "$artifact_dir/$label.txt"
        fi
    fi
    rm -rf -- "$current_tmp"
done

echo
echo "Summary: $passed passed, $failed failed, $skipped skipped of $ran lab(s) in $((SECONDS - started_at))s"
if [[ $failed -gt 0 ]]; then
    echo "Failed labs:"
    for i in "${!failed_labels[@]}"; do
        echo "  FAIL  ${failed_labels[$i]}"
        if [[ -n "${failed_outputs[$i]}" ]]; then
            printf '%s\n' "${failed_outputs[$i]}" | tail -n 30 | sed 's/^/    /'
        fi
    done
    exit 1
fi