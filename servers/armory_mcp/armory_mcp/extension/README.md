# Armory MCP — Armory3D Pipeline, Local `bpy` & Multi-Format Export Extension

**Loopback port `9877`. Zero cloud APIs. Zero telemetry.**

Armory MCP provides a dedicated Blender extension and MCP server for **Armory3D (Kha/Haxe/Iron)**, **10 local `bpy` inspection/execution tools**, and a **multi-format 3D asset & batch export pipeline**. It runs side-by-side with community `blender-mcp` (`9876`) and `upbge_mcp` (`9879`).

## Key Features
- **Armory3D Game Engine Pipeline**: Live Armory3D SDK detection, `arm_exporterlist` configuration (`html5`, `krom`, `windows-hl`, `linux-hl`, `macos-hl`, `android-hl`), `play` / `build` / `publish` / `clean`, and Haxe `iron.Trait` scaffolding into `Sources/`.
- **Multi-Format Export & Pre-Flight Validation**: 11 formats (`GLB`, `glTF`, `FBX`, `OBJ`, `STL`, `USD`, `USDZ`, `ABC`, `PLY`, packed `.blend`) with engine presets and batch export manifests.
- **10 Local `bpy` Tools**: `execute_blender_code` (with AST safe mode), `get_scene_info`, `get_object_info`, `list_scene_items`, `get_world_state_snapshot`, `look`, `describe_node_type`, `bpy_api_lookup`, `get_target_info`, and `get_addon_status`.
- **Breakables & Procedural Generators**: Watertight BSP-fractured breakables with `BreakableShatter.hx`, picture frames, and mechanical linkages.

## Packages
- **Blender 4.2 – 5.2+ LTS**: `armory_mcp/dist/armory_mcp-1.3.0.zip`
- **Blender 2.80 – 3.6 LTS**: `armory_mcp/dist/armory_mcp_legacy-1.3.0.zip`

## License
SPDX: `GPL-3.0-or-later`
