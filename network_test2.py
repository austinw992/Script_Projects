#!/usr/bin/env python3

"""
Ubuntu Network Diagnostic Tool

Purpose:
    Validate network hardware, connectivity,
    and performance.

Designed for:
    Linux system testing
    Hardware validation
    Test engineering automation

Checks:
    - Network devices
    - IP addresses
    - MAC addresses
    - Link speed
    - Gateway
    - DNS
    - Internet connectivity
    - Ping
    - Network throughput
    - Active connections

"""


import subprocess
import socket
import psutil
import time
import platform
import re



# ==========================================
# Execute Linux Command
# ==========================================

def run_command(command):

    try:

        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True
        )

        return result.stdout.strip()

    except Exception as error:

        return str(error)



# ---------------------------------------------------
# Validation Results
# ---------------------------------------------------

results = {}

# Engineering Thresholds

MAX_LATENCY_MS = 50
MAX_PACKET_LOSS = 1
MIN_DOWNLOAD = 100
MIN_UPLOAD = 20



# ==========================================
# System Information
# ==========================================

def system_information():

    print("\n========== SYSTEM ==========")

    print(
        "Hostname:",
        socket.gethostname()
    )

    print(
        "OS:",
        platform.platform()
    )



# ==========================================
# Network Devices
# ==========================================

def network_devices():

    print("\n========== NETWORK DEVICES ==========")

    interfaces = psutil.net_if_addrs()

    for device, addresses in interfaces.items():

        print("\nDevice:", device)


        for address in addresses:


            if address.family == socket.AF_INET:

                print(
                    "IPv4:",
                    address.address
                )


            elif address.family == psutil.AF_LINK:

                print(
                    "MAC:",
                    address.address
                )



# ==========================================
# Interface Status and Speed
# ==========================================

def interface_status():

    print("\n========== INTERFACE STATUS ==========")


    interfaces = psutil.net_if_stats()


    for name, data in interfaces.items():


        status = (
            "UP"
            if data.isup
            else
            "DOWN"
        )


        print(
            f"{name}: {status}"
        )

        print(
            " Speed:",
            data.speed,
            "Mbps"
        )

        results[f"{name} Link"] = data.isup



# ==========================================
# Gateway
# ==========================================

def gateway():

    print("\n========== DEFAULT GATEWAY ==========")


    output = run_command(
        "ip route"
    )
    
    found = False

    for line in output.split("\n"):

        if line.startswith("default"):

            print(line)
            
            found = True

            break

        
    results["Gateway"] = found



# ==========================================
# DNS
# ==========================================

def dns():

    print("\n========== DNS ==========")


    output = run_command(
        "cat /etc/resolv.conf"
    )

    print(output)

    nameservers = []

    for line in output.splitlines():
        
        if line.startswith("nameserver"):

            nameservers.append(line)


    results["DNS"] = len(nameservers) > 0



# ==========================================
# Internet Connectivity
# ==========================================

def internet_check():

    print("\n========== INTERNET CONNECTION ==========")


    try:

        socket.create_connection(
            ("8.8.8.8",53),
            timeout=5
        )


        results["Internet Connectivity"] = True


    except:

        results["Internet Connectivity"] = False



# ==========================================
# Ping Test
# ==========================================

def ping_test():

    print("\n========== PING TEST ==========")


    output = run_command(
        "ping -c 4 8.8.8.8"
    )

    print(output)

    loss = re.search(
            r'(\d+)% packet loss', output )

    
    if loss:

        packet_loss = int(loss.group(1))

        results["Packet Loss"] = ( packet_loss <= MAX_PACKET_LOSS )

    latency = re.search(r'=\s[\d.]+/([\d.]+)/', output )

    if latency:

        average = float(latency.group(1))

        print( "Average Laency:", average, "ms" )

        results["Ping tLatency"] = (average <= MAX_LATENCY_MS)
    



# ==========================================
# Speed Test
# ==========================================

def speed_test():

    print("\n========== INTERNET SPEED ==========")

    output = run_command(
        "speedtest-cli --simple"
    )

    print(output)

    download = re.search(
        r'Download:\s+([\d.]+)',
        output
    )

    upload = re.search(
        r'Upload:\s+([\d.]+)',
        output
    )

    if download:

        speed = float(download.group(1))

        results["Download Speed"] = (
            speed >= MIN_DOWNLOAD
        )

    if upload:

        speed = float(upload.group(1))

        results["Upload Speed"] = (
            speed >= MIN_UPLOAD
        )



# ==========================================
# Active Connections
# ==========================================

def active_connections():

    print("\n========== ACTIVE CONNECTIONS ==========")


    connections = psutil.net_connections()


    count = 0


    for connection in connections:


        if count >= 15:

            break


        print(connection)

        count += 1



# ==========================================
# Network Usage
# ==========================================

def network_usage():

    print("\n========== NETWORK USAGE ==========")


    before = psutil.net_io_counters()


    time.sleep(2)


    after = psutil.net_io_counters()


    sent = (
        after.bytes_sent -
        before.bytes_sent
    )


    received = (
        after.bytes_recv -
        before.bytes_recv
    )


    print(
        "Upload:",
        round(sent/1024,2),
        "KB/s"
    )


    print(
        "Download:",
        round(received/1024,2),
        "KB/s"
    )

# ==========================================
# Validation Summary
# ==========================================

def validation_summary():

    print("\n")

    print("=" * 60)

    print("NETWORK VALIDATION RESULTS")

    print("=" * 60)

    passed = 0

    total = len(results)

    for test, value in results.items():

        status = "PASS" if value else "FAIL"

        print(f"{test:.<40}{status}")

        if value:

            passed += 1

    print()

    print(f"Passed: {passed}/{total}")

    if passed == total:

        print("Overall Result: PASS")

    else:

        print("Overall Result: FAIL")

# ==========================================
# Main
# ==========================================

def main():


    print(
"""
====================================
 Ubuntu Network Diagnostic Tool
====================================
"""
    )


    system_information()

    network_devices()

    interface_status()

    #pci_devices()

    network_devices()

   # ethernet_link()

   # routing_table()

    gateway()

    dns()

   # network_manager()

    internet_check()

    ping_test()

    speed_test()

   # socket_status()

    active_connections()

    network_usage()

   # driver_errors()

    validation_summary()



if __name__ == "__main__":

    main()
