#!/usr/bin/env python3
"""
Zero-dependency Blender & UPBGE MCP Plugin Installer for mcp-cache.

Automatically detects installed Blender and UPBGE versions, verifies SHA-256
checksums from each server's dist/build_report.json, selects the matching
modern (Blender 4.2+ Extension) or legacy (Blender 2.80-3.6 / UPBGE 0.36)
archive, and installs + enables it headlessly.

Can also optionally download and set up:
  - UPBGE v0.36.1 (Blender 3.6 LTS) from GitHub Releases (--download-upbge-036)
  - Armory3D Legacy SDK 26.12 (Armory2612.zip) from GitHub Releases (--download-armory-sdk)

Uses Python standard library ONLY (zero pip dependencies required).
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

CACHE_ROOT = Path(__file__).resolve().parent.parent

UPBGE_0361_URLS = {
    "linux": "https://github.com/UPBGE/upbge/releases/download/v0.36.1/upbge-0.36.1-linux-x86_64.tar.xz",
    "windows": "https://github.com/UPBGE/upbge/releases/download/v0.36.1/upbge-0.36.1-windows-x86_64.7z",
}
ARMORY_2612_URL = "https://github.com/armory3d/armory_legacy/releases/download/26.12/Armory2612.zip"

LEGACY_INSTALL_EXPR = (
    "import os, bpy; "
    "p = os.environ['MCP_ADDON_PATH']; "
    "m = os.environ['MCP_ADDON_MODULE']; "
    "bpy.ops.preferences.addon_install(filepath=p, overwrite=True); "
    "bpy.ops.preferences.addon_enable(module=m); "
    "sdk = os.environ.get('MCP_ARMORY_SDK_PATH', ''); "
    "prefs = bpy.context.preferences.addons[m].preferences if (sdk and m in bpy.context.preferences.addons) else None; "
    "setattr(prefs, 'sdk_path', sdk) if (prefs is not None and hasattr(prefs, 'sdk_path')) else None; "
    "bpy.ops.wm.save_userpref()"
)


def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_version_output(output: str, executable: Optional[Path] = None) -> Dict[str, Any]:
    """Parse `blender --version` output into version tuple and host kind ('upbge' or 'blender')."""
    text = output or ""
    blender_match = re.search(r"Blender\s+(\d+)\.(\d+)(?:\.(\d+))?", text, re.IGNORECASE)
    upbge_match = re.search(r"UPBGE\s+(\d+)\.(\d+)(?:\.(\d+))?", text, re.IGNORECASE)

    if blender_match:
        major = int(blender_match.group(1))
        minor = int(blender_match.group(2))
        patch = int(blender_match.group(3) or 0)
        version = (major, minor, patch)
    elif upbge_match:
        major = int(upbge_match.group(1))
        minor = int(upbge_match.group(2))
        patch = int(upbge_match.group(3) or 0)
        version = (major, minor, patch)
    else:
        version = None

    exe_str = str(executable).lower() if executable else ""
    is_upbge = bool(upbge_match) or ("upbge" in text.lower()) or ("upbge" in exe_str)
    if not is_upbge and executable is not None:
        # Check adjacent UPBGE bge scripts directory as an extra signal
        parent = executable.parent
        if any(parent.glob("*/scripts/modules/bge")) or any(parent.glob("*/python/lib/*/site-packages/bge")):
            is_upbge = True

    return {
        "host_kind": "upbge" if is_upbge else "blender",
        "version": version,
        "version_str": ".".join(map(str, version)) if version else "unknown",
        "supports_extensions_cli": bool(version is not None and version >= (4, 2, 0)),
    }


def inspect_host(
    executable: Path,
    forced_kind: Optional[str] = None,
    runner: Optional[Callable[..., subprocess.CompletedProcess[str]]] = None,
) -> Dict[str, Any]:
    run_fn = runner or subprocess.run
    exe = Path(executable)
    if not exe.is_file():
        return {"ok": False, "executable": str(exe), "error": f"Executable not found: {exe}"}

    proc = run_fn([str(exe), "--version"], capture_output=True, text=True, timeout=20)
    combined = (proc.stdout or "") + "\n" + (proc.stderr or "")
    parsed = parse_version_output(combined, executable=exe)
    if forced_kind in ("upbge", "blender"):
        parsed["host_kind"] = forced_kind
    parsed["ok"] = proc.returncode == 0 and parsed["version"] is not None
    parsed["executable"] = str(exe)
    if not parsed["ok"]:
        parsed["error"] = f"Could not determine Blender/UPBGE version from `{exe} --version`: {combined.strip()[:200]}"
    return parsed


def discover_hosts(system_name: Optional[str] = None) -> List[Path]:
    """Locate installed Blender and UPBGE executables on the local machine."""
    sys_name = (system_name or platform.system()).lower()
    candidates: List[Path] = []

    for cmd in ("blender", "upbge"):
        found = shutil.which(cmd)
        if found:
            candidates.append(Path(found))

    patterns: List[str] = []
    home = Path.home()
    if sys_name == "windows":
        prog_files = os.environ.get("ProgramFiles", r"C:\Program Files")
        local_app = os.environ.get("LOCALAPPDATA", "")
        patterns.extend([
            os.path.join(prog_files, "Blender Foundation", "Blender *", "blender.exe"),
            r"C:\Apps\upbge*\blender.exe",
            r"C:\Apps\blender*\blender.exe",
            str(home / "apps" / "upbge*" / "blender.exe"),
            str(home / "apps" / "blender*" / "blender.exe"),
        ])
        if local_app:
            patterns.append(os.path.join(local_app, "Programs", "Blender*", "blender.exe"))
    elif sys_name == "darwin":
        patterns.extend([
            "/Applications/Blender*.app/Contents/MacOS/Blender",
            "/Applications/UPBGE*.app/Contents/MacOS/Blender",
            str(home / "Applications" / "Blender*.app" / "Contents" / "MacOS" / "Blender"),
            str(home / "Applications" / "UPBGE*.app" / "Contents" / "MacOS" / "Blender"),
        ])
    else:
        patterns.extend([
            str(home / "apps" / "upbge*" / "blender"),
            str(home / "apps" / "blender*" / "blender"),
            "/opt/upbge*/blender",
            "/opt/blender*/blender",
            "/usr/bin/blender",
            "/usr/local/bin/blender",
            "/snap/bin/blender",
        ])

    for pat in patterns:
        for match in sorted(glob.glob(pat)):
            p = Path(match)
            if p.is_file():
                candidates.append(p)

    seen = set()
    unique: List[Path] = []
    for c in candidates:
        try:
            key = str(c.resolve())
        except OSError:
            key = str(c)
        if key not in seen:
            seen.add(key)
            unique.append(c)
    return unique


def load_build_report(plugin_kind: str, cache_root: Path = CACHE_ROOT) -> Tuple[Path, Dict[str, Any]]:
    if plugin_kind == "upbge":
        server_dir = cache_root / "servers" / "upbge_mcp"
        report_path = server_dir / "upbge_mcp" / "dist" / "build_report.json"
    elif plugin_kind == "armory":
        server_dir = cache_root / "servers" / "armory_mcp"
        report_path = server_dir / "armory_mcp" / "dist" / "build_report.json"
    else:
        raise ValueError(f"Unsupported plugin kind: {plugin_kind!r}")

    if not report_path.is_file():
        raise FileNotFoundError(f"Missing build_report.json: {report_path}")
    return server_dir, json.loads(report_path.read_text(encoding="utf-8"))


def select_plugin_archive(
    plugin_kind: str,
    version: Tuple[int, int, int],
    cache_root: Path = CACHE_ROOT,
    verify_sha256: bool = True,
) -> Dict[str, Any]:
    """Select the modern (>=4.2) or legacy (<4.2) zip archive and verify its SHA-256."""
    server_dir, report = load_build_report(plugin_kind, cache_root=cache_root)
    use_modern = version >= (4, 2, 0)
    bucket_key = "modern_extension" if use_modern else "legacy_addon"
    bucket = report[bucket_key]

    archive_path = (server_dir / bucket["archive"]).resolve()
    if not archive_path.is_file():
        raise FileNotFoundError(f"Bundled plugin archive missing: {archive_path}")

    expected_sha = bucket.get("sha256", "")
    actual_sha = compute_sha256(archive_path) if verify_sha256 else expected_sha
    sha_ok = (not expected_sha) or (actual_sha.lower() == expected_sha.lower())
    if verify_sha256 and not sha_ok:
        raise ValueError(
            f"SHA-256 mismatch for {archive_path}: expected {expected_sha}, got {actual_sha}"
        )

    return {
        "plugin": plugin_kind,
        "module": report["id"],
        "version": report["version"],
        "target": bucket["target"],
        "install_method": "extension_cli" if use_modern else "legacy_bpy",
        "archive_path": str(archive_path),
        "sha256": actual_sha,
        "sha256_verified": sha_ok,
    }


def build_install_command(
    executable: Path,
    archive_or_script: Path,
    module_name: str,
    install_method: str,
    repo: str = "user_default",
    armory_sdk_path: Optional[str] = None,
) -> Tuple[List[str], Dict[str, str]]:
    """Build exact argv + extra env vars for headless installation into Blender/UPBGE."""
    if install_method == "extension_cli":
        return (
            [
                str(executable),
                "--command",
                "extension",
                "install-file",
                "-r",
                repo,
                "--enable",
                str(archive_or_script),
            ],
            {},
        )
    env_extra = {
        "MCP_ADDON_PATH": str(archive_or_script),
        "MCP_ADDON_MODULE": module_name,
    }
    if armory_sdk_path:
        env_extra["MCP_ARMORY_SDK_PATH"] = armory_sdk_path
    return (
        [
            str(executable),
            "--background",
            "--python-expr",
            LEGACY_INSTALL_EXPR,
        ],
        env_extra,
    )


def install_into_host(
    host: Dict[str, Any],
    plugin_kind: str,
    dry_run: bool = False,
    repo: str = "user_default",
    cache_root: Path = CACHE_ROOT,
    runner: Optional[Callable[..., subprocess.CompletedProcess[str]]] = None,
) -> Dict[str, Any]:
    if not host.get("ok") or not host.get("version"):
        return {"ok": False, "host": host.get("executable"), "error": host.get("error", "Invalid host")}

    selection = select_plugin_archive(plugin_kind, tuple(host["version"]), cache_root=cache_root)
    argv, env_extra = build_install_command(
        executable=Path(host["executable"]),
        archive_or_script=Path(selection["archive_path"]),
        module_name=selection["module"],
        install_method=selection["install_method"],
        repo=repo,
    )

    result: Dict[str, Any] = {
        "ok": True,
        "executed": not dry_run,
        "host": host["executable"],
        "host_kind": host["host_kind"],
        "host_version": host["version_str"],
        "plugin": plugin_kind,
        "module": selection["module"],
        "install_method": selection["install_method"],
        "archive_path": selection["archive_path"],
        "sha256_verified": selection["sha256_verified"],
        "command": argv,
    }
    if dry_run:
        return result

    env = os.environ.copy()
    env.update(env_extra)
    run_fn = runner or subprocess.run
    proc = run_fn(argv, capture_output=True, text=True, env=env, timeout=120)
    result["ok"] = proc.returncode == 0
    result["returncode"] = proc.returncode
    result["stdout"] = (proc.stdout or "").strip()
    result["stderr"] = (proc.stderr or "").strip()
    return result


def _safe_extract_zip(zip_path: Path, dest_dir: Path) -> None:
    dest_resolved = dest_dir.resolve()
    with zipfile.ZipFile(zip_path, "r") as zf:
        for member in zf.infolist():
            target = (dest_resolved / member.filename).resolve()
            if not str(target).startswith(str(dest_resolved) + os.sep) and target != dest_resolved:
                raise ValueError(f"Unsafe zip path traversal detected: {member.filename}")
        zf.extractall(dest_resolved)


def _safe_extract_tar(tar_path: Path, dest_dir: Path, strip_components: int = 1) -> None:
    dest_resolved = dest_dir.resolve()
    with tarfile.open(tar_path, "r:*") as tf:
        for member in tf.getmembers():
            parts = Path(member.name).parts
            if len(parts) <= strip_components:
                continue
            rel = Path(*parts[strip_components:])
            target = (dest_resolved / rel).resolve()
            if not str(target).startswith(str(dest_resolved) + os.sep) and target != dest_resolved:
                raise ValueError(f"Unsafe tar path traversal detected: {member.name}")
            member.name = str(rel)
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
            elif member.isfile():
                target.parent.mkdir(parents=True, exist_ok=True)
                src = tf.extractfile(member)
                if src is not None:
                    with src, target.open("wb") as out:
                        shutil.copyfileobj(src, out)
                    try:
                        os.chmod(target, member.mode)
                    except OSError:
                        pass
            elif member.issym():
                target.parent.mkdir(parents=True, exist_ok=True)
                if target.exists() or target.is_symlink():
                    target.unlink()
                os.symlink(member.linkname, target)


def _download_file(url: str, dest: Path, quiet: bool = False) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not quiet:
        print(f"Downloading {url} -> {dest} ...")
    req = urllib.request.Request(url, headers={"User-Agent": "mcp-cache-installer/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp, dest.open("wb") as fh:
        shutil.copyfileobj(resp, fh)
    return dest


def download_upbge_036(dest_dir: Path, dry_run: bool = False, quiet: bool = False) -> Dict[str, Any]:
    sys_name = platform.system().lower()
    if sys_name not in UPBGE_0361_URLS:
        return {
            "ok": False,
            "error": f"No automatic UPBGE v0.36.1 asset configured for OS '{sys_name}'. See COMPATIBILITY.md.",
        }
    url = UPBGE_0361_URLS[sys_name]
    archive_name = url.rsplit("/", 1)[-1]
    archive_path = dest_dir / archive_name
    exe_name = "blender.exe" if sys_name == "windows" else "blender"
    expected_exe = dest_dir / exe_name

    if dry_run:
        return {
            "ok": True,
            "executed": False,
            "url": url,
            "dest_dir": str(dest_dir),
            "expected_executable": str(expected_exe),
        }

    dest_dir.mkdir(parents=True, exist_ok=True)
    if not expected_exe.is_file():
        _download_file(url, archive_path, quiet=quiet)
        if archive_name.endswith(".tar.xz"):
            _safe_extract_tar(archive_path, dest_dir, strip_components=1)
        elif archive_name.endswith(".7z"):
            seven_z = shutil.which("7z") or shutil.which("7za")
            if not seven_z:
                return {
                    "ok": False,
                    "downloaded": str(archive_path),
                    "error": f"Downloaded {archive_path}, but '7z' was not found on PATH to extract it.",
                }
            proc = subprocess.run([seven_z, "x", "-y", str(archive_path), f"-o{dest_dir}"], capture_output=True, text=True)
            if proc.returncode != 0:
                return {"ok": False, "error": proc.stderr.strip() or proc.stdout.strip()}

    found_exe = expected_exe if expected_exe.is_file() else next(dest_dir.rglob(exe_name), None)
    return {
        "ok": found_exe is not None,
        "executed": True,
        "url": url,
        "dest_dir": str(dest_dir),
        "executable": str(found_exe) if found_exe else None,
    }


def download_and_extract_armory_sdk(dest_dir: Path, dry_run: bool = False, quiet: bool = False) -> Dict[str, Any]:
    archive_path = dest_dir / "Armory2612.zip"
    if dry_run:
        return {
            "ok": True,
            "executed": False,
            "url": ARMORY_2612_URL,
            "dest_dir": str(dest_dir),
            "note": "Will download Armory2612.zip, unzip to dest_dir, locate armory.py & armsdk, and install via Blender legacy addon_install.",
        }

    dest_dir.mkdir(parents=True, exist_ok=True)
    existing_armory_py = next(dest_dir.rglob("armory.py"), None)
    if not existing_armory_py:
        _download_file(ARMORY_2612_URL, archive_path, quiet=quiet)
        _safe_extract_zip(archive_path, dest_dir)
        existing_armory_py = next(dest_dir.rglob("armory.py"), None)

    if not existing_armory_py:
        return {"ok": False, "dest_dir": str(dest_dir), "error": "Extracted Armory2612.zip but could not locate armory.py."}

    sdk_dir = next((p for p in dest_dir.rglob("armsdk") if p.is_dir()), existing_armory_py.parent)
    return {
        "ok": True,
        "executed": True,
        "url": ARMORY_2612_URL,
        "dest_dir": str(dest_dir),
        "armory_py": str(existing_armory_py),
        "sdk_path": str(sdk_dir),
    }


def install_armory_sdk_into_host(
    host: Dict[str, Any],
    armory_py: Path,
    sdk_path: Path,
    dry_run: bool = False,
    runner: Optional[Callable[..., subprocess.CompletedProcess[str]]] = None,
) -> Dict[str, Any]:
    argv, env_extra = build_install_command(
        executable=Path(host["executable"]),
        archive_or_script=armory_py,
        module_name="armory",
        install_method="legacy_bpy",
        armory_sdk_path=str(sdk_path),
    )
    res: Dict[str, Any] = {
        "ok": True,
        "executed": not dry_run,
        "host": host["executable"],
        "plugin": "armory_sdk",
        "module": "armory",
        "armory_py": str(armory_py),
        "sdk_path": str(sdk_path),
        "command": argv,
    }
    if dry_run:
        return res
    env = os.environ.copy()
    env.update(env_extra)
    run_fn = runner or subprocess.run
    proc = run_fn(argv, capture_output=True, text=True, env=env, timeout=120)
    res["ok"] = proc.returncode == 0
    res["returncode"] = proc.returncode
    res["stdout"] = (proc.stdout or "").strip()
    res["stderr"] = (proc.stderr or "").strip()
    return res


def build_parser() -> argparse.ArgumentParser:
    default_upbge_dir = str(
        Path(r"C:\Apps\upbge-0.36.1") if platform.system().lower() == "windows" else Path.home() / "apps" / "upbge-0.36.1"
    )
    default_armory_dir = str(
        Path(r"C:\ArmorySDK") if platform.system().lower() == "windows" else Path.home() / "ArmorySDK"
    )

    p = argparse.ArgumentParser(
        prog="install_blender_plugins.py",
        description=(
            "Zero-dependency installer for upbge_mcp and armory_mcp Blender/UPBGE plugins. "
            "Auto-detects Blender/UPBGE versions, verifies SHA-256 checksums, and installs the right dist/ zip."
        ),
    )
    p.add_argument(
        "--blender",
        action="append",
        default=[],
        help="Path to a Blender executable (may be specified multiple times). Auto-detects if omitted.",
    )
    p.add_argument(
        "--upbge",
        action="append",
        default=[],
        help="Path to a UPBGE executable (may be specified multiple times).",
    )
    p.add_argument(
        "--plugin",
        choices=["auto", "armory", "upbge", "both"],
        default="auto",
        help="Which MCP helper plugin to install (default: auto — armory_mcp for Blender, upbge_mcp for UPBGE).",
    )
    p.add_argument(
        "--repo",
        default="user_default",
        help="Blender 4.2+ extension repository name (default: user_default).",
    )
    p.add_argument(
        "--download-upbge-036",
        action="store_true",
        help="Download and extract UPBGE v0.36.1 from GitHub Releases and install upbge_mcp_legacy into it.",
    )
    p.add_argument(
        "--upbge-dir",
        default=default_upbge_dir,
        help=f"Target directory for --download-upbge-036 (default: {default_upbge_dir}).",
    )
    p.add_argument(
        "--download-armory-sdk",
        action="store_true",
        help="Download and unzip Armory2612.zip from armory3d/armory_legacy and install armory.py into target Blender hosts.",
    )
    p.add_argument(
        "--armory-sdk-dir",
        default=default_armory_dir,
        help=f"Target directory for --download-armory-sdk (default: {default_armory_dir}).",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Inspect hosts, verify checksums, and print planned commands without modifying Blender or downloading files.",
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

    report: Dict[str, Any] = {
        "dry_run": args.dry_run,
        "downloads": {},
        "hosts": [],
        "actions": [],
    }

    explicit_targets: List[Tuple[Path, Optional[str]]] = []
    for b in args.blender:
        explicit_targets.append((Path(b).expanduser(), None))
    for u in args.upbge:
        explicit_targets.append((Path(u).expanduser(), "upbge"))

    if args.download_upbge_036:
        upbge_dl = download_upbge_036(Path(args.upbge_dir).expanduser(), dry_run=args.dry_run, quiet=args.json)
        report["downloads"]["upbge_036"] = upbge_dl
        if upbge_dl.get("ok") and upbge_dl.get("executable"):
            explicit_targets.append((Path(upbge_dl["executable"]), "upbge"))

    armory_sdk_info: Optional[Dict[str, Any]] = None
    if args.download_armory_sdk:
        armory_sdk_info = download_and_extract_armory_sdk(
            Path(args.armory_sdk_dir).expanduser(), dry_run=args.dry_run, quiet=args.json
        )
        report["downloads"]["armory_sdk"] = armory_sdk_info

    if not explicit_targets:
        for discovered in discover_hosts():
            explicit_targets.append((discovered, None))

    inspected_hosts: List[Dict[str, Any]] = []
    for exe, forced_kind in explicit_targets:
        info = inspect_host(exe, forced_kind=forced_kind)
        inspected_hosts.append(info)
    report["hosts"] = inspected_hosts

    all_ok = True
    for host in inspected_hosts:
        if not host.get("ok"):
            all_ok = False
            continue

        if args.plugin == "auto":
            plugins = ["upbge"] if host["host_kind"] == "upbge" else ["armory"]
        elif args.plugin == "both":
            plugins = ["armory", "upbge"]
        else:
            plugins = [args.plugin]

        for plug in plugins:
            act = install_into_host(host, plug, dry_run=args.dry_run, repo=args.repo)
            report["actions"].append(act)
            if not act.get("ok"):
                all_ok = False

        if armory_sdk_info and armory_sdk_info.get("ok") and host["host_kind"] == "blender":
            if args.dry_run:
                report["actions"].append({
                    "ok": True,
                    "executed": False,
                    "host": host["executable"],
                    "plugin": "armory_sdk",
                    "note": f"Would install armory.py from {args.armory_sdk_dir} into Blender {host['version_str']} via legacy addon_install.",
                })
            else:
                sdk_act = install_armory_sdk_into_host(
                    host,
                    armory_py=Path(armory_sdk_info["armory_py"]),
                    sdk_path=Path(armory_sdk_info["sdk_path"]),
                    dry_run=False,
                )
                report["actions"].append(sdk_act)
                if not sdk_act.get("ok"):
                    all_ok = False

    if not inspected_hosts and not (args.dry_run and (args.download_upbge_036 or args.download_armory_sdk)):
        report["message"] = (
            "No Blender or UPBGE executables auto-detected. Pass --blender /path/to/blender, "
            "--upbge /path/to/upbge, or --download-upbge-036."
        )

    report["ok"] = all_ok
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        if not inspected_hosts:
            print(report.get("message", "No hosts found."))
        for h in inspected_hosts:
            status = "OK" if h.get("ok") else "FAIL"
            print(f"[{status}] {h.get('host_kind', '?')} {h.get('version_str', '?')} -> {h.get('executable')}")
            if not h.get("ok"):
                print(f"       {h.get('error')}")
        for act in report["actions"]:
            mode = "DRY-RUN" if not act.get("executed") else ("INSTALLED" if act.get("ok") else "FAILED")
            print(f"  [{mode}] {act.get('plugin')} -> {act.get('host')} ({act.get('install_method', 'sdk')})")
            if act.get("archive_path"):
                print(f"           archive: {act['archive_path']} (sha256_ok={act.get('sha256_verified')})")
            if not act.get("ok") and act.get("stderr"):
                print(f"           stderr: {act['stderr']}")

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
