"""Pure-Python OBS Studio WebSocket v5 client (zero external dependencies).

Implements RFC 6455 WebSocket framing + OBS Studio WebSocket v5 (obs-websocket 5.x,
built into OBS Studio 28+) authentication, requests, live event subscriptions, and
direct source/scene screenshot capture (including OBS-owned webcams and game captures).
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


class OBSWebSocketError(RuntimeError):
    """Raised when OBS WebSocket transport, auth, or RPC fails."""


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
    header.append(0x80 | (opcode & 0x0F))  # FIN=1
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
    """Thread-safe OBS Studio WebSocket v5 client with live event dispatch."""

    def __init__(
        self,
        host: str | None = None,
        port: int | None = None,
        password: str | None = None,
        timeout: float = 8.0,
        max_events: int = 300,
    ) -> None:
        self.host = host or os.environ.get("OBS_WS_HOST", "127.0.0.1")
        self.port = int(port or os.environ.get("OBS_WS_PORT", "4455"))
        self.password = password if password is not None else os.environ.get("OBS_WS_PASSWORD", "")
        self.timeout = float(timeout)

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

    def add_event_listener(self, callback: Callable[[str, dict[str, Any]], None]) -> None:
        self._event_listeners.append(callback)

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
            f"User-Agent: KeyShowMCP/0.2\r\n\r\n"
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
            if opcode == 0xA:  # Pong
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

            # 1. Expect OpCode 0 Hello
            hello = self._read_message_sync(sock)
            if hello.get("op") != OP_HELLO:
                raise OBSWebSocketError(f"Expected OBS Hello (op=0), got op={hello.get('op')}")
            hello_d = hello.get("d") or {}

            # 2. Send OpCode 1 Identify
            identify_d: dict[str, Any] = {
                "rpcVersion": int(hello_d.get("rpcVersion", 1)),
                # Subscribe to all non-high-volume events (General, Scenes, Inputs, Transitions, Outputs, SceneItems, Media)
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

            # 3. Expect OpCode 2 Identified
            identified = self._read_message_sync(sock)
            if identified.get("op") != OP_IDENTIFIED:
                raise OBSWebSocketError(f"OBS Identify failed: {identified}")

            # Switch to long-lived reader timeout (1s poll for clean shutdown)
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
                name="KeyShowOBSReader",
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

            if opcode == 0x9:  # Ping
                try:
                    with self._send_lock:
                        sock.sendall(encode_ws_frame(payload, opcode=0xA, mask=True))
                except Exception:
                    pass
                continue
            if opcode == 0xA:
                continue
            if opcode == 0x8:  # Close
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
        """Send an OBS WebSocket v5 request and return responseData."""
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
            "d": {
                "requestType": request_type,
                "requestId": req_id,
            },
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
    # High-Level OBS Studio Control & Streaming Methods
    # ------------------------------------------------------------------
    def get_status(self) -> dict[str, Any]:
        with self._state_lock:
            info = dict(self._hello_info)
            is_conn = self._connected and self._sock is not None
            last_err = self._last_error
        if not is_conn:
            return {
                "connected": False,
                "host": self.host,
                "port": self.port,
                "last_error": last_err,
            }
        result: dict[str, Any] = {"connected": True, **info}
        for key, req in (
            ("version", "GetVersion"),
            ("stats", "GetStats"),
            ("stream", "GetStreamStatus"),
            ("record", "GetRecordStatus"),
            ("current_scene", "GetCurrentProgramScene"),
            ("studio_mode", "GetStudioModeEnabled"),
        ):
            try:
                result[key] = self.call(req, auto_connect=False)
            except Exception as exc:
                result[key] = {"error": str(exc)}
        return result

    def list_scenes(self) -> dict[str, Any]:
        return self.call("GetSceneList")

    def set_scene(self, scene_name: str, preview: bool = False) -> dict[str, Any]:
        req = "SetCurrentPreviewScene" if preview else "SetCurrentProgramScene"
        self.call(req, {"sceneName": scene_name})
        return {"ok": True, "scene": scene_name, "preview": preview}

    def trigger_studio_transition(self) -> dict[str, Any]:
        self.call("TriggerStudioModeTransition")
        return {"ok": True}

    def set_studio_mode(self, enabled: bool) -> dict[str, Any]:
        self.call("SetStudioModeEnabled", {"studioModeEnabled": bool(enabled)})
        return {"ok": True, "studio_mode": bool(enabled)}

    def list_scene_items(self, scene_name: str | None = None) -> dict[str, Any]:
        if not scene_name:
            scene_name = self.call("GetCurrentProgramScene").get("currentProgramSceneName")
        data = self.call("GetSceneItemList", {"sceneName": scene_name})
        return {"scene": scene_name, "items": data.get("sceneItems", [])}

    def _resolve_scene_item_id(self, scene_name: str, source_name: str) -> int:
        res = self.call("GetSceneItemId", {"sceneName": scene_name, "sourceName": source_name})
        return int(res["sceneItemId"])

    def set_source_visible(
        self,
        source_name: str,
        visible: bool,
        scene_name: str | None = None,
    ) -> dict[str, Any]:
        if not scene_name:
            scene_name = self.call("GetCurrentProgramScene").get("currentProgramSceneName")
        item_id = self._resolve_scene_item_id(scene_name, source_name)
        self.call(
            "SetSceneItemEnabled",
            {"sceneName": scene_name, "sceneItemId": item_id, "sceneItemEnabled": bool(visible)},
        )
        return {"ok": True, "scene": scene_name, "source": source_name, "visible": bool(visible)}

    def set_source_transform(
        self,
        source_name: str,
        transform: dict[str, Any],
        scene_name: str | None = None,
    ) -> dict[str, Any]:
        if not scene_name:
            scene_name = self.call("GetCurrentProgramScene").get("currentProgramSceneName")
        item_id = self._resolve_scene_item_id(scene_name, source_name)
        self.call(
            "SetSceneItemTransform",
            {"sceneName": scene_name, "sceneItemId": item_id, "sceneItemTransform": transform},
        )
        return {"ok": True, "scene": scene_name, "source": source_name, "transform": transform}

    def list_inputs(self, input_kind: str | None = None) -> list[dict[str, Any]]:
        params = {"inputKind": input_kind} if input_kind else None
        return self.call("GetInputList", params).get("inputs", [])

    def list_video_capture_sources(self) -> list[dict[str, Any]]:
        """List OBS inputs that look like webcams / video capture devices."""
        inputs = self.list_inputs()
        cam_kinds = {
            "dshow_input",
            "av_capture_input",
            "av_capture_input_v2",
            "v4l2_input",
            "ndi_source",
        }
        return [
            inp for inp in inputs
            if str(inp.get("inputKind", "")).lower() in cam_kinds
            or "cam" in str(inp.get("inputName", "")).lower()
            or "video" in str(inp.get("inputKind", "")).lower()
        ]

    def set_text_source(self, input_name: str, text: str) -> dict[str, Any]:
        """Update an OBS Text (GDI+ / FreeType 2) source live — ideal for AI captions & alerts."""
        self.call(
            "SetInputSettings",
            {"inputName": input_name, "inputSettings": {"text": text}, "overlay": True},
        )
        return {"ok": True, "input": input_name, "text": text}

    def set_browser_url(self, input_name: str, url: str) -> dict[str, Any]:
        self.call(
            "SetInputSettings",
            {"inputName": input_name, "inputSettings": {"url": url}, "overlay": True},
        )
        return {"ok": True, "input": input_name, "url": url}

    def refresh_browser_source(self, input_name: str) -> dict[str, Any]:
        self.call("PressInputPropertiesButton", {"inputName": input_name, "propertyName": "refreshnocache"})
        return {"ok": True, "input": input_name}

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

    def stream_control(self, action: str) -> dict[str, Any]:
        """Control OBS streaming, recording, replay buffer, and virtual camera."""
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
            "start_replay": "StartReplayBuffer",
            "stop_replay": "StopReplayBuffer",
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

    def trigger_hotkey(self, hotkey_name: str) -> dict[str, Any]:
        self.call("TriggerHotkeyByName", {"hotkeyName": hotkey_name})
        return {"ok": True, "hotkey": hotkey_name}

    def get_source_screenshot(
        self,
        source_name: str | None = None,
        image_format: str = "png",
        width: int | None = None,
        height: int | None = None,
        quality: int = 85,
    ) -> dict[str, Any]:
        """Capture a live frame from any OBS scene, webcam source, or game capture source."""
        if not source_name:
            source_name = self.call("GetCurrentProgramScene").get("currentProgramSceneName")
        params: dict[str, Any] = {
            "sourceName": source_name,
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
            "source": source_name,
            "mime_type": mime,
            "bytes": raw_bytes,
            "base64": b64_data,
            "size_bytes": len(raw_bytes),
        }

    def get_recent_events(self, limit: int = 50, since_seq: int = 0) -> list[dict[str, Any]]:
        with self._state_lock:
            items = [e for e in self._events if e["seq"] > since_seq]
        return items[-limit:] if limit > 0 else items
