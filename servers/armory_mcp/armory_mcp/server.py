"""
Armory MCP Standalone FastMCP Server (Port 9877).

Runs standalone over stdio or Streamable HTTP:
  - stdio:           python -m armory_mcp.server
  - streamable-http: python -m armory_mcp.server --transport streamable-http --port 8090

Default target socket: 127.0.0.1:9877 (co-exists with community blender-mcp on 9876 and upbge_mcp on 9879).
Zero external cloud APIs, zero telemetry.
"""

import argparse
import json
from typing import Any, Dict, List, Optional

from .bridge import ArmoryBridge


def create_server():
    from mcp.server.fastmcp import FastMCP

    ab = ArmoryBridge()
    mcp = FastMCP(
        "ArmoryMCP",
        instructions=(
            "Armory MCP standalone zero-API server for Blender (bpy), Armory3D (Kha/Haxe/Iron), "
            "and multi-format 3D exporting on port 9877. "
            "Call get_target_info first to see the exact Blender/Armory3D version, hardware tier, and API profile. "
            "Call get_guide('list') or load armory3d, armory_api, armory_multiplayer, and style_interstate76 before building a game."
        ),
    )

    # ------------------------------------------------------------------
    # 10 Local Blender (`bpy`) Core Tools
    # ------------------------------------------------------------------

    @mcp.tool()
    def get_target_info() -> str:
        """Detect connected Blender/Armory3D version, target family, hardware tier, and API profile."""
        return json.dumps(ab.get_target_info(), indent=2)

    @mcp.tool()
    def get_addon_status() -> str:
        """Check Armory MCP extension status, capabilities, and Armory3D readiness on port 9877."""
        return json.dumps(ab.get_addon_status(), indent=2)

    @mcp.tool()
    def get_scene_info(
        query: Optional[str] = None,
        root: Optional[str] = None,
        fields: Optional[List[str]] = None,
        limit: int = 20,
    ) -> str:
        """Inspect current Blender scene hierarchy, object transforms, sizes, materials, and settings."""
        return json.dumps(ab.get_scene_info(query=query, root=root, fields=fields, limit=limit), indent=2)

    @mcp.tool()
    def get_object_info(name: str) -> str:
        """Inspect detailed transforms, bounds, materials, modifiers, and mesh stats for a named Blender object."""
        return json.dumps(ab.get_object_info(name), indent=2)

    @mcp.tool()
    def list_scene_items(query: str = "", limit: int = 30) -> str:
        """List objects, materials, and collections matching a query."""
        return json.dumps(ab.list_scene_items(query=query, limit=limit), indent=2)

    @mcp.tool()
    def get_world_state_snapshot() -> str:
        """Capture a local world-space AABB and selection snapshot of the Blender scene."""
        return json.dumps(ab.get_world_state_snapshot(), indent=2)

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
            ab.look(mode=mode, target=target, views=views, shading=shading, max_size=max_size, filepath=filepath, frame=frame),
            indent=2,
        )

    @mcp.tool()
    def execute_blender_code(code: str) -> str:
        """Execute Python (bpy) code inside Blender on port 9877 (honors ARMORY_MCP_SAFE_MODE=1)."""
        return json.dumps(ab.send_bpy_script(code), indent=2)

    @mcp.tool()
    def describe_node_type(bl_idname: str, property_overrides: Optional[Dict[str, Any]] = None) -> str:
        """Introspect a Blender Shader/Geometry/Compositor node's exact sockets and properties on the live version."""
        return json.dumps(ab.describe_node_type(bl_idname, property_overrides), indent=2)

    @mcp.tool()
    def bpy_api_lookup(query: str) -> str:
        """Look up live bpy.types or bpy.ops RNA properties, enums, and signatures on the connected Blender version."""
        return json.dumps(ab.bpy_api_lookup(query), indent=2)

    # ------------------------------------------------------------------
    # Multi-Format Export Pipeline Tools
    # ------------------------------------------------------------------

    @mcp.tool()
    def list_export_options() -> str:
        """List all supported 3D export formats (glb, gltf, fbx, obj, stl, usd, usdz, abc, ply, blend) and engine presets."""
        return json.dumps(ab.list_export_options(), indent=2)

    @mcp.tool()
    def validate_export(
        format: str = "glb",
        object_names: Optional[List[str]] = None,
        selection_only: bool = False,
        preset: Optional[str] = None,
        apply_modifiers: bool = True,
    ) -> str:
        """Run a pre-export health check (unapplied scale, negative scale, missing textures, UVs, poly count, saved .blend)."""
        return json.dumps(
            ab.validate_export(
                format=format,
                object_names=object_names,
                selection_only=selection_only,
                preset=preset,
                apply_modifiers=apply_modifiers,
            ),
            indent=2,
        )

    @mcp.tool()
    def export_scene(
        filepath: str,
        format: Optional[str] = None,
        object_names: Optional[List[str]] = None,
        selection_only: bool = False,
        apply_modifiers: Optional[bool] = None,
        preset: Optional[str] = None,
        draco: Optional[bool] = None,
        triangulate: Optional[bool] = None,
        pack_textures: Optional[bool] = None,
        apply_transforms: bool = False,
        center_origin: bool = False,
    ) -> str:
        """Export scene, selection, or named objects to GLB/glTF, FBX, OBJ, STL, USD/USDZ, ABC, PLY, or packed .blend with engine presets."""
        return json.dumps(
            ab.export_scene(
                filepath=filepath,
                format=format,
                object_names=object_names,
                selection_only=selection_only,
                apply_modifiers=apply_modifiers,
                preset=preset,
                draco=draco,
                triangulate=triangulate,
                pack_textures=pack_textures,
                apply_transforms=apply_transforms,
                center_origin=center_origin,
            ),
            indent=2,
        )

    @mcp.tool()
    def export_batch(
        output_dir: str,
        format: Optional[str] = None,
        object_names: Optional[List[str]] = None,
        by_collection: bool = False,
        preset: Optional[str] = None,
        apply_modifiers: Optional[bool] = None,
        draco: Optional[bool] = None,
        triangulate: Optional[bool] = None,
        center_origin: bool = True,
    ) -> str:
        """Batch export each object or collection to individual files in output_dir plus an export_manifest.json."""
        return json.dumps(
            ab.export_batch(
                output_dir=output_dir,
                format=format,
                object_names=object_names,
                by_collection=by_collection,
                preset=preset,
                apply_modifiers=apply_modifiers,
                draco=draco,
                triangulate=triangulate,
                center_origin=center_origin,
            ),
            indent=2,
        )

    # ------------------------------------------------------------------
    # Armory3D Game Engine Pipeline Tools
    # ------------------------------------------------------------------

    @mcp.tool()
    def armory_status() -> str:
        """Inspect Armory3D add-on status, SDK path, configured exporters, Haxe traits, and publish readiness."""
        return json.dumps(ab.armory_status(), indent=2)

    @mcp.tool()
    def armory_configure_exporter(
        target: str = "html5",
        name: Optional[str] = None,
        gapi: Optional[str] = None,
        render_path: Optional[str] = None,
        scene_name: Optional[str] = None,
    ) -> str:
        """Configure or add an Armory3D exporter target (html5, krom, windows-hl, linux-hl, macos-hl, android-hl)."""
        return json.dumps(
            ab.armory_configure_exporter(
                name=name,
                target=target,
                gapi=gapi,
                render_path=render_path,
                scene_name=scene_name,
            ),
            indent=2,
        )

    @mcp.tool()
    def armory_play(exporter_name: Optional[str] = None) -> str:
        """Launch Armory3D local preview playback (Krom) via bpy.ops.arm.play."""
        return json.dumps(ab.armory_play(exporter_name=exporter_name), indent=2)

    @mcp.tool()
    def armory_build(exporter_name: Optional[str] = None) -> str:
        """Compile the Armory3D project (Kha/Haxe) without launching playback."""
        return json.dumps(ab.armory_build(exporter_name=exporter_name), indent=2)

    @mcp.tool()
    def armory_publish(exporter_name: Optional[str] = None) -> str:
        """Publish the Armory3D project for the active or named exporter (e.g. HTML5/WebGL bundle or native desktop)."""
        return json.dumps(ab.armory_publish(exporter_name=exporter_name), indent=2)

    @mcp.tool()
    def armory_clean() -> str:
        """Clean cached Armory3D build outputs."""
        return json.dumps(ab.armory_clean(), indent=2)

    @mcp.tool()
    def armory_create_trait(
        trait_name: str,
        template: str = "basic",
        package: str = "arm",
        target_object: Optional[str] = None,
        attach_to_scene: bool = False,
        project_dir: Optional[str] = None,
        options: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Scaffold a Haxe iron.Trait (.hx) for Armory3D (basic, rotator, orbit_camera, first_person, breakable_shatter, trigger_zone) and attach it."""
        return json.dumps(
            ab.armory_create_trait(
                trait_name=trait_name,
                template=template,
                package=package,
                target_object=target_object,
                attach_to_scene=attach_to_scene,
                project_dir=project_dir,
                options=options,
            ),
            indent=2,
        )

    @mcp.tool()
    def armory_setup_guide(os_type: str = "windows") -> str:
        """Return Armory3D SDK installation and Armory MCP integration steps."""
        return json.dumps(ab.get_setup_instructions(os_type=os_type), indent=2)

    # ------------------------------------------------------------------
    # Guides & Procedural Generators
    # ------------------------------------------------------------------

    @mcp.tool()
    def get_guide(topic: str = "list") -> str:
        """Load an offline Blender/Armory3D craft guide (armory3d, armory_api, armory_multiplayer, style_interstate76, exporting, bpy, materials, rigging, animation, retopology, level-design, scene, or 'list')."""
        return ab.get_guide(topic)

    @mcp.tool()
    def create_breakable(
        object_type: str = "crate",
        name: Optional[str] = None,
        shard_count: int = 8,
        total_mass: float = 12.0,
        shatter_impulse: float = 6.0,
        armory_trait: bool = True,
    ) -> str:
        """Generate a game-ready breakable object (crate, glass_pane, pot, pillar) with watertight shards and Armory3D shatter trait."""
        return json.dumps(
            ab.create_breakable(
                object_type=object_type,
                name=name,
                shard_count=shard_count,
                total_mass=total_mass,
                shatter_impulse=shatter_impulse,
                armory_trait=armory_trait,
            ),
            indent=2,
        )

    @mcp.tool()
    def create_picture_frame(width: float = 8.0, height: float = 10.0) -> str:
        """Example procedural mesh generator: builds a 3D extruded picture frame in Blender."""
        return json.dumps(ab.create_picture_frame(outer_width=width, outer_height=height), indent=2)

    @mcp.tool()
    def create_mechanism(mechanism_type: str = "geneva_drive") -> str:
        """Generate a procedural 3D mechanism (geneva_drive, scotch_yoke, spur_gear_pair)."""
        return json.dumps(ab.create_mechanism(mechanism_type), indent=2)

    return mcp


def main() -> None:
    parser = argparse.ArgumentParser(description="Armory MCP standalone zero-API server (port 9877)")
    parser.add_argument("--transport", choices=["stdio", "streamable-http"], default="stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8090)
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
