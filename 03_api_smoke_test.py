#!/usr/bin/env python3
"""
03_api_smoke_test.py
Purpose : Quick smoke test against a REST API — verifies key endpoints
          respond with expected status codes and response times.
          Designed to run in CI right after deployment.
Usage   : python3 03_api_smoke_test.py --base-url http://localhost:8080
Requires: pip install requests
"""

import argparse
import sys
import time
from dataclasses import dataclass

try:
    import requests
except ImportError:
    print("ERROR: 'requests' library not found. Install with: pip3 install requests")
    sys.exit(2)


@dataclass
class TestCase:
    name: str
    method: str
    path: str
    expected_status: int
    max_response_time_s: float = 2.0


# Define smoke test cases here — keep this list small and fast (smoke tests
# should run in seconds, not minutes).
TEST_CASES = [
    TestCase(name="Health check",      method="GET", path="/health",      expected_status=200),
    TestCase(name="Version endpoint",  method="GET", path="/version",     expected_status=200),
    TestCase(name="Unauthorized route",method="GET", path="/admin",       expected_status=401),
    TestCase(name="Not found route",   method="GET", path="/does-not-exist", expected_status=404),
]


def run_test(base_url: str, case: TestCase) -> bool:
    """Run a single test case and return True if it passes."""
    url = f"{base_url.rstrip('/')}{case.path}"
    start = time.monotonic()

    try:
        response = requests.request(case.method, url, timeout=5)
    except requests.exceptions.RequestException as exc:
        print(f"  FAIL: {case.name} — request error: {exc}")
        return False

    elapsed = time.monotonic() - start
    status_ok = response.status_code == case.expected_status
    time_ok = elapsed <= case.max_response_time_s

    if status_ok and time_ok:
        print(f"  PASS: {case.name} ({response.status_code}, {elapsed:.2f}s)")
        return True

    if not status_ok:
        print(f"  FAIL: {case.name} — expected {case.expected_status}, got {response.status_code}")
    if not time_ok:
        print(f"  FAIL: {case.name} — response took {elapsed:.2f}s (limit {case.max_response_time_s}s)")
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Run API smoke tests.")
    parser.add_argument("--base-url", required=True, help="Base URL of the API under test")
    args = parser.parse_args()

    print(f"=== Running smoke tests against {args.base_url} ===")
    results = [run_test(args.base_url, case) for case in TEST_CASES]

    passed = sum(results)
    total = len(results)
    print(f"\n=== Summary: {passed}/{total} passed ===")

    return 0 if passed == total else 1  # exit code drives CI pass/fail


if __name__ == "__main__":
    sys.exit(main())
