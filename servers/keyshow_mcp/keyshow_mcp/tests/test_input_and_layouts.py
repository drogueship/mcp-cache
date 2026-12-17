"""Tests for layouts, InputTracker telemetry/triggers, and InputController safety."""

from __future__ import annotations

import ctypes
import sys
import unittest

from keyshow_mcp.input_control import INPUT, InputController, InputSafetyError
from keyshow_mcp.input_tracker import InputTracker
from keyshow_mcp.layouts import VK_MAP, parse_combo, resolve_vk_name, vk_from_raw_keyboard


class TestLayoutsAndInput(unittest.TestCase):
    def test_resolve_aliases_and_combos(self) -> None:
        self.assertEqual(resolve_vk_name("ctrl"), "LCTRL")
        self.assertEqual(resolve_vk_name("return"), "ENTER")
        self.assertEqual(resolve_vk_name("left_click"), "LMB")
        self.assertEqual(resolve_vk_name("f13"), "F13")
        self.assertEqual(resolve_vk_name("mute"), "VOL_MUTE")
        self.assertEqual(parse_combo("ctrl+shift+f13"), ["LCTRL", "LSHIFT", "F13"])
        self.assertEqual(parse_combo(["Alt", "Enter"]), ["LALT", "ENTER"])
        with self.assertRaises(ValueError):
            resolve_vk_name("NON_EXISTENT_KEY_XYZ")

    def test_raw_keyboard_distinction(self) -> None:
        self.assertEqual(vk_from_raw_keyboard(0x0D, 0x1C, 0x00), "ENTER")
        self.assertEqual(vk_from_raw_keyboard(0x0D, 0x1C, 0x02), "NUM_ENTER")
        self.assertEqual(vk_from_raw_keyboard(0x10, 0x2A, 0x00), "LSHIFT")
        self.assertEqual(vk_from_raw_keyboard(0x10, 0x36, 0x00), "RSHIFT")
        self.assertEqual(vk_from_raw_keyboard(0x11, 0x1D, 0x00), "LCTRL")
        self.assertEqual(vk_from_raw_keyboard(0x11, 0x1D, 0x02), "RCTRL")
        self.assertEqual(vk_from_raw_keyboard(0x12, 0x38, 0x00), "LALT")
        self.assertEqual(vk_from_raw_keyboard(0x12, 0x38, 0x02), "RALT")

    def test_win32_input_struct_size(self) -> None:
        expected = 40 if ctypes.sizeof(ctypes.c_void_p) == 8 else 28
        self.assertEqual(ctypes.sizeof(INPUT), expected)
        self.assertIn("F24", VK_MAP)

    def test_tracker_events_metrics_and_triggers(self) -> None:
        tracker = InputTracker(start_hook=False)
        fired: list[tuple[str, tuple[str, ...]]] = []
        tracker.register_trigger("clip", "CTRL+SHIFT+R", lambda tid, combo: fired.append((tid, combo)), cooldown_s=0.0)

        tracker.inject_synthetic_event("key_down", "LCTRL")
        tracker.inject_synthetic_event("key_down", "LSHIFT")
        tracker.inject_synthetic_event("key_down", "R")
        tracker.inject_synthetic_event("key_up", "R")
        tracker.inject_synthetic_event("mouse_down", "LMB")
        tracker.inject_synthetic_event("mouse_up", "LMB")

        self.assertEqual(len(fired), 1)
        self.assertEqual(fired[0][0], "clip")
        self.assertEqual(fired[0][1], ("LCTRL", "LSHIFT", "R"))

        events = tracker.get_recent_events(limit=10)
        self.assertEqual(len(events), 6)
        mouse_events = tracker.get_recent_events(kinds=["mouse_down"])
        self.assertEqual(len(mouse_events), 1)

        metrics = tracker.get_metrics(window_seconds=60.0)
        self.assertEqual(metrics["total_key_presses"], 3)
        self.assertEqual(metrics["total_mouse_clicks"], 1)
        self.assertGreaterEqual(metrics["apm"], 4.0)

    def test_controller_dry_run_and_safety(self) -> None:
        ctrl = InputController(armed=True, dry_run=True)
        self.assertTrue(ctrl.press_key("SPACE", hold_ms=0)["ok"])
        self.assertTrue(ctrl.hotkey("CTRL+C", hold_ms=0)["ok"])
        self.assertTrue(ctrl.type_text("Hello OBS!", interval_ms=0)["ok"])
        self.assertTrue(ctrl.move_mouse(100, 200)["ok"])
        self.assertTrue(ctrl.mouse_click("LMB", x=100, y=200, hold_ms=0)["ok"])
        self.assertTrue(ctrl.mouse_scroll(-3)["ok"])

        ctrl.key_down("LSHIFT")
        self.assertIn("LSHIFT", ctrl.status()["held_keys"])

        panic = ctrl.panic_stop("unit_test")
        self.assertFalse(panic["armed"])
        self.assertTrue(panic["panic_triggered"])
        self.assertIn("LSHIFT", panic["released_keys"])
        self.assertEqual(ctrl.status()["held_keys"], [])

        with self.assertRaises(InputSafetyError):
            ctrl.press_key("A", hold_ms=0)

        ctrl.set_armed(True)
        self.assertTrue(ctrl.press_key("A", hold_ms=0)["ok"])


if __name__ == "__main__":
    unittest.main()
