#!/bin/bash
#
# 01_system_info.sh
# FUNDAMENTALS COVERED: variables, command substitution, functions, conditionals, string comparison
#
# Prints a quick system summary and flags common issues (low disk, high load).

# ---------- VARIABLES ----------
HOSTNAME=$(hostname)                     # command substitution: capture output into a variable
KERNEL=$(uname -r)
UPTIME=$(uptime -p)                      # -p = "pretty" human readable uptime
DISK_USE=$(df / --output=pcent | tail -1 | tr -dc '0-9')   # strip % sign, keep just the number
LOAD=$(uptime | awk -F'load average:' '{print $2}' | cut -d, -f1 | tr -d ' ')

# ---------- FUNCTIONS ----------
print_header() {
    echo "=================================="
    echo " SYSTEM INFO: $HOSTNAME"
    echo "=================================="
}

check_disk() {
    echo "Disk usage on /: ${DISK_USE}%"
    if [ "$DISK_USE" -ge 90 ]; then
        echo "  ⚠ WARNING: Disk usage is critically high!"
    elif [ "$DISK_USE" -ge 75 ]; then
        echo "  ⚠ Notice: Disk usage is getting high."
    else
        echo "  ✅ Disk usage is healthy."
    fi
}

check_load() {
    echo "1-min load average: $LOAD"
    # bc used for float comparison since bash can't do decimals natively
    if (( $(echo "$LOAD > 4.0" | bc -l) )); then
        echo "  ⚠ WARNING: Load average is high."
    else
        echo "  ✅ Load average looks normal."
    fi
}

# ---------- MAIN ----------
print_header
echo "Kernel: $KERNEL"
echo "Uptime: $UPTIME"
echo ""
check_disk
check_load
