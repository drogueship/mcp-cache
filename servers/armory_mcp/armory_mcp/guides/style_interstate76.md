---
title: Interstate '76 (1997) Executable Style Spec (Blender + Armory3D)
summary: Machine-actionable art, geometry, linear-RGB palette, bpy 3.6-5.2+, Armory3D render path, and self-audit spec for 1997 flat-shaded low-poly assets.
---

# Interstate '76 (1997) — LLM / MCP Executable Specification

Use this specification whenever generating, shading, lighting, validating, or exporting 3D assets for this project via Armory MCP (`execute_blender_code`, `validate_export`, `export_scene`, `armory_*`).

## 1. Hard Invariants (NEVER Violate)
1. **FLAT SHADING ONLY**: Every mesh face MUST have `poly.use_smooth = False`. NEVER call `shade_smooth()`, NEVER enable Auto Smooth / Weighted Normals, NEVER add `SUBSURF` or `BEVEL` smooth modifiers.
2. **NO MODERN PBR MICRO-DETAIL**: NEVER use normal maps, roughness maps, metallic sheen (except tiny accent trims), bump nodes, or subsurface scattering. Every material is flat matte diffuse: `Roughness = 1.0`, specular = `0.0`.
3. **VERSION-SAFE BSDF SPECULAR SOCKET**: Always call `get_target_info()` or check `bsdf.inputs`:
   - Blender 4.0–5.2+: `bsdf.inputs["Specular IOR Level"].default_value = 0.0`
   - Blender 3.6 LTS: `bsdf.inputs["Specular"].default_value = 0.0`
4. **LINEAR RGB CONVERSION**: Blender `Base Color` expects **Linear RGB**, NOT raw `hex / 255` sRGB. Always use the pre-computed Linear RGB tuples in Section 3 (or convert with `srgb_to_linear`).
5. **STANDARD COLOR MANAGEMENT**: Set `scene.view_settings.view_transform = "Standard"` and `look = "None"` (NEVER `AgX` or `Filmic`).
6. **PIXELATED BITMAPS ONLY**: Reserve image textures for gauges, road stripes, decals, and cargo panels. Max size `128x128` (`64x64` preferred). Always set `tex_node.interpolation = "Closest"`.
7. **UNIT SCALE & ORIGINS**: `1 Blender Unit = 1 meter`, `+Y` forward, `+Z` up. Always apply rotation & scale (`scale == (1.0, 1.0, 1.0)`) before export.

---

## 2. Triangle Budgets & World Dimensions

| Asset Class | Triangle Budget (Strict Max) | Target Dimensions (X × Y × Z) | Topology Rules |
| :--- | :--- | :--- | :--- |
| `hero_character` | `350 – 700 tris` | `0.65m × 0.35m × 1.80m` | Extruded geometric planes for nose/brow/hair/mustache/lapels; oversized blocky hands; broad shoulders. |
| `hero_vehicle` | `400 – 800 tris` | `1.95m × 4.65m × 1.32m` | Angular prism body; octagonal wheel wells; `10–12` segment cylinder wheels with flat hubcaps. |
| `cockpit_interior` | `150 – 350 tris` | Fits hero vehicle cabin | Angular 8–10 segment steering wheel, flat gauge plane (`128x128` Closest texture), visible hood ridge. |
| `terrain_mesa` | `50 – 250 tris` / tile | `20m – 120m` modular chunks | Flat desert floor + stepped faceted canyon/mesa walls (3–4 vertical strata tiers). |
| `prop` | `50 – 250 tris` | Real-world metric | Clean boxes/prisms; cargo containers & road signs use `64x64`–`128x128` Closest bitmaps. |
| `vfx_billboard` | `2 tris` (1 quad) | `0.5m – 4.0m` | Camera-facing quad with pixelated alpha-cutout or additive sprite sheet (`64x64`–`128x128`). |

---

## 3. Canonical Palette (Pre-Computed Linear RGB for `bpy`)

Pass the **Linear RGBA** tuple directly to `bsdf.inputs["Base Color"].default_value` (or vertex colors):

| Token | Hex (sRGB) | Linear RGBA (`bpy` Base Color) | Usage |
| :--- | :--- | :--- | :--- |
| `BURNT_ORANGE` | `#D95B26` | `(0.6939, 0.1046, 0.0194, 1.0)` | Hero muscle car body, sandstone strata, warm highlights |
| `MUSTARD_YELLOW` | `#D4A024` | `(0.6584, 0.3515, 0.0176, 1.0)` | 70s shirts, road stripes, hazard markings, sunlit mesas |
| `SLATE_BLUE` | `#3B5978` | `(0.0437, 0.0999, 0.1878, 1.0)` | Denim, shaded steel planes, cool shadow facets |
| `SADDLE_BROWN` | `#4A2E1B` | `(0.0685, 0.0273, 0.0110, 1.0)` | Leather cockpit, dark earth, hair/accents |
| `COBALT_SKY` | `#1A4B9C` | `(0.0103, 0.0704, 0.3325, 1.0)` | World sky zenith |
| `HORIZON_BLUE` | `#8AB8E6` | `(0.2542, 0.4793, 0.7913, 1.0)` | World sky horizon |
| `SHADOW_BLACK` | `#000000` | `(0.0000, 0.0000, 0.0000, 1.0)` | Cast shadows, silhouettes, tires, credit drop shadows |
| `STARK_WHITE` | `#FFFFFF` | `(1.0000, 1.0000, 1.0000, 1.0)` | Specular-free bright trim, kinetic credit text |

---

## 4. Blender `bpy` Scene, Material & Lighting Setup

### Material Helper (Works on Blender 3.6 LTS, 4.x & 5.2+)
```python
import bpy

def make_i76_material(name: str, linear_rgba: tuple):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = linear_rgba
    bsdf.inputs["Roughness"].default_value = 1.0
    for spec_sock in ("Specular IOR Level", "Specular"):
        if spec_sock in bsdf.inputs:
            bsdf.inputs[spec_sock].default_value = 0.0
            break
    if "Metallic" in bsdf.inputs:
        bsdf.inputs["Metallic"].default_value = 0.0
    return mat
```

### Lighting, Color Management & Sky Gradient
- **Color Management**: `scene.view_settings.view_transform = "Standard"`, `scene.view_settings.look = "None"`.
- **Key Sun Lamp**: 1 `SUN` light, elevation `35°` (range `30°–45°`), azimuth offset `~45°` from camera for crisp facet contrast, `energy = 4.0`, `angle = 0.005` (razor-sharp hard shadow edges).
- **World Sky Gradient**: `TexCoord (Generated)` → `SeparateXYZ (Z)` → `ColorRamp (Linear: 0.0 = HORIZON_BLUE, 0.65 = COBALT_SKY)` → `Background (Strength = 0.45)` → `World Output`.
- **Camera Framing**:
  - Cockpit (`Ref 04`): `lens = 28mm–32mm`, dashboard + wheel occupy bottom `1/3` of viewport.
  - Hero Portrait (`Ref 01–02`): `lens = 55mm–85mm`, strong 3/4 raking sun angle.
  - Chase (`Ref 03`): `lens = 35mm`, low horizon showing mesa silhouettes + sky gradient.

---

## 5. Armory3D Pipeline & Hierarchy Rules

- **Render Path**: Configure exporter with `render_path="Mobile"` (Forward renderer) for `html5` / `krom`. Disable **SSAO**, **Bloom**, **SSR**, and **Filmic Tonemapping** on the Armory render path so colors match Blender's `Standard` view transform.
- **Vehicle Physics Hierarchy** (for Armory3D Bullet/Oimo raycast vehicle or rigid-body chase):
  - `Vehicle_<Name>_Chassis` (root mesh, origin at center of mass, `rigid_body` `ACTIVE`, `CONVEX_HULL`)
  - `Vehicle_<Name>_Wheel_FL`, `_FR`, `_RL`, `_RR` (child meshes, each with origin centered on its axle, `10–12` cylinder segments)
  - `Vehicle_<Name>_CockpitCam` (child camera inside cabin)
- **Billboard VFX Trait**: Use a 2-tri quad with `Alpha Clip` / additive material and a Haxe `iron.Trait` that copies `Scene.active.camera.transform.rot` each frame (do NOT rely on legacy UPBGE Halo material flags).
- **Split-Screen & Kinetic Credits**: Implement 2-way/3-way hard-edged wipes and tilted (`-5°` to `-10°`) condensed bold italic text (`Impact` / `Helvetica Black Italic`) via Kha `g2` / Zui 2D overlay pass.
- **Asset Export**: Use Armory MCP `export_scene(..., preset="armory")` or `preset="web_glb"` (keeps flat normals, `Closest` texture sampling, and custom properties).

---

## 6. Machine-Verifiable Self-Audit Script

Run this via `execute_blender_code` before signing off any asset or calling `export_scene` / `armory_publish`:

```python
import bpy, json

BUDGETS = {"hero_character": 700, "hero_vehicle": 800, "prop": 250}
report = {"pass": True, "issues": [], "meshes": []}

if bpy.context.scene.view_settings.view_transform != "Standard":
    report["issues"].append(f"view_transform is '{bpy.context.scene.view_settings.view_transform}', expected 'Standard'")

for obj in bpy.context.scene.objects:
    if obj.type != "MESH" or obj.data is None:
        continue
    mesh = obj.data
    tris = sum(max(1, len(p.vertices) - 2) for p in mesh.polygons)
    smooth_faces = sum(1 for p in mesh.polygons if p.use_smooth)
    bad_scale = any(abs(s - 1.0) > 1e-3 for s in obj.scale)
    has_subsurf = any(m.type == "SUBSURF" for m in obj.modifiers)
    asset_class = obj.get("asset_class", "prop")
    limit = BUDGETS.get(asset_class, 800)

    entry = {"name": obj.name, "class": asset_class, "tris": tris, "limit": limit, "smooth_faces": smooth_faces}
    report["meshes"].append(entry)

    if tris > limit:
        report["issues"].append(f"{obj.name}: {tris} tris exceeds {asset_class} budget ({limit})")
    if smooth_faces > 0:
        report["issues"].append(f"{obj.name}: {smooth_faces} smooth faces found (must be 100% Shade Flat)")
    if bad_scale:
        report["issues"].append(f"{obj.name}: unapplied scale {tuple(round(s, 3) for s in obj.scale)}")
    if has_subsurf:
        report["issues"].append(f"{obj.name}: Subdivision Surface modifier forbidden")

for mat in bpy.data.materials:
    if not mat.use_nodes or not mat.node_tree:
        continue
    for node in mat.node_tree.nodes:
        if node.type == "BSDF_PRINCIPLED":
            if node.inputs["Roughness"].default_value < 0.99:
                report["issues"].append(f"Material '{mat.name}': Roughness must be 1.0")
            for sock in ("Specular IOR Level", "Specular"):
                if sock in node.inputs and node.inputs[sock].default_value > 0.01:
                    report["issues"].append(f"Material '{mat.name}': {sock} must be 0.0")
        elif node.type == "TEX_IMAGE":
            if node.interpolation != "Closest":
                report["issues"].append(f"Material '{mat.name}' texture '{node.name}': interpolation must be 'Closest'")
            if node.image and max(node.image.size) > 128:
                report["issues"].append(f"Image '{node.image.name}': size {tuple(node.image.size)} exceeds 128x128")

report["pass"] = len(report["issues"]) == 0
print(json.dumps(report, indent=2))
```
