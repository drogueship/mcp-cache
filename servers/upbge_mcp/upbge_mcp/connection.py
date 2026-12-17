"""
Persistent TCP JSON Connection for UPBGE MCP (Native bpy + 60 FPS bge, Port 9879).

Defaults to 127.0.0.1:9879 so UPBGE MCP runs side-by-side alongside
community blender-mcp (9876) and armory_mcp (9877) without port conflicts.
"""

from dataclasses import dataclass, field
import json
import logging
import os
import socket
import threading
from typing import Any, Dict, List, Optional

logger = logging.getLogger("UPBGEMCP")

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 9879
CONNECT_TIMEOUT = float(os.environ.get("UPBGE_MCP_CONNECT_TIMEOUT", "5.0"))
RESPONSE_TIMEOUT = float(os.environ.get("UPBGE_MCP_TIMEOUT", "18.0"))


@dataclass
class UPBGEConnection:
    """Thread-safe persistent TCP JSON connection to the UPBGE MCP add-on / KX_PythonComponent."""

    host: str = DEFAULT_HOST
    port: int = DEFAULT_PORT
    sock: Optional[socket.socket] = None
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def connect(self) -> bool:
        if self.sock is not None:
            return True
        sock = None
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(CONNECT_TIMEOUT)
            sock.connect((self.host, self.port))
            sock.settimeout(RESPONSE_TIMEOUT)
            self.sock = sock
            logger.info("Connected to UPBGE MCP at %s:%s", self.host, self.port)
            return True
        except Exception as exc:
            logger.debug("Could not connect to UPBGE MCP at %s:%s: %s", self.host, self.port, exc)
            if sock is not None:
                try:
                    sock.close()
                except Exception:
                    pass
            self.disconnect()
            return False

    def disconnect(self) -> None:
        if self.sock is not None:
            try:
                self.sock.close()
            except Exception:
                pass
            finally:
                self.sock = None

    def receive_full_response(self, sock: socket.socket, buffer_size: int = 8192) -> bytes:
        chunks: List[bytes] = []
        sock.settimeout(RESPONSE_TIMEOUT)
        while True:
            try:
                chunk = sock.recv(buffer_size)
                if not chunk:
                    if not chunks:
                        raise ConnectionError("Connection closed before receiving any data")
                    break
                chunks.append(chunk)
                data = b"".join(chunks)
                try:
                    json.loads(data.decode("utf-8"))
                    return data
                except (json.JSONDecodeError, UnicodeDecodeError):
                    continue
            except socket.timeout:
                if not chunks:
                    raise
                break
        data = b"".join(chunks)
        json.loads(data.decode("utf-8"))
        return data

    def send_command(self, command_type: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        with self._lock:
            return self._send_command_locked(command_type, params)

    def _send_command_locked(self, command_type: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if self.sock is None and not self.connect():
            raise ConnectionError(
                f"Not connected to UPBGE MCP at {self.host}:{self.port}. "
                "Start the UPBGE MCP add-on (View3D > N-panel > UPBGE MCP) or UPBGEGameHook on port 9879."
            )
        assert self.sock is not None
        payload = {"type": command_type, "params": params or {}}
        try:
            self.sock.sendall(json.dumps(payload).encode("utf-8"))
            raw = self.receive_full_response(self.sock)
            response = json.loads(raw.decode("utf-8"))
            if response.get("status") == "error":
                raise RuntimeError(response.get("message", "Unknown UPBGE MCP error"))
            return response.get("result", {})
        except Exception:
            self.disconnect()
            raise


_connections: Dict[tuple, UPBGEConnection] = {}
_connections_lock = threading.Lock()


def get_upbge_connection(
    host: Optional[str] = None,
    port: Optional[int] = None,
) -> UPBGEConnection:
    """Return a live pooled UPBGEConnection (verified via ping)."""
    h = host or os.getenv("UPBGE_MCP_HOST", DEFAULT_HOST)
    p = int(port if port is not None else os.getenv("UPBGE_MCP_PORT", str(DEFAULT_PORT)))
    key = (h, p)

    with _connections_lock:
        conn = _connections.get(key)
        if conn is not None:
            try:
                conn.send_command("ping")
                return conn
            except Exception:
                conn.disconnect()
                _connections.pop(key, None)

        conn = UPBGEConnection(host=h, port=p)
        if not conn.connect():
            raise ConnectionError(
                f"Could not connect to UPBGE MCP on {h}:{p}. "
                "Install & enable upbge_mcp/dist/upbge_mcp_legacy-1.3.0.zip (UPBGE 0.36) or upbge_mcp-1.3.0.zip (UPBGE 0.4x+) on port 9879."
            )
        _connections[key] = conn
        return conn
