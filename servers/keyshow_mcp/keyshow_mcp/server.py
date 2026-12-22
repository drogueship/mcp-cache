"""KeyShow MCP Server — Standalone FastMCP + Zero-Dependency Stdio Fallback.

Runs over:
  - stdio (default):   python -m keyshow_mcp.server
  - streamable-http:   python -m keyshow_mcp.server --transport streamable-http --port 8095
  - zero-dep stdio:    python -m keyshow_mcp.server --fallback-stdio (auto-used if `mcp` package is absent)

Provides:
  - Global Windows Input Hook telemetry & hotkey triggers (forked from KeyShow)
  - Screen & Webcam watching (returning native MCP Image blocks!) + continuous change watcher
  - Safe Win32 SendInput keyboard & mouse interaction with panic kill-switch
  - Full OBS Studio WebSocket v5 control (scenes, sources, audio, stream/record/replay, source screenshots)
  - Live KeyShow streaming overlay control (themes, layouts, OBS chroma-key, banners, coached keys)
"""

from __future__ import annotations

import argparse
import base64
import inspect
import json
import sys
from typing import Any, Callable, Optional, get_type_hints

from . import __version__
from .service import KeyShowMCPService
from .vision import CaptureResult


SERVER_INSTRUCTIONS = (
    "KeyShow MCP: Windows global input hook, screen & webcam vision, safe keyboard/mouse interaction, "
    "OBS Studio WebSocket v5 control, and live KeyShow streaming overlay. "
    "Use watch_screen / watch_webcam / watch_obs_source to see the desktop, camera, or OBS sources; "
    "use input_state / input_events / input_metrics to observe live keyboard & mouse activity; "
    "use input_key / input_type / input_mouse to interact (guarded by input_safety and CTRL+ALT+PAUSE panic stop); "
    "use obs_* tools to control OBS Studio scenes, sources, text overlays, audio, and recording/streaming; "
    "use overlay_control and stream_trigger to drive the live KeyShow streaming overlay and hotkey automations."
)


class _ImageBundle:
    """Internal wrapper carrying a CaptureResult + extra metadata for dual FastMCP / fallback serialization."""

    def __init__(self, capture: CaptureResult, extra: dict[str, Any] | None = None) -> None:
        self.capture = capture
        self.extra = extra or {}


def build_tool_registry(svc: KeyShowMCPService) -> list[tuple[str, str, Callable[..., Any]]]:
    """Define all MCP tools once, bound to a KeyShowMCPService instance."""

    # ------------------------------------------------------------------
    # 1. Global Input Hook & Telemetry (KeyShow Base)
    # ------------------------------------------------------------------
    def input_state() -> dict[str, Any]:
        """Get live global keyboard/mouse state: held keys, cursor position, lock LEDs, idle time, and active window."""
        return svc.tracker.get_live_state()

    def input_events(
        limit: int = 50,
        since_seq: int = 0,
        kinds: Optional[list[str]] = None,
    ) -> dict[str, Any]:
        """Read recent global input hook events (key_down, key_up, mouse_down, mouse_up, wheel, hwheel)."""
        events = svc.tracker.get_recent_events(limit=limit, since_seq=since_seq, kinds=kinds)
        return {"count": len(events), "events": events}

    def input_metrics(window_seconds: float = 60.0) -> dict[str, Any]:
        """Get streaming input telemetry: KPM, CPM, APM, total presses/clicks, mouse travel distance, and idle time."""
        return svc.tracker.get_metrics(window_seconds=window_seconds)

    # ------------------------------------------------------------------
    # 2. Safe Input Interaction & Window Control (Win32 SendInput)
    # ------------------------------------------------------------------
    def input_safety(
        action: str = "status",
        armed: Optional[bool] = None,
    ) -> dict[str, Any]:
        """Inspect or control input injection safety: action='status' | 'arm' | 'disarm' | 'panic' | 'release_all'."""
        act = action.strip().lower()
        if act == "panic":
            return svc.controller.panic_stop(reason="mcp_tool_panic")
        if act == "release_all":
            return {"ok": True, "released_keys": svc.controller.release_all_keys(), **svc.controller.status()}
        if act == "arm" or armed is True:
            return svc.controller.set_armed(True, clear_panic=True)
        if act == "disarm" or armed is False:
            return svc.controller.set_armed(False)
        return svc.controller.status()

    def input_key(
        key: str,
        mode: str = "tap",
        hold_ms: int = 35,
        count: int = 1,
    ) -> dict[str, Any]:
        """Send a key or hotkey combo (e.g. 'SPACE', 'F13', 'CTRL+SHIFT+M'). mode: 'tap' | 'hotkey' | 'down' | 'up'."""
        m = mode.strip().lower()
        if m == "hotkey" or ("+" in key and m == "tap"):
            return svc.controller.hotkey(key, hold_ms=hold_ms)
        if m == "down":
            return svc.controller.key_down(key)
        if m == "up":
            return svc.controller.key_up(key)
        return svc.controller.press_key(key, hold_ms=hold_ms, count=count)

    def input_type(text: str, interval_ms: int = 10) -> dict[str, Any]:
        """Type Unicode text into the currently focused window via Win32 SendInput."""
        return svc.controller.type_text(text=text, interval_ms=interval_ms)

    def input_mouse(
        action: str = "click",
        x: Optional[int] = None,
        y: Optional[int] = None,
        button: str = "LMB",
        clicks: int = 1,
        relative: bool = False,
        smooth_steps: int = 1,
        duration_ms: int = 0,
        end_x: Optional[int] = None,
        end_y: Optional[int] = None,
        scroll_clicks: int = 0,
        horizontal: bool = False,
    ) -> dict[str, Any]:
        """Control the mouse: action='move' | 'click' | 'drag' | 'scroll' | 'down' | 'up'."""
        act = action.strip().lower()
        if act == "move":
            if x is None or y is None:
                raise ValueError("move requires x and y.")
            return svc.controller.move_mouse(x, y, relative=relative, smooth_steps=smooth_steps, duration_ms=duration_ms)
        if act == "click":
            return svc.controller.mouse_click(button=button, x=x, y=y, clicks=clicks)
        if act == "drag":
            if x is None or y is None or end_x is None or end_y is None:
                raise ValueError("drag requires x, y, end_x, and end_y.")
            return svc.controller.mouse_drag(x, y, end_x, end_y, button=button, duration_ms=duration_ms or 250)
        if act == "scroll":
            return svc.controller.mouse_scroll(clicks=scroll_clicks, horizontal=horizontal)
        if act == "down":
            return svc.controller.key_down(button)
        if act == "up":
            return svc.controller.key_up(button)
        raise ValueError(f"Unsupported mouse action: {action!r}")

    def focus_window(title_substring: str) -> dict[str, Any]:
        """Bring a visible window whose title contains title_substring to the foreground."""
        return svc.controller.focus_window(title_substring)

    # ------------------------------------------------------------------
    # 3. Watch Screen, Webcam & OBS Sources + Continuous Watcher
    # ------------------------------------------------------------------
    def list_displays_and_webcams(window_filter: str = "") -> dict[str, Any]:
        """List connected monitors, visible windows, and available webcams (OBS sources, DirectShow, VFW)."""
        return svc.list_displays_and_webcams(window_filter=window_filter)

    def watch_screen(
        monitor: int = 0,
        window_title: Optional[str] = None,
        x: Optional[int] = None,
        y: Optional[int] = None,
        width: Optional[int] = None,
        height: Optional[int] = None,
        max_dim: int = 1280,
        image_format: str = "png",
        save: bool = True,
        save_path: Optional[str] = None,
    ) -> _ImageBundle:
        """Capture a screenshot of a monitor (0=primary, -1=all), window, or pixel region and return the live image."""
        region = None
        if None not in (x, y, width, height):
            region = {"x": int(x), "y": int(y), "width": int(width), "height": int(height)}
        cap = svc.vision.capture_screen(
            monitor=monitor,
            region=region,
            window_title=window_title,
            max_dim=max_dim,
            image_format=image_format,
            save=save,
            save_path=save_path,
        )
        return _ImageBundle(cap)

    def watch_webcam(
        device: str = "0",
        obs_source: Optional[str] = None,
        backend: str = "auto",
        max_dim: int = 1280,
        image_format: str = "png",
        save: bool = True,
        save_path: Optional[str] = None,
    ) -> _ImageBundle:
        """Capture a live frame from your webcam (uses OBS webcam source automatically if OBS is connected, or OpenCV/ffmpeg/VFW)."""
        cap = svc.vision.capture_webcam(
            device=device,
            obs_source=obs_source,
            obs_client=svc.obs,
            backend=backend,
            max_dim=max_dim,
            image_format=image_format,
            save=save,
            save_path=save_path,
        )
        return _ImageBundle(cap)

    def watch_obs_source(
        source_name: Optional[str] = None,
        width: int = 1280,
        height: Optional[int] = None,
        image_format: str = "png",
        save: bool = True,
        save_path: Optional[str] = None,
    ) -> _ImageBundle:
        """Capture a live frame directly from any OBS Studio scene, webcam source, browser, or game capture source."""
        cap = svc.capture_obs_source(
            source_name=source_name,
            image_format=image_format,
            width=width,
            height=height,
            save=save,
            save_path=save_path,
        )
        return _ImageBundle(cap)

    def watcher_control(
        action: str = "status",
        target: str = "screen",
        interval_s: float = 1.5,
        change_threshold: float = 0.04,
        monitor: int = 0,
        window_title: Optional[str] = None,
        obs_source: Optional[str] = None,
        webcam_device: str = "0",
        max_dim: int = 960,
        save_on_change: bool = False,
    ) -> Any:
        """Control continuous background visual watcher (motion & scene-change detector): action='start' | 'stop' | 'status' | 'latest'."""
        act = action.strip().lower()
        if act == "start":
            return svc.watcher.start(
                target=target,
                interval_s=interval_s,
                change_threshold=change_threshold,
                monitor=monitor,
                window_title=window_title,
                obs_source=obs_source,
                webcam_device=webcam_device,
                max_dim=max_dim,
                save_on_change=save_on_change,
            )
        if act == "stop":
            return svc.watcher.stop()
        if act == "latest":
            frame = svc.watcher.get_latest_frame()
            if frame is None:
                return {"ok": False, "error": "No watched frame captured yet. Start the watcher first."}
            return _ImageBundle(frame, extra={"watcher_status": svc.watcher.status(event_limit=5)})
        return svc.watcher.status()

    # ------------------------------------------------------------------
    # 4. OBS Studio WebSocket v5 Control
    # ------------------------------------------------------------------
    def obs_connect(
        action: str = "status",
        host: Optional[str] = None,
        port: Optional[int] = None,
        password: Optional[str] = None,
    ) -> dict[str, Any]:
        """Connect, disconnect, or inspect OBS Studio WebSocket v5 status (FPS, dropped frames, stream/record state)."""
        act = action.strip().lower()
        if act == "connect":
            return svc.obs.connect(host=host, port=port, password=password)
        if act == "disconnect":
            svc.obs.disconnect()
            return {"ok": True, "connected": False}
        return svc.obs.get_status()

    def obs_scenes(
        action: str = "list",
        scene_name: Optional[str] = None,
        preview: bool = False,
        studio_mode: Optional[bool] = None,
    ) -> dict[str, Any]:
        """List OBS scenes, switch program/preview scene, toggle studio mode, or trigger studio transition."""
        act = action.strip().lower()
        if act == "list":
            return svc.obs.list_scenes()
        if act == "switch":
            if not scene_name:
                raise ValueError("switch requires scene_name.")
            return svc.obs.set_scene(scene_name, preview=preview)
        if act == "transition":
            return svc.obs.trigger_studio_transition()
        if act == "studio_mode":
            if studio_mode is None:
                return svc.obs.call("GetStudioModeEnabled")
            return svc.obs.set_studio_mode(studio_mode)
        raise ValueError(f"Unsupported obs_scenes action: {action!r}")

    def obs_sources(
        action: str = "list",
        scene_name: Optional[str] = None,
        source_name: Optional[str] = None,
        visible: Optional[bool] = None,
        text: Optional[str] = None,
        url: Optional[str] = None,
        transform: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """Manage OBS scene sources: list, show/hide, move/resize transform, update Text source captions, or update/refresh Browser sources."""
        act = action.strip().lower()
        if act == "list":
            return svc.obs.list_scene_items(scene_name=scene_name)
        if act == "inputs":
            return {"inputs": svc.obs.list_inputs()}
        if act == "set_visible":
            if not source_name or visible is None:
                raise ValueError("set_visible requires source_name and visible.")
            return svc.obs.set_source_visible(source_name=source_name, visible=visible, scene_name=scene_name)
        if act == "set_transform":
            if not source_name or not transform:
                raise ValueError("set_transform requires source_name and transform dict.")
            return svc.obs.set_source_transform(source_name=source_name, transform=transform, scene_name=scene_name)
        if act == "set_text":
            if not source_name or text is None:
                raise ValueError("set_text requires source_name and text.")
            return svc.obs.set_text_source(source_name, text)
        if act == "set_url":
            if not source_name or not url:
                raise ValueError("set_url requires source_name and url.")
            return svc.obs.set_browser_url(source_name, url)
        if act == "refresh_browser":
            if not source_name:
                raise ValueError("refresh_browser requires source_name.")
            return svc.obs.refresh_browser_source(source_name)
        raise ValueError(f"Unsupported obs_sources action: {action!r}")

    def obs_audio(
        action: str = "list",
        input_name: Optional[str] = None,
        muted: Optional[bool] = None,
        volume_db: Optional[float] = None,
        volume_mul: Optional[float] = None,
    ) -> dict[str, Any]:
        """Control OBS audio inputs: action='list' | 'mute' | 'unmute' | 'toggle_mute' | 'set_volume'."""
        act = action.strip().lower()
        if act == "list":
            return {"inputs": svc.obs.list_inputs()}
        if not input_name:
            raise ValueError(f"{act} requires input_name.")
        if act == "mute":
            return svc.obs.set_input_mute(input_name, muted=True)
        if act == "unmute":
            return svc.obs.set_input_mute(input_name, muted=False)
        if act == "toggle_mute":
            return svc.obs.set_input_mute(input_name, muted=muted)
        if act == "set_volume":
            return svc.obs.set_input_volume(input_name, volume_db=volume_db, volume_mul=volume_mul)
        raise ValueError(f"Unsupported obs_audio action: {action!r}")

    def obs_stream_control(
        action: str,
        hotkey_name: Optional[str] = None,
    ) -> dict[str, Any]:
        """Control OBS stream/record/replay/virtual_cam or trigger an OBS hotkey by name."""
        if action.strip().lower() == "hotkey":
            if not hotkey_name:
                raise ValueError("hotkey requires hotkey_name.")
            return svc.obs.trigger_hotkey(hotkey_name)
        return svc.obs.stream_control(action)

    def obs_events(limit: int = 40, since_seq: int = 0) -> dict[str, Any]:
        """Read recent live events pushed by OBS Studio WebSocket v5."""
        events = svc.obs.get_recent_events(limit=limit, since_seq=since_seq)
        return {"count": len(events), "events": events}

    def obs_raw_request(
        request_type: str,
        request_data: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """Send any raw OBS WebSocket v5 request (e.g. 'GetProfileList', 'SetCurrentSceneTransition')."""
        return svc.obs.call(request_type, request_data)

    # ------------------------------------------------------------------
    # 5. Live KeyShow Streaming Overlay & Stream Director Automation
    # ------------------------------------------------------------------
    def overlay_control(
        action: str = "status",
        theme: Optional[str] = None,
        layout: Optional[str] = None,
        chroma_mode: Optional[str] = None,
        scale: Optional[float] = None,
        locked: Optional[bool] = None,
        text: Optional[str] = None,
        duration_s: float = 5.0,
        keys: Optional[list[str]] = None,
        badge: Optional[str] = None,
    ) -> dict[str, Any]:
        """Control the live KeyShow streaming overlay: launch, status, set_theme, set_layout, set_chroma, set_scale, set_locked, banner, highlight_keys, obs_badge, quit."""
        act = action.strip().lower()
        if act == "launch":
            return svc.launch_overlay(chroma_mode=chroma_mode or "transparent")
        if act == "status":
            return svc.overlay.send("status")
        if act == "set_theme":
            return svc.overlay.send("set_theme", theme=theme)
        if act == "set_layout":
            return svc.overlay.send("set_layout", layout=layout)
        if act == "set_chroma":
            return svc.overlay.send("set_chroma", mode=chroma_mode)
        if act == "set_scale":
            return svc.overlay.send("set_scale", scale=scale)
        if act == "set_locked":
            return svc.overlay.send("set_locked", locked=locked)
        if act == "banner":
            return svc.overlay.send("banner", text=text or "", duration_s=duration_s)
        if act == "highlight_keys":
            return svc.overlay.send("highlight_keys", keys=keys or [], duration_s=duration_s)
        if act == "obs_badge":
            return svc.overlay.send("obs_badge", badge=badge or "")
        if act == "quit":
            return svc.overlay.send("quit")
        raise ValueError(f"Unsupported overlay_control action: {action!r}")

    def stream_trigger(
        action: str = "list",
        trigger_id: Optional[str] = None,
        combo: Optional[str] = None,
        trigger_action: str = "log_only",
        params: Optional[dict[str, Any]] = None,
        cooldown_s: float = 0.5,
        description: str = "",
    ) -> dict[str, Any]:
        """Bind global keyboard/mouse hotkeys to OBS or Overlay actions (or AI co-host cues): action='list' | 'bind' | 'unbind'."""
        act = action.strip().lower()
        if act == "list":
            return svc.list_stream_triggers()
        if act == "bind":
            if not trigger_id or not combo:
                raise ValueError("bind requires trigger_id and combo (e.g. 'CTRL+SHIFT+F13').")
            return svc.bind_stream_trigger(
                trigger_id=trigger_id,
                combo=combo,
                action=trigger_action,
                params=params,
                cooldown_s=cooldown_s,
                description=description,
            )
        if act == "unbind":
            if not trigger_id:
                raise ValueError("unbind requires trigger_id.")
            return svc.unbind_stream_trigger(trigger_id)
        raise ValueError(f"Unsupported stream_trigger action: {action!r}")

    def stream_scene_sync(
        action: str = "get",
        mapping: Optional[dict[str, dict[str, Any]]] = None,
    ) -> dict[str, Any]:
        """Auto-sync KeyShow overlay layout/theme/chroma/banner when OBS switches scenes: action='get' | 'set'."""
        if action.strip().lower() == "set":
            return svc.set_scene_layout_sync(mapping or {})
        return svc.get_scene_layout_sync()

    tools: list[tuple[str, str, Callable[..., Any]]] = [
        ("input_state", input_state.__doc__ or "", input_state),
        ("input_events", input_events.__doc__ or "", input_events),
        ("input_metrics", input_metrics.__doc__ or "", input_metrics),
        ("input_safety", input_safety.__doc__ or "", input_safety),
        ("input_key", input_key.__doc__ or "", input_key),
        ("input_type", input_type.__doc__ or "", input_type),
        ("input_mouse", input_mouse.__doc__ or "", input_mouse),
        ("focus_window", focus_window.__doc__ or "", focus_window),
        ("list_displays_and_webcams", list_displays_and_webcams.__doc__ or "", list_displays_and_webcams),
        ("watch_screen", watch_screen.__doc__ or "", watch_screen),
        ("watch_webcam", watch_webcam.__doc__ or "", watch_webcam),
        ("watch_obs_source", watch_obs_source.__doc__ or "", watch_obs_source),
        ("watcher_control", watcher_control.__doc__ or "", watcher_control),
        ("obs_connect", obs_connect.__doc__ or "", obs_connect),
        ("obs_scenes", obs_scenes.__doc__ or "", obs_scenes),
        ("obs_sources", obs_sources.__doc__ or "", obs_sources),
        ("obs_audio", obs_audio.__doc__ or "", obs_audio),
        ("obs_stream_control", obs_stream_control.__doc__ or "", obs_stream_control),
        ("obs_events", obs_events.__doc__ or "", obs_events),
        ("obs_raw_request", obs_raw_request.__doc__ or "", obs_raw_request),
        ("overlay_control", overlay_control.__doc__ or "", overlay_control),
        ("stream_trigger", stream_trigger.__doc__ or "", stream_trigger),
        ("stream_scene_sync", stream_scene_sync.__doc__ or "", stream_scene_sync),
    ]
    return tools


# ----------------------------------------------------------------------
# FastMCP Server Factory (when `mcp` SDK is installed)
# ----------------------------------------------------------------------

def create_fastmcp_server(svc: KeyShowMCPService | None = None):
    from mcp.server.fastmcp import FastMCP, Image  # type: ignore

    service = svc or KeyShowMCPService()
    mcp = FastMCP("KeyShowMCP", instructions=SERVER_INSTRUCTIONS)

    for name, doc, fn in build_tool_registry(service):
        def _make_wrapper(func: Callable[..., Any], tool_name: str, tool_doc: str):
            def _wrapped(*args, **kwargs):
                try:
                    res = func(*args, **kwargs)
                    if isinstance(res, _ImageBundle):
                        fmt = "jpeg" if "jpeg" in res.capture.mime_type else "png"
                        meta = res.capture.to_metadata(include_base64=False)
                        if res.extra:
                            meta.update(res.extra)
                        return [
                            json.dumps(meta, indent=2),
                            Image(data=res.capture.image_bytes, format=fmt),
                        ]
                    return json.dumps(res, indent=2)
                except Exception as exc:
                    return json.dumps({"ok": False, "error": str(exc)}, indent=2)

            resolved_hints: dict[str, Any] = {}
            try:
                resolved_hints = get_type_hints(func)
            except Exception:
                resolved_hints = dict(getattr(func, "__annotations__", {}))
            resolved_hints.pop("return", None)

            orig_sig = inspect.signature(func)
            resolved_params = [
                p.replace(annotation=resolved_hints.get(pname, p.annotation))
                for pname, p in orig_sig.parameters.items()
            ]
            _wrapped.__name__ = tool_name
            _wrapped.__doc__ = tool_doc
            _wrapped.__signature__ = orig_sig.replace(
                parameters=resolved_params,
                return_annotation=inspect.Signature.empty,
            )
            _wrapped.__annotations__ = resolved_hints
            return _wrapped

        mcp.tool(name=name, description=doc)(_make_wrapper(fn, name, doc))

    return mcp, service


# ----------------------------------------------------------------------
# Built-in Zero-Dependency MCP JSON-RPC 2.0 Stdio Server Fallback
# ----------------------------------------------------------------------

def _annotation_to_json_type(ann: Any) -> str:
    s = str(ann)
    if "bool" in s:
        return "boolean"
    if "int" in s and "float" not in s:
        return "integer"
    if "float" in s:
        return "number"
    if "list" in s or "List" in s:
        return "array"
    if "dict" in s or "Dict" in s:
        return "object"
    return "string"


def _tool_input_schema(fn: Callable[..., Any]) -> dict[str, Any]:
    sig = inspect.signature(fn)
    props: dict[str, Any] = {}
    required: list[str] = []
    for pname, param in sig.parameters.items():
        props[pname] = {"type": _annotation_to_json_type(param.annotation)}
        if param.default is inspect.Parameter.empty:
            required.append(pname)
    schema: dict[str, Any] = {"type": "object", "properties": props}
    if required:
        schema["required"] = required
    return schema


class StdioMCPFallbackServer:
    """Pure-stdlib MCP JSON-RPC 2.0 server over stdio (works even without `pip install mcp`)."""

    PROTOCOL_VERSION = "2024-11-05"

    def __init__(self, service: KeyShowMCPService | None = None) -> None:
        self.service = service or KeyShowMCPService()
        self._tools: dict[str, tuple[str, Callable[..., Any]]] = {
            name: (doc, fn) for name, doc, fn in build_tool_registry(self.service)
        }

    def handle_request(self, msg: dict[str, Any]) -> dict[str, Any] | None:
        method = msg.get("method")
        req_id = msg.get("id")
        params = msg.get("params") or {}

        if method == "notifications/initialized":
            return None
        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}
        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": self.PROTOCOL_VERSION,
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": {"name": "KeyShowMCP", "version": __version__},
                    "instructions": SERVER_INSTRUCTIONS,
                },
            }
        if method == "tools/list":
            tools_out = [
                {
                    "name": name,
                    "description": doc,
                    "inputSchema": _tool_input_schema(fn),
                }
                for name, (doc, fn) in self._tools.items()
            ]
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools_out}}
        if method == "tools/call":
            tname = params.get("name")
            args = params.get("arguments") or {}
            if tname not in self._tools:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Unknown tool: {tname}"},
                }
            _doc, fn = self._tools[tname]
            try:
                res = fn(**args)
                if isinstance(res, _ImageBundle):
                    meta = res.capture.to_metadata(include_base64=False)
                    if res.extra:
                        meta.update(res.extra)
                    content = [
                        {"type": "text", "text": json.dumps(meta, indent=2)},
                        {
                            "type": "image",
                            "data": base64.b64encode(res.capture.image_bytes).decode("ascii"),
                            "mimeType": res.capture.mime_type,
                        },
                    ]
                else:
                    content = [{"type": "text", "text": json.dumps(res, indent=2)}]
                return {"jsonrpc": "2.0", "id": req_id, "result": {"content": content, "isError": False}}
            except Exception as exc:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps({"ok": False, "error": str(exc)}, indent=2)}],
                        "isError": True,
                    },
                }

        if req_id is None:
            return None
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }

    def run_stdio(self, stdin=None, stdout=None) -> None:
        in_stream = stdin or sys.stdin
        out_stream = stdout or sys.stdout
        try:
            for line in in_stream:
                line = line.strip()
                if not line:
                    continue
                try:
                    msg = json.loads(line)
                except json.JSONDecodeError as exc:
                    err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
                    out_stream.write(json.dumps(err) + "\n")
                    out_stream.flush()
                    continue
                resp = self.handle_request(msg)
                if resp is not None:
                    out_stream.write(json.dumps(resp) + "\n")
                    out_stream.flush()
        finally:
            self.service.shutdown()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="KeyShow MCP Server (Input Hook + Vision + OBS Studio)")
    parser.add_argument("--transport", choices=["stdio", "streamable-http"], default="stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8095)
    parser.add_argument("--obs-host", default=None)
    parser.add_argument("--obs-port", type=int, default=None)
    parser.add_argument("--obs-password", default=None)
    parser.add_argument("--safe-mode", action="store_true", help="Start with input injection disarmed")
    parser.add_argument("--fallback-stdio", action="store_true", help="Force built-in zero-dependency MCP stdio server")
    args = parser.parse_args(argv)

    svc = KeyShowMCPService(
        armed=False if args.safe_mode else None,
        obs_host=args.obs_host,
        obs_port=args.obs_port,
        obs_password=args.obs_password,
    )

    if args.fallback_stdio:
        StdioMCPFallbackServer(svc).run_stdio()
        return

    try:
        mcp, _ = create_fastmcp_server(svc)
    except ImportError:
        if args.transport == "streamable-http":
            raise RuntimeError("`mcp` package is required for streamable-http transport (pip install mcp).")
        StdioMCPFallbackServer(svc).run_stdio()
        return

    try:
        if args.transport == "streamable-http":
            mcp.settings.host = args.host
            mcp.settings.port = args.port
            mcp.run(transport="streamable-http")
        else:
            mcp.run()
    finally:
        svc.shutdown()


if __name__ == "__main__":
    main()
