"""Unified KeyShow MCP Service & Stream Director.

Orchestrates:
  - InputTracker (global Win32 Raw Input hook + telemetry + hotkey triggers)
  - InputController (safe Win32 SendInput interaction + panic kill-switch)
  - OBSClient (pure-Python OBS Studio WebSocket v5)
  - VisionEngine & VisualWatcher (screen, webcam, OBS source capture + change detection)
  - OverlayBridgeClient (live control of KeyShow overlay: chroma, banners, coached keys)
  - StreamDirector (input-hook -> OBS/Overlay automation rules & OBS scene -> layout sync)
"""

from __future__ import annotations

from collections import deque
from pathlib import Path
import subprocess
import sys
import threading
import time
from typing import Any

from .input_control import InputController
from .input_tracker import InputTracker
from .obs_client import OBSClient
from .overlay_bridge import DEFAULT_BRIDGE_HOST, DEFAULT_BRIDGE_PORT, OverlayBridgeClient
from .vision import CaptureResult, VisionEngine, VisualWatcher, list_monitors, list_windows


class KeyShowMCPService:
    """Facade owning all live subsystems for KeyShow MCP."""

    def __init__(
        self,
        start_input_hook: bool = True,
        armed: bool | None = None,
        dry_run_input: bool = False,
        obs_host: str | None = None,
        obs_port: int | None = None,
        obs_password: str | None = None,
        overlay_host: str = DEFAULT_BRIDGE_HOST,
        overlay_port: int = DEFAULT_BRIDGE_PORT,
        captures_dir: Path | None = None,
    ) -> None:
        self.tracker = InputTracker(start_hook=start_input_hook)
        self.overlay = OverlayBridgeClient(host=overlay_host, port=overlay_port)
        self.controller = InputController(
            armed=armed,
            dry_run=dry_run_input,
            on_key_visual=self._on_injected_key_visual,
        )
        self.obs = OBSClient(host=obs_host, port=obs_port, password=obs_password)
        self.vision = VisionEngine(captures_dir=captures_dir)
        self.watcher = VisualWatcher(self.vision, obs_client=self.obs)

        self._lock = threading.Lock()
        self._trigger_rules: dict[str, dict[str, Any]] = {}
        self._trigger_history: deque[dict[str, Any]] = deque(maxlen=200)
        self._scene_sync_map: dict[str, dict[str, Any]] = {}
        self._overlay_proc: subprocess.Popen | None = None

        # Register built-in emergency panic kill-switch hotkey: LCTRL + LALT + PAUSE
        self.tracker.register_trigger(
            trigger_id="__panic_stop__",
            combo=["LCTRL", "LALT", "PAUSE"],
            callback=self._on_panic_hotkey,
            cooldown_s=0.5,
            description="Built-in emergency panic stop: disarms input injection and releases held keys.",
        )

        # Subscribe to OBS events for automatic scene -> overlay layout/theme sync
        self.obs.add_event_listener(self._on_obs_event)

    def shutdown(self) -> None:
        self.watcher.stop()
        self.controller.release_all_keys()
        self.obs.disconnect()
        self.tracker.stop()

    # ------------------------------------------------------------------
    # Internal Event Handlers
    # ------------------------------------------------------------------
    def _on_injected_key_visual(self, event: str, keys: list[str], duration_s: float) -> None:
        if not keys:
            return
        if event == "pulse":
            self.overlay.send_fast("pulse_keys", keys=keys, duration_s=duration_s)
        elif event == "down":
            self.overlay.send_fast("key_state", key=keys[0], pressed=True)
        elif event == "up":
            self.overlay.send_fast("key_state", key=keys[0], pressed=False)

    def _on_panic_hotkey(self, _trigger_id: str, _combo: tuple[str, ...]) -> None:
        self.controller.panic_stop(reason="panic_hotkey_ctrl_alt_pause")
        self.overlay.send("banner", text="PANIC STOP: Input Injection Disarmed", duration_s=5.0)

    def _on_obs_event(self, event_type: str, event_data: dict[str, Any]) -> None:
        if event_type == "CurrentProgramSceneChanged":
            scene = str(event_data.get("sceneName") or "")
            if not scene:
                return
            self.overlay.send("obs_badge", badge=f"OBS: {scene}")
            with self._lock:
                rule = self._scene_sync_map.get(scene)
            if rule:
                if rule.get("layout"):
                    self.overlay.send("set_layout", layout=rule["layout"])
                if rule.get("theme"):
                    self.overlay.send("set_theme", theme=rule["theme"])
                if rule.get("chroma_mode"):
                    self.overlay.send("set_chroma", mode=rule["chroma_mode"])
                if rule.get("banner"):
                    self.overlay.send("banner", text=str(rule["banner"]), duration_s=float(rule.get("duration_s", 4.0)))
        elif event_type == "StreamStateChanged":
            active = bool(event_data.get("outputActive"))
            self.overlay.send("banner", text=("STREAM LIVE" if active else "STREAM OFFLINE"), duration_s=4.0)

    def _execute_stream_trigger(self, trigger_id: str, combo: tuple[str, ...]) -> None:
        with self._lock:
            rule = dict(self._trigger_rules.get(trigger_id) or {})
        if not rule:
            return
        action = str(rule.get("action") or "log_only").lower()
        params = dict(rule.get("params") or {})
        outcome: dict[str, Any] = {"ok": True}
        try:
            if action == "obs_scene":
                outcome = self.obs.set_scene(str(params["scene_name"]), preview=bool(params.get("preview", False)))
            elif action == "obs_source_toggle":
                outcome = self.obs.set_source_visible(
                    source_name=str(params["source_name"]),
                    visible=bool(params.get("visible", True)),
                    scene_name=params.get("scene_name"),
                )
            elif action == "obs_mute_toggle":
                outcome = self.obs.set_input_mute(
                    input_name=str(params["input_name"]),
                    muted=params.get("muted"),
                )
            elif action == "obs_save_replay":
                outcome = self.obs.stream_control("save_replay")
                if params.get("banner", True):
                    self.overlay.send("banner", text=str(params.get("banner_text", "Replay Clip Saved!")), duration_s=4.0)
            elif action == "obs_text":
                outcome = self.obs.set_text_source(str(params["input_name"]), str(params.get("text", "")))
            elif action == "overlay_banner":
                outcome = self.overlay.send(
                    "banner",
                    text=str(params.get("text", f"Trigger: {trigger_id}")),
                    duration_s=float(params.get("duration_s", 4.0)),
                )
            elif action == "overlay_theme":
                outcome = self.overlay.send("set_theme", theme=str(params["theme"]))
            elif action == "overlay_layout":
                outcome = self.overlay.send("set_layout", layout=str(params["layout"]))
            elif action == "overlay_chroma":
                outcome = self.overlay.send("set_chroma", mode=str(params["mode"]))
            elif action == "snapshot":
                target = str(params.get("target", "screen")).lower()
                if target == "webcam":
                    cap = self.vision.capture_webcam(obs_client=self.obs, save=True)
                else:
                    cap = self.vision.capture_screen(save=True)
                outcome = cap.to_metadata()
            elif action == "log_only":
                outcome = {"ok": True, "cue": params.get("cue", trigger_id)}
            else:
                outcome = {"ok": False, "error": f"Unknown trigger action: {action}"}
        except Exception as exc:
            outcome = {"ok": False, "error": str(exc)}

        with self._lock:
            self._trigger_history.append(
                {
                    "timestamp": round(time.time(), 3),
                    "trigger_id": trigger_id,
                    "combo": list(combo),
                    "action": action,
                    "outcome": outcome,
                }
            )

    # ------------------------------------------------------------------
    # Stream Director & Overlay Helpers
    # ------------------------------------------------------------------
    def bind_stream_trigger(
        self,
        trigger_id: str,
        combo: str | list[str],
        action: str = "log_only",
        params: dict[str, Any] | None = None,
        cooldown_s: float = 0.5,
        description: str = "",
    ) -> dict[str, Any]:
        if trigger_id == "__panic_stop__":
            raise ValueError("Cannot overwrite built-in __panic_stop__ trigger.")
        rule = {
            "trigger_id": trigger_id,
            "action": action,
            "params": params or {},
            "description": description,
        }
        with self._lock:
            self._trigger_rules[trigger_id] = rule
        reg = self.tracker.register_trigger(
            trigger_id=trigger_id,
            combo=combo,
            callback=self._execute_stream_trigger,
            cooldown_s=cooldown_s,
            description=description or f"{action}({params or {}})",
        )
        return {"ok": True, **reg, "action": action, "params": params or {}}

    def unbind_stream_trigger(self, trigger_id: str) -> dict[str, Any]:
        if trigger_id == "__panic_stop__":
            raise ValueError("Cannot remove built-in __panic_stop__ trigger.")
        removed = self.tracker.unregister_trigger(trigger_id)
        with self._lock:
            self._trigger_rules.pop(trigger_id, None)
        return {"ok": True, "removed": removed, "trigger_id": trigger_id}

    def list_stream_triggers(self, history_limit: int = 20) -> dict[str, Any]:
        with self._lock:
            rules = dict(self._trigger_rules)
            history = list(self._trigger_history)[-history_limit:]
        return {
            "triggers": self.tracker.list_triggers(),
            "rules": rules,
            "recent_firings": history,
        }

    def set_scene_layout_sync(self, mapping: dict[str, dict[str, Any]]) -> dict[str, Any]:
        """Configure OBS scene name -> KeyShow overlay layout/theme/chroma/banner sync."""
        with self._lock:
            self._scene_sync_map = dict(mapping)
        return {"ok": True, "scene_sync": dict(self._scene_sync_map)}

    def get_scene_layout_sync(self) -> dict[str, Any]:
        with self._lock:
            return {"scene_sync": dict(self._scene_sync_map)}

    def launch_overlay(
        self,
        chroma_mode: str = "transparent",
        bridge_port: int | None = None,
    ) -> dict[str, Any]:
        port = int(bridge_port or self.overlay.port)
        cmd = [
            sys.executable,
            "-m",
            "keyshow_mcp.overlay",
            "--bridge-port",
            str(port),
            "--chroma",
            chroma_mode,
        ]
        creationflags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        proc = subprocess.Popen(
            cmd,
            cwd=str(Path(__file__).resolve().parent.parent),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=creationflags,
        )
        self._overlay_proc = proc
        self.overlay.port = port
        return {"ok": True, "pid": proc.pid, "bridge_port": port, "chroma_mode": chroma_mode}

    def list_displays_and_webcams(self, window_filter: str = "") -> dict[str, Any]:
        return {
            "monitors": list_monitors(),
            "windows": list_windows(filter_text=window_filter, limit=40),
            "webcams": self.vision.list_webcams(obs_client=self.obs),
        }

    def capture_obs_source(
        self,
        source_name: str | None = None,
        image_format: str = "png",
        width: int = 1280,
        height: int | None = None,
        save: bool = True,
        save_path: str | None = None,
    ) -> CaptureResult:
        shot = self.obs.get_source_screenshot(
            source_name=source_name,
            image_format=image_format,
            width=width,
            height=height,
        )
        path = None
        if save or save_path:
            path = self.vision._save_image(shot["bytes"], "obs_source", shot["mime_type"], save_path)
        return CaptureResult(
            source=f"obs:{shot['source']}",
            backend="obs_websocket",
            width=width,
            height=height or 0,
            mime_type=shot["mime_type"],
            image_bytes=shot["bytes"],
            filepath=path,
            timestamp=time.time(),
            fingerprint=shot["bytes"][:4096],
        )


# ----------------------------------------------------------------------
# Stateless Santa PHP MCP Proxy Dispatcher (`dispatch_keyshow_tool`)
# ----------------------------------------------------------------------

_KEYSHOW_POLICY_PATH = Path(__file__).with_name(".keyshow_policy.json")


def _load_keyshow_policy() -> dict[str, Any]:
    if _KEYSHOW_POLICY_PATH.is_file():
        try:
            import json as _json
            data = _json.loads(_KEYSHOW_POLICY_PATH.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    return {}


def _save_keyshow_policy(data: dict[str, Any]) -> None:
    try:
        import json as _json
        _KEYSHOW_POLICY_PATH.write_text(_json.dumps(data, indent=2), encoding="utf-8")
    except Exception:
        pass


def _capture_to_mcp_payload(cap: CaptureResult) -> dict[str, Any]:
    import base64 as _b64
    import json as _json

    return {
        "__mcp_content__": [
            {"type": "text", "text": _json.dumps(cap.to_metadata(include_base64=False), indent=2)},
            {
                "type": "image",
                "data": _b64.b64encode(cap.image_bytes).decode("ascii"),
                "mimeType": cap.mime_type,
            },
        ]
    }


def dispatch_keyshow_tool(tool: str, args: dict[str, Any] | None = None) -> dict[str, Any]:
    """Dispatch a Santa PHP MCP Proxy `keyshow_*` tool call cleanly."""
    a = dict(args or {})
    policy = _load_keyshow_policy()
    armed = bool(policy["armed"]) if "armed" in policy else None

    svc = KeyShowMCPService(
        start_input_hook=False,
        armed=armed,
        obs_host=a.get("obs_host"),
        obs_port=int(a["obs_port"]) if a.get("obs_port") is not None else None,
        obs_password=a.get("obs_password"),
    )
    try:
        if tool == "keyshow_input_state":
            return svc.tracker.get_live_state()

        if tool == "keyshow_input_safety":
            act = str(a.get("action") or "status").strip().lower()
            if act == "panic":
                res = svc.controller.panic_stop(reason="santa_proxy_panic")
                policy["armed"] = False
                _save_keyshow_policy(policy)
                return res
            if act == "release_all":
                return {"ok": True, "released_keys": svc.controller.release_all_keys(), **svc.controller.status()}
            if act == "arm" or a.get("armed") is True:
                policy["armed"] = True
                _save_keyshow_policy(policy)
                return svc.controller.set_armed(True, clear_panic=True)
            if act == "disarm" or a.get("armed") is False:
                policy["armed"] = False
                _save_keyshow_policy(policy)
                return svc.controller.set_armed(False)
            return svc.controller.status()

        if tool == "keyshow_input_key":
            key = str(a["key"])
            mode = str(a.get("mode") or "tap").strip().lower()
            hold_ms = int(a.get("hold_ms") or 35)
            count = int(a.get("count") or 1)
            if mode == "hotkey" or ("+" in key and mode == "tap"):
                return svc.controller.hotkey(key, hold_ms=hold_ms)
            if mode == "down":
                return svc.controller.key_down(key)
            if mode == "up":
                return svc.controller.key_up(key)
            return svc.controller.press_key(key, hold_ms=hold_ms, count=count)

        if tool == "keyshow_input_type":
            return svc.controller.type_text(str(a["text"]), interval_ms=int(a.get("interval_ms") or 10))

        if tool == "keyshow_input_mouse":
            act = str(a.get("action") or "click").strip().lower()
            if act == "move":
                return svc.controller.move_mouse(
                    int(a["x"]),
                    int(a["y"]),
                    relative=bool(a.get("relative", False)),
                    smooth_steps=int(a.get("smooth_steps") or 1),
                    duration_ms=int(a.get("duration_ms") or 0),
                )
            if act == "click":
                return svc.controller.mouse_click(
                    button=str(a.get("button") or "LMB"),
                    x=int(a["x"]) if a.get("x") is not None else None,
                    y=int(a["y"]) if a.get("y") is not None else None,
                    clicks=int(a.get("clicks") or 1),
                )
            if act == "drag":
                return svc.controller.mouse_drag(
                    int(a["x"]),
                    int(a["y"]),
                    int(a["end_x"]),
                    int(a["end_y"]),
                    button=str(a.get("button") or "LMB"),
                    duration_ms=int(a.get("duration_ms") or 250),
                )
            if act == "scroll":
                return svc.controller.mouse_scroll(
                    clicks=int(a.get("scroll_clicks") or 0),
                    horizontal=bool(a.get("horizontal", False)),
                )
            if act == "down":
                return svc.controller.key_down(str(a.get("button") or "LMB"))
            if act == "up":
                return svc.controller.key_up(str(a.get("button") or "LMB"))
            return {"ok": False, "error": f"Unsupported keyshow_input_mouse action: {act}"}

        if tool == "keyshow_focus_window":
            return svc.controller.focus_window(str(a["title_substring"]))

        if tool == "keyshow_displays_webcams":
            try:
                svc.obs.connect()
            except Exception:
                pass
            return svc.list_displays_and_webcams(window_filter=str(a.get("window_filter") or ""))

        if tool == "keyshow_watch_screen":
            region = None
            if all(a.get(k) is not None for k in ("x", "y", "width", "height")):
                region = {"x": int(a["x"]), "y": int(a["y"]), "width": int(a["width"]), "height": int(a["height"])}
            cap = svc.vision.capture_screen(
                monitor=int(a.get("monitor") or 0),
                region=region,
                window_title=a.get("window_title"),
                max_dim=int(a.get("max_dim") or 1280),
                image_format=str(a.get("image_format") or "png"),
                save=bool(a.get("save", True)),
                save_path=a.get("save_path"),
            )
            return _capture_to_mcp_payload(cap)

        if tool == "keyshow_watch_webcam":
            try:
                svc.obs.connect()
            except Exception:
                pass
            cap = svc.vision.capture_webcam(
                device=a.get("device", 0),
                obs_source=a.get("obs_source"),
                obs_client=svc.obs,
                backend=str(a.get("backend") or "auto"),
                max_dim=int(a.get("max_dim") or 1280),
                image_format=str(a.get("image_format") or "png"),
                save=bool(a.get("save", True)),
                save_path=a.get("save_path"),
            )
            return _capture_to_mcp_payload(cap)

        if tool == "keyshow_watch_obs_source":
            cap = svc.capture_obs_source(
                source_name=a.get("source_name"),
                image_format=str(a.get("image_format") or "png"),
                width=int(a.get("width") or 1280),
                height=int(a["height"]) if a.get("height") is not None else None,
                save=bool(a.get("save", True)),
                save_path=a.get("save_path"),
            )
            return _capture_to_mcp_payload(cap)

        if tool == "keyshow_overlay":
            act = str(a.get("action") or "status").strip().lower()
            if act == "launch":
                return svc.launch_overlay(chroma_mode=str(a.get("chroma_mode") or "transparent"))
            if act == "status":
                return svc.overlay.send("status")
            if act == "set_theme":
                return svc.overlay.send("set_theme", theme=a.get("theme"))
            if act == "set_layout":
                return svc.overlay.send("set_layout", layout=a.get("layout"))
            if act == "set_chroma":
                return svc.overlay.send("set_chroma", mode=a.get("chroma_mode"))
            if act == "set_scale":
                return svc.overlay.send("set_scale", scale=a.get("scale"))
            if act == "set_locked":
                return svc.overlay.send("set_locked", locked=a.get("locked"))
            if act == "banner":
                return svc.overlay.send("banner", text=str(a.get("text") or ""), duration_s=float(a.get("duration_s") or 5.0))
            if act == "highlight_keys":
                return svc.overlay.send("highlight_keys", keys=list(a.get("keys") or []), duration_s=float(a.get("duration_s") or 4.0))
            if act == "obs_badge":
                return svc.overlay.send("obs_badge", badge=str(a.get("badge") or ""))
            if act == "quit":
                return svc.overlay.send("quit")
            return {"ok": False, "error": f"Unsupported keyshow_overlay action: {act}"}

        return {"ok": False, "error": f"Unknown keyshow_mcp tool: {tool}"}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
    finally:
        svc.shutdown()
