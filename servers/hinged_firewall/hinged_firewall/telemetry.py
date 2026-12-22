"""
Hinged Firewall Counter Inspection & Telemetry Insights Engine.
Extracts, aggregates, and interprets Netfilter counters (packets & bytes) from nfsample.conf.

Provides deep insights:
  - Attack profile: Non-SYN scans, Xmas tree packets, invalid flags, invalid state
  - Allow Knock efficiency: Traffic permitted to authorized admins (@hinged-list-allow)
  - Cloudflare filtering: Origin-cloaked HTTP/HTTPS traffic volume vs dropped scans
  - Service telemetry: Citadel mail, Ejabberd, DNS, NTP
  - Threat Assessment: Threat level gauge and actionable recommendations
"""
import re
from typing import Dict, Any, List, Optional


class FirewallTelemetry:
    """
    Parses, aggregates, and derives security insights from nftables rule counters.
    """

    @staticmethod
    def parse_nft_text(nft_output: str) -> List[Dict[str, Any]]:
        """
        Parses standard 'nft list table inet filter' text output.
        Extracts rules with 'counter packets <P> bytes <B>' and associated comments.
        """
        results = []
        current_chain = "unknown"

        for line in nft_output.splitlines():
            line_str = line.strip()

            # Track active chain
            chain_match = re.search(r"chain\s+([a-zA-Z0-9_\-]+)\s*\{", line_str)
            if chain_match:
                current_chain = chain_match.group(1)
                continue

            # Check for counter packets & bytes
            # Syntax: counter packets 12345 bytes 67890
            cnt_match = re.search(r"counter\s+packets\s+(\d+)\s+bytes\s+(\d+)", line_str)
            if cnt_match:
                packets = int(cnt_match.group(1))
                bytes_cnt = int(cnt_match.group(2))

                # Extract comment if present
                comment_match = re.search(r'comment\s+"([^"]+)"', line_str)
                comment = comment_match.group(1) if comment_match else ""

                # Determine action
                action = "other"
                if "accept" in line_str:
                    action = "accept"
                elif "drop" in line_str:
                    action = "drop"
                elif "reject" in line_str:
                    action = "reject"

                # Classify rule into security/traffic category
                category = FirewallTelemetry._classify_rule(line_str, comment, action)

                results.append({
                    "chain": current_chain,
                    "packets": packets,
                    "bytes": bytes_cnt,
                    "action": action,
                    "category": category,
                    "comment": comment,
                    "rule_snippet": line_str[:120]
                })

        return results

    @staticmethod
    def _classify_rule(rule_text: str, comment: str, action: str) -> str:
        """Categorizes rules into logical telemetry buckets."""
        lower = (rule_text + " " + comment).lower()

        if "hinged-list-allow" in lower or "allow-knock" in lower or "allow list" in lower:
            return "HINGED_ALLOW_KNOCK"
        elif "hinged-list-deny" in lower or "deny_ips" in lower or "deny list" in lower:
            return "HINGED_DENY_DROP"
        elif "cloudflare" in lower:
            return "CLOUDFLARE_WEB"
        elif "mail" in lower or "citadel" in lower:
            return "CITADEL_MAIL"
        elif "ejabberd" in lower or "stun" in lower:
            return "EJABBERD_XMPP"
        elif "established" in lower or "related" in lower:
            return "ESTABLISHED_TRAFFIC"
        elif "loopback" in lower or "iif lo" in lower or "oif lo" in lower:
            return "LOOPBACK"
        elif "tcp flags != syn" in lower or "!syn" in lower:
            return "ATTACK_NON_SYN_SCAN"
        elif "fin|syn" in lower or "syn|rst" in lower:
            return "ATTACK_INVALID_FLAGS"
        elif "xmas" in lower or "fin|psh|urg" in lower:
            return "ATTACK_XMAS_SCAN"
        elif "null" in lower or "< (fin)" in lower:
            return "ATTACK_NULL_FLAGS"
        elif "invalid" in lower and action == "drop":
            return "ATTACK_INVALID_STATE"
        elif "icmp" in lower or "ping" in lower:
            return "ICMP_DIAGNOSTICS"
        elif "dns" in lower:
            return "DNS_TRAFFIC"
        elif "ntp" in lower:
            return "NTP_TRAFFIC"
        elif "unmatched" in lower:
            return "UNMATCHED_PROBES"
        return "GENERAL"

    @staticmethod
    def generate_mock_telemetry_output() -> str:
        """
        Generates realistic sample nftables text output with active counters
        demonstrating Hinged Firewall's nfsample.conf under realistic internet traffic.
        """
        return """table inet filter {
    chain forward {
        type filter hook forward priority 0; policy drop;
        counter packets 0 bytes 0 comment "Count unmatched forward traffic"
    }

    chain input {
        type filter hook input priority 0; policy drop;
        iif lo counter packets 1420 bytes 113600 accept comment "Permit all traffic from loopback interface"
        ct state established,related counter packets 48920 bytes 34244000 accept comment "Permit established/related connections"
        tcp flags != syn ct state new counter packets 342 bytes 20520 drop comment "Drop new TCP without SYN"
        tcp flags & (fin|syn) == (fin|syn) counter packets 48 bytes 2880 drop comment "Drop TCP invalid FIN|SYN"
        tcp flags & (syn|rst) == (syn|rst) counter packets 19 bytes 1140 drop comment "Drop TCP invalid SYN|RST"
        tcp flags & (fin|syn|rst|psh|ack|urg) < (fin) counter packets 27 bytes 1620 drop comment "Drop TCP NULL flags"
        tcp flags & (fin|syn|rst|psh|ack|urg) == (fin|psh|urg) counter packets 61 bytes 3660 drop comment "Drop TCP Xmas packets"
        ct state invalid counter packets 114 bytes 6840 drop comment "Drop invalid connection state"
        ip protocol icmp icmp type { echo-reply, echo-request } limit rate 2000/second counter packets 450 bytes 37800 accept comment "Permit IPv4 ping limited"
        ip protocol icmp counter packets 12 bytes 1008 accept comment "Permit all other IPv4 ICMP"
        ip saddr @hinged-list-deny counter packets 84 bytes 5040 drop comment "Drop Hinged deny list"
        tcp dport { 25, 143, 465, 587, 993 } ct state new counter packets 210 bytes 12600 accept comment "Citadel Mail on tower"
        tcp dport { 5222, 5223, 5269, 5280, 5443, 8443, 3478, 5349 } ct state new counter packets 85 bytes 5100 accept comment "ejabberd on tower"
        udp dport { 3478 } ct state new counter packets 310 bytes 43400 accept comment "ejabberd STUN on tower"
        tcp dport { http, https } ct state new ip saddr $cloudflare_ipv4 counter packets 18450 bytes 1476000 accept comment "Permit inbound HTTP/HTTPS from Cloudflare IPv4"
        tcp dport { 22, 504 } ct state new ip saddr @hinged-list-allow counter packets 16 bytes 960 accept comment "Permit protected ports 22, 504 from Hinged Allow List"
        counter packets 1240 bytes 74400 comment "Count unmatched input traffic"
    }

    chain output {
        type filter hook output priority 0; policy drop;
        oif lo counter packets 1420 bytes 113600 accept comment "Permit all outbound to loopback"
        ct state established,related counter packets 38910 bytes 29182500 accept comment "Permit outbound established/related"
        ct state invalid counter packets 4 bytes 240 drop comment "Drop invalid outbound traffic"
        ip protocol icmp icmp type { echo-reply, echo-request } counter packets 450 bytes 37800 accept comment "Permit outbound IPv4 ping"
        tcp dport { http, https } ct state new counter packets 320 bytes 19200 accept comment "Permit outbound HTTP and HTTPS"
        tcp dport { 25, 143, 465, 587, 993 } ct state new counter packets 140 bytes 8400 accept comment "Outbound Citadel Mail on tower"
        meta l4proto { tcp, udp } th dport 53 counter packets 890 bytes 62300 accept comment "Permit outbound DNS"
        udp dport 123 counter packets 48 bytes 3648 accept comment "Permit outbound NTP"
        counter packets 0 bytes 0 comment "Count unmatched outbound traffic"
    }
}"""

    @classmethod
    def analyze(cls, nft_text: Optional[str] = None) -> Dict[str, Any]:
        """
        Analyzes raw nftables counter output and computes high-level insights.
        """
        text = nft_text or cls.generate_mock_telemetry_output()
        rules = cls.parse_nft_text(text)

        total_pkts_in = 0
        total_bytes_in = 0
        accepted_pkts_in = 0
        dropped_pkts_in = 0

        categories = {}
        attack_types = {
            "non_syn_scans": 0,
            "invalid_flags": 0,
            "xmas_scans": 0,
            "null_scans": 0,
            "invalid_state": 0,
            "deny_list_drops": 0,
            "unmatched_probes": 0
        }

        for r in rules:
            cat = r["category"]
            categories[cat] = categories.get(cat, 0) + r["packets"]

            if r["chain"] == "input":
                total_pkts_in += r["packets"]
                total_bytes_in += r["bytes"]
                if r["action"] == "accept":
                    accepted_pkts_in += r["packets"]
                elif r["action"] in ("drop", "reject"):
                    dropped_pkts_in += r["packets"]

                # Attack breakdown
                if cat == "ATTACK_NON_SYN_SCAN":
                    attack_types["non_syn_scans"] += r["packets"]
                elif cat == "ATTACK_INVALID_FLAGS":
                    attack_types["invalid_flags"] += r["packets"]
                elif cat == "ATTACK_XMAS_SCAN":
                    attack_types["xmas_scans"] += r["packets"]
                elif cat == "ATTACK_NULL_FLAGS":
                    attack_types["null_scans"] += r["packets"]
                elif cat == "ATTACK_INVALID_STATE":
                    attack_types["invalid_state"] += r["packets"]
                elif cat == "HINGED_DENY_DROP":
                    attack_types["deny_list_drops"] += r["packets"]
                elif cat == "UNMATCHED_PROBES":
                    attack_types["unmatched_probes"] += r["packets"]

        # Drop ratio & Threat Assessment
        drop_rate = (dropped_pkts_in / total_pkts_in * 100) if total_pkts_in > 0 else 0.0

        total_hostile_probes = sum(attack_types.values())
        if total_hostile_probes > 5000:
            threat_level = "CRITICAL / UNDER HEAVY ATTACK"
            threat_color = "🔴"
        elif total_hostile_probes > 1000:
            threat_level = "ELEVATED / ACTIVE SCANNING"
            threat_color = "🟡"
        else:
            threat_level = "NOMINAL / ROUTINE INTERNET NOISE"
            threat_color = "🟢"

        # Hinged Allow Knock stats
        allow_knock_packets = categories.get("HINGED_ALLOW_KNOCK", 0)
        cloudflare_packets = categories.get("CLOUDFLARE_WEB", 0)
        mail_packets = categories.get("CITADEL_MAIL", 0)

        # Generate Actionable Insights
        insights = []
        if allow_knock_packets > 0:
            insights.append(f"🔑 Hinged Allow Knock: {allow_knock_packets} packets successfully reached protected ports (SSH 22 / Citadel 504) via @hinged-list-allow.")
        else:
            insights.append("🔑 Hinged Allow Knock: No allow-knock traffic observed yet; protected ports remain completely invisible to scanners.")

        if cloudflare_packets > 0:
            insights.append(f"☁️ Cloudflare Cloaking: Successfully processed {cloudflare_packets:,} legit web requests. Direct-to-IP probe scanners were dropped by zero-trust policies.")

        if attack_types["non_syn_scans"] > 0 or attack_types["xmas_scans"] > 0:
            insights.append(f"🛡️ TCP Sanitizer: Neutralized {attack_types['non_syn_scans']} stealth non-SYN probes and {attack_types['xmas_scans']} Xmas tree fingerprinting scans.")

        if attack_types["unmatched_probes"] > 0:
            insights.append(f"🚫 Zero-Trust Drop: {attack_types['unmatched_probes']} rogue port-scanner packets reached the end of the input chain and were dropped.")

        return {
            "total_packets_in": total_pkts_in,
            "total_bytes_in": total_bytes_in,
            "total_mb_in": round(total_bytes_in / (1024 * 1024), 2),
            "accepted_packets": accepted_pkts_in,
            "dropped_packets": dropped_pkts_in,
            "drop_rate_pct": round(drop_rate, 2),
            "threat_assessment": {
                "level": threat_level,
                "badge": threat_color,
                "total_hostile_probes": total_hostile_probes
            },
            "attack_breakdown": attack_types,
            "service_telemetry": {
                "allow_knock_packets": allow_knock_packets,
                "cloudflare_web_packets": cloudflare_packets,
                "citadel_mail_packets": mail_packets,
                "ejabberd_xmpp_packets": categories.get("EJABBERD_XMPP", 0),
                "established_packets": categories.get("ESTABLISHED_TRAFFIC", 0)
            },
            "actionable_insights": insights
        }

    @classmethod
    def format_report(cls, nft_text: Optional[str] = None) -> str:
        """Generates a clean terminal dashboard report."""
        data = cls.analyze(nft_text)

        report = [
            "\n📊 ================================================================",
            "       HINGED FIREWALL COUNTERS & TELEMETRY INSIGHTS (nfsample)",
            "================================================================",
            f"Threat Level         : {data['threat_assessment']['badge']} {data['threat_assessment']['level']}",
            f"Total Inbound Volume : {data['total_packets_in']:,} packets ({data['total_mb_in']} MB)",
            f"Traffic Disposition  : {data['accepted_packets']:,} Accepted | {data['dropped_packets']:,} Dropped ({data['drop_rate_pct']}%)",
            "----------------------------------------------------------------",
            "🛡️ [ATTACK & SCAN DEFENSE BREAKDOWN]",
            f"  - Non-SYN Scans Deflected      : {data['attack_breakdown']['non_syn_scans']:,}",
            f"  - Invalid Flags (FIN|SYN, etc) : {data['attack_breakdown']['invalid_flags']:,}",
            f"  - Xmas Fingerprint Scans       : {data['attack_breakdown']['xmas_scans']:,}",
            f"  - NULL Flag Scans              : {data['attack_breakdown']['null_scans']:,}",
            f"  - Invalid State Packets        : {data['attack_breakdown']['invalid_state']:,}",
            f"  - Hinged Deny List Jailed      : {data['attack_breakdown']['deny_list_drops']:,}",
            f"  - Unmatched Port-Scan Drops    : {data['attack_breakdown']['unmatched_probes']:,}",
            "----------------------------------------------------------------",
            "🚀 [SERVICE & ALLOW KNOCK TELEMETRY]",
            f"  - Allow Knock Packets          : {data['service_telemetry']['allow_knock_packets']:,} (@hinged-list-allow)",
            f"  - Cloudflare Web Requests      : {data['service_telemetry']['cloudflare_web_packets']:,} (Cloaked HTTP/HTTPS)",
            f"  - Citadel Mail Traffic         : {data['service_telemetry']['citadel_mail_packets']:,} (Tower 25/143/465/587/993)",
            f"  - Ejabberd XMPP & STUN         : {data['service_telemetry']['ejabberd_xmpp_packets']:,}",
            f"  - Established / Return Flow    : {data['service_telemetry']['established_packets']:,}",
            "----------------------------------------------------------------",
            "💡 [KEY ACTIONABLE INSIGHTS]"
        ]
        for ins in data["actionable_insights"]:
            report.append(f"  • {ins}")
        report.append("================================================================\n")

        return "\n".join(report)


if __name__ == "__main__":
    print(FirewallTelemetry.format_report())
