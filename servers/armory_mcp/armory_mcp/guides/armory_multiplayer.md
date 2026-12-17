---
title: Armory3D Multiplayer & Networking Guide
summary: Armory3D built-in armory.network package (Client, Host, WebSocket), cross-target HTML5/Krom WebSocket Haxe traits, and native HashLink non-blocking sockets.
---

# Armory3D Multiplayer & Networking Guide

Armory3D compiles to **HTML5/WebGL**, **Krom**, and **HashLink/C++ native** via Haxe + Kha. Because browsers (HTML5) only allow WebSockets/WebRTC rather than raw UDP sockets, **WebSockets** are the cleanest cross-target multiplayer transport across HTML5 and desktop builds.

> **Port Coexistence Note:** Never bind your game server to Armory MCP's bridge port **`9877`** (or `9876` / `9879`). Use a dedicated game port such as `7777` or `8088`.

---

## 1. Armory3D's Built-in `armory.network` Package

Armory3D ships an `armory.network` Haxe namespace in the SDK (`armsdk/armory/Sources/armory/network/`):
- **`armory.network.Client`** — client-side WebSocket connection manager with event hooks (`Client.onOpen`, `Client.onMessage`, `Client.onClose`, `Client.onError`) and connection/state maps (`connections`, `data`, `id`).
- **`armory.network.Connect`** — connection helpers for wiring client/host endpoints.
- **`armory.network.Host` / `armory.network.SecureHost`** — host-side WebSocket server abstractions for Haxe/native targets.
- **`armory.network.WebSocket`** — underlying persistent WebSocket wrapper.

### Inspecting Exact `armory.network` APIs in Your Installed SDK
Exact class signatures can vary slightly across Armory SDK releases. Before using `armory.network` in a trait, inspect the installed SDK via `armory_status()` (which reports `sdk_path`) or check `<sdk_path>/armory/Sources/armory/network/` directly.

---

## 2. Cross-Target WebSocket Client Trait (HTML5 / WebGL)

For HTML5/WebGL builds talking to a local WebSocket game server (e.g. a lightweight Python/Node/Haxe authoritative host), you can wrap `js.html.WebSocket` on `#if js` (or `armory.network.Client` when bundled in your SDK):

```haxe
package arm;

import haxe.Json;
import iron.Scene;
import iron.Trait;
import iron.system.Time;
#if js
import js.html.WebSocket;
#end

class NetClientTrait extends Trait {
    @prop public var serverUrl: String = "ws://127.0.0.1:8088";
    @prop public var localObjectName: String = "Player_Local";
    @prop public var remoteObjectName: String = "Player_Remote";
    @prop public var sendHz: Float = 20.0;

    #if js
    var ws: WebSocket = null;
    #end
    var connected: Bool = false;
    var accum: Float = 0.0;
    var seq: Int = 0;
    var latestRemote: Dynamic = null;

    public function new() {
        super();
        notifyOnInit(init);
        notifyOnUpdate(update);
        notifyOnRemove(cleanup);
    }

    function init() {
        #if js
        ws = new WebSocket(serverUrl);
        ws.onopen = function(_) {
            connected = true;
            trace("Connected to " + serverUrl);
        };
        ws.onmessage = function(ev) {
            try {
                latestRemote = Json.parse(Std.string(ev.data));
            } catch (_: Dynamic) {}
        };
        ws.onclose = function(_) {
            connected = false;
        };
        #end
    }

    function update() {
        var interval = 1.0 / Math.max(sendHz, 1.0);
        accum += Time.delta;

        // 1) Send local transform snapshot at fixed sendHz
        if (connected && accum >= interval) {
            accum = 0.0;
            seq++;
            var localObj = Scene.active.getChild(localObjectName);
            if (localObj != null) {
                var loc = localObj.transform.world.getLoc();
                var payload = Json.stringify({
                    seq: seq,
                    pos: [loc.x, loc.y, loc.z]
                });
                #if js
                if (ws != null && ws.readyState == WebSocket.OPEN) {
                    ws.send(payload);
                }
                #end
            }
        }

        // 2) Apply newest received snapshot on the render/update thread
        if (latestRemote != null && latestRemote.pos != null) {
            var remoteObj = Scene.active.getChild(remoteObjectName);
            if (remoteObj != null) {
                var p: Array<Float> = latestRemote.pos;
                remoteObj.transform.loc.set(p[0], p[1], p[2]);
                remoteObj.transform.buildMatrix();
            }
            latestRemote = null;
        }
    }

    function cleanup() {
        #if js
        if (ws != null) {
            ws.close();
            ws = null;
        }
        #end
    }
}
```

---

## 3. Native HashLink / C++ Non-Blocking Sockets (`#if sys`)

When targeting `windows-hl`, `linux-hl`, `macos-hl`, or C++ native builds (not HTML5), Haxe's `sys.net.UdpSocket` or `sys.net.Socket` can be used directly inside `notifyOnUpdate` with **non-blocking mode**:
- Always call `sock.setBlocking(false)` before reading inside `notifyOnUpdate` so the render/game loop never stalls.
- Catch `haxe.io.Error.Blocked` / `haxe.io.Eof` cleanly on empty reads and close the socket inside `notifyOnRemove`.

---

## 4. Authoritative Architecture & Testing Locally
- **Authoritative Server (recommended for competitive games like multiplayer Snake / arena combat):** Clients send input intents (`{"dir": "UP", "seq": 12}`); the server steps the authoritative game logic and broadcasts state snapshots (`snakes`, `food`, `scores`) to every connected client.
- **Browser multi-client test (HTML5 target):**
  1. Build with `armory_configure_exporter(target="html5", render_path="Mobile")` and `armory_publish()`.
  2. Serve `build/html5/` locally (e.g. `python -m http.server 8000` inside `build/html5`).
  3. Start your WebSocket relay/authoritative server on `127.0.0.1:8088` and open two browser tabs to `http://127.0.0.1:8000/` to test live multiplayer sync.
