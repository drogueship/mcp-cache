# SPDX-License-Identifier: GPL-3.0-or-later
"""Loopback TCP JSON server (port 9879) for UPBGE native bpy Editor + 60 FPS bge Game Loop."""

from contextlib import suppress
import json
import queue
import select
import socket
import threading
import time
import traceback

try:
    import bpy
except ImportError:
    bpy = None

from . import runtime, scene_ops


class UPBGEServer:
    """Single-port (9879) TCP JSON server shared across UPBGE Editor (bpy) and 60 FPS Game Loop (bge)."""

    def __init__(self, host: str = runtime.DEFAULT_HOST, port: int = runtime.DEFAULT_PORT):
        self.host = host
        self.port = int(port)
        self.running = False
        self.socket = None
        self.server_thread = None
        self.command_queue: "queue.Queue" = queue.Queue()
        self._clients = set()
        self._clients_lock = threading.Lock()
        self._drain_timer = self._drain_command_queue
        self._has_bpy_timer = False

    def start(self, register_bpy_timer: bool = True) -> None:
        if bpy is not None and bpy.app.background and register_bpy_timer:
            return
        if self.running:
            return

        self.running = True
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.socket.bind((self.host, self.port))
            self.socket.listen(5)

            self.server_thread = threading.Thread(
                target=self._server_loop, args=(self.socket,), daemon=True
            )
            self.server_thread.start()

            if register_bpy_timer and bpy is not None and hasattr(bpy.app, "timers"):
                if not bpy.app.timers.is_registered(self._drain_timer):
                    bpy.app.timers.register(self._drain_timer, persistent=True)
                self._has_bpy_timer = True

            runtime.active_server = self
        except Exception:
            self.stop()
            raise

    def stop(self) -> None:
        self.running = False
        if self._has_bpy_timer and bpy is not None and hasattr(bpy.app, "timers"):
            with suppress(Exception):
                if bpy.app.timers.is_registered(self._drain_timer):
                    bpy.app.timers.unregister(self._drain_timer)
            self._has_bpy_timer = False

        if self.socket:
            with suppress(Exception):
                self.socket.close()
            self.socket = None

        with self._clients_lock:
            clients = list(self._clients)
            self._clients.clear()
        for client in clients:
            with suppress(Exception):
                client.shutdown(socket.SHUT_RDWR)
            with suppress(Exception):
                client.close()

        while True:
            try:
                self.command_queue.get_nowait()
            except queue.Empty:
                break

        if self.server_thread:
            with suppress(Exception):
                if self.server_thread.is_alive():
                    self.server_thread.join(timeout=1.0)
            self.server_thread = None

        if runtime.active_server is self:
            runtime.active_server = None

    def is_serving(self) -> bool:
        alive = self.running and self.server_thread is not None and self.server_thread.is_alive()
        if self._has_bpy_timer and bpy is not None and hasattr(bpy.app, "timers"):
            return alive and bpy.app.timers.is_registered(self._drain_timer)
        return alive

    def _server_loop(self, listener: socket.socket) -> None:
        while self.running and self.socket is listener:
            try:
                listener.settimeout(1.0)
                client, _addr = listener.accept()
                threading.Thread(target=self._handle_client, args=(client,), daemon=True).start()
            except socket.timeout:
                continue
            except Exception:
                if not self.running or self.socket is not listener:
                    break
                time.sleep(0.5)

    def _client_gone(self, client: socket.socket) -> bool:
        with self._clients_lock:
            if client not in self._clients:
                return True
        try:
            readable, _, _ = select.select([client], [], [], 0)
            return bool(readable) and client.recv(1, socket.MSG_PEEK) == b""
        except socket.timeout:
            return False
        except (OSError, ValueError):
            return True

    def _handle_client(self, client: socket.socket) -> None:
        client.settimeout(1.0)
        with self._clients_lock:
            self._clients.add(client)
        buffer = b""
        try:
            while self.running:
                try:
                    data = client.recv(8192)
                    if not data:
                        break
                    buffer += data
                    try:
                        command = json.loads(buffer.decode("utf-8"))
                        buffer = b""
                        self.command_queue.put((command, client))
                    except (json.JSONDecodeError, UnicodeDecodeError):
                        pass
                except socket.timeout:
                    continue
                except Exception:
                    break
        finally:
            with self._clients_lock:
                self._clients.discard(client)
            with suppress(Exception):
                client.close()

    def _drain_command_queue(self):
        if not self.running:
            return None
        if runtime.bge_loop_active:
            return 0.05

        while True:
            try:
                command, client = self.command_queue.get_nowait()
            except queue.Empty:
                break
            if self._client_gone(client):
                continue
            try:
                response = self.execute_bpy_command(command)
                response_json = json.dumps(response)
            except BaseException as exc:
                traceback.print_exc()
                response_json = json.dumps({"status": "error", "message": str(exc)})
            with suppress(Exception):
                client.sendall(response_json.encode("utf-8"))
        return 0.05

    def drain_for_bge(self, component) -> None:
        while True:
            try:
                command, client = self.command_queue.get_nowait()
            except queue.Empty:
                break
            if self._client_gone(client):
                continue
            try:
                response = component.execute_bge_command(command)
                response_json = json.dumps(response)
            except BaseException as exc:
                traceback.print_exc()
                response_json = json.dumps({"status": "error", "message": str(exc)})
            with suppress(Exception):
                client.sendall(response_json.encode("utf-8"))

    def get_target_info(self) -> dict:
        profile = runtime.detect_target_profile(runtime.resolve_target_override())
        profile["host"] = self.host
        profile["port"] = self.port
        return profile

    def get_addon_info(self) -> dict:
        target = self.get_target_info()
        return {
            "name": runtime.ADDON_NAME,
            "addon_version": list(runtime.ADDON_VERSION),
            "protocol_version": runtime.ADDON_PROTOCOL_VERSION,
            "port": self.port,
            "coexistence_mode": True,
            "external_apis_enabled": False,
            "telemetry_enabled": False,
            "capabilities": sorted([
                "ping", "get_addon_info", "get_target_info", "get_scene_info",
                "get_world_state_snapshot", "get_object_info", "list_scene_items",
                "get_viewport_screenshot", "pick_viewport_object", "execute_code",
                "describe_node_type", "bpy_api_lookup",
                "upbge_game_hook", "shatter_object", "execute_bge_code",
            ]),
            "blender_version": bpy.app.version_string if bpy is not None else target.get("blender_version"),
            "target_profile": target,
        }

    def execute_bpy_command(self, command: dict) -> dict:
        try:
            cmd_type = command.get("type")
            params = command.get("params") or {}
            if cmd_type == "ping":
                mode = runtime.detect_target_profile(runtime.resolve_target_override())["runtime_mode"]
                return {"status": "success", "result": {"pong": True, "server": "UPBGEMCP", "runtime_mode": mode, "port": self.port}}

            handlers = {
                "get_addon_info": self.get_addon_info,
                "get_target_info": self.get_target_info,
                "get_scene_info": scene_ops.get_scene_info,
                "get_world_state_snapshot": scene_ops.get_world_state_snapshot,
                "get_object_info": scene_ops.get_object_info,
                "list_scene_items": scene_ops.list_scene_items,
                "get_viewport_screenshot": scene_ops.get_viewport_screenshot,
                "pick_viewport_object": scene_ops.pick_viewport_object,
                "execute_code": scene_ops.execute_code,
                "describe_node_type": scene_ops.describe_node_type,
                "bpy_api_lookup": scene_ops.bpy_api_lookup,
            }
            handler = handlers.get(cmd_type)
            if not handler:
                bge_only = {
                    "get_engine_info", "get_render_stats", "get_scene_state",
                    "get_object_physics", "set_object_property", "raycast",
                    "execute_bge_code", "spawn_actor", "apply_impulse",
                    "set_camera", "shatter_object", "save_state", "load_state",
                }
                if cmd_type in bge_only:
                    return {
                        "status": "error",
                        "message": f"Command '{cmd_type}' requires UPBGE Play mode (press P with UPBGEGameHook attached).",
                    }
                return {"status": "error", "message": f"Unknown UPBGEMCP command type: {cmd_type}"}

            result = handler(**params) if isinstance(params, dict) else handler()
            return {"status": "success", "result": result}
        except BaseException as exc:
            traceback.print_exc()
            return {"status": "error", "message": str(exc)}
