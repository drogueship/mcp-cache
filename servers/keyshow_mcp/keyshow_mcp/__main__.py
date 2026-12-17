"""CLI entry point for KeyShow MCP (`python -m keyshow_mcp ...`)."""

from __future__ import annotations

import json
import sys


def main() -> None:
    args = sys.argv[1:]
    if not args or args[0] == "serve":
        from .server import main as serve_main

        serve_main(args[1:] if args and args[0] == "serve" else [])
        return

    cmd = args[0].lower()
    if cmd == "overlay":
        from .overlay import main as overlay_main

        sys.argv = [sys.argv[0]] + args[1:]
        overlay_main()
        return

    if cmd == "status":
        from .service import KeyShowMCPService

        svc = KeyShowMCPService(start_input_hook=False)
        try:
            print(
                json.dumps(
                    {
                        "input_state": svc.tracker.get_live_state(),
                        "displays_and_webcams": svc.list_displays_and_webcams(),
                        "obs": svc.obs.get_status(),
                        "overlay": svc.overlay.send("status"),
                    },
                    indent=2,
                )
            )
        finally:
            svc.shutdown()
        return

    if cmd == "snap-screen":
        from .vision import VisionEngine

        cap = VisionEngine().capture_screen(save=True)
        print(json.dumps(cap.to_metadata(), indent=2))
        return

    if cmd == "snap-webcam":
        from .vision import VisionEngine

        cap = VisionEngine().capture_webcam(save=True)
        print(json.dumps(cap.to_metadata(), indent=2))
        return

    print(
        "Usage: python -m keyshow_mcp [serve|overlay|status|snap-screen|snap-webcam] [args...]",
        file=sys.stderr,
    )
    sys.exit(2)


if __name__ == "__main__":
    main()
