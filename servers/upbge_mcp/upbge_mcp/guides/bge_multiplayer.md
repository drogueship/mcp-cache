---
title: UPBGE Multiplayer & Networking Guide
summary: Built-in UPBGE Network Logic Nodes (LAN Server, LAN Client, Serialize/Send/Rebuild Data) plus non-blocking Python socket patterns for 60 FPS bge games.
---

# UPBGE Multiplayer & Networking Guide

UPBGE supports multiplayer networking through **two layers**:
1. **UPBGE's built-in Network Logic Nodes** (`uplogic` / Logic Node Tree → *Network* category) for visual/node-driven LAN client-server games.
2. **Non-blocking Python sockets** (`socket` + `json`/`struct`) inside `KX_PythonComponent.update()` when authoring scripted multiplayer directly in Python.

> **Port Coexistence Note:** Never bind your game server to UPBGE MCP's bridge port **`9879`** (or `9876` / `9877`). Pick a dedicated game port such as `7777` or `12000`.

---

## 1. UPBGE Built-in Network Logic Nodes (`Logic Nodes → Network`)

UPBGE ships visual **Network Logic Nodes** (backed by its built-in `uplogic` framework) for local-network multiplayer without hand-writing socket boilerplate:

| Node | Role | Key Inputs / Outputs |
| :--- | :--- | :--- |
| **LAN Server** | Hosts a local server inside a UPBGE instance | *On Startup* toggle, trigger condition, IP address, Port, stop/disconnect; outputs `Running`, `Server`, `Received`, `Message` |
| **LAN Client** | Connects a UPBGE instance to a `LAN Server` | Server IP, Port, trigger/disconnect; outputs connection status, `Client`, received payload/messages |
| **Serialize Data** | Packs game variables/transforms into a transmittable payload | Values/objects → serialized data buffer |
| **Send Data** | Transmits serialized payloads over an active Server or Client handle | Condition, Server/Client handle, serialized payload |
| **Rebuild Data** | Deserializes incoming network payloads back into usable game values | Received payload → reconstructed values |

### Introspecting Live Network Logic Nodes via `upbge_mcp`
Exact Logic Node `bl_idname` strings and `uplogic` Python wrapper paths can differ between UPBGE 0.36, 0.4x, and 0.5x. Before scripting a Logic Node tree via `execute_blender_code`, introspect the connected UPBGE instance live:

```python
import bpy

# 1) Check registered Logic Node classes containing 'Net', 'LAN', or 'Server'
net_nodes = [
    cls.__name__
    for cls in bpy.types.Node.__subclasses__()
    if any(k in cls.__name__.lower() for k in ("net", "lan", "server", "client", "serial"))
]
print("Registered network nodes:", sorted(net_nodes))

# 2) Check bundled uplogic networking module if present
try:
    import uplogic
    print("uplogic path:", getattr(uplogic, "__file__", None))
    print("uplogic attrs:", [a for a in dir(uplogic) if not a.startswith("_")])
except ImportError as exc:
    print("uplogic not importable in current context:", exc)
```

---

## 2. Non-Blocking Python Multiplayer (`KX_PythonComponent`)

When an LLM writes scripted multiplayer directly in Python (or wants full control over tick rate, interpolation, and authoritative validation), use **non-blocking UDP** inside `KX_PythonComponent.update()`.

### Golden Rules
1. **Always call `sock.setblocking(False)`** — a blocking `recvfrom()` or `accept()` freezes the 60 FPS UPBGE engine.
2. **Drain the socket in a bounded loop per frame** (`except BlockingIOError: break`), keeping the newest snapshot per peer.
3. **Close sockets in `dispose(self)`** so restarting Play mode (**Esc** → **P**) never hits `OSError: Address already in use`.
4. **Safe Mode caveat:** `UPBGE_MCP_SAFE_MODE=1` blocks `import socket` in `execute_blender_code` / `execute_bge_code`. Author networked `.py` files on disk / in `.blend` or run local development with safe mode disabled.

### Minimal Non-Blocking UDP Host/Client Sync Component
```python
from collections import OrderedDict
import json
import socket
import bge


class UDPNetSync(bge.types.KX_PythonComponent):
    """Non-blocking UDP transform sync for 2+ UPBGE instances at 60 FPS."""

    args = OrderedDict([
        ("Is Host", True),
        ("Local Port", 7777),
        ("Peer Host", "127.0.0.1"),
        ("Peer Port", 7778),
        ("Local Object", "Player_Local"),
        ("Remote Object", "Player_Remote"),
        ("Send Hz", 20.0),
    ])

    def start(self, args):
        self.is_host = bool(args.get("Is Host", True))
        self.local_port = int(args.get("Local Port", 7777))
        self.peer_addr = (str(args.get("Peer Host", "127.0.0.1")), int(args.get("Peer Port", 7778)))
        self.local_name = str(args.get("Local Object", "Player_Local"))
        self.remote_name = str(args.get("Remote Object", "Player_Remote"))
        self.send_interval = 1.0 / max(float(args.get("Send Hz", 20.0)), 1.0)
        self.accum = 0.0
        self.seq = 0
        self.last_remote_seq = -1

        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("0.0.0.0", self.local_port))
        self.sock.setblocking(False)

    def update(self):
        scene = bge.logic.getCurrentScene()
        local_obj = scene.objects.get(self.local_name)
        remote_obj = scene.objects.get(self.remote_name)

        # 1) Send local state at fixed network rate (e.g. 20 Hz)
        dt = 1.0 / max(bge.logic.getLogicTicRate(), 1.0)
        self.accum += dt
        if local_obj and self.accum >= self.send_interval:
            self.accum = 0.0
            self.seq += 1
            eul = local_obj.worldOrientation.to_euler()
            pkt = json.dumps({
                "seq": self.seq,
                "pos": [round(v, 3) for v in local_obj.worldPosition],
                "rot_z": round(float(eul.z), 4),
            }).encode("utf-8")
            try:
                self.sock.sendto(pkt, self.peer_addr)
            except OSError:
                pass

        # 2) Drain incoming packets without blocking
        latest = None
        for _ in range(32):
            try:
                raw, addr = self.sock.recvfrom(4096)
            except BlockingIOError:
                break
            except OSError:
                break
            try:
                msg = json.loads(raw.decode("utf-8"))
                if int(msg.get("seq", -1)) > self.last_remote_seq:
                    self.last_remote_seq = int(msg["seq"])
                    latest = msg
                    if self.is_host:
                        self.peer_addr = addr  # Learn client's ephemeral/bound port
            except (ValueError, KeyError):
                continue

        # 3) Apply newest snapshot (or interpolate toward target)
        if latest and remote_obj:
            remote_obj.worldPosition = latest["pos"]
            eul = remote_obj.worldOrientation.to_euler()
            eul.z = float(latest["rot_z"])
            remote_obj.worldOrientation = eul.to_matrix()

    def dispose(self):
        if getattr(self, "sock", None) is not None:
            try:
                self.sock.close()
            except OSError:
                pass
            self.sock = None
```

---

## 3. Authoritative vs. Peer Sync & Testing Locally
- **Authoritative Host (recommended for competitive games like multiplayer Snake / arena combat):** Clients send only **inputs** (`{"dir": "UP", "seq": 12}`) to the Host; the Host advances the authoritative game state and broadcasts snapshots (`snakes`, `food`, `scores`) back to all clients.
- **Offline protocol testing:** Put packet encode/decode and authoritative state stepping into a pure-Python module and verify Host ↔ Client message flow with loopback `unittest` sockets before testing two UPBGE instances.
- **Two-instance local test:** Launch two UPBGE instances of the `.blend` on `127.0.0.1` — Host binds `7777`, Client binds `7778` targeting `127.0.0.1:7777` (keep only one instance attached to MCP port `9879`, or assign the second instance a different MCP port).
