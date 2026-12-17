# SPDX-License-Identifier: GPL-3.0-or-later
"""Native UPBGE 60 FPS KX_PythonComponent hook sharing UPBGE MCP's port 9879 queue."""

import base64
from collections import OrderedDict
from contextlib import redirect_stdout, suppress
import io
import os
import random
import tempfile

try:
    import bge
except ImportError:
    bge = None

from . import runtime

_BGE_COMPONENT_BASE = bge.types.KX_PythonComponent if bge is not None and hasattr(bge, "types") else object


class UPBGEGameHook(_BGE_COMPONENT_BASE):
    """UPBGE 60 FPS Python Component sharing UPBGEServer's port 9879 command queue."""

    args = OrderedDict([
        ("host", runtime.DEFAULT_HOST),
        ("port", runtime.DEFAULT_PORT),
    ])

    def start(self, args: dict) -> None:
        global bge
        if bge is None:
            with suppress(ImportError):
                import bge as _live_bge
                bge = _live_bge

        from .server import UPBGEServer

        self.host = str((args or {}).get("host", runtime.DEFAULT_HOST))
        self.port = int((args or {}).get("port", runtime.DEFAULT_PORT))
        self._owns_server = False

        if runtime.active_server is not None and runtime.active_server.running:
            self._server = runtime.active_server
        else:
            srv = UPBGEServer(host=self.host, port=self.port)
            srv.start(register_bpy_timer=False)
            self._server = srv
            self._owns_server = True

        runtime.bge_loop_active = True

    def update(self) -> None:
        if getattr(self, "_server", None) is not None and self._server.running:
            self._server.drain_for_bge(self)

    def dispose(self) -> None:
        runtime.bge_loop_active = False
        if getattr(self, "_owns_server", False) and getattr(self, "_server", None) is not None:
            self._server.stop()

    def execute_bge_command(self, command: dict) -> dict:
        cmd_type = command.get("type")
        params = command.get("params") or {}
        if cmd_type == "ping":
            return {
                "status": "success",
                "result": {"pong": True, "server": "UPBGEMCP", "runtime_mode": "upbge_bge", "port": self._server.port},
            }

        handlers = {
            "get_engine_info": self.get_engine_info,
            "get_target_info": self.get_target_info,
            "get_addon_info": self.get_addon_info,
            "get_render_stats": self.get_render_stats,
            "get_viewport_screenshot": self.get_viewport_screenshot,
            "get_scene_state": self.get_scene_state,
            "get_object_physics": self.get_object_physics,
            "set_object_property": self.set_object_property,
            "raycast": self.raycast,
            "execute_code": self.execute_code,
            "execute_bge_code": self.execute_code,
            "spawn_actor": self.spawn_actor,
            "apply_impulse": self.apply_impulse,
            "set_camera": self.set_camera,
            "shatter_object": self.shatter_object,
            "save_state": self.save_state,
            "load_state": self.load_state,
        }
        handler = handlers.get(cmd_type)
        if not handler:
            return {"status": "error", "message": f"Unknown UPBGE game-loop command: {cmd_type}"}
        result = handler(**params) if isinstance(params, dict) else handler()
        return {"status": "success", "result": result}

    def get_target_info(self) -> dict:
        profile = runtime.detect_target_profile("AUTO")
        profile["host"] = self._server.host
        profile["port"] = self._server.port
        return profile

    def get_addon_info(self) -> dict:
        return {
            "name": runtime.ADDON_NAME,
            "addon_version": list(runtime.ADDON_VERSION),
            "protocol_version": runtime.ADDON_PROTOCOL_VERSION,
            "port": self._server.port,
            "runtime_mode": "upbge_bge",
            "external_apis_enabled": False,
            "telemetry_enabled": False,
            "target_profile": self.get_target_info(),
        }

    def get_engine_info(self) -> dict:
        scene = bge.logic.getCurrentScene()
        target = self.get_target_info()
        return {
            "engine": "UPBGE",
            "runtime_mode": "upbge_bge",
            "upbge_version": target["upbge_version"],
            "blender_version": target["blender_version"],
            "target_family": target["target_family"],
            "hardware_tier": target["hardware_tier"],
            "scene_name": scene.name if scene else None,
            "object_count": len(scene.objects) if scene else 0,
            "port": self._server.port,
        }

    def get_render_stats(self) -> dict:
        return {
            "width": bge.render.getWindowWidth(),
            "height": bge.render.getWindowHeight(),
            "average_fps": round(bge.logic.getAverageFrameRate(), 2),
        }

    def get_viewport_screenshot(self) -> dict:
        fd, tmp_path = tempfile.mkstemp(suffix=".png", prefix="upbgemcp_bge_")
        os.close(fd)
        try:
            bge.render.makeScreenshot(tmp_path)
            with open(tmp_path, "rb") as fh:
                encoded = base64.b64encode(fh.read()).decode("ascii")
            return {
                "mime_type": "image/png",
                "width": bge.render.getWindowWidth(),
                "height": bge.render.getWindowHeight(),
                "data_base64": encoded,
            }
        finally:
            if os.path.exists(tmp_path):
                with suppress(OSError):
                    os.remove(tmp_path)

    def get_scene_state(self, max_objects: int = 100) -> dict:
        scene = bge.logic.getCurrentScene()
        items = [
            {
                "name": obj.name,
                "position": [round(v, 4) for v in obj.worldPosition],
                "linear_velocity": [round(v, 4) for v in obj.localLinearVelocity],
                "mass": getattr(obj, "mass", 0.0),
                "properties": {k: obj[k] for k in obj.getPropertyNames()},
            }
            for obj in list(scene.objects)[:max_objects]
        ]
        cam = scene.active_camera
        return {"scene": scene.name, "active_camera": cam.name if cam else None, "objects": items}

    def get_object_physics(self, object_name: str) -> dict:
        scene = bge.logic.getCurrentScene()
        if object_name not in scene.objects:
            raise ValueError(f"Object '{object_name}' not found in scene '{scene.name}'")
        obj = scene.objects[object_name]
        return {
            "name": obj.name,
            "mass": getattr(obj, "mass", 0.0),
            "position": [round(v, 4) for v in obj.worldPosition],
            "linear_velocity": [round(v, 4) for v in obj.localLinearVelocity],
            "angular_velocity": [round(v, 4) for v in obj.localAngularVelocity],
            "properties": {k: obj[k] for k in obj.getPropertyNames()},
        }

    def set_object_property(self, object_name: str, key: str, value) -> dict:
        scene = bge.logic.getCurrentScene()
        if object_name not in scene.objects:
            raise ValueError(f"Object '{object_name}' not found in scene '{scene.name}'")
        obj = scene.objects[object_name]
        obj[key] = value
        return {"object": obj.name, "key": key, "value": obj[key]}

    def raycast(self, origin, target, distance: float = 0.0, property_name: str = "") -> dict:
        hit_obj, hit_point, hit_normal = self.object.rayCast(target, origin, distance, property_name)
        return {
            "hit": hit_obj is not None,
            "object": hit_obj.name if hit_obj else None,
            "point": [round(v, 4) for v in hit_point] if hit_point else None,
            "normal": [round(v, 4) for v in hit_normal] if hit_normal else None,
        }

    def execute_code(self, code: str) -> dict:
        scene = bge.logic.getCurrentScene()
        stdout_buf = io.StringIO()
        namespace = {"bge": bge, "scene": scene, "component": self}
        with redirect_stdout(stdout_buf):
            exec(code, namespace)
        return {"executed": True, "stdout": stdout_buf.getvalue()}

    def spawn_actor(self, mesh_name: str, location=None, life: int = 0) -> dict:
        scene = bge.logic.getCurrentScene()
        obj = scene.addObject(mesh_name, self.object, life)
        if location is not None:
            obj.worldPosition = location
        return {"spawned": obj.name, "position": list(obj.worldPosition)}

    def apply_impulse(self, object_name: str, force, local: bool = False) -> dict:
        scene = bge.logic.getCurrentScene()
        if object_name not in scene.objects:
            raise ValueError(f"Object '{object_name}' not found in scene '{scene.name}'")
        scene.objects[object_name].applyForce(force, local)
        return {"object": object_name, "force": list(force), "local": local}

    def set_camera(self, position, camera_name=None, target=None) -> dict:
        scene = bge.logic.getCurrentScene()
        cam = scene.objects[camera_name] if camera_name and camera_name in scene.objects else scene.active_camera
        if not cam:
            raise ValueError("No active camera found")
        cam.worldPosition = position
        if target is not None:
            direction = [t - p for t, p in zip(target, position)]
            cam.alignAxisToVect([-d for d in direction], 2, 1.0)
        return {"camera": cam.name, "position": list(cam.worldPosition)}

    def shatter_object(self, object_name: str, impulse: float = 6.0, impact_point=None, shard_life: int = 300) -> dict:
        scene = bge.logic.getCurrentScene()
        if object_name not in scene.objects:
            raise ValueError(f"Breakable object '{object_name}' not found in scene '{scene.name}'")
        intact = scene.objects[object_name]
        base_pos = list(intact.worldPosition)
        origin = list(impact_point) if impact_point is not None else base_pos
        prefix = str(intact.get("shard_prefix", f"{object_name.removesuffix('_Intact')}_Shard_"))
        imp = float(intact.get("shatter_impulse", impulse) if impulse is None else impulse)

        shard_templates = [o for o in scene.objectsInactive if o.name.startswith(prefix)]
        if not shard_templates:
            shard_templates = [o for o in scene.objects if o.name.startswith(prefix)]
            for s in shard_templates:
                s.visible = True
                s.restoreDynamics()
                dv = [s.worldPosition[i] - origin[i] + random.uniform(-0.2, 0.2) for i in range(3)]
                mag = max((dv[0] ** 2 + dv[1] ** 2 + dv[2] ** 2) ** 0.5, 0.05)
                s.applyImpulse(origin, [dv[i] / mag * imp for i in range(3)], False)
                s.applyTorque([random.uniform(-imp, imp) for _ in range(3)], True)
            intact.endObject()
            return {"shattered": object_name, "shards_activated": len(shard_templates), "impulse": imp}

        spawned = []
        for tpl in shard_templates:
            shard = scene.addObject(tpl, intact, int(shard_life))
            dv = [shard.worldPosition[i] - origin[i] + random.uniform(-0.35, 0.35) for i in range(3)]
            mag = max((dv[0] ** 2 + dv[1] ** 2 + dv[2] ** 2) ** 0.5, 0.05)
            vec = [dv[i] / mag * imp for i in range(3)]
            vec[2] += imp * 0.25
            shard.applyImpulse(shard.worldPosition, vec, False)
            shard.applyTorque([random.uniform(-imp, imp) for _ in range(3)], True)
            spawned.append(shard.name)
        intact.endObject()
        return {"shattered": object_name, "shards_spawned": len(spawned), "impulse": imp, "origin": origin}

    def save_state(self) -> dict:
        bge.logic.saveGlobalDict()
        return {"saved": True}

    def load_state(self) -> dict:
        bge.logic.loadGlobalDict()
        return {"loaded": True}


MCPBridgeComponent = UPBGEGameHook
