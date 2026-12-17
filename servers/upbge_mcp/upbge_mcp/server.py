"""
UPBGE MCP Standalone FastMCP Server (Port 9879).

Runs standalone over stdio or Streamable HTTP:
  - stdio:           python -m upbge_mcp.server
  - streamable-http: python -m upbge_mcp.server --transport streamable-http --port 8091

Default target socket: 127.0.0.1:9879 (co-exists with community blender-mcp on 9876 and armory_mcp on 9877).
Covers native bpy (10 local tools) + native 60 FPS bge game-loop tools.
"""

import argparse
import json
from typing import Any, Dict, List, Optional

from .bridge import UPBGEBridge


def create_server():
    from mcp.server.fastmcp import FastMCP

    ub = UPBGEBridge()
    mcp = FastMCP(
        "UPBGEMCP",
        instructions=(
            "UPBGE MCP standalone zero-API server for native UPBGE bpy and 60 FPS bge game-loop control on port 9879. "
            "Call get_target_info first to see the UPBGE/Blender version and runtime_mode (upbge_bpy vs upbge_bge). "
            "Call get_guide('list') or load bge_quickstart, bge_api, bge_multiplayer, and style_interstate76 before building a game."
        ),
    )

    # ------------------------------------------------------------------
    # 10 Local Blender (`bpy`) Core Tools
    # ------------------------------------------------------------------

    @mcp.tool()
    def get_target_info() -> str:
        """Detect connected UPBGE/Blender version, runtime_mode (upbge_bpy vs upbge_bge), hardware tier, and API profile."""
        return json.dumps(ub.get_target_info(), indent=2)

    @mcp.tool()
    def get_addon_status() -> str:
        """Check UPBGE MCP add-on status, capabilities, and active port (9879)."""
        return json.dumps(ub.get_addon_status(), indent=2)

    @mcp.tool()
    def get_scene_info(
        query: Optional[str] = None,
        root: Optional[str] = None,
        fields: Optional[List[str]] = None,
        limit: int = 20,
    ) -> str:
        """Inspect current UPBGE Blender scene hierarchy, object transforms, sizes, materials, and settings."""
        return json.dumps(ub.get_scene_info(query=query, root=root, fields=fields, limit=limit), indent=2)

    @mcp.tool()
    def get_object_info(name: str) -> str:
        """Inspect detailed transforms, bounds, materials, modifiers, and mesh stats for a named Blender object."""
        return json.dumps(ub.get_object_info(name), indent=2)

    @mcp.tool()
    def list_scene_items(query: str = "", limit: int = 30) -> str:
        """List objects, materials, and collections matching a query in the UPBGE scene."""
        return json.dumps(ub.list_scene_items(query=query, limit=limit), indent=2)

    @mcp.tool()
    def get_world_state_snapshot() -> str:
        """Capture a local world-space AABB and selection snapshot of the UPBGE Blender scene."""
        return json.dumps(ub.get_world_state_snapshot(), indent=2)

    @mcp.tool()
    def look(
        mode: str = "viewport",
        target: Optional[List[str]] = None,
        views: Optional[List[Any]] = None,
        shading: Optional[str] = None,
        max_size: int = 768,
        filepath: Optional[str] = None,
        frame: Optional[int] = None,
    ) -> str:
        """Capture viewport, camera, multi-angle contact sheet, wireframe, xray, or quick render PNG."""
        return json.dumps(
            ub.look(mode=mode, target=target, views=views, shading=shading, max_size=max_size, filepath=filepath, frame=frame),
            indent=2,
        )

    @mcp.tool()
    def execute_blender_code(code: str) -> str:
        """Execute Python (bpy) code inside UPBGE Editor mode on port 9879 (honors UPBGE_MCP_SAFE_MODE=1)."""
        return json.dumps(ub.send_bpy_script(code), indent=2)

    @mcp.tool()
    def describe_node_type(bl_idname: str, property_overrides: Optional[Dict[str, Any]] = None) -> str:
        """Introspect a Blender Shader/Geometry/Compositor node's exact sockets and properties on the live UPBGE version."""
        return json.dumps(ub.describe_node_type(bl_idname, property_overrides), indent=2)

    @mcp.tool()
    def bpy_api_lookup(query: str) -> str:
        """Look up live bpy.types or bpy.ops RNA properties, enums, and signatures on the connected UPBGE version."""
        return json.dumps(ub.bpy_api_lookup(query), indent=2)

    # ------------------------------------------------------------------
    # Native UPBGE 60 FPS `bge` Game-Loop Tools
    # ------------------------------------------------------------------

    @mcp.tool()
    def upbge_status() -> str:
        """Inspect connected UPBGE 60 FPS runtime version, active KX_Scene, and object count."""
        return json.dumps(ub.upbge_status(), indent=2)

    @mcp.tool()
    def upbge_render_stats() -> str:
        """Return live UPBGE viewport width, height, and average FPS."""
        return json.dumps(ub.upbge_render_stats(), indent=2)

    @mcp.tool()
    def upbge_scene_state(max_objects: int = 100) -> str:
        """Inspect live UPBGE KX_Scene objects, world positions, velocities, masses, and game properties."""
        return json.dumps(ub.upbge_scene_state(max_objects=max_objects), indent=2)

    @mcp.tool()
    def upbge_object_physics(object_name: str) -> str:
        """Inspect live physics state of a UPBGE KX_GameObject."""
        return json.dumps(ub.upbge_object_physics(object_name), indent=2)

    @mcp.tool()
    def upbge_set_property(object_name: str, key: str, value: Any) -> str:
        """Set a game property on a live UPBGE KX_GameObject."""
        return json.dumps(ub.upbge_set_property(object_name, key, value), indent=2)

    @mcp.tool()
    def upbge_raycast(origin: List[float], target: List[float], distance: float = 0.0, property_name: str = "") -> str:
        """Cast a physics ray in the live UPBGE scene."""
        return json.dumps(ub.upbge_raycast(origin, target, distance=distance, property_name=property_name), indent=2)

    @mcp.tool()
    def execute_bge_code(code: str) -> str:
        """Execute Python code inside UPBGE's 60 FPS game loop (bge, scene, component in scope)."""
        return json.dumps(ub.upbge_exec(code), indent=2)

    @mcp.tool()
    def upbge_action(action: str, params: Optional[Dict[str, Any]] = None) -> str:
        """Enqueue a UPBGE 60 FPS game-loop action (spawn_actor, apply_impulse, set_camera, shatter_object, save_state, load_state)."""
        return json.dumps(ub.enqueue_upbge_action(action, params or {}), indent=2)

    @mcp.tool()
    def shatter_object(
        object_name: str,
        impulse: float = 6.0,
        impact_point: Optional[List[float]] = None,
        shard_life: int = 300,
    ) -> str:
        """Shatter a breakable object in UPBGE's 60 FPS game loop, swapping intact mesh for shards with radial impulse."""
        return json.dumps(
            ub.shatter_object(object_name=object_name, impulse=impulse, impact_point=impact_point, shard_life=shard_life),
            indent=2,
        )

    @mcp.tool()
    def upbge_save_state() -> str:
        """Persist UPBGE bge.logic.globalDict via saveGlobalDict()."""
        return json.dumps(ub.upbge_save_state(), indent=2)

    @mcp.tool()
    def upbge_load_state() -> str:
        """Restore UPBGE bge.logic.globalDict via loadGlobalDict()."""
        return json.dumps(ub.upbge_load_state(), indent=2)

    # ------------------------------------------------------------------
    # UPBGE Helpers & Guides
    # ------------------------------------------------------------------

    @mcp.tool()
    def create_breakable(
        object_type: str = "crate",
        name: Optional[str] = None,
        shard_count: int = 8,
        total_mass: float = 12.0,
        shatter_impulse: float = 6.0,
    ) -> str:
        """Generate a UPBGE-ready breakable object (crate, glass_pane, pot, pillar) with watertight rigid-body shards."""
        return json.dumps(
            ub.create_breakable(
                object_type=object_type,
                name=name,
                shard_count=shard_count,
                total_mass=total_mass,
                shatter_impulse=shatter_impulse,
            ),
            indent=2,
        )

    @mcp.tool()
    def get_guide(topic: str = "list") -> str:
        """Load an offline UPBGE/bpy craft guide (bge_quickstart, bge_api, bge_multiplayer, style_interstate76, bpy, materials, rigging, scene, or 'list')."""
        return ub.get_guide(topic)

    @mcp.tool()
    def upbge_setup_guide(os_type: str = "windows") -> str:
        """Return UPBGE MCP installation and port 9879 bridge setup instructions."""
        return json.dumps(ub.get_setup_instructions(os_type=os_type), indent=2)

    return mcp


def main() -> None:
    parser = argparse.ArgumentParser(description="UPBGE MCP standalone zero-API server (port 9879)")
    parser.add_argument("--transport", choices=["stdio", "streamable-http"], default="stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8091)
    args = parser.parse_args()

    mcp = create_server()
    if args.transport == "streamable-http":
        mcp.settings.host = args.host
        mcp.settings.port = args.port
        mcp.run(transport="streamable-http")
    else:
        mcp.run()


if __name__ == "__main__":
    main()
