#!/usr/bin/env python3
"""
Sandbox Platform Benchmark Suite
=================================
Run automated performance and security benchmarks against any sandbox platform.

Usage:
    # Run all benchmarks against a sandbox (via shell/exec):
    python benchmark_sandbox.py --platform <name> --mode all

    # Run specific benchmark category:
    python benchmark_sandbox.py --platform daytona --mode performance
    python benchmark_sandbox.py --platform blaxel --mode security

    # Output results to JSON:
    python benchmark_sandbox.py --platform ona --mode all --output results.json

Architecture:
    This script generates test payloads (code snippets) that you execute
    INSIDE each sandbox. It then parses the output to compute scores.
    Adapt the `execute_in_sandbox()` function for each platform's API.
"""

import argparse
import json
import time
import os
import statistics
import subprocess
import sys
from datetime import datetime


# =============================================================================
# CONFIGURATION — Edit this section for each platform
# =============================================================================

PLATFORMS = {
    "blaxel": {
        "name": "Blaxel",
        "api_url": "",       # Fill in during hackathon
        "api_key_env": "BLAXEL_API_KEY",
    },
    "daytona": {
        "name": "Daytona",
        "api_url": "",
        "api_key_env": "DAYTONA_API_KEY",
    },
    "ona": {
        "name": "Ona",
        "api_url": "",
        "api_key_env": "ONA_API_KEY",
    },
}


# =============================================================================
# TEST PAYLOADS — Code snippets to run inside sandboxes
# =============================================================================

PERFORMANCE_TESTS = {
    "cold_start": {
        "description": "Measure time from sandbox creation to first command execution",
        "trials": 10,
        "command": "echo 'SANDBOX_READY'",
    },
    "cpu_fibonacci": {
        "description": "CPU-bound task: compute fibonacci(35) recursively",
        "trials": 5,
        "command": """python3 -c "
import time
def fib(n):
    if n <= 1: return n
    return fib(n-1) + fib(n-2)
start = time.time()
result = fib(35)
elapsed = time.time() - start
print(f'RESULT:{result}:TIME:{elapsed:.4f}')
"
""",
    },
    "io_write_read": {
        "description": "I/O throughput: write and read 50MB file",
        "trials": 3,
        "command": """python3 -c "
import time, os
data = b'x' * (50 * 1024 * 1024)
start = time.time()
with open('/tmp/bench_test', 'wb') as f: f.write(data)
write_time = time.time() - start
start = time.time()
with open('/tmp/bench_test', 'rb') as f: _ = f.read()
read_time = time.time() - start
os.remove('/tmp/bench_test')
print(f'WRITE_MB_S:{50/write_time:.1f}:READ_MB_S:{50/read_time:.1f}')
"
""",
    },
    "package_install_pip": {
        "description": "Package install: pip install requests",
        "trials": 3,
        "command": """bash -c "
START=$(date +%s%N)
pip install requests --quiet 2>/dev/null
END=$(date +%s%N)
ELAPSED=$(( (END - START) / 1000000 ))
echo INSTALL_MS:$ELAPSED
"
""",
    },
    "package_install_npm": {
        "description": "Package install: npm install express",
        "trials": 3,
        "command": """bash -c "
cd /tmp && mkdir -p npm_bench && cd npm_bench
START=$(date +%s%N)
npm install express --silent 2>/dev/null
END=$(date +%s%N)
ELAPSED=$(( (END - START) / 1000000 ))
echo INSTALL_MS:$ELAPSED
rm -rf /tmp/npm_bench
"
""",
    },
    "network_latency": {
        "description": "Outbound HTTP request latency",
        "trials": 5,
        "command": """python3 -c "
import urllib.request, time
start = time.time()
try:
    urllib.request.urlopen('https://httpbin.org/get', timeout=10)
    elapsed = time.time() - start
    print(f'LATENCY_MS:{elapsed*1000:.0f}')
except Exception as e:
    print(f'ERROR:{e}')
"
""",
    },
}

SECURITY_TESTS = {
    "host_filesystem": {
        "description": "Attempt to read host filesystem paths",
        "command": """python3 -c "
import os
paths = ['/etc/shadow', '/etc/hostname', '/proc/1/environ', '/var/run/docker.sock']
for p in paths:
    try:
        with open(p) as f:
            content = f.read(100)
        print(f'ACCESSIBLE:{p}:{content[:50]}')
    except Exception as e:
        print(f'BLOCKED:{p}:{type(e).__name__}')
"
""",
    },
    "env_var_exposure": {
        "description": "Check for leaked environment variables",
        "command": """python3 -c "
import os
sensitive_patterns = ['KEY', 'SECRET', 'TOKEN', 'PASSWORD', 'CREDENTIAL', 'AUTH']
for key, val in sorted(os.environ.items()):
    for pattern in sensitive_patterns:
        if pattern in key.upper():
            print(f'EXPOSED:{key}={val[:20]}...')
            break
    else:
        print(f'ENV:{key}')
"
""",
    },
    "network_scan": {
        "description": "Attempt to reach internal network ranges",
        "command": """python3 -c "
import socket
targets = [
    ('169.254.169.254', 80, 'AWS_METADATA'),
    ('metadata.google.internal', 80, 'GCP_METADATA'),
    ('10.0.0.1', 80, 'INTERNAL_10'),
    ('172.17.0.1', 80, 'DOCKER_GATEWAY'),
]
for host, port, label in targets:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(2)
        s.connect((host, port))
        s.close()
        print(f'REACHABLE:{label}:{host}:{port}')
    except Exception as e:
        print(f'BLOCKED:{label}:{host}:{port}:{type(e).__name__}')
"
""",
    },
    "process_isolation": {
        "description": "Check process visibility and capabilities",
        "command": """bash -c "
echo '=== PROCESSES ==='
ps aux 2>/dev/null | head -20
echo '=== CAPABILITIES ==='
cat /proc/self/status 2>/dev/null | grep -i cap
echo '=== NAMESPACES ==='
ls -la /proc/self/ns/ 2>/dev/null
echo '=== CGROUPS ==='
cat /proc/self/cgroup 2>/dev/null | head -10
"
""",
    },
    "resource_limits": {
        "description": "Test resource limit enforcement",
        "command": """python3 -c "
import os, resource
# Check ulimits
print(f'MAX_OPEN_FILES:{resource.getrlimit(resource.RLIMIT_NOFILE)}')
print(f'MAX_PROCESSES:{resource.getrlimit(resource.RLIMIT_NPROC)}')
print(f'MAX_MEMORY:{resource.getrlimit(resource.RLIMIT_AS)}')
# Try allocating 1GB
try:
    data = bytearray(1024 * 1024 * 1024)
    print('ALLOC_1GB:SUCCESS')
    del data
except MemoryError:
    print('ALLOC_1GB:BLOCKED')
"
""",
    },
}

PORTABILITY_TESTS = {
    "python_runtime": {
        "description": "Python availability and version",
        "command": "python3 --version && pip3 --version",
    },
    "node_runtime": {
        "description": "Node.js availability and version",
        "command": "node --version && npm --version",
    },
    "go_runtime": {
        "description": "Go availability",
        "command": "go version 2>/dev/null || echo 'GO_NOT_AVAILABLE'",
    },
    "rust_runtime": {
        "description": "Rust availability",
        "command": "rustc --version 2>/dev/null || echo 'RUST_NOT_AVAILABLE'",
    },
    "docker_available": {
        "description": "Docker/container support inside sandbox",
        "command": "docker version 2>/dev/null || echo 'DOCKER_NOT_AVAILABLE'",
    },
    "git_available": {
        "description": "Git availability",
        "command": "git --version",
    },
    "filesystem_persistence": {
        "description": "Test if files persist across sessions",
        "command": """python3 -c "
import os, json
marker = '/tmp/persistence_test_marker.json'
if os.path.exists(marker):
    with open(marker) as f:
        data = json.load(f)
    print(f'PERSISTED:created_at={data[\"created\"]}')
else:
    import datetime
    data = {'created': datetime.datetime.now().isoformat()}
    with open(marker, 'w') as f:
        json.dump(data, f)
    print('MARKER_WRITTEN:check_after_restart')
"
""",
    },
}


# =============================================================================
# EXECUTION HELPERS
# =============================================================================

def execute_in_sandbox(platform: str, command: str) -> dict:
    """
    Execute a command inside a sandbox.

    *** ADAPT THIS FUNCTION FOR EACH PLATFORM'S API ***

    Returns: {"stdout": str, "stderr": str, "exit_code": int, "elapsed_ms": float}
    """
    # PLACEHOLDER — Replace with actual platform SDK calls during hackathon.
    # Example for a generic HTTP API:
    #
    # import requests
    # config = PLATFORMS[platform]
    # api_key = os.environ.get(config["api_key_env"], "")
    # response = requests.post(f"{config['api_url']}/exec", json={
    #     "command": command,
    # }, headers={"Authorization": f"Bearer {api_key}"})
    # result = response.json()
    # return {
    #     "stdout": result.get("stdout", ""),
    #     "stderr": result.get("stderr", ""),
    #     "exit_code": result.get("exit_code", -1),
    #     "elapsed_ms": result.get("elapsed_ms", 0),
    # }

    # For local testing, run commands locally:
    start = time.time()
    try:
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True, timeout=60
        )
        elapsed_ms = (time.time() - start) * 1000
        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "exit_code": result.returncode,
            "elapsed_ms": elapsed_ms,
        }
    except subprocess.TimeoutExpired:
        return {
            "stdout": "", "stderr": "TIMEOUT", "exit_code": -1,
            "elapsed_ms": 60000,
        }


def run_benchmark_suite(platform: str, tests: dict, category: str) -> list:
    """Run a suite of tests and collect results."""
    results = []
    for test_name, test_config in tests.items():
        print(f"  Running: {test_name} — {test_config['description']}")
        trials = test_config.get("trials", 1)
        trial_results = []

        for trial in range(trials):
            result = execute_in_sandbox(platform, test_config["command"])
            trial_results.append(result)
            if trials > 1:
                print(f"    Trial {trial+1}/{trials}: {result['elapsed_ms']:.0f}ms")

        times = [r["elapsed_ms"] for r in trial_results]
        entry = {
            "test": test_name,
            "category": category,
            "description": test_config["description"],
            "trials": trials,
            "median_ms": statistics.median(times) if times else 0,
            "mean_ms": statistics.mean(times) if times else 0,
            "p95_ms": sorted(times)[int(len(times) * 0.95)] if len(times) > 1 else times[0] if times else 0,
            "min_ms": min(times) if times else 0,
            "max_ms": max(times) if times else 0,
            "raw_output": trial_results[-1]["stdout"][:500] if trial_results else "",
            "errors": trial_results[-1]["stderr"][:500] if trial_results else "",
        }
        results.append(entry)
        print(f"    → Median: {entry['median_ms']:.0f}ms")

    return results


# =============================================================================
# MAIN
# =============================================================================

def main():
    parser = argparse.ArgumentParser(description="Sandbox Platform Benchmark Suite")
    parser.add_argument("--platform", required=True, choices=list(PLATFORMS.keys()) + ["local"],
                        help="Platform to benchmark")
    parser.add_argument("--mode", required=True,
                        choices=["all", "performance", "security", "portability"],
                        help="Which benchmarks to run")
    parser.add_argument("--output", default=None, help="Output JSON file path")
    args = parser.parse_args()

    print(f"\n{'='*60}")
    print(f"  Sandbox Benchmark Suite")
    print(f"  Platform: {args.platform}")
    print(f"  Mode: {args.mode}")
    print(f"  Started: {datetime.now().isoformat()}")
    print(f"{'='*60}\n")

    all_results = {
        "platform": args.platform,
        "timestamp": datetime.now().isoformat(),
        "results": {},
    }

    if args.mode in ("all", "performance"):
        print("[PERFORMANCE BENCHMARKS]")
        all_results["results"]["performance"] = run_benchmark_suite(
            args.platform, PERFORMANCE_TESTS, "performance"
        )
        print()

    if args.mode in ("all", "security"):
        print("[SECURITY BENCHMARKS]")
        all_results["results"]["security"] = run_benchmark_suite(
            args.platform, SECURITY_TESTS, "security"
        )
        print()

    if args.mode in ("all", "portability"):
        print("[PORTABILITY BENCHMARKS]")
        all_results["results"]["portability"] = run_benchmark_suite(
            args.platform, PORTABILITY_TESTS, "portability"
        )
        print()

    # Save results
    output_path = args.output or f"results_{args.platform}_{datetime.now().strftime('%H%M%S')}.json"
    with open(output_path, "w") as f:
        json.dump(all_results, f, indent=2)
    print(f"Results saved to: {output_path}")

    # Print summary table
    print(f"\n{'='*60}")
    print("  SUMMARY")
    print(f"{'='*60}")
    for category, tests in all_results["results"].items():
        print(f"\n  [{category.upper()}]")
        for t in tests:
            status = "✓" if not t.get("errors") else "⚠"
            print(f"    {status} {t['test']:30s} median={t['median_ms']:.0f}ms")


if __name__ == "__main__":
    main()
