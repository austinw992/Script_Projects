#!/bin/bash
#
# 02_service_monitor.sh
# FUNDAMENTALS COVERED: arrays, for loops, systemctl checks, exit codes, logical operators (&&/||)
#
# Checks whether key services are running. Edit the SERVICES array to fit your system.

SERVICES=("ssh" "cron" "networking" "systemd-resolved")

echo "===== SERVICE STATUS CHECK ====="

ALL_OK=true   # boolean flag (bash has no true bool type, just uses the string/command)

for svc in "${SERVICES[@]}"; do
    if systemctl is-active --quiet "$svc"; then
        echo "✅ $svc is running"
    else
        echo "❌ $svc is NOT running"
        ALL_OK=false
    fi
done

echo "================================="

# Logical operators: run different commands depending on result
if [ "$ALL_OK" = true ]; then
    echo "All checked services are healthy."
    exit 0
else
    echo "One or more services need attention."
    exit 1
fi
