"""Unit tests for tmux_mcp.client using an injected command runner."""

import unittest

from tmux_mcp.client import TmuxManager, clean_terminal_output, dispatch_tmux_tool
from tmux_mcp.clipboard import AdminClipboard


class TestTmuxManager(unittest.TestCase):
    def test_socket_flags_and_commands(self):
        seen = []

        def fake_runner(cmd):
            seen.append(cmd)
            if "list-windows" in cmd:
                return {"success": True, "stdout": "0|main|1\n1|logs|0", "stderr": "", "returncode": 0}
            if "list-panes" in cmd:
                return {"success": True, "stdout": "0|%0|bash|1", "stderr": "", "returncode": 0}
            if "capture-pane" in cmd:
                return {"success": True, "stdout": "ready>", "stderr": "", "returncode": 0}
            return {"success": True, "stdout": "ok", "stderr": "", "returncode": 0}

        tm = TmuxManager(default_session="santa", socket_name="mcp_sock", runner=fake_runner)
        windows = tm.list_windows()
        self.assertEqual(len(windows), 2)
        self.assertTrue(windows[0]["active"])
        self.assertIn("-L", seen[0])
        self.assertIn("mcp_sock", seen[0])

        panes = tm.list_panes("santa:0")
        self.assertEqual(panes[0]["command"], "bash")

        sync = tm.set_synchronize_panes("santa:0", True)
        self.assertEqual(sync["synchronize_panes"], "on")

        cap = tm.capture_pane("santa:0.0", lines=20)
        self.assertEqual(cap["screen_text"], "ready>")

    def test_send_keys_uses_enter_for_psmux_compat(self):
        seen = []

        def fake_runner(cmd):
            seen.append(cmd)
            return {"success": True, "stdout": "", "stderr": "", "returncode": 0}

        tm = TmuxManager(default_session="santa", runner=fake_runner)
        tm.send_keys("%1", "echo hi", press_enter=True)
        self.assertEqual(seen[-1][-1], "Enter")

        tm.send_keys("%1", "echo hi", press_enter=True, literal=True)
        self.assertEqual(seen[-2][-2:], ["-l", "echo hi"])
        self.assertEqual(seen[-1][-1], "Enter")

    def test_missing_binary_reports_winget_psmux(self):
        from unittest.mock import patch

        tm = TmuxManager()
        with patch.object(tm, "_is_available", return_value=False):
            res = tm._run_tmux(["list-sessions"])
        self.assertFalse(res["success"])
        self.assertIn("winget install psmux", res["error"])

    def test_clean_terminal_output_strips_ansi_and_watch(self):
        noisy = (
            "\x1b[2J\x1b[HEvery 2.0s: nvidia-smi      myhost: Thu Dec 10 12:55:01 2026\n\n"
            "\x1b[32mOK\x1b[0m \x1b]0;window title\x07ready\n"
            "⠋\n"
            "old progress\r100% done   \n\n\n"
            "final line\n"
        )
        cleaned = clean_terminal_output(noisy)
        self.assertNotIn("\x1b", cleaned)
        self.assertNotIn("Every 2.0s:", cleaned)
        self.assertNotIn("⠋", cleaned)
        self.assertNotIn("old progress", cleaned)
        self.assertEqual(cleaned, "OK ready\n100% done\n\nfinal line")

    def test_gemini_cli_tmux_driver_and_recipes(self):
        seen = []

        def fake_runner(cmd):
            seen.append(cmd)
            if "capture-pane" in cmd:
                return {
                    "success": True,
                    "stdout": "Every 1.0s: gemini\n\x1b[36mGemini:\x1b[0m All checks pass!",
                    "stderr": "",
                    "returncode": 0,
                }
            return {"success": True, "stdout": "ok", "stderr": "", "returncode": 0}

        tm = TmuxManager(default_session="santa", runner=fake_runner)

        guide = dispatch_tmux_tool("tmux_gemini_cli", {"action": "guide"}, tm)
        self.assertIn("gemini mcp add --transport http", guide["guide"])

        launch = dispatch_tmux_tool("tmux_gemini_cli", {"action": "launch", "target": "santa:gemini", "model": "gemini-2.5-pro"}, tm)
        self.assertTrue(launch["success"])
        self.assertIn("NO_COLOR=1 gemini -m gemini-2.5-pro", launch["launched_command"])

        hl = dispatch_tmux_tool("tmux_gemini_cli", {"action": "prompt", "target": "santa:gemini", "prompt": "Check logs", "headless": True, "output_format": "json"}, tm)
        self.assertEqual(hl["mode"], "gemini_cli_headless")

        peek = dispatch_tmux_tool("tmux_gemini_cli", {"action": "peek", "target": "santa:gemini", "lines": 40}, tm)
        self.assertEqual(peek["screen_text"], "Gemini: All checks pass!")

        stop = dispatch_tmux_tool("tmux_gemini_cli", {"action": "stop", "target": "santa:gemini"}, tm)
        self.assertEqual(stop["control_key"], "C-c")

        cb = AdminClipboard()
        keys = [r["key"] for r in cb.list_recipes()]
        self.assertIn("gemini_cli_cheatsheet", keys)
        self.assertIn("gemini_cli_mcp_connect", keys)
        self.assertIn("gemini_cli_tmux_driver", keys)


if __name__ == "__main__":
    unittest.main()
