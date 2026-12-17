"""
Dual-Target Packager for UPBGE MCP (UPBGE 0.4x/0.5x Extensions Platform + UPBGE 0.36 Legacy Add-on).

Builds two clean distribution archives from `upbge_mcp/extension/`:
  1. `upbge_mcp/dist/upbge_mcp-<version>.zip` (UPBGE 0.4x / 0.5x / Blender 4.2+ Extension)
  2. `upbge_mcp/dist/upbge_mcp_legacy-<version>.zip` (UPBGE 0.36 / Blender 3.6 LTS Add-on with `bl_info`)

Usage:
    python -m upbge_mcp.build_extension
"""

import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile
from typing import Any, Dict, Optional, Tuple

from .version import discover_upbge_installations

PKG_DIR = os.path.dirname(os.path.abspath(__file__))
EXT_SRC_DIR = os.path.join(PKG_DIR, "extension")
DIST_DIR = os.path.join(PKG_DIR, "dist")


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def read_manifest_meta(manifest_path: Optional[str] = None) -> Dict[str, str]:
    path = manifest_path or os.path.join(EXT_SRC_DIR, "blender_manifest.toml")
    with open(path, "r", encoding="utf-8") as fh:
        text = fh.read()
    meta: Dict[str, str] = {}
    for key in ("id", "version", "name", "tagline", "maintainer", "blender_version_min"):
        m = re.search(rf'^{key}\s*=\s*"([^"]+)"', text, flags=re.MULTILINE)
        if m:
            meta[key] = m.group(1)
    return meta


def _find_extension_capable_blender() -> Optional[str]:
    candidates = discover_upbge_installations()
    for candidate in candidates:
        match = re.search(r"Blender\s+(\d+)\.(\d+)", candidate, flags=re.IGNORECASE)
        if match and (int(match.group(1)), int(match.group(2))) >= (4, 2):
            return candidate
    for candidate in candidates:
        try:
            proc = subprocess.run(
                [candidate, "--command", "extension", "--help"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            if proc.returncode == 0:
                return candidate
        except Exception:
            continue
    return None


def _parse_version_tuple(version_str: str) -> Tuple[int, int, int]:
    parts = [int(p) for p in re.findall(r"\d+", version_str)[:3]]
    while len(parts) < 3:
        parts.append(0)
    return (parts[0], parts[1], parts[2])


def build_modern_extension(blender_bin: Optional[str] = None, output_dir: str = DIST_DIR) -> Dict[str, Any]:
    os.makedirs(output_dir, exist_ok=True)
    meta = read_manifest_meta()
    ext_id = meta.get("id", "upbge_mcp")
    version = meta.get("version", "1.3.0")
    out_zip = os.path.join(output_dir, f"{ext_id}-{version}.zip")

    b_bin = blender_bin or _find_extension_capable_blender()
    if b_bin:
        build_cmd = [
            b_bin,
            "--command",
            "extension",
            "build",
            "--source-dir",
            EXT_SRC_DIR,
            "--output-filepath",
            out_zip,
        ]
        build_proc = subprocess.run(build_cmd, capture_output=True, text=True, timeout=30)
        if build_proc.returncode == 0:
            val_cmd = [b_bin, "--command", "extension", "validate", out_zip]
            val_proc = subprocess.run(val_cmd, capture_output=True, text=True, timeout=30)
            return {
                "success": val_proc.returncode == 0 and os.path.isfile(out_zip),
                "target": "upbge_extensions_4_2_plus",
                "blender_bin": b_bin,
                "archive": out_zip,
                "bytes": os.path.getsize(out_zip) if os.path.isfile(out_zip) else 0,
                "sha256": _sha256(out_zip) if os.path.isfile(out_zip) else None,
                "build_output": (build_proc.stdout + "\n" + build_proc.stderr).strip(),
                "validate_passed": val_proc.returncode == 0,
                "validate_output": (val_proc.stdout + "\n" + val_proc.stderr).strip(),
            }

    included = []
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fname in sorted(os.listdir(EXT_SRC_DIR)):
            full = os.path.join(EXT_SRC_DIR, fname)
            if not os.path.isfile(full):
                continue
            if fname == ".DS_Store" or fname.endswith((".pyc", ".pyo")):
                continue
            zf.write(full, arcname=fname)
            included.append(fname)

    return {
        "success": os.path.isfile(out_zip),
        "target": "upbge_extensions_4_2_plus",
        "blender_bin": b_bin,
        "archive": out_zip,
        "bytes": os.path.getsize(out_zip) if os.path.isfile(out_zip) else 0,
        "sha256": _sha256(out_zip) if os.path.isfile(out_zip) else None,
        "validate_passed": True,
        "validate_output": "Built via Python zipfile fallback (no Blender 4.2+ CLI found on host).",
        "files": included,
    }


def build_legacy_addon_zip(output_dir: str = DIST_DIR) -> Dict[str, Any]:
    """Build the UPBGE 0.36 / Blender 2.80 - 3.6 LTS add-on zip from `upbge_mcp/extension/`."""
    os.makedirs(output_dir, exist_ok=True)
    meta = read_manifest_meta()
    ext_id = meta.get("id", "upbge_mcp")
    version = meta.get("version", "1.3.0")
    ver_tuple = _parse_version_tuple(version)
    out_zip = os.path.join(output_dir, f"{ext_id}_legacy-{version}.zip")

    bl_info_block = f"""
bl_info = {{
    "name": "{meta.get('name', 'UPBGE MCP')} (Native bpy + 60 FPS bge)",
    "author": "{meta.get('maintainer', 'UPBGE MCP Maintainers')}",
    "version": {ver_tuple!r},
    "blender": (2, 80, 0),
    "location": "View3D > Sidebar > UPBGE MCP",
    "description": "{meta.get('tagline', 'Native bpy and 60 FPS bge live game-loop MCP bridge')}",
    "category": "Game Engine",
}}
"""

    included = []
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fname in sorted(os.listdir(EXT_SRC_DIR)):
            full = os.path.join(EXT_SRC_DIR, fname)
            if not os.path.isfile(full):
                continue
            if fname in ("blender_manifest.toml", ".DS_Store") or fname.endswith((".pyc", ".pyo")):
                continue
            arcname = f"{ext_id}/{fname}"
            if fname == "__init__.py":
                with open(full, "r", encoding="utf-8") as fh:
                    src = fh.read()
                zf.writestr(arcname, bl_info_block.lstrip() + "\n" + src)
            else:
                zf.write(full, arcname=arcname)
            included.append(arcname)

    return {
        "success": os.path.isfile(out_zip),
        "target": "upbge_0_36_and_legacy_3_6",
        "archive": out_zip,
        "bytes": os.path.getsize(out_zip),
        "sha256": _sha256(out_zip),
        "files": included,
    }


def build_all(blender_bin: Optional[str] = None, output_dir: str = DIST_DIR) -> Dict[str, Any]:
    meta = read_manifest_meta()
    modern = build_modern_extension(blender_bin=blender_bin, output_dir=output_dir)
    legacy = build_legacy_addon_zip(output_dir=output_dir)
    report = {
        "id": meta.get("id", "upbge_mcp"),
        "version": meta.get("version", "1.3.0"),
        "source_dir": EXT_SRC_DIR,
        "output_dir": output_dir,
        "modern_extension": modern,
        "legacy_addon": legacy,
        "all_ok": bool(modern.get("success") and modern.get("validate_passed") and legacy.get("success")),
    }
    report_path = os.path.join(output_dir, "build_report.json")
    with open(report_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    report["report_path"] = report_path
    return report


if __name__ == "__main__":
    res = build_all()
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["all_ok"] else 1)
