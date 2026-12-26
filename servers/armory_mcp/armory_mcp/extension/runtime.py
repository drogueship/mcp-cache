# SPDX-License-Identifier: GPL-3.0-or-later
"""Runtime detection, target profiles, and preferences helpers for Armory MCP (port 9877)."""

from contextlib import contextmanager, suppress
import ipaddress
import socket
import sys

try:
    import bpy
except ImportError:
    bpy = None

ADDON_NAME = "Armory MCP"
ADDON_VERSION = (1, 3, 0)
ADDON_PROTOCOL_VERSION = 19
DEFAULT_HOST = "127.0.0.1"
NETWORK_HOST = "0.0.0.0"
DEFAULT_PORT = 9877

active_server = None
user_stopped_server = False
_cached_lan_ip = None

TARGET_OVERRIDE_ITEMS = [
    ("AUTO", "Auto-Detect", "Automatically detect Blender and Armory3D capabilities"),
    ("ARMORY_BLENDER_3_6", "Armory3D (3.6 LTS)", "Force Armory3D on Blender 3.6 LTS target profile"),
    ("ARMORY_BLENDER_4_X", "Armory3D (4.x)", "Force Armory3D on Blender 4.x target profile"),
    ("ARMORY_BLENDER_5_X", "Armory3D (5.x)", "Force Armory3D on Blender 5.x target profile"),
    ("BLENDER_3_6_LTS", "Blender 3.6 LTS", "Force Blender 3.6 LTS / OpenGL 3.3 Classic EEVEE profile"),
    ("BLENDER_4_X", "Blender 4.x", "Force Blender 4.x (Principled BSDF v2, EEVEE-Next) profile"),
    ("BLENDER_5_X", "Blender 5.x LTS", "Force Blender 5.x (5.2 LTS+) target profile"),
]


def detect_armory_live() -> dict:
    """Accurately detect Armory3D inside Blender (avoids bpy.ops proxy false positives)."""
    info = {
        "installed": False,
        "version": None,
        "sdk_path": None,
        "operators": [],
        "world_present": False,
    }
    if bpy is None:
        return info

    arm_ops = []
    with suppress(Exception):
        if hasattr(bpy.ops, "arm"):
            arm_ops = sorted(n for n in dir(bpy.ops.arm) if not n.startswith("_"))

    arm_addon = None
    with suppress(Exception):
        prefs = getattr(bpy.context, "preferences", None)
        if prefs is not None:
            arm_addon = prefs.addons.get("armory")
            if arm_addon is None:
                for key, entry in prefs.addons.items():
                    if key == "armory" or key.endswith(".armory"):
                        arm_addon = entry
                        break

    sdk_path = None
    if arm_addon is not None:
        with suppress(Exception):
            arm_prefs = getattr(arm_addon, "preferences", None)
            sdk_path = getattr(arm_prefs, "sdk_path", None) if arm_prefs is not None else None

    arm_version = None
    arm_mod = sys.modules.get("arm") or sys.modules.get("armory")
    if arm_mod is not None:
        with suppress(Exception):
            ver_t = getattr(arm_mod, "bl_info", {}).get("version")
            if ver_t:
                arm_version = ".".join(map(str, ver_t))

    has_world_props = hasattr(bpy.types.World, "arm_exporterlist")
    world_present = "Arm" in getattr(bpy.data, "worlds", {})
    installed = bool(arm_ops or arm_addon is not None or has_world_props or arm_mod is not None)

    info.update({
        "installed": installed,
        "version": arm_version,
        "sdk_path": sdk_path,
        "operators": arm_ops,
        "world_present": world_present,
    })
    return info


def detect_target_profile(override: str = "AUTO") -> dict:
    """Detect the active Blender / Armory3D runtime and API capability matrix."""
    b_tuple = None
    b_str = None
    arm_info = detect_armory_live()
    is_armory = bool(arm_info["installed"])
    armory_version = arm_info["version"]
    armory_sdk_path = arm_info["sdk_path"]

    if bpy is not None:
        b_tuple = list(bpy.app.version)
        b_str = bpy.app.version_string

    ver = (int(b_tuple[0]), int(b_tuple[1])) if b_tuple and len(b_tuple) >= 2 else (4, 2)
    effective_override = (override or "AUTO").upper()
    if effective_override == "BLENDER_3_6_LTS":
        ver, is_armory = (3, 6), False
    elif effective_override == "BLENDER_4_X":
        ver, is_armory = (4, 2), False
    elif effective_override == "BLENDER_5_X":
        ver, is_armory = (5, 2), False
    elif effective_override == "ARMORY_BLENDER_3_6":
        ver, is_armory = (3, 6), True
    elif effective_override == "ARMORY_BLENDER_4_X":
        ver, is_armory = (4, 5), True
    elif effective_override == "ARMORY_BLENDER_5_X":
        ver, is_armory = (5, 2), True

    eff_major, eff_minor = ver
    has_temp_override = (bpy is not None and hasattr(bpy.context, "temp_override") and ver >= (3, 2))
    api_profile = {
        "eevee_engine": "BLENDER_EEVEE_NEXT" if ver >= (4, 2) else ("BLENDER_EEVEE" if ver >= (2, 80) else "BLENDER_RENDER"),
        "principled_specular_socket": "Specular IOR Level" if ver >= (4, 0) else "Specular",
        "principled_subsurface_socket": "Subsurface Weight" if ver >= (4, 0) else "Subsurface",
        "has_temp_override": has_temp_override,
        "has_gpu_offscreen": ver >= (2, 80),
        "has_collections": ver >= (2, 80),
        "has_timers": bpy is not None and hasattr(bpy.app, "timers"),
        "has_extensions": ver >= (4, 2),
        "has_media_type_video": ver >= (5, 0),
        "has_wm_obj_export": ver >= (3, 2),
        "has_wm_stl_export": ver >= (4, 2),
        "has_wm_usd_export": ver >= (2, 82),
        "has_collection_exporters": ver >= (4, 2),
        "has_armory": is_armory,
    }

    if eff_major >= 5:
        family = "armory_blender_5_x" if is_armory else "blender_5_x"
        tier, low_gpu = "TIER_3_MODERN_GPU_REQUIRED", False
    elif eff_major >= 4:
        family = "armory_blender_4_x" if is_armory else "blender_4_x"
        tier, low_gpu = "TIER_3_MODERN_GPU_REQUIRED", False
    elif eff_major == 3 and eff_minor == 6:
        family = "armory_blender_3_6_lts" if is_armory else "blender_3_6_lts"
        tier, low_gpu = "TIER_1_LTS_BASELINE_OPTIMAL", True
    elif eff_major == 3 or (eff_major == 2 and eff_minor >= 80):
        family = "armory_blender_3_x" if is_armory else "blender_2_8x_3_5"
        tier, low_gpu = "TIER_2_TRANSITIONAL_OPENGL33", True
    else:
        family, tier, low_gpu = "blender_2_79", "TIER_0_ULTRA_LEGACY_POTATO", True

    runtime_mode = "armory_bpy" if is_armory else "blender_bpy"
    game_engine = "armory3d" if is_armory else "none"

    return {
        "is_blender": bpy is not None or b_tuple is not None,
        "is_armory": is_armory,
        "armory_version": armory_version,
        "armory_sdk_path": armory_sdk_path,
        "game_engine": game_engine,
        "runtime_mode": runtime_mode,
        "blender_version": b_str,
        "blender_version_tuple": b_tuple,
        "target_override": effective_override,
        "target_family": family,
        "hardware_tier": tier,
        "low_graphics_laptop_compatible": low_gpu,
        "api_profile": api_profile,
        "external_apis_enabled": False,
        "telemetry_enabled": False,
    }


def get_preferences(context=None):
    """Look up AddonPreferences using __package__ (Blender 4.2+ Extension compliant)."""
    if bpy is None:
        return None
    ctx = context or bpy.context
    prefs = getattr(ctx, "preferences", None)
    if prefs is None:
        return None
    pkg_id = __package__ or "armory_mcp"
    addon = prefs.addons.get(pkg_id)
    if addon is None:
        for key, entry in prefs.addons.items():
            if key == pkg_id or key.endswith(".armory_mcp") or key == "armory_mcp":
                addon = entry
                break
    return getattr(addon, "preferences", None) if addon is not None else None


def detect_lan_ip(refresh: bool = False) -> str:
    """Best-effort local LAN IPv4 address for display (cached to keep UI draw fast)."""
    global _cached_lan_ip
    if _cached_lan_ip and not refresh:
        return _cached_lan_ip
    ip = ""
    with suppress(Exception):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("10.255.255.255", 1))
            ip = s.getsockname()[0]
        finally:
            s.close()
    if not ip or ip.startswith("127."):
        with suppress(Exception):
            cand = socket.gethostbyname(socket.gethostname())
            if cand and not cand.startswith("127."):
                ip = cand
    _cached_lan_ip = ip or NETWORK_HOST
    return _cached_lan_ip


def resolve_bind_address(context=None, requested_host=None) -> str:
    """Resolve safe bind address; enforces loopback unless user & Blender online_access permit remote."""
    prefs = get_preferences(context)
    if requested_host is not None and str(requested_host).strip():
        host = str(requested_host).strip()
        explicit_remote = host != DEFAULT_HOST
    else:
        host = getattr(prefs, "bind_address", DEFAULT_HOST).strip() if prefs else DEFAULT_HOST
        explicit_remote = False
    if host.lower() in ("localhost", "127.0.0.1"):
        return "127.0.0.1"
    address = ipaddress.IPv4Address(host)
    if not address.is_loopback:
        if not explicit_remote and not (prefs and getattr(prefs, "allow_remote_connections", False)):
            raise ValueError("Non-loopback binding requires 'Allow Remote Connections' in Armory MCP preferences")
        if bpy is not None and hasattr(bpy.app, "online_access") and not bpy.app.online_access:
            raise ValueError(
                "Blender 'Allow Online Access' is disabled (Preferences -> System -> Network); "
                "refusing non-loopback bind. Use 127.0.0.1 for local MCP."
            )
    return str(address)


def resolve_port(context=None) -> int:
    if bpy is not None:
        ctx = context or bpy.context
        scene = getattr(ctx, "scene", None)
        if scene is not None and hasattr(scene, "armorymcp_port"):
            return int(scene.armorymcp_port)
        prefs = get_preferences(ctx)
        if prefs is not None and hasattr(prefs, "port"):
            return int(prefs.port)
    return DEFAULT_PORT


def resolve_target_override(context=None) -> str:
    if bpy is not None:
        ctx = context or bpy.context
        scene = getattr(ctx, "scene", None)
        if scene is not None and hasattr(scene, "armorymcp_target_override"):
            return str(scene.armorymcp_target_override)
        prefs = get_preferences(ctx)
        if prefs is not None and hasattr(prefs, "target_override"):
            return str(prefs.target_override)
    return "AUTO"


@contextmanager
def script_context():
    """Provide a VIEW_3D temp_override when running operators from timers or background callbacks."""
    override = {}
    with suppress(Exception):
        if bpy is not None and hasattr(bpy.context, "temp_override"):
            window = bpy.context.window or bpy.context.window_manager.windows[0]
            override["window"] = window
            area = next((a for a in window.screen.areas if a.type == "VIEW_3D"), None)
            if area is not None:
                override["area"] = area
                region = next((r for r in area.regions if r.type == "WINDOW"), None)
                if region is not None:
                    override["region"] = region
    if not override:
        yield
        return
    with bpy.context.temp_override(**override):
        yield
