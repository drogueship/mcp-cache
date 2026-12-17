"""Standalone environment-based configuration for citadel_mcp."""

import os

CITADEL_HOST = os.getenv("CITADEL_HOST", "127.0.0.1")
CITADEL_PORT = int(os.getenv("CITADEL_PORT", "504"))
CITADEL_HTTP_PORT = int(os.getenv("CITADEL_HTTP_PORT", "80"))
CITADEL_DAV_BASE_URL = os.getenv("CITADEL_DAV_BASE_URL", "")
CITADEL_GROUPDAV_PATH = os.getenv("CITADEL_GROUPDAV_PATH", "/groupdav")
CITADEL_SOCKET = os.getenv("CITADEL_SOCKET", "/var/run/citadel/citadel.socket")
CITADEL_USER = os.getenv("CITADEL_USER", "")
CITADEL_PASS = os.getenv("CITADEL_PASS", "")
