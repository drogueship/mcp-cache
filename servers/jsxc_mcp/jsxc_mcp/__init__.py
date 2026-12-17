"""JSXC MCP — FastMCP server for JavaScript XMPP Client (BOSH, Pre-Bind, Calls/Jingle, Roster, MUC)."""

from jsxc_mcp.client import BOSHSession, JSXCClient, dispatch_jsxc_tool, get_jsxc_client

__all__ = ["BOSHSession", "JSXCClient", "dispatch_jsxc_tool", "get_jsxc_client"]
__version__ = "0.2.0"
