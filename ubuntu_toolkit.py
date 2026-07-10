#!/usr/bin/env python3
"""
ubuntu_toolkit.py
All-in-one Ubuntu system utility script (Python version).

FUNDAMENTALS COVERED (Python equivalents of the bash concepts):
    variables, functions, conditionals, string/number comparison,
    lists (arrays), for/while loops, subprocess calls (systemctl, ping, tar),
    argparse (positional arguments), default values, file/dir validation,
    input()/match-case for interactive menus, exit codes, logging to file + screen

Usage:
    ./ubuntu_toolkit.py                 -> interactive menu
    ./ubuntu_toolkit.py info            -> run system info check directly
    ./ubuntu_toolkit.py services        -> run service monitor directly
    ./ubuntu_toolkit.py backup <folder> -> back up a folder directly
    ./ubuntu_toolkit.py network         -> run network test directly
"""

import os
import sys
import shutil
import subprocess
import tarfile
import argparse
from datetime import datetime
from pathlib import Path

# ================= CONFIG =================
SERVICES = ["ssh", "cron", "networking", "systemd-resolved"]
BACKUP_DEST = Path.home() / "Documents" / "backups"   # backups always land here

TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M%S")
LOGDIR = Path.home() / "Documents" / "overall_report"
LOGFILE = LOGDIR / f"overall_report_{TIMESTAMP}.txt"

LOGDIR.mkdir(parents=True, exist_ok=True)   # mkdir -p equivalent


# ================= LOGGING (tee -a equivalent) =================
class Tee:
    """Mirrors everything written to stdout into the log file as well,
    the same way `exec > >(tee -a "$LOGFILE") 2>&1` does in bash."""

    def __init__(self, filepath):
        self.terminal = sys.stdout
        self.log = open(filepath, "a")

    def write(self, message):
        self.terminal.write(message)
        self.log.write(message)
        self.log.flush()

    def flush(self):
        self.terminal.flush()
        self.log.flush()


sys.stdout = Tee(LOGFILE)
sys.stderr = sys.stdout
print(f"Logging this session to: {LOGFILE}")


# ================= HELPERS =================
def run(cmd, capture=True):
    """Run a shell command, return (success, output). Equivalent of eval/backticks in bash."""
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=capture, text=True, timeout=30
        )
        return result.returncode == 0, result.stdout.strip()
    except Exception as e:
        return False, str(e)


# ================= 1. SYSTEM INFO (expanded) =================
def system_info():
    print("==================================")
    print(f" SYSTEM INFO: {os.uname().nodename}")
    print("==================================")

    print(f"Kernel:  {os.uname().release}")
    ok, uptime_out = run("uptime -p")
    print(f"Uptime:  {uptime_out}")
    print()

    # ---------- CPU ----------
    print("---- CPU ----")
    ok, cpu_out = run("lscpu | grep -E 'Model name|CPU\\(s\\):|Thread\\(s\\) per core|MHz'")
    print(cpu_out if ok and cpu_out else "Could not read CPU info.")
    print()

    # ---------- Memory ----------
    print("---- MEMORY ----")
    ok, mem_out = run("free -h")
    print(mem_out)
    print()

    # ---------- Temperature ----------
    print("---- TEMPERATURE ----")
    if shutil.which("sensors"):
        ok, temp_out = run("sensors")
        print(temp_out)
    else:
        print("lm-sensors not installed. Install with: sudo apt install lm-sensors")
        print("Then run: sudo sensors-detect")
    print()

    # ---------- Disk ----------
    print("---- DISK ----")
    ok, disk_out = run("df -h /")
    print(disk_out)

    _, pcent_raw = run("df / --output=pcent | tail -1")
    disk_use = int("".join(filter(str.isdigit, pcent_raw)) or 0)

    if disk_use >= 90:
        print(f"⚠ WARNING: Disk usage is critically high ({disk_use}%)!")
    elif disk_use >= 75:
        print(f"⚠ Notice: Disk usage is getting high ({disk_use}%).")
    else:
        print(f"✅ Disk usage is healthy ({disk_use}%).")
    print()

    # ---------- Load ----------
    print("---- LOAD AVERAGE ----")
    load1, load5, load15 = os.getloadavg()
    print(f"1-min load average: {load1:.2f}")
    if load1 > 4.0:
        print("⚠ WARNING: Load average is high.")
    else:
        print("✅ Load average looks normal.")


# ================= 2. SERVICE MONITOR =================
def service_monitor():
    print("===== SERVICE STATUS CHECK =====")
    all_ok = True

    for svc in SERVICES:
        ok, _ = run(f"systemctl is-active --quiet {svc}")
        if ok:
            print(f"✅ {svc} is running")
        else:
            print(f"❌ {svc} is NOT running")
            all_ok = False

    print("=================================")
    if all_ok:
        print("All checked services are healthy.")
    else:
        print("One or more services need attention.")


# ================= 3. BACKUP FOLDER =================
def backup_folder(source):
    if not source:
        print("Usage: backup <source_folder>")
        return False

    source_path = Path(source).expanduser()
    if not source_path.is_dir():
        print(f"Error: '{source}' is not a valid directory.")
        return False

    BACKUP_DEST.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"backup_{source_path.name}_{timestamp}.tar.gz"
    fullpath = BACKUP_DEST / filename

    print(f"Backing up '{source_path}' to '{fullpath}'...")

    try:
        with tarfile.open(fullpath, "w:gz") as tar:
            tar.add(source_path, arcname=source_path.name)
        size_mb = fullpath.stat().st_size / (1024 * 1024)
        print(f"✅ Backup complete: {fullpath} ({size_mb:.1f} MB)")
        return True
    except Exception as e:
        print(f"❌ Backup failed: {e}")
        return False


# ================= 4. NETWORK TEST =================
def ping_host(host, count):
    print(f"Pinging {host} ({count} packets)...")
    ok, output = run(f"ping -c {count} -W 2 {host}")

    loss = None
    for line in output.splitlines():
        if "packet loss" in line:
            for word in line.split():
                if "%" in word:
                    loss = int(word.replace("%", ""))

    if loss is None:
        print(f"❌ Could not reach {host}.")
        return

    print(f"Packet loss: {loss}%")
    if loss == 0:
        print(f"✅ Connection to {host} is healthy.")
    else:
        print("⚠ Some packet loss detected.")


def network_test():
    print("===== NETWORK TEST =====")
    print("1) Quick test (google.com, 4 packets)")
    print("2) Custom host")
    choice = input("Choose an option [1-2]: ").strip()

    if choice == "1":
        ping_host("google.com", 4)
    elif choice == "2":
        custom_host = input("Enter hostname or IP: ").strip()
        custom_count = input("Enter number of packets: ").strip()
        ping_host(custom_host, custom_count)
    else:
        print("Invalid option.")


# ================= MENU =================
def show_menu():
    print()
    print("===== UBUNTU TOOLKIT =====")
    print("1) System Info (CPU / Memory / Temp / Disk)")
    print("2) Service Monitor")
    print(f"3) Backup a Folder (saved to {BACKUP_DEST})")
    print("4) Network Test")
    print("5) Exit")
    choice = input("Choose an option [1-5]: ").strip()

    if choice == "1":
        system_info()
    elif choice == "2":
        service_monitor()
    elif choice == "3":
        folder = input("Enter folder path to back up: ").strip()
        backup_folder(folder)
    elif choice == "4":
        network_test()
    elif choice == "5":
        print("Goodbye.")
        sys.exit(0)
    else:
        print("Invalid option.")


# ================= ENTRY POINT =================
def main():
    parser = argparse.ArgumentParser(description="Ubuntu Toolkit")
    parser.add_argument(
        "command",
        nargs="?",
        choices=["info", "services", "backup", "network"],
        help="Run a specific check directly instead of the interactive menu",
    )
    parser.add_argument(
        "folder", nargs="?", default=None, help="Folder path (used with 'backup')"
    )
    args = parser.parse_args()

    if args.command is None:
        while True:
            show_menu()
    elif args.command == "info":
        system_info()
    elif args.command == "services":
        service_monitor()
    elif args.command == "backup":
        backup_folder(args.folder)
    elif args.command == "network":
        network_test()


if __name__ == "__main__":
    main()
