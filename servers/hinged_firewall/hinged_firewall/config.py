"""
Standalone configuration for Hinged Firewall.

Default posture:
  - Admin Config File Generator mode (no root required, no live firewall changes).
  - Live execution remains available as an explicit opt-in (HINGED_ALLOW_EXECUTION=True,
    HINGED_DRY_RUN=False, HINGED_NO_ROOT=False on a Linux host with nft/fail2ban).
  - The no-root flag (HINGED_NO_ROOT / --no-root) defaults to True and acts as a hard
    guard against privileged system mutations whenever enabled.
"""

import os
from typing import Any, Dict, Optional


def _env_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in ("true", "1", "yes", "on")


# --- Mode & Safety Flags ---
# Default: config_generator (generates portable nftables/fail2ban/syslog-ng/apache configs for admins)
HINGED_MODE = os.getenv("HINGED_MODE", "config_generator").strip().lower() or "config_generator"

# Preserved --no-root safety flag (default True: never invoke root-requiring firewall commands)
NO_ROOT = _env_bool("HINGED_NO_ROOT", True)

# Preserved DRY_RUN paper-trail flag (default True: document/generate only, never mutate live rules)
DRY_RUN = _env_bool("HINGED_DRY_RUN", True)

# Explicit opt-in required to execute live nft/fail2ban system commands
ALLOW_EXECUTION = _env_bool("HINGED_ALLOW_EXECUTION", False)

# Default directory when writing generated admin config bundles
DEFAULT_OUTPUT_DIR = os.getenv("HINGED_OUTPUT_DIR", os.path.join(os.getcwd(), "hinged_configs"))

# --- Database Configuration ---
# Supports MySQL with automatic fallback to local SQLite for zero-config operation.
USE_MYSQL = _env_bool("HINGED_USE_MYSQL", False)
MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "hinged")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_DB = os.getenv("MYSQL_DB", "hinged_firewall")

# Pass2ban HTTP secret knock path (set HINGED_KNOCK_PATH in environment for production)
HINGED_KNOCK_PATH = os.getenv("HINGED_KNOCK_PATH", "/secret-knock/")

# SQLite fallback path
SQLITE_DB_PATH = os.getenv(
    "HINGED_DB_PATH",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "hinged.db"),
)


def resolve_execution_policy(
    no_root: Optional[bool] = None,
    dry_run: Optional[bool] = None,
    allow_execution: Optional[bool] = None,
    platform_name: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Evaluates the active execution policy.

    Live system execution is ONLY permitted when ALL of the following hold:
      1. Host is POSIX/Linux (not Windows)
      2. no_root is False (--allow-root / HINGED_NO_ROOT=False)
      3. dry_run is False (HINGED_DRY_RUN=False)
      4. allow_execution is True (HINGED_ALLOW_EXECUTION=True or --apply)
    Otherwise Hinged Firewall operates as a non-root admin config file generator.
    """
    eff_no_root = NO_ROOT if no_root is None else bool(no_root)
    eff_dry_run = DRY_RUN if dry_run is None else bool(dry_run)
    eff_allow = ALLOW_EXECUTION if allow_execution is None else bool(allow_execution)
    eff_platform = platform_name if platform_name is not None else os.name

    if eff_platform == "nt":
        return {
            "mode": "config_generator",
            "no_root": eff_no_root,
            "dry_run": eff_dry_run,
            "allow_execution": eff_allow,
            "can_execute_live": False,
            "reason": "Windows host detected: config file generator mode only (never modifies Windows Firewall).",
        }
    if eff_no_root:
        return {
            "mode": "config_generator",
            "no_root": True,
            "dry_run": eff_dry_run,
            "allow_execution": eff_allow,
            "can_execute_live": False,
            "reason": "Blocked by --no-root flag (HINGED_NO_ROOT=True): running in admin config file generator mode.",
        }
    if eff_dry_run or not eff_allow:
        return {
            "mode": "config_generator",
            "no_root": False,
            "dry_run": eff_dry_run,
            "allow_execution": eff_allow,
            "can_execute_live": False,
            "reason": "Default admin config file generator mode (set HINGED_DRY_RUN=False and HINGED_ALLOW_EXECUTION=True or pass --apply --allow-root to execute live).",
        }
    return {
        "mode": "live",
        "no_root": False,
        "dry_run": False,
        "allow_execution": True,
        "can_execute_live": True,
        "reason": "Live execution explicitly opted in (no_root=False, dry_run=False, allow_execution=True).",
    }
