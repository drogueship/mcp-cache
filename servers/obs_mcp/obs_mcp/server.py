"""Vanilla OBS MCP Server — OBS Studio WebSocket v5 MCP with Toggleable Source Peeks.

No OS input hooks, no keyboard/mouse injection, cross-platform pure Python.
Supports:
  - stdio (default):   python -m obs_mcp.server
  - streamable-http:   python -m obs_mcp.server --transport streamable-http --port 8096
  - zero-dep stdio:    automatically falls back to pure-stdlib JSON-RPC 2.0 if `mcp` is not installed
"""

from __future__ import annotations

import argparse
import base64
import inspect
import json
from pathlib import Path
import sys
import time
from typing import Any, Callable, Optional, get_type_hints

from . import __version__
from .client import OBSClient


SERVER_INSTRUCTIONS = (
    "Vanilla OBS MCP: pure OBS Studio WebSocket v5 streaming and production control "
    "(no OS input hooks or keyboard/mouse injection, cross-platform pure Python) with toggleable OBS source peeks. "
    "Use obs_connect to connect/check stream health or toggle allow_peeks on/off, obs_peek to view any "
    "OBS scene/game/webcam source when peeks are enabled, obs_scenes & obs_transitions for scene switching "
    "and Studio Mode, obs_sources & obs_filters for overlays/text/browser/filter control, "
    "obs_audio for the audio mixer, obs_media for video/audio playback, obs_stream for live/recording/"
    "replay/captions, and obs_macro to run multi-step streaming routines."
)


class _PeekImageResult:
    """Wrapper for returning both text metadata and an MCP Image block."""

    def __init__(self, metadata: dict[str, Any], image_bytes: bytes, mime_type: str) -> None:
        self.metadata = metadata
        self.image_bytes = image_bytes
        self.mime_type = mime_type


def build_tool_registry(obs: OBSClient) -> list[tuple[str, str, Callable[..., Any]]]:
    """Register all 14 vanilla OBS streaming tools bound to an OBSClient."""

    def obs_connect(
        action: str = "status",
        host: Optional[str] = None,
        port: Optional[int] = None,
        password: Optional[str] = None,
        allow_peeks: Optional[bool] = None,
    ) -> dict[str, Any]:
        """Connect, disconnect, check full OBS Studio status, or toggle source peeks on/off (action='status' | 'connect' | 'disconnect' | 'set_peeks')."""
        act = action.strip().lower()
        if act == "connect":
            if allow_peeks is not None:
                obs.set_allow_peeks(allow_peeks)
            return obs.connect(host=host, port=port, password=password)
        if act == "disconnect":
            obs.disconnect()
            return {"ok": True, "connected": False}
        if act == "set_peeks":
            if allow_peeks is None:
                raise ValueError("set_peeks requires allow_peeks (true/false).")
            return obs.set_allow_peeks(allow_peeks)
        return obs.get_status()

    def obs_scenes(
        action: str = "list",
        scene_name: Optional[str] = None,
        preview: bool = False,
        studio_mode: Optional[bool] = None,
    ) -> dict[str, Any]:
        """Manage OBS scenes & Studio Mode: action='list' | 'switch' | 'create' | 'remove' | 'studio_mode' | 'transition'."""
        act = action.strip().lower()
        if act == "list":
            return obs.list_scenes()
        if act == "switch":
            if not scene_name:
                raise ValueError("switch requires scene_name.")
            return obs.set_scene(scene_name, preview=preview)
        if act == "create":
            if not scene_name:
                raise ValueError("create requires scene_name.")
            return obs.create_scene(scene_name)
        if act == "remove":
            if not scene_name:
                raise ValueError("remove requires scene_name.")
            return obs.remove_scene(scene_name)
        if act == "transition":
            return obs.trigger_studio_transition()
        if act == "studio_mode":
            if studio_mode is None:
                return obs.call("GetStudioModeEnabled")
            return obs.set_studio_mode(studio_mode)
        raise ValueError(f"Unsupported obs_scenes action: {action!r}")

    def obs_transitions(
        action: str = "list",
        transition_name: Optional[str] = None,
        duration_ms: Optional[int] = None,
    ) -> dict[str, Any]:
        """List OBS scene transitions or set the active transition and duration in milliseconds: action='list' | 'set'."""
        act = action.strip().lower()
        if act == "list":
            return obs.list_transitions()
        if act == "set":
            return obs.set_transition(transition_name=transition_name, duration_ms=duration_ms)
        raise ValueError(f"Unsupported obs_transitions action: {action!r}")

    def obs_sources(
        action: str = "list",
        scene_name: Optional[str] = None,
        source_name: Optional[str] = None,
        visible: Optional[bool] = None,
        locked: Optional[bool] = None,
        text: Optional[str] = None,
        url: Optional[str] = None,
        transform: Optional[dict[str, Any]] = None,
        settings: Optional[dict[str, Any]] = None,
        overlay: bool = True,
    ) -> dict[str, Any]:
        """Manage OBS scene items & inputs: list, inputs, set_visible, set_locked, get_transform, set_transform, get_settings, set_settings, set_text, set_url, refresh_browser."""
        act = action.strip().lower()
        if act == "list":
            return obs.list_scene_items(scene_name=scene_name)
        if act == "inputs":
            return {"inputs": obs.list_inputs()}
        if not source_name:
            raise ValueError(f"{act} requires source_name.")
        if act == "set_visible":
            if visible is None:
                raise ValueError("set_visible requires visible (true/false).")
            return obs.set_source_visible(source_name, visible=visible, scene_name=scene_name)
        if act == "set_locked":
            if locked is None:
                raise ValueError("set_locked requires locked (true/false).")
            return obs.set_source_locked(source_name, locked=locked, scene_name=scene_name)
        if act == "get_transform":
            return obs.get_source_transform(source_name, scene_name=scene_name)
        if act == "set_transform":
            if not transform:
                raise ValueError("set_transform requires transform dict.")
            return obs.set_source_transform(source_name, transform=transform, scene_name=scene_name)
        if act == "get_settings":
            return obs.get_input_settings(source_name)
        if act == "set_settings":
            if settings is None:
                raise ValueError("set_settings requires settings dict.")
            return obs.set_input_settings(source_name, settings=settings, overlay=overlay)
        if act == "set_text":
            if text is None:
                raise ValueError("set_text requires text.")
            return obs.set_text_source(source_name, text)
        if act == "set_url":
            if url is None:
                raise ValueError("set_url requires url.")
            return obs.set_browser_url(source_name, url)
        if act == "refresh_browser":
            return obs.refresh_browser_source(source_name)
        raise ValueError(f"Unsupported obs_sources action: {action!r}")

    def obs_filters(
        action: str = "list",
        source_name: Optional[str] = None,
        filter_name: Optional[str] = None,
        enabled: Optional[bool] = None,
    ) -> dict[str, Any]:
        """List or toggle OBS filters on a source or scene: action='list' | 'set_enabled'."""
        if not source_name:
            raise ValueError("obs_filters requires source_name.")
        act = action.strip().lower()
        if act == "list":
            return obs.list_source_filters(source_name)
        if act == "set_enabled":
            if not filter_name or enabled is None:
                raise ValueError("set_enabled requires filter_name and enabled.")
            return obs.set_source_filter_enabled(source_name, filter_name, enabled)
        raise ValueError(f"Unsupported obs_filters action: {action!r}")

    def obs_audio(
        action: str = "mixer",
        input_name: Optional[str] = None,
        muted: Optional[bool] = None,
        volume_db: Optional[float] = None,
        volume_mul: Optional[float] = None,
        balance: Optional[float] = None,
        offset_ms: Optional[int] = None,
        monitor_type: Optional[str] = None,
    ) -> dict[str, Any]:
        """Control OBS audio mixer: action='mixer' | 'mute' | 'unmute' | 'toggle_mute' | 'set_volume' | 'set_balance' | 'set_sync_offset' | 'set_monitor'."""
        act = action.strip().lower()
        if act in ("mixer", "list"):
            return {"audio_inputs": obs.get_audio_mixer()}
        if not input_name:
            raise ValueError(f"{act} requires input_name.")
        if act == "mute":
            return obs.set_input_mute(input_name, muted=True)
        if act == "unmute":
            return obs.set_input_mute(input_name, muted=False)
        if act == "toggle_mute":
            return obs.set_input_mute(input_name, muted=muted)
        if act == "set_volume":
            return obs.set_input_volume(input_name, volume_db=volume_db, volume_mul=volume_mul)
        if act == "set_balance":
            if balance is None:
                raise ValueError("set_balance requires balance (0.0..1.0).")
            return obs.set_audio_balance(input_name, balance)
        if act == "set_sync_offset":
            if offset_ms is None:
                raise ValueError("set_sync_offset requires offset_ms.")
            return obs.set_audio_sync_offset(input_name, offset_ms)
        if act == "set_monitor":
            if not monitor_type:
                raise ValueError("set_monitor requires monitor_type ('none' | 'monitor_only' | 'monitor_and_output').")
            return obs.set_audio_monitor_type(input_name, monitor_type)
        raise ValueError(f"Unsupported obs_audio action: {action!r}")

    def obs_media(
        input_name: str,
        action: str = "status",
        cursor_ms: Optional[int] = None,
    ) -> dict[str, Any]:
        """Control OBS media sources (intros, stingers, music): action='status' | 'play' | 'pause' | 'stop' | 'restart' | 'next' | 'previous' | 'seek'."""
        act = action.strip().lower()
        if act == "status":
            return obs.get_media_status(input_name)
        if act == "seek":
            if cursor_ms is None:
                raise ValueError("seek requires cursor_ms.")
            return obs.set_media_cursor(input_name, cursor_ms)
        return obs.media_control(input_name, act)

    def obs_stream(
        action: str,
        caption_text: Optional[str] = None,
    ) -> dict[str, Any]:
        """Control OBS streaming, recording, replay buffer, virtual cam, or send live CEA-608 stream captions (action='caption')."""
        act = action.strip().lower()
        if act == "caption":
            if caption_text is None:
                raise ValueError("caption requires caption_text.")
            return obs.send_stream_caption(caption_text)
        return obs.stream_control(act)

    def obs_profiles(
        action: str = "list",
        profile_name: Optional[str] = None,
        collection_name: Optional[str] = None,
    ) -> dict[str, Any]:
        """List or switch OBS profiles and scene collections: action='list' | 'set_profile' | 'set_collection'."""
        act = action.strip().lower()
        if act == "list":
            return {
                "profiles": obs.list_profiles(),
                "scene_collections": obs.list_scene_collections(),
            }
        if act == "set_profile":
            if not profile_name:
                raise ValueError("set_profile requires profile_name.")
            return obs.set_profile(profile_name)
        if act == "set_collection":
            if not collection_name:
                raise ValueError("set_collection requires collection_name.")
            return obs.set_scene_collection(collection_name)
        raise ValueError(f"Unsupported obs_profiles action: {action!r}")

    def obs_hotkeys(
        action: str = "list",
        hotkey_name: Optional[str] = None,
    ) -> dict[str, Any]:
        """List available OBS hotkeys or trigger one by name: action='list' | 'trigger'."""
        act = action.strip().lower()
        if act == "list":
            keys = obs.list_hotkeys()
            return {"count": len(keys), "hotkeys": keys}
        if act == "trigger":
            if not hotkey_name:
                raise ValueError("trigger requires hotkey_name.")
            return obs.trigger_hotkey(hotkey_name)
        raise ValueError(f"Unsupported obs_hotkeys action: {action!r}")

    def obs_macro(steps: list[dict[str, Any]]) -> dict[str, Any]:
        """Run a multi-step OBS streaming routine (scene, transition, source_visible, filter, text, mute, volume, media, stream, caption, hotkey, wait)."""
        return obs.run_macro(steps)

    def obs_events(limit: int = 40, since_seq: int = 0) -> dict[str, Any]:
        """Read recent live events pushed by OBS Studio WebSocket v5 (scene changes, stream/record state, mute changes)."""
        events = obs.get_recent_events(limit=limit, since_seq=since_seq)
        return {"count": len(events), "events": events}

    def obs_peek(
        source_name: Optional[str] = None,
        width: int = 1280,
        height: Optional[int] = None,
        image_format: str = "png",
        quality: int = 85,
        save_path: Optional[str] = None,
    ) -> _PeekImageResult:
        """Peek at a live frame from any OBS scene, game capture, or webcam source (can be toggled on/off via obs_connect action='set_peeks')."""
        shot = obs.get_source_peek(
            source_name=source_name,
            image_format=image_format,
            width=width,
            height=height,
            quality=quality,
        )
        saved_to = None
        if save_path:
            out = Path(save_path)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(shot["bytes"])
            saved_to = str(out)
        meta = {
            "source": shot["source"],
            "mime_type": shot["mime_type"],
            "size_bytes": shot["size_bytes"],
            "filepath": saved_to,
            "timestamp": round(time.time(), 3),
        }
        return _PeekImageResult(meta, shot["bytes"], shot["mime_type"])

    def obs_raw_request(
        request_type: str,
        request_data: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """Invoke any OBS WebSocket v5 request directly (screenshot RPCs honor the allow_peeks toggle)."""
        return obs.call(request_type, request_data)

    return [
        ("obs_connect", obs_connect.__doc__ or "", obs_connect),
        ("obs_peek", obs_peek.__doc__ or "", obs_peek),
        ("obs_scenes", obs_scenes.__doc__ or "", obs_scenes),
        ("obs_transitions", obs_transitions.__doc__ or "", obs_transitions),
        ("obs_sources", obs_sources.__doc__ or "", obs_sources),
        ("obs_filters", obs_filters.__doc__ or "", obs_filters),
        ("obs_audio", obs_audio.__doc__ or "", obs_audio),
        ("obs_media", obs_media.__doc__ or "", obs_media),
        ("obs_stream", obs_stream.__doc__ or "", obs_stream),
        ("obs_profiles", obs_profiles.__doc__ or "", obs_profiles),
        ("obs_hotkeys", obs_hotkeys.__doc__ or "", obs_hotkeys),
        ("obs_macro", obs_macro.__doc__ or "", obs_macro),
        ("obs_events", obs_events.__doc__ or "", obs_events),
        ("obs_raw_request", obs_raw_request.__doc__ or "", obs_raw_request),
    ]


# ----------------------------------------------------------------------
# FastMCP Server Factory
# ----------------------------------------------------------------------

def create_fastmcp_server(obs: OBSClient | None = None):
    from mcp.server.fastmcp import FastMCP, Image  # type: ignore

    client = obs or OBSClient()
    mcp = FastMCP("VanillaOBSMCP", instructions=SERVER_INSTRUCTIONS)

    for name, doc, fn in build_tool_registry(client):
        def _make_wrapper(func: Callable[..., Any], tool_name: str, tool_doc: str):
            def _wrapped(*args, **kwargs):
                try:
                    res = func(*args, **kwargs)
                    if isinstance(res, _PeekImageResult):
                        fmt = "jpeg" if "jpeg" in res.mime_type else "png"
                        return [
                            json.dumps(res.metadata, indent=2),
                            Image(data=res.image_bytes, format=fmt),
                        ]
                    return json.dumps(res, indent=2)
                except Exception as exc:
                    return json.dumps({"ok": False, "error": str(exc)}, indent=2)

            resolved_hints = get_type_hints(func)
            sig = inspect.signature(func)
            resolved_params = [
                param.replace(annotation=resolved_hints.get(pname, param.annotation))
                for pname, param in sig.parameters.items()
            ]
            _wrapped.__name__ = tool_name
            _wrapped.__doc__ = tool_doc
            _wrapped.__signature__ = sig.replace(
                parameters=resolved_params,
                return_annotation=inspect.Signature.empty,
            )
            _wrapped.__annotations__ = {
                k: v for k, v in resolved_hints.items() if k != "return"
            }
            return _wrapped

        mcp.tool(name=name, description=doc)(_make_wrapper(fn, name, doc))

    return mcp, client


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
    """Pure-stdlib MCP JSON-RPC 2.0 server over stdio."""

    PROTOCOL_VERSION = "2024-11-05"

    def __init__(self, obs: OBSClient | None = None) -> None:
        self.obs = obs or OBSClient()
        self._tools: dict[str, tuple[str, Callable[..., Any]]] = {
            name: (doc, fn) for name, doc, fn in build_tool_registry(self.obs)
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
                    "serverInfo": {"name": "VanillaOBSMCP", "version": __version__},
                    "instructions": SERVER_INSTRUCTIONS,
                },
            }
        if method == "tools/list":
            tools_out = [
                {"name": name, "description": doc, "inputSchema": _tool_input_schema(fn)}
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
                if isinstance(res, _PeekImageResult):
                    content = [
                        {"type": "text", "text": json.dumps(res.metadata, indent=2)},
                        {
                            "type": "image",
                            "data": base64.b64encode(res.image_bytes).decode("ascii"),
                            "mimeType": res.mime_type,
                        },
                    ]
                else:
                    content = [{"type": "text", "text": json.dumps(res, indent=2)}]
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": content,
                        "isError": False,
                    },
                }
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
            self.obs.disconnect()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Vanilla OBS MCP Server (OBS WebSocket v5, no input hooks, toggleable peeks)")
    parser.add_argument("--transport", choices=["stdio", "streamable-http"], default="stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8096)
    parser.add_argument("--obs-host", default=None)
    parser.add_argument("--obs-port", type=int, default=None)
    parser.add_argument("--obs-password", default=None)
    parser.add_argument("--no-peeks", action="store_true", help="Start with OBS source peeks turned off (toggleable at runtime)")
    parser.add_argument("--fallback-stdio", action="store_true", help="Force built-in zero-dependency stdio server")
    args = parser.parse_args(argv)

    obs = OBSClient(
        host=args.obs_host,
        port=args.obs_port,
        password=args.obs_password,
        allow_peeks=False if args.no_peeks else None,
    )

    if args.fallback_stdio:
        StdioMCPFallbackServer(obs).run_stdio()
        return

    try:
        mcp, _ = create_fastmcp_server(obs)
    except ImportError:
        if args.transport == "streamable-http":
            raise RuntimeError("`mcp` package is required for streamable-http transport (pip install mcp).")
        StdioMCPFallbackServer(obs).run_stdio()
        return

    try:
        if args.transport == "streamable-http":
            mcp.settings.host = args.host
            mcp.settings.port = args.port
            mcp.run(transport="streamable-http")
        else:
            mcp.run()
    finally:
        obs.disconnect()


if __name__ == "__main__":
    main()
