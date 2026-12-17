# `santa_security` — Admin Firewall Config Generator & Security MCP

> **Default Mode: Admin Config File Generator (`--no-root` ON by default).**
> Out of the box, `santa_security` generates portable configuration files for human system administrators to review, version-control, and deploy — **without requiring root privileges and without touching live firewall rules**.

## What It Generates

Running `santa-security generate -o ./santa_configs` (or calling the `santa_generate_config_bundle` MCP tool) produces:

- `etc/nftables.nft` — Zero-trust `inet filter` + `ip fail2ban` ruleset with TCP packet sanitization, Cloudflare origin toggle, IPv6 toggle, and Naughty/Nice named sets
- `scripts/nft-atomic-reload.sh` — Atomic syntax check (`nft -c -f`) and reload (`nft -f`) script
- `etc/fail2ban/jail.d/santa.local` — Modular Gentoo-style Fail2ban jail drop-in
- `etc/fail2ban/filter.d/santas-nice.conf` — Pass2ban HTTP secret-knock filter
- `etc/syslog-ng/conf.d/santa-nftables.conf` — `syslog-ng` log routing snippet
- `etc/apache2/rickroll-list.txt` — Non-root Layer 7 Apache `RewriteMap` blocklist
- `DEPLOY_CHECKLIST.md` — Step-by-step verification and deployment checklist

Also included:
- **Naughty / Nice paper-trail database** (SQLite out of the box, optional MySQL via `SANTA_USE_MYSQL=True`)
- **Netfilter counter telemetry analyzer** (`santa_inspect_counters`)
- **Log monitor & extractor** (`santa_parse_log`)
- **Shell installer static risk auditor** (`installer_audit`)

## Preserved `--no-root` Flag & Opt-In Live Execution

Live execution (`nft -c -f`, `nft -f`, `fail2ban-client`) is preserved as an explicit opt-in capability on Linux hosts, guarded by the `--no-root` flag:

| Flag / Env Var | Default | Meaning |
| --- | --- | --- |
| `--no-root` / `SANTA_NO_ROOT` | `True` | Hard guard preventing any privileged root command execution |
| `SANTA_DRY_RUN` | `True` | Document/preview only; never mutate live firewall state |
| `--apply` / `SANTA_ALLOW_EXECUTION` | `False` | Explicit opt-in to run live `nft` / `fail2ban-client` commands |

To run live validation or application on a Linux server, you must explicitly disable `--no-root` **and** pass `--apply`:

```bash
# Default (non-root config generator):
santa-security generate -o ./my-server-configs

# Preview live apply commands safely (still blocked by --no-root):
santa-security --no-root apply-nft --config-path /etc/nftables.nft

# Explicit opt-in live syntax check / apply on Linux:
sudo santa-security --allow-root --apply apply-nft --config-path /etc/nftables.nft --validate-only
sudo santa-security --allow-root --apply apply-nft --config-path /etc/nftables.nft
```

On Windows hosts, `santa_security` always enforces config-file-generator mode and never modifies Windows Firewall.

## Install & Run as MCP Server

```bash
pip install -e .

# stdio (for MCP clients & mcp-proxy)
santa-security-mcp

# Streamable HTTP
santa-security-mcp --transport streamable-http --port 8093
```
