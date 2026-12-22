"""Localhost JSON-over-TCP IPC bridge between KeyShow MCP Server and KeyShow Overlay.

Allows the MCP server (and OBS scene hooks / stream triggers) to control a live running
KeyShow overlay in real time:
  - Switch theme, layout, scale, lock/click-through, or OBS Chroma Key background
  - Display live AI co-host banners / captions / stream event toasts on the overlay
  - Highlight specific keys ("coach mode") to show viewers or remind the streamer of hotkeys
  - Push current OBS scene / LIVE / REC badge onto the overlay header
"""

from __future__ import annotations

import json
import os
import queue
import socket
import threading
from typing import Any, Callable


DEFAULT_BRIDGE_HOST = "127.0.0.1"
DEFAULT_BRIDGE_PORT = int(os.environ.get("KEYSHOW_OVERLAY_PORT", "9881"))


class OverlayBridgeServer:
    """Lightweight localhost TCP JSON-lines server hosted inside the KeyShow Overlay."""

    def __init__(
        self,
        host: str = DEFAULT_BRIDGE_HOST,
        port: int = DEFAULT_BRIDGE_PORT,
        state_provider: Callable[[], dict[str, Any]] | None = None,
    ) -> None:
        self.host = host
        self.port = int(port)
        self._state_provider = state_provider
        self.command_queue: "queue.Queue[dict[str, Any]]" = queue.Queue()
        self._sock: socket.socket | None = None
        self._thread: threading.Thread | None = None
        self._stop_ev = threading.Event()
        self.bound_port: int = 0

    def start(self) -> int:
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((self.host, self.port))
        srv.listen(8)
        srv.settimeout(0.5)
        self._sock = srv
        self.bound_port = int(srv.getsockname()[1])
        self._stop_ev.clear()
        self._thread = threading.Thread(target=self._accept_loop, name="KeyShowOverlayBridge", daemon=True)
        self._thread.start()
        return self.bound_port

    def stop(self) -> None:
        self._stop_ev.set()
        if self._sock is not None:
            try:
                self._sock.close()
            except Exception:
                pass
            self._sock = None
        if self._thread is not None and self._thread.is_alive():
            self._thread.join(timeout=1.5)

    def _accept_loop(self) -> None:
        assert self._sock is not None
        while not self._stop_ev.is_set():
            try:
                conn, _addr = self._sock.accept()
            except socket.timeout:
                continue
            except OSError:
                return
            threading.Thread(target=self._handle_client, args=(conn,), daemon=True).start()

    def _handle_client(self, conn: socket.socket) -> None:
        with conn:
            conn.settimeout(3.0)
            data = bytearray()
            while True:
                try:
                    chunk = conn.recv(4096)
                except socket.timeout:
                    break
                if not chunk:
                    break
                data.extend(chunk)
                if b"\n" in data:
                    break
            line = bytes(data).split(b"\n", 1)[0].strip()
            if not line:
                return
            try:
                cmd = json.loads(line.decode("utf-8"))
                if cmd.get("cmd") == "status":
                    state = self._state_provider() if self._state_provider else {}
                    resp = {"ok": True, "overlay": state}
                else:
                    self.command_queue.put(cmd)
                    state = self._state_provider() if self._state_provider else {}
                    resp = {"ok": True, "queued": cmd.get("cmd"), "overlay": state}
            except Exception as exc:
                resp = {"ok": False, "error": str(exc)}
            try:
                conn.sendall((json.dumps(resp) + "\n").encode("utf-8"))
            except Exception:
                pass


class OverlayBridgeClient:
    """Client used by the MCP Server to talk to a running KeyShow Overlay."""

    def __init__(self, host: str = DEFAULT_BRIDGE_HOST, port: int = DEFAULT_BRIDGE_PORT, timeout: float = 2.0) -> None:
        self.host = host
        self.port = int(port)
        self.timeout = float(timeout)
        self._down_until: float = 0.0

    def send_fast(self, cmd: str, **params: Any) -> bool:
        """Low-latency fire-and-forget notification (skips quickly if overlay isn't running)."""
        import time

        now = time.monotonic()
        if now < self._down_until:
            return False
        payload = {"cmd": cmd, **params}
        try:
            with socket.create_connection((self.host, self.port), timeout=0.06) as sock:
                sock.settimeout(0.06)
                sock.sendall((json.dumps(payload) + "\n").encode("utf-8"))
            self._down_until = 0.0
            return True
        except OSError:
            self._down_until = now + 2.0
            return False

    def send(self, cmd: str, **params: Any) -> dict[str, Any]:
        payload = {"cmd": cmd, **params}
        try:
            with socket.create_connection((self.host, self.port), timeout=self.timeout) as sock:
                sock.settimeout(self.timeout)
                sock.sendall((json.dumps(payload) + "\n").encode("utf-8"))
                buf = bytearray()
                while b"\n" not in buf:
                    chunk = sock.recv(4096)
                    if not chunk:
                        break
                    buf.extend(chunk)
                self._down_until = 0.0
                if not buf:
                    return {"ok": True, "sent": cmd}
                return json.loads(bytes(buf).decode("utf-8"))
        except OSError as exc:
            return {
                "ok": False,
                "connected": False,
                "error": f"KeyShow overlay bridge not reachable at {self.host}:{self.port} ({exc}). Start it with `python -m keyshow_mcp overlay`.",
            }
