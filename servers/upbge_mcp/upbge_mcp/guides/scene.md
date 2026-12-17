---
title: Scene design (UPBGE)
summary: Building a playable UPBGE scene - scale, grounding, composition, procedural & local .blend assets, lighting, and camera framing.
---

# Scene design (UPBGE)

> **Project Art Style:** Follow `get_guide("style_interstate76")` for geometry budgets, flat shading, color palette, and lighting rules.

## Workflow

1. `get_scene_info` — know what's there and the scene's scale before adding anything.
2. Block out with primitives at real-world size: the layout, the big shapes, the camera.
   `look(mode="camera")` or `look(mode="angles")` to check proportions early.
3. Replace blockout pieces with final low-poly geometry, breakables (`create_breakable`), or local reference `.blend` assets, biggest and most visible first.
4. Light, set materials, configure `obj.game` physics & `KX_PythonComponent`s, then dress with small props.
5. Judge the image, not your intentions: is anything
   floating, clipping, the wrong size, or hidden from camera?

## Getting assets

`upbge_mcp` runs completely offline with zero external cloud APIs:
- **Procedural `bmesh` / `bpy` scripting:** Build flat-shaded vehicles, props, arenas, grids, mesas, modular level geometry, and custom armatures/rigs (`get_guide("rigging")`) directly via `execute_blender_code`.
- **Breakable rigid-body props:** Use `create_breakable(object_type=...)` for destructible crates, glass panes, pots, and pillars wired for `shatter_object`.
- **Local reference `.blend` files (optional):** Append or link pre-made meshes, armatures, and animation Actions from local `.blend` files in `execute_blender_code` (`bpy.data.libraries.load(...)`), keeping unit scale (`1.0, 1.0, 1.0`).
- **Share mesh data:** Build once and duplicate with `obj.copy()` for repeated props, pickups, or grid tiles.

Match the style. Keep polygon density and flat shading consistent across every object in the frame.

## After appending or creating assets

Check `get_object_info(name)` or `get_world_state_snapshot()` so every asset sits cleanly in world space:

- Scale to real size from the bounding box, not by eye.
- Put it on the ground: `obj.location.z -= min_z` (with the bounding box min z).
- Rotate it to face the right way; generators usually face -Y or +Y. Check with
  `look(mode="angles", target=[name])`.
- Check it doesn't intersect its neighbours.

## Composition

- Decide the camera early and compose for it; set `scene.camera`, focal length 35–50 mm for
  natural views, 85 mm+ for product shots, 24 mm or wider for interiors.
- Foreground, midground, background. Leave negative space. Rule of thirds for the subject.
- Vary scale and rotation of repeated props slightly; perfect grids read as fake.
- Ground contact sells realism: props sit on surfaces, small things cluster against larger ones.

## Lighting

- For Interstate '76 flat-shaded scenes, follow `get_guide("style_interstate76")` (single raking `SUN` at 30°–45° elevation + cobalt-to-horizon World gradient).
- For general scenes, start with a subtle World sky/environment and a key light (sun or area) for shape and shadows.
- Three-point for products: key, fill at lower power, rim behind.
- Interiors: area lights in windows (portals in Cycles) plus practicals (lamps with emission).
- Check with `look(mode="camera", shading="rendered")`. Blown-out white or pure black areas mean
  exposure or light power is off; fix light power before touching exposure.

## Render settings

Read the current engine rather than setting one blindly (see `get_guide("bpy")`). For quick
previews keep samples low; raise them only for the final render.
