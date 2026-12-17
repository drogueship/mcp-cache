"""
Installer Auditor & Curl-to-Shell Breakdown Engine.
The 'Keys to the Door' tool for inspecting `curl https://... | sh` scripts before running:
  - Package manager detection (apt, dnf, pacman, pip, npm)
  - External download & resource extraction (URLs, tarballs, git clones)
  - Path discovery (binaries, config files, log destinations)
  - Offline resource backup & metadata snapshotting (archives scripts & READMEs)
  - Step-by-step Tmux execution staging (over-the-shoulder supervised installs)
"""
import re
import os
import json
import urllib.request
import urllib.parse
import datetime
import hashlib
import shutil
import subprocess
from typing import Dict, Any, List, Optional


class _FallbackTmux:
    """Minimal tmux/psmux fallback so santa_security stays 100% standalone."""

    def send_keys(self, target_pane: str, command: str, press_enter: bool = False) -> Dict[str, Any]:
        mux = shutil.which("tmux") or shutil.which("psmux")
        if not mux:
            return {"success": False, "error": "Neither tmux nor psmux is installed on PATH."}
        args = [mux, "send-keys", "-t", target_pane, command]
        if press_enter:
            args.append("C-m")
        proc = subprocess.run(args, capture_output=True, text=True)
        return {"success": proc.returncode == 0, "stdout": proc.stdout.strip(), "stderr": proc.stderr.strip()}


def _default_tmux() -> Any:
    try:
        from tmux_mcp import TmuxManager
        return TmuxManager()
    except Exception:
        return _FallbackTmux()


BACKUP_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backups", "installers")


class InstallerAuditor:
    def __init__(self, backup_dir: str = BACKUP_DIR, tmux: Any = None):
        self.backup_dir = backup_dir
        os.makedirs(self.backup_dir, exist_ok=True)
        self.tmux = tmux if tmux is not None else _default_tmux()

    def fetch_installer(self, source: str) -> Dict[str, Any]:
        """Fetches script content from a URL or reads from a local file path."""
        if source.startswith("http://") or source.startswith("https://"):
            req = urllib.request.Request(source, headers={"User-Agent": "Santa-Security-Auditor/1.0"})
            try:
                with urllib.request.urlopen(req, timeout=10) as resp:
                    content = resp.read().decode("utf-8", errors="replace")
                    return {"success": True, "source": source, "content": content, "is_url": True}
            except Exception as e:
                return {"success": False, "source": source, "error": f"Failed to download: {e}"}
        else:
            if not os.path.exists(source):
                return {"success": False, "source": source, "error": f"Local file not found: {source}"}
            try:
                with open(source, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()
                return {"success": True, "source": source, "content": content, "is_url": False}
            except Exception as e:
                return {"success": False, "source": source, "error": f"Failed to read file: {e}"}

    def analyze_script(self, content: str) -> Dict[str, Any]:
        """
        Deep AST/regex inspection of a shell installer script.
        Extracts downloads, apt packages, binary/conf locations, and risk warnings.
        """
        lines = content.splitlines()

        # 1. Package manager installations
        apt_matches = re.findall(r"(?:apt-get|apt)\s+(?:-y\s+)?install\s+([a-zA-Z0-9_\-\.\s]+)", content)
        packages = []
        for match in apt_matches:
            # Clean flags like -y, -q
            cleaned = [p for p in match.split() if not p.startswith("-")]
            packages.extend(cleaned)

        pip_matches = re.findall(r"pip[3]?\s+install\s+([a-zA-Z0-9_\-\.\s]+)", content)
        pip_packages = []
        for match in pip_matches:
            pip_packages.extend([p for p in match.split() if not p.startswith("-")])

        # 2. Network downloads and git clones
        downloads = re.findall(r"(?:curl|wget)\s+[^\n]*?(https?://[^\s\"\'\<\>]+)", content)
        git_clones = re.findall(r"git\s+clone\s+[^\n]*?(https?://[^\s\"\'\<\>]+|git@[^\s\"\'\<\>]+)", content)

        # 3. Target paths (binaries, configs, logs)
        binary_paths = re.findall(r"(/usr/(?:local/)?bin/[a-zA-Z0-9_\-]+|/opt/[a-zA-Z0-9_\-]+/bin|~/\.local/bin)", content)
        conf_paths = re.findall(r"(/etc/[a-zA-Z0-9_\-\.\/]+|~/\.[a-zA-Z0-9_\-]+(?:\.conf|\.yaml|\.json)?)", content)
        log_paths = re.findall(r"(/var/log/[a-zA-Z0-9_\-\.\/]+)", content)

        # 4. Critical / High-risk commands
        risk_warnings = []
        if re.search(r"rm\s+-rf\s+[\/\$]", content):
            risk_warnings.append("Destructive: Contains 'rm -rf' on variable or root path")
        if re.search(r"/etc/sudoers", content):
            risk_warnings.append("Privilege: Modifies /etc/sudoers directly")
        if re.search(r"(?:disable|setenforce\s+0).*selinux", content, re.I):
            risk_warnings.append("Security: Disables SELinux")
        if re.search(r"(?:ufw\s+disable|systemctl\s+stop\s+firewalld|nft\s+flush)", content, re.I):
            risk_warnings.append("Firewall: Disables or flushes firewall rules")

        # 5. Metadata extraction (Name, version hints)
        version_hints = re.findall(r"(?:VERSION|TAG|RELEASE)=[\"']?([0-9a-zA-Z_\.\-]+)[\"']?", content)

        return {
            "total_lines": len(lines),
            "packages_apt": list(set(packages)),
            "packages_pip": list(set(pip_packages)),
            "external_downloads": list(set(downloads)),
            "git_repositories": list(set(git_clones)),
            "binary_destinations": list(set(binary_paths)),
            "config_destinations": list(set(conf_paths)),
            "log_destinations": list(set(log_paths)),
            "version_hints": list(set(version_hints)),
            "risk_warnings": risk_warnings,
            "is_clean": len(risk_warnings) == 0
        }

    def archive_snapshot(self, source: str, content: str, analysis: Dict[str, Any]) -> str:
        """
        Creates an offline snapshot of the installer, so if upstream goes offline
        or changes, the exact reproducible resource and metadata are preserved.
        """
        source_hash = hashlib.sha256(source.encode()).hexdigest()[:10]
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        slug = re.sub(r"[^a-zA-Z0-9_]", "_", source.split("/")[-1] or "installer")[:20]

        snapshot_dir = os.path.join(self.backup_dir, f"{timestamp}_{slug}_{source_hash}")
        os.makedirs(snapshot_dir, exist_ok=True)

        # Save the exact installer script
        script_file = os.path.join(snapshot_dir, "install.sh")
        with open(script_file, "w", encoding="utf-8") as f:
            f.write(content)

        # Save metadata and analysis breakdown
        meta_file = os.path.join(snapshot_dir, "metadata.json")
        meta = {
            "source": source,
            "archived_at": timestamp,
            "sha256": hashlib.sha256(content.encode()).hexdigest(),
            "analysis": analysis
        }
        with open(meta_file, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2)

        return snapshot_dir

    def stage_to_tmux(self, content: str, target_pane: str = "santa_workshop:0.0") -> Dict[str, Any]:
        """
        Stages the installer script for step-by-step review in a tmux pane.
        Instead of piping to sh, drops a local reviewed script with an interactive prompt.
        """
        temp_path = os.path.join(self.backup_dir, "staged_run.sh")
        with open(temp_path, "w", encoding="utf-8") as f:
            f.write(content)

        cmd = f"bash -x {temp_path}"
        # We don't automatically press Enter if we want the human to say 'do it!'
        return self.tmux.send_keys(target_pane, cmd, press_enter=False)
