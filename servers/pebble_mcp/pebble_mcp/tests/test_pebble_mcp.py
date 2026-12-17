"""Unit tests for pebble_mcp.client using an injected command runner, WSL bridge checks, and local docs."""

import tempfile
import unittest
from pathlib import Path

from pebble_mcp.client import (
    ALLOY_PLATFORMS,
    PEBBLE_PLATFORMS,
    PebbleManager,
    dispatch_pebble_tool,
    to_wsl_path,
)


class TestPebbleManager(unittest.TestCase):
    def test_wsl_path_translation_and_command_wrapping(self):
        self.assertEqual(to_wsl_path(r"C:\Users\dev\watch"), "/mnt/c/Users/dev/watch")
        self.assertEqual(to_wsl_path("D:/projects/app/shot.png"), "/mnt/d/projects/app/shot.png")
        self.assertEqual(to_wsl_path(r"\\wsl$\Debian\home\user\app"), "/home/user/app")
        self.assertEqual(to_wsl_path(r"\\wsl.localhost\Debian\tmp\x"), "/tmp/x")
        self.assertEqual(to_wsl_path("/home/user/app"), "/home/user/app")
        self.assertEqual(to_wsl_path("-"), "-")

        pm = PebbleManager(default_emulator="emery", use_wsl=True, wsl_distro="Debian", pebble_bin="pebble")
        cmd_no_cwd = pm._build_wsl_command(["sdk", "list"])
        self.assertEqual(cmd_no_cwd[1:4], ["-d", "Debian", "--exec"])
        self.assertEqual(cmd_no_cwd[-3:], ["pebble", "sdk", "list"])

        cmd_with_cwd = pm._build_wsl_command(["build"], cwd=r"C:\Users\dev\watch")
        self.assertIn("/mnt/c/Users/dev/watch", cmd_with_cwd)
        self.assertEqual(cmd_with_cwd[-2:], ["pebble", "build"])

    def test_cli_commands_and_platforms(self):
        self.assertIn("gabbro", PEBBLE_PLATFORMS)
        self.assertEqual(ALLOY_PLATFORMS, ("emery", "gabbro"))
        seen = []

        def fake_runner(cmd, cwd):
            seen.append((cmd, cwd))
            return {"success": True, "stdout": "ok", "stderr": "", "returncode": 0}

        pm = PebbleManager(default_emulator="emery", runner=fake_runner, use_wsl=False)
        pm.new_project("my_watch", template="simple", project_type="watchface", ai=True, cwd="/tmp")
        pm.new_project("alloy_face", template="alloy", project_type="watchface", cwd="/tmp")
        pm.build("/tmp/my_watch", debug=True)
        pm.install("/tmp/my_watch", emulator="gabbro", vnc=True)
        pm.screenshot("shots/out.png", emulator="gabbro", vnc=True)
        pm.emu_battery(45, charging=True)
        pm.emu_bt_connection(False)
        pm.emu_button("select", action="click", duration=150, repeat=2)
        pm.emu_accel("tilt-left")
        pm.emu_tap("z+")
        pm.emu_compass(180, calibration="calibrated")
        pm.emu_time_format("12h")
        pm.emu_set_content_size("large")
        pm.emu_permission("WatchMicrophone", grant=False)
        pm.kill(force=True)
        pm.wipe()

        self.assertEqual(seen[0][0][1:], ["new-project", "--simple", "--ai", "my_watch"])
        self.assertEqual(seen[1][0][1:], ["new-project", "--alloy", "alloy_face"])
        self.assertEqual(seen[2][0][1:], ["build", "--debug"])
        self.assertEqual(seen[3][0][1:], ["install", "--emulator", "gabbro", "--vnc"])
        self.assertEqual(seen[4][0][1:], ["screenshot", "--emulator", "gabbro", "--vnc", "--no-open", "shots/out.png"])
        self.assertEqual(seen[5][0][1:], ["emu-battery", "--emulator", "emery", "--percent", "45", "--charging"])
        self.assertEqual(seen[6][0][1:], ["emu-bt-connection", "--emulator", "emery", "--connected", "no"])
        self.assertEqual(
            seen[7][0][1:],
            ["emu-button", "--emulator", "emery", "--duration", "150", "--repeat", "2", "click", "select"],
        )
        self.assertEqual(seen[8][0][1:], ["emu-accel", "--emulator", "emery", "tilt-left"])
        self.assertEqual(seen[9][0][1:], ["emu-tap", "--emulator", "emery", "--direction", "z+"])
        self.assertEqual(seen[10][0][1:], ["emu-compass", "--emulator", "emery", "--heading", "180", "--calibrated"])
        self.assertEqual(seen[11][0][1:], ["emu-time-format", "--emulator", "emery", "--format", "12h"])
        self.assertEqual(seen[12][0][1:], ["emu-set-content-size", "--emulator", "emery", "large"])
        self.assertEqual(seen[13][0][1:], ["emu-permission", "--emulator", "emery", "WatchMicrophone", "--deny"])
        self.assertEqual(seen[14][0][1:], ["kill", "--force"])
        self.assertEqual(seen[15][0][1:], ["wipe"])

    def test_validation_errors(self):
        pm = PebbleManager(default_emulator="emery", runner=lambda c, w: {"success": True}, use_wsl=False)
        with self.assertRaises(ValueError):
            pm.emu_button("select", action="invalid")
        with self.assertRaises(ValueError):
            pm.emu_button("unknown_btn")
        with self.assertRaises(ValueError):
            pm.emu_accel("sideways")
        with self.assertRaises(ValueError):
            pm.emu_tap("invalid")
        with self.assertRaises(ValueError):
            pm.insert_pin()

    def test_search_local_docs(self):
        from pebble_mcp.client import BUNDLED_DOCS_PATH

        self.assertTrue(BUNDLED_DOCS_PATH.exists())
        res = PebbleManager.search_local_docs("AppMessage", max_matches=3)
        self.assertTrue(res["success"])
        self.assertEqual(res["count"], 3)

        sec = PebbleManager.read_doc_section("Your First Watchface", max_lines=20)
        self.assertTrue(sec["success"])
        self.assertEqual(sec["line_count"], 20)

        guides = PebbleManager.list_guides()
        slugs = [g["slug"] for g in guides]
        self.assertIn("index", slugs)
        self.assertIn("ui_and_graphics", slugs)
        self.assertIn("foundation_and_comms", slugs)

        idx = PebbleManager.get_guide("index", max_lines=30)
        self.assertTrue(idx["success"])
        self.assertIn("Pebble Developer Guides Index", idx["content"])

        g_hits = PebbleManager.search_guides("AppMessage", max_matches=3)
        self.assertTrue(g_hits["success"])
        self.assertEqual(g_hits["count"], 3)

    def test_dispatch_pebble_tools(self):
        seen = []

        def fake_runner(cmd, cwd):
            seen.append(cmd[1:])
            return {"success": True, "stdout": "ok", "stderr": "", "returncode": 0}

        pm = PebbleManager(default_emulator="emery", runner=fake_runner, use_wsl=False)
        doc = dispatch_pebble_tool("pebble_doctor", {}, pm)
        self.assertIn("gabbro", doc["supported_platforms"])
        dispatch_pebble_tool("pebble_sdk", {"action": "list"}, pm)
        dispatch_pebble_tool("pebble_new_project", {"name": "w1", "template": "alloy", "project_type": "watchapp"}, pm)
        dispatch_pebble_tool("pebble_build", {"action": "analyze_size", "project_dir": "."}, pm)
        dispatch_pebble_tool("pebble_package_install", {"package_name": "@rebble/clay"}, pm)
        dispatch_pebble_tool("pebble_install", {"emulator": "gabbro"}, pm)
        dispatch_pebble_tool("pebble_screenshot", {"output_path": "shot.png", "emulator": "chalk"}, pm)
        dispatch_pebble_tool("pebble_logs", {"emulator": "emery", "timeout_seconds": 3}, pm)
        dispatch_pebble_tool("pebble_emulator", {"action": "accel", "direction": "gravity-z"}, pm)
        dispatch_pebble_tool("pebble_emulator", {"action": "tap", "axis": "z", "direction": 1}, pm)
        dispatch_pebble_tool("pebble_emulator", {"action": "button", "button": "up"}, pm)
        dispatch_pebble_tool("pebble_timeline_pin", {"action": "insert", "pin_id": "pin-42", "title": "Hi"}, pm)
        dispatch_pebble_tool("pebble_timeline_pin", {"action": "delete", "pin_id": "pin-42"}, pm)
        dispatch_pebble_tool("pebble_send_app_message", {"int_fields": {"1": 42}, "string_fields": {"2": "ok"}}, pm)
        dispatch_pebble_tool("pebble_kill", {}, pm)
        dispatch_pebble_tool("pebble_wipe", {}, pm)

        self.assertEqual(seen, [
            ["doctor"],
            ["sdk", "list"],
            ["new-project", "--alloy", "w1"],
            ["analyze-size"],
            ["package", "install", "@rebble/clay"],
            ["install", "--emulator", "gabbro"],
            ["screenshot", "--emulator", "chalk", "--no-open", "shot.png"],
            ["logs", "--emulator", "emery", "--no-color"],
            ["emu-accel", "--emulator", "emery", "gravity-z"],
            ["emu-tap", "--emulator", "emery", "--direction", "z+"],
            ["emu-button", "--emulator", "emery", "click", "up"],
            ["insert-pin", "--emulator", "emery", "-", "--id", "pin-42"],
            ["delete-pin", "--emulator", "emery", "--id", "pin-42"],
            ["send-app-message", "--emulator", "emery", "--int", "1=42", "--string", "2=ok"],
            ["kill"],
            ["wipe"],
        ])

        self.assertTrue(dispatch_pebble_tool("pebble_search_docs", {"query": "AppMessage", "max_matches": 2}, pm)["success"])
        self.assertTrue(dispatch_pebble_tool("pebble_read_doc_section", {"heading_query": "Your First Watchface", "max_lines": 10}, pm)["success"])
        guides_list = dispatch_pebble_tool("pebble_guides", {"action": "list"}, pm)
        self.assertGreaterEqual(len(guides_list["guides"]), 7)

    def test_get_setup_guide(self):
        real = PebbleManager.get_setup_guide()
        self.assertTrue(real["success"])
        self.assertIn("WSL2", real["content"])

        with tempfile.TemporaryDirectory() as tmp:
            fake_readme = Path(tmp) / "README.md"
            fake_readme.write_text("# Pebble Setup\n", encoding="utf-8")
            res = PebbleManager.get_setup_guide(readme_path=fake_readme)
            self.assertTrue(res["success"])
            self.assertIn("Pebble Setup", res["content"])


if __name__ == "__main__":
    unittest.main()
