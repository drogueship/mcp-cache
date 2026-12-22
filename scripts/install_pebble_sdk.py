#!/usr/bin/env python3
"""
Zero-dependency Pebble SDK, `pebble-tool`, and QEMU Emulator Installer for mcp-cache.

Automatically checks host OS, Linux distro, glibc (>= 2.38), Node.js, `uv`,
`pebble-tool` (pinned to Python 3.13 to avoid Python 3.14 breakage), and active
Pebble SDKs — then installs missing pieces cleanly on Linux, macOS, or Windows (via WSL2).

Uses Python standard library ONLY (zero pip dependencies required).
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

MIN_GLIBC = (2, 38)

DEBIAN_TRIXIE_PKGS = [
    "build-essential",
    "nodejs",
    "npm",
    "libsdl2-2.0-0",
    "libglib2.0-0t64",
    "libpixman-1-0",
    "zlib1g",
    "libsndio7.0",
    "curl",
    "git",
]

UBUNTU_APT_PKGS = [
    "build-essential",
    "nodejs",
    "npm",
    "libsdl2-2.0-0",
    "libglib2.0-0",
    "libpixman-1-0",
    "zlib1g",
    "libsndio7.0",
    "curl",
    "git",
]

FEDORA_DNF_PKGS = [
    "nodejs",
    "SDL2",
    "glib2",
    "pixman",
    "zlib",
    "sndio",
    "gcc",
    "gcc-c++",
    "make",
    "curl",
    "git",
]

MACOS_BREW_PKGS = ["node", "libpng"]


def parse_glibc_version(ldd_output: str) -> Optional[Tuple[int, int]]:
    """Extract (major, minor) glibc version from `ldd --version` output."""
    m = re.search(r"(?:GLIBC|GNU libc)[^\d]*(\d+)\.(\d+)", ldd_output or "", re.IGNORECASE)
    if m:
        return (int(m.group(1)), int(m.group(2)))
    first_line = (ldd_output or "").splitlines()[0] if ldd_output else ""
    m2 = re.search(r"(\d+)\.(\d+)\s*$", first_line)
    if m2:
        return (int(m2.group(1)), int(m2.group(2)))
    return None


def parse_os_release(content: str) -> Dict[str, str]:
    info: Dict[str, str] = {}
    for line in (content or "").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        info[k.strip()] = v.strip().strip('"').strip("'")
    return info


def select_system_packages(
    os_name: str,
    os_release: Optional[Dict[str, str]] = None,
    has_t64_glib: Optional[bool] = None,
) -> Dict[str, Any]:
    """Choose the package manager and exact QEMU/SDK dependency list for the target OS."""
    sys_low = os_name.lower()
    if sys_low == "darwin":
        return {"manager": "brew", "needs_root": False, "packages": list(MACOS_BREW_PKGS)}

    rel = os_release or {}
    distro_id = rel.get("ID", "").lower()
    codename = rel.get("VERSION_CODENAME", "").lower()
    version_id = rel.get("VERSION_ID", "")

    if distro_id in ("fedora", "rhel", "centos", "rocky", "almalinux"):
        return {"manager": "dnf", "needs_root": True, "packages": list(FEDORA_DNF_PKGS)}

    # Debian / Ubuntu / derivatives
    if has_t64_glib is True:
        pkgs = list(DEBIAN_TRIXIE_PKGS)
    elif has_t64_glib is False:
        pkgs = list(UBUNTU_APT_PKGS)
    else:
        is_t64 = (
            codename in ("trixie", "forky", "sid", "noble", "oracular", "plucky")
            or (distro_id == "debian" and version_id.isdigit() and int(version_id) >= 13)
        )
        pkgs = list(DEBIAN_TRIXIE_PKGS if is_t64 else UBUNTU_APT_PKGS)

    return {"manager": "apt-get", "needs_root": True, "packages": pkgs}


def build_wsl_exec_cmd(
    shell_command: str,
    wsl_distro: Optional[str] = None,
    as_root: bool = False,
) -> List[str]:
    """Wrap a POSIX shell command for non-interactive WSL2 execution with ~/.local/bin on PATH."""
    wsl_bin = shutil.which("wsl") or "wsl"
    cmd: List[str] = [wsl_bin]
    if wsl_distro:
        cmd.extend(["-d", wsl_distro])
    if as_root:
        cmd.extend(["-u", "root"])
    cmd.append("--exec")
    wrapped = f'export PATH="$HOME/.local/bin:$PATH"; {shell_command}'
    cmd.extend(["sh", "-c", wrapped])
    return cmd


def _run_shell(
    shell_command: str,
    use_wsl: bool = False,
    wsl_distro: Optional[str] = None,
    as_root: bool = False,
    timeout: int = 30,
    runner: Optional[Callable[..., subprocess.CompletedProcess[str]]] = None,
) -> subprocess.CompletedProcess[str]:
    run_fn = runner or subprocess.run
    if use_wsl:
        argv = build_wsl_exec_cmd(shell_command, wsl_distro=wsl_distro, as_root=as_root)
    else:
        env_prefix = 'export PATH="$HOME/.local/bin:$PATH"; '
        argv = ["sh", "-c", env_prefix + shell_command]
    return run_fn(argv, capture_output=True, text=True, timeout=timeout)


def detect_environment(
    system_name: Optional[str] = None,
    wsl_distro: Optional[str] = None,
    runner: Optional[Callable[..., subprocess.CompletedProcess[str]]] = None,
) -> Dict[str, Any]:
    """Inspect OS, WSL availability, Linux distro, glibc, node, uv, pebble, and active SDKs."""
    sys_name = (system_name or platform.system()).lower()
    use_wsl = sys_name == "windows"

    env_info: Dict[str, Any] = {
        "host_os": sys_name,
        "execution_mode": "wsl" if use_wsl else "native",
        "wsl_distro": wsl_distro,
        "wsl_available": bool(shutil.which("wsl")) if use_wsl else False,
        "distro": {},
        "glibc_version": None,
        "glibc_ok": True,
        "has_node": False,
        "has_npm": False,
        "has_uv": False,
        "has_pebble": False,
        "pebble_version": None,
        "active_sdks": [],
        "warnings": [],
    }

    if use_wsl and not env_info["wsl_available"]:
        env_info["warnings"].append(
            "Windows does not run the Pebble SDK natively and `wsl.exe` was not found. "
            "Run `wsl --install -d Debian` from an elevated PowerShell prompt first."
        )
        return env_info

    # Check Linux distro & glibc (native Linux or inside WSL)
    if sys_name in ("linux", "windows"):
        rel_proc = _run_shell("cat /etc/os-release 2>/dev/null || true", use_wsl=use_wsl, wsl_distro=wsl_distro, runner=runner)
        env_info["distro"] = parse_os_release(rel_proc.stdout)

        ldd_proc = _run_shell("ldd --version 2>&1 | head -n 1", use_wsl=use_wsl, wsl_distro=wsl_distro, runner=runner)
        glibc = parse_glibc_version(ldd_proc.stdout + "\n" + ldd_proc.stderr)
        if glibc is not None:
            env_info["glibc_version"] = f"{glibc[0]}.{glibc[1]}"
            env_info["glibc_ok"] = glibc >= MIN_GLIBC
            if not env_info["glibc_ok"]:
                env_info["warnings"].append(
                    f"glibc {glibc[0]}.{glibc[1]} detected (< 2.38 required by QEMU watch emulator). "
                    "Upgrade to Debian 13 (trixie)+ or Ubuntu 24.04+."
                )

        # Check apt-cache for t64 package naming when apt-cache is present
        t64_proc = _run_shell(
            "command -v apt-cache >/dev/null 2>&1 && apt-cache show libglib2.0-0t64 >/dev/null 2>&1 && echo YES || echo NO",
            use_wsl=use_wsl,
            wsl_distro=wsl_distro,
            runner=runner,
        )
        has_t64 = True if "YES" in (t64_proc.stdout or "") else None
        env_info["system_packages"] = select_system_packages("linux", env_info["distro"], has_t64_glib=has_t64)
    elif sys_name == "darwin":
        env_info["system_packages"] = select_system_packages("darwin")
    else:
        env_info["system_packages"] = {"manager": "unknown", "needs_root": False, "packages": []}

    # Check tool presence
    probe = _run_shell(
        'for b in node npm uv pebble; do command -v "$b" >/dev/null 2>&1 && echo "HAS:$b"; done',
        use_wsl=use_wsl,
        wsl_distro=wsl_distro,
        runner=runner,
    )
    found = set(re.findall(r"HAS:(\w+)", probe.stdout or ""))
    env_info["has_node"] = "node" in found
    env_info["has_npm"] = "npm" in found
    env_info["has_uv"] = "uv" in found
    env_info["has_pebble"] = "pebble" in found

    if env_info["has_pebble"]:
        ver_proc = _run_shell("pebble --version 2>&1", use_wsl=use_wsl, wsl_distro=wsl_distro, runner=runner)
        if ver_proc.returncode == 0:
            env_info["pebble_version"] = (ver_proc.stdout or "").strip().splitlines()[0] if (ver_proc.stdout or "").strip() else None
        sdk_proc = _run_shell("pebble sdk list 2>&1", use_wsl=use_wsl, wsl_distro=wsl_distro, runner=runner)
        if sdk_proc.returncode == 0:
            sdks = [
                line.strip()
                for line in (sdk_proc.stdout or "").splitlines()
                if re.search(r"\b\d+\.\d+", line)
            ]
            env_info["active_sdks"] = sdks

    return env_info


def plan_install_steps(
    env_info: Dict[str, Any],
    python_version: str = "3.13",
    sdk_version: str = "latest",
    skip_system_deps: bool = False,
    force_sdk_install: bool = False,
    use_sudo: bool = True,
) -> List[Dict[str, Any]]:
    """Build ordered, idempotent installation steps based on detected environment."""
    use_wsl = env_info.get("execution_mode") == "wsl"
    wsl_distro = env_info.get("wsl_distro")
    steps: List[Dict[str, Any]] = []

    if use_wsl and not env_info.get("wsl_available"):
        steps.append({
            "id": "install_wsl2",
            "description": "Install WSL2 Debian distro (requires elevated PowerShell on Windows)",
            "manual": True,
            "command": ["wsl", "--install", "-d", wsl_distro or "Debian"],
        })
        return steps

    # 1. System build & QEMU emulator libraries
    sys_pkg_spec = env_info.get("system_packages") or {}
    mgr = sys_pkg_spec.get("manager")
    pkgs = sys_pkg_spec.get("packages") or []
    if not skip_system_deps and pkgs and mgr in ("apt-get", "dnf", "brew"):
        quoted_pkgs = " ".join(shlex.quote(p) for p in pkgs)
        if mgr == "apt-get":
            prefix = "" if use_wsl else ("sudo " if use_sudo else "")
            sh_cmd = f"{prefix}apt-get update && {prefix}apt-get install -y {quoted_pkgs}"
            steps.append({
                "id": "system_deps",
                "description": f"Install Linux build & QEMU emulator libraries ({mgr})",
                "as_root": use_wsl,
                "shell_command": sh_cmd,
                "command": build_wsl_exec_cmd(sh_cmd, wsl_distro=wsl_distro, as_root=True) if use_wsl else ["sh", "-c", sh_cmd],
            })
        elif mgr == "dnf":
            prefix = "" if use_wsl else ("sudo " if use_sudo else "")
            sh_cmd = f"{prefix}dnf install -y {quoted_pkgs}"
            steps.append({
                "id": "system_deps",
                "description": "Install Fedora build & QEMU emulator libraries (dnf)",
                "as_root": use_wsl,
                "shell_command": sh_cmd,
                "command": build_wsl_exec_cmd(sh_cmd, wsl_distro=wsl_distro, as_root=True) if use_wsl else ["sh", "-c", sh_cmd],
            })
        elif mgr == "brew":
            sh_cmd = f"brew install {quoted_pkgs}"
            steps.append({
                "id": "system_deps",
                "description": "Install macOS dependencies (Homebrew)",
                "as_root": False,
                "shell_command": sh_cmd,
                "command": ["sh", "-c", sh_cmd],
            })

    # 2. Install uv (as normal user, never root)
    if not env_info.get("has_uv"):
        sh_cmd = "curl -LsSf https://astral.sh/uv/install.sh | sh"
        steps.append({
            "id": "install_uv",
            "description": "Install `uv` Python tool manager into ~/.local/bin",
            "as_root": False,
            "shell_command": sh_cmd,
            "command": build_wsl_exec_cmd(sh_cmd, wsl_distro=wsl_distro, as_root=False) if use_wsl else ["sh", "-c", sh_cmd],
        })

    # 3. Install pebble-tool pinned to Python 3.13 (Python 3.14 is unsupported by pebble-tool)
    if not env_info.get("has_pebble"):
        py_ver = shlex.quote(python_version)
        sh_cmd = f"uv tool install pebble-tool --python {py_ver} && uv tool update-shell"
        steps.append({
            "id": "install_pebble_tool",
            "description": f"Install pebble-tool via uv pinned to Python {python_version}",
            "as_root": False,
            "shell_command": sh_cmd,
            "command": (
                build_wsl_exec_cmd(sh_cmd, wsl_distro=wsl_distro, as_root=False)
                if use_wsl
                else ["sh", "-c", 'export PATH="$HOME/.local/bin:$PATH"; ' + sh_cmd]
            ),
        })

    # 4. Install Pebble SDK
    has_active_sdk = any("(active)" in s.lower() for s in (env_info.get("active_sdks") or []))
    if force_sdk_install or not has_active_sdk:
        sdk_ver = shlex.quote(sdk_version)
        sh_cmd = f"pebble sdk install {sdk_ver}"
        steps.append({
            "id": "install_pebble_sdk",
            "description": f"Install Pebble SDK ({sdk_version}) + ARM toolchain",
            "as_root": False,
            "shell_command": sh_cmd,
            "command": (
                build_wsl_exec_cmd(sh_cmd, wsl_distro=wsl_distro, as_root=False)
                if use_wsl
                else ["sh", "-c", 'export PATH="$HOME/.local/bin:$PATH"; ' + sh_cmd]
            ),
        })

    # 5. Verify installation
    verify_cmd = "pebble --version && pebble sdk list"
    steps.append({
        "id": "verify",
        "description": "Verify pebble CLI and installed SDKs",
        "as_root": False,
        "shell_command": verify_cmd,
        "command": build_wsl_exec_cmd(verify_cmd, wsl_distro=wsl_distro, as_root=False) if use_wsl else ["sh", "-c", 'export PATH="$HOME/.local/bin:$PATH"; ' + verify_cmd],
    })

    return steps


def execute_steps(
    steps: List[Dict[str, Any]],
    dry_run: bool = False,
    runner: Optional[Callable[..., subprocess.CompletedProcess[str]]] = None,
) -> List[Dict[str, Any]]:
    run_fn = runner or subprocess.run
    results: List[Dict[str, Any]] = []
    for step in steps:
        entry: Dict[str, Any] = {
            "id": step["id"],
            "description": step["description"],
            "command": step["command"],
            "executed": False,
            "ok": True,
        }
        if dry_run or step.get("manual"):
            if step.get("manual"):
                entry["manual_required"] = True
            results.append(entry)
            continue

        proc = run_fn(step["command"], capture_output=True, text=True, timeout=600)
        entry["executed"] = True
        entry["returncode"] = proc.returncode
        entry["ok"] = proc.returncode == 0
        entry["stdout"] = (proc.stdout or "").strip()
        entry["stderr"] = (proc.stderr or "").strip()
        results.append(entry)
        if not entry["ok"]:
            break
    return results


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="install_pebble_sdk.py",
        description=(
            "Zero-dependency Pebble SDK, pebble-tool (Python 3.13), and QEMU emulator installer "
            "for Linux, macOS, and Windows (WSL2)."
        ),
    )
    p.add_argument(
        "--wsl-distro",
        default=os.environ.get("PEBBLE_WSL_DISTRO") or None,
        help="Target WSL2 distro on Windows (e.g. Debian or Ubuntu).",
    )
    p.add_argument(
        "--python-version",
        default="3.13",
        help="Python version passed to `uv tool install pebble-tool --python` (3.10-3.13; default: 3.13).",
    )
    p.add_argument(
        "--sdk-version",
        default="latest",
        help="Pebble SDK version to install (default: latest).",
    )
    p.add_argument(
        "--skip-system-deps",
        action="store_true",
        help="Skip OS package manager step (apt-get/dnf/brew); only install uv, pebble-tool, and SDK.",
    )
    p.add_argument(
        "--no-sudo",
        action="store_true",
        help="Do not prefix Linux apt-get/dnf commands with sudo (use if already running as root).",
    )
    p.add_argument(
        "--force-sdk",
        action="store_true",
        help="Run `pebble sdk install` even if an active SDK is already installed.",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Run preflight checks and print planned commands without modifying the system.",
    )
    p.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON summary (ideal for coding agents).",
    )
    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    env_info = detect_environment(wsl_distro=args.wsl_distro)
    steps = plan_install_steps(
        env_info,
        python_version=args.python_version,
        sdk_version=args.sdk_version,
        skip_system_deps=args.skip_system_deps,
        force_sdk_install=args.force_sdk,
        use_sudo=not args.no_sudo,
    )
    results = execute_steps(steps, dry_run=args.dry_run)
    all_ok = all(r.get("ok") for r in results) and env_info.get("glibc_ok", True)

    report = {
        "ok": all_ok,
        "dry_run": args.dry_run,
        "environment": env_info,
        "steps": results,
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Host OS        : {env_info['host_os']} ({env_info['execution_mode']})")
        if env_info.get("distro"):
            print(f"Linux Distro   : {env_info['distro'].get('PRETTY_NAME') or env_info['distro'].get('ID')}")
        if env_info.get("glibc_version"):
            print(f"glibc Version  : {env_info['glibc_version']} ({'OK >= 2.38' if env_info['glibc_ok'] else 'TOO OLD < 2.38'})")
        print(f"Detected Tools : node={env_info['has_node']} npm={env_info['has_npm']} uv={env_info['has_uv']} pebble={env_info['has_pebble']}")
        if env_info.get("pebble_version"):
            print(f"Pebble Version : {env_info['pebble_version']}")
        for w in env_info.get("warnings") or []:
            print(f"WARNING        : {w}")
        print("\nPlanned / Executed Steps:")
        for r in results:
            tag = "DRY-RUN" if not r["executed"] else ("OK" if r["ok"] else "FAILED")
            print(f"  [{tag}] {r['id']}: {r['description']}")
            print(f"          cmd: {' '.join(r['command'])}")
            if r.get("executed") and not r.get("ok") and r.get("stderr"):
                print(f"          stderr: {r['stderr']}")

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
