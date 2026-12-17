"""Armory MCP standalone package — zero-API Blender (`bpy`) + Armory3D + Multi-Format Exporter MCP (port 9877)."""

from .armory import (
    ARMORY_RENDER_PATHS,
    ARMORY_TARGETS,
    HAXE_TRAIT_TEMPLATES,
    generate_haxe_trait,
    get_armory_setup_guide,
    normalize_armory_target,
    resolve_exporter_spec,
)
from .breakables import BREAKABLE_PRESETS, generate_breakable_armory_trait, generate_breakable_bpy_script
from .bridge import ArmoryBridge
from .connection import DEFAULT_HOST, DEFAULT_PORT, ArmoryConnection, get_armory_connection
from .exporter import (
    EXPORT_FORMATS,
    EXPORT_PRESETS,
    build_export_desired_kwargs,
    ensure_extension,
    list_export_formats,
    list_export_presets,
    normalize_export_format,
    resolve_export_options,
    sanitize_export_filename,
)
from .frame import BlenderBridge, generate_frame_bpy_script
from .gif_inspector import extract_gif_keyframes, inspect_gif
from . import guides
from .mechanisms import (
    generate_geneva_drive_bpy,
    generate_scotch_yoke_bpy,
    generate_spur_gear_pair_bpy,
)
from . import safe_mode
from . import scripts
from .version import (
    build_target_profile,
    detect_version,
    discover_armory_sdk,
    discover_blender_installations,
)

__all__ = [
    "ARMORY_RENDER_PATHS",
    "ARMORY_TARGETS",
    "HAXE_TRAIT_TEMPLATES",
    "generate_haxe_trait",
    "get_armory_setup_guide",
    "normalize_armory_target",
    "resolve_exporter_spec",
    "BREAKABLE_PRESETS",
    "generate_breakable_armory_trait",
    "generate_breakable_bpy_script",
    "ArmoryBridge",
    "ArmoryConnection",
    "get_armory_connection",
    "DEFAULT_HOST",
    "DEFAULT_PORT",
    "EXPORT_FORMATS",
    "EXPORT_PRESETS",
    "build_export_desired_kwargs",
    "ensure_extension",
    "list_export_formats",
    "list_export_presets",
    "normalize_export_format",
    "resolve_export_options",
    "sanitize_export_filename",
    "BlenderBridge",
    "generate_frame_bpy_script",
    "inspect_gif",
    "extract_gif_keyframes",
    "generate_geneva_drive_bpy",
    "generate_scotch_yoke_bpy",
    "generate_spur_gear_pair_bpy",
    "build_target_profile",
    "detect_version",
    "discover_armory_sdk",
    "discover_blender_installations",
    "guides",
    "safe_mode",
    "scripts",
]
