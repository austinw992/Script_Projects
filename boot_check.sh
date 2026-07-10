#!/bin/bash
echo "===== BOOT CHECK REPORT: $(date) ====="
echo -e "\n== UPTIME/LOAD =="; uptime
echo -e "\n== OS/KERNEL =="; uname -a; hostnamectl
echo -e "\n== CPU =="; lscpu | grep -E "Model name|CPU\(s\)|MHz"
echo -e "\n== MEMORY =="; free -h
echo -e "\n== DISK =="; df -h; lsblk
echo -e "\n== TEMPERATURE =="; sensors 2>/dev/null || echo "lm-sensors not installed"
echo -e "\n== NETWORK =="; ip a; ip route
echo -e "\n== FAILED SERVICES =="; systemctl --failed
echo -e "\n== BOOT ERRORS (last 30) =="; journalctl -p err -b --no-pager | tail -30
echo -e "\n===== END REPORT ====="
