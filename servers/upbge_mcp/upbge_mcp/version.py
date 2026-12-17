"""
UPBGE & Blender Target Version and Capability Detector.
Supports UPBGE 0.2.5 / 0.36 (Blender 3.6 LTS) / 0.4x / 0.5x+.
"""

import glob
import json
import os
import re
import shutil
import subprocess
from typing import Any, Dict, List, Optional, Sequence, Tuple


def _version_sort_key(path: str) -> Tuple[int, ...]:
    match = re.search(r"(?:UPBGE|Blender)[\s_-]+(\d+(?:\.\d+)*)", path, flags=re.IGNORECASE)
    if not match:
        return (0,)
    return tuple(int(part) for part in match.group(1).split("."))


def discover_upbge_installations() -> List[str]:
    """Discover installed UPBGE (or Blender) binaries across env vars, common directories, and PATH."""
    candidates: List[str] = []

    env_bin = os.getenv("UPBGE_MCP_BIN") or os.getenv("UPBGE_BIN") or os.getenv("BLENDER_BIN")
    if env_bin and os.path.isfile(env_bin):
        candidates.append(env_bin)

    home = os.path.expanduser("~")
    search_roots = [
        r"C:\UPBGE",
        r"C:\Program Files\UPBGE",
        os.path.join(home, "UPBGE"),
        os.path.join(home, "Downloads"),
    ]
    found: List[str] = []
    for root in search_roots:
        if os.path.isdir(root):
            found.extend(glob.glob(os.path.join(root, "*upbge*", "blender.exe")))
            direct = os.path.join(root, "blender.exe")
            if os.path.isfile(direct):
                found.append(direct)
    found.sort(key=_version_sort_key, reverse=True)
    candidates.extend(found)

    for cmd in ("upbge", "blender"):
        resolved = shutil.which(cmd)
        if resolved:
            candidates.append(resolved)

    seen = set()
    unique: List[str] = []
    for item in candidates:
        norm = os.path.normcase(os.path.abspath(item))
        if norm not in seen and os.path.isfile(item):
            seen.add(norm)
            unique.append(item)
    return unique


def build_target_profile(
    blender_version_tuple: Optional[Sequence[int]] = None,
    blender_version_string: Optional[str] = None,
    is_upbge: bool = False,
    upbge_version_tuple: Optional[Sequence[int]] = None,
    upbge_version_string: Optional[str] = None,
    runtime_mode: str = "external",
) -> Dict[str, Any]:
    """Build a structured capability profile for UPBGE and its underlying Blender version."""
    b_tuple: Optional[List[int]] = list(blender_version_tuple) if blender_version_tuple else None
    u_tuple: Optional[List[int]] = list(upbge_version_tuple) if upbge_version_tuple else None

    profile: Dict[str, Any] = {
        "is_blender": b_tuple is not None,
        "is_upbge": bool(is_upbge),
        "game_engine": "upbge" if is_upbge else "none",
        "runtime_mode": runtime_mode,  # "upbge_bge" | "upbge_bpy" | "blender_bpy" | "external"
        "blender_version": blender_version_string,
        "blender_version_tuple": b_tuple,
        "upbge_version": upbge_version_string,
        "upbge_version_tuple": u_tuple,
        "target_family": "unknown",
        "hardware_tier": "UNKNOWN",
        "low_graphics_laptop_compatible": False,
        "api_profile": {
            "eevee_engine": "BLENDER_EEVEE",
            "principled_specular_socket": "Specular",
            "principled_subsurface_socket": "Subsurface",
            "has_temp_override": False,
            "has_gpu_offscreen": False,
            "has_collections": False,
            "has_timers": False,
            "has_extensions": False,
            "has_media_type_video": False,
            "has_bge": bool(is_upbge),
        },
        "notes": [],
    }

    if b_tuple and len(b_tuple) >= 2:
        major, minor = int(b_tuple[0]), int(b_tuple[1])
        ver = (major, minor)
        api = profile["api_profile"]
        api["has_collections"] = ver >= (2, 80)
        api["has_timers"] = ver >= (2, 80)
        api["has_gpu_offscreen"] = ver >= (2, 80)
        api["has_temp_override"] = ver >= (3, 2)
        api["has_extensions"] = ver >= (4, 2)
        api["has_media_type_video"] = ver >= (5, 0)

        if ver >= (4, 2):
            api["eevee_engine"] = "BLENDER_EEVEE_NEXT"
        elif ver >= (2, 80):
            api["eevee_engine"] = "BLENDER_EEVEE"
        else:
            api["eevee_engine"] = "BLENDER_RENDER"

        if ver >= (4, 0):
            api["principled_specular_socket"] = "Specular IOR Level"
            api["principled_subsurface_socket"] = "Subsurface Weight"

        if major >= 5:
            profile["target_family"] = "upbge_0_5x" if is_upbge else "blender_5_x"
            profile["hardware_tier"] = "TIER_3_MODERN_GPU_REQUIRED"
            profile["low_graphics_laptop_compatible"] = False
            profile["notes"].append("UPBGE 0.5x / Blender 5.x: EEVEE-Next, Principled BSDF v2, and native bge.")
        elif major >= 4:
            profile["target_family"] = "upbge_0_4x" if is_upbge else "blender_4_x"
            profile["hardware_tier"] = "TIER_3_MODERN_GPU_REQUIRED"
            profile["low_graphics_laptop_compatible"] = False
            profile["notes"].append("UPBGE 0.4x / Blender 4.x: OpenGL 4.3+, EEVEE-Next (4.2+), Principled BSDF v2.")
        elif major == 3 and minor == 6:
            profile["target_family"] = "upbge_0_36" if is_upbge else "blender_3_6_lts"
            profile["hardware_tier"] = "TIER_1_LTS_BASELINE_OPTIMAL"
            profile["low_graphics_laptop_compatible"] = True
            profile["notes"].append("UPBGE 0.36 (Blender 3.6 LTS): OpenGL 3.3 Golden Baseline with Classic EEVEE and native bge.")
        elif major == 3 or (major == 2 and minor >= 80):
            profile["target_family"] = "upbge_0_3x" if is_upbge else "blender_2_8x_3_5"
            profile["hardware_tier"] = "TIER_2_TRANSITIONAL_OPENGL33"
            profile["low_graphics_laptop_compatible"] = True
            profile["notes"].append("UPBGE 0.3x / Blender 2.80 - 3.5: OpenGL 3.3 compatible.")
        else:
            profile["target_family"] = "upbge_0_2_5" if is_upbge else "blender_2_79"
            profile["hardware_tier"] = "TIER_0_ULTRA_LEGACY_POTATO"
            profile["low_graphics_laptop_compatible"] = True
            profile["notes"].append("UPBGE 0.2.5b / Blender 2.79b: OpenGL 2.1+.")
    elif is_upbge:
        profile["target_family"] = "upbge_bge_runtime"
        profile["hardware_tier"] = "TIER_1_LTS_BASELINE_OPTIMAL"
        profile["low_graphics_laptop_compatible"] = True
        profile["notes"].append("Running inside UPBGE native 60 FPS bge game loop.")

    if is_upbge:
        profile["notes"].append("UPBGE native bpy + 60 FPS bge bridge active on port 9879.")

    return profile


def detect_version() -> Dict[str, Any]:
    """Detect UPBGE / Blender runtime version safely."""
    b_tuple: Optional[List[int]] = None
    b_str: Optional[str] = None
    is_upbge = False
    u_tuple: Optional[List[int]] = None
    u_str: Optional[str] = None
    runtime_mode = "external"
    extra_notes: List[str] = []
    binary_path: Optional[str] = None
    installed_bins: List[str] = []

    try:
        import bpy

        b_str = bpy.app.version_string
        b_tuple = list(bpy.app.version)
        runtime_mode = "blender_bpy"
        if hasattr(bpy.app, "upbge_version"):
            is_upbge = True
            u_tuple = list(bpy.app.upbge_version)
            u_str = getattr(bpy.app, "upbge_version_string", ".".join(map(str, u_tuple)))
            runtime_mode = "upbge_bpy"
    except ImportError:
        pass

    try:
        import bge

        is_upbge = True
        runtime_mode = "upbge_bge" if b_tuple is None else "upbge_bpy"
        if hasattr(bge, "app") and hasattr(bge.app, "upbge_version"):
            u_str = getattr(bge.app, "upbge_version_string", str(bge.app.upbge_version))
            u_tuple = list(bge.app.upbge_version)
        elif hasattr(bge, "logic") and hasattr(bge.logic, "getBlendFileVersion"):
            u_str = "0.2.5"
            u_tuple = [0, 2, 5]
        elif u_tuple is None:
            u_str = "0.3x"
            u_tuple = [0, 3, 0]
        if b_tuple is None and hasattr(bge, "app") and hasattr(bge.app, "version"):
            b_tuple = list(bge.app.version)
            b_str = getattr(bge.app, "version_string", ".".join(map(str, b_tuple)))
    except ImportError:
        pass

    if b_tuple is None and not is_upbge:
        installed_bins = discover_upbge_installations()
        found_bin = installed_bins[0] if installed_bins else None
        if found_bin:
            try:
                probe_expr = (
                    "import bpy, json; "
                    "up = list(bpy.app.upbge_version) if hasattr(bpy.app, 'upbge_version') else None; "
                    "print('__VER_DETECT__:' + json.dumps({"
                    "'ver': list(bpy.app.version), 'str': bpy.app.version_string, "
                    "'upbge': up, 'upbge_str': getattr(bpy.app, 'upbge_version_string', None)}))"
                )
                proc = subprocess.run(
                    [found_bin, "-b", "--python-expr", probe_expr],
                    capture_output=True,
                    text=True,
                    timeout=12,
                )
                for line in proc.stdout.splitlines():
                    if "__VER_DETECT__:" in line:
                        payload = json.loads(line.split("__VER_DETECT__:", 1)[1])
                        b_str = payload.get("str")
                        b_tuple = payload.get("ver")
                        if payload.get("upbge"):
                            is_upbge = True
                            u_tuple = payload["upbge"]
                            u_str = payload.get("upbge_str") or ".".join(map(str, u_tuple))
                        binary_path = found_bin
                        break
            except Exception as exc:
                extra_notes.append(f"Binary probe error: {exc}")

    info = build_target_profile(
        blender_version_tuple=b_tuple,
        blender_version_string=b_str,
        is_upbge=is_upbge,
        upbge_version_tuple=u_tuple,
        upbge_version_string=u_str,
        runtime_mode=runtime_mode,
    )
    if binary_path:
        info["binary_path"] = binary_path
    if installed_bins:
        info["installed_binaries"] = installed_bins
    if extra_notes:
        info["notes"].extend(extra_notes)
    return info
