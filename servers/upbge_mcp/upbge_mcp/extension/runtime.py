# SPDX-License-Identifier: GPL-3.0-or-later
"""Runtime detection, target profiles, and preferences helpers for UPBGE MCP (port 9879)."""

from contextlib import contextmanager, suppress
import ipaddress
import socket

try:
    import bpy
except ImportError:
    bpy = None

try:
    import bge
except ImportError:
    bge = None

ADDON_NAME = "UPBGE MCP"
ADDON_VERSION = (1, 3, 0)
ADDON_PROTOCOL_VERSION = 19
DEFAULT_HOST = "127.0.0.1"
NETWORK_HOST = "0.0.0.0"
DEFAULT_PORT = 9879

active_server = None
bge_loop_active = False
user_stopped_server = False
_cached_lan_ip = None

TARGET_OVERRIDE_ITEMS = [
    ("AUTO", "Auto-Detect", "Automatically detect UPBGE and Blender capabilities"),
    ("UPBGE_0_36", "UPBGE 0.36 (3.6 LTS)", "Force UPBGE 0.36 / OpenGL 3.3 Classic EEVEE profile"),
    ("UPBGE_0_4X", "UPBGE 0.4x", "Force UPBGE 0.4x (Principled BSDF v2, EEVEE-Next) profile"),
    ("UPBGE_0_5X", "UPBGE 0.5x", "Force UPBGE 0.5x (Blender 5.x) profile"),
]


def detect_target_profile(override: str = "AUTO") -> dict:
    """Detect the active UPBGE (`bpy` / `bge`) runtime and API capability matrix."""
    b_tuple = None
    b_str = None
    is_upbge = False
    u_tuple = None
    u_str = None

    if bpy is not None:
        b_tuple = list(bpy.app.version)
        b_str = bpy.app.version_string
        if hasattr(bpy.app, "upbge_version"):
            is_upbge = True
            u_tuple = list(bpy.app.upbge_version)
            u_str = getattr(bpy.app, "upbge_version_string", ".".join(map(str, u_tuple)))
        if not is_upbge:
            with suppress(Exception):
                scene = getattr(bpy.context, "scene", None)
                if scene is not None and hasattr(scene, "game_settings"):
                    is_upbge = True
                    u_str = u_str or f"UPBGE (Blender {b_tuple[0]}.{b_tuple[1]})"

    if bge is not None:
        is_upbge = True
        app = getattr(bge, "app", None)
        if u_tuple is None and app is not None and hasattr(app, "upbge_version"):
            u_tuple = list(app.upbge_version)
            u_str = getattr(app, "upbge_version_string", ".".join(map(str, u_tuple)))
        if b_tuple is None and app is not None and hasattr(app, "version"):
            b_tuple = list(app.version)
            b_str = getattr(app, "version_string", ".".join(map(str, b_tuple)))
        if u_tuple is None and hasattr(bge, "logic") and hasattr(bge.logic, "getBlendFileVersion"):
            u_tuple = [0, 2, 5]
            u_str = u_str or "0.2.5"

    ver = (int(b_tuple[0]), int(b_tuple[1])) if b_tuple and len(b_tuple) >= 2 else (3, 6)
    effective_override = (override or "AUTO").upper()
    if effective_override == "UPBGE_0_36":
        ver, is_upbge = (3, 6), True
    elif effective_override == "UPBGE_0_4X":
        ver, is_upbge = (4, 2), True
    elif effective_override == "UPBGE_0_5X":
        ver, is_upbge = (5, 0), True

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
        "has_bge": is_upbge,
    }

    if eff_major >= 5:
        family = "upbge_0_5x" if is_upbge else "blender_5_x"
        tier, low_gpu = "TIER_3_MODERN_GPU_REQUIRED", False
    elif eff_major >= 4:
        family = "upbge_0_4x" if is_upbge else "blender_4_x"
        tier, low_gpu = "TIER_3_MODERN_GPU_REQUIRED", False
    elif eff_major == 3 and eff_minor == 6:
        family = "upbge_0_36" if is_upbge else "blender_3_6_lts"
        tier, low_gpu = "TIER_1_LTS_BASELINE_OPTIMAL", True
    elif eff_major == 3 or (eff_major == 2 and eff_minor >= 80):
        family = "upbge_0_3x" if is_upbge else "blender_2_8x_3_5"
        tier, low_gpu = "TIER_2_TRANSITIONAL_OPENGL33", True
    else:
        family = "upbge_0_2_5" if is_upbge else "blender_2_79"
        tier, low_gpu = "TIER_0_ULTRA_LEGACY_POTATO", True

    if bge_loop_active or (bge is not None and bpy is None):
        runtime_mode = "upbge_bge"
    elif is_upbge:
        runtime_mode = "upbge_bpy"
    else:
        runtime_mode = "blender_bpy"

    return {
        "is_blender": bpy is not None or b_tuple is not None,
        "is_upbge": is_upbge,
        "game_engine": "upbge" if is_upbge else "none",
        "runtime_mode": runtime_mode,
        "bge_loop_active": bge_loop_active,
        "blender_version": b_str,
        "blender_version_tuple": b_tuple,
        "upbge_version": u_str,
        "upbge_version_tuple": u_tuple,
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
    pkg_id = __package__ or "upbge_mcp"
    addon = prefs.addons.get(pkg_id)
    if addon is None:
        for key, entry in prefs.addons.items():
            if key == pkg_id or key.endswith(".upbge_mcp") or key == "upbge_mcp":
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
            raise ValueError("Non-loopback binding requires 'Allow Remote Connections' in UPBGE MCP preferences")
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
        if scene is not None and hasattr(scene, "upbgemcp_port"):
            return int(scene.upbgemcp_port)
        prefs = get_preferences(ctx)
        if prefs is not None and hasattr(prefs, "port"):
            return int(prefs.port)
    return DEFAULT_PORT


def resolve_target_override(context=None) -> str:
    if bpy is not None:
        ctx = context or bpy.context
        scene = getattr(ctx, "scene", None)
        if scene is not None and hasattr(scene, "upbgemcp_target_override"):
            return str(scene.upbgemcp_target_override)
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
