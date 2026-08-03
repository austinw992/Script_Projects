#!/usr/bin/env python3

"""
CPU Diagnostic Suite
--------------------
Performs:

1. CPU Stress Test
2. CPU Benchmark
3. CPU Stability Test

Designed for Ubuntu/Linux

Author: ChatGPT
"""

import hashlib
import json
import math
import multiprocessing
import os
import platform
import statistics
import subprocess
import time
import random

import psutil
from colorama import Fore, Style, init

init(autoreset=True)


###############################################################
# INFORMATION
###############################################################

def cpu_information():

    print(Fore.CYAN + "\n===== CPU INFORMATION =====")

    print(f"Processor : {platform.processor()}")

    print(f"Architecture : {platform.machine()}")

    print(f"Logical CPUs : {psutil.cpu_count()}")

    print(f"Physical CPUs: {psutil.cpu_count(logical=False)}")

    try:
        freq = psutil.cpu_freq()

        print(f"Current Frequency : {freq.current:.0f} MHz")

        print(f"Maximum Frequency : {freq.max:.0f} MHz")
    except:
        pass

    try:
        subprocess.run(["lscpu"])
    except:
        pass


###############################################################
# STRESS TEST
###############################################################

def cpu_stress_worker(duration, core_id=None):
    """
    CPU stress worker.

    This worker performs several different types of calculations to
    exercise multiple execution units of the CPU while avoiding
    floating-point overflow.

    Workloads:
        - Floating-point math (FPU)
        - Integer arithmetic (ALU)
        - SHA-256 hashing
        - Random number generation

    Parameters
    ----------
    duration : int
        Number of seconds to run.
    core_id : int or None
        Logical CPU to pin this worker to.
    """

    # Pin this process to a specific CPU if requested.
    if core_id is not None:
        try:
            os.sched_setaffinity(0, {core_id})
        except Exception:
            pass

    finish_time = time.time() + duration

    x = 1.23456789
    y = 987654321

    while time.time() < finish_time:

        ###########################################################
        # Floating-point workload
        ###########################################################

        for _ in range(1000):
            x = math.sin(x)
            x = math.cos(x)
            x = math.sqrt(abs(x) + 1.0)

        ###########################################################
        # Integer workload
        ###########################################################

        for _ in range(5000):
            y = (y * 1664525 + 1013904223) % 4294967291

        ###########################################################
        # Hashing workload
        ###########################################################

        data = str(y).encode()

        hashlib.sha256(data).digest()
        hashlib.sha512(data).digest()
        hashlib.blake2b(data).digest()

        ###########################################################
        # Random-number workload
        ###########################################################

        random.random()


def stress_test(duration=30):
    """
    Run a multi-core CPU stress test.

    One worker process is launched per logical CPU. Each worker is
    pinned to its own logical core when supported by the operating
    system.

    During the test, CPU utilization and frequency are displayed.
    """

    print("\n===== CPU STRESS TEST =====")

    cpu_count = psutil.cpu_count(logical=True)

    print(f"Detected {cpu_count} logical CPUs")

    workers = []

    start = time.time()

    ###############################################################
    # Launch one worker per logical CPU
    ###############################################################

    for cpu in range(cpu_count):

        process = multiprocessing.Process(
            target=cpu_stress_worker,
            args=(duration, cpu)
        )

        process.start()

        workers.append(process)

    ###############################################################
    # Monitor while workers execute
    ###############################################################

    while time.time() - start < duration:

        usage = psutil.cpu_percent(interval=1, percpu=True)

        freq = psutil.cpu_freq(percpu=True)

        print("\n------------------------------------")

        for cpu in range(cpu_count):

            frequency = "Unknown"

            if freq and cpu < len(freq):
                frequency = f"{freq[cpu].current:.0f} MHz"

            print(
                f"CPU {cpu:02d} | "
                f"Usage: {usage[cpu]:5.1f}% | "
                f"Frequency: {frequency}"
            )

        ###########################################################
        # Optional temperature monitoring
        ###########################################################

        try:

            temps = psutil.sensors_temperatures()

            if temps:

                print("\nTemperatures:")

                for sensor_name in temps:

                    for sensor in temps[sensor_name]:

                        label = sensor.label or sensor_name

                        print(
                            f"{label}: "
                            f"{sensor.current:.1f}°C"
                        )

        except Exception:
            pass

    ###############################################################
    # Wait for workers to finish
    ###############################################################

    for worker in workers:
        worker.join()

    print("\nStress test complete.")


###############################################################
# BENCHMARK
###############################################################

def benchmark_core(core):

    try:
        os.sched_setaffinity(0, {core})
    except AttributeError:
        pass

    start = time.perf_counter()

    total = 0

    for i in range(25_000_000):
        total += i * i

    elapsed = time.perf_counter() - start

    return elapsed


def benchmark():

    print(Fore.YELLOW + "\n===== BENCHMARK =====")

    results = {}

    for cpu in range(psutil.cpu_count()):

        print(f"Testing CPU {cpu}")

        elapsed = benchmark_core(cpu)

        print(
            Fore.GREEN +
            f"CPU {cpu}: {elapsed:.3f} seconds"
        )

        results[cpu] = elapsed

    average = statistics.mean(results.values())

    print(Fore.CYAN + f"\nAverage Time: {average:.3f} sec")

    return results


###############################################################
# STABILITY TEST
###############################################################

EXPECTED_HASH = hashlib.sha256(b"CPU_DIAGNOSTIC").hexdigest()


def stability_worker(core):

    try:
        os.sched_setaffinity(0, {core})
    except:
        pass

    failures = 0

    for _ in range(300000):

        value = hashlib.sha256(
            b"CPU_DIAGNOSTIC"
        ).hexdigest()

        if value != EXPECTED_HASH:
            failures += 1

    return failures


def stability_test():

    print(Fore.YELLOW + "\n===== STABILITY TEST =====")

    failures = {}

    for cpu in range(psutil.cpu_count()):

        print(f"Testing CPU {cpu}")

        fail = stability_worker(cpu)

        failures[cpu] = fail

        if fail == 0:

            print(
                Fore.GREEN +
                f"CPU {cpu}: PASS"
            )

        else:

            print(
                Fore.RED +
                f"CPU {cpu}: FAIL ({fail} errors)"
            )

    return failures


###############################################################
# TEMPERATURE
###############################################################

def temperatures():

    print(Fore.YELLOW + "\n===== TEMPERATURES =====")

    try:

        temps = psutil.sensors_temperatures()

        if not temps:

            print("Temperature sensors unavailable")

            return {}

        for name in temps:

            for sensor in temps[name]:

                print(sensor.label,
                      sensor.current)

        return temps

    except Exception:

        print("Unable to read sensors")

        return {}


###############################################################
# SAVE REPORT
###############################################################

def save_report(benchmark_results,
                stability_results):

    report = {

        "cpu": platform.processor(),

        "logical_cores":
            psutil.cpu_count(),

        "physical_cores":
            psutil.cpu_count(logical=False),

        "benchmark":
            benchmark_results,

        "stability":
            stability_results,

        "timestamp":
            time.ctime()

    }

    filename = "cpu_report.json"

    with open(filename, "w") as f:

        json.dump(report, f, indent=4)

    print(
        Fore.GREEN +
        f"\nSaved report to {filename}"
    )


###############################################################
# MAIN
###############################################################

def main():

    cpu_information()

    temperatures()

    stress_test(duration=20)

    benchmark_results = benchmark()

    stability_results = stability_test()

    save_report(
        benchmark_results,
        stability_results
    )

    print(
        Fore.CYAN +
        "\nCPU Diagnostic Complete"
    )


if __name__ == "__main__":
    main()
