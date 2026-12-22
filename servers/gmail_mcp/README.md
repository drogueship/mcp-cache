# `gmail_mcp`

IMAP/SMTP Gmail & Workspace bridge MCP server with `DRY_RUN=True` safety default and local SQLite audit trail.

## Environment Variables
- `GMAIL_DRY_RUN` (or `HINGED_DRY_RUN`, default `True`)
- `GMAIL_USER`, `GMAIL_APP_PASSWORD`
- `GMAIL_IMAP_HOST` (default `imap.gmail.com`)
- `GMAIL_SMTP_HOST` (default `smtp.gmail.com`)
- `GMAIL_SMTP_PORT` (default `587`)
- `GMAIL_AUDIT_DB` (optional SQLite path for audit trail)

## Install & Run
```bash
pip install -e .
gmail-mcp
```
