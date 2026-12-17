"""Standalone FastMCP server for GmailBridge (gmail_mcp)."""

import json
from mcp.server.fastmcp import Context, FastMCP

from gmail_mcp.bridge import GmailBridge

mcp = FastMCP("GmailMCP", instructions="Gmail IMAP/SMTP, drafts, labels, and Workspace tasks with DRY_RUN safety.")


@mcp.tool()
def gmail_search_inbox(ctx: Context, query: str = "ALL", max_results: int = 5) -> str:
    """Search inbox using Gmail-style tokens (from:, to:, subject:, unread)."""
    return json.dumps(GmailBridge().search_inbox(query=query, max_results=max_results), indent=2)


@mcp.tool()
def gmail_read_message(ctx: Context, message_id: str) -> str:
    """Read a full email body and attachment list by message ID."""
    return json.dumps(GmailBridge().read_message(message_id), indent=2)


@mcp.tool()
def gmail_send_email(ctx: Context, to_addr: str, subject: str, body: str) -> str:
    """Send an email (or log to DRY_RUN paper trail)."""
    return json.dumps(GmailBridge().send_email(to_addr=to_addr, subject=subject, body=body), indent=2)


@mcp.tool()
def gmail_draft_email(ctx: Context, to_addr: str, subject: str, body: str) -> str:
    """Create a draft in [Gmail]/Drafts (or DRY_RUN)."""
    return json.dumps(GmailBridge().draft_email(to_addr=to_addr, subject=subject, body=body), indent=2)


@mcp.tool()
def gmail_list_mailboxes(ctx: Context) -> str:
    """List Gmail IMAP folders/labels."""
    return json.dumps(GmailBridge().list_mailboxes(), indent=2)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
