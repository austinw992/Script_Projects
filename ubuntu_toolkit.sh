#!/bin/bash
#
# ubuntu_toolkit.sh
# All-in-one Ubuntu system utility script.
#
# FUNDAMENTALS COVERED:
#   variables, command substitution, functions, conditionals, string/number comparison,
#   arrays, for/while loops, systemctl checks, positional arguments, default values,
#   file/dir validation, tar, read/case for interactive menus, exit codes, logical operators
#
# Usage:
#   ./ubuntu_toolkit.sh                 -> interactive menu
#   ./ubuntu_toolkit.sh info            -> run system info check directly
#   ./ubuntu_toolkit.sh services        -> run service monitor directly
#   ./ubuntu_toolkit.sh backup <folder> -> back up a folder directly
#   ./ubuntu_toolkit.sh network         -> run network test directly

set -uo pipefail

# ================= CONFIG =================
SERVICES=("ssh" "cron" "networking" "systemd-resolved")
BACKUP_DEST="$HOME/Documents/backups"   # backups always land in ~/Documents/backups

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
LOGDIR="$HOME/Documents/overall_report"                    # log folder lives in ~/Documents
LOGFILE="$LOGDIR/overall_report_$TIMESTAMP.txt"            # e.g. overall_report_20260708_143201.txt

mkdir -p "$LOGDIR"

# Mirror everything printed by this script (stdout + stderr) to the log file,
# in addition to showing it on screen as normal. Every menu action gets logged
# automatically, no matter which option is run.
exec > >(tee -a "$LOGFILE") 2>&1

echo "Logging this session to: $LOGFILE"

# ================= 1. SYSTEM INFO (expanded) =================
system_info() {
    echo "=================================="
    echo " SYSTEM INFO: $(hostname)"
    echo "=================================="

    # ---------- Basic ----------
    echo "Kernel:  $(uname -r)"
    echo "Uptime:  $(uptime -p)"
    echo ""

    # ---------- CPU ----------
    echo "---- CPU ----"
    lscpu | grep -E "Model name|CPU\(s\):|Thread\(s\) per core|MHz"
    echo ""

    # ---------- Memory ----------
    echo "---- MEMORY ----"
    free -h
    echo ""

    # ---------- Temperature ----------
    echo "---- TEMPERATURE ----"
    if command -v sensors &> /dev/null; then
        sensors
    else
        echo "lm-sensors not installed. Install with: sudo apt install lm-sensors"
        echo "Then run: sudo sensors-detect"
    fi
    echo ""

    # ---------- Disk ----------
    DISK_USE=$(df / --output=pcent | tail -1 | tr -dc '0-9')
    echo "---- DISK ----"
    df -h /
    if [ "$DISK_USE" -ge 90 ]; then
        echo "⚠ WARNING: Disk usage is critically high (${DISK_USE}%)!"
    elif [ "$DISK_USE" -ge 75 ]; then
        echo "⚠ Notice: Disk usage is getting high (${DISK_USE}%)."
    else
        echo "✅ Disk usage is healthy (${DISK_USE}%)."
    fi
    echo ""

    # ---------- Load ----------
    LOAD=$(uptime | awk -F'load average:' '{print $2}' | cut -d, -f1 | tr -d ' ')
    echo "---- LOAD AVERAGE ----"
    echo "1-min load average: $LOAD"
    if (( $(echo "$LOAD > 4.0" | bc -l) )); then
        echo "⚠ WARNING: Load average is high."
    else
        echo "✅ Load average looks normal."
    fi
}

# ================= 2. SERVICE MONITOR =================
service_monitor() {
    echo "===== SERVICE STATUS CHECK ====="
    ALL_OK=true

    for svc in "${SERVICES[@]}"; do
        if systemctl is-active --quiet "$svc"; then
            echo "✅ $svc is running"
        else
            echo "❌ $svc is NOT running"
            ALL_OK=false
        fi
    done

    echo "================================="
    if [ "$ALL_OK" = true ]; then
        echo "All checked services are healthy."
    else
        echo "One or more services need attention."
    fi
}

# ================= 3. BACKUP FOLDER =================
backup_folder() {
    local source="$1"

    if [ -z "$source" ]; then
        echo "Usage: backup <source_folder>"
        return 1
    fi

    if [ ! -d "$source" ]; then
        echo "Error: '$source' is not a valid directory."
        return 1
    fi

    mkdir -p "$BACKUP_DEST"

    local timestamp
    timestamp=$(date +%Y%m%d_%H%M%S)
    local filename="backup_$(basename "$source")_$timestamp.tar.gz"
    local fullpath="$BACKUP_DEST/$filename"

    echo "Backing up '$source' to '$fullpath'..."

    if tar -czf "$fullpath" -C "$(dirname "$source")" "$(basename "$source")"; then
        local size
        size=$(du -h "$fullpath" | cut -f1)
        echo "✅ Backup complete: $fullpath ($size)"
    else
        echo "❌ Backup failed."
        return 1
    fi
}

# ================= 4. NETWORK TEST =================
ping_host() {
    local host="$1"
    local count="$2"
    echo "Pinging $host ($count packets)..."
    if ping -c "$count" -W 2 "$host" &> /tmp/ping_result.txt; then
        local loss
        loss=$(grep -oP '\d+(?=% packet loss)' /tmp/ping_result.txt)
        echo "Packet loss: ${loss}%"
        if [ "$loss" -eq 0 ]; then
            echo "✅ Connection to $host is healthy."
        else
            echo "⚠ Some packet loss detected."
        fi
    else
        echo "❌ Could not reach $host."
    fi
}

network_test() {
    echo "===== NETWORK TEST ====="
    echo "1) Quick test (google.com, 4 packets)"
    echo "2) Custom host"
    read -p "Choose an option [1-2]: " choice

    case "$choice" in
        1)
            ping_host "google.com" 4
            ;;
        2)
            read -p "Enter hostname or IP: " custom_host
            read -p "Enter number of packets: " custom_count
            ping_host "$custom_host" "$custom_count"
            ;;
        *)
            echo "Invalid option."
            ;;
    esac
}

# ================= MENU =================
show_menu() {
    echo ""
    echo "===== UBUNTU TOOLKIT ====="
    echo "1) System Info (CPU / Memory / Temp / Disk)"
    echo "2) Service Monitor"
    echo "3) Backup a Folder (saved to $BACKUP_DEST)"
    echo "4) Network Test"
    echo "5) Exit"
    read -p "Choose an option [1-5]: " choice

    case "$choice" in
        1) system_info ;;
        2) service_monitor ;;
        3)
            read -p "Enter folder path to back up: " folder
            backup_folder "$folder"
            ;;
        4) network_test ;;
        5) echo "Goodbye."; exit 0 ;;
        *) echo "Invalid option." ;;
    esac
}

# ================= ENTRY POINT =================
# Supports both direct CLI arguments and interactive menu mode
if [ "$#" -eq 0 ]; then
    while true; do
        show_menu
    done
else
    case "$1" in
        info)     system_info ;;
        services) service_monitor ;;
        backup)   backup_folder "${2:-}" ;;
        network)  network_test ;;
        *)
            echo "Unknown option: $1"
            echo "Usage: $0 [info|services|backup <folder>|network]"
            exit 1
            ;;
    esac
fi
