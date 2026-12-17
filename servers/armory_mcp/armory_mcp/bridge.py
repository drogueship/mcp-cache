"""
Armory MCP Bridge: Standalone Zero-API Blender (`bpy`) + Armory3D + Multi-Format Exporter Controller.

Defaults to 127.0.0.1:9877 so it runs side-by-side with community blender-mcp (9876)
and upbge_mcp (9879) without port or namespace conflicts.
"""

import base64
import os
import tempfile
from typing import Any, Dict, List, Optional

from .armory import (
    ARMORY_TARGETS,
    HAXE_TRAIT_TEMPLATES,
    generate_haxe_trait,
    get_armory_setup_guide,
    resolve_exporter_spec,
)
from .breakables import BREAKABLE_PRESETS, generate_breakable_armory_trait, generate_breakable_bpy_script
from .connection import DEFAULT_HOST, DEFAULT_PORT, ArmoryConnection
from .exporter import (
    EXPORT_FORMATS,
    EXPORT_PRESETS,
    ensure_extension,
    list_export_formats,
    list_export_presets,
    normalize_export_format,
    resolve_export_options,
)
from .frame import generate_frame_bpy_script
from . import guides as arm_guides
from . import safe_mode
from . import scripts as arm_scripts
from .version import detect_version, discover_armory_sdk


class ArmoryBridge:
    """Standalone Blender + Armory3D + Multi-Format Exporter controller (port 9877)."""

    def __init__(
        self,
        blender_host: Optional[str] = None,
        blender_port: Optional[int] = None,
    ):
        self.blender_host = blender_host or os.getenv("ARMORY_MCP_HOST") or os.getenv("WILL_BLEND_HOST", DEFAULT_HOST)
        self.blender_port = int(
            blender_port
            if blender_port is not None
            else (os.getenv("ARMORY_MCP_PORT") or os.getenv("WILL_BLEND_PORT", str(DEFAULT_PORT)))
        )

    def _send(self, port: int, cmd_type: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        conn = ArmoryConnection(host=self.blender_host, port=port)
        try:
            result = conn.send_command(cmd_type, params or {})
            return {"success": True, "connected": True, "port": port, "response": result}
        except ConnectionError as exc:
            return {
                "success": True,
                "connected": False,
                "port": port,
                "note": (
                    f"Armory MCP socket not running on {self.blender_host}:{port} (offline / dry-run). "
                    f"Install & enable armory_mcp/dist/armory_mcp-1.3.0.zip (port {port}). Detail: {exc}"
                ),
            }
        except Exception as exc:
            return {"success": False, "connected": True, "port": port, "error": str(exc)}
        finally:
            conn.disconnect()

    def send_blender_command(self, cmd_type: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        return self._send(self.blender_port, cmd_type, params)

    # ------------------------------------------------------------------
    # 1. Target Version Awareness & Add-on Status
    # ------------------------------------------------------------------

    @staticmethod
    def detect_runtime_version() -> Dict[str, Any]:
        return detect_version()

    def get_target_info(self) -> Dict[str, Any]:
        """Query live connected Blender/Armory3D target profile, falling back to local binary probe."""
        res = self.send_blender_command("get_target_info")
        if res.get("connected") and res.get("success"):
            return {"connected": True, "source": "live_socket", "target": res["response"]}
        local_profile = detect_version()
        return {
            "connected": False,
            "source": "local_probe",
            "default_port": self.blender_port,
            "target": local_profile,
        }

    def get_addon_status(self) -> Dict[str, Any]:
        """Inspect connected Armory MCP extension version, capabilities, and target profile."""
        res = self.send_blender_command("get_addon_info")
        if res.get("connected") and res.get("success"):
            return res
        return {
            "success": True,
            "connected": False,
            "port": self.blender_port,
            "note": res.get("note"),
            "local_target_probe": detect_version(),
        }

    # ------------------------------------------------------------------
    # 2. Local Blender (`bpy`) Core Tools (10 tools on port 9877)
    # ------------------------------------------------------------------

    def get_scene_info(
        self,
        query: Optional[str] = None,
        root: Optional[str] = None,
        fields: Optional[List[str]] = None,
        limit: int = 20,
        compact: bool = True,
    ) -> Dict[str, Any]:
        if compact:
            chosen_fields = fields if fields is not None else list(arm_scripts.SCENE_DEFAULT_FIELDS)
            code = arm_scripts.build(
                arm_scripts.SCENE_SUMMARY,
                {"query": query, "root": root, "fields": chosen_fields, "limit": limit},
            )
            exec_res = self.send_blender_command("execute_code", {"code": code})
            if not exec_res.get("connected"):
                return exec_res
            if exec_res.get("success"):
                raw_out = (exec_res.get("response") or {}).get("result", "")
                try:
                    return {
                        "success": True,
                        "connected": True,
                        "port": self.blender_port,
                        "response": arm_scripts.parse_result(raw_out),
                    }
                except Exception:
                    pass
        return self.send_blender_command("get_scene_info")

    def get_object_info(self, name: str) -> Dict[str, Any]:
        return self.send_blender_command("get_object_info", {"name": name})

    def list_scene_items(self, query: str = "", limit: int = 30) -> Dict[str, Any]:
        return self.send_blender_command("list_scene_items", {"query": query, "limit": limit})

    def get_world_state_snapshot(self) -> Dict[str, Any]:
        return self.send_blender_command("get_world_state_snapshot")

    def get_viewport_screenshot(
        self,
        max_size: int = 800,
        filepath: Optional[str] = None,
        format: str = "png",
        include_base64: bool = False,
    ) -> Dict[str, Any]:
        created_tmp = False
        out_path = filepath
        if not out_path:
            fd, out_path = tempfile.mkstemp(suffix=f".{format.lower()}", prefix="armorymcp_view_")
            os.close(fd)
            created_tmp = True
        res = self.send_blender_command(
            "get_viewport_screenshot",
            {"max_size": int(max_size), "filepath": out_path, "format": format},
        )
        if res.get("connected") and res.get("success") and include_base64 and os.path.isfile(out_path):
            with open(out_path, "rb") as fh:
                res["response"]["data_base64"] = base64.b64encode(fh.read()).decode("ascii")
            if created_tmp:
                try:
                    os.remove(out_path)
                except OSError:
                    pass
        return res

    def look(
        self,
        mode: str = "viewport",
        target: Optional[List[str]] = None,
        views: Optional[List[Any]] = None,
        shading: Optional[str] = None,
        max_size: int = 768,
        filepath: Optional[str] = None,
        frame: Optional[int] = None,
        frames: Optional[List[int]] = None,
        frame_count: Optional[int] = None,
        view: Optional[Any] = None,
        image: Optional[str] = None,
        distance: Optional[float] = None,
    ) -> Dict[str, Any]:
        out_path = filepath
        if not out_path:
            fd, out_path = tempfile.mkstemp(suffix=".png", prefix="armorymcp_look_")
            os.close(fd)
        args = {
            "mode": mode,
            "target": target or [],
            "views": views,
            "shading": shading,
            "max_size": max_size,
            "filepath": out_path,
            "frame": frame,
            "frames": frames,
            "frame_count": frame_count,
            "view": view,
            "image": image,
            "distance": distance,
        }
        code = arm_scripts.build(arm_scripts.LOOK, args)
        exec_res = self.send_blender_command("execute_code", {"code": code})
        if not exec_res.get("connected") or not exec_res.get("success"):
            return exec_res
        raw_out = (exec_res.get("response") or {}).get("result", "")
        parsed = arm_scripts.parse_result(raw_out)
        parsed["filepath"] = out_path
        return {"success": "error" not in parsed, "connected": True, "port": self.blender_port, "response": parsed}

    def pick_viewport_object(
        self,
        view_matrix: list,
        window_matrix: list,
        width: int,
        height: int,
        x: float,
        y: float,
        file: Optional[str] = None,
        scene: Optional[str] = None,
    ) -> Dict[str, Any]:
        return self.send_blender_command(
            "pick_viewport_object",
            {
                "view_matrix": view_matrix,
                "window_matrix": window_matrix,
                "width": width,
                "height": height,
                "x": x,
                "y": y,
                "file": file,
                "scene": scene,
            },
        )

    def send_bpy_script(self, script_code: str, enforce_safe_mode: Optional[bool] = None) -> Dict[str, Any]:
        """Execute Python (`bpy`) code in Blender via Armory MCP port 9877 (with optional AST safe mode)."""
        use_safe = safe_mode.safe_mode_enabled() if enforce_safe_mode is None else bool(enforce_safe_mode)
        if use_safe:
            ok, reason = safe_mode.is_safe(script_code)
            if not ok:
                return {
                    "success": False,
                    "connected": False,
                    "blocked_by_safe_mode": True,
                    "error": f"Blocked by Armory MCP safe mode: {reason}",
                }
        return self.send_blender_command("execute_code", {"code": script_code})

    def describe_node_type(self, bl_idname: str, property_overrides: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        return self.send_blender_command(
            "describe_node_type",
            {"bl_idname": bl_idname, "property_overrides": property_overrides or {}},
        )

    def bpy_api_lookup(self, query: str) -> Dict[str, Any]:
        return self.send_blender_command("bpy_api_lookup", {"query": query})

    # ------------------------------------------------------------------
    # 3. Multi-Format Export Pipeline
    # ------------------------------------------------------------------

    def export_scene(
        self,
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
        extra_options: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        opts = resolve_export_options(
            format=format,
            filepath=filepath,
            preset=preset,
            apply_modifiers=apply_modifiers,
            draco=draco,
            triangulate=triangulate,
            pack_textures=pack_textures,
            extra_options=extra_options,
        )
        final_path = ensure_extension(filepath, opts["format"]) if filepath else filepath
        return self.send_blender_command(
            "export_scene",
            {
                "filepath": final_path,
                "format": opts["format"],
                "object_names": object_names or [],
                "selection_only": selection_only,
                "apply_modifiers": opts["apply_modifiers"],
                "preset": opts["preset"],
                "draco": opts["draco"],
                "triangulate": opts["triangulate"],
                "pack_textures": opts["pack_textures"],
                "apply_transforms": bool(apply_transforms),
                "center_origin": bool(center_origin),
                "extra_options": opts["extra_kwargs"],
            },
        )

    def validate_export(
        self,
        format: Optional[str] = "glb",
        object_names: Optional[List[str]] = None,
        selection_only: bool = False,
        preset: Optional[str] = None,
        apply_modifiers: bool = True,
    ) -> Dict[str, Any]:
        fmt = normalize_export_format(format, preset=preset)
        return self.send_blender_command(
            "validate_export",
            {
                "format": fmt,
                "object_names": object_names or [],
                "selection_only": selection_only,
                "preset": preset,
                "apply_modifiers": bool(apply_modifiers),
            },
        )

    def export_batch(
        self,
        output_dir: str,
        format: Optional[str] = None,
        object_names: Optional[List[str]] = None,
        by_collection: bool = False,
        apply_modifiers: Optional[bool] = None,
        preset: Optional[str] = None,
        draco: Optional[bool] = None,
        triangulate: Optional[bool] = None,
        center_origin: bool = True,
        extra_options: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        opts = resolve_export_options(
            format=format,
            preset=preset,
            apply_modifiers=apply_modifiers,
            draco=draco,
            triangulate=triangulate,
            extra_options=extra_options,
        )
        return self.send_blender_command(
            "export_batch",
            {
                "output_dir": output_dir,
                "format": opts["format"],
                "object_names": object_names or [],
                "by_collection": bool(by_collection),
                "apply_modifiers": opts["apply_modifiers"],
                "preset": opts["preset"],
                "draco": opts["draco"],
                "triangulate": opts["triangulate"],
                "center_origin": bool(center_origin),
                "extra_options": opts["extra_kwargs"],
            },
        )

    @staticmethod
    def list_export_options() -> Dict[str, Any]:
        return {
            "formats": list_export_formats(),
            "presets": list_export_presets(),
        }

    # ------------------------------------------------------------------
    # 4. Armory3D Game Engine Pipeline (Kha / Haxe / Iron)
    # ------------------------------------------------------------------

    def armory_status(self) -> Dict[str, Any]:
        res = self.send_blender_command("armory_status")
        if res.get("connected") and res.get("success"):
            return res
        return {
            "success": True,
            "connected": False,
            "port": self.blender_port,
            "local_armory_sdk": discover_armory_sdk(),
            "local_target_probe": detect_version(),
            "supported_targets": sorted(ARMORY_TARGETS.keys()),
            "note": res.get("note"),
        }

    def armory_configure_exporter(
        self,
        name: Optional[str] = None,
        target: str = "html5",
        gapi: Optional[str] = None,
        render_path: Optional[str] = None,
        scene_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        spec = resolve_exporter_spec(
            name=name,
            target=target,
            gapi=gapi,
            render_path=render_path,
            scene_name=scene_name,
        )
        res = self.send_blender_command(
            "armory_configure_exporter",
            {
                "name": spec["name"],
                "target": spec["kha_target"],
                "gapi": spec["gapi"],
                "render_path": spec["render_path"],
                "scene_name": spec["scene_name"],
            },
        )
        return {
            "resource": "armory_mcp",
            "engine": "Armory3D",
            "action": "armory_configure_exporter",
            "exporter_spec": spec,
            "socket_dispatch": res,
        }

    def armory_action(self, action: str = "publish", exporter_name: Optional[str] = None) -> Dict[str, Any]:
        res = self.send_blender_command(
            "armory_action",
            {"action": action, "exporter_name": exporter_name},
        )
        return {
            "resource": "armory_mcp",
            "engine": "Armory3D",
            "action": action,
            "exporter_name": exporter_name,
            "socket_dispatch": res,
        }

    def armory_play(self, exporter_name: Optional[str] = None) -> Dict[str, Any]:
        return self.armory_action("play", exporter_name=exporter_name)

    def armory_build(self, exporter_name: Optional[str] = None) -> Dict[str, Any]:
        return self.armory_action("build", exporter_name=exporter_name)

    def armory_publish(self, exporter_name: Optional[str] = None) -> Dict[str, Any]:
        return self.armory_action("publish", exporter_name=exporter_name)

    def armory_clean(self) -> Dict[str, Any]:
        return self.armory_action("clean")

    def armory_create_trait(
        self,
        trait_name: str,
        template: str = "basic",
        package: str = "arm",
        target_object: Optional[str] = None,
        attach_to_scene: bool = False,
        project_dir: Optional[str] = None,
        options: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        trait = generate_haxe_trait(
            trait_name=trait_name,
            template=template,
            package=package,
            options=options,
        )
        res = self.send_blender_command(
            "armory_create_trait",
            {
                "class_name": trait["class_name"],
                "package": trait["package"],
                "source_code": trait["source_code"],
                "target_object": target_object,
                "attach_to_scene": bool(attach_to_scene),
                "project_dir": project_dir,
            },
        )
        return {
            "resource": "armory_mcp",
            "engine": "Armory3D",
            "action": "armory_create_trait",
            "trait": {
                "package": trait["package"],
                "class_name": trait["class_name"],
                "full_class": trait["full_class"],
                "template": trait["template"],
                "relative_path": trait["relative_path"],
            },
            "source_code": trait["source_code"],
            "socket_dispatch": res,
        }

    @staticmethod
    def get_armory_setup_guide(os_type: str = "windows") -> Dict[str, Any]:
        return get_armory_setup_guide(os_type=os_type)

    @staticmethod
    def list_guides() -> Dict[str, Any]:
        return {"topics": arm_guides.list_topics(), "index": arm_guides.index()}

    @staticmethod
    def get_guide(topic: str) -> str:
        return arm_guides.get(topic)

    # ------------------------------------------------------------------
    # 5. Procedural Generators & Breakables
    # ------------------------------------------------------------------

    def create_breakable(
        self,
        object_type: str = "crate",
        name: Optional[str] = None,
        size: Optional[List[float]] = None,
        shard_count: int = 8,
        total_mass: float = 12.0,
        hp: float = 25.0,
        shatter_impulse: float = 6.0,
        location: Optional[List[float]] = None,
        seed: int = 42,
        armory_trait: bool = True,
    ) -> Dict[str, Any]:
        kind = (object_type or "crate").strip().lower()
        obj_name = name or f"Breakable_{kind.title()}"
        dims = tuple(size) if size and len(size) == 3 else (1.0, 1.0, 1.0)
        trait_spec = generate_breakable_armory_trait(name=obj_name, shatter_impulse=shatter_impulse)
        script = generate_breakable_bpy_script(
            object_type=kind,
            name=obj_name,
            size=dims,
            shard_count=shard_count,
            total_mass=total_mass,
            hp=hp,
            shatter_impulse=shatter_impulse,
            location=location,
            seed=seed,
            armory_trait=armory_trait,
        )
        dispatch_result = self.send_bpy_script(script, enforce_safe_mode=False)
        return {
            "resource": "armory_mcp",
            "action": "create_breakable",
            "object_type": kind,
            "intact_name": f"{obj_name}_Intact",
            "shard_prefix": f"{obj_name}_Shard_",
            "shard_count": int(shard_count),
            "armory_trait_class": trait_spec["full_class"] if armory_trait else None,
            "armory_trait_path": trait_spec["relative_path"] if armory_trait else None,
            "socket_dispatch": dispatch_result,
            "generated_script_preview": script.strip()[:300] + "\n...",
        }

    def create_picture_frame(
        self,
        outer_width: float = 8.0,
        outer_height: float = 10.0,
        border_thickness: float = 1.0,
        frame_depth: float = 0.5,
        rabbet_depth: float = 0.2,
        frame_name: str = "Armory_Picture_Frame",
    ) -> Dict[str, Any]:
        script = generate_frame_bpy_script(
            outer_width=outer_width,
            outer_height=outer_height,
            border_thickness=border_thickness,
            frame_depth=frame_depth,
            rabbet_depth=rabbet_depth,
            frame_name=frame_name,
        )
        dispatch_result = self.send_bpy_script(script, enforce_safe_mode=False)
        return {
            "resource": "armory_mcp",
            "action": "create_picture_frame",
            "frame_name": frame_name,
            "dimensions": f"{outer_width}x{outer_height} (depth: {frame_depth})",
            "socket_dispatch": dispatch_result,
            "generated_script_preview": script.strip()[:300] + "\n...",
        }

    def create_mechanism(self, mechanism_type: str = "geneva_drive", **kwargs) -> Dict[str, Any]:
        from .mechanisms import (
            generate_geneva_drive_bpy,
            generate_scotch_yoke_bpy,
            generate_spur_gear_pair_bpy,
        )

        generators = {
            "geneva_drive": generate_geneva_drive_bpy,
            "scotch_yoke": generate_scotch_yoke_bpy,
            "spur_gear_pair": generate_spur_gear_pair_bpy,
        }
        gen = generators.get(mechanism_type)
        if not gen:
            return {"success": False, "error": f"Unknown mechanism_type: {mechanism_type}"}

        script = gen(**kwargs)
        dispatch_result = self.send_bpy_script(script, enforce_safe_mode=False)
        return {
            "resource": "armory_mcp",
            "action": "create_mechanism",
            "mechanism_type": mechanism_type,
            "socket_dispatch": dispatch_result,
            "generated_script_preview": script.strip()[:300] + "\n...",
        }

    # ------------------------------------------------------------------
    # 6. Setup Instructions
    # ------------------------------------------------------------------

    @staticmethod
    def get_setup_instructions(os_type: str = "windows") -> Dict[str, Any]:
        pkg_dir = os.path.dirname(os.path.abspath(__file__))
        ext_zip = os.path.join(pkg_dir, "dist", "armory_mcp-1.3.0.zip")
        legacy_zip = os.path.join(pkg_dir, "dist", "armory_mcp_legacy-1.3.0.zip")
        py_bin = "python" if os_type.lower() == "windows" else "python3"

        return {
            "resource": "armory_mcp",
            "engine": "Armory3D (Kha/Haxe/Iron inside standard Blender 3.6 LTS - 5.2+)",
            "standalone": "true (zero external APIs, zero telemetry, port 9877)",
            "blender_extension_zip": ext_zip,
            "legacy_addon_zip": legacy_zip,
            "build_command": f"{py_bin} -m armory_mcp.build_extension",
            "install_steps": (
                "1) Blender 4.2+ / 5.2+ LTS (Extensions Platform): Edit -> Preferences -> Get Extensions -> "
                f"Install from Disk -> select {ext_zip}. "
                "2) Blender 2.80 - 3.6 LTS: Edit -> Preferences -> Add-ons -> Install... -> "
                f"select {legacy_zip}. "
                "3) Open View3D Sidebar (N) -> 'Armory MCP' tab for Armory3D Exporters, Haxe Trait Scaffolder, "
                "Multi-Format Export Pipeline, and MCP Bridge on port 9877."
            ),
            "armory_sdk_guide": get_armory_setup_guide(os_type=os_type),
            "export_formats": ", ".join(list_export_formats()),
            "export_presets": ", ".join(sorted(EXPORT_PRESETS.keys())),
            "host_mcp_command": f"{py_bin} -m armory_mcp.server (or use mcp_proxy/proxy.php)",
            "host_http_mcp_command": f"{py_bin} -m armory_mcp.server --transport streamable-http --port 8090",
            "default_ports": (
                "127.0.0.1:9877 (TCP) for Armory3D + local bpy + multi-format export "
                "— co-exists alongside community blender-mcp (9876) and upbge_mcp (9879)"
            ),
        }
