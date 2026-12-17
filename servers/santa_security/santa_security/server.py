"""
Standalone MCP Server for Santa Security.

Default posture:
  - Admin Config File Generator mode (no root required, no live firewall changes).
  - Generates portable nftables, fail2ban, syslog-ng, and Apache RewriteMap configs.
  - Preserves opt-in live execution (santa_apply_nft_ruleset / santa_apply_fail2ban)
    and the --no-root safety flag (SANTA_NO_ROOT=True by default).
  - Automatically falls back to pure-stdlib JSON-RPC 2.0 over stdio if `mcp` is not installed.

Run:
  - stdio (default):   santa-security-mcp  (or: python -m santa_security.server)
  - streamable-http:   santa-security-mcp --transport streamable-http --port 8093
"""

from __future__ import annotations

import argparse
import inspect
import json
import sys
from typing import Any, Callable, Dict, List, Optional, Tuple

from . import config
from .auditor import InstallerAuditor
from .db import SantaDB
from .firewall import SantaFirewall
from .log_monitor import LogMonitor

SERVER_INSTRUCTIONS = (
    "Santa Security defaults to Admin Config File Generator mode (no root required). "
    "Use santa_generate_config_bundle, santa_generate_nft_ruleset, santa_generate_fail2ban, "
    "santa_generate_nft_atomic, santa_generate_nft_snippet, santa_generate_syslog_ng, and "
    "santa_generate_rickroll_map to produce portable configuration files for human admins. "
    "Live execution tools (santa_apply_nft_ruleset, santa_apply_fail2ban) stay in safe preview "
    "mode unless explicitly opted in with no_root=False, dry_run=False, and allow_execution=True on Linux."
)


def _py_type_to_json(ann: Any) -> str:
    s = str(ann)
    if ann is bool or "bool" in s:
        return "boolean"
    if ann is int or "int" in s:
        return "integer"
    if ann is float or "float" in s:
        return "number"
    return "string"


def _tool_input_schema(fn: Callable[..., Any]) -> Dict[str, Any]:
    sig = inspect.signature(fn)
    props: Dict[str, Any] = {}
    required: List[str] = []
    for name, param in sig.parameters.items():
        props[name] = {"type": _py_type_to_json(param.annotation)}
        if param.default is inspect.Parameter.empty:
            required.append(name)
    schema: Dict[str, Any] = {"type": "object", "properties": props}
    if required:
        schema["required"] = required
    return schema


def build_tool_registry(
    no_root: Optional[bool] = None,
    dry_run: Optional[bool] = None,
    allow_execution: Optional[bool] = None,
    db_path: Optional[str] = None,
) -> List[Tuple[str, str, Callable[..., str]]]:
    db = SantaDB(db_path=db_path)
    fw = SantaFirewall(
        db=db,
        no_root=no_root,
        dry_run=dry_run,
        allow_execution=allow_execution,
    )
    monitor = LogMonitor(db, fw)
    auditor = InstallerAuditor()

    def santa_status() -> str:
        """Return Santa Security's active mode (config_generator by default), no_root/dry_run flags, and list counts."""
        policy = fw.get_execution_policy()
        naughty = db.get_entries(list_type="naughty")
        nice = db.get_entries(list_type="nice")
        pending = [e for e in naughty if e["status"] == "pending"]
        return json.dumps(
            {
                "mode": policy["mode"],
                "no_root": policy["no_root"],
                "dry_run": policy["dry_run"],
                "allow_execution": policy["allow_execution"],
                "can_execute_live": policy["can_execute_live"],
                "policy_reason": policy["reason"],
                "database": "mysql" if db.use_mysql else f"sqlite ({db.db_path})",
                "naughty_total": len(naughty),
                "naughty_pending": len(pending),
                "nice_total": len(nice),
            },
            indent=2,
        )

    def santa_generate_config_bundle(
        output_dir: str = "",
        protected_ports: str = "22,504",
        enable_cloudflare: bool = True,
        enable_ipv6: bool = False,
        include_mail: bool = True,
        include_ejabberd: bool = True,
        knock_url: str = "",
        include_pending_rickroll: bool = False,
        write_files: bool = False,
    ) -> str:
        """Generate a complete admin config file bundle (nftables.nft, atomic reload script, fail2ban jail/filter, syslog-ng, Apache rickroll map, and DEPLOY_CHECKLIST.md). Set write_files=True and output_dir to save directly to disk without root."""
        ports = [int(p.strip()) for p in protected_ports.split(",") if p.strip()]
        target_dir = output_dir or (config.DEFAULT_OUTPUT_DIR if write_files else None)
        res = fw.generate_admin_config_bundle(
            output_dir=target_dir,
            protected_ports=ports,
            enable_cloudflare=enable_cloudflare,
            enable_ipv6=enable_ipv6,
            include_mail=include_mail,
            include_ejabberd=include_ejabberd,
            knock_url=knock_url or None,
            include_pending_rickroll=include_pending_rickroll,
            write_files=write_files,
        )
        return json.dumps(res, indent=2)

    def santa_generate_nft_ruleset(
        protected_ports: str = "22,504",
        enable_cloudflare: bool = True,
        enable_ipv6: bool = False,
        include_mail: bool = True,
        include_ejabberd: bool = True,
    ) -> str:
        """Generate a production-grade /etc/nftables.nft ruleset config file for admin review."""
        ports = [int(p.strip()) for p in protected_ports.split(",") if p.strip()]
        return fw.generate_nft_ruleset(
            protected_ports=ports,
            enable_cloudflare=enable_cloudflare,
            enable_ipv6=enable_ipv6,
            include_mail=include_mail,
            include_ejabberd=include_ejabberd,
        )

    def santa_generate_nft_atomic(config_path: str = "/etc/nftables.nft") -> str:
        """Generate an atomic nftables syntax-check & reload shell script (nft -c -f && nft -f)."""
        return fw.generate_nft_atomic_script(config_path=config_path)

    def santa_generate_nft_snippet(
        service_name: str,
        ports: str,
        protocol: str = "tcp",
        chain: str = "input",
    ) -> str:
        """Generate a modular /etc/nftables.d/<service>.nft drop-in rule snippet."""
        port_list = [int(p.strip()) for p in ports.split(",") if p.strip()]
        return fw.generate_nft_modular_snippet(service_name, port_list, protocol=protocol, chain=chain)

    def santa_generate_fail2ban(protected_ports: str = "22,504", knock_url: str = "") -> str:
        """Generate Gentoo-compliant fail2ban jail (/etc/fail2ban/jail.d/santa.local) and pass2ban filter (/etc/fail2ban/filter.d/santas-nice.conf)."""
        return json.dumps(
            {
                "jail_path": "/etc/fail2ban/jail.d/santa.local",
                "jail_content": fw.generate_fail2ban_jail(protected_ports=protected_ports),
                "filter_path": "/etc/fail2ban/filter.d/santas-nice.conf",
                "filter_content": fw.generate_fail2ban_filter(knock_url=knock_url or None),
                "client_commands": fw.generate_fail2ban_client_commands(),
            },
            indent=2,
        )

    def santa_generate_syslog_ng(log_prefix: str = "[SANTA-DROP]: ") -> str:
        """Generate a syslog-ng config snippet for routing nftables logs."""
        return fw.generate_syslog_ng_nft_config(log_prefix=log_prefix)

    def santa_generate_rickroll_map(include_pending: bool = False) -> str:
        """Generate an Apache RewriteMap (/etc/apache2/rickroll-list.txt) for non-root Layer 7 deflection."""
        return fw.generate_apache_rickroll_map(include_pending=include_pending)

    def santa_apply_nft_ruleset(
        config_path: str = "/etc/nftables.nft",
        validate_only: bool = True,
        no_root: bool = True,
        allow_execution: bool = False,
    ) -> str:
        """Preview or (when explicitly opted in on Linux with no_root=False and allow_execution=True) validate/apply an nftables config file."""
        res = fw.apply_nft_ruleset(
            config_path=config_path,
            validate_only=validate_only,
            no_root=no_root,
            dry_run=not allow_execution,
            allow_execution=allow_execution,
        )
        return json.dumps(res, indent=2)

    def santa_apply_fail2ban(
        jail: str = "sshd",
        action: str = "status",
        target: str = "",
        no_root: bool = True,
        allow_execution: bool = False,
    ) -> str:
        """Preview or (when explicitly opted in on Linux with no_root=False and allow_execution=True) execute a fail2ban-client command."""
        res = fw.apply_fail2ban_command(
            jail=jail,
            action=action,
            target=target,
            no_root=no_root,
            dry_run=not allow_execution,
            allow_execution=allow_execution,
        )
        return json.dumps(res, indent=2)

    def santa_propose(target: str, list_type: str, reason: str, notes: str = "") -> str:
        """Record a target IP or hostname onto Santa's Naughty or Nice paper-trail list (used when generating configs)."""
        if list_type.lower() == "nice":
            res = fw.propose_nice(target, reason, notes=notes)
        else:
            res = fw.propose_naughty(target, reason, notes=notes)
        return json.dumps(res, indent=2)

    def santa_authorize(entry_id: int, decision: str, reviewer: str = "human_operator") -> str:
        """Approve or reject a pending Naughty/Nice paper-trail entry ('approved' or 'rejected')."""
        return json.dumps(fw.authorize_decision(entry_id, decision, reviewer=reviewer), indent=2)

    def santa_list_entries(list_type: str = "", status: str = "") -> str:
        """List Naughty and/or Nice entries recorded in Santa's paper-trail database."""
        return json.dumps(db.get_entries(list_type=list_type or None, status=status or None), indent=2)

    def santa_audit_trail(limit: int = 30) -> str:
        """Inspect recent audit paper-trail events."""
        return json.dumps(db.get_audit_trail(limit=limit), indent=2)

    def santa_inspect_counters(raw_nft_text: str = "") -> str:
        """Inspect nftables packet/byte counters and return attack defense telemetry insights."""
        return fw.get_telemetry_report(raw_nft_text=raw_nft_text or None)

    def santa_parse_log(log_text: str, hostname: str = "server", auto_propose: bool = True) -> str:
        """Parse auth/fail2ban/web log text to extract hostile probes or secret knocks."""
        return json.dumps(
            monitor.process_log_text(log_text, hostname=hostname, auto_propose_naughty=auto_propose),
            indent=2,
        )

    def installer_audit(source: str) -> str:
        """Fetch and statically audit a curl|sh installer URL or local script for packages, paths, and risks."""
        fetched = auditor.fetch_installer(source)
        if not fetched.get("success"):
            return json.dumps(fetched, indent=2)
        analysis = auditor.analyze_script(fetched["content"])
        snapshot = auditor.archive_snapshot(source, fetched["content"], analysis)
        return json.dumps({"source": source, "snapshot_dir": snapshot, "analysis": analysis}, indent=2)

    fns = [
        santa_status,
        santa_generate_config_bundle,
        santa_generate_nft_ruleset,
        santa_generate_nft_atomic,
        santa_generate_nft_snippet,
        santa_generate_fail2ban,
        santa_generate_syslog_ng,
        santa_generate_rickroll_map,
        santa_apply_nft_ruleset,
        santa_apply_fail2ban,
        santa_propose,
        santa_authorize,
        santa_list_entries,
        santa_audit_trail,
        santa_inspect_counters,
        santa_parse_log,
        installer_audit,
    ]
    return [(fn.__name__, (fn.__doc__ or "").strip(), fn) for fn in fns]


class StdioMCPFallbackServer:
    """Zero-dependency pure-stdlib JSON-RPC 2.0 stdio MCP server."""

    def __init__(self, registry: List[Tuple[str, str, Callable[..., str]]]) -> None:
        self._tools = {name: (doc, fn) for name, doc, fn in registry}

    def handle_request(self, msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        method = msg.get("method")
        req_id = msg.get("id")
        params = msg.get("params") or {}

        if method == "notifications/initialized" or (str(method or "").startswith("notifications/") and req_id is None):
            return None
        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}
        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2025-03-26",
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": {"name": "SantaSecurityMCP", "version": "0.2.0"},
                    "instructions": SERVER_INSTRUCTIONS,
                },
            }
        if method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "tools": [
                        {"name": name, "description": doc, "inputSchema": _tool_input_schema(fn)}
                        for name, (doc, fn) in self._tools.items()
                    ]
                },
            }
        if method == "tools/call":
            tname = params.get("name")
            args = params.get("arguments") or {}
            if tname not in self._tools:
                return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown tool: {tname}"}}
            _doc, fn = self._tools[tname]
            try:
                text = fn(**args)
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"content": [{"type": "text", "text": str(text)}], "isError": False},
                }
            except Exception as exc:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"content": [{"type": "text", "text": json.dumps({"ok": False, "error": str(exc)})}], "isError": True},
                }
        if req_id is None:
            return None
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}

    def run_stdio(self) -> None:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError as exc:
                sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}) + "\n")
                sys.stdout.flush()
                continue
            resp = self.handle_request(msg)
            if resp is not None:
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()


def create_server(
    no_root: Optional[bool] = None,
    dry_run: Optional[bool] = None,
    allow_execution: Optional[bool] = None,
    db_path: Optional[str] = None,
):
    from mcp.server.fastmcp import FastMCP

    mcp = FastMCP("SantaSecurityMCP", instructions=SERVER_INSTRUCTIONS)
    for _name, _doc, fn in build_tool_registry(
        no_root=no_root,
        dry_run=dry_run,
        allow_execution=allow_execution,
        db_path=db_path,
    ):
        mcp.tool()(fn)
    return mcp


def main(argv: Optional[List[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="Santa Security standalone MCP server (Admin Config File Generator by default)"
    )
    parser.add_argument("--transport", choices=["stdio", "streamable-http"], default="stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8093)
    parser.add_argument(
        "--no-root",
        dest="no_root",
        action="store_true",
        default=config.NO_ROOT,
        help="Block root firewall execution (default: True; pass --allow-root to permit opt-in live execution).",
    )
    parser.add_argument(
        "--allow-root",
        dest="no_root",
        action="store_false",
        help="Disable --no-root guard (only active if --apply is also passed on Linux).",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        default=config.ALLOW_EXECUTION and not config.DRY_RUN,
        help="Opt-in to allow live nft/fail2ban execution (requires --allow-root on Linux).",
    )
    parser.add_argument("--db-path", default=None, help="Optional SQLite DB path.")
    parser.add_argument("--fallback-stdio", action="store_true", help="Force built-in zero-dependency stdio server.")
    args = parser.parse_args(argv)

    registry_kwargs = dict(
        no_root=args.no_root,
        dry_run=not args.apply,
        allow_execution=args.apply,
        db_path=args.db_path,
    )

    if args.fallback_stdio:
        StdioMCPFallbackServer(build_tool_registry(**registry_kwargs)).run_stdio()
        return

    try:
        mcp = create_server(**registry_kwargs)
    except ImportError:
        if args.transport == "streamable-http":
            raise RuntimeError("`mcp` package is required for streamable-http transport (pip install mcp).")
        StdioMCPFallbackServer(build_tool_registry(**registry_kwargs)).run_stdio()
        return

    if args.transport == "streamable-http":
        mcp.settings.host = args.host
        mcp.settings.port = args.port
        mcp.run(transport="streamable-http")
    else:
        mcp.run()


if __name__ == "__main__":
    main()
