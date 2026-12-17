---
title: Armory3D MCP Quickstart & Game Workflow
summary: End-to-end LLM guide for Armory MCP (port 9877), SDK setup, HTML5/Krom/Desktop exporters, Haxe traits, breakables, and game-creation workflow.
---

# Armory3D MCP Quickstart & Game Workflow

Armory MCP connects to standard **Blender** (3.6 LTS, 4.x, 5.x) on **`127.0.0.1:9877`** (co-existing with community `blender-mcp` on `9876` and `upbge_mcp` on `9879`). Armory3D runs inside Blender as an add-on and compiles scenes, materials, Logic Nodes, and **Haxe (`iron.Trait`)** scripts via **Kha** into HTML5/WebGL, Krom, and native desktop/mobile binaries.

## 1. Read These Guides First
Call `get_guide(topic)` to load bundled offline references:
- `armory_api` — Haxe `iron.Trait` lifecycle, `@prop` fields, keyboard/mouse/gamepad input, `Scene.active` spawning, Bullet/Oimo physics & raycasting, `animation.play`, 2D HUD (`notifyOnRender2D`), audio, and offline Haxe logic testing.
- `armory_multiplayer` — Armory3D's `armory.network` package (`Client`, `Host`, `WebSocket`), Haxe WebSocket multiplayer traits for HTML5/Krom, and native HashLink non-blocking sockets.
- `style_interstate76` — Mandatory visual spec for this project (1997 flat-shaded low-poly geometry, Linear RGBA palette, `Mobile`/Forward render path with no Bloom/SSAO/Filmic, and self-audit script).
- `bpy`, `materials`, `scene`, `animation`, `rigging`, `retopology`, `level-design`, `exporting` — Blender authoring and multi-format export craft guides.

---

## 2. Prerequisites & Project Layout
- Install the Armory3D SDK (`armsdk`) matching your Blender LTS release and enable `armsdk/armory.py` in **Edit → Preferences → Add-ons**.
- Set the **SDK Path** in Armory Add-on Preferences (or export `ARMORY_SDK_PATH`).
- **Always save your `.blend` file into a dedicated folder** before running `armory_create_trait`, `armory_play`, `armory_build`, or `armory_publish`. Armory writes `Sources/<package>/*.hx` and `build/<target>/` relative to the `.blend` directory.

---

## 3. Recommended LLM Game-Creation Workflow

1. **Inspect runtime & Armory readiness:**
   - Call `get_target_info()` for Blender version / `api_profile`, and `armory_status()` to confirm the Armory add-on, SDK path, saved `.blend`, exporters, and attached traits.
2. **Design & unit-test core game logic offline (recommended):**
   - Keep pure game state (grid rules like Snake, scoring, win/loss transitions) in a pure Haxe class with zero `iron.*` imports so you can test it directly with `haxe --interp` before compiling the full Kha project. See `get_guide("armory_api")` Section 9.
3. **Build the scene in Blender (`bpy`):**
   - Follow `get_guide("style_interstate76")` for flat-shaded low-poly meshes, palette, lighting, and `Standard` color management.
   - Configure standard Blender **Rigid Body** physics (`obj.rigid_body`) — Armory reads mass, friction, restitution, and collision shapes (`BOX`, `CONVEX_HULL`, `MESH`, etc.) directly.
   - Use `create_breakable(..., armory_trait=True)` for destructible props (generates intact mesh + watertight shards + `Sources/arm/<Name>Shatter.hx`).
   - Verify visuals with `look(mode="angles")` and `look(mode="camera", shading="material")`, then run the Interstate '76 self-audit script and `validate_export(format="glb", preset="armory")`.
4. **Configure exporters & attach Haxe traits:**
   - `armory_configure_exporter(target="html5", render_path="Mobile")` → static WebGL / itch.io bundle in `build/html5`.
   - `armory_configure_exporter(target="krom", render_path="Desktop")` → instant local preview window.
   - `windows-hl` / `linux-hl` / `macos-hl` / `android-hl` → HashLink native builds.
   - `armory_create_trait(trait_name="MyTrait", template="basic", target_object="Player")` scaffolds `Sources/arm/MyTrait.hx` and registers it in `obj.arm_traitlist` (templates: `basic`, `rotator`, `orbit_camera`, `first_person`, `breakable_shatter`, `trigger_zone`).
   - For custom gameplay logic, scaffold the trait with `armory_create_trait(..., template="basic")` so it is registered in `arm_traitlist`, then edit `Sources/<package>/<TraitName>.hx` with full Haxe/Iron code (see `get_guide("armory_api")`).
5. **Build, playtest & publish:**
   - `armory_play` — quick preview in Krom.
   - `armory_build` — compile Kha/Haxe without launching playback (fast way to catch Haxe compiler errors).
   - `armory_publish` — build the final distributable bundle (e.g. `build/html5`).
   - `armory_clean` — wipe cached build artifacts if trait lists or assets get out of sync.

---

## 4. Common Pitfalls
- **Unsaved `.blend`**: Armory refuses to compile if `bpy.data.filepath` is empty. Save into a dedicated project folder first.
- **Unapplied / Negative Scale**: Bullet/Oimo physics behaves erratically with non-unit or negative scale. Run `validate_export` and apply rotation/scale (`scale == (1, 1, 1)`).
- **Forgetting `transform.buildMatrix()` or `rb.syncTransform()`**: After mutating `object.transform.loc` or `rot` in Haxe, call `object.transform.buildMatrix()` (and `rb.syncTransform()` if the object has a `RigidBody`).
- **Missing `#if arm_physics` guards**: Armory strips physics classes when a scene has no rigid bodies; guard `armory.trait.physics.*` imports with `#if arm_physics ... #end` so builds don't fail on physics-free scenes.
- **External Textures**: Run `bpy.ops.file.pack_all()` or keep textures inside `<project_dir>/textures/` so Kha bundles them cleanly.
