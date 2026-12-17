"""Standalone FastMCP server for Kiwix offline ZIM archives (kiwix_mcp)."""

import json
from typing import Optional
from mcp.server.fastmcp import Context, FastMCP

from kiwix_mcp.client import KiwixKnowledgeBase

mcp = FastMCP("KiwixMCP", instructions="Offline ZIM search, suggest, and article reading via kiwix-serve.")


@mcp.tool()
def kiwix_list_books(
    ctx: Context,
    query: Optional[str] = None,
    lang: Optional[str] = None,
    category: Optional[str] = None,
) -> str:
    """List loaded ZIM books via /catalog/v2/entries."""
    return json.dumps(KiwixKnowledgeBase().list_books(lang=lang, category=category, query=query), indent=2)


@mcp.tool()
def kiwix_search(ctx: Context, query: str, zim_book: Optional[str] = None, max_results: int = 5) -> str:
    """Search offline ZIM archives via /search."""
    return json.dumps(KiwixKnowledgeBase().search_offline(query=query, zim_book=zim_book, max_results=max_results), indent=2)


@mcp.tool()
def kiwix_suggest(ctx: Context, zim_book: str, term: str, count: int = 10) -> str:
    """Autocomplete article titles via /suggest."""
    return json.dumps(KiwixKnowledgeBase().suggest_titles(zim_book=zim_book, term=term, count=count), indent=2)


@mcp.tool()
def kiwix_read_article(ctx: Context, article_path: str) -> str:
    """Read extracted plain text of an offline article."""
    return json.dumps(KiwixKnowledgeBase().read_article(article_path), indent=2)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
