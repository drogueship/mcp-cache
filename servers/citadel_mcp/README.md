# `citadel_mcp`

Stateful Citadel groupware protocol (`citserver`, port `504` / UNIX socket), CalDAV/CardDAV, and GroupDAV MCP server with offline dry-run simulation fallback.

## Environment Variables
- `CITADEL_HOST` (default `127.0.0.1`)
- `CITADEL_PORT` (default `504`)
- `CITADEL_HTTP_PORT` (default `80`)
- `CITADEL_DAV_BASE_URL` (e.g. `https://dav.example.com`)
- `CITADEL_GROUPDAV_PATH` (default `/groupdav`)
- `CITADEL_SOCKET` (default `/var/run/citadel/citadel.socket`)
- `CITADEL_USER`, `CITADEL_PASS`

## Install & Run
```bash
pip install -e .
citadel-mcp
```
