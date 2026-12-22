"""
Hinged Firewall Manager (Admin Config File Generator + Opt-In Fail2ban & Nftables Engine).

Default behavior:
  - Runs as an Admin Config File Generator (NO ROOT required, zero live firewall changes).
  - Generates portable Gentoo-compliant nftables rulesets, atomic reload scripts,
    fail2ban jails & pass2ban allow-knock filters, syslog-ng rules, and Apache
    RewriteMap blocklists for human admins to review and deploy.
  - Maintains a paper trail in SQLite (or MySQL).
  - Preserves opt-in live execution (apply_nft_ruleset / apply_fail2ban_command)
    and the --no-root safety flag (HINGED_NO_ROOT=True by default).
"""
import re
import os
import ipaddress
import shutil
import subprocess
from typing import Dict, Any, List, Optional
from . import config
from .db import HingedDB


class HingedFirewall:
    def __init__(
        self,
        db: Optional[HingedDB] = None,
        table_name: str = "filter",
        chain_name: str = "input",
        allow_set: str = "hinged-list-allow",
        deny_set: str = "hinged-list-deny",
        no_root: Optional[bool] = None,
        dry_run: Optional[bool] = None,
        allow_execution: Optional[bool] = None,
    ):
        self.db = db or HingedDB()
        self.no_root = config.NO_ROOT if no_root is None else bool(no_root)
        self.dry_run = config.DRY_RUN if dry_run is None else bool(dry_run)
        self.allow_execution = config.ALLOW_EXECUTION if allow_execution is None else bool(allow_execution)
        self.table_name = table_name
        self.chain_name = chain_name
        self.allow_set = allow_set
        self.deny_set = deny_set

    def get_execution_policy(
        self,
        no_root: Optional[bool] = None,
        dry_run: Optional[bool] = None,
        allow_execution: Optional[bool] = None,
        platform_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Returns the active mode ('config_generator' by default, or opt-in 'live') and flag state."""
        return config.resolve_execution_policy(
            no_root=self.no_root if no_root is None else bool(no_root),
            dry_run=self.dry_run if dry_run is None else bool(dry_run),
            allow_execution=self.allow_execution if allow_execution is None else bool(allow_execution),
            platform_name=platform_name,
        )

    def _validate_target(self, ip_or_host: str) -> bool:
        """Validates that the target is a valid IPv4/IPv6 address or hostname."""
        try:
            ipaddress.ip_address(ip_or_host)
            return True
        except ValueError:
            hostname_regex = r"^(([a-zA-Z0-9]|[a-zA-Z0-9][a-zA-Z0-9\-]*[a-zA-Z0-9])\.)*([A-Za-z0-9]|[A-Za-z0-9][A-Za-z0-9\-]*[A-Za-z0-9])$"
            return bool(re.match(hostname_regex, ip_or_host))

    def propose_deny(self, ip_or_host: str, reason: str, notes: str = "") -> Dict[str, Any]:
        """
        Hinged Deny List (Ban/Block candidate).
        Logged to DB, pending manual authorization.
        """
        if not self._validate_target(ip_or_host):
            return {"success": False, "error": f"Invalid IP address or hostname: '{ip_or_host}'"}

        entry_id = self.db.add_entry(
            ip_or_host=ip_or_host,
            list_type="deny",
            reason=reason,
            status="pending",
            notes=notes
        )

        simulated_rule = f"add element inet {self.table_name} {self.deny_set} {{ {ip_or_host} }}"
        self.db.log_nft_rule(self.table_name, self.chain_name, simulated_rule, "simulate_add")

        return {
            "success": True,
            "entry_id": entry_id,
            "target": ip_or_host,
            "list": "deny",
            "status": "pending_manual_authorization",
            "simulated_rule": simulated_rule,
            "message": "Recorded to paper trail (DB). Awaiting manual authorization (no root used)."
        }

    def propose_allow(self, ip_or_host: str, reason: str, notes: str = "") -> Dict[str, Any]:
        """
        Hinged Allow List (Allowlist candidate).
        """
        if not self._validate_target(ip_or_host):
            return {"success": False, "error": f"Invalid IP address or hostname: '{ip_or_host}'"}

        entry_id = self.db.add_entry(
            ip_or_host=ip_or_host,
            list_type="allow",
            reason=reason,
            status="approved",
            notes=notes
        )

        simulated_rule = f"add element inet {self.table_name} {self.allow_set} {{ {ip_or_host} }}"
        self.db.log_nft_rule(self.table_name, self.chain_name, simulated_rule, "simulate_add")

        return {
            "success": True,
            "entry_id": entry_id,
            "target": ip_or_host,
            "list": "allow",
            "status": "approved",
            "simulated_rule": simulated_rule,
            "message": "Added to Allow list paper trail."
        }

    def authorize_decision(self, entry_id: int, decision: str, reviewer: str = "human_operator") -> Dict[str, Any]:
        """Manual authorization step for the paper trail ('approved' or 'rejected')."""
        decision = decision.lower()
        if decision not in ("approved", "rejected"):
            return {"success": False, "error": "Decision must be 'approved' or 'rejected'"}

        ok = self.db.authorize_entry(entry_id, status=decision, approved_by=reviewer)
        if not ok:
            return {"success": False, "error": f"Entry #{entry_id} not found."}

        return {
            "success": True,
            "entry_id": entry_id,
            "decision": decision,
            "reviewer": reviewer,
            "message": f"Entry #{entry_id} successfully marked as {decision}."
        }

    # -------------------------------------------------------------
    # 1. Gentoo Fail2ban Generator (references/fail2ban_ref.md)
    # -------------------------------------------------------------
    def generate_fail2ban_filter(self, knock_url: str = None) -> str:
        """
        Generates /etc/fail2ban/filter.d/hinged-allow.conf
        Implements Hinged Firewall's Pass2ban Reverse-Fail2ban filter.
        Spots secret HTTP 200 knocks to unlock protected ports.
        """
        effective_knock = knock_url or getattr(config, "HINGED_KNOCK_PATH", "/secret-knock/")
        escaped_knock = re.escape(effective_knock)
        return f"""# /etc/fail2ban/filter.d/hinged-allow.conf
# Hinged Firewall Pass2ban Filter (Generated from Gentoo Fail2ban Spec)
# Matches successful secret port-knocks to allowlist authorized administrators

[Definition]
failregex = ^<HOST> - .* "(GET|POST) {escaped_knock} HTTP/.*" 200 .*
ignoreregex =
"""

    def generate_fail2ban_jail(self, protected_ports: str = "22,504") -> str:
        """
        Generates /etc/fail2ban/jail.d/hinged.local
        Implements modular jail drop-in following Gentoo configuration hierarchy.
        """
        return f"""# /etc/fail2ban/jail.d/hinged.local
# Modular Jail snippet for Hinged Firewall
# Reference: wiki.gentoo.org/wiki/Fail2ban

[DEFAULT]
ignoreip = 127.0.0.1/8 ::1 192.168.1.0/24
bantime  = 1h
findtime = 10m
maxretry = 5
banaction = nftables-multiport
backend  = auto

[hinged-allow-knock]
enabled  = true
port     = {protected_ports}
filter   = hinged-allow
logpath  = /var/log/apache2/access.log
maxretry = 1
action   = nftables-multiport[name=HingedAllow, port="{protected_ports}", protocol=tcp]

[sshd]
enabled  = true
port     = ssh
logpath  = /var/log/auth.log
maxretry = 3
"""

    def generate_fail2ban_client_commands(self) -> Dict[str, List[str]]:
        """
        Generates dynamic fail2ban-client command strings for manual management
        without restarting the daemon.
        """
        deny = self.db.get_entries(list_type="deny", status="approved")
        allow = self.db.get_entries(list_type="allow", status="approved")

        ban_cmds = [f"fail2ban-client set sshd banip {e['ip_or_host']}" for e in deny]
        unban_cmds = [f"fail2ban-client set sshd unbanip {e['ip_or_host']}" for e in allow]
        status_cmds = [
            "fail2ban-client status",
            "fail2ban-client status sshd",
            "fail2ban-client status hinged-allow-knock"
        ]

        return {
            "ban_commands": ban_cmds,
            "unban_commands": unban_cmds,
            "status_commands": status_cmds
        }

    # -------------------------------------------------------------
    # 2. Hinged Firewall Production Standard Nftables Generator (Based on nfsample.conf)
    # -------------------------------------------------------------
    def generate_nft_ruleset(
        self,
        protected_ports: List[int] = None,
        enable_cloudflare: bool = True,
        enable_ipv6: bool = False,
        include_mail: bool = True,
        include_ejabberd: bool = True
    ) -> str:
        """
        Generates the production-grade /etc/nftables.nft configuration file
        adopting the nfsample.conf architecture as Hinged Firewall's standard:
          - Multi-table: table ip fail2ban (priority 100) + table inet filter (priority 0)
          - Strict zero-trust default drop policies across input, forward, output
          - Full TCP sanitization (non-SYN, invalid flags, Xmas tree packets, invalid state)
          - Independent toggles for Cloudflare origin restriction and IPv6 routing
          - Hinged Allow List / Secret Knock: unlocks protected_ports (SSH 22, Citadel 504)
        """
        protected_ports = protected_ports or [22, 504]
        ports_str = ", ".join(map(str, protected_ports))

        deny_entries = self.db.get_entries(list_type="deny", status="approved")
        allow_entries = self.db.get_entries(list_type="allow", status="approved")

        deny_ips = ", ".join([e["ip_or_host"] for e in deny_entries]) or "192.0.2.1"
        allow_ips = ", ".join([e["ip_or_host"] for e in allow_entries]) or "127.0.0.1"

        # 1. Cloudflare IP definitions
        cf_definitions = ""
        if enable_cloudflare:
            cf_ipv4 = """define cloudflare_ipv4 = {
    173.245.48.0/20,
    103.21.244.0/22,
    103.22.200.0/22,
    103.31.4.0/22,
    141.101.64.0/18,
    108.162.192.0/18,
    190.93.240.0/20,
    188.114.96.0/20,
    197.234.240.0/22,
    198.41.128.0/17,
    162.158.0.0/15,
    104.16.0.0/13,
    104.24.0.0/14,
    172.64.0.0/13,
    131.0.72.0/22
}
"""
            cf_ipv6 = """define cloudflare_ipv6 = {
    2400:cb00::/32,
    2606:4700::/32,
    2803:f800::/32,
    2405:b500::/32,
    2405:8100::/32,
    2a06:98c0::/29,
    2c0f:f248::/32
}
""" if enable_ipv6 else "# IPv6 disabled: cloudflare_ipv6 definition omitted\n"
            cf_definitions = f"{cf_ipv4}\n{cf_ipv6}"
        else:
            cf_definitions = "# Cloudflare origin restriction disabled: HTTP/HTTPS open to public\n"

        # 2. HTTP/HTTPS rules
        if enable_cloudflare:
            http_rules = '    tcp dport { http, https } ct state new ip saddr $cloudflare_ipv4 counter accept comment "Permit inbound HTTP/HTTPS from Cloudflare IPv4"\n'
            if enable_ipv6:
                http_rules += '    tcp dport { http, https } ct state new ip6 saddr $cloudflare_ipv6 counter accept comment "Permit inbound HTTP/HTTPS from Cloudflare IPv6"\n'
        else:
            http_rules = '    tcp dport { http, https } ct state new counter accept comment "Permit direct public HTTP/HTTPS connections"\n'

        # 3. Optional IPv6 ICMP input & output
        if enable_ipv6:
            ipv6_input = """    ## Permit IPv6 ping rate limited to 2000 PPS
    icmpv6 type { echo-reply, echo-request } limit rate 2000/second counter accept comment "Permit inbound IPv6 echo limited"
    meta l4proto { icmpv6 } counter accept comment "Permit all other IPv6 ICMP"
"""
            ipv6_output = """    ## Permit outbound IPv6 echo rate limited to 2000 PPS
    icmpv6 type { echo-reply, echo-request } limit rate 2000/second counter accept comment "Permit outbound IPv6 echo limited"
    meta l4proto { icmpv6 } counter accept comment "Permit all other outbound IPv6 ICMP"
"""
        else:
            ipv6_input = "    # IPv6 ICMP disabled\n"
            ipv6_output = "    # Outbound IPv6 ICMP disabled\n"

        # 4. Service blocks (Mail & Ejabberd)
        service_rules_input = ""
        service_rules_output = ""
        if include_mail:
            service_rules_input += '    tcp dport { 25, 143, 465, 587, 993 } ct state new counter accept comment "Inbound Mail service"\n'
            service_rules_output += '    tcp dport { 25, 143, 465, 587, 993 } ct state new counter accept comment "Outbound Mail service"\n'
        if include_ejabberd:
            service_rules_input += '    tcp dport { 5222, 5223, 5269, 5280, 5443, 8443, 3478, 5349 } ct state new counter accept comment "Inbound ejabberd XMPP"\n'
            service_rules_input += '    udp dport { 3478 } ct state new counter accept comment "Inbound ejabberd STUN"\n'
            service_rules_output += '    tcp dport { 5222, 5223, 5269, 5280, 5443, 8443, 3478, 5349 } ct state new counter accept comment "Outbound ejabberd XMPP"\n'
            service_rules_output += '    udp dport { 3478 } ct state new counter accept comment "Outbound ejabberd STUN"\n'

        return f"""#!/usr/sbin/nft -f
# Hinged Firewall Production Standard (Based on nfsample.conf)
# Features: Fail2ban hook, Zero-Trust default drops, Cloudflare toggle ({'ON' if enable_cloudflare else 'OFF'}), IPv6 toggle ({'ON' if enable_ipv6 else 'OFF'})
# Protected Admin Ports: {ports_str}

flush ruleset

{cf_definitions}
table ip fail2ban {{
    chain input {{
        type filter hook input priority 100;
    }}
}}

table inet {self.table_name} {{
    # Named Sets with interval flag for CIDR & host aggregation
    set {self.allow_set} {{
        type ipv4_addr
        flags interval
        elements = {{ {allow_ips} }}
    }}

    set {self.deny_set} {{
        type ipv4_addr
        flags interval
        elements = {{ {deny_ips} }}
    }}

    # Chain Forward (Zero-Trust)
    chain forward {{
        type filter hook forward priority 0; policy drop;
        limit rate 60/minute burst 100 packets comment "Log unmatched forward traffic"
        counter comment "Count unmatched forward traffic"
    }}

    # Chain Input (Zero-Trust + Packet Sanitization)
    chain {self.chain_name} {{
        type filter hook input priority 0; policy drop;

        ## 1. Permit inbound traffic to loopback interface
        iif lo accept comment "Permit all traffic from loopback interface"

        ## 2. Permit established and related connections
        ct state established,related counter accept comment "Permit established/related connections"

        ## 3. TCP Sanitization: Drop non-SYN on new connections
        tcp flags != syn ct state new limit rate 100/minute burst 150 packets counter drop comment "Drop new TCP without SYN"

        ## 4. TCP Sanitization: Drop invalid FIN/SYN and SYN/RST
        tcp flags & (fin|syn) == (fin|syn) counter drop comment "Drop TCP invalid FIN|SYN"
        tcp flags & (syn|rst) == (syn|rst) counter drop comment "Drop TCP invalid SYN|RST"

        ## 5. TCP Sanitization: Drop NULL and Xmas tree packets
        tcp flags & (fin|syn|rst|psh|ack|urg) < (fin) counter drop comment "Drop TCP NULL flags"
        tcp flags & (fin|syn|rst|psh|ack|urg) == (fin|psh|urg) counter drop comment "Drop TCP Xmas packets"

        ## 6. Drop invalid connection state
        ct state invalid limit rate 100/minute burst 150 packets counter drop comment "Drop invalid connection state"

        ## 7. Permit IPv4 ping rate limited to 2000 PPS
        ip protocol icmp icmp type {{ echo-reply, echo-request }} limit rate 2000/second counter accept comment "Permit IPv4 ping limited"
        ip protocol icmp counter accept comment "Permit all other IPv4 ICMP"

{ipv6_input}
        ## 8. Hinged Deny List (Jailed / Dropped)
        ip saddr @{self.deny_set} log prefix "[HINGED-DENY-DROP]: " counter drop comment "Drop Hinged deny list"

        ## 9. Hosted Services
{service_rules_input}
        ## 10. Inbound HTTP and HTTPS
{http_rules}
        ## 11. Permit Protected Admin Ports from Hinged Allow List (Secret Knock Unlock)
        tcp dport {{ {ports_str} }} ct state new ip saddr @{self.allow_set} counter accept comment "Permit protected ports {ports_str} from Hinged Allow List"

        ## 12. Rate limit logging for unmatched input before default drop
        limit rate 60/minute burst 100 packets comment "Log unmatched input traffic"
        counter comment "Count unmatched input traffic"
    }}

    # Chain Output (Zero-Trust Egress Lockdown)
    chain output {{
        type filter hook output priority 0; policy drop;

        ## 1. Permit outbound traffic to loopback interface
        oif lo accept comment "Permit all outbound to loopback"

        ## 2. Permit established and related connections
        ct state established,related counter accept comment "Permit outbound established/related"

        ## 3. Drop invalid connection state
        ct state invalid counter drop comment "Drop invalid outbound traffic"

        ## 4. Permit outbound ping
        ip protocol icmp icmp type {{ echo-reply, echo-request }} limit rate 2000/second counter accept comment "Permit outbound IPv4 ping"
        ip protocol icmp counter accept comment "Permit all other outbound IPv4 ICMP"

{ipv6_output}
        ## 5. Outbound Web Services
        tcp dport {{ http, https }} ct state new counter accept comment "Permit outbound HTTP and HTTPS"

        ## 6. Outbound Hosted Services
{service_rules_output}
        ## 7. Outbound DNS & NTP
        meta l4proto {{ tcp, udp }} th dport 53 counter accept comment "Permit outbound DNS"
        udp dport 123 counter accept comment "Permit outbound NTP"

        ## 8. Rate limit logging for unmatched output before default drop
        limit rate 60/minute burst 100 packets comment "Log unmatched outbound traffic"
        counter comment "Count unmatched outbound traffic"
    }}
}}
"""

    def generate_nft_atomic_script(self, config_path: str = "/etc/nftables.nft") -> str:
        """
        Generates an atomic validation and reload shell script:
          1. Validates syntax via 'nft -c -f'
          2. Applies configuration atomically via 'nft -f'
          3. Inspects ruleset with handles via 'nft -a list table inet ...'
        """
        return f"""#!/usr/bin/env bash
# Atomic Nftables Reload & Verification Script (Gentoo Best Practice)
set -euo pipefail

CONF="{config_path}"

echo "🧱 [Step 1] Verifying Nftables syntax without applying..."
nft -c -f "$CONF"

echo "✅ Syntax OK! [Step 2] Applying atomic ruleset..."
nft -f "$CONF"

echo "📋 [Step 3] Active table rules with numeric handles:"
nft -a list table inet {self.table_name}

echo "🛡️ Hinged Firewall successfully loaded atomically!"
"""

    def generate_nft_element_commands(self) -> Dict[str, List[str]]:
        """
        Generates dynamic commands to add or remove IPs from named sets
        without reloading the entire ruleset.
        """
        allow = self.db.get_entries(list_type="allow", status="approved")
        deny = self.db.get_entries(list_type="deny", status="approved")

        add_allow = [f"nft add element inet {self.table_name} {self.allow_set} {{ {e['ip_or_host']} }}" for e in allow]
        del_allow = [f"nft delete element inet {self.table_name} {self.allow_set} {{ {e['ip_or_host']} }}" for e in allow]

        add_deny = [f"nft add element inet {self.table_name} {self.deny_set} {{ {e['ip_or_host']} }}" for e in deny]
        del_deny = [f"nft delete element inet {self.table_name} {self.deny_set} {{ {e['ip_or_host']} }}" for e in deny]

        return {
            "add_allow": add_allow,
            "del_allow": del_allow,
            "add_deny": add_deny,
            "del_deny": del_deny
        }

    # -------------------------------------------------------------
    # 3. Apache Rickroll Non-Root Layer 7 Deflection
    # -------------------------------------------------------------
    def generate_apache_rickroll_map(self, include_pending: bool = False) -> str:
        """
        Generates the Apache RewriteMap text file (/etc/apache2/rickroll-list.txt).
        Allows non-root layer-7 deflection: denied visitors are redirected to Rick Astley.
        """
        entries = self.db.get_entries(list_type="deny")
        lines = [
            "# Hinged Firewall Apache RewriteMap Blocklist",
            "# File: /etc/apache2/rickroll-list.txt",
            "# Auto-generated paper trail from Hinged Deny List",
            ""
        ]
        count = 0
        for e in entries:
            if e["status"] == "approved" or (include_pending and e["status"] == "pending"):
                lines.append(f"{e['ip_or_host']} block")
                count += 1

        if count == 0:
            lines.append("192.0.2.1 block  # placeholder example")

        return "\n".join(lines) + "\n"

    def export_apache_rickroll_file(self, filepath: str = "rickroll-list.txt", include_pending: bool = False) -> Dict[str, Any]:
        """Exports the Rickroll RewriteMap to a text file."""
        content = self.generate_apache_rickroll_map(include_pending=include_pending)
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            return {"success": True, "filepath": filepath, "message": f"Exported Rickroll map to {filepath}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # -------------------------------------------------------------
    # 4. Counter Inspection & Telemetry Insights
    # -------------------------------------------------------------
    def inspect_counters(self, raw_nft_text: Optional[str] = None) -> Dict[str, Any]:
        """
        Inspects packet and byte counters, evaluates attack telemetry,
        and derives actionable security insights.
        """
        from .telemetry import FirewallTelemetry
        return FirewallTelemetry.analyze(raw_nft_text)

    def get_telemetry_report(self, raw_nft_text: Optional[str] = None) -> str:
        """Returns a formatted terminal dashboard of counter telemetry."""
        from .telemetry import FirewallTelemetry
        return FirewallTelemetry.format_report(raw_nft_text)

    # -------------------------------------------------------------
    # 5. Modular Nftables Drop-ins, Syslog-ng & Filter Security
    # -------------------------------------------------------------
    def generate_nft_modular_snippet(
        self,
        service_name: str,
        ports: List[int],
        protocol: str = "tcp",
        chain: str = "input",
    ) -> str:
        """Generates a modular /etc/nftables.d/<service>.nft drop-in rule snippet."""
        port_expr = ", ".join(str(p) for p in ports)
        return (
            f"# Modular drop-in: /etc/nftables.d/{service_name}.nft\n"
            f"add rule inet {self.table_name} {chain} {protocol} dport {{ {port_expr} }} "
            f'ct state new counter accept comment "Allow {service_name}"\n'
        )

    @staticmethod
    def generate_syslog_ng_nft_config(log_prefix: str = "[HINGED-DROP]: ") -> str:
        """Generates a syslog-ng filter/destination snippet for nf_tables logs."""
        return (
            "# /etc/syslog-ng/conf.d/hinged-nftables.conf\n"
            f'filter f_hinged_nft {{ match("{log_prefix}" value("MESSAGE")); }};\n'
            'destination d_hinged_nft { file("/var/log/hinged-nftables.log"); };\n'
            "log { source(s_src); filter(f_hinged_nft); destination(d_hinged_nft); };\n"
        )

    @staticmethod
    def validate_fail2ban_filter(failregex: str) -> Dict[str, Any]:
        """
        Checks a fail2ban failregex against Fail2ban Filter Security rules (https://fail2ban.readthedocs.io/):
          - Must contain <HOST> (or <ADDR>) capture tag
          - Flags greedy unanchored '.*' patterns that risk ReDoS or injection
        """
        warnings: List[str] = []
        has_host = "<HOST>" in failregex or "<ADDR>" in failregex
        if not has_host:
            warnings.append("Missing <HOST> or <ADDR> tag in failregex.")
        if ".*" in failregex and not failregex.lstrip().startswith("^"):
            warnings.append("Unanchored regex with '.*' risks ReDoS or log-injection.")
        return {"valid": has_host and len(warnings) == 0, "has_host": has_host, "warnings": warnings}

    # -------------------------------------------------------------
    # 6. Admin Config File Bundle Generator (Default Mode — No Root)
    # -------------------------------------------------------------
    def generate_admin_config_bundle(
        self,
        output_dir: Optional[str] = None,
        protected_ports: Optional[List[int]] = None,
        enable_cloudflare: bool = True,
        enable_ipv6: bool = False,
        include_mail: bool = True,
        include_ejabberd: bool = True,
        knock_url: Optional[str] = None,
        include_pending_rickroll: bool = False,
        write_files: bool = True,
    ) -> Dict[str, Any]:
        """
        Default Hinged Firewall workflow: generates a complete, portable set of
        administrator configuration files for review, version control, and manual
        deployment (zero root privileges required, never mutates live firewall rules).
        """
        ports = protected_ports or [22, 504]
        ports_csv = ",".join(str(p) for p in ports)

        files: Dict[str, Dict[str, str]] = {
            "etc/nftables.nft": {
                "target_path": "/etc/nftables.nft",
                "content": self.generate_nft_ruleset(
                    protected_ports=ports,
                    enable_cloudflare=enable_cloudflare,
                    enable_ipv6=enable_ipv6,
                    include_mail=include_mail,
                    include_ejabberd=include_ejabberd,
                ),
            },
            "scripts/nft-atomic-reload.sh": {
                "target_path": "/usr/local/sbin/hinged-nft-reload.sh",
                "content": self.generate_nft_atomic_script("/etc/nftables.nft"),
            },
            "etc/fail2ban/jail.d/hinged.local": {
                "target_path": "/etc/fail2ban/jail.d/hinged.local",
                "content": self.generate_fail2ban_jail(protected_ports=ports_csv),
            },
            "etc/fail2ban/filter.d/hinged-allow.conf": {
                "target_path": "/etc/fail2ban/filter.d/hinged-allow.conf",
                "content": self.generate_fail2ban_filter(knock_url=knock_url),
            },
            "etc/syslog-ng/conf.d/hinged-nftables.conf": {
                "target_path": "/etc/syslog-ng/conf.d/hinged-nftables.conf",
                "content": self.generate_syslog_ng_nft_config(),
            },
            "etc/apache2/rickroll-list.txt": {
                "target_path": "/etc/apache2/rickroll-list.txt",
                "content": self.generate_apache_rickroll_map(include_pending=include_pending_rickroll),
            },
        }

        checklist_lines = [
            "# Hinged Firewall — Admin Config Deployment Checklist",
            "",
            "Generated in **Admin Config File Generator** mode (non-root; no live firewall rules were touched).",
            "",
            "## Generated Files & Target Paths",
        ]
        for rel_path, meta in files.items():
            checklist_lines.append(f"- `{rel_path}` -> `{meta['target_path']}`")
        checklist_lines.extend(
            [
                "",
                "## Review & Apply Steps (Linux Host)",
                f"1. Review every generated file above and verify your admin IP is in `@{self.allow_set}`.",
                "2. Copy files to their target paths under `/etc/`.",
                "3. Dry-validate nftables syntax before applying: `sudo nft -c -f /etc/nftables.nft`",
                "4. Apply atomically: `sudo bash scripts/nft-atomic-reload.sh` (or `sudo nft -f /etc/nftables.nft`).",
                "5. Validate fail2ban config: `sudo fail2ban-client -t && sudo systemctl reload fail2ban`.",
                "",
                "## Opt-In Live Execution",
                "If you intentionally want `hinged_firewall` to execute `nft` or `fail2ban-client` directly on a Linux host,",
                "disable `--no-root` (`HINGED_NO_ROOT=False`), disable dry-run (`HINGED_DRY_RUN=False`), and set `HINGED_ALLOW_EXECUTION=True` (or pass `--allow-root --apply`).",
                "",
            ]
        )
        files["DEPLOY_CHECKLIST.md"] = {
            "target_path": "(admin reference)",
            "content": "\n".join(checklist_lines),
        }

        written_paths: List[str] = []
        resolved_out = os.path.abspath(output_dir) if output_dir else None
        if write_files and resolved_out:
            for rel_path, meta in files.items():
                dest = os.path.join(resolved_out, *rel_path.split("/"))
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with open(dest, "w", encoding="utf-8", newline="\n") as fh:
                    fh.write(meta["content"])
                written_paths.append(dest)

            self.db.log_event(
                event_type="generate_config_bundle",
                ip_or_host="localhost",
                reason=f"Generated {len(written_paths)} admin config files",
                details=f"Output dir: {resolved_out} | Ports: {ports_csv} | Cloudflare: {enable_cloudflare} | IPv6: {enable_ipv6}",
            )

        return {
            "success": True,
            "mode": "config_generator",
            "no_root": self.no_root,
            "root_used": False,
            "output_dir": resolved_out if (write_files and resolved_out) else None,
            "written_files": written_paths,
            "files": {
                rel: {
                    "target_path": meta["target_path"],
                    "bytes": len(meta["content"].encode("utf-8")),
                    "content": meta["content"],
                }
                for rel, meta in files.items()
            },
        }

    # -------------------------------------------------------------
    # 7. Opt-In Live Execution (Preserved, Guarded by --no-root)
    # -------------------------------------------------------------
    def apply_nft_ruleset(
        self,
        config_path: str = "/etc/nftables.nft",
        validate_only: bool = False,
        no_root: Optional[bool] = None,
        dry_run: Optional[bool] = None,
        allow_execution: Optional[bool] = None,
        platform_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Applies (or validates with `nft -c -f`) an nftables config file on Linux.

        By default, returns the planned commands without executing anything because
        Hinged Firewall defaults to config_generator mode with no_root=True.
        To actually execute on Linux, explicitly opt in with:
          no_root=False, dry_run=False, allow_execution=True.
        """
        policy = self.get_execution_policy(
            no_root=no_root,
            dry_run=dry_run,
            allow_execution=allow_execution,
            platform_name=platform_name,
        )
        planned_cmds = [f"nft -c -f {config_path}"]
        if not validate_only:
            planned_cmds.append(f"nft -f {config_path}")

        if not policy["can_execute_live"]:
            self.db.log_nft_rule(
                self.table_name,
                self.chain_name,
                " && ".join(planned_cmds),
                "config_generator_preview",
            )
            return {
                "success": True,
                "executed": False,
                "mode": policy["mode"],
                "no_root": policy["no_root"],
                "dry_run": policy["dry_run"],
                "planned_commands": planned_cmds,
                "reason": policy["reason"],
            }

        nft_bin = shutil.which("nft")
        if not nft_bin:
            return {
                "success": False,
                "executed": False,
                "mode": "live",
                "error": "'nft' binary not found on PATH.",
                "planned_commands": planned_cmds,
            }

        check = subprocess.run([nft_bin, "-c", "-f", config_path], capture_output=True, text=True)
        if check.returncode != 0:
            self.db.log_event(
                event_type="nft_validate_failed",
                ip_or_host="localhost",
                reason=f"Syntax validation failed for {config_path}",
                details=check.stderr.strip() or check.stdout.strip(),
            )
            return {
                "success": False,
                "executed": True,
                "validated": False,
                "applied": False,
                "stdout": check.stdout.strip(),
                "stderr": check.stderr.strip(),
                "returncode": check.returncode,
            }

        if validate_only:
            self.db.log_nft_rule(self.table_name, self.chain_name, f"nft -c -f {config_path}", "live_validate")
            return {
                "success": True,
                "executed": True,
                "validated": True,
                "applied": False,
                "stdout": check.stdout.strip(),
                "stderr": check.stderr.strip(),
            }

        apply_proc = subprocess.run([nft_bin, "-f", config_path], capture_output=True, text=True)
        self.db.log_nft_rule(
            self.table_name,
            self.chain_name,
            f"nft -f {config_path}",
            "live_apply" if apply_proc.returncode == 0 else "live_apply_failed",
        )
        return {
            "success": apply_proc.returncode == 0,
            "executed": True,
            "validated": True,
            "applied": apply_proc.returncode == 0,
            "stdout": apply_proc.stdout.strip(),
            "stderr": apply_proc.stderr.strip(),
            "returncode": apply_proc.returncode,
        }

    def apply_fail2ban_command(
        self,
        jail: str = "sshd",
        action: str = "banip",
        target: str = "",
        no_root: Optional[bool] = None,
        dry_run: Optional[bool] = None,
        allow_execution: Optional[bool] = None,
        platform_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Executes (when explicitly opted in) or previews a `fail2ban-client` action.
        Always respects the `--no-root` flag and default config_generator mode.
        """
        allowed_actions = ("banip", "unbanip", "status")
        if action not in allowed_actions:
            return {"success": False, "executed": False, "error": f"Unsupported action '{action}'. Use one of {allowed_actions}."}
        if action in ("banip", "unbanip") and not self._validate_target(target):
            return {"success": False, "executed": False, "error": f"Invalid IP or hostname: '{target}'."}
        if not re.match(r"^[a-zA-Z0-9_.-]+$", jail):
            return {"success": False, "executed": False, "error": f"Invalid jail name: '{jail}'."}

        cmd_args = ["fail2ban-client", "status", jail] if action == "status" else ["fail2ban-client", "set", jail, action, target]
        cmd_str = " ".join(cmd_args)

        policy = self.get_execution_policy(
            no_root=no_root,
            dry_run=dry_run,
            allow_execution=allow_execution,
            platform_name=platform_name,
        )
        if not policy["can_execute_live"]:
            return {
                "success": True,
                "executed": False,
                "mode": policy["mode"],
                "no_root": policy["no_root"],
                "dry_run": policy["dry_run"],
                "planned_command": cmd_str,
                "reason": policy["reason"],
            }

        f2b_bin = shutil.which("fail2ban-client")
        if not f2b_bin:
            return {"success": False, "executed": False, "error": "'fail2ban-client' binary not found on PATH.", "planned_command": cmd_str}

        proc = subprocess.run([f2b_bin, *cmd_args[1:]], capture_output=True, text=True)
        self.db.log_event(
            event_type=f"fail2ban_{action}",
            ip_or_host=target or jail,
            reason=f"Live fail2ban-client {action} on jail '{jail}'",
            details=proc.stdout.strip() or proc.stderr.strip(),
        )
        return {
            "success": proc.returncode == 0,
            "executed": True,
            "mode": "live",
            "command": cmd_str,
            "stdout": proc.stdout.strip(),
            "stderr": proc.stderr.strip(),
            "returncode": proc.returncode,
        }
