# UPBGE MCP — Native `bpy` + 60 FPS `bge` Bridge

**Loopback port `9879`. Zero cloud APIs. Zero telemetry.**

UPBGE MCP connects directly to your running UPBGE instance on **`127.0.0.1:9879`**, sharing one command queue between UPBGE Editor mode (`bpy`) and UPBGE Play mode (`bge` at 60 FPS via `UPBGEGameHook`). It runs side-by-side with community `blender-mcp` (`9876`) and `armory_mcp` (`9877`).

## Key Features
- **10 Local `bpy` Tools**: `execute_blender_code` (with AST safe mode), `get_scene_info`, `get_object_info`, `list_scene_items`, `get_world_state_snapshot`, `look`, `describe_node_type`, `bpy_api_lookup`, `get_target_info`, and `get_addon_status`.
- **Native 60 FPS `bge` Game-Loop Bridge**: `upbge_status`, `upbge_render_stats`, `upbge_scene_state`, `upbge_object_physics`, `upbge_set_property`, `upbge_raycast`, `execute_bge_code`, `upbge_action`, `shatter_object`, `upbge_save_state`, and `upbge_load_state`.
- **UPBGE Breakables**: Generates intact proxy + watertight BSP-fractured rigid-body shards configured with `obj.game` convex-hull physics for live `shatter_object`.

## Packages
- **UPBGE 0.36 (Blender 3.6 LTS)**: `upbge_mcp/dist/upbge_mcp_legacy-1.3.0.zip`
- **UPBGE 0.4x / 0.5x (Blender 4.2+)**: `upbge_mcp/dist/upbge_mcp-1.3.0.zip`

## License
SPDX: `GPL-3.0-or-later`
