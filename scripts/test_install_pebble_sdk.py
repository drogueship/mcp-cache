"""Unit tests for scripts/install_pebble_sdk.py (zero-dependency Pebble SDK & emulator installer)."""

from __future__ import annotations

import subprocess
import unittest
from unittest.mock import MagicMock

import install_pebble_sdk as installer


class TestInstallPebbleSdk(unittest.TestCase):
    def test_parse_glibc_version(self):
        self.assertEqual(installer.parse_glibc_version("ldd (Debian GLIBC 2.41-6) 2.41"), (2, 41))
        self.assertEqual(installer.parse_glibc_version("ldd (Ubuntu GLIBC 2.35-0ubuntu3) 2.35"), (2, 35))
        self.assertEqual(installer.parse_glibc_version("ldd (GNU libc) 2.39"), (2, 39))

    def test_select_system_packages_handles_trixie_fedora_and_macos(self):
        trixie = installer.select_system_packages(
            "linux",
            {"ID": "debian", "VERSION_ID": "13", "VERSION_CODENAME": "trixie"},
        )
        self.assertEqual(trixie["manager"], "apt-get")
        self.assertIn("libglib2.0-0t64", trixie["packages"])
        self.assertIn("libsndio7.0", trixie["packages"])

        fedora = installer.select_system_packages("linux", {"ID": "fedora", "VERSION_ID": "41"})
        self.assertEqual(fedora["manager"], "dnf")
        self.assertIn("sndio", fedora["packages"])

        mac = installer.select_system_packages("darwin")
        self.assertEqual(mac["manager"], "brew")
        self.assertEqual(mac["packages"], ["node", "libpng"])

    def test_plan_install_steps_for_fresh_debian_trixie(self):
        env_info = {
            "host_os": "linux",
            "execution_mode": "native",
            "wsl_distro": None,
            "wsl_available": False,
            "glibc_ok": True,
            "has_uv": False,
            "has_pebble": False,
            "active_sdks": [],
            "system_packages": installer.select_system_packages(
                "linux", {"ID": "debian", "VERSION_ID": "13", "VERSION_CODENAME": "trixie"}
            ),
        }
        steps = installer.plan_install_steps(env_info)
        ids = [s["id"] for s in steps]
        self.assertEqual(ids, ["system_deps", "install_uv", "install_pebble_tool", "install_pebble_sdk", "verify"])
        self.assertIn("--python 3.13", steps[2]["shell_command"])
        self.assertIn("libglib2.0-0t64", steps[0]["shell_command"])

    def test_plan_install_steps_for_windows_wsl2_uses_root_only_for_apt(self):
        env_info = {
            "host_os": "windows",
            "execution_mode": "wsl",
            "wsl_distro": "Debian",
            "wsl_available": True,
            "glibc_ok": True,
            "has_uv": False,
            "has_pebble": False,
            "active_sdks": [],
            "system_packages": installer.select_system_packages("linux", {"ID": "debian", "VERSION_ID": "13"}),
        }
        steps = installer.plan_install_steps(env_info)
        sys_step = next(s for s in steps if s["id"] == "system_deps")
        uv_step = next(s for s in steps if s["id"] == "install_uv")
        self.assertIn("-u", sys_step["command"])
        self.assertIn("root", sys_step["command"])
        self.assertIn("-d", uv_step["command"])
        self.assertIn("Debian", uv_step["command"])
        self.assertNotIn("root", uv_step["command"])

    def test_plan_install_steps_skips_already_installed_components(self):
        env_info = {
            "host_os": "linux",
            "execution_mode": "native",
            "wsl_distro": None,
            "wsl_available": False,
            "glibc_ok": True,
            "has_uv": True,
            "has_pebble": True,
            "active_sdks": ["4.44 (active)"],
            "system_packages": installer.select_system_packages("linux", {"ID": "debian", "VERSION_ID": "13"}),
        }
        steps = installer.plan_install_steps(env_info, skip_system_deps=True)
        self.assertEqual([s["id"] for s in steps], ["verify"])

    def test_execute_steps_dry_run_and_real_runner(self):
        steps = [{"id": "verify", "description": "Verify", "command": ["sh", "-c", "pebble --version"]}]
        mock_runner = MagicMock()
        dry_res = installer.execute_steps(steps, dry_run=True, runner=mock_runner)
        self.assertTrue(dry_res[0]["ok"])
        self.assertFalse(dry_res[0]["executed"])
        mock_runner.assert_not_called()

        mock_runner.return_value = subprocess.CompletedProcess(steps[0]["command"], 0, stdout="Pebble Tool v5.1", stderr="")
        live_res = installer.execute_steps(steps, dry_run=False, runner=mock_runner)
        self.assertTrue(live_res[0]["ok"])
        self.assertTrue(live_res[0]["executed"])
        mock_runner.assert_called_once()


if __name__ == "__main__":
    unittest.main()
