# `jsxc_mcp` — JSXC (JavaScript XMPP Client) MCP Server

FastMCP server implementing BOSH (XEP-0124 / XEP-0206) session management, pre-binding (`sid`/`rid`), XMPP roster & messaging, Multi-User Chat (MUC, XEP-0045), In-Band Registration (XEP-0077), and JSXC client config generation based on the [JSXC documentation](https://jsxc.org/) ([GitHub](https://github.com/jsxc/jsxc)).

## Configuration

Set environment variables before running (or pass parameters directly to tools):

- `JSXC_BOSH_URL` (default: `http://localhost:5280/http-bind`)
- `JSXC_JID` (optional: default bare or full JID, e.g. `user@example.com`)
- `JSXC_PASSWORD` (optional: password for pre-binding / connecting)
- `JSXC_TIMEOUT` (optional: HTTP request timeout in seconds, default `15.0`)

## Run

```powershell
python -m jsxc_mcp.server
```

Dependencies: `mcp>=1.26.0`, `httpx>=0.27.0` (falls back to `urllib.request` if `httpx` is unavailable).
