"""End-to-end tests for OverlayBridge, StreamDirector, and MCP JSON-RPC 2.0 server."""

from __future__ import annotations

import base64
import io
import json
import tempfile
import time
import unittest
from pathlib import Path

from keyshow_mcp.overlay_bridge import OverlayBridgeClient, OverlayBridgeServer
from keyshow_mcp.server import StdioMCPFallbackServer
from keyshow_mcp.service import KeyShowMCPService
try:
    from keyshow_mcp.tests.test_obs_protocol import MockOBSv5Server
except ImportError:
    from tests.test_obs_protocol import MockOBSv5Server


class TestMCPServerAndStreamDirector(unittest.TestCase):
    def test_overlay_bridge_roundtrip(self) -> None:
        srv = OverlayBridgeServer(port=0, state_provider=lambda: {"theme": "cyber", "layout": "full"})
        port = srv.start()
        try:
            client = OverlayBridgeClient(port=port)
            st = client.send("status")
            self.assertTrue(st["ok"])
            self.assertEqual(st["overlay"]["theme"], "cyber")

            res = client.send("banner", text="AI Co-Host Online!", duration_s=3.0)
            self.assertTrue(res["ok"])
            queued = srv.command_queue.get(timeout=1.0)
            self.assertEqual(queued["cmd"], "banner")
            self.assertEqual(queued["text"], "AI Co-Host Online!")
        finally:
            srv.stop()

    def test_stream_director_triggers_panic_and_scene_sync(self) -> None:
        obs_mock = MockOBSv5Server(password="pw")
        obs_mock.start()
        ov_srv = OverlayBridgeServer(port=0, state_provider=lambda: {"theme": "cyber"})
        ov_port = ov_srv.start()

        with tempfile.TemporaryDirectory() as tmp:
            svc = KeyShowMCPService(
                start_input_hook=False,
                armed=True,
                dry_run_input=True,
                obs_host="127.0.0.1",
                obs_port=obs_mock.port,
                obs_password="pw",
                overlay_port=ov_port,
                captures_dir=Path(tmp),
            )
            try:
                svc.obs.connect()

                # 1. Bind hotkey trigger -> OBS scene switch
                svc.bind_stream_trigger(
                    trigger_id="go_brb",
                    combo="CTRL+SHIFT+F13",
                    action="obs_scene",
                    params={"scene_name": "BRB"},
                    cooldown_s=0.0,
                )
                svc.tracker.inject_synthetic_event("key_down", "LCTRL")
                svc.tracker.inject_synthetic_event("key_down", "LSHIFT")
                svc.tracker.inject_synthetic_event("key_down", "F13")
                self.assertEqual(obs_mock.current_scene, "BRB")
                self.assertEqual(len(svc.list_stream_triggers()["recent_firings"]), 1)

                # Release modifiers before panic test
                svc.tracker.inject_synthetic_event("key_up", "F13")
                svc.tracker.inject_synthetic_event("key_up", "LSHIFT")
                svc.tracker.inject_synthetic_event("key_up", "LCTRL")

                # 2. Configure OBS scene -> Overlay layout/theme sync
                svc.set_scene_layout_sync({"Coding": {"layout": "full", "theme": "arctic"}})
                obs_mock.push_event("CurrentProgramSceneChanged", {"sceneName": "Coding"})
                time.sleep(0.2)
                cmds = []
                while not ov_srv.command_queue.empty():
                    cmds.append(ov_srv.command_queue.get_nowait())
                cmd_names = [c["cmd"] for c in cmds]
                self.assertIn("obs_badge", cmd_names)
                self.assertIn("set_layout", cmd_names)
                self.assertIn("set_theme", cmd_names)

                # 3. Built-in panic hotkey disarms input controller
                self.assertTrue(svc.controller.status()["armed"])
                svc.tracker.inject_synthetic_event("key_down", "LCTRL")
                svc.tracker.inject_synthetic_event("key_down", "LALT")
                svc.tracker.inject_synthetic_event("key_down", "PAUSE")
                self.assertFalse(svc.controller.status()["armed"])
                self.assertTrue(svc.controller.status()["panic_triggered"])
            finally:
                svc.shutdown()
                ov_srv.stop()
                obs_mock.stop()

    def test_mcp_stdio_protocol_end_to_end(self) -> None:
        obs_mock = MockOBSv5Server(password="pw")
        obs_mock.start()
        with tempfile.TemporaryDirectory() as tmp:
            svc = KeyShowMCPService(
                start_input_hook=False,
                armed=True,
                dry_run_input=True,
                obs_host="127.0.0.1",
                obs_port=obs_mock.port,
                obs_password="pw",
                captures_dir=Path(tmp),
            )
            server = StdioMCPFallbackServer(svc)

            requests = [
                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
                {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "input_metrics", "arguments": {}}},
                {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "obs_connect", "arguments": {"action": "connect"}}},
                {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "watch_webcam", "arguments": {"backend": "obs"}}},
                {"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "input_key", "arguments": {"key": "CTRL+S", "hold_ms": 0}}},
            ]
            stdin_buf = io.StringIO("\n".join(json.dumps(r) for r in requests) + "\n")
            stdout_buf = io.StringIO()
            try:
                server.run_stdio(stdin=stdin_buf, stdout=stdout_buf)
            finally:
                obs_mock.stop()

            responses = [json.loads(line) for line in stdout_buf.getvalue().splitlines() if line.strip()]
            self.assertEqual(len(responses), 6)  # notification produces no response

            # 1. initialize
            self.assertEqual(responses[0]["result"]["serverInfo"]["name"], "KeyShowMCP")

            # 2. tools/list
            tools = responses[1]["result"]["tools"]
            tool_names = {t["name"] for t in tools}
            self.assertEqual(len(tools), 23)
            for expected in ("input_state", "watch_screen", "watch_webcam", "watch_obs_source", "obs_scenes", "overlay_control", "stream_trigger"):
                self.assertIn(expected, tool_names)

            # 3. input_metrics
            self.assertFalse(responses[2]["result"]["isError"])
            metrics = json.loads(responses[2]["result"]["content"][0]["text"])
            self.assertIn("apm", metrics)

            # 4. obs_connect
            obs_conn = json.loads(responses[3]["result"]["content"][0]["text"])
            self.assertTrue(obs_conn["connected"])

            # 5. watch_webcam via OBS source returns BOTH text metadata AND native MCP Image block!
            cam_content = responses[4]["result"]["content"]
            self.assertEqual(len(cam_content), 2)
            self.assertEqual(cam_content[0]["type"], "text")
            self.assertEqual(cam_content[1]["type"], "image")
            self.assertEqual(cam_content[1]["mimeType"], "image/png")
            img_bytes = base64.b64decode(cam_content[1]["data"])
            self.assertTrue(img_bytes.startswith(b"\x89PNG\r\n\x1a\n"))

            # 6. input_key dry-run
            key_res = json.loads(responses[5]["result"]["content"][0]["text"])
            self.assertTrue(key_res["ok"])
            self.assertEqual(key_res["keys"], ["LCTRL", "S"])


if __name__ == "__main__":
    unittest.main()
