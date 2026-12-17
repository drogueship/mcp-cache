---
title: Materials and texturing (Armory MCP)
summary: Version-safe node materials for Blender & Armory3D, procedural shading, UVs, and flat-shaded retro note.
---

# Materials and texturing (Armory MCP)

> **Project Art Style:** For this project's 1997 flat-shaded low-poly look, follow `get_guide("style_interstate76")` (matte diffuse `Roughness = 1.0`, specular `0.0`, `Standard` color management, and `<= 128x128` `Closest` bitmaps). Use the PBR values below only when explicitly building non-retro scenes.

## Creating materials

```python
mat = bpy.data.materials.new("Brushed Steel")
mat.use_nodes = True   # no-op in 5.0+, where it's always on
bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["Base Color"].default_value = (0.6, 0.6, 0.62, 1)
bsdf.inputs["Metallic"].default_value = 1.0
bsdf.inputs["Roughness"].default_value = 0.35
obj.data.materials.clear(); obj.data.materials.append(mat)
```

Sockets renamed in 4.0; resolve them defensively (`inputs.get("Emission Color") or inputs.get("Emission")`).

## Believable values

| Material | Base colour (linear) | Metallic | Roughness |
|---|---|---|---|
| Painted wall | 0.5–0.7 grey | 0 | 0.8–0.9 |
| Wood (varnished) | textured | 0 | 0.3–0.5 |
| Plastic | any | 0 | 0.3–0.6 |
| Polished metal | 0.9 | 1 | 0.05–0.2 |
| Rubber | 0.02–0.05 | 0 | 0.8 |
| Glass | white | 0 | 0; Transmission 1, IOR 1.45 |

Nothing in nature is pure black (0) or pure white (1) as a base colour. Keep it between ~0.02 and 0.9.

## Textures

- `armory_mcp` is zero-API and offline: load local textures from disk with `bpy.data.images.load(path)` (keep them in `<project_dir>/textures/` or run `bpy.ops.file.pack_all()` so Kha bundles them) or generate pixel buffers directly via `bpy.data.images.new(...)`.
- For pixelated retro decals/gauges (`style_interstate76`), set `tex_node.interpolation = "Closest"`.
- Objects need UVs. Primitives have them; scripted meshes need `smart_project` or box-projection
  (`Texture Coordinate > Object` into Mapping, and the Image Texture node's projection `BOX`).
- Image textures for roughness, metallic and normal maps must be Non-Color
  (`img.colorspace_settings.name = "Non-Color"`).

## Procedural

Noise, Voronoi and Wave textures through a Color Ramp make variation without images: grunge for
roughness, stains, wood rings. Mixing a little noise into roughness makes any flat material look
less CG. Look each node up before indexing its sockets (see `get_guide("bpy")`).

## Check it

Material colours only show in Material Preview or Rendered shading:
`look(mode="camera", shading="material")` or `shading="rendered"`. Solid shading shows only the
viewport display colour.
