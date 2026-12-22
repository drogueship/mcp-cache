"""Unit tests for standalone hinged_firewall (default admin config generator, --no-root flag, opt-in live apply)."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from hinged_firewall import FirewallTelemetry, HingedDB, HingedFirewall, InstallerAuditor, LogMonitor, config
from hinged_firewall.cli import build_parser
from hinged_firewall.server import build_tool_registry


class TestHingedFirewallConfigGenerator(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmpdir.name, "test_hinged.db")
        self.db = HingedDB(db_path=self.db_path, use_mysql=False)
        self.fw = HingedFirewall(db=self.db)

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_defaults_to_config_generator_with_no_root(self):
        policy = self.fw.get_execution_policy(platform_name="posix")
        self.assertEqual(policy["mode"], "config_generator")
        self.assertTrue(policy["no_root"])
        self.assertTrue(policy["dry_run"])
        self.assertFalse(policy["can_execute_live"])

    def test_generate_admin_config_bundle_writes_all_files_without_root(self):
        self.fw.propose_allow("198.51.100.10", "Admin workstation")
        denied = self.fw.propose_deny("203.0.113.55", "SSH brute force")
        self.fw.authorize_decision(denied["entry_id"], "approved", reviewer="admin")

        out_dir = os.path.join(self.tmpdir.name, "bundle")
        res = self.fw.generate_admin_config_bundle(
            output_dir=out_dir,
            protected_ports=[22, 504],
            enable_cloudflare=True,
            enable_ipv6=True,
            write_files=True,
        )
        self.assertTrue(res["success"])
        self.assertEqual(res["mode"], "config_generator")
        self.assertFalse(res["root_used"])
        self.assertTrue(os.path.isfile(os.path.join(out_dir, "etc", "nftables.nft")))
        self.assertTrue(os.path.isfile(os.path.join(out_dir, "scripts", "nft-atomic-reload.sh")))
        self.assertTrue(os.path.isfile(os.path.join(out_dir, "etc", "fail2ban", "jail.d", "hinged.local")))
        self.assertTrue(os.path.isfile(os.path.join(out_dir, "etc", "fail2ban", "filter.d", "hinged-allow.conf")))
        self.assertTrue(os.path.isfile(os.path.join(out_dir, "etc", "syslog-ng", "conf.d", "hinged-nftables.conf")))
        self.assertTrue(os.path.isfile(os.path.join(out_dir, "etc", "apache2", "rickroll-list.txt")))
        self.assertTrue(os.path.isfile(os.path.join(out_dir, "DEPLOY_CHECKLIST.md")))

        nft_content = res["files"]["etc/nftables.nft"]["content"]
        self.assertIn("hinged-list-allow", nft_content)
        self.assertIn("hinged-list-deny", nft_content)
        self.assertIn("198.51.100.10", nft_content)
        self.assertIn("203.0.113.55", nft_content)

    def test_no_root_flag_blocks_live_execution_even_when_apply_requested(self):
        res = self.fw.apply_nft_ruleset(
            config_path="/etc/nftables.nft",
            no_root=True,
            dry_run=False,
            allow_execution=True,
            platform_name="posix",
        )
        self.assertTrue(res["success"])
        self.assertFalse(res["executed"])
        self.assertTrue(res["no_root"])
        self.assertEqual(res["mode"], "config_generator")
        self.assertIn("--no-root", res["reason"])

    @patch("hinged_firewall.firewall.shutil.which", return_value="/usr/sbin/nft")
    @patch("hinged_firewall.firewall.subprocess.run")
    def test_opt_in_live_execution_runs_when_explicitly_allowed_on_linux(self, mock_run, _mock_which):
        mock_run.return_value = MagicMock(returncode=0, stdout="ok", stderr="")
        res = self.fw.apply_nft_ruleset(
            config_path="/etc/nftables.nft",
            validate_only=False,
            no_root=False,
            dry_run=False,
            allow_execution=True,
            platform_name="posix",
        )
        self.assertTrue(res["success"])
        self.assertTrue(res["executed"])
        self.assertTrue(res["validated"])
        self.assertTrue(res["applied"])
        self.assertEqual(mock_run.call_count, 2)

    def test_windows_always_stays_config_generator(self):
        policy = config.resolve_execution_policy(
            no_root=False,
            dry_run=False,
            allow_execution=True,
            platform_name="nt",
        )
        self.assertFalse(policy["can_execute_live"])
        self.assertEqual(policy["mode"], "config_generator")

    def test_cli_preserves_no_root_flag_and_allow_deny_choices(self):
        parser = build_parser()
        default_args = parser.parse_args(["status"])
        self.assertTrue(default_args.no_root)
        self.assertFalse(default_args.apply)

        explicit_no_root = parser.parse_args(["--no-root", "generate"])
        self.assertTrue(explicit_no_root.no_root)

        opt_in = parser.parse_args(["--allow-root", "--apply", "apply-nft"])
        self.assertFalse(opt_in.no_root)
        self.assertTrue(opt_in.apply)

        propose_allow = parser.parse_args(["propose", "198.51.100.10", "allow", "Admin"])
        self.assertEqual(propose_allow.type, "allow")

        propose_deny = parser.parse_args(["propose", "203.0.113.55", "deny", "Scanner"])
        self.assertEqual(propose_deny.type, "deny")

    def test_log_monitor_telemetry_and_auditor_work_standalone(self):
        mon = LogMonitor(self.db, self.fw)
        log = (
            'Failed password for invalid user admin from 203.0.113.77 port 22 ssh2\n'
            '198.51.100.42 - - [22/Dec/2026:12:00:00 +0000] "GET /secret-knock/ HTTP/1.1" 200 123\n'
        )
        parsed = mon.process_log_text(log, hostname="edge-1")
        self.assertEqual(parsed["detections_found"], 2)
        self.assertEqual(len(self.db.get_entries(list_type="deny")), 1)
        self.assertEqual(len(self.db.get_entries(list_type="allow")), 1)

        telemetry = FirewallTelemetry.analyze()
        self.assertEqual(telemetry["attack_breakdown"]["deny_list_drops"], 84)
        self.assertEqual(telemetry["service_telemetry"]["allow_knock_packets"], 16)

        aud = InstallerAuditor(backup_dir=os.path.join(self.tmpdir.name, "backups"))
        report = aud.analyze_script("#!/bin/sh\napt-get install -y curl\n")
        self.assertTrue(report["is_clean"])
        self.assertIn("curl", report["packages_apt"])

    def test_mcp_tool_registry_uses_hinged_allow_deny(self):
        tools = {name: fn for name, _doc, fn in build_tool_registry(db_path=self.db_path)}
        self.assertIn("hinged_status", tools)
        self.assertIn("hinged_propose", tools)
        self.assertIn("hinged_generate_config_bundle", tools)

        allow_res = json.loads(tools["hinged_propose"]("198.51.100.20", "allow", "Trusted admin"))
        self.assertTrue(allow_res["success"])
        self.assertEqual(allow_res["list"], "allow")

        deny_res = json.loads(tools["hinged_propose"]("203.0.113.99", "deny", "Brute force"))
        self.assertTrue(deny_res["success"])
        self.assertEqual(deny_res["list"], "deny")

        status = json.loads(tools["hinged_status"]())
        self.assertEqual(status["allow_total"], 1)
        self.assertEqual(status["deny_total"], 1)
        self.assertEqual(status["deny_pending"], 1)


if __name__ == "__main__":
    unittest.main()
