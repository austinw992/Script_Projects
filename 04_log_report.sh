#!/bin/bash
###############################################################################
# 04_log_report.sh
# Purpose : Parse a test-execution log file and generate a summary report —
#           pass/fail counts, error snippets, and slowest tests. Useful
#           for turning raw logs into something a human can skim in seconds.
# Usage   : ./04_log_report.sh /path/to/test_results.log
###############################################################################

set -euo pipefail

LOG_FILE="${1:-}"

if [ -z "$LOG_FILE" ]; then
    echo "Usage: $0 <log_file>"
    exit 2
fi

if [ ! -f "$LOG_FILE" ]; then
    echo "ERROR: Log file '$LOG_FILE' not found."
    exit 2
fi

echo "=== Test Report: $LOG_FILE ==="
echo

# Count PASS / FAIL lines (adjust pattern to match your log format)
PASS_COUNT=$(grep -c "PASS" "$LOG_FILE" || true)
FAIL_COUNT=$(grep -c "FAIL" "$LOG_FILE" || true)
TOTAL=$((PASS_COUNT + FAIL_COUNT))

echo "Total tests run : $TOTAL"
echo "Passed          : $PASS_COUNT"
echo "Failed          : $FAIL_COUNT"

if [ "$TOTAL" -gt 0 ]; then
    PASS_RATE=$(awk "BEGIN {printf \"%.1f\", ($PASS_COUNT/$TOTAL)*100}")
    echo "Pass rate       : ${PASS_RATE}%"
fi

echo
echo "--- Failed test details ---"
if [ "$FAIL_COUNT" -gt 0 ]; then
    grep "FAIL" "$LOG_FILE"
else
    echo "None."
fi

echo
echo "--- Errors / exceptions found ---"
# Search for common error keywords; extend this list for your stack
grep -iE "error|exception|traceback" "$LOG_FILE" | sort | uniq -c | sort -rn | head -10 || echo "None found."

echo
echo "=== End of report ==="
