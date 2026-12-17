# SPDX-License-Identifier: GPL-3.0-or-later
"""
UPBGE MCP — Native `bpy` + 60 FPS `bge` Live Game-Loop Add-on / Extension (Port 9879).

Metadata is defined in `blender_manifest.toml` for UPBGE 0.4x/0.5x (Blender 4.2+).
For UPBGE 0.36 (Blender 3.6 LTS), use `upbge_mcp/dist/upbge_mcp_legacy-1.3.0.zip`.
"""

from . import runtime, scene_ops, ui
from .server import UPBGEServer
from .upbge_hook import MCPBridgeComponent, UPBGEGameHook

__all__ = [
    "UPBGEServer",
    "UPBGEGameHook",
    "MCPBridgeComponent",
    "runtime",
    "scene_ops",
    "ui",
    "register",
    "unregister",
]


def register():
    ui.register_ui()


def unregister():
    ui.unregister_ui()
