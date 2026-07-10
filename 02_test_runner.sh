#!/bin/bash
###############################################################################
# 02_test_runner.sh
# Purpose : Orchestrate execution of a test suite, capture pass/fail counts,
#           and produce a clean summary + correct exit code for CI/CD.
# Usage   : ./02_test_runner.sh [path_to_test_dir]
###############################################################################

set -uo pipefail   # NOTE: no 'set -e' here — we want to keep running tests
                    # even if one fails, then report a summary at the end.

TEST_DIR="${1:-./tests}"
RESULTS_LOG="/tmp/test_results_$(date +%Y%m%d_%H%M%S).log"
PASS_COUNT=0
FAIL_COUNT=0
FAILED_TESTS=()

log() {
    echo "[$(date '+%H:%M:%S')] $*" | tee -a "$RESULTS_LOG"
}

# --- cleanup trap: always runs, even on Ctrl+C or unexpected exit -----------
cleanup() {
    log "Cleaning up temporary test artifacts..."
    rm -rf /tmp/test_tmp_*
}
trap cleanup EXIT

run_test() {
    local test_script="$1"
    local test_name
    test_name=$(basename "$test_script")

    log "RUNNING: $test_name"
    if bash "$test_script" >> "$RESULTS_LOG" 2>&1; then
        log "PASS   : $test_name"
        PASS_COUNT=$((PASS_COUNT + 1))
    else
        log "FAIL   : $test_name (exit code $?)"
        FAIL_COUNT=$((FAIL_COUNT + 1))
        FAILED_TESTS+=("$test_name")
    fi
}

main() {
    log "=== Test run started: $TEST_DIR ==="

    if [ ! -d "$TEST_DIR" ]; then
        log "ERROR: Test directory '$TEST_DIR' does not exist."
        exit 2
    fi

    # Find and run every *.sh test case in the directory
    shopt -s nullglob
    local test_files=("$TEST_DIR"/*.sh)
    shopt -u nullglob

    if [ ${#test_files[@]} -eq 0 ]; then
        log "No test scripts found in $TEST_DIR"
        exit 2
    fi

    for test_file in "${test_files[@]}"; do
        run_test "$test_file"
    done

    log "=== Summary ==="
    log "Passed: $PASS_COUNT | Failed: $FAIL_COUNT"

    if [ "$FAIL_COUNT" -gt 0 ]; then
        log "Failed tests:"
        for t in "${FAILED_TESTS[@]}"; do
            log "  - $t"
        done
        exit 1   # non-zero exit tells CI/CD the build failed
    fi

    log "All tests passed."
    exit 0
}

main
