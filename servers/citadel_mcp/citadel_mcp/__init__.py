"""Citadel MCP package — Stateful line-protocol client, GroupDAV (<tld>/groupdav/), and CalDAV/CardDAV (<tld>) bridge."""

from .client import CitadelClient
from .groupdav import CitadelDAV, CitadelGroupDAV

__all__ = ["CitadelClient", "CitadelDAV", "CitadelGroupDAV"]
