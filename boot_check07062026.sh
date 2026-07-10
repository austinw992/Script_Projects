#!/bin/bash
#
# boot_check.sh
# Post-boot system health/spec check for Linux test engineering.
# Logs CPU, memory, disk, temperature, network, services, and boot errors.

set -uo pipefail   # catch unset vars and pipeline failures (not -e, since we want the whole report even if one check fails)

# ---------- CONFIG ----------
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
LOGDIR="$HOME/boot_reports"
LOGFILE="$LOGDIR/boot_report_$TIMESTAMP.txt"

# ---------- SETUP ----------
mkdir -p "$LOGDIR"

log() {
    # Print to screen AND append to logfile
    echo -e "$1" | tee -a "$LOGFILE"
}

section() {
    log "\n===== $1 ====="
}

run_check() {
    # $1 = section title, $2 = command to run
    section "$1"
    if eval "$2" >> "$LOGFILE" 2>&1; then
        tail -n 20 "$LOGFILE" | grep -v "^=====" # show last output on screen (trimmed)
    else
        log "⚠ Command failed or returned non-zero: $2"
    fi
}

# ---------- REPORT HEADER ----------
log "===== SYSTEM BOOT CHECK REPORT ====="
log "Generated: $(date)"
log "Host: $(hostname)"
log "User: $(whoami)"

# ---------- CHECKS ----------
section "UPTIME / LOAD"
uptime | tee -a "$LOGFILE"

section "OS / KERNEL"
uname -a | tee -a "$LOGFILE"
hostnamectl 2>/dev/null | tee -a "$LOGFILE"

section "CPU"
lscpu | grep -E "Model name|CPU\(s\)|MHz" | tee -a "$LOGFILE"

section "MEMORY"
free -h | tee -a "$LOGFILE"

section "DISK"
df -h | tee -a "$LOGFILE"
echo "" | tee -a "$LOGFILE"
lsblk | tee -a "$LOGFILE"

section "TEMPERATURE"
if command -v sensors &> /dev/null; then
    sensors | tee -a "$LOGFILE"
else
    log "lm-sensors not installed. Install with: sudo apt install lm-sensors"
fi

section "NETWORK"
ip a | tee -a "$LOGFILE"
echo "" | tee -a "$LOGFILE"
ip route | tee -a "$LOGFILE"

section "FAILED SERVICES"
if systemctl --failed --no-legend | grep -q .; then
    systemctl --failed | tee -a "$LOGFILE"
else
    log "No failed services. ✅"
fi

section "BOOT ERRORS (last 30 lines, priority=err)"
journalctl -p err -b --no-pager 2>/dev/null | tail -30 | tee -a "$LOGFILE"

# ---------- FOOTER ----------
section "END OF REPORT"
log "Full report saved to: $LOGFILE"

exit 0
