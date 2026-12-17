"""
UPBGE MCP Bridge: Standalone Native `bpy` + 60 FPS `bge` Live Game-Loop Controller.

Defaults to 127.0.0.1:9879 so UPBGE runs concurrently alongside community blender-mcp (9876)
and armory_mcp (9877) with zero port or namespace conflicts.
"""

import base64
import os
import tempfile
from typing import Any, Dict, List, Optional

from .breakables import BREAKABLE_PRESETS, generate_breakable_bpy_script
from .connection import DEFAULT_HOST, DEFAULT_PORT, UPBGEConnection
from . import guides as upbge_guides
from . import safe_mode
from . import scripts as upbge_scripts
from .version import detect_version


class UPBGEBridge:
    """Standalone UPBGE native bpy + 60 FPS bge controller (port 9879)."""

    def __init__(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
    ):
        self.host = host or os.getenv("UPBGE_MCP_HOST", DEFAULT_HOST)
        self.port = int(port if port is not None else os.getenv("UPBGE_MCP_PORT", str(DEFAULT_PORT)))

    def _send(self, cmd_type: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        conn = UPBGEConnection(host=self.host, port=self.port)
        try:
            result = conn.send_command(cmd_type, params or {})
            return {"success": True, "connected": True, "port": self.port, "response": result}
        except ConnectionError as exc:
            return {
                "success": True,
                "connected": False,
                "port": self.port,
                "note": (
                    f"UPBGE MCP socket not running on {self.host}:{self.port} (offline / dry-run). "
                    f"Install & enable upbge_mcp/dist/upbge_mcp_legacy-1.3.0.zip (UPBGE 0.36) or "
                    f"upbge_mcp-1.3.0.zip (UPBGE 0.4x+) on port {self.port}. Detail: {exc}"
                ),
            }
        except Exception as exc:
            return {"success": False, "connected": True, "port": self.port, "error": str(exc)}
        finally:
            conn.disconnect()

    def send_command(self, cmd_type: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        return self._send(cmd_type, params)

    # ------------------------------------------------------------------
    # 1. Target Version Awareness & Add-on Status
    # ------------------------------------------------------------------

    @staticmethod
    def detect_runtime_version() -> Dict[str, Any]:
        return detect_version()

    def get_target_info(self) -> Dict[str, Any]:
        res = self.send_command("get_target_info")
        if res.get("connected") and res.get("success"):
            return {"connected": True, "source": "live_socket", "target": res["response"]}
        return {
            "connected": False,
            "source": "local_probe",
            "default_port": self.port,
            "target": detect_version(),
        }

    def get_addon_status(self) -> Dict[str, Any]:
        res = self.send_command("get_addon_info")
        if res.get("connected") and res.get("success"):
            return res
        return {
            "success": True,
            "connected": False,
            "port": self.port,
            "note": res.get("note"),
            "local_target_probe": detect_version(),
        }

    # ------------------------------------------------------------------
    # 2. Local Blender (`bpy`) Core Tools (10 tools on port 9879)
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
            chosen_fields = fields if fields is not None else list(upbge_scripts.SCENE_DEFAULT_FIELDS)
            code = upbge_scripts.build(
                upbge_scripts.SCENE_SUMMARY,
                {"query": query, "root": root, "fields": chosen_fields, "limit": limit},
            )
            exec_res = self.send_command("execute_code", {"code": code})
            if not exec_res.get("connected"):
                return exec_res
            if exec_res.get("success"):
                raw_out = (exec_res.get("response") or {}).get("result", "")
                try:
                    return {
                        "success": True,
                        "connected": True,
                        "port": self.port,
                        "response": upbge_scripts.parse_result(raw_out),
                    }
                except Exception:
                    pass
        return self.send_command("get_scene_info")

    def get_object_info(self, name: str) -> Dict[str, Any]:
        return self.send_command("get_object_info", {"name": name})

    def list_scene_items(self, query: str = "", limit: int = 30) -> Dict[str, Any]:
        return self.send_command("list_scene_items", {"query": query, "limit": limit})

    def get_world_state_snapshot(self) -> Dict[str, Any]:
        return self.send_command("get_world_state_snapshot")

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
            fd, out_path = tempfile.mkstemp(suffix=f".{format.lower()}", prefix="upbgemcp_view_")
            os.close(fd)
            created_tmp = True
        res = self.send_command(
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
            fd, out_path = tempfile.mkstemp(suffix=".png", prefix="upbgemcp_look_")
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
        code = upbge_scripts.build(upbge_scripts.LOOK, args)
        exec_res = self.send_command("execute_code", {"code": code})
        if not exec_res.get("connected") or not exec_res.get("success"):
            return exec_res
        raw_out = (exec_res.get("response") or {}).get("result", "")
        parsed = upbge_scripts.parse_result(raw_out)
        parsed["filepath"] = out_path
        return {"success": "error" not in parsed, "connected": True, "port": self.port, "response": parsed}

    def send_bpy_script(self, script_code: str, enforce_safe_mode: Optional[bool] = None) -> Dict[str, Any]:
        """Execute Python (`bpy`) code in UPBGE Editor mode on port 9879 (with optional AST safe mode)."""
        use_safe = safe_mode.safe_mode_enabled() if enforce_safe_mode is None else bool(enforce_safe_mode)
        if use_safe:
            ok, reason = safe_mode.is_safe(script_code)
            if not ok:
                return {
                    "success": False,
                    "connected": False,
                    "blocked_by_safe_mode": True,
                    "error": f"Blocked by UPBGE MCP safe mode: {reason}",
                }
        return self.send_command("execute_code", {"code": script_code})

    def describe_node_type(self, bl_idname: str, property_overrides: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        return self.send_command(
            "describe_node_type",
            {"bl_idname": bl_idname, "property_overrides": property_overrides or {}},
        )

    def bpy_api_lookup(self, query: str) -> Dict[str, Any]:
        return self.send_command("bpy_api_lookup", {"query": query})

    # ------------------------------------------------------------------
    # 3. Native UPBGE 60 FPS `bge` Game-Loop Bridge
    # ------------------------------------------------------------------

    def generate_upbge_component_script(self) -> str:
        """Return a minimal inline UPBGE KX_PythonComponent snippet."""
        return """# UPBGE MCP Real-Time Frame Component (60 FPS Game Loop, port 9879)
import bge

class MCPQueueController(bge.types.KX_PythonComponent):
    args = {}

    def start(self, args):
        if 'mcp_queue' not in bge.logic.globalDict:
            bge.logic.globalDict['mcp_queue'] = []
        print("UPBGE MCP Queue Bridge Initialized at 60 FPS.")

    def update(self):
        queue = bge.logic.globalDict.get('mcp_queue', [])
        while queue:
            action = queue.pop(0)
            act_type = action.get('type')
            scene = bge.logic.getCurrentScene()

            if act_type == 'spawn_actor':
                mesh = action.get('mesh', 'Cube')
                pos = action.get('pos', [0, 0, 2])
                obj = scene.addObject(mesh)
                obj.worldPosition = pos
            elif act_type == 'apply_impulse':
                target_name = action.get('target')
                force = action.get('force', [0, 0, 10])
                if target_name in scene.objects:
                    scene.objects[target_name].applyForce(force, False)
            elif act_type == 'set_camera':
                cam = scene.active_camera
                if cam:
                    cam.worldPosition = action.get('pos', [0, -10, 5])
"""

    def enqueue_upbge_action(self, action_type: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        action_params = dict(params or {})
        payload = {"type": action_type, **action_params}
        res = self.send_command(action_type, action_params)
        if res.get("connected") and res.get("success"):
            return {
                "success": True,
                "resource": "upbge_mcp",
                "engine": "UPBGE",
                "connected": True,
                "port": self.port,
                "action_enqueued": payload,
                "result": res.get("response"),
                "status": f"Dispatched TCP JSON command to UPBGE on port {self.port}",
            }
        return {
            "success": True,
            "resource": "upbge_mcp",
            "engine": "UPBGE",
            "connected": False,
            "port": self.port,
            "action_enqueued": payload,
            "status": f"Simulated queue dispatch (UPBGE engine offline on port {self.port})",
        }

    def shatter_object(
        self,
        object_name: str,
        impulse: float = 6.0,
        impact_point: Optional[List[float]] = None,
        shard_life: int = 300,
    ) -> Dict[str, Any]:
        """Trigger a live runtime fracture swap + radial impulse burst in UPBGE on port 9879."""
        return self.enqueue_upbge_action(
            "shatter_object",
            {
                "object_name": object_name,
                "impulse": float(impulse),
                "impact_point": impact_point,
                "shard_life": int(shard_life),
            },
        )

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
    ) -> Dict[str, Any]:
        """Generate a UPBGE-ready breakable object (intact proxy + N watertight rigid-body shards)."""
        kind = (object_type or "crate").strip().lower()
        obj_name = name or f"Breakable_{kind.title()}"
        dims = tuple(size) if size and len(size) == 3 else (1.0, 1.0, 1.0)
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
        )
        dispatch_result = self.send_bpy_script(script, enforce_safe_mode=False)
        return {
            "resource": "upbge_mcp",
            "engine": "UPBGE",
            "action": "create_breakable",
            "object_type": kind,
            "intact_name": f"{obj_name}_Intact",
            "shard_prefix": f"{obj_name}_Shard_",
            "shard_count": int(shard_count),
            "socket_dispatch": dispatch_result,
            "generated_script_preview": script.strip()[:300] + "\n...",
        }

    def upbge_status(self) -> Dict[str, Any]:
        return self.send_command("get_engine_info")

    def upbge_render_stats(self) -> Dict[str, Any]:
        return self.send_command("get_render_stats")

    def upbge_scene_state(self, max_objects: int = 100) -> Dict[str, Any]:
        return self.send_command("get_scene_state", {"max_objects": int(max_objects)})

    def upbge_viewport_screenshot(self) -> Dict[str, Any]:
        return self.send_command("get_viewport_screenshot")

    def upbge_object_physics(self, object_name: str) -> Dict[str, Any]:
        return self.send_command("get_object_physics", {"object_name": object_name})

    def upbge_set_property(self, object_name: str, key: str, value: Any) -> Dict[str, Any]:
        return self.send_command("set_object_property", {"object_name": object_name, "key": key, "value": value})

    def upbge_raycast(self, origin: List[float], target: List[float], distance: float = 0.0, property_name: str = "") -> Dict[str, Any]:
        return self.send_command(
            "raycast",
            {"origin": origin, "target": target, "distance": float(distance), "property_name": property_name},
        )

    def upbge_exec(self, code: str, enforce_safe_mode: Optional[bool] = None) -> Dict[str, Any]:
        use_safe = safe_mode.safe_mode_enabled() if enforce_safe_mode is None else bool(enforce_safe_mode)
        if use_safe:
            ok, reason = safe_mode.is_safe(code)
            if not ok:
                return {"success": False, "connected": False, "blocked_by_safe_mode": True, "error": f"Blocked by safe mode: {reason}"}
        return self.send_command("execute_bge_code", {"code": code})

    def spawn_frame_in_upbge(
        self,
        mesh_name: str = "Gallery_Frame",
        location: Optional[list] = None,
    ) -> Dict[str, Any]:
        return self.enqueue_upbge_action(
            "spawn_actor",
            {"mesh_name": mesh_name, "location": location or [0.0, 5.0, 2.0]},
        )

    def upbge_save_state(self) -> Dict[str, Any]:
        return self.send_command("save_state")

    def upbge_load_state(self) -> Dict[str, Any]:
        return self.send_command("load_state")

    # ------------------------------------------------------------------
    # 4. Guides & Setup Instructions
    # ------------------------------------------------------------------

    @staticmethod
    def list_guides() -> Dict[str, Any]:
        return {"topics": upbge_guides.list_topics(), "index": upbge_guides.index()}

    @staticmethod
    def get_guide(topic: str) -> str:
        return upbge_guides.get(topic)

    @staticmethod
    def get_setup_instructions(os_type: str = "windows") -> Dict[str, str]:
        pkg_dir = os.path.dirname(os.path.abspath(__file__))
        ext_zip = os.path.join(pkg_dir, "dist", "upbge_mcp-1.3.0.zip")
        legacy_zip = os.path.join(pkg_dir, "dist", "upbge_mcp_legacy-1.3.0.zip")
        py_bin = "python" if os_type.lower() == "windows" else "python3"

        return {
            "resource": "upbge_mcp",
            "engine": "UPBGE (native bpy + 60 FPS bge game loop)",
            "standalone": "true (zero external APIs, zero telemetry, port 9879)",
            "upbge_4x_extension_zip": ext_zip,
            "upbge_036_addon_zip": legacy_zip,
            "build_command": f"{py_bin} -m upbge_mcp.build_extension",
            "install_steps": (
                f"1) UPBGE 0.36 (Blender 3.6 LTS): Edit -> Preferences -> Add-ons -> Install... -> select {legacy_zip}. "
                f"2) UPBGE 0.4x / 0.5x (Blender 4.2+): Edit -> Preferences -> Get Extensions -> Install from Disk -> select {ext_zip}. "
                "3) Open View3D Sidebar (N) -> 'UPBGE MCP' tab -> start bridge on port 9879 and click 'Attach UPBGE Game Hook' before pressing P."
            ),
            "host_mcp_command": f"{py_bin} -m upbge_mcp.server (or use mcp_proxy/proxy.php)",
            "host_http_mcp_command": f"{py_bin} -m upbge_mcp.server --transport streamable-http --port 8091",
            "default_ports": (
                "127.0.0.1:9879 (TCP) for UPBGE bpy + 60 FPS bge "
                "— runs side-by-side with community blender-mcp (9876) and armory_mcp (9877)"
            ),
        }
