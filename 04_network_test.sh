#!/bin/bash
#
# 04_network_test.sh
# FUNDAMENTALS COVERED: while loops, user input (read), functions with return values, case statements
#
# Pings a host repeatedly and reports packet loss. Interactive menu included.

ping_host() {
    local host="$1"
    local count="$2"
    echo "Pinging $host ($count packets)..."
    if ping -c "$count" -W 2 "$host" &> /tmp/ping_result.txt; then
        LOSS=$(grep -oP '\d+(?=% packet loss)' /tmp/ping_result.txt)
        echo "Packet loss: ${LOSS}%"
        if [ "$LOSS" -eq 0 ]; then
            echo "✅ Connection to $host is healthy."
        else
            echo "⚠ Some packet loss detected."
        fi
    else
        echo "❌ Could not reach $host."
    fi
}

# ---------- INTERACTIVE MENU ----------
echo "===== NETWORK TEST MENU ====="
echo "1) Quick test (google.com, 4 packets)"
echo "2) Custom host"
echo "3) Exit"

read -p "Choose an option [1-3]: " choice

case "$choice" in
    1)
        ping_host "google.com" 4
        ;;
    2)
        read -p "Enter hostname or IP: " custom_host
        read -p "Enter number of packets: " custom_count
        ping_host "$custom_host" "$custom_count"
        ;;
    3)
        echo "Exiting."
        exit 0
        ;;
    *)
        echo "Invalid option."
        exit 1
        ;;
esac
