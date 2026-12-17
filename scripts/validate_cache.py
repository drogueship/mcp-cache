"""
Validates every installable MCP server in mcp-cache/catalog.json:
  1. Verifies catalog.json schema and paths exist
  2. Verifies each server has pyproject.toml and imports cleanly in isolation
     (ensuring zero accidental imports from a parent monolith repo)
  3. Runs santa_security standalone unit tests
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

CACHE_ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = CACHE_ROOT / "catalog.json"


def main() -> int:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    servers = catalog.get("servers", [])
    if not servers:
        print("FAIL: catalog.json has no servers.")
        return 1

    print(f"Validating {len(servers)} installable MCP servers in {CACHE_ROOT}...\n")
    failures = []

    for entry in servers:
        sid = entry["id"]
        rel_path = entry["path"]
        pkg = entry["package"]
        server_dir = CACHE_ROOT / rel_path
        pyproj = server_dir / "pyproject.toml"

        if not server_dir.is_dir():
            failures.append(f"{sid}: directory missing ({server_dir})")
            continue
        if not pyproj.is_file():
            failures.append(f"{sid}: pyproject.toml missing ({pyproj})")
            continue

        # Isolated import check with PYTHONPATH set ONLY to this single server directory
        env = os.environ.copy()
        env["PYTHONPATH"] = str(server_dir)
        code = f"import {pkg}; print('OK', {pkg}.__name__)"
        proc = subprocess.run(
            [sys.executable, "-I", "-c", f"import sys; sys.path.insert(0, {str(server_dir)!r}); {code}"],
            capture_output=True,
            text=True,
            cwd=str(server_dir),
            env=env,
        )
        if proc.returncode != 0:
            failures.append(f"{sid}: isolated import failed: {proc.stderr.strip() or proc.stdout.strip()}")
            print(f"  [FAIL] {sid:<18} -> {proc.stderr.strip().splitlines()[-1] if proc.stderr.strip() else proc.stdout.strip()}")
        else:
            print(f"  [PASS] {sid:<18} ({rel_path})")

    # Run santa_security unit tests in isolation
    santa_dir = CACHE_ROOT / "servers" / "santa_security"
    env = os.environ.copy()
    env["PYTHONPATH"] = str(santa_dir)
    test_proc = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(santa_dir / "santa_security" / "tests"), "-v"],
        capture_output=True,
        text=True,
        cwd=str(santa_dir),
        env=env,
    )
    print("\n--- santa_security standalone tests ---")
    print(test_proc.stderr.strip() or test_proc.stdout.strip())
    if test_proc.returncode != 0:
        failures.append("santa_security unit tests failed")

    if failures:
        print("\nValidation FAILED:")
        for f in failures:
            print("  -", f)
        return 1

    print(f"\nAll {len(servers)} servers and santa_security tests PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
