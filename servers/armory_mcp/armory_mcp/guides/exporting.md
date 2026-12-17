---
title: Multi-Format 3D Exporting & Batch Pipeline Guide
summary: Format selection (GLB/glTF, FBX, OBJ, STL, USD/USDZ, ABC, PLY, packed .blend), engine presets, pre-export validation, and batch asset manifests.
---

# Multi-Format 3D Exporting & Batch Pipeline Guide (Armory MCP)

Armory MCP adapts export operators automatically across **Blender 3.6 LTS**, **Blender 4.x**, and **Blender 5.2+**:
- `stl`: `bpy.ops.wm.stl_export` (4.2+/5.x) vs `bpy.ops.export_mesh.stl` (3.6)
- `obj`: `bpy.ops.wm.obj_export` (3.2+/5.x) vs `bpy.ops.export_scene.obj` (<3.2)
- `ply`: `bpy.ops.wm.ply_export` (4.0+/5.x) vs `bpy.ops.export_mesh.ply` (3.6)
- All kwargs are filtered against live `op.get_rna_type().properties.keys()` so version-specific options never crash.

## 1. Choosing a Format & Preset
| Goal | Recommended Preset | Format | Notes |
| :--- | :--- | :--- | :--- |
| **Armory3D / Web / Godot** | `armory`, `web_glb`, `godot` | `glb` | Single binary file with PBR materials, animations, skins, morphs, custom properties (`export_extras=True`). Use `web_glb` for Draco compression. |
| **Unity** | `unity` | `fbx` | `FBX_SCALE_UNITS`, baked space transform (`-Z` forward, `Y` up), embedded textures, no leaf bones. |
| **Unreal Engine** | `unreal` | `fbx` | `FACE` smoothing, no leaf bones, embedded textures, custom properties. |
| **3D Printing / CAD** | `3d_print` | `stl` | Binary STL, modifiers applied, scene units preserved. |
| **Apple AR / Pixar USD** | `usd_asset` | `usdz` / `usd` | Preview surface materials, UVs, normals, animations. |
| **Geometry Cache / VFX** | `raw` | `abc` | Alembic cache (`as_background_job=False` for synchronous completion). |
| **Portable Archive** | `archive_blend` | `blend` | Packs all external textures (`pack_all`) and saves a clean copy (`copy=True`). |

## 2. Pre-Export Validation Checklist
Always run `validate_export(format=..., preset=...)` before publishing:
- **Unapplied / Negative Scale**: Use `apply_transforms=True` on `export_scene` or apply rotation/scale in Blender (`Ctrl+A`).
- **Missing UVs**: Textured meshes without UV layers will render flat or broken in WebGL/Armory3D.
- **Missing / Unpacked Textures**: Use `pack_textures=True` to bundle image data before exporting.
- **High Poly Count**: Keep WebGL/HTML5 scenes reasonable or enable `draco=True`.

## 3. Batch Export Workflow
Use `export_batch(output_dir=..., format="glb", preset="armory", center_origin=True)` to export each root mesh (or each collection with `by_collection=True`) to its own sanitized file:
- Temporarily centers each root object at `(0, 0, 0)` during export and restores its original scene coordinates afterward.
- Writes `<output_dir>/export_manifest.json` with exact file paths, byte sizes, and exported object lists.
