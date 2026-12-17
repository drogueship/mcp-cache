# `upbge_mcp`

Standalone zero-API UPBGE (`bpy` + 60 FPS `bge` live game loop) MCP bridge on port `9879`.

## Install
```bash
pip install -e .
```

## Run
```bash
# stdio (default — for MCP clients & mcp-proxy)
upbge-mcp
# or: python -m upbge_mcp.server

# Streamable HTTP
python -m upbge_mcp.server --transport streamable-http --port 8091
```

## UPBGE Extension / Add-on
Install `upbge_mcp/dist/upbge_mcp_legacy-1.3.0.zip` (UPBGE 0.36) or `upbge_mcp/dist/upbge_mcp-1.3.0.zip` (UPBGE 0.4x+). See `upbge_mcp/extension/README.md` for details.
