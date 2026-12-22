"""
Security Log Monitor & Extractor.
Extracts: IP, Hostname, and Reason from auth logs, syslog, or fail2ban logs.
Writes events to the DB paper trail and proposes candidates for Hinged Firewall's Allow/Deny lists.
"""
import os
import re
from typing import List, Dict, Any
from .db import HingedDB
from .firewall import HingedFirewall

_KNOCK_SLUG = os.getenv("HINGED_KNOCK_PATH", "/secret-knock/").strip("/") or "secret-knock"

# Standard log patterns to extract IP, Hostname, and Reason
PATTERNS = [
    # Hinged "Allow Knock" (Port Knocking via HTTP): e.g. "GET /secret-knock/ HTTP/1.1" 200
    {
        "type": "allow_knock",
        "category": "allow",
        "regex": re.compile(rf"(?P<ip>\d+\.\d+\.\d+\.\d+)\s+-\s+\S+\s+.*\"GET\s+/(?P<secret>{re.escape(_KNOCK_SLUG)})/?\s+HTTP/[0-9.]+\"\s+200"),
        "reason_fmt": "Secret knock authenticated: /{secret}/ (Eligible for Allow list / port opening)"
    },
    # SSH Invalid user: "Failed password for invalid user admin from 192.168.1.50 port 22 ssh2"
    {
        "type": "ssh_invalid_user",
        "category": "deny",
        "regex": re.compile(r"Failed password for invalid user (?P<user>\S+) from (?P<ip>\d+\.\d+\.\d+\.\d+)"),
        "reason_fmt": "SSH invalid user attempt: {user}"
    },
    # SSH Failed password: "Failed password for root from 10.0.0.99 port 54321 ssh2"
    {
        "type": "ssh_failed_password",
        "category": "deny",
        "regex": re.compile(r"Failed password for (?P<user>\S+) from (?P<ip>\d+\.\d+\.\d+\.\d+)"),
        "reason_fmt": "SSH authentication failure for user: {user}"
    },
    # SSH Hostname / Reverse DNS: "Received disconnect from 203.0.113.5 port 4211:11: [preauth]"
    {
        "type": "ssh_disconnect_preauth",
        "category": "deny",
        "regex": re.compile(r"Received disconnect from (?P<ip>\d+\.\d+\.\d+\.\d+).*\[preauth\]"),
        "reason_fmt": "SSH probe disconnected during preauth"
    },
    # Fail2ban jail ban: "fail2ban.actions [1234]: NOTICE [sshd] Ban 198.51.100.22"
    {
        "type": "fail2ban_ban",
        "category": "deny",
        "regex": re.compile(r"NOTICE\s+\[(?P<jail>\S+)\]\s+Ban\s+(?P<ip>\d+\.\d+\.\d+\.\d+)"),
        "reason_fmt": "Fail2ban triggered in jail: {jail}"
    },
    # Web 404 Scanner (vulnerability & reconnaissance probes): e.g. /wp-login.php, /.env
    {
        "type": "web_404_scanner",
        "category": "deny",
        "regex": re.compile(r"(?P<ip>\d+\.\d+\.\d+\.\d+)\s+-\s+\S*\s+.*\"(?P<method>[A-Z]+)\s+(?P<uri>\S+)\s+HTTP/[0-9.]+\"\s+404"),
        "reason_fmt": "Web 404 scanner probe: {method} {uri}"
    },
    # Systemd Service Failure: e.g. "citadel.service: Failed with result 'exit-code'"
    {
        "type": "systemd_service_failure",
        "category": "system_alert",
        "regex": re.compile(r"(?P<unit>[\w\.\-]+)\.service:\s+Failed with result '(?P<result>[^']+)'"),
        "reason_fmt": "Systemd service crash: {unit} (result: {result})"
    }
]


class LogMonitor:
    def __init__(self, db: HingedDB = None, firewall: HingedFirewall = None):
        self.db = db or HingedDB()
        self.firewall = firewall or HingedFirewall(self.db)

    def parse_log_line(self, line: str, hostname: str = "local-server") -> List[Dict[str, Any]]:
        """Parses a single log line, extracting IP, Hostname, and Reason."""
        detections = []
        for p in PATTERNS:
            match = p["regex"].search(line)
            if match:
                groups = match.groupdict()
                ip = groups.get("ip")
                unit = groups.get("unit")
                reason = p["reason_fmt"].format(**groups)
                detections.append({
                    "type": p["type"],
                    "category": p["category"],
                    "ip": ip,
                    "unit": unit,
                    "hostname": hostname,
                    "reason": reason,
                    "raw_line": line.strip()
                })
        return detections

    def process_log_text(self, log_content: str, hostname: str = "server", auto_propose_deny: bool = True) -> Dict[str, Any]:
        """
        Processes multi-line log output.
        Extracts IP, Hostname, and Reason, logs to DB paper trail,
        and optionally proposes new IPs to Hinged Firewall's Deny/Allow review lists.
        """
        lines = log_content.strip().splitlines()
        detected_entries = []

        for line in lines:
            matches = self.parse_log_line(line, hostname=hostname)
            for item in matches:
                category = item.get("category", "deny")
                target_identifier = item.get("ip") or item.get("unit") or hostname

                # 1. Paper trail entry in DB
                self.db.log_event(
                    event_type=f"log_{item['type']}",
                    ip_or_host=target_identifier,
                    reason=item["reason"],
                    details=f"Host: {item['hostname']} | Category: {category} | Raw: {item['raw_line']}"
                )

                # 2. Automatically dispatch to Hinged Firewall lists based on category
                if auto_propose_deny and item.get("ip"):
                    if category == "allow":
                        # Secret Knock detected -> Add to Hinged Allow list!
                        self.firewall.propose_allow(
                            ip_or_host=item["ip"],
                            reason=item["reason"],
                            notes=f"Allow knock authenticated on {item['hostname']}"
                        )
                    elif category == "deny":
                        # Scanner / failure detected -> Queue for Hinged Deny review
                        self.firewall.propose_deny(
                            ip_or_host=item["ip"],
                            reason=item["reason"],
                            notes=f"Detected from logs on host '{item['hostname']}'"
                        )

                detected_entries.append(item)

        return {
            "lines_processed": len(lines),
            "detections_found": len(detected_entries),
            "detections": detected_entries
        }

    @staticmethod
    def generate_filter_test_case(sample_log_line: str, expected_ip: str, match: bool = True) -> Dict[str, Any]:
        """Generates a Fail2ban-compatible filter test case dictionary."""
        return {
            "desc": "Hinged Firewall LogMonitor generated filter test case",
            "log": sample_log_line.strip(),
            "match": match,
            "host": expected_ip,
        }
