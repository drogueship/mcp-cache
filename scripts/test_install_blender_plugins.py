"""Unit tests for scripts/install_blender_plugins.py (zero-dependency Blender/UPBGE plugin installer)."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

import install_blender_plugins as installer


class TestInstallBlenderPlugins(unittest.TestCase):
    def test_parse_version_output_distinguishes_blender_and_upbge(self):
        b43 = installer.parse_version_output("Blender 4.3.2\n\tbuild date: 2024-12-16\n", Path("/usr/bin/blender"))
        self.assertEqual(b43["host_kind"], "blender")
        self.assertEqual(b43["version"], (4, 3, 2))
        self.assertTrue(b43["supports_extensions_cli"])

        u36 = installer.parse_version_output(
            "Blender 3.6.1\n\tbuild branch: upbge-0.36\n",
            Path("/home/user/apps/upbge-0.36.1/blender"),
        )
        self.assertEqual(u36["host_kind"], "upbge")
        self.assertEqual(u36["version"], (3, 6, 1))
        self.assertFalse(u36["supports_extensions_cli"])

        u44 = installer.parse_version_output(
            "Blender 4.4.0\nUPBGE 0.44\n",
            Path("/opt/upbge-0.44/blender"),
        )
        self.assertEqual(u44["host_kind"], "upbge")
        self.assertEqual(u44["version"], (4, 4, 0))
        self.assertTrue(u44["supports_extensions_cli"])

    def test_select_plugin_archive_verifies_real_dist_zips_and_sha256(self):
        upbge_legacy = installer.select_plugin_archive("upbge", (3, 6, 1))
        self.assertTrue(upbge_legacy["sha256_verified"])
        self.assertEqual(upbge_legacy["install_method"], "legacy_bpy")
        self.assertTrue(upbge_legacy["archive_path"].endswith("upbge_mcp_legacy-1.3.0.zip"))

        upbge_modern = installer.select_plugin_archive("upbge", (4, 2, 0))
        self.assertTrue(upbge_modern["sha256_verified"])
        self.assertEqual(upbge_modern["install_method"], "extension_cli")
        self.assertTrue(upbge_modern["archive_path"].endswith("upbge_mcp-1.3.0.zip"))

        armory_legacy = installer.select_plugin_archive("armory", (3, 6, 12))
        self.assertTrue(armory_legacy["sha256_verified"])
        self.assertEqual(armory_legacy["install_method"], "legacy_bpy")
        self.assertTrue(armory_legacy["archive_path"].endswith("armory_mcp_legacy-1.3.0.zip"))

        armory_432 = installer.select_plugin_archive("armory", (4, 3, 2))
        self.assertTrue(armory_432["sha256_verified"])
        self.assertEqual(armory_432["install_method"], "extension_cli")
        self.assertTrue(armory_432["archive_path"].endswith("armory_mcp-1.3.0.zip"))

    def test_install_into_host_uses_extension_cli_for_4_3_2_and_legacy_for_3_6(self):
        captured = []

        def fake_runner(argv, **kwargs):
            captured.append((argv, kwargs.get("env", {})))
            return subprocess.CompletedProcess(argv, 0, stdout="ok", stderr="")

        host_432 = {
            "ok": True,
            "executable": "/usr/bin/blender",
            "host_kind": "blender",
            "version": (4, 3, 2),
            "version_str": "4.3.2",
        }
        res_432 = installer.install_into_host(host_432, "armory", dry_run=False, runner=fake_runner)
        self.assertTrue(res_432["ok"])
        self.assertEqual(res_432["install_method"], "extension_cli")
        self.assertEqual(captured[0][0][1:7], ["--command", "extension", "install-file", "-r", "user_default", "--enable"])
        self.assertTrue(captured[0][0][7].endswith("armory_mcp-1.3.0.zip"))

        host_36 = {
            "ok": True,
            "executable": "/home/user/apps/upbge-0.36.1/blender",
            "host_kind": "upbge",
            "version": (3, 6, 1),
            "version_str": "3.6.1",
        }
        res_36 = installer.install_into_host(host_36, "upbge", dry_run=False, runner=fake_runner)
        self.assertTrue(res_36["ok"])
        self.assertEqual(res_36["install_method"], "legacy_bpy")
        self.assertEqual(captured[1][0][1:3], ["--background", "--python-expr"])
        self.assertEqual(captured[1][1]["MCP_ADDON_MODULE"], "upbge_mcp")
        self.assertTrue(captured[1][1]["MCP_ADDON_PATH"].endswith("upbge_mcp_legacy-1.3.0.zip"))

    def test_install_armory_sdk_sets_env_vars_cleanly(self):
        captured = []

        def fake_runner(argv, **kwargs):
            captured.append((argv, kwargs.get("env", {})))
            return subprocess.CompletedProcess(argv, 0, stdout="installed", stderr="")

        host_432 = {"ok": True, "executable": "/usr/bin/blender", "host_kind": "blender", "version": (4, 3, 2), "version_str": "4.3.2"}
        res = installer.install_armory_sdk_into_host(
            host_432,
            armory_py=Path("/home/user/ArmorySDK/armsdk/armory.py"),
            sdk_path=Path("/home/user/ArmorySDK/armsdk"),
            dry_run=False,
            runner=fake_runner,
        )
        self.assertTrue(res["ok"])
        self.assertEqual(captured[0][1]["MCP_ADDON_MODULE"], "armory")
        self.assertEqual(captured[0][1]["MCP_ADDON_PATH"], "/home/user/ArmorySDK/armsdk/armory.py")
        self.assertEqual(captured[0][1]["MCP_ARMORY_SDK_PATH"], "/home/user/ArmorySDK/armsdk")

    def test_dry_run_never_invokes_subprocess(self):
        mock_runner = MagicMock()
        host_432 = {"ok": True, "executable": "/usr/bin/blender", "host_kind": "blender", "version": (4, 3, 2), "version_str": "4.3.2"}
        res = installer.install_into_host(host_432, "armory", dry_run=True, runner=mock_runner)
        self.assertTrue(res["ok"])
        self.assertFalse(res["executed"])
        mock_runner.assert_not_called()

    def test_inspect_host_handles_missing_executable(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = installer.inspect_host(Path(tmp) / "does-not-exist")
            self.assertFalse(res["ok"])
            self.assertIn("not found", res["error"])


if __name__ == "__main__":
    unittest.main()
