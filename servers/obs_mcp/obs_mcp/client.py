"""Pure-Python OBS Studio WebSocket v5 client for vanilla obs_mcp.

Pure-Python OBS Studio WebSocket v5 client streamlined for pure
streaming & broadcast control:
  - Zero external dependencies (RFC 6455 WebSocket + SHA-256 challenge/salt auth)
  - Cross-platform (Windows, Linux, macOS — no Win32 hooks or ctypes)
  - Privacy-first: blocks GetSourceScreenshot / SaveSourceScreenshot RPCs so
    the LLM never peeks at your screen or webcam
  - Full streaming feature set: scenes, transitions, Studio Mode, sources,
    filters, audio mixer, media playback, live CEA-608 stream captions,
    profiles/collections, hotkeys, events, and multi-step streaming macros.
"""

from __future__ import annotations

import base64
from collections import deque
import hashlib
import json
import os
import socket
import struct
import threading
import time
from typing import Any, Callable
import uuid


_WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

# OBS WebSocket v5 OpCodes
OP_HELLO = 0
OP_IDENTIFY = 1
OP_IDENTIFIED = 2
OP_REIDENTIFY = 3
OP_EVENT = 5
OP_REQUEST = 6
OP_REQUEST_RESPONSE = 7
OP_REQUEST_BATCH = 8
OP_REQUEST_BATCH_RESPONSE = 9

# OBS RPCs gated by the runtime `allow_peeks` toggle
PEEK_REQUESTS: frozenset[str] = frozenset({
    "GetSourceScreenshot",
    "SaveSourceScreenshot",
})


class OBSWebSocketError(RuntimeError):
    """Raised when OBS WebSocket transport, auth, privacy policy, or RPC fails."""


def compute_obs_auth(password: str, salt: str, challenge: str) -> str:
    """Compute OBS WebSocket v5 SHA-256 authentication response string."""
    secret_hash = hashlib.sha256((password + salt).encode("utf-8")).digest()
    secret_b64 = base64.b64encode(secret_hash).decode("ascii")
    auth_hash = hashlib.sha256((secret_b64 + challenge).encode("utf-8")).digest()
    return base64.b64encode(auth_hash).decode("ascii")


def _recv_exact(sock: socket.socket, n: int) -> bytes:
    chunks = bytearray()
    while len(chunks) < n:
        chunk = sock.recv(n - len(chunks))
        if not chunk:
            raise EOFError("WebSocket connection closed by peer.")
        chunks.extend(chunk)
    return bytes(chunks)


def encode_ws_frame(payload: bytes, opcode: int = 0x1, mask: bool = True) -> bytes:
    """Encode an RFC 6455 WebSocket frame (client frames are masked)."""
    header = bytearray()
    header.append(0x80 | (opcode & 0x0F))
    length = len(payload)
    mask_bit = 0x80 if mask else 0x00
    if length < 126:
        header.append(mask_bit | length)
    elif length < 65536:
        header.append(mask_bit | 126)
        header.extend(struct.pack("!H", length))
    else:
        header.append(mask_bit | 127)
        header.extend(struct.pack("!Q", length))

    if mask:
        mask_key = os.urandom(4)
        header.extend(mask_key)
        masked = bytes(b ^ mask_key[i & 3] for i, b in enumerate(payload))
        return bytes(header) + masked
    return bytes(header) + payload


def read_ws_frame(sock: socket.socket) -> tuple[bool, int, bytes]:
    """Read a single RFC 6455 frame and return (fin, opcode, unmasked_payload)."""
    b0, b1 = _recv_exact(sock, 2)
    fin = bool(b0 & 0x80)
    opcode = b0 & 0x0F
    is_masked = bool(b1 & 0x80)
    length = b1 & 0x7F
    if length == 126:
        length = struct.unpack("!H", _recv_exact(sock, 2))[0]
    elif length == 127:
        length = struct.unpack("!Q", _recv_exact(sock, 8))[0]

    mask_key = _recv_exact(sock, 4) if is_masked else None
    payload = _recv_exact(sock, length) if length else b""
    if mask_key is not None and payload:
        payload = bytes(b ^ mask_key[i & 3] for i, b in enumerate(payload))
    return fin, opcode, payload


class _PendingRequest:
    def __init__(self) -> None:
        self.event = threading.Event()
        self.response: dict[str, Any] | None = None
        self.error: Exception | None = None


class OBSClient:
    """Thread-safe, privacy-first OBS Studio WebSocket v5 client."""

    def __init__(
        self,
        host: str | None = None,
        port: int | None = None,
        password: str | None = None,
        timeout: float = 8.0,
        max_events: int = 300,
        allow_peeks: bool | None = None,
    ) -> None:
        self.host = host or os.environ.get("OBS_WS_HOST", "127.0.0.1")
        self.port = int(port or os.environ.get("OBS_WS_PORT", "4455"))
        self.password = password if password is not None else os.environ.get("OBS_WS_PASSWORD", "")
        self.timeout = float(timeout)
        if allow_peeks is None:
            env_peek = os.environ.get("OBS_MCP_ALLOW_PEEKS", "1").strip().lower()
            allow_peeks = env_peek not in ("0", "false", "no", "off")
        self._allow_peeks = bool(allow_peeks)

        self._sock: socket.socket | None = None
        self._send_lock = threading.Lock()
        self._state_lock = threading.Lock()
        self._pending: dict[str, _PendingRequest] = {}
        self._events: deque[dict[str, Any]] = deque(maxlen=max_events)
        self._event_listeners: list[Callable[[str, dict[str, Any]], None]] = []
        self._reader_thread: threading.Thread | None = None
        self._connected = False
        self._hello_info: dict[str, Any] = {}
        self._last_error: str | None = None
        self._event_seq = 0

    @property
    def connected(self) -> bool:
        with self._state_lock:
            return self._connected and self._sock is not None

    @property
    def allow_peeks(self) -> bool:
        with self._state_lock:
            return self._allow_peeks

    def set_allow_peeks(self, enabled: bool) -> dict[str, Any]:
        with self._state_lock:
            self._allow_peeks = bool(enabled)
        return {"ok": True, "allow_peeks": bool(enabled)}

    def add_event_listener(self, callback: Callable[[str, dict[str, Any]], None]) -> None:
        self._event_listeners.append(callback)

    # ------------------------------------------------------------------
    # Transport & Handshake
    # ------------------------------------------------------------------
    def _ws_handshake(self, sock: socket.socket, host: str, port: int) -> None:
        ws_key = base64.b64encode(os.urandom(16)).decode("ascii")
        expected_accept = base64.b64encode(
            hashlib.sha1((ws_key + _WS_GUID).encode("ascii")).digest()
        ).decode("ascii")
        req = (
            f"GET / HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {ws_key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n"
            f"User-Agent: VanillaOBSMCP/0.2\r\n\r\n"
        ).encode("ascii")
        sock.sendall(req)

        # Read byte-by-byte until end of HTTP headers so we never over-read
        # into an immediately coalesced OBS Hello WebSocket frame.
        resp = bytearray()
        while not resp.endswith(b"\r\n\r\n"):
            chunk = sock.recv(1)
            if not chunk:
                raise OBSWebSocketError("OBS closed connection during WebSocket handshake.")
            resp.extend(chunk)
            if len(resp) > 65536:
                raise OBSWebSocketError("OBS WebSocket handshake header too large.")

        header_bytes = bytes(resp[:-4])
        lines = header_bytes.decode("latin-1", errors="replace").split("\r\n")
        if not lines or "101" not in lines[0]:
            raise OBSWebSocketError(f"Unexpected OBS handshake response: {lines[0] if lines else 'empty'}")

        headers: dict[str, str] = {}
        for line in lines[1:]:
            if ":" in line:
                k, v = line.split(":", 1)
                headers[k.strip().lower()] = v.strip()

        if headers.get("sec-websocket-accept") != expected_accept:
            raise OBSWebSocketError("Invalid Sec-WebSocket-Accept header from OBS.")

    def _send_json_locked(self, sock: socket.socket, obj: dict[str, Any]) -> None:
        payload = json.dumps(obj, separators=(",", ":")).encode("utf-8")
        sock.sendall(encode_ws_frame(payload, opcode=0x1, mask=True))

    def _read_message_sync(self, sock: socket.socket) -> dict[str, Any]:
        buf = bytearray()
        msg_opcode: int | None = None
        while True:
            fin, opcode, payload = read_ws_frame(sock)
            if opcode == 0x9:  # Ping
                with self._send_lock:
                    sock.sendall(encode_ws_frame(payload, opcode=0xA, mask=True))
                continue
            if opcode == 0xA:
                continue
            if opcode == 0x8:  # Close
                code = struct.unpack("!H", payload[:2])[0] if len(payload) >= 2 else 1000
                reason = payload[2:].decode("utf-8", errors="replace") if len(payload) > 2 else ""
                raise OBSWebSocketError(f"OBS closed WebSocket (code={code} {reason}).")
            if opcode in (0x1, 0x2):
                msg_opcode = opcode
                buf = bytearray(payload)
            elif opcode == 0x0 and msg_opcode is not None:
                buf.extend(payload)
            if fin and msg_opcode is not None:
                return json.loads(buf.decode("utf-8"))

    def connect(
        self,
        host: str | None = None,
        port: int | None = None,
        password: str | None = None,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Connect and authenticate to OBS Studio WebSocket v5."""
        self.disconnect()
        if host is not None:
            self.host = host
        if port is not None:
            self.port = int(port)
        if password is not None:
            self.password = password
        if timeout is not None:
            self.timeout = float(timeout)

        sock: socket.socket | None = None
        try:
            sock = socket.create_connection((self.host, self.port), timeout=self.timeout)
            sock.settimeout(self.timeout)
            self._ws_handshake(sock, self.host, self.port)

            hello = self._read_message_sync(sock)
            if hello.get("op") != OP_HELLO:
                raise OBSWebSocketError(f"Expected OBS Hello (op=0), got op={hello.get('op')}")
            hello_d = hello.get("d") or {}

            identify_d: dict[str, Any] = {
                "rpcVersion": int(hello_d.get("rpcVersion", 1)),
                "eventSubscriptions": 0x7FF,
            }
            auth_info = hello_d.get("authentication")
            if auth_info:
                if not self.password:
                    raise OBSWebSocketError(
                        "OBS WebSocket requires a password. Pass password=... or set OBS_WS_PASSWORD."
                    )
                identify_d["authentication"] = compute_obs_auth(
                    self.password,
                    str(auth_info["salt"]),
                    str(auth_info["challenge"]),
                )

            with self._send_lock:
                self._send_json_locked(sock, {"op": OP_IDENTIFY, "d": identify_d})

            identified = self._read_message_sync(sock)
            if identified.get("op") != OP_IDENTIFIED:
                raise OBSWebSocketError(f"OBS Identify failed: {identified}")

            sock.settimeout(1.0)
            with self._state_lock:
                self._sock = sock
                self._connected = True
                self._hello_info = {
                    "obs_websocket_version": hello_d.get("obsWebSocketVersion"),
                    "rpc_version": (identified.get("d") or {}).get("negotiatedRpcVersion", 1),
                    "host": self.host,
                    "port": self.port,
                }
                self._last_error = None

            self._reader_thread = threading.Thread(
                target=self._reader_loop,
                args=(sock,),
                name="VanillaOBSReader",
                daemon=True,
            )
            self._reader_thread.start()
            return {"ok": True, "connected": True, **self._hello_info}
        except Exception as exc:
            if sock is not None:
                try:
                    sock.close()
                except Exception:
                    pass
            with self._state_lock:
                self._last_error = str(exc)
                self._connected = False
            raise OBSWebSocketError(f"Failed to connect to OBS at ws://{self.host}:{self.port}: {exc}") from exc

    def disconnect(self) -> None:
        with self._state_lock:
            sock = self._sock
            self._sock = None
            self._connected = False
            pending = list(self._pending.values())
            self._pending.clear()
        if sock is not None:
            try:
                with self._send_lock:
                    sock.sendall(encode_ws_frame(struct.pack("!H", 1000), opcode=0x8, mask=True))
            except Exception:
                pass
            try:
                sock.close()
            except Exception:
                pass
        for req in pending:
            req.error = OBSWebSocketError("Disconnected from OBS.")
            req.event.set()

    def _reader_loop(self, sock: socket.socket) -> None:
        buf = bytearray()
        msg_opcode: int | None = None
        while True:
            try:
                fin, opcode, payload = read_ws_frame(sock)
            except socket.timeout:
                with self._state_lock:
                    if self._sock is not sock or not self._connected:
                        return
                continue
            except Exception as exc:
                with self._state_lock:
                    if self._sock is sock:
                        self._connected = False
                        self._sock = None
                        self._last_error = str(exc)
                    pending = list(self._pending.values())
                    self._pending.clear()
                for req in pending:
                    req.error = OBSWebSocketError(f"OBS connection lost: {exc}")
                    req.event.set()
                return

            if opcode == 0x9:
                try:
                    with self._send_lock:
                        sock.sendall(encode_ws_frame(payload, opcode=0xA, mask=True))
                except Exception:
                    pass
                continue
            if opcode == 0xA:
                continue
            if opcode == 0x8:
                self.disconnect()
                return

            if opcode in (0x1, 0x2):
                msg_opcode = opcode
                buf = bytearray(payload)
            elif opcode == 0x0 and msg_opcode is not None:
                buf.extend(payload)

            if fin and msg_opcode is not None:
                try:
                    msg = json.loads(buf.decode("utf-8"))
                except Exception:
                    msg_opcode = None
                    continue
                msg_opcode = None
                self._handle_incoming(msg)

    def _handle_incoming(self, msg: dict[str, Any]) -> None:
        op = msg.get("op")
        data = msg.get("d") or {}
        if op == OP_REQUEST_RESPONSE:
            req_id = data.get("requestId")
            with self._state_lock:
                pending = self._pending.pop(req_id, None)
            if pending is not None:
                pending.response = data
                pending.event.set()
        elif op == OP_EVENT:
            ev_type = str(data.get("eventType") or "UnknownEvent")
            ev_data = data.get("eventData") or {}
            with self._state_lock:
                self._event_seq += 1
                entry = {
                    "seq": self._event_seq,
                    "timestamp": round(time.time(), 3),
                    "event_type": ev_type,
                    "event_data": ev_data,
                }
                self._events.append(entry)
            for cb in list(self._event_listeners):
                try:
                    cb(ev_type, ev_data)
                except Exception:
                    pass

    def call(
        self,
        request_type: str,
        request_data: dict[str, Any] | None = None,
        timeout: float | None = None,
        auto_connect: bool = True,
    ) -> dict[str, Any]:
        """Send an OBS WebSocket v5 request (respecting the runtime allow_peeks toggle)."""
        if request_type in PEEK_REQUESTS and not self.allow_peeks:
            raise OBSWebSocketError(
                f"Source peeks are currently turned OFF ({request_type!r} blocked). "
                "Re-enable via obs_connect(action='set_peeks', allow_peeks=True) or OBS_MCP_ALLOW_PEEKS=1."
            )

        if not self.connected:
            if auto_connect:
                self.connect()
            else:
                raise OBSWebSocketError("Not connected to OBS Studio.")

        req_id = uuid.uuid4().hex
        pending = _PendingRequest()
        with self._state_lock:
            sock = self._sock
            if sock is None:
                raise OBSWebSocketError("Not connected to OBS Studio.")
            self._pending[req_id] = pending

        payload: dict[str, Any] = {
            "op": OP_REQUEST,
            "d": {"requestType": request_type, "requestId": req_id},
        }
        if request_data is not None:
            payload["d"]["requestData"] = request_data

        try:
            with self._send_lock:
                self._send_json_locked(sock, payload)
        except Exception as exc:
            with self._state_lock:
                self._pending.pop(req_id, None)
            self.disconnect()
            raise OBSWebSocketError(f"Failed sending {request_type}: {exc}") from exc

        wait_s = self.timeout if timeout is None else float(timeout)
        if not pending.event.wait(wait_s):
            with self._state_lock:
                self._pending.pop(req_id, None)
            raise OBSWebSocketError(f"Timed out waiting for OBS response to {request_type}.")

        if pending.error is not None:
            raise pending.error

        resp = pending.response or {}
        status = resp.get("requestStatus") or {}
        if not status.get("result", False):
            code = status.get("code")
            comment = status.get("comment") or "Request rejected by OBS"
            raise OBSWebSocketError(f"OBS {request_type} failed (code={code}): {comment}")
        return resp.get("responseData") or {}

    # ------------------------------------------------------------------
    # Status & Telemetry
    # ------------------------------------------------------------------
    def get_status(self) -> dict[str, Any]:
        with self._state_lock:
            info = dict(self._hello_info)
            is_conn = self._connected and self._sock is not None
            last_err = self._last_error
        if not is_conn:
            return {
                "connected": False,
                "allow_peeks": self.allow_peeks,
                "host": self.host,
                "port": self.port,
                "last_error": last_err,
            }
        result: dict[str, Any] = {"connected": True, "allow_peeks": self.allow_peeks, **info}
        for key, req in (
            ("version", "GetVersion"),
            ("stats", "GetStats"),
            ("stream", "GetStreamStatus"),
            ("record", "GetRecordStatus"),
            ("replay_buffer", "GetReplayBufferStatus"),
            ("virtual_cam", "GetVirtualCamStatus"),
            ("current_scene", "GetCurrentProgramScene"),
            ("studio_mode", "GetStudioModeEnabled"),
            ("profile", "GetProfileList"),
            ("scene_collection", "GetSceneCollectionList"),
        ):
            try:
                result[key] = self.call(req, auto_connect=False)
            except Exception as exc:
                result[key] = {"error": str(exc)}
        return result

    # ------------------------------------------------------------------
    # Scenes, Studio Mode & Transitions
    # ------------------------------------------------------------------
    def list_scenes(self) -> dict[str, Any]:
        return self.call("GetSceneList")

    def set_scene(self, scene_name: str, preview: bool = False) -> dict[str, Any]:
        req = "SetCurrentPreviewScene" if preview else "SetCurrentProgramScene"
        self.call(req, {"sceneName": scene_name})
        return {"ok": True, "scene": scene_name, "preview": preview}

    def create_scene(self, scene_name: str) -> dict[str, Any]:
        data = self.call("CreateScene", {"sceneName": scene_name})
        return {"ok": True, "scene": scene_name, **data}

    def remove_scene(self, scene_name: str) -> dict[str, Any]:
        self.call("RemoveScene", {"sceneName": scene_name})
        return {"ok": True, "removed": scene_name}

    def set_studio_mode(self, enabled: bool) -> dict[str, Any]:
        self.call("SetStudioModeEnabled", {"studioModeEnabled": bool(enabled)})
        return {"ok": True, "studio_mode": bool(enabled)}

    def trigger_studio_transition(self) -> dict[str, Any]:
        self.call("TriggerStudioModeTransition")
        return {"ok": True}

    def list_transitions(self) -> dict[str, Any]:
        return self.call("GetSceneTransitionList")

    def set_transition(
        self,
        transition_name: str | None = None,
        duration_ms: int | None = None,
    ) -> dict[str, Any]:
        out: dict[str, Any] = {"ok": True}
        if transition_name:
            self.call("SetCurrentSceneTransition", {"transitionName": transition_name})
            out["transition"] = transition_name
        if duration_ms is not None:
            self.call("SetCurrentSceneTransitionDuration", {"transitionDuration": int(duration_ms)})
            out["duration_ms"] = int(duration_ms)
        return out

    # ------------------------------------------------------------------
    # Sources, Scene Items, Text/Browser & Filters
    # ------------------------------------------------------------------
    def _current_scene_name(self) -> str:
        return str(self.call("GetCurrentProgramScene").get("currentProgramSceneName") or "")

    def _resolve_scene_item_id(self, scene_name: str, source_name: str) -> int:
        res = self.call("GetSceneItemId", {"sceneName": scene_name, "sourceName": source_name})
        return int(res["sceneItemId"])

    def list_scene_items(self, scene_name: str | None = None) -> dict[str, Any]:
        scene = scene_name or self._current_scene_name()
        data = self.call("GetSceneItemList", {"sceneName": scene})
        return {"scene": scene, "items": data.get("sceneItems", [])}

    def set_source_visible(
        self,
        source_name: str,
        visible: bool,
        scene_name: str | None = None,
    ) -> dict[str, Any]:
        scene = scene_name or self._current_scene_name()
        item_id = self._resolve_scene_item_id(scene, source_name)
        self.call(
            "SetSceneItemEnabled",
            {"sceneName": scene, "sceneItemId": item_id, "sceneItemEnabled": bool(visible)},
        )
        return {"ok": True, "scene": scene, "source": source_name, "visible": bool(visible)}

    def set_source_locked(
        self,
        source_name: str,
        locked: bool,
        scene_name: str | None = None,
    ) -> dict[str, Any]:
        scene = scene_name or self._current_scene_name()
        item_id = self._resolve_scene_item_id(scene, source_name)
        self.call(
            "SetSceneItemLocked",
            {"sceneName": scene, "sceneItemId": item_id, "sceneItemLocked": bool(locked)},
        )
        return {"ok": True, "scene": scene, "source": source_name, "locked": bool(locked)}

    def get_source_transform(
        self,
        source_name: str,
        scene_name: str | None = None,
    ) -> dict[str, Any]:
        scene = scene_name or self._current_scene_name()
        item_id = self._resolve_scene_item_id(scene, source_name)
        data = self.call("GetSceneItemTransform", {"sceneName": scene, "sceneItemId": item_id})
        return {"scene": scene, "source": source_name, "transform": data.get("sceneItemTransform", {})}

    def set_source_transform(
        self,
        source_name: str,
        transform: dict[str, Any],
        scene_name: str | None = None,
    ) -> dict[str, Any]:
        scene = scene_name or self._current_scene_name()
        item_id = self._resolve_scene_item_id(scene, source_name)
        self.call(
            "SetSceneItemTransform",
            {"sceneName": scene, "sceneItemId": item_id, "sceneItemTransform": transform},
        )
        return {"ok": True, "scene": scene, "source": source_name, "transform": transform}

    def list_inputs(self, input_kind: str | None = None) -> list[dict[str, Any]]:
        params = {"inputKind": input_kind} if input_kind else None
        return self.call("GetInputList", params).get("inputs", [])

    def get_input_settings(self, input_name: str) -> dict[str, Any]:
        return self.call("GetInputSettings", {"inputName": input_name})

    def set_input_settings(
        self,
        input_name: str,
        settings: dict[str, Any],
        overlay: bool = True,
    ) -> dict[str, Any]:
        self.call(
            "SetInputSettings",
            {"inputName": input_name, "inputSettings": settings, "overlay": bool(overlay)},
        )
        return {"ok": True, "input": input_name, "settings": settings}

    def set_text_source(self, input_name: str, text: str) -> dict[str, Any]:
        return self.set_input_settings(input_name, {"text": text}, overlay=True)

    def set_browser_url(self, input_name: str, url: str) -> dict[str, Any]:
        return self.set_input_settings(input_name, {"url": url}, overlay=True)

    def refresh_browser_source(self, input_name: str) -> dict[str, Any]:
        self.call("PressInputPropertiesButton", {"inputName": input_name, "propertyName": "refreshnocache"})
        return {"ok": True, "input": input_name}

    def list_source_filters(self, source_name: str) -> dict[str, Any]:
        data = self.call("GetSourceFilterList", {"sourceName": source_name})
        return {"source": source_name, "filters": data.get("filters", [])}

    def set_source_filter_enabled(
        self,
        source_name: str,
        filter_name: str,
        enabled: bool,
    ) -> dict[str, Any]:
        self.call(
            "SetSourceFilterEnabled",
            {"sourceName": source_name, "filterName": filter_name, "filterEnabled": bool(enabled)},
        )
        return {"ok": True, "source": source_name, "filter": filter_name, "enabled": bool(enabled)}

    # ------------------------------------------------------------------
    # Audio Mixer
    # ------------------------------------------------------------------
    def get_audio_mixer(self) -> list[dict[str, Any]]:
        """List inputs with their current mute state and volume levels."""
        mixer: list[dict[str, Any]] = []
        for inp in self.list_inputs():
            name = str(inp.get("inputName") or "")
            if not name:
                continue
            try:
                mute = self.call("GetInputMute", {"inputName": name}, auto_connect=False)
                vol = self.call("GetInputVolume", {"inputName": name}, auto_connect=False)
                mixer.append(
                    {
                        "inputName": name,
                        "inputKind": inp.get("inputKind"),
                        "muted": mute.get("inputMuted"),
                        "volume_db": vol.get("inputVolumeDb"),
                        "volume_mul": vol.get("inputVolumeMul"),
                    }
                )
            except Exception:
                # Non-audio inputs don't support mute/volume
                continue
        return mixer

    def set_input_mute(self, input_name: str, muted: bool | None = None) -> dict[str, Any]:
        if muted is None:
            res = self.call("ToggleInputMute", {"inputName": input_name})
            return {"ok": True, "input": input_name, "muted": res.get("inputMuted")}
        self.call("SetInputMute", {"inputName": input_name, "inputMuted": bool(muted)})
        return {"ok": True, "input": input_name, "muted": bool(muted)}

    def set_input_volume(
        self,
        input_name: str,
        volume_db: float | None = None,
        volume_mul: float | None = None,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {"inputName": input_name}
        if volume_db is not None:
            params["inputVolumeDb"] = float(volume_db)
        elif volume_mul is not None:
            params["inputVolumeMul"] = float(volume_mul)
        else:
            raise ValueError("Provide either volume_db or volume_mul.")
        self.call("SetInputVolume", params)
        return {"ok": True, **params}

    def set_audio_balance(self, input_name: str, balance: float) -> dict[str, Any]:
        b = max(0.0, min(1.0, float(balance)))
        self.call("SetInputAudioBalance", {"inputName": input_name, "inputAudioBalance": b})
        return {"ok": True, "input": input_name, "balance": b}

    def set_audio_sync_offset(self, input_name: str, offset_ms: int) -> dict[str, Any]:
        self.call("SetInputAudioSyncOffset", {"inputName": input_name, "inputAudioSyncOffset": int(offset_ms)})
        return {"ok": True, "input": input_name, "offset_ms": int(offset_ms)}

    def set_audio_monitor_type(self, input_name: str, monitor_type: str) -> dict[str, Any]:
        aliases = {
            "none": "OBS_MONITORING_TYPE_NONE",
            "monitor_only": "OBS_MONITORING_TYPE_MONITOR_ONLY",
            "monitor_and_output": "OBS_MONITORING_TYPE_MONITOR_AND_OUTPUT",
        }
        mtype = aliases.get(monitor_type.strip().lower(), monitor_type)
        self.call("SetInputAudioMonitorType", {"inputName": input_name, "monitorType": mtype})
        return {"ok": True, "input": input_name, "monitor_type": mtype}

    # ------------------------------------------------------------------
    # Media Inputs (Intros, Stingers, Music, Soundboard)
    # ------------------------------------------------------------------
    def get_media_status(self, input_name: str) -> dict[str, Any]:
        return self.call("GetMediaInputStatus", {"inputName": input_name})

    def media_control(self, input_name: str, action: str) -> dict[str, Any]:
        mapping = {
            "play": "OBS_WEBSOCKET_MEDIA_INPUT_ACTION_PLAY",
            "pause": "OBS_WEBSOCKET_MEDIA_INPUT_ACTION_PAUSE",
            "stop": "OBS_WEBSOCKET_MEDIA_INPUT_ACTION_STOP",
            "restart": "OBS_WEBSOCKET_MEDIA_INPUT_ACTION_RESTART",
            "next": "OBS_WEBSOCKET_MEDIA_INPUT_ACTION_NEXT",
            "previous": "OBS_WEBSOCKET_MEDIA_INPUT_ACTION_PREVIOUS",
        }
        obs_act = mapping.get(action.strip().lower())
        if not obs_act:
            raise ValueError(f"Unsupported media action {action!r}. Choices: {', '.join(sorted(mapping))}")
        self.call("TriggerMediaInputAction", {"inputName": input_name, "mediaAction": obs_act})
        return {"ok": True, "input": input_name, "action": action.strip().lower()}

    def set_media_cursor(self, input_name: str, cursor_ms: int) -> dict[str, Any]:
        self.call("SetMediaInputCursor", {"inputName": input_name, "mediaCursor": max(0, int(cursor_ms))})
        return {"ok": True, "input": input_name, "cursor_ms": max(0, int(cursor_ms))}

    # ------------------------------------------------------------------
    # Stream, Record, Replay Buffer, Virtual Cam & Live Captions
    # ------------------------------------------------------------------
    def stream_control(self, action: str) -> dict[str, Any]:
        act = action.strip().lower()
        mapping = {
            "start_stream": "StartStream",
            "stop_stream": "StopStream",
            "toggle_stream": "ToggleStream",
            "start_record": "StartRecord",
            "stop_record": "StopRecord",
            "toggle_record": "ToggleRecord",
            "pause_record": "PauseRecord",
            "resume_record": "ResumeRecord",
            "toggle_record_pause": "ToggleRecordPause",
            "split_record_file": "SplitRecordFile",
            "start_replay": "StartReplayBuffer",
            "stop_replay": "StopReplayBuffer",
            "toggle_replay": "ToggleReplayBuffer",
            "save_replay": "SaveReplayBuffer",
            "start_virtual_cam": "StartVirtualCam",
            "stop_virtual_cam": "StopVirtualCam",
            "toggle_virtual_cam": "ToggleVirtualCam",
        }
        req = mapping.get(act)
        if not req:
            raise ValueError(f"Unsupported stream_control action {action!r}. Choices: {', '.join(sorted(mapping))}")
        data = self.call(req)
        return {"ok": True, "action": act, "data": data}

    def send_stream_caption(self, caption_text: str) -> dict[str, Any]:
        """Send live CEA-608 closed caption text directly into the active RTMP stream."""
        self.call("SendStreamCaption", {"captionText": caption_text})
        return {"ok": True, "caption": caption_text}

    # ------------------------------------------------------------------
    # Profiles, Scene Collections & Hotkeys
    # ------------------------------------------------------------------
    def list_profiles(self) -> dict[str, Any]:
        return self.call("GetProfileList")

    def set_profile(self, profile_name: str) -> dict[str, Any]:
        self.call("SetCurrentProfile", {"profileName": profile_name})
        return {"ok": True, "profile": profile_name}

    def list_scene_collections(self) -> dict[str, Any]:
        return self.call("GetSceneCollectionList")

    def set_scene_collection(self, collection_name: str) -> dict[str, Any]:
        self.call("SetCurrentSceneCollection", {"sceneCollectionName": collection_name})
        return {"ok": True, "scene_collection": collection_name}

    def list_hotkeys(self) -> list[str]:
        return list(self.call("GetHotkeyList").get("hotkeys", []))

    def trigger_hotkey(self, hotkey_name: str) -> dict[str, Any]:
        self.call("TriggerHotkeyByName", {"hotkeyName": hotkey_name})
        return {"ok": True, "hotkey": hotkey_name}

    # ------------------------------------------------------------------
    # Multi-Step Streaming Macros & Live Events
    # ------------------------------------------------------------------
    def run_macro(self, steps: list[dict[str, Any]]) -> dict[str, Any]:
        """Execute a sequence of OBS streaming actions in order.

        Supported step types:
          - {"op": "scene", "scene_name": "BRB", "preview": false}
          - {"op": "transition"}
          - {"op": "source_visible", "source_name": "Cam", "visible": false, "scene_name": null}
          - {"op": "filter", "source_name": "Cam", "filter_name": "Blur", "enabled": true}
          - {"op": "text", "input_name": "Banner", "text": "Be Right Back!"}
          - {"op": "mute", "input_name": "Mic/Aux", "muted": true}
          - {"op": "volume", "input_name": "Desktop Audio", "volume_db": -12.0}
          - {"op": "media", "input_name": "Intro", "action": "restart"}
          - {"op": "stream", "action": "save_replay"}
          - {"op": "caption", "text": "Going to break!"}
          - {"op": "hotkey", "hotkey_name": "..."}
          - {"op": "wait", "seconds": 1.0}
        """
        results: list[dict[str, Any]] = []
        for idx, step in enumerate(steps):
            op = str(step.get("op") or "").strip().lower()
            if op == "scene":
                res = self.set_scene(str(step["scene_name"]), preview=bool(step.get("preview", False)))
            elif op == "transition":
                res = self.trigger_studio_transition()
            elif op == "source_visible":
                res = self.set_source_visible(
                    str(step["source_name"]),
                    visible=bool(step["visible"]),
                    scene_name=step.get("scene_name"),
                )
            elif op == "filter":
                res = self.set_source_filter_enabled(
                    str(step["source_name"]),
                    str(step["filter_name"]),
                    enabled=bool(step["enabled"]),
                )
            elif op == "text":
                res = self.set_text_source(str(step["input_name"]), str(step.get("text", "")))
            elif op == "mute":
                res = self.set_input_mute(str(step["input_name"]), muted=step.get("muted"))
            elif op == "volume":
                res = self.set_input_volume(
                    str(step["input_name"]),
                    volume_db=step.get("volume_db"),
                    volume_mul=step.get("volume_mul"),
                )
            elif op == "media":
                res = self.media_control(str(step["input_name"]), str(step["action"]))
            elif op == "stream":
                res = self.stream_control(str(step["action"]))
            elif op == "caption":
                res = self.send_stream_caption(str(step.get("text", "")))
            elif op == "hotkey":
                res = self.trigger_hotkey(str(step["hotkey_name"]))
            elif op == "wait":
                secs = max(0.0, min(30.0, float(step.get("seconds", 0.5))))
                time.sleep(secs)
                res = {"ok": True, "waited_seconds": secs}
            else:
                raise ValueError(f"Unsupported macro step #{idx} op: {op!r}")
            results.append({"step": idx, "op": op, "result": res})
        return {"ok": True, "steps_executed": len(results), "results": results}

    def get_source_peek(
        self,
        source_name: str | None = None,
        image_format: str = "png",
        width: int | None = 1280,
        height: int | None = None,
        quality: int = 85,
    ) -> dict[str, Any]:
        """Grab a live frame from any OBS scene, game capture, or webcam source (when allow_peeks=True)."""
        if not self.allow_peeks:
            raise OBSWebSocketError(
                "Source peeks are currently turned OFF. Enable them with obs_connect(action='set_peeks', allow_peeks=True)."
            )
        src = source_name or self._current_scene_name()
        params: dict[str, Any] = {
            "sourceName": src,
            "imageFormat": image_format,
            "imageCompressionQuality": int(quality),
        }
        if width is not None:
            params["imageWidth"] = int(width)
        if height is not None:
            params["imageHeight"] = int(height)

        data = self.call("GetSourceScreenshot", params)
        img_data_url = str(data.get("imageData") or "")
        if "," in img_data_url:
            header, b64_data = img_data_url.split(",", 1)
            mime = header.split(";")[0].replace("data:", "") if header.startswith("data:") else f"image/{image_format}"
        else:
            b64_data = img_data_url
            mime = f"image/{image_format}"

        raw_bytes = base64.b64decode(b64_data) if b64_data else b""
        return {
            "source": src,
            "mime_type": mime,
            "bytes": raw_bytes,
            "base64": b64_data,
            "size_bytes": len(raw_bytes),
        }

    def get_recent_events(self, limit: int = 50, since_seq: int = 0) -> list[dict[str, Any]]:
        with self._state_lock:
            items = [e for e in self._events if e["seq"] > since_seq]
        return items[-limit:] if limit > 0 else items


# ----------------------------------------------------------------------
# Stateless Santa PHP MCP Proxy Dispatcher (`dispatch_obs_tool`)
# ----------------------------------------------------------------------

_OBS_POLICY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".obs_policy.json")


def _load_obs_policy() -> dict[str, Any]:
    if os.path.isfile(_OBS_POLICY_FILE):
        try:
            with open(_OBS_POLICY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    return {}


def _save_obs_policy(data: dict[str, Any]) -> None:
    try:
        with open(_OBS_POLICY_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception:
        pass


def dispatch_obs_tool(tool: str, args: dict[str, Any] | None = None) -> dict[str, Any]:
    """Dispatch a Santa PHP MCP Proxy `obs_*` tool call cleanly."""
    a = dict(args or {})
    policy = _load_obs_policy()

    host = a.get("host") or policy.get("host") or os.environ.get("OBS_WS_HOST", "127.0.0.1")
    port = int(a.get("port") or policy.get("port") or os.environ.get("OBS_WS_PORT", "4455"))
    password = a.get("password") if a.get("password") is not None else policy.get("password", os.environ.get("OBS_WS_PASSWORD", ""))
    if "allow_peeks" in policy:
        allow_peeks = bool(policy["allow_peeks"])
    else:
        env_peek = os.environ.get("OBS_MCP_ALLOW_PEEKS", "1").strip().lower()
        allow_peeks = env_peek not in ("0", "false", "no", "off")

    obs = OBSClient(host=host, port=port, password=password, allow_peeks=allow_peeks)
    try:
        if tool == "obs_connect":
            action = str(a.get("action") or "status").strip().lower()
            if action == "set_peeks":
                if "allow_peeks" not in a or a["allow_peeks"] is None:
                    return {"ok": False, "error": "set_peeks requires allow_peeks (true/false)."}
                policy["allow_peeks"] = bool(a["allow_peeks"])
                _save_obs_policy(policy)
                return obs.set_allow_peeks(bool(a["allow_peeks"]))
            if action == "disconnect":
                return {"ok": True, "connected": False, "allow_peeks": obs.allow_peeks}
            if action == "connect":
                if a.get("host"):
                    policy["host"] = str(a["host"])
                if a.get("port"):
                    policy["port"] = int(a["port"])
                if a.get("password") is not None:
                    policy["password"] = str(a["password"])
                if a.get("allow_peeks") is not None:
                    policy["allow_peeks"] = bool(a["allow_peeks"])
                    obs.set_allow_peeks(bool(a["allow_peeks"]))
                _save_obs_policy(policy)
                return obs.connect()
            # status: attempt quick connect to report live stats if OBS is running
            try:
                obs.connect()
            except Exception:
                pass
            return obs.get_status()

        if tool == "obs_peek":
            shot = obs.get_source_peek(
                source_name=a.get("source_name"),
                image_format=str(a.get("image_format") or "png"),
                width=int(a.get("width") or 1280),
                height=int(a["height"]) if a.get("height") is not None else None,
                quality=int(a.get("quality") or 85),
            )
            saved_to = None
            if a.get("save_path"):
                out_path = str(a["save_path"])
                os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
                with open(out_path, "wb") as f:
                    f.write(shot["bytes"])
                saved_to = out_path
            meta = {
                "ok": True,
                "source": shot["source"],
                "mime_type": shot["mime_type"],
                "size_bytes": shot["size_bytes"],
                "filepath": saved_to,
                "timestamp": round(time.time(), 3),
            }
            return {
                "__mcp_content__": [
                    {"type": "text", "text": json.dumps(meta, indent=2)},
                    {"type": "image", "data": shot["base64"], "mimeType": shot["mime_type"]},
                ]
            }

        if tool == "obs_scenes":
            act = str(a.get("action") or "list").strip().lower()
            if act == "list":
                return obs.list_scenes()
            if act == "switch":
                return obs.set_scene(str(a["scene_name"]), preview=bool(a.get("preview", False)))
            if act == "create":
                return obs.create_scene(str(a["scene_name"]))
            if act == "remove":
                return obs.remove_scene(str(a["scene_name"]))
            if act == "transition":
                return obs.trigger_studio_transition()
            if act == "studio_mode":
                if a.get("studio_mode") is None:
                    return obs.call("GetStudioModeEnabled")
                return obs.set_studio_mode(bool(a["studio_mode"]))
            return {"ok": False, "error": f"Unsupported obs_scenes action: {act}"}

        if tool == "obs_transitions":
            act = str(a.get("action") or "list").strip().lower()
            if act == "list":
                return obs.list_transitions()
            if act == "set":
                return obs.set_transition(
                    transition_name=a.get("transition_name"),
                    duration_ms=int(a["duration_ms"]) if a.get("duration_ms") is not None else None,
                )
            return {"ok": False, "error": f"Unsupported obs_transitions action: {act}"}

        if tool == "obs_sources":
            act = str(a.get("action") or "list").strip().lower()
            if act == "list":
                return obs.list_scene_items(scene_name=a.get("scene_name"))
            if act == "inputs":
                return {"inputs": obs.list_inputs()}
            src = str(a.get("source_name") or "")
            if not src:
                return {"ok": False, "error": f"{act} requires source_name."}
            if act == "set_visible":
                return obs.set_source_visible(src, visible=bool(a["visible"]), scene_name=a.get("scene_name"))
            if act == "set_locked":
                return obs.set_source_locked(src, locked=bool(a["locked"]), scene_name=a.get("scene_name"))
            if act == "get_transform":
                return obs.get_source_transform(src, scene_name=a.get("scene_name"))
            if act == "set_transform":
                return obs.set_source_transform(src, transform=dict(a["transform"]), scene_name=a.get("scene_name"))
            if act == "get_settings":
                return obs.get_input_settings(src)
            if act == "set_settings":
                return obs.set_input_settings(src, settings=dict(a["settings"]), overlay=bool(a.get("overlay", True)))
            if act == "set_text":
                return obs.set_text_source(src, str(a.get("text", "")))
            if act == "set_url":
                return obs.set_browser_url(src, str(a.get("url", "")))
            if act == "refresh_browser":
                return obs.refresh_browser_source(src)
            return {"ok": False, "error": f"Unsupported obs_sources action: {act}"}

        if tool == "obs_filters":
            src = str(a.get("source_name") or "")
            if not src:
                return {"ok": False, "error": "obs_filters requires source_name."}
            act = str(a.get("action") or "list").strip().lower()
            if act == "list":
                return obs.list_source_filters(src)
            if act == "set_enabled":
                return obs.set_source_filter_enabled(src, str(a["filter_name"]), bool(a["enabled"]))
            return {"ok": False, "error": f"Unsupported obs_filters action: {act}"}

        if tool == "obs_audio":
            act = str(a.get("action") or "mixer").strip().lower()
            if act in ("mixer", "list"):
                return {"audio_inputs": obs.get_audio_mixer()}
            inp = str(a.get("input_name") or "")
            if not inp:
                return {"ok": False, "error": f"{act} requires input_name."}
            if act == "mute":
                return obs.set_input_mute(inp, muted=True)
            if act == "unmute":
                return obs.set_input_mute(inp, muted=False)
            if act == "toggle_mute":
                return obs.set_input_mute(inp, muted=a.get("muted"))
            if act == "set_volume":
                return obs.set_input_volume(inp, volume_db=a.get("volume_db"), volume_mul=a.get("volume_mul"))
            if act == "set_balance":
                return obs.set_audio_balance(inp, float(a["balance"]))
            if act == "set_sync_offset":
                return obs.set_audio_sync_offset(inp, int(a["offset_ms"]))
            if act == "set_monitor":
                return obs.set_audio_monitor_type(inp, str(a["monitor_type"]))
            return {"ok": False, "error": f"Unsupported obs_audio action: {act}"}

        if tool == "obs_media":
            inp = str(a.get("input_name") or "")
            act = str(a.get("action") or "status").strip().lower()
            if act == "status":
                return obs.get_media_status(inp)
            if act == "seek":
                return obs.set_media_cursor(inp, int(a["cursor_ms"]))
            return obs.media_control(inp, act)

        if tool == "obs_stream":
            act = str(a.get("action") or "").strip().lower()
            if act == "caption":
                return obs.send_stream_caption(str(a.get("caption_text", "")))
            return obs.stream_control(act)

        if tool == "obs_profiles":
            act = str(a.get("action") or "list").strip().lower()
            if act == "list":
                return {"profiles": obs.list_profiles(), "scene_collections": obs.list_scene_collections()}
            if act == "set_profile":
                return obs.set_profile(str(a["profile_name"]))
            if act == "set_collection":
                return obs.set_scene_collection(str(a["collection_name"]))
            return {"ok": False, "error": f"Unsupported obs_profiles action: {act}"}

        if tool == "obs_hotkeys":
            act = str(a.get("action") or "list").strip().lower()
            if act == "list":
                keys = obs.list_hotkeys()
                return {"count": len(keys), "hotkeys": keys}
            if act == "trigger":
                return obs.trigger_hotkey(str(a["hotkey_name"]))
            return {"ok": False, "error": f"Unsupported obs_hotkeys action: {act}"}

        if tool == "obs_macro":
            return obs.run_macro(list(a.get("steps") or []))

        if tool == "obs_events":
            return {
                "note": "Live event stream is buffered in persistent stdio/HTTP mode (`python -m obs_mcp.server`).",
                "events": obs.get_recent_events(limit=int(a.get("limit") or 40), since_seq=int(a.get("since_seq") or 0)),
            }

        if tool == "obs_raw_request":
            return obs.call(str(a["request_type"]), a.get("request_data"))

        return {"ok": False, "error": f"Unknown obs_mcp tool: {tool}"}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
    finally:
        obs.disconnect()
