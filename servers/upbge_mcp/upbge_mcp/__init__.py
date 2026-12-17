"""UPBGE MCP standalone package — zero-API native `bpy` + 60 FPS `bge` live game-loop MCP (port 9879)."""

from .breakables import BREAKABLE_PRESETS, generate_breakable_bpy_script
from .bridge import UPBGEBridge
from .connection import DEFAULT_HOST, DEFAULT_PORT, UPBGEConnection, get_upbge_connection
from . import guides
from . import safe_mode
from . import scripts
from .version import (
    build_target_profile,
    detect_version,
    discover_upbge_installations,
)

__all__ = [
    "BREAKABLE_PRESETS",
    "generate_breakable_bpy_script",
    "UPBGEBridge",
    "UPBGEConnection",
    "get_upbge_connection",
    "DEFAULT_HOST",
    "DEFAULT_PORT",
    "build_target_profile",
    "detect_version",
    "discover_upbge_installations",
    "guides",
    "safe_mode",
    "scripts",
]
