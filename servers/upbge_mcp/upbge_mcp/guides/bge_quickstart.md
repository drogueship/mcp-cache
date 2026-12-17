---
title: UPBGE MCP Quickstart & Game Workflow
summary: End-to-end LLM guide for UPBGE MCP (port 9879), Editor (bpy) vs Play (bge) modes, tool reference, and game creation workflow.
---

# UPBGE MCP Quickstart & Game Workflow

UPBGE MCP connects to a running UPBGE instance on **`127.0.0.1:9879`** (co-existing with community `blender-mcp` on `9876` and `armory_mcp` on `9877`). It bridges both **Editor mode (`bpy`)** and **Live 60 FPS Game Loop mode (`bge`)** over one command queue.

## 1. Read These Guides First
Call `get_guide(topic)` to load specialized offline references:
- `bge_api` — `KX_PythonComponent` authoring, `obj.game` physics, keyboard/mouse input, collisions, raycasts, `playAction` animations, HUD/audio, and offline logic testing.
- `bge_multiplayer` — UPBGE built-in Network Logic Nodes (`LAN Server`, `LAN Client`, `Serialize Data`, `Send Data`, `Rebuild Data`) plus non-blocking Python `socket` patterns.
- `style_interstate76` — Mandatory visual spec for this project (1997 flat-shaded low-poly geometry, Linear RGB palette, lighting, UPBGE EEVEE settings, and self-audit script).
- `bpy` — Version-proof Blender `bpy` scripting across UPBGE 0.36 (Blender 3.6 LTS), 0.4x, and 0.5x+.
- `rigging` — Building armatures from Python in Editor mode, bone-parented mechanical rigs, skinning/weights, keyframing Actions, and UPBGE `playAction` + physics pairing.
- `materials` & `scene` — Material node setup, framing, scale, and camera verification.

---

## 2. Execution Model: Editor (`bpy`) vs. Play (`bge`)

| Mode | When Active | Available Tools | What Happens |
| :--- | :--- | :--- | :--- |
| **Editor (`bpy`)** | Game engine stopped | `get_target_info`, `get_addon_status`, `get_scene_info`, `get_object_info`, `list_scene_items`, `get_world_state_snapshot`, `look`, `execute_blender_code`, `describe_node_type`, `bpy_api_lookup`, `create_breakable` | Commands drain on a `bpy.app.timers` callback. Use this to create meshes, materials, lighting, physics (`obj.game`), template collections, and attach `KX_PythonComponent` scripts. |
| **Play (`bge` 60 FPS)** | `UPBGEGameHook` attached + user presses **P** | `upbge_status`, `upbge_render_stats`, `upbge_scene_state`, `upbge_object_physics`, `upbge_set_property`, `upbge_raycast`, `execute_bge_code`, `upbge_action`, `shatter_object`, `upbge_save_state`, `upbge_load_state` | Commands drain inside `UPBGEGameHook.update()` at 60 FPS (Input → Bullet Physics → Logic → Render). |

> **Important:** Calling `bge`-only tools while UPBGE is in Editor mode returns an error asking you to attach `UPBGEGameHook` (View3D Sidebar `N` → **UPBGE MCP** → *Attach UPBGE Game Hook*) and press **P**.

---

## 3. Recommended LLM Game-Creation Workflow

1. **Detect runtime & version:**
   - Call `get_target_info()` first to check `runtime_mode` (`upbge_bpy` vs `upbge_bge`), `target_family` (`upbge_0_36`, `upbge_0_4x`, `upbge_0_5x`), and `api_profile` (`eevee_engine`, `principled_specular_socket`).
2. **Design & test core game rules offline first (recommended):**
   - Put pure game state (grid movement, scoring, collision rules, win/loss conditions) in a standalone Python class with zero `bge` imports so it can be unit-tested deterministically before launching Play mode. See `get_guide("bge_api")` Section 9.
3. **Build the scene in Editor mode (`bpy`):**
   - Follow `get_guide("style_interstate76")` for flat-shaded low-poly meshes, palette, lighting, and `Standard` color management.
   - Configure `obj.game` physics properties (`STATIC`, `DYNAMIC`, `RIGID_BODY`, `SENSOR`, `NO_COLLISION`) and place spawnable prefabs in an inactive/hidden template collection.
   - Visually inspect proportions and lighting with `look(mode="angles")` and `look(mode="camera", shading="material")`.
   - Run the Interstate '76 self-audit script via `execute_blender_code`.
4. **Attach game logic (`KX_PythonComponent` or Logic Bricks):**
   - Write component modules into `bpy.data.texts` and register them with `bpy.ops.logic.python_component_register(component_name="my_script.MyComponent")`.
   - **Safe Mode note:** If `UPBGE_MCP_SAFE_MODE=1` is active, `bpy.data.texts` and `socket` are blocked inside `execute_blender_code` / `execute_bge_code` as a prompt-injection guard. Authoring internal scripts or custom sockets via MCP requires running without `UPBGE_MCP_SAFE_MODE=1` (the default for local dev).
5. **Attach hook & test live at 60 FPS (`bge`):**
   - Ensure `UPBGEMCP_GameHook` is attached and press **P** in UPBGE.
   - Verify runtime state with `upbge_status()`, `upbge_scene_state()`, `upbge_object_physics(name)`, and `upbge_render_stats()`.
   - Trigger live tests with `upbge_set_property`, `upbge_raycast`, `upbge_action` (`spawn_actor`, `apply_impulse`, `set_camera`, `shatter_object`), or single-frame `execute_bge_code`.

---

## 4. Golden Rules for `execute_bge_code`
- **Never block the game loop:** No `while True:`, no `time.sleep()`, no blocking `socket.recv()`. Every `execute_bge_code` call executes synchronously inside a single 1/60 s frame tick.
- **Scope in `execute_bge_code`:** `bge`, `scene` (`bge.logic.getCurrentScene()`), and `component` (`UPBGEGameHook`) are pre-populated in the namespace.
- **Avoid heavy `bpy` mutations during Play mode:** Build geometry, materials, and physics bounds in Editor mode (`bpy`), then manipulate `KX_GameObject` instances (`worldPosition`, `addObject`, `endObject`, `playAction`, properties) during Play mode (`bge`).
- **Persist state safely:** Store cross-scene or test state in `bge.logic.globalDict` and persist with `upbge_save_state()` / `upbge_load_state()`.
