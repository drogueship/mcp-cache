# SPDX-License-Identifier: GPL-3.0-or-later
"""
Armory MCP — Standalone Blender Extension (Blender 4.2+ / 5.2+ LTS & Armory3D).

Metadata is defined in `blender_manifest.toml` per the official Blender Extensions Platform
specification. For Blender 2.80-3.6 LTS, use the legacy zip built by `armory_mcp/build_extension.py`.
"""

from . import armory_ops, export_ops, runtime, scene_ops, ui
from .server import ArmoryMCPServer

__all__ = [
    "ArmoryMCPServer",
    "armory_ops",
    "export_ops",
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
