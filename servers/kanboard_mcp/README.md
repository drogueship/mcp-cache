# `kanboard_mcp` — Kanboard v1 JSON-RPC 2.0 MCP Server

FastMCP server wrapping Kanboard's `/jsonrpc.php` API documented at [docs.kanboard.org/v1/api](https://docs.kanboard.org/v1/api/) and summarized in [kanboard_ref.md](../references/kanboard_ref.md).

## Configuration

Set environment variables before running:

- `KANBOARD_URL` (default: `http://localhost/kanboard/jsonrpc.php`)
- `KANBOARD_USER` (default: `jsonrpc` for Application API, or your username for User API)
- `KANBOARD_TOKEN` (required: API token or personal access token)
- `KANBOARD_AUTH_HEADER` (optional: custom header name such as `X-API-Auth` when `API_AUTHENTICATION_HEADER` is enabled in Kanboard's `config.php`)

## Run

```powershell
python -m kanboard_mcp.server
```

Dependencies: `mcp>=1.26.0`, `httpx>=0.27.0`.
