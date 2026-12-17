"""
Santa's Little Helper - The Ninite-style Linux Provisioning Engine.
Allows selecting multiple applications, utilities, and configs from a single manifest:
  - Apt package batch installation (unattended non-interactive)
  - Offline .deb scanner and batch installer
  - Oh-My-Bash automatic installation & configuration
  - Git repository auto-clone & setup runner
  - Audited curl-to-shell installer execution (staged via Tmux)
  - Provisioning script generator (downloadable standalone setup.sh)
"""
import os
import re
import shlex
import shutil
import subprocess
import urllib.request
from typing import Dict, Any, List, Optional


class _FallbackTmux:
    """Minimal self-contained tmux/psmux sender when tmux_mcp is not installed."""

    @staticmethod
    def _bin() -> Optional[str]:
        return shutil.which("tmux") or shutil.which("psmux")

    def send_keys(self, target_pane: str, command: str, press_enter: bool = False) -> Dict[str, Any]:
        mux = self._bin()
        if not mux:
            return {"success": False, "error": "Neither tmux nor psmux is installed on PATH."}
        args = [mux, "send-keys", "-t", target_pane, command]
        if press_enter:
            args.append("C-m")
        proc = subprocess.run(args, capture_output=True, text=True)
        return {
            "success": proc.returncode == 0,
            "stdout": proc.stdout.strip(),
            "stderr": proc.stderr.strip(),
        }


class _FallbackAuditor:
    """Minimal self-contained installer URL fetcher & static risk scanner."""

    def fetch_installer(self, source: str) -> Dict[str, Any]:
        if source.startswith(("http://", "https://")):
            req = urllib.request.Request(source, headers={"User-Agent": "SantasHelper-MCP/1.0"})
            try:
                with urllib.request.urlopen(req, timeout=10) as resp:
                    return {"success": True, "source": source, "content": resp.read().decode("utf-8", errors="replace")}
            except Exception as exc:
                return {"success": False, "source": source, "error": str(exc)}
        if not os.path.exists(source):
            return {"success": False, "source": source, "error": f"Local file not found: {source}"}
        with open(source, "r", encoding="utf-8", errors="replace") as fh:
            return {"success": True, "source": source, "content": fh.read()}

    def analyze_script(self, content: str) -> Dict[str, Any]:
        warnings: List[str] = []
        if re.search(r"rm\s+-rf\s+[\/\$]", content):
            warnings.append("Destructive: Contains 'rm -rf' on variable or root path")
        if re.search(r"/etc/sudoers", content):
            warnings.append("Privilege: Modifies /etc/sudoers directly")
        if re.search(r"(?:ufw\s+disable|systemctl\s+stop\s+firewalld|nft\s+flush)", content, re.I):
            warnings.append("Firewall: Disables or flushes firewall rules")
        return {"total_lines": len(content.splitlines()), "risk_warnings": warnings, "is_clean": len(warnings) == 0}

    def archive_snapshot(self, source: str, content: str, analysis: Dict[str, Any]) -> str:
        return "(inline-audit-no-archive)"


def _default_tmux() -> Any:
    try:
        from tmux_mcp import TmuxManager
        return TmuxManager()
    except Exception:
        return _FallbackTmux()


def _default_auditor() -> Any:
    try:
        from santa_security.auditor import InstallerAuditor
        return InstallerAuditor()
    except Exception:
        return _FallbackAuditor()

# Curated catalog of packages categorized Ninite-style
PACKAGE_CATALOG = {
    "system_base": {
        "category": "Core System & Utilities",
        "items": {
            "curl": {"name": "cURL", "apt": "curl", "desc": "Command line tool for transferring data with URLs"},
            "wget": {"name": "Wget", "apt": "wget", "desc": "Network utility to retrieve files from the web"},
            "git": {"name": "Git", "apt": "git", "desc": "Fast, scalable distributed revision control system"},
            "tmux": {"name": "Tmux", "apt": "tmux", "desc": "Terminal multiplexer for background tabs and sessions"},
            "htop": {"name": "Htop", "apt": "htop", "desc": "Interactive processes viewer and system monitor"},
            "build-essential": {"name": "Build Essential", "apt": "build-essential", "desc": "Meta-package for compiling C/C++ packages"},
            "unzip": {"name": "Unzip & Zip", "apt": "unzip zip", "desc": "De-archiver for .zip files"},
            "jq": {"name": "jq", "apt": "jq", "desc": "Command-line JSON processor"}
        }
    },
    "security_network": {
        "category": "Security, Firewalls & Jails",
        "items": {
            "nftables": {"name": "nftables", "apt": "nftables", "desc": "Next-generation Linux kernel packet classification engine"},
            "fail2ban": {"name": "Fail2ban", "apt": "fail2ban", "desc": "Ban hosts that cause multiple authentication errors"},
            "ufw": {"name": "UFW Firewall", "apt": "ufw", "desc": "Program for managing a netfilter firewall"},
            "nmap": {"name": "Nmap", "apt": "nmap", "desc": "Network exploration tool and security / port scanner"}
        }
    },
    "shell_art": {
        "category": "Shell Productivity & Art",
        "items": {
            "ohmybash": {
                "name": "Oh-My-Bash",
                "custom_install": "bash -c \"$(curl -fsSL https://raw.githubusercontent.com/ohmybash/oh-my-bash/master/tools/install.sh)\" --unattended",
                "desc": "Open source, community-driven framework for managing your bash configuration"
            },
            "bash-completion": {"name": "Bash Completion", "apt": "bash-completion", "desc": "Programmable completion for the bash shell"}
        }
    },
    "database_directory": {
        "category": "Databases & Directory Services",
        "items": {
            "mariadb-server": {
                "name": "MariaDB Server",
                "apt": "mariadb-server mariadb-client",
                "post_install": (
                    "echo 'MariaDB installed. Run sudo mariadb-secure-installation to configure root/app users.'"
                ),
                "desc": "Fast relational database server (run mariadb-secure-installation after install)"
            },
            "openldap": {
                "name": "OpenLDAP slapd",
                "apt": "slapd ldap-utils",
                "desc": "Lightweight Directory Access Protocol server with ldap-utils"
            }
        }
    },
    "web_groupware": {
        "category": "Web Servers & Groupware",
        "items": {
            "apache2": {
                "name": "Apache2 Web Server",
                "apt": "apache2",
                "desc": "HTTP web server (pre-configured for Santa Rickroll RewriteMap)"
            },
            "php": {
                "name": "PHP & Modules",
                "apt": "php php-cli php-fpm php-mysql php-curl php-json php-mbstring",
                "desc": "PHP scripting runtime for web servers and proxy gateways"
            },
            "citadel": {
                "name": "Citadel Groupware",
                "apt": "citadel-suite",
                "desc": "Turnkey groupware BBS, calendaring, and messaging server"
            }
        }
    }
}


class SantasHelper:
    def __init__(self, catalog: Dict[str, Any] = None, tmux: Any = None, auditor: Any = None):
        self.catalog = catalog or PACKAGE_CATALOG
        self.tmux = tmux if tmux is not None else _default_tmux()
        self.auditor = auditor if auditor is not None else _default_auditor()

    def get_catalog(self) -> Dict[str, Any]:
        """Returns the full Ninite-style package catalog."""
        return self.catalog

    def audit_custom_url(self, url: str) -> Dict[str, Any]:
        """Fetches and audits a custom installer URL using InstallerAuditor."""
        fetched = self.auditor.fetch_installer(url)
        if not fetched.get("success"):
            return {"success": False, "url": url, "error": fetched.get("error", "Fetch failed")}
        analysis = self.auditor.analyze_script(fetched["content"])
        snapshot_dir = self.auditor.archive_snapshot(url, fetched["content"], analysis)
        return {
            "success": True,
            "url": url,
            "is_clean": analysis.get("is_clean", False),
            "risk_warnings": analysis.get("risk_warnings", []),
            "snapshot_dir": snapshot_dir,
        }

    def generate_provisioning_script(
        self,
        selected_keys: List[str],
        offline_deb_dir: Optional[str] = None,
        custom_installer_urls: Optional[List[str]] = None,
        audit_urls: bool = False,
    ) -> str:
        """
        Compiles all selections into a single, clean, unattended bash script.
        """
        apt_packages = []
        custom_commands = []
        post_commands = []

        # 1. Collect packages from selected keys
        for cat_key, cat_data in self.catalog.items():
            for item_key, item in cat_data["items"].items():
                if item_key in selected_keys or f"{cat_key}.{item_key}" in selected_keys:
                    if "apt" in item:
                        apt_packages.extend(item["apt"].split())
                    if "custom_install" in item:
                        custom_commands.append(f"# Custom installer: {item['name']}\n{item['custom_install']}")
                    if "post_install" in item:
                        post_commands.append(f"# Post-install setup: {item['name']}\n{item['post_install']}")

        # 2. Build the bash script lines
        lines = [
            "#!/usr/bin/env bash",
            "# 🎅 Santa's Little Helper - Unattended Provisioning Script",
            "# Generated via Santa MCP & Ninite-style Linux Engine",
            "set -euo pipefail",
            "",
            "echo '🎅 === SANTA PROVISIONING ENGINE STARTING ==='",
            "export DEBIAN_FRONTEND=noninteractive",
            ""
        ]

        # APT section
        if apt_packages:
            dedup_apt = sorted(set(apt_packages))
            lines.extend([
                "echo '📦 Updating package lists and upgrading base...'",
                "sudo apt-get update -y",
                "echo '📦 Installing selected packages: " + " ".join(dedup_apt) + "'",
                f"sudo apt-get install -y {' '.join(dedup_apt)}",
                ""
            ])

        # Offline DEBs section
        if offline_deb_dir:
            quoted_dir = shlex.quote(offline_deb_dir)
            lines.extend([
                f"# Offline DEB Package Scanner: {offline_deb_dir}",
                f"if [ -d {quoted_dir} ]; then",
                f"    echo '💿 Installing offline .deb packages from '{quoted_dir}'...'",
                f"    find {quoted_dir} -type f -name '*.deb' -exec sudo dpkg -i {{}} + || sudo apt-get install -f -y",
                "fi",
                ""
            ])

        # Custom installers (like Oh-My-Bash)
        if custom_commands:
            lines.append("# --- Custom Community Installers ---")
            lines.extend(custom_commands)
            lines.append("")

        # Custom installer URLs (audited)
        if custom_installer_urls:
            lines.append("# --- Audited Installer URLs ---")
            for url in custom_installer_urls:
                quoted_url = shlex.quote(url)
                if audit_urls:
                    audit = self.audit_custom_url(url)
                    if not audit.get("success"):
                        lines.append(f"# WARNING: Audit fetch failed for {url}: {audit.get('error')}")
                    elif not audit.get("is_clean"):
                        warnings = "; ".join(audit.get("risk_warnings", []))
                        lines.append(f"# WARNING: Risk flags detected for {url}: {warnings}")
                        lines.append(f"# Snapshot archived at: {audit.get('snapshot_dir')}")
                    else:
                        lines.append(f"# Audit clean; snapshot archived at: {audit.get('snapshot_dir')}")
                lines.append(f"echo '🔍 Running installer: '{quoted_url}")
                lines.append(f"curl -fsSL {quoted_url} | bash")
            lines.append("")

        # Post-install recipes (Bob's DB, configs)
        if post_commands:
            lines.append("# --- Post-Installation Configuration & Recipes ---")
            lines.extend(post_commands)
            lines.append("")

        lines.extend([
            "echo '🎅 === ALL PROVISIONING TASKS COMPLETED SUCCESSFULLY! ==='",
            "echo 'Your system is now ready.'"
        ])

        return "\n".join(lines) + "\n"

    def stage_to_tmux(self, script_content: str, target_pane: str = "santa_workshop:0.0") -> Dict[str, Any]:
        """
        Saves the generated provisioning script and stages it in a Tmux pane.
        """
        output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "santas_little_helper.sh")
        with open(output_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(script_content)

        cmd = f"bash {shlex.quote(output_path)}"
        # Send without auto-pressing Enter so the operator can review and press Enter
        res = self.tmux.send_keys(target_pane, cmd, press_enter=False)
        return {
            "success": res["success"],
            "script_path": output_path,
            "target_pane": target_pane,
            "note": "Script staged in Tmux pane. Review screen and press Enter to execute!"
        }
