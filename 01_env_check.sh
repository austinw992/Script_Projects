#!/bin/bash
###############################################################################
# 01_env_check.sh
# Purpose : Validate that the test environment has required tools/services
#           available BEFORE running a test suite. Fails fast with a clear
#           exit code so CI/CD can stop early instead of running doomed tests.
# Usage   : ./01_env_check.sh
###############################################################################

set -euo pipefail   # exit on error, undefined var, or failed pipe command

LOG_FILE="/tmp/env_check_$(date +%Y%m%d_%H%M%S).log"
REQUIRED_CMDS=("curl" "python3" "git" "docker")
REQUIRED_PORT=8080          # example: app under test listens here
REQUIRED_URL="http://localhost:${REQUIRED_PORT}/health"

# --- helper: timestamped logging to console + file --------------------------
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$LOG_FILE"
}

# --- helper: check a single command exists -----------------------------------
check_command() {
    local cmd="$1"
    if command -v "$cmd" >/dev/null 2>&1; then
        log "OK   : '$cmd' is installed ($(command -v "$cmd"))"
        return 0
    else
        log "FAIL : '$cmd' is NOT installed"
        return 1
    fi
}

main() {
    log "=== Starting environment validation ==="
    local failures=0

    # Check required CLI tools
    for cmd in "${REQUIRED_CMDS[@]}"; do
        check_command "$cmd" || failures=$((failures + 1))
    done

    # Check that the application under test responds (skip if not reachable
    # in this sandboxed demo — replace with your real service check)
    if curl -sf --max-time 3 "$REQUIRED_URL" >/dev/null 2>&1; then
        log "OK   : Application health endpoint reachable at $REQUIRED_URL"
    else
        log "WARN : Health endpoint $REQUIRED_URL not reachable (is the app running?)"
        failures=$((failures + 1))
    fi

    # Check available disk space (tests can fail mysteriously if disk is full)
    local avail_kb
    avail_kb=$(df --output=avail / | tail -1 | tr -d ' ')
    if [ "$avail_kb" -lt 1048576 ]; then   # less than 1GB
        log "WARN : Low disk space (<1GB available)"
        failures=$((failures + 1))
    else
        log "OK   : Sufficient disk space available"
    fi

    log "=== Validation complete: $failures issue(s) found ==="

    if [ "$failures" -gt 0 ]; then
        log "Environment NOT ready. See $LOG_FILE for details."
        exit 1
    else
        log "Environment ready for test execution."
        exit 0
    fi
}

main "$@"
