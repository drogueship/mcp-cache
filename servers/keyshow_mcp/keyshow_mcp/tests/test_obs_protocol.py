"""Tests for pure-Python RFC 6455 WebSocket framing and OBS WebSocket v5 client."""

from __future__ import annotations

import base64
import hashlib
import json
import socket
import threading
import time
import unittest

from keyshow_mcp.obs_client import (
    OBSClient,
    OBSWebSocketError,
    OP_EVENT,
    OP_HELLO,
    OP_IDENTIFIED,
    OP_IDENTIFY,
    OP_REQUEST,
    OP_REQUEST_RESPONSE,
    compute_obs_auth,
    encode_ws_frame,
    read_ws_frame,
)
from keyshow_mcp.vision import encode_rgb_to_png


_WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"


class MockOBSv5Server:
    """Minimal RFC 6455 + OBS WebSocket v5 loopback mock server for deterministic tests."""

    def __init__(self, password: str = "secret123") -> None:
        self.password = password
        self.salt = "testSalt=="
        self.challenge = "testChallenge=="
        self.current_scene = "Gameplay"
        self.scenes = ["Gameplay", "Coding", "BRB"]
        self.text_values: dict[str, str] = {}
        self.muted: dict[str, bool] = {}
        self.replays_saved = 0
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind(("127.0.0.1", 0))
        self.port = int(self._sock.getsockname()[1])
        self._sock.listen(4)
        self._sock.settimeout(0.5)
        self._stop = threading.Event()
        self._client_sock: socket.socket | None = None
        self._thread = threading.Thread(target=self._serve, daemon=True)

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._client_sock:
            try:
                self._client_sock.close()
            except Exception:
                pass
        try:
            self._sock.close()
        except Exception:
            pass
        self._thread.join(timeout=2.0)

    def push_event(self, event_type: str, event_data: dict) -> None:
        if self._client_sock is not None:
            payload = json.dumps(
                {"op": OP_EVENT, "d": {"eventType": event_type, "eventData": event_data}}
            ).encode("utf-8")
            self._client_sock.sendall(encode_ws_frame(payload, opcode=0x1, mask=False))

    def _serve(self) -> None:
        while not self._stop.is_set():
            try:
                conn, _ = self._sock.accept()
            except socket.timeout:
                continue
            except OSError:
                return
            self._client_sock = conn
            self._handle_conn(conn)

    def _handle_conn(self, conn: socket.socket) -> None:
        with conn:
            conn.settimeout(2.0)
            req = bytearray()
            while b"\r\n\r\n" not in req:
                chunk = conn.recv(4096)
                if not chunk:
                    return
                req.extend(chunk)
            headers: dict[str, str] = {}
            for line in req.decode("latin-1").split("\r\n")[1:]:
                if ":" in line:
                    k, v = line.split(":", 1)
                    headers[k.strip().lower()] = v.strip()
            ws_key = headers["sec-websocket-key"]
            accept = base64.b64encode(hashlib.sha1((ws_key + _WS_GUID).encode("ascii")).digest()).decode("ascii")
            conn.sendall(
                (
                    "HTTP/1.1 101 Switching Protocols\r\n"
                    "Upgrade: websocket\r\n"
                    "Connection: Upgrade\r\n"
                    f"Sec-WebSocket-Accept: {accept}\r\n\r\n"
                ).encode("ascii")
            )

            # Send OpCode 0 Hello
            hello = {
                "op": OP_HELLO,
                "d": {
                    "obsWebSocketVersion": "5.5.0",
                    "rpcVersion": 1,
                    "authentication": {"challenge": self.challenge, "salt": self.salt},
                },
            }
            conn.sendall(encode_ws_frame(json.dumps(hello).encode("utf-8"), opcode=0x1, mask=False))

            # Expect OpCode 1 Identify
            _fin, _op, raw = read_ws_frame(conn)
            ident = json.loads(raw.decode("utf-8"))
            expected = compute_obs_auth(self.password, self.salt, self.challenge)
            if ident.get("op") != OP_IDENTIFY or (ident.get("d") or {}).get("authentication") != expected:
                conn.sendall(encode_ws_frame(b"\x0f\xa9Auth failed", opcode=0x8, mask=False))
                return

            conn.sendall(
                encode_ws_frame(
                    json.dumps({"op": OP_IDENTIFIED, "d": {"negotiatedRpcVersion": 1}}).encode("utf-8"),
                    opcode=0x1,
                    mask=False,
                )
            )

            # Request loop
            while not self._stop.is_set():
                try:
                    _fin, opcode, payload = read_ws_frame(conn)
                except socket.timeout:
                    continue
                except Exception:
                    return
                if opcode == 0x8:
                    return
                if opcode != 0x1:
                    continue
                msg = json.loads(payload.decode("utf-8"))
                if msg.get("op") != OP_REQUEST:
                    continue
                d = msg["d"]
                rtype = d["requestType"]
                rid = d["requestId"]
                rdata = d.get("requestData") or {}
                resp_data = {}
                ok = True
                comment = ""

                if rtype == "GetSceneList":
                    resp_data = {
                        "currentProgramSceneName": self.current_scene,
                        "scenes": [{"sceneName": s} for s in self.scenes],
                    }
                elif rtype == "GetCurrentProgramScene":
                    resp_data = {"currentProgramSceneName": self.current_scene}
                elif rtype == "SetCurrentProgramScene":
                    self.current_scene = str(rdata["sceneName"])
                elif rtype == "GetInputList":
                    resp_data = {
                        "inputs": [
                            {"inputName": "FaceCam", "inputKind": "dshow_input"},
                            {"inputName": "Mic/Aux", "inputKind": "wasapi_input_capture"},
                        ]
                    }
                elif rtype == "SetInputSettings":
                    self.text_values[rdata["inputName"]] = (rdata.get("inputSettings") or {}).get("text", "")
                elif rtype == "SetInputMute":
                    self.muted[rdata["inputName"]] = bool(rdata["inputMuted"])
                elif rtype == "SaveReplayBuffer":
                    self.replays_saved += 1
                elif rtype == "GetSourceScreenshot":
                    # Return a real 16x16 PNG data URI
                    png = encode_rgb_to_png(bytes([40, 200, 255]) * (16 * 16), 16, 16)
                    resp_data = {"imageData": "data:image/png;base64," + base64.b64encode(png).decode("ascii")}
                elif rtype == "GetVersion":
                    resp_data = {"obsVersion": "31.0.0", "obsWebSocketVersion": "5.5.0"}
                elif rtype == "GetStats":
                    resp_data = {"activeFps": 60.0, "cpuUsage": 4.2}
                elif rtype == "GetStreamStatus":
                    resp_data = {"outputActive": False}
                elif rtype == "GetRecordStatus":
                    resp_data = {"outputActive": False}
                elif rtype == "GetStudioModeEnabled":
                    resp_data = {"studioModeEnabled": False}
                else:
                    ok = False
                    comment = f"Unknown mock request: {rtype}"

                reply = {
                    "op": OP_REQUEST_RESPONSE,
                    "d": {
                        "requestType": rtype,
                        "requestId": rid,
                        "requestStatus": {"result": ok, "code": 100 if ok else 600, "comment": comment},
                        "responseData": resp_data,
                    },
                }
                conn.sendall(encode_ws_frame(json.dumps(reply).encode("utf-8"), opcode=0x1, mask=False))


class TestOBSWebSocketV5(unittest.TestCase):
    def test_auth_vector_and_large_frame_roundtrip(self) -> None:
        # Official OBS WebSocket v5 auth algorithm verification
        auth = compute_obs_auth("supersecretpassword", "lM1GncleQOaCu9lT1yeUZhFYnqhsLLP1G5lAGo3ixaI=", "+IxH4CnCiqpX1rM9scsNynZzbOe4KhDeYcTNS3PDaeY=")
        self.assertEqual(auth, "1Ct943GAT+6YQUUX47Ia/ncufilbe6+oD6lY+5kaCu4=")

        # Test >64KB frame roundtrip over socketpair
        s1, s2 = socket.socketpair()
        try:
            big = b"A" * 70000
            frame = encode_ws_frame(big, opcode=0x1, mask=True)
            t = threading.Thread(target=lambda: s1.sendall(frame))
            t.start()
            fin, op, payload = read_ws_frame(s2)
            t.join()
            self.assertTrue(fin)
            self.assertEqual(op, 0x1)
            self.assertEqual(payload, big)
        finally:
            s1.close()
            s2.close()

    def test_mock_obs_connect_requests_screenshot_and_events(self) -> None:
        srv = MockOBSv5Server(password="stream42")
        srv.start()
        client = OBSClient(host="127.0.0.1", port=srv.port, password="stream42")
        try:
            # Wrong password should fail
            bad = OBSClient(host="127.0.0.1", port=srv.port, password="wrong")
            with self.assertRaises(OBSWebSocketError):
                bad.connect()

            info = client.connect()
            self.assertTrue(info["connected"])
            self.assertEqual(info["obs_websocket_version"], "5.5.0")

            scenes = client.list_scenes()
            self.assertEqual(scenes["currentProgramSceneName"], "Gameplay")

            client.set_scene("Coding")
            self.assertEqual(srv.current_scene, "Coding")

            client.set_text_source("AI_Caption", "Clutch play!")
            self.assertEqual(srv.text_values["AI_Caption"], "Clutch play!")

            client.set_input_mute("Mic/Aux", muted=True)
            self.assertTrue(srv.muted["Mic/Aux"])

            client.stream_control("save_replay")
            self.assertEqual(srv.replays_saved, 1)

            cams = client.list_video_capture_sources()
            self.assertEqual(len(cams), 1)
            self.assertEqual(cams[0]["inputName"], "FaceCam")

            shot = client.get_source_screenshot("FaceCam")
            self.assertEqual(shot["mime_type"], "image/png")
            self.assertTrue(shot["bytes"].startswith(b"\x89PNG\r\n\x1a\n"))

            # Test live pushed event
            received = []
            ev_ready = threading.Event()

            def _on_ev(etype, edata):
                received.append((etype, edata))
                ev_ready.set()

            client.add_event_listener(_on_ev)
            srv.push_event("CurrentProgramSceneChanged", {"sceneName": "BRB"})
            self.assertTrue(ev_ready.wait(2.0))
            self.assertEqual(received[0][0], "CurrentProgramSceneChanged")
            self.assertEqual(received[0][1]["sceneName"], "BRB")
            self.assertEqual(len(client.get_recent_events()), 1)
        finally:
            client.disconnect()
            srv.stop()


if __name__ == "__main__":
    unittest.main()
