"""
Blender & Armory3D Target Version and Capability Detector.
Compatible from Blender 2.79 through Blender 3.6 LTS, 4.x, 5.x (including 5.2 LTS),
Armory3D (Kha/Haxe/Iron), and UPBGE.
"""

import glob
import json
import os
import re
import shutil
import subprocess
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple


def _version_sort_key(path: str) -> Tuple[int, ...]:
    """Extract numeric version tuple from a Blender installation path for sorting newest-first."""
    match = re.search(r"Blender\s+(\d+(?:\.\d+)*)", path, flags=re.IGNORECASE)
    if not match:
        return (0,)
    return tuple(int(part) for part in match.group(1).split("."))


def discover_blender_installations() -> List[str]:
    """Discover installed Blender binaries across standard OS locations and PATH (newest first)."""
    candidates: List[str] = []

    env_bin = os.getenv("ARMORY_MCP_BLENDER_BIN") or os.getenv("WILL_BLEND_BLENDER_BIN") or os.getenv("BLENDER_BIN")
    if env_bin and os.path.isfile(env_bin):
        candidates.append(env_bin)

    win_roots = [
        r"C:\Program Files\Blender Foundation",
        r"C:\Program Files (x86)\Blender Foundation",
    ]
    win_found: List[str] = []
    for root in win_roots:
        if os.path.isdir(root):
            win_found.extend(glob.glob(os.path.join(root, "Blender *", "blender.exe")))
            direct = os.path.join(root, "Blender", "blender.exe")
            if os.path.isfile(direct):
                win_found.append(direct)
    win_found.sort(key=_version_sort_key, reverse=True)
    candidates.extend(win_found)

    for cmd in ("blender",):
        resolved = shutil.which(cmd)
        if resolved:
            candidates.append(resolved)

    unix_paths = [
        "/usr/bin/blender",
        "/usr/local/bin/blender",
        "/snap/bin/blender",
        "/Applications/Blender.app/Contents/MacOS/Blender",
    ]
    for p in unix_paths:
        if os.path.isfile(p):
            candidates.append(p)

    seen = set()
    unique: List[str] = []
    for item in candidates:
        norm = os.path.normcase(os.path.abspath(item))
        if norm not in seen and os.path.isfile(item):
            seen.add(norm)
            unique.append(item)
    return unique


def discover_armory_sdk() -> Optional[str]:
    """Probe common environment variables and local directories for an installed Armory3D SDK."""
    env_sdk = os.getenv("ARMORY_SDK_PATH") or os.getenv("ARMSDK")
    if env_sdk and os.path.isdir(env_sdk):
        return os.path.abspath(env_sdk)

    home = os.path.expanduser("~")
    candidates = [
        r"C:\ArmorySDK",
        r"C:\armsdk",
        os.path.join(home, "ArmorySDK"),
        os.path.join(home, "armsdk"),
        os.path.join(home, "Documents", "ArmorySDK"),
        os.path.join(home, "Documents", "armsdk"),
        "/opt/armsdk",
        "/usr/local/armsdk",
    ]
    for cand in candidates:
        if os.path.isdir(cand) and (
            os.path.isdir(os.path.join(cand, "armory"))
            or os.path.isdir(os.path.join(cand, "Kha"))
            or os.path.isdir(os.path.join(cand, "iron"))
        ):
            return os.path.abspath(cand)
    return None


def build_target_profile(
    blender_version_tuple: Optional[Sequence[int]] = None,
    blender_version_string: Optional[str] = None,
    is_armory: bool = False,
    armory_version: Optional[str] = None,
    armory_sdk_path: Optional[str] = None,
    is_upbge: bool = False,
    upbge_version_tuple: Optional[Sequence[int]] = None,
    upbge_version_string: Optional[str] = None,
    runtime_mode: str = "external",
) -> Dict[str, Any]:
    """Build a target-version capability profile for any Blender / Armory3D / UPBGE build."""
    b_tuple: Optional[List[int]] = list(blender_version_tuple) if blender_version_tuple else None
    u_tuple: Optional[List[int]] = list(upbge_version_tuple) if upbge_version_tuple else None

    if is_armory:
        game_engine = "armory3d"
    elif is_upbge:
        game_engine = "upbge"
    else:
        game_engine = "none"

    profile: Dict[str, Any] = {
        "is_blender": b_tuple is not None,
        "is_armory": bool(is_armory),
        "armory_version": armory_version,
        "armory_sdk_path": armory_sdk_path,
        "is_upbge": bool(is_upbge),
        "game_engine": game_engine,  # "armory3d" | "upbge" | "none"
        "runtime_mode": runtime_mode,  # "armory_bpy" | "blender_bpy" | "upbge_bpy" | "upbge_bge" | "external"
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
            "has_wm_obj_export": False,
            "has_wm_stl_export": False,
            "has_wm_usd_export": False,
            "has_collection_exporters": False,
            "has_armory": bool(is_armory),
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
        api["has_wm_usd_export"] = ver >= (2, 82)
        api["has_temp_override"] = ver >= (3, 2)
        api["has_wm_obj_export"] = ver >= (3, 2)
        api["has_extensions"] = ver >= (4, 2)
        api["has_wm_stl_export"] = ver >= (4, 2)
        api["has_collection_exporters"] = ver >= (4, 2)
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
            if is_armory:
                profile["target_family"] = "armory_blender_5_x"
            elif is_upbge:
                profile["target_family"] = "upbge_0_5x"
            else:
                profile["target_family"] = "blender_5_x"
            profile["hardware_tier"] = "TIER_3_MODERN_GPU_REQUIRED"
            profile["low_graphics_laptop_compatible"] = False
            profile["notes"].append(
                "Blender 5.x target: uses BLENDER_EEVEE_NEXT, Principled BSDF v2 sockets, "
                "bpy.ops.wm.{obj,stl,usd,alembic}_export, and image_settings.media_type='VIDEO'."
            )
        elif major >= 4:
            if is_armory:
                profile["target_family"] = "armory_blender_4_x"
            elif is_upbge:
                profile["target_family"] = "upbge_0_4x"
            else:
                profile["target_family"] = "blender_4_x"
            profile["hardware_tier"] = "TIER_3_MODERN_GPU_REQUIRED"
            profile["low_graphics_laptop_compatible"] = False
            profile["notes"].append(
                "Blender 4.x requires OpenGL 4.3+ and EEVEE-Next (4.2+). "
                "Use Principled BSDF v2 socket names ('Specular IOR Level', 'Subsurface Weight') "
                "and bpy.ops.wm.stl_export (4.2+)."
            )
        elif major == 3 and minor == 6:
            if is_armory:
                profile["target_family"] = "armory_blender_3_6_lts"
            elif is_upbge:
                profile["target_family"] = "upbge_0_36"
            else:
                profile["target_family"] = "blender_3_6_lts"
            profile["hardware_tier"] = "TIER_1_LTS_BASELINE_OPTIMAL"
            profile["low_graphics_laptop_compatible"] = True
            profile["notes"].append(
                "Blender 3.6 LTS is the Golden Baseline for low-graphics laptops: OpenGL 3.3, "
                "Classic EEVEE, bpy.ops.wm.obj_export, and bpy.ops.export_mesh.stl."
            )
        elif major == 3 or (major == 2 and minor >= 80):
            if is_armory:
                profile["target_family"] = "armory_blender_3_x"
            elif is_upbge:
                profile["target_family"] = "upbge_0_3x"
            else:
                profile["target_family"] = "blender_2_8x_3_5"
            profile["hardware_tier"] = "TIER_2_TRANSITIONAL_OPENGL33"
            profile["low_graphics_laptop_compatible"] = True
            profile["notes"].append("Blender 2.80 - 3.5: OpenGL 3.3 compatible.")
        else:
            profile["target_family"] = "upbge_0_2_5" if is_upbge else "blender_2_79"
            profile["hardware_tier"] = "TIER_0_ULTRA_LEGACY_POTATO"
            profile["low_graphics_laptop_compatible"] = True
            profile["notes"].append(
                "Blender 2.79b / UPBGE 0.2.5b: Ultra-legacy OpenGL 2.1+. "
                "No bpy.app.timers or collections; uses legacy scene.objects.link()."
            )
    elif is_upbge:
        profile["target_family"] = "upbge_bge_runtime"
        profile["hardware_tier"] = "TIER_1_LTS_BASELINE_OPTIMAL"
        profile["low_graphics_laptop_compatible"] = True
        profile["notes"].append("Running inside UPBGE BGE 60 FPS game loop.")

    if is_armory:
        profile["notes"].append(
            "Armory3D detected: Kha/Haxe/Iron pipeline active for HTML5/WebGL, Krom, and desktop/mobile publishing."
        )
    if is_upbge:
        profile["notes"].append(
            "UPBGE detected: use upbge_mcp on port 9879 for live 60 FPS bge game-loop tools."
        )

    return profile


def detect_version() -> Dict[str, Any]:
    """Detect Blender and Armory3D versions safely across legacy and modern releases."""
    b_tuple: Optional[List[int]] = None
    b_str: Optional[str] = None
    is_armory = False
    armory_version: Optional[str] = None
    armory_sdk_path: Optional[str] = discover_armory_sdk()
    is_upbge = False
    u_tuple: Optional[List[int]] = None
    u_str: Optional[str] = None
    runtime_mode = "external"
    extra_notes: List[str] = []
    binary_path: Optional[str] = None
    installed_blenders: List[str] = []

    try:
        import bpy

        b_str = bpy.app.version_string
        b_tuple = list(bpy.app.version)
        runtime_mode = "blender_bpy"

        arm_ops = [name for name in dir(bpy.ops.arm) if not name.startswith("_")] if hasattr(bpy.ops, "arm") else []
        prefs = getattr(bpy.context, "preferences", None)
        arm_addon = prefs.addons.get("armory") if prefs is not None else None
        if arm_ops or arm_addon is not None or hasattr(bpy.types.World, "arm_exporterlist") or "arm" in sys.modules:
            is_armory = True
            runtime_mode = "armory_bpy"
            if arm_addon is not None:
                arm_prefs = getattr(arm_addon, "preferences", None)
                sdk_pref = getattr(arm_prefs, "sdk_path", None) if arm_prefs is not None else None
                if sdk_pref:
                    armory_sdk_path = sdk_pref
            arm_mod = sys.modules.get("arm")
            if arm_mod is not None and hasattr(arm_mod, "bl_info"):
                ver_t = arm_mod.bl_info.get("version")
                if ver_t:
                    armory_version = ".".join(map(str, ver_t))

        if hasattr(bpy.app, "upbge_version"):
            is_upbge = True
            u_tuple = list(bpy.app.upbge_version)
            u_str = getattr(bpy.app, "upbge_version_string", ".".join(map(str, u_tuple)))
            if not is_armory:
                runtime_mode = "upbge_bpy"
    except ImportError:
        pass

    if b_tuple is None and not is_upbge:
        installed_blenders = discover_blender_installations()
        found_bin = installed_blenders[0] if installed_blenders else None

        if found_bin:
            try:
                probe_expr = (
                    "import bpy, json; "
                    "up = list(bpy.app.upbge_version) if hasattr(bpy.app, 'upbge_version') else None; "
                    "arm_ops = [n for n in dir(bpy.ops.arm) if not n.startswith('_')]; "
                    "prefs = getattr(bpy.context, 'preferences', None); "
                    "arm_addon = prefs.addons.get('armory') if prefs else None; "
                    "sdk = getattr(getattr(arm_addon, 'preferences', None), 'sdk_path', None) if arm_addon else None; "
                    "print('__VER_DETECT__:' + json.dumps({"
                    "'ver': list(bpy.app.version), 'str': bpy.app.version_string, "
                    "'upbge': up, 'upbge_str': getattr(bpy.app, 'upbge_version_string', None), "
                    "'armory': bool(arm_ops or arm_addon is not None or hasattr(bpy.types.World, 'arm_exporterlist')), "
                    "'armory_sdk': sdk}))"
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
                        if payload.get("armory"):
                            is_armory = True
                        if payload.get("armory_sdk"):
                            armory_sdk_path = payload["armory_sdk"]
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
        is_armory=is_armory,
        armory_version=armory_version,
        armory_sdk_path=armory_sdk_path,
        is_upbge=is_upbge,
        upbge_version_tuple=u_tuple,
        upbge_version_string=u_str,
        runtime_mode=runtime_mode,
    )
    if binary_path:
        info["binary_path"] = binary_path
    if installed_blenders:
        info["installed_blenders"] = installed_blenders
    if extra_notes:
        info["notes"].extend(extra_notes)
    return info


if __name__ == "__main__":
    print(json.dumps(detect_version(), indent=2))
