#!/usr/bin/env bash

if [[ -z "${AI_ML_TEST_HELPERS_SOURCED:-}" ]]; then
AI_ML_TEST_HELPERS_SOURCED=1

AI_ML_TEST_FAILURES=0
AI_ML_TEST_COUNT=0

fail() {
    AI_ML_TEST_FAILURES=$((AI_ML_TEST_FAILURES + 1))
    printf '    FAIL: %s\n' "$*" >&2
}

skip_test() {
    printf '    SKIP: %s\n' "$1"
}

assert_eq() {
    local expected="$1" actual="$2" message="${3:-values differ}"
    if [[ "$expected" != "$actual" ]]; then
        fail "$message (expected: $(printf '%q' "$expected"), actual: $(printf '%q' "$actual"))"
    fi
}

assert_ne() {
    local unexpected="$1" actual="$2" message="${3:-values should differ}"
    if [[ "$unexpected" == "$actual" ]]; then
        fail "$message (both were: $(printf '%q' "$actual"))"
    fi
}

assert_status() {
    local expected="$1" actual="$2" message="${3:-unexpected exit status}"
    if [[ "$expected" != "$actual" ]]; then
        fail "$message (expected status $expected, got $actual)"
    fi
}

assert_file_exists() {
    local path="$1"
    [[ -e "$path" ]] || fail "expected to exist: $path"
}

assert_file_missing() {
    local path="$1"
    [[ ! -e "$path" ]] || fail "expected to be absent: $path"
}

assert_contains() {
    local haystack="$1" needle="$2" message="${3:-substring not found}"
    if [[ "$haystack" != *"$needle"* ]]; then
        fail "$message (looked for $(printf '%q' "$needle") in $(printf '%q' "$haystack"))"
    fi
}

assert_not_contains() {
    local haystack="$1" needle="$2" message="${3:-unexpected substring found}"
    if [[ "$haystack" == *"$needle"* ]]; then
        fail "$message (found $(printf '%q' "$needle"))"
    fi
}

assert_file_contains() {
    local path="$1" needle="$2" message="${3:-substring not found}"
    if [[ ! -f "$path" ]]; then
        fail "$message (no such file: $path)"
        return 0
    fi
    if ! grep -qF -- "$needle" "$path"; then
        fall "$message ($(basename "$path") does not contain $(printf '%q' "$needle"))"
    fi
}

run_tests() {
    local fn
    while IFS= read -r fn; do
        AI_ML_TEST_COUNT=$((AI_ML_TEST_COUNT + 1))
        printf '  %s\n' "$fn"
        "$fn"
    done < <(declare -F | awk '{ print $3 }' | grep '^test_' | sort)

    if [[ "$AI_ML_TEST_FAILURES" -gt 0 ]]; then
        printf '  %s assertion(s) failed across %s test(s)\n' \
            "$AI_ML_TEST_FAILURES" "$AI_ML_TEST_COUNT" >&2
        return 1
    fi
    printf '  %s test(s) passed\n' "$AI_ML_TEST_COUNT"
    return 0
}

fi