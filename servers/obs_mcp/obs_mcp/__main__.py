"""CLI entry point for vanilla obs_mcp (`python -m obs_mcp [serve|status]`)."""

from __future__ import annotations

import json
import sys


def main() -> None:
    args = sys.argv[1:]
    if not args or args[0] == "serve":
        from .server import main as serve_main

        serve_main(args[1:] if args and args[0] == "serve" else [])
        return

    if args[0].lower() == "status":
        from .client import OBSClient

        obs = OBSClient()
        try:
            try:
                obs.connect()
            except Exception:
                pass
            print(json.dumps(obs.get_status(), indent=2))
        finally:
            obs.disconnect()
        return

    print("Usage: python -m obs_mcp [serve|status] [args...]", file=sys.stderr)
    sys.exit(2)


if __name__ == "__main__":
    main()
