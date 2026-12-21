"""Unit, privacy-policy, and MCP protocol tests for vanilla obs_mcp."""

from __future__ import annotations

import base64
import hashlib
import io
import json
from pathlib import Path
import socket
import threading
import unittest

from obs_mcp.client import (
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
from obs_mcp.server import StdioMCPFallbackServer


_WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"


class MockVanillaOBSServer:
    """Loopback mock OBS WebSocket v5 server covering streaming/production RPCs."""

    def __init__(self, password: str = "obs_secret") -> None:
        self.password = password
        self.salt = "salt=="
        self.challenge = "challenge=="
        self.current_scene = "Live"
        self.scenes = ["Live", "BRB", "Ending"]
        self.transition = "Fade"
        self.transition_ms = 300
        self.filters: dict[tuple[str, str], bool] = {("Webcam", "Blur"): False}
        self.muted: dict[str, bool] = {"Mic/Aux": False, "Desktop Audio": False}
        self.volumes_db: dict[str, float] = {"Mic/Aux": 0.0, "Desktop Audio": -6.0}
        self.text_sources: dict[str, str] = {}
        self.captions: list[str] = []
        self.media_actions: list[tuple[str, str]] = []
        self.replays_saved = 0
        self.profile = "Streaming"
        self.collection = "Main"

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
            self._handle(conn)

    def _handle(self, conn: socket.socket) -> None:
        with conn:
            conn.settimeout(2.0)
            req = bytearray()
            while b"\r\n\r\n" not in req:
                chunk = conn.recv(4096)
                if not chunk:
                    return
                req.extend(chunk)
            headers = {}
            for line in req.decode("latin-1").split("\r\n")[1:]:
                if ":" in line:
                    k, v = line.split(":", 1)
                    headers[k.strip().lower()] = v.strip()
            accept = base64.b64encode(
                hashlib.sha1((headers["sec-websocket-key"] + _WS_GUID).encode("ascii")).digest()
            ).decode("ascii")
            conn.sendall(
                (
                    "HTTP/1.1 101 Switching Protocols\r\n"
                    "Upgrade: websocket\r\n"
                    "Connection: Upgrade\r\n"
                    f"Sec-WebSocket-Accept: {accept}\r\n\r\n"
                ).encode("ascii")
            )

            conn.sendall(
                encode_ws_frame(
                    json.dumps(
                        {
                            "op": OP_HELLO,
                            "d": {
                                "obsWebSocketVersion": "5.5.0",
                                "rpcVersion": 1,
                                "authentication": {"challenge": self.challenge, "salt": self.salt},
                            },
                        }
                    ).encode("utf-8"),
                    opcode=0x1,
                    mask=False,
                )
            )

            _fin, _op, raw = read_ws_frame(conn)
            ident = json.loads(raw.decode("utf-8"))
            expected = compute_obs_auth(self.password, self.salt, self.challenge)
            if ident.get("op") != OP_IDENTIFY or (ident.get("d") or {}).get("authentication") != expected:
                conn.sendall(encode_ws_frame(b"\x0f\xa9Bad auth", opcode=0x8, mask=False))
                return

            conn.sendall(
                encode_ws_frame(
                    json.dumps({"op": OP_IDENTIFIED, "d": {"negotiatedRpcVersion": 1}}).encode("utf-8"),
                    opcode=0x1,
                    mask=False,
                )
            )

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
                ok = True
                comment = ""
                resp: dict = {}

                if rtype == "GetSceneList":
                    resp = {"currentProgramSceneName": self.current_scene, "scenes": [{"sceneName": s} for s in self.scenes]}
                elif rtype == "GetCurrentProgramScene":
                    resp = {"currentProgramSceneName": self.current_scene}
                elif rtype == "SetCurrentProgramScene":
                    self.current_scene = str(rdata["sceneName"])
                elif rtype == "GetSceneTransitionList":
                    resp = {"currentSceneTransitionName": self.transition, "transitions": [{"transitionName": "Fade"}, {"transitionName": "Cut"}]}
                elif rtype == "SetCurrentSceneTransition":
                    self.transition = str(rdata["transitionName"])
                elif rtype == "SetCurrentSceneTransitionDuration":
                    self.transition_ms = int(rdata["transitionDuration"])
                elif rtype == "GetSourceFilterList":
                    src = rdata["sourceName"]
                    resp = {"filters": [{"filterName": fn, "filterEnabled": en} for (s, fn), en in self.filters.items() if s == src]}
                elif rtype == "SetSourceFilterEnabled":
                    self.filters[(rdata["sourceName"], rdata["filterName"])] = bool(rdata["filterEnabled"])
                elif rtype == "GetInputList":
                    resp = {
                        "inputs": [
                            {"inputName": "Mic/Aux", "inputKind": "wasapi_input_capture"},
                            {"inputName": "Desktop Audio", "inputKind": "wasapi_output_capture"},
                        ]
                    }
                elif rtype == "GetInputMute":
                    resp = {"inputMuted": self.muted[rdata["inputName"]]}
                elif rtype == "SetInputMute":
                    self.muted[rdata["inputName"]] = bool(rdata["inputMuted"])
                elif rtype == "GetInputVolume":
                    db = self.volumes_db[rdata["inputName"]]
                    resp = {"inputVolumeDb": db, "inputVolumeMul": 1.0}
                elif rtype == "SetInputVolume":
                    self.volumes_db[rdata["inputName"]] = float(rdata.get("inputVolumeDb", 0.0))
                elif rtype == "SetInputSettings":
                    self.text_sources[rdata["inputName"]] = (rdata.get("inputSettings") or {}).get("text", "")
                elif rtype == "TriggerMediaInputAction":
                    self.media_actions.append((rdata["inputName"], rdata["mediaAction"]))
                elif rtype == "SendStreamCaption":
                    self.captions.append(str(rdata["captionText"]))
                elif rtype == "SaveReplayBuffer":
                    self.replays_saved += 1
                elif rtype == "GetProfileList":
                    resp = {"currentProfileName": self.profile, "profiles": ["Streaming", "Recording"]}
                elif rtype == "SetCurrentProfile":
                    self.profile = str(rdata["profileName"])
                elif rtype == "GetSceneCollectionList":
                    resp = {"currentSceneCollectionName": self.collection, "sceneCollections": ["Main", "Podcast"]}
                elif rtype == "GetHotkeyList":
                    resp = {"hotkeys": ["OBSBasic.StartStreaming", "OBSBasic.SaveReplayBuffer"]}
                elif rtype == "GetSourceScreenshot":
                    # Minimal valid 1x1 PNG bytes
                    tiny_png = (
                        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
                        b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0\x00\x00\x03\x01\x01\x00\x18\xdd\x8d\xb0"
                        b"\x00\x00\x00\x00IEND\xaeB`\x82"
                    )
                    resp = {"imageData": "data:image/png;base64," + base64.b64encode(tiny_png).decode("ascii")}
                elif rtype in ("GetVersion", "GetStats", "GetStreamStatus", "GetRecordStatus", "GetReplayBufferStatus", "GetVirtualCamStatus", "GetStudioModeEnabled"):
                    resp = {"ok": True}
                else:
                    ok = False
                    comment = f"Unhandled mock RPC: {rtype}"

                conn.sendall(
                    encode_ws_frame(
                        json.dumps(
                            {
                                "op": OP_REQUEST_RESPONSE,
                                "d": {
                                    "requestType": rtype,
                                    "requestId": rid,
                                    "requestStatus": {"result": ok, "code": 100 if ok else 600, "comment": comment},
                                    "responseData": resp,
                                },
                            }
                        ).encode("utf-8"),
                        opcode=0x1,
                        mask=False,
                    )
                )


class TestVanillaOBSMCP(unittest.TestCase):
    def test_no_ctypes_or_input_or_vision_code(self) -> None:
        import obs_mcp
        pkg_dir = Path(obs_mcp.__file__).resolve().parent
        for py in pkg_dir.glob("*.py"):
            src = py.read_text(encoding="utf-8")
            self.assertNotIn("import ctypes", src, f"{py.name} should not use ctypes")
            self.assertNotIn("SendInput", src, f"{py.name} should not inject input")
            self.assertNotIn("BitBlt", src, f"{py.name} should not capture screen")

    def test_streaming_features_and_toggleable_peeks(self) -> None:
        srv = MockVanillaOBSServer(password="live123")
        srv.start()
        obs = OBSClient(host="127.0.0.1", port=srv.port, password="live123", allow_peeks=True)
        try:
            obs.connect()

            # Peeks ON by default -> works cleanly
            shot = obs.get_source_peek("Live")
            self.assertTrue(shot["bytes"].startswith(b"\x89PNG\r\n\x1a\n"))

            # Toggle peeks OFF -> both get_source_peek and raw screenshot RPCs are blocked
            obs.set_allow_peeks(False)
            self.assertFalse(obs.allow_peeks)
            with self.assertRaises(OBSWebSocketError):
                obs.get_source_peek("Live")
            with self.assertRaises(OBSWebSocketError):
                obs.call("GetSourceScreenshot", {"sourceName": "Live", "imageFormat": "png"})
            with self.assertRaises(OBSWebSocketError):
                obs.call("SaveSourceScreenshot", {"sourceName": "Live", "imageFilePath": "x.png"})

            # Toggle peeks back ON -> works again
            obs.set_allow_peeks(True)
            shot2 = obs.get_source_peek("Live")
            self.assertEqual(shot2["mime_type"], "image/png")

            # Transitions & filters
            obs.set_transition("Cut", duration_ms=150)
            self.assertEqual((srv.transition, srv.transition_ms), ("Cut", 150))
            obs.set_source_filter_enabled("Webcam", "Blur", True)
            self.assertTrue(srv.filters[("Webcam", "Blur")])

            # Audio mixer
            mixer = obs.get_audio_mixer()
            self.assertEqual(len(mixer), 2)
            obs.set_input_volume("Desktop Audio", volume_db=-14.0)
            self.assertEqual(srv.volumes_db["Desktop Audio"], -14.0)

            # Multi-step streaming macro
            macro_res = obs.run_macro(
                [
                    {"op": "scene", "scene_name": "BRB"},
                    {"op": "mute", "input_name": "Mic/Aux", "muted": True},
                    {"op": "text", "input_name": "Banner", "text": "BRB in 5!"},
                    {"op": "media", "input_name": "BRB_Music", "action": "play"},
                    {"op": "caption", "text": "Be right back!"},
                    {"op": "stream", "action": "save_replay"},
                ]
            )
            self.assertEqual(macro_res["steps_executed"], 6)
            self.assertEqual(srv.current_scene, "BRB")
            self.assertTrue(srv.muted["Mic/Aux"])
            self.assertEqual(srv.text_sources["Banner"], "BRB in 5!")
            self.assertEqual(srv.media_actions[0], ("BRB_Music", "OBS_WEBSOCKET_MEDIA_INPUT_ACTION_PLAY"))
            self.assertEqual(srv.captions, ["Be right back!"])
            self.assertEqual(srv.replays_saved, 1)

            # Live events
            ev_flag = threading.Event()
            obs.add_event_listener(lambda _t, _d: ev_flag.set())
            srv.push_event("StreamStateChanged", {"outputActive": True})
            self.assertTrue(ev_flag.wait(2.0))
            self.assertEqual(obs.get_recent_events()[0]["event_type"], "StreamStateChanged")
        finally:
            obs.disconnect()
            srv.stop()

    def test_mcp_stdio_protocol_and_peek_toggle(self) -> None:
        srv = MockVanillaOBSServer(password="pw")
        srv.start()
        obs = OBSClient(host="127.0.0.1", port=srv.port, password="pw", allow_peeks=True)
        mcp = StdioMCPFallbackServer(obs)

        reqs = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "obs_connect", "arguments": {"action": "connect"}}},
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "obs_scenes", "arguments": {"action": "switch", "scene_name": "Ending"}}},
            {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "obs_peek", "arguments": {"source_name": "Live"}}},
            {"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "obs_connect", "arguments": {"action": "set_peeks", "allow_peeks": False}}},
            {"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"name": "obs_peek", "arguments": {"source_name": "Live"}}},
        ]
        stdin_buf = io.StringIO("\n".join(json.dumps(r) for r in reqs) + "\n")
        stdout_buf = io.StringIO()
        try:
            mcp.run_stdio(stdin=stdin_buf, stdout=stdout_buf)
        finally:
            srv.stop()

        resps = [json.loads(line) for line in stdout_buf.getvalue().splitlines() if line.strip()]
        self.assertEqual(len(resps), 7)
        self.assertEqual(resps[0]["result"]["serverInfo"]["name"], "VanillaOBSMCP")

        # Verify exact 14 vanilla OBS tools and zero input-hook tools
        tool_names = {t["name"] for t in resps[1]["result"]["tools"]}
        self.assertEqual(len(tool_names), 14)
        self.assertIn("obs_peek", tool_names)
        for name in tool_names:
            self.assertTrue(name.startswith("obs_"), f"Unexpected non-OBS tool: {name}")

        # Scene switched
        self.assertEqual(srv.current_scene, "Ending")

        # obs_peek with peeks ON returns text metadata + native MCP Image block
        self.assertFalse(resps[4]["result"]["isError"])
        peek_content = resps[4]["result"]["content"]
        self.assertEqual(len(peek_content), 2)
        self.assertEqual(peek_content[1]["type"], "image")
        self.assertEqual(peek_content[1]["mimeType"], "image/png")
        self.assertTrue(base64.b64decode(peek_content[1]["data"]).startswith(b"\x89PNG\r\n\x1a\n"))

        # Toggle peeks OFF -> obs_peek cleanly blocked
        self.assertFalse(resps[5]["result"]["isError"])
        self.assertTrue(resps[6]["result"]["isError"])
        self.assertIn("turned OFF", resps[6]["result"]["content"][0]["text"])

    def test_fastmcp_server_registration(self) -> None:
        try:
            import mcp  # noqa: F401
        except ImportError:
            self.skipTest("mcp package not installed")
        from obs_mcp.server import create_fastmcp_server

        fastmcp_srv, _client = create_fastmcp_server()
        tools = fastmcp_srv._tool_manager.list_tools()
        self.assertEqual(len(tools), 14)
        self.assertIn("obs_connect", {t.name for t in tools})
        self.assertIn("obs_peek", {t.name for t in tools})


if __name__ == "__main__":
    unittest.main()
