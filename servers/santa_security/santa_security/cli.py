"""
Standalone Admin CLI for Santa Security.

By default, runs in Admin Config File Generator mode (--no-root enabled by default).
Live firewall execution remains available via explicit opt-in (--allow-root --apply)
on Linux hosts.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from . import config
from .auditor import InstallerAuditor
from .db import SantaDB
from .firewall import SantaFirewall
from .log_monitor import LogMonitor


def _make_firewall(args: argparse.Namespace) -> SantaFirewall:
    db = SantaDB(db_path=getattr(args, "db_path", None))
    no_root = bool(getattr(args, "no_root", True))
    allow_exec = bool(getattr(args, "apply", False))
    dry_run = not allow_exec
    return SantaFirewall(db=db, no_root=no_root, dry_run=dry_run, allow_execution=allow_exec)


def cmd_status(args: argparse.Namespace) -> None:
    fw = _make_firewall(args)
    policy = fw.get_execution_policy()
    naughty = fw.db.get_entries(list_type="naughty")
    nice = fw.db.get_entries(list_type="nice")
    pending = [e for e in naughty if e["status"] == "pending"]
    out = {
        "mode": policy["mode"],
        "no_root": policy["no_root"],
        "dry_run": policy["dry_run"],
        "can_execute_live": policy["can_execute_live"],
        "policy_reason": policy["reason"],
        "database": "mysql" if fw.db.use_mysql else f"sqlite ({fw.db.db_path})",
        "naughty_total": len(naughty),
        "naughty_pending": len(pending),
        "nice_total": len(nice),
    }
    print(json.dumps(out, indent=2))


def cmd_generate(args: argparse.Namespace) -> None:
    fw = _make_firewall(args)
    ports = [int(p.strip()) for p in args.ports.split(",") if p.strip()]
    res = fw.generate_admin_config_bundle(
        output_dir=args.output_dir,
        protected_ports=ports,
        enable_cloudflare=not args.no_cloudflare,
        enable_ipv6=args.ipv6,
        include_mail=not args.no_mail,
        include_ejabberd=not args.no_ejabberd,
        knock_url=args.knock_url,
        include_pending_rickroll=args.include_pending,
        write_files=not args.stdout_only,
    )
    if args.stdout_only:
        for rel, meta in res["files"].items():
            print(f"===== {rel} (target: {meta['target_path']}) =====")
            print(meta["content"])
    else:
        summary = {
            "success": res["success"],
            "mode": res["mode"],
            "no_root": res["no_root"],
            "root_used": res["root_used"],
            "output_dir": res["output_dir"],
            "written_files": res["written_files"],
        }
        print(json.dumps(summary, indent=2))


def cmd_nft_preview(args: argparse.Namespace) -> None:
    fw = _make_firewall(args)
    ports = [int(p.strip()) for p in args.ports.split(",") if p.strip()]
    print(
        fw.generate_nft_ruleset(
            protected_ports=ports,
            enable_cloudflare=not args.no_cloudflare,
            enable_ipv6=args.ipv6,
            include_mail=not args.no_mail,
            include_ejabberd=not args.no_ejabberd,
        )
    )


def cmd_nft_atomic(args: argparse.Namespace) -> None:
    fw = _make_firewall(args)
    print(fw.generate_nft_atomic_script(config_path=args.config_path))


def cmd_nft_snippet(args: argparse.Namespace) -> None:
    fw = _make_firewall(args)
    ports = [int(p.strip()) for p in args.ports.split(",") if p.strip()]
    print(fw.generate_nft_modular_snippet(args.service, ports, protocol=args.protocol, chain=args.chain))


def cmd_fail2ban_preview(args: argparse.Namespace) -> None:
    fw = _make_firewall(args)
    print(fw.generate_fail2ban_jail(protected_ports=args.ports))
    print("---")
    print(fw.generate_fail2ban_filter(knock_url=args.knock_url))


def cmd_syslog_ng(args: argparse.Namespace) -> None:
    print(SantaFirewall.generate_syslog_ng_nft_config(log_prefix=args.prefix))


def cmd_export_rickroll(args: argparse.Namespace) -> None:
    fw = _make_firewall(args)
    res = fw.export_apache_rickroll_file(filepath=args.output, include_pending=args.include_pending)
    print(json.dumps(res, indent=2))


def cmd_apply_nft(args: argparse.Namespace) -> None:
    fw = _make_firewall(args)
    res = fw.apply_nft_ruleset(
        config_path=args.config_path,
        validate_only=args.validate_only,
        no_root=args.no_root,
        dry_run=not args.apply,
        allow_execution=args.apply,
    )
    print(json.dumps(res, indent=2))
    if not res.get("success"):
        sys.exit(1)


def cmd_list(args: argparse.Namespace) -> None:
    fw = _make_firewall(args)
    print(json.dumps(fw.db.get_entries(list_type=args.type, status=args.status), indent=2))


def cmd_propose(args: argparse.Namespace) -> None:
    fw = _make_firewall(args)
    if args.type == "naughty":
        res = fw.propose_naughty(args.target, args.reason, notes=args.notes)
    else:
        res = fw.propose_nice(args.target, args.reason, notes=args.notes)
    print(json.dumps(res, indent=2))


def cmd_authorize(args: argparse.Namespace) -> None:
    fw = _make_firewall(args)
    print(json.dumps(fw.authorize_decision(args.id, args.decision, reviewer=args.reviewer), indent=2))


def cmd_audit(args: argparse.Namespace) -> None:
    fw = _make_firewall(args)
    print(json.dumps(fw.db.get_audit_trail(limit=args.limit), indent=2))


def cmd_parse_log(args: argparse.Namespace) -> None:
    fw = _make_firewall(args)
    monitor = LogMonitor(fw.db, fw)
    with open(args.filepath, "r", encoding="utf-8", errors="replace") as fh:
        content = fh.read()
    res = monitor.process_log_text(content, hostname=args.hostname, auto_propose_naughty=not args.no_propose)
    print(json.dumps(res, indent=2))


def cmd_inspect_counters(args: argparse.Namespace) -> None:
    fw = _make_firewall(args)
    raw = None
    if args.file:
        with open(args.file, "r", encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
    if args.json:
        print(json.dumps(fw.inspect_counters(raw_nft_text=raw), indent=2))
    else:
        print(fw.get_telemetry_report(raw_nft_text=raw))


def cmd_audit_installer(args: argparse.Namespace) -> None:
    auditor = InstallerAuditor()
    fetched = auditor.fetch_installer(args.source)
    if not fetched.get("success"):
        print(json.dumps(fetched, indent=2))
        sys.exit(1)
    analysis = auditor.analyze_script(fetched["content"])
    snapshot = auditor.archive_snapshot(args.source, fetched["content"], analysis)
    print(json.dumps({"source": args.source, "snapshot_dir": snapshot, "analysis": analysis}, indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="santa-security",
        description=(
            "Santa Security — Admin firewall config file generator by default (--no-root). "
            "Generates portable nftables, fail2ban, syslog-ng, and Apache RewriteMap configs, "
            "with explicit opt-in live execution (--allow-root --apply)."
        ),
    )
    parser.add_argument(
        "--no-root",
        dest="no_root",
        action="store_true",
        default=config.NO_ROOT,
        help="Do not execute privileged root firewall commands (default: True; pass --allow-root to permit opt-in live execution).",
    )
    parser.add_argument(
        "--allow-root",
        dest="no_root",
        action="store_false",
        help="Explicitly disable the --no-root guard (only takes effect together with --apply on Linux).",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        default=config.ALLOW_EXECUTION and not config.DRY_RUN,
        help="Explicit opt-in to execute live nft/fail2ban commands (requires --allow-root on Linux).",
    )
    parser.add_argument("--db-path", default=None, help="Optional SQLite database path override.")

    sub = parser.add_subparsers(dest="command")

    # Primary default command: generate admin config bundle
    p_gen = sub.add_parser("generate", help="Generate complete admin config file bundle (default non-root workflow)")
    p_gen.add_argument("-o", "--output-dir", default=config.DEFAULT_OUTPUT_DIR, help="Directory to write generated config files")
    p_gen.add_argument("--ports", default="22,504", help="Comma-separated protected ports for Nice list")
    p_gen.add_argument("--no-cloudflare", action="store_true", help="Disable Cloudflare origin restriction")
    p_gen.add_argument("--ipv6", action="store_true", help="Enable IPv6 rules and Cloudflare IPv6 ranges")
    p_gen.add_argument("--no-mail", action="store_true", help="Omit mail service rules")
    p_gen.add_argument("--no-ejabberd", action="store_true", help="Omit ejabberd/XMPP service rules")
    p_gen.add_argument("--knock-url", default=None, help="Secret HTTP knock path for pass2ban filter")
    p_gen.add_argument("--include-pending", action="store_true", help="Include pending naughty entries in rickroll map")
    p_gen.add_argument("--stdout-only", action="store_true", help="Print generated config files to stdout instead of writing files")

    sub.add_parser("status", help="Show active mode, --no-root flag state, and Naughty/Nice list counts")

    p_nft = sub.add_parser("nft-preview", help="Print generated /etc/nftables.nft ruleset")
    p_nft.add_argument("--ports", default="22,504")
    p_nft.add_argument("--no-cloudflare", action="store_true")
    p_nft.add_argument("--ipv6", action="store_true")
    p_nft.add_argument("--no-mail", action="store_true")
    p_nft.add_argument("--no-ejabberd", action="store_true")

    p_atomic = sub.add_parser("nft-atomic", help="Print atomic nftables validation & reload script")
    p_atomic.add_argument("--config-path", default="/etc/nftables.nft")

    p_snip = sub.add_parser("nft-snippet", help="Generate a modular /etc/nftables.d/<service>.nft drop-in")
    p_snip.add_argument("service", help="Service name")
    p_snip.add_argument("--ports", required=True, help="Comma-separated port numbers")
    p_snip.add_argument("--protocol", default="tcp", choices=["tcp", "udp"])
    p_snip.add_argument("--chain", default="input")

    p_f2b = sub.add_parser("fail2ban-preview", help="Print generated fail2ban jail and pass2ban filter configs")
    p_f2b.add_argument("--ports", default="22,504")
    p_f2b.add_argument("--knock-url", default=None)

    p_sys = sub.add_parser("syslog-ng", help="Print syslog-ng nftables logging config snippet")
    p_sys.add_argument("--prefix", default="[SANTA-DROP]: ")

    p_rick = sub.add_parser("export-rickroll", help="Export Apache RewriteMap rickroll-list.txt")
    p_rick.add_argument("--output", default="rickroll-list.txt")
    p_rick.add_argument("--include-pending", action="store_true")

    p_apply = sub.add_parser("apply-nft", help="Apply or dry-validate an nftables config file (opt-in: requires --allow-root --apply)")
    p_apply.add_argument("--config-path", default="/etc/nftables.nft")
    p_apply.add_argument("--validate-only", action="store_true", help="Only run 'nft -c -f' syntax check")

    p_list = sub.add_parser("list", help="List Naughty/Nice entries")
    p_list.add_argument("--type", choices=["naughty", "nice"], default=None)
    p_list.add_argument("--status", choices=["pending", "approved", "rejected"], default=None)

    p_prop = sub.add_parser("propose", help="Record an IP/hostname proposal in the paper-trail DB")
    p_prop.add_argument("target")
    p_prop.add_argument("type", choices=["naughty", "nice"])
    p_prop.add_argument("reason")
    p_prop.add_argument("--notes", default="Added via CLI")

    p_auth = sub.add_parser("authorize", help="Approve or reject a pending list entry")
    p_auth.add_argument("id", type=int)
    p_auth.add_argument("decision", choices=["approved", "rejected"])
    p_auth.add_argument("--reviewer", default="admin")

    p_aud = sub.add_parser("audit", help="Show security audit paper trail")
    p_aud.add_argument("--limit", type=int, default=30)

    p_log = sub.add_parser("parse-log", help="Parse an auth/web log file for suspicious IPs or knocks")
    p_log.add_argument("filepath")
    p_log.add_argument("--hostname", default="server")
    p_log.add_argument("--no-propose", action="store_true")

    p_cnt = sub.add_parser("inspect-counters", help="Analyze nftables counter telemetry")
    p_cnt.add_argument("--file", default=None)
    p_cnt.add_argument("--json", action="store_true")

    p_inst = sub.add_parser("audit-installer", help="Inspect and archive a curl|sh installer script")
    p_inst.add_argument("source")

    return parser


def main(argv: Optional[List[str]] = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return

    dispatch = {
        "generate": cmd_generate,
        "status": cmd_status,
        "nft-preview": cmd_nft_preview,
        "nft-atomic": cmd_nft_atomic,
        "nft-snippet": cmd_nft_snippet,
        "fail2ban-preview": cmd_fail2ban_preview,
        "syslog-ng": cmd_syslog_ng,
        "export-rickroll": cmd_export_rickroll,
        "apply-nft": cmd_apply_nft,
        "list": cmd_list,
        "propose": cmd_propose,
        "authorize": cmd_authorize,
        "audit": cmd_audit,
        "parse-log": cmd_parse_log,
        "inspect-counters": cmd_inspect_counters,
        "audit-installer": cmd_audit_installer,
    }
    dispatch[args.command](args)


if __name__ == "__main__":
    main()
