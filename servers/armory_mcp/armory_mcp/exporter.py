"""
Multi-Format Export Pipeline, Engine Presets & Pre-Export Validation for Will Blend.

Supports Blender 3.6 LTS through Blender 5.2+ using live RNA operator introspection
so every format adapts automatically across Blender API changes (e.g., `bpy.ops.wm.stl_export`
on 4.2+/5.x vs `bpy.ops.export_mesh.stl` on 3.6; `bpy.ops.wm.obj_export` vs legacy OBJ).

Supported formats:
  - glb, gltf, gltf_embedded (glTF 2.0 with optional Draco & custom properties)
  - fbx (with Unity / Unreal axis & scale presets + texture embedding)
  - obj (Wavefront OBJ + MTL)
  - stl (3D printing / CAD binary or ASCII)
  - usd, usdz (Universal Scene Description / Apple AR)
  - abc (Alembic geometry cache)
  - ply (Polygon File Format)
  - blend (clean packed .blend snapshot copy)
"""

import os
import re
from typing import Any, Dict, List, Optional, Tuple

EXPORT_FORMATS: Tuple[str, ...] = (
    "glb",
    "gltf",
    "gltf_embedded",
    "fbx",
    "obj",
    "stl",
    "usd",
    "usdz",
    "abc",
    "ply",
    "blend",
)

FORMAT_EXTENSIONS: Dict[str, str] = {
    "glb": ".glb",
    "gltf": ".gltf",
    "gltf_embedded": ".gltf",
    "fbx": ".fbx",
    "obj": ".obj",
    "stl": ".stl",
    "usd": ".usd",
    "usdz": ".usdz",
    "abc": ".abc",
    "ply": ".ply",
    "blend": ".blend",
}

EXPORT_PRESETS: Dict[str, Dict[str, Any]] = {
    "armory": {
        "description": "Armory3D / Iron asset interchange (GLB, Y-up, custom props/extras, animations, skins, morphs).",
        "default_format": "glb",
        "apply_modifiers": True,
        "draco": False,
        "triangulate": False,
        "pack_textures": True,
        "kwargs": {
            "export_yup": True,
            "export_animations": True,
            "export_skins": True,
            "export_morph": True,
            "export_extras": True,
            "export_materials": "EXPORT",
        },
    },
    "web_glb": {
        "description": "WebGL / HTML5 / Three.js / itch.io optimized GLB (Draco compression when available, Y-up).",
        "default_format": "glb",
        "apply_modifiers": True,
        "draco": True,
        "triangulate": False,
        "pack_textures": True,
        "kwargs": {
            "export_yup": True,
            "export_animations": True,
            "export_skins": True,
            "export_morph": True,
            "export_extras": True,
            "export_draco_mesh_compression_enable": True,
            "export_draco_mesh_compression_level": 6,
        },
    },
    "godot": {
        "description": "Godot 4 GLB preset (Y-up, custom props, animations, skins, morphs).",
        "default_format": "glb",
        "apply_modifiers": True,
        "draco": False,
        "triangulate": False,
        "pack_textures": True,
        "kwargs": {
            "export_yup": True,
            "export_animations": True,
            "export_skins": True,
            "export_morph": True,
            "export_extras": True,
        },
    },
    "unity": {
        "description": "Unity FBX preset (FBX_SCALE_UNITS, baked space transform, embedded textures, no leaf bones).",
        "default_format": "fbx",
        "apply_modifiers": True,
        "draco": False,
        "triangulate": False,
        "pack_textures": True,
        "kwargs": {
            "apply_unit_scale": True,
            "apply_scale_options": "FBX_SCALE_UNITS",
            "bake_space_transform": True,
            "axis_forward": "-Z",
            "axis_up": "Y",
            "add_leaf_bones": False,
            "path_mode": "COPY",
            "embed_textures": True,
            "use_custom_props": True,
        },
    },
    "unreal": {
        "description": "Unreal Engine FBX preset (FACE smoothing, no leaf bones, embedded textures, custom props).",
        "default_format": "fbx",
        "apply_modifiers": True,
        "draco": False,
        "triangulate": False,
        "pack_textures": True,
        "kwargs": {
            "apply_unit_scale": True,
            "mesh_smooth_type": "FACE",
            "axis_forward": "-Z",
            "axis_up": "Y",
            "add_leaf_bones": False,
            "path_mode": "COPY",
            "embed_textures": True,
            "use_custom_props": True,
        },
    },
    "3d_print": {
        "description": "3D Printing / CAD STL preset (binary STL, modifiers applied, scene units preserved).",
        "default_format": "stl",
        "apply_modifiers": True,
        "draco": False,
        "triangulate": True,
        "pack_textures": False,
        "kwargs": {
            "ascii_format": False,
            "ascii": False,
            "use_scene_unit": True,
            "global_scale": 1.0,
        },
    },
    "usd_asset": {
        "description": "Universal Scene Description / Apple AR USDZ preset with preview surface & animations.",
        "default_format": "usdz",
        "apply_modifiers": True,
        "draco": False,
        "triangulate": False,
        "pack_textures": True,
        "kwargs": {
            "export_materials": True,
            "generate_preview_surface": True,
            "export_animation": True,
            "export_uvmaps": True,
            "export_normals": True,
            "export_custom_properties": True,
        },
    },
    "archive_blend": {
        "description": "Self-contained .blend archive copy with all external textures/resources packed.",
        "default_format": "blend",
        "apply_modifiers": False,
        "draco": False,
        "triangulate": False,
        "pack_textures": True,
        "kwargs": {},
    },
    "raw": {
        "description": "Minimal opinionated overrides; uses caller-supplied format and flags directly.",
        "default_format": "glb",
        "apply_modifiers": True,
        "draco": False,
        "triangulate": False,
        "pack_textures": False,
        "kwargs": {},
    },
}


def list_export_formats() -> List[str]:
    return list(EXPORT_FORMATS)


def list_export_presets() -> Dict[str, Dict[str, Any]]:
    return {
        name: {
            "default_format": cfg["default_format"],
            "description": cfg["description"],
            "apply_modifiers": cfg["apply_modifiers"],
            "draco": cfg["draco"],
            "triangulate": cfg["triangulate"],
        }
        for name, cfg in EXPORT_PRESETS.items()
    }


def normalize_export_format(fmt: Optional[str] = None, filepath: Optional[str] = None, preset: Optional[str] = None) -> str:
    """Resolve and validate the canonical export format name."""
    raw = (fmt or "").strip().lower().lstrip(".")
    if not raw and preset:
        p = EXPORT_PRESETS.get(preset.strip().lower())
        if p:
            raw = p["default_format"]
    if not raw and filepath:
        ext = os.path.splitext(filepath)[1].strip().lower().lstrip(".")
        if ext in ("usdc", "usda"):
            raw = "usd"
        elif ext in EXPORT_FORMATS:
            raw = ext
    if not raw:
        raw = "glb"
    if raw in ("usdc", "usda"):
        raw = "usd"
    if raw not in EXPORT_FORMATS:
        raise ValueError(f"Unsupported export format '{fmt}'. Choose from: {', '.join(EXPORT_FORMATS)}")
    return raw


def ensure_extension(filepath: str, fmt: str) -> str:
    """Ensure filepath carries an appropriate extension for the normalized format."""
    if not filepath:
        return filepath
    expected = FORMAT_EXTENSIONS[fmt]
    lower = filepath.lower()
    if fmt == "usd" and lower.endswith((".usd", ".usdc", ".usda")):
        return filepath
    if lower.endswith(expected):
        return filepath
    root, ext = os.path.splitext(filepath)
    if not ext:
        return filepath + expected
    return filepath


def sanitize_export_filename(name: str) -> str:
    """Turn a Blender object or collection name into a safe cross-platform filename stem."""
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", (name or "asset").strip())
    cleaned = re.sub(r"[\s_]+", "_", cleaned).strip("._")
    return cleaned or "asset"


def resolve_export_options(
    format: Optional[str] = None,
    filepath: Optional[str] = None,
    preset: Optional[str] = None,
    apply_modifiers: Optional[bool] = None,
    draco: Optional[bool] = None,
    triangulate: Optional[bool] = None,
    pack_textures: Optional[bool] = None,
    extra_options: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Merge preset defaults with explicit caller overrides into a normalized option dict."""
    preset_key = (preset or "").strip().lower() or None
    if preset_key and preset_key not in EXPORT_PRESETS:
        raise ValueError(f"Unknown export preset '{preset}'. Choose from: {', '.join(sorted(EXPORT_PRESETS))}")

    preset_cfg = EXPORT_PRESETS.get(preset_key, EXPORT_PRESETS["raw"])
    fmt = normalize_export_format(format, filepath=filepath, preset=preset_key)

    eff_apply = preset_cfg["apply_modifiers"] if apply_modifiers is None else bool(apply_modifiers)
    eff_draco = preset_cfg["draco"] if draco is None else bool(draco)
    eff_tri = preset_cfg["triangulate"] if triangulate is None else bool(triangulate)
    eff_pack = preset_cfg["pack_textures"] if pack_textures is None else bool(pack_textures)

    merged_kwargs = dict(preset_cfg.get("kwargs") or {})
    if eff_draco and fmt in ("glb", "gltf", "gltf_embedded"):
        merged_kwargs["export_draco_mesh_compression_enable"] = True
        merged_kwargs.setdefault("export_draco_mesh_compression_level", 6)
    elif draco is False:
        merged_kwargs["export_draco_mesh_compression_enable"] = False

    if eff_tri:
        merged_kwargs["export_triangulated_mesh"] = True
        merged_kwargs["use_triangles"] = True
        merged_kwargs["triangulate_meshes"] = True
        merged_kwargs["triangulate"] = True

    if extra_options:
        merged_kwargs.update(extra_options)

    return {
        "format": fmt,
        "preset": preset_key,
        "apply_modifiers": eff_apply,
        "draco": eff_draco,
        "triangulate": eff_tri,
        "pack_textures": eff_pack,
        "extra_kwargs": merged_kwargs,
    }


def build_export_desired_kwargs(
    fmt: str,
    filepath: str,
    use_selection: bool = False,
    apply_modifiers: bool = True,
    extra_kwargs: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Return the version-tolerant desired kwargs dictionary for a given format.

    Blender's add-on filters these against `op.get_rna_type().properties.keys()` at runtime,
    so Blender 3.6 LTS, 4.x, and 5.2+ each receive only valid operator parameters.
    """
    desired: Dict[str, Any] = {"filepath": filepath}

    if fmt in ("glb", "gltf", "gltf_embedded"):
        gltf_mode = {"glb": "GLB", "gltf": "GLTF_SEPARATE", "gltf_embedded": "GLTF_EMBEDDED"}[fmt]
        desired.update({
            "export_format": gltf_mode,
            "use_selection": use_selection,
            "use_active_scene": True,
            "export_apply": apply_modifiers,
            "export_animations": True,
            "export_skins": True,
            "export_morph": True,
            "export_yup": True,
            "export_extras": True,
        })
    elif fmt == "fbx":
        desired.update({
            "use_selection": use_selection,
            "apply_unit_scale": True,
            "bake_space_transform": apply_modifiers,
            "use_mesh_modifiers": apply_modifiers,
            "path_mode": "COPY",
            "embed_textures": True,
            "use_custom_props": True,
        })
    elif fmt == "obj":
        desired.update({
            # Blender 3.2+ bpy.ops.wm.obj_export
            "export_selected_objects": use_selection,
            "apply_modifiers": apply_modifiers,
            "export_uv": True,
            "export_normals": True,
            "export_materials": True,
            "path_mode": "COPY",
            # Legacy bpy.ops.export_scene.obj fallback
            "use_selection": use_selection,
            "use_mesh_modifiers": apply_modifiers,
            "use_uvs": True,
            "use_normals": True,
            "use_materials": True,
        })
    elif fmt == "stl":
        desired.update({
            # Blender 4.2+/5.x bpy.ops.wm.stl_export
            "export_selected_objects": use_selection,
            "apply_modifiers": apply_modifiers,
            "ascii_format": False,
            "use_scene_unit": True,
            # Blender 3.6 bpy.ops.export_mesh.stl
            "use_selection": use_selection,
            "use_mesh_modifiers": apply_modifiers,
            "ascii": False,
        })
    elif fmt in ("usd", "usdz"):
        desired.update({
            "selected_objects_only": use_selection,
            "export_animation": True,
            "export_uvmaps": True,
            "export_normals": True,
            "export_materials": True,
            "generate_preview_surface": True,
            "export_custom_properties": True,
        })
    elif fmt == "abc":
        desired.update({
            "selected": use_selection,
            "uvs": True,
            "normals": True,
            "vcolors": True,
            "export_custom_properties": True,
            "as_background_job": False,
        })
    elif fmt == "ply":
        desired.update({
            # Blender 4.0+/5.x bpy.ops.wm.ply_export
            "export_selected_objects": use_selection,
            "apply_modifiers": apply_modifiers,
            "export_uv": True,
            "export_normals": True,
            "export_colors": "SRGB",
            # Blender 3.6 bpy.ops.export_mesh.ply
            "use_selection": use_selection,
            "use_mesh_modifiers": apply_modifiers,
            "use_uv_coords": True,
            "use_normals": True,
        })
    elif fmt == "blend":
        desired.update({"copy": True})

    if extra_kwargs:
        desired.update(extra_kwargs)
    return desired
