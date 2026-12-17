# SPDX-License-Identifier: GPL-3.0-or-later
"""Multi-format 3D export, engine presets, pre-flight validation, and batch export."""

from contextlib import suppress
import json
import os
import re

try:
    import bpy
except ImportError:
    bpy = None

SUPPORTED_FORMATS = (
    "glb", "gltf", "gltf_embedded", "fbx", "obj", "stl", "usd", "usdz", "abc", "ply", "blend",
)

FORMAT_EXTENSIONS = {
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

PRESETS = {
    "armory": {
        "label": "Armory3D (GLB)",
        "format": "glb",
        "apply_modifiers": True,
        "draco": False,
        "triangulate": False,
        "pack_textures": True,
        "kwargs": {
            "export_yup": True, "export_animations": True, "export_skins": True,
            "export_morph": True, "export_extras": True, "export_materials": "EXPORT",
        },
    },
    "web_glb": {
        "label": "WebGL Draco (GLB)",
        "format": "glb",
        "apply_modifiers": True,
        "draco": True,
        "triangulate": False,
        "pack_textures": True,
        "kwargs": {
            "export_yup": True, "export_animations": True, "export_skins": True,
            "export_morph": True, "export_extras": True,
            "export_draco_mesh_compression_enable": True, "export_draco_mesh_compression_level": 6,
        },
    },
    "godot": {
        "label": "Godot 4 (GLB)",
        "format": "glb",
        "apply_modifiers": True,
        "draco": False,
        "triangulate": False,
        "pack_textures": True,
        "kwargs": {
            "export_yup": True, "export_animations": True, "export_skins": True,
            "export_morph": True, "export_extras": True,
        },
    },
    "unity": {
        "label": "Unity (FBX)",
        "format": "fbx",
        "apply_modifiers": True,
        "draco": False,
        "triangulate": False,
        "pack_textures": True,
        "kwargs": {
            "apply_unit_scale": True, "apply_scale_options": "FBX_SCALE_UNITS",
            "bake_space_transform": True, "axis_forward": "-Z", "axis_up": "Y",
            "add_leaf_bones": False, "path_mode": "COPY", "embed_textures": True, "use_custom_props": True,
        },
    },
    "unreal": {
        "label": "Unreal Engine (FBX)",
        "format": "fbx",
        "apply_modifiers": True,
        "draco": False,
        "triangulate": False,
        "pack_textures": True,
        "kwargs": {
            "apply_unit_scale": True, "mesh_smooth_type": "FACE",
            "axis_forward": "-Z", "axis_up": "Y",
            "add_leaf_bones": False, "path_mode": "COPY", "embed_textures": True, "use_custom_props": True,
        },
    },
    "3d_print": {
        "label": "3D Print / CAD (STL)",
        "format": "stl",
        "apply_modifiers": True,
        "draco": False,
        "triangulate": True,
        "pack_textures": False,
        "kwargs": {"ascii_format": False, "ascii": False, "use_scene_unit": True, "global_scale": 1.0},
    },
    "usd_asset": {
        "label": "Apple AR / USD (USDZ)",
        "format": "usdz",
        "apply_modifiers": True,
        "draco": False,
        "triangulate": False,
        "pack_textures": True,
        "kwargs": {
            "export_materials": True, "generate_preview_surface": True,
            "export_animation": True, "export_uvmaps": True, "export_normals": True,
        },
    },
    "archive_blend": {
        "label": "Packed Archive (.blend)",
        "format": "blend",
        "apply_modifiers": False,
        "draco": False,
        "triangulate": False,
        "pack_textures": True,
        "kwargs": {},
    },
    "raw": {
        "label": "Custom / Raw",
        "format": "glb",
        "apply_modifiers": True,
        "draco": False,
        "triangulate": False,
        "pack_textures": False,
        "kwargs": {},
    },
}


def safe_stem(text: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", (text or "asset").strip())
    cleaned = re.sub(r"[\s_]+", "_", cleaned).strip("._")
    return cleaned or "asset"


def resolve_export_operator(fmt: str):
    """Return (operator_callable, operator_idname) adapted to the live Blender version."""
    def _has_op(submod, name):
        return submod is not None and name in dir(submod)

    if fmt in ("glb", "gltf", "gltf_embedded"):
        if _has_op(getattr(bpy.ops, "export_scene", None), "gltf"):
            return bpy.ops.export_scene.gltf, "bpy.ops.export_scene.gltf"
    elif fmt == "fbx":
        if _has_op(getattr(bpy.ops, "export_scene", None), "fbx"):
            return bpy.ops.export_scene.fbx, "bpy.ops.export_scene.fbx"
    elif fmt == "obj":
        if _has_op(getattr(bpy.ops, "wm", None), "obj_export"):
            return bpy.ops.wm.obj_export, "bpy.ops.wm.obj_export"
        if _has_op(getattr(bpy.ops, "export_scene", None), "obj"):
            return bpy.ops.export_scene.obj, "bpy.ops.export_scene.obj"
    elif fmt == "stl":
        if _has_op(getattr(bpy.ops, "wm", None), "stl_export"):
            return bpy.ops.wm.stl_export, "bpy.ops.wm.stl_export"
        if _has_op(getattr(bpy.ops, "export_mesh", None), "stl"):
            return bpy.ops.export_mesh.stl, "bpy.ops.export_mesh.stl"
    elif fmt in ("usd", "usdz"):
        if _has_op(getattr(bpy.ops, "wm", None), "usd_export"):
            return bpy.ops.wm.usd_export, "bpy.ops.wm.usd_export"
    elif fmt == "abc":
        if _has_op(getattr(bpy.ops, "wm", None), "alembic_export"):
            return bpy.ops.wm.alembic_export, "bpy.ops.wm.alembic_export"
    elif fmt == "ply":
        if _has_op(getattr(bpy.ops, "wm", None), "ply_export"):
            return bpy.ops.wm.ply_export, "bpy.ops.wm.ply_export"
        if _has_op(getattr(bpy.ops, "export_mesh", None), "ply"):
            return bpy.ops.export_mesh.ply, "bpy.ops.export_mesh.ply"
    elif fmt == "blend":
        return bpy.ops.wm.save_as_mainfile, "bpy.ops.wm.save_as_mainfile"
    return None, None


def validate_export(
    format: str = "glb",
    object_names=None,
    selection_only: bool = False,
    preset: str = None,
    apply_modifiers: bool = True,
) -> dict:
    """Run a non-destructive pre-flight validation check before exporting."""
    preset_cfg = PRESETS.get((preset or "").strip().lower()) if preset else None
    raw_fmt = (format or (preset_cfg["format"] if preset_cfg else "glb")).strip().lower().lstrip(".")
    fmt = "usd" if raw_fmt in ("usdc", "usda") else raw_fmt

    names = [n for n in (object_names or []) if n]
    errors = []
    warnings = []

    if names:
        missing = [n for n in names if bpy.data.objects.get(n) is None]
        if missing:
            errors.append("Objects not found: " + ", ".join(missing))
        targets, seen = [], set()
        for n in names:
            obj = bpy.data.objects.get(n)
            if obj is None:
                continue
            for o in [obj, *obj.children_recursive]:
                if o.name not in seen:
                    seen.add(o.name)
                    targets.append(o)
    elif selection_only:
        targets = list(bpy.context.selected_objects)
        if not targets:
            errors.append("Selection-only export requested but nothing is selected.")
    else:
        targets = list(bpy.context.scene.objects)

    op, op_id = resolve_export_operator(fmt)
    if op is None:
        errors.append(f"No export operator available for '{fmt}' in Blender {bpy.app.version_string}.")

    unapplied_scale, negative_scale, missing_uvs, active_modifiers = [], [], [], []
    mesh_count = 0
    total_polygons = 0

    for obj in targets:
        sx, sy, sz = float(obj.scale.x), float(obj.scale.y), float(obj.scale.z)
        if sx < 0 or sy < 0 or sz < 0:
            negative_scale.append(obj.name)
        if any(abs(v - 1.0) > 1e-3 for v in (sx, sy, sz)):
            unapplied_scale.append(obj.name)
        if obj.type == "MESH" and obj.data is not None:
            mesh_count += 1
            total_polygons += len(obj.data.polygons)
            if not getattr(obj.data, "uv_layers", None) or len(obj.data.uv_layers) == 0:
                missing_uvs.append(obj.name)
            if getattr(obj, "modifiers", None) and len(obj.modifiers) > 0:
                active_modifiers.append({"object": obj.name, "modifiers": [m.type for m in obj.modifiers]})

    missing_textures, unpacked_textures = [], []
    for img in bpy.data.images:
        if getattr(img, "source", "") != "FILE" or getattr(img, "packed_file", None) is not None:
            continue
        raw_path = getattr(img, "filepath", "")
        abs_path = bpy.path.abspath(raw_path) if raw_path else ""
        if not abs_path or not os.path.exists(abs_path):
            missing_textures.append({"image": img.name, "filepath": raw_path})
        else:
            unpacked_textures.append({"image": img.name, "filepath": abs_path})

    if mesh_count == 0 and fmt != "blend":
        warnings.append("No MESH objects in export target set.")
    if negative_scale:
        warnings.append(f"Negative scale (flipped normals risk): {', '.join(negative_scale[:8])}")
    if unapplied_scale:
        warnings.append(f"Unapplied non-unit scale on {len(unapplied_scale)} object(s).")
    if missing_textures:
        warnings.append(f"{len(missing_textures)} image texture(s) missing on disk.")
    if active_modifiers and not apply_modifiers:
        warnings.append(f"{len(active_modifiers)} object(s) have modifiers that will not be applied.")
    if total_polygons > 100000 and (preset in ("web_glb", "armory") or fmt in ("glb", "gltf")):
        warnings.append(f"High poly count ({total_polygons} polys) for WebGL/Armory3D; consider Draco or decimation.")
    if not bpy.data.filepath:
        warnings.append("Current .blend file is unsaved (required for Armory3D publishing).")

    return {
        "ready": len(errors) == 0,
        "format": fmt,
        "preset": preset,
        "operator": op_id,
        "blender_version": bpy.app.version_string,
        "blend_saved": bool(bpy.data.filepath),
        "object_count": len(targets),
        "mesh_count": mesh_count,
        "total_polygons": total_polygons,
        "errors": errors,
        "warnings": warnings,
        "unapplied_scale": unapplied_scale[:50],
        "negative_scale": negative_scale[:50],
        "missing_uvs": missing_uvs[:50],
        "active_modifiers": active_modifiers[:50],
        "missing_textures": missing_textures[:50],
        "unpacked_textures": unpacked_textures[:50],
    }


def export_scene(
    filepath: str,
    format: str = None,
    object_names=None,
    selection_only: bool = False,
    apply_modifiers: bool = None,
    preset: str = None,
    draco: bool = None,
    triangulate: bool = None,
    pack_textures: bool = None,
    apply_transforms: bool = False,
    center_origin: bool = False,
    extra_options=None,
) -> dict:
    if not filepath:
        return {"error": "filepath is required"}

    preset_key = (preset or "").strip().lower() or None
    preset_cfg = PRESETS.get(preset_key) if preset_key else None
    raw_fmt = (format or (preset_cfg["format"] if preset_cfg else "glb")).strip().lower().lstrip(".")
    fmt = "usd" if raw_fmt in ("usdc", "usda") else raw_fmt

    if fmt not in SUPPORTED_FORMATS:
        return {"error": f"format must be one of {', '.join(SUPPORTED_FORMATS)}, got '{format}'"}

    op, op_id = resolve_export_operator(fmt)
    if op is None:
        return {"error": f"Export operator for '{fmt}' is not available in Blender {bpy.app.version_string}"}

    eff_apply = (preset_cfg["apply_modifiers"] if preset_cfg else True) if apply_modifiers is None else bool(apply_modifiers)
    eff_draco = (preset_cfg["draco"] if preset_cfg else False) if draco is None else bool(draco)
    eff_tri = (preset_cfg["triangulate"] if preset_cfg else False) if triangulate is None else bool(triangulate)
    eff_pack = (preset_cfg["pack_textures"] if preset_cfg else False) if pack_textures is None else bool(pack_textures)

    names = [n for n in (object_names or []) if n]
    use_selection = False
    exported = []
    target_roots = []

    with suppress(Exception):
        if bpy.context.object and getattr(bpy.context.object, "mode", "OBJECT") != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")

    if names:
        missing = [n for n in names if bpy.data.objects.get(n) is None]
        if missing:
            return {"error": "Objects not found in Blender: " + ", ".join(missing)}
        bpy.ops.object.select_all(action="DESELECT")
        for n in names:
            obj = bpy.data.objects[n]
            target_roots.append(obj)
            for o in [obj, *obj.children_recursive]:
                o.select_set(True)
                if o.name not in exported:
                    exported.append(o.name)
        bpy.context.view_layer.objects.active = bpy.data.objects[names[0]]
        use_selection = True
    elif selection_only:
        if not bpy.context.selected_objects:
            return {"error": "Nothing is selected in Blender and no object_names were given"}
        exported = [o.name for o in bpy.context.selected_objects]
        target_roots = [o for o in bpy.context.selected_objects if o.parent is None or o.parent not in bpy.context.selected_objects]
        use_selection = True
    else:
        exported = [o.name for o in bpy.context.scene.objects]
        target_roots = [o for o in bpy.context.scene.objects if o.parent is None]

    if eff_pack:
        with suppress(Exception):
            bpy.ops.file.pack_all()

    if apply_transforms and target_roots:
        prev_sel = list(bpy.context.selected_objects)
        prev_act = bpy.context.view_layer.objects.active
        with suppress(Exception):
            bpy.ops.object.select_all(action="DESELECT")
            for o in [bpy.data.objects[n] for n in exported if n in bpy.data.objects]:
                if o.type == "MESH" and o.data and o.data.users == 1:
                    o.select_set(True)
            if bpy.context.selected_objects:
                bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
                bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        bpy.ops.object.select_all(action="DESELECT")
        for o in prev_sel:
            with suppress(Exception):
                o.select_set(True)
        bpy.context.view_layer.objects.active = prev_act

    saved_locations = {}
    if center_origin and target_roots:
        for root_obj in target_roots:
            saved_locations[root_obj.name] = root_obj.location.copy()
            root_obj.location = (0.0, 0.0, 0.0)
        bpy.context.view_layer.update()

    abs_path = bpy.path.abspath(filepath)
    expected_ext = FORMAT_EXTENSIONS[fmt]
    if not os.path.splitext(abs_path)[1]:
        abs_path = abs_path + expected_ext

    directory = os.path.dirname(abs_path)
    if directory:
        os.makedirs(directory, exist_ok=True)

    desired = {"filepath": abs_path}
    if fmt in ("glb", "gltf", "gltf_embedded"):
        gltf_mode = {"glb": "GLB", "gltf": "GLTF_SEPARATE", "gltf_embedded": "GLTF_EMBEDDED"}[fmt]
        desired.update({
            "export_format": gltf_mode,
            "use_selection": use_selection,
            "use_active_scene": True,
            "export_apply": eff_apply,
            "export_animations": True,
            "export_skins": True,
            "export_morph": True,
            "export_yup": True,
            "export_extras": True,
        })
        if eff_draco:
            desired["export_draco_mesh_compression_enable"] = True
            desired["export_draco_mesh_compression_level"] = 6
    elif fmt == "fbx":
        desired.update({
            "use_selection": use_selection,
            "apply_unit_scale": True,
            "bake_space_transform": eff_apply,
            "use_mesh_modifiers": eff_apply,
            "path_mode": "COPY",
            "embed_textures": True,
            "use_custom_props": True,
        })
    elif fmt == "obj":
        desired.update({
            "export_selected_objects": use_selection,
            "apply_modifiers": eff_apply,
            "export_uv": True,
            "export_normals": True,
            "export_materials": True,
            "export_triangulated_mesh": eff_tri,
            "path_mode": "COPY",
            "use_selection": use_selection,
            "use_mesh_modifiers": eff_apply,
            "use_uvs": True,
            "use_normals": True,
            "use_materials": True,
            "use_triangles": eff_tri,
        })
    elif fmt == "stl":
        desired.update({
            "export_selected_objects": use_selection,
            "apply_modifiers": eff_apply,
            "ascii_format": False,
            "use_scene_unit": True,
            "use_selection": use_selection,
            "use_mesh_modifiers": eff_apply,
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
            "triangulate_meshes": eff_tri,
        })
    elif fmt == "abc":
        desired.update({
            "selected": use_selection,
            "uvs": True,
            "normals": True,
            "vcolors": True,
            "triangulate": eff_tri,
            "export_custom_properties": True,
            "as_background_job": False,
        })
    elif fmt == "ply":
        desired.update({
            "export_selected_objects": use_selection,
            "apply_modifiers": eff_apply,
            "export_uv": True,
            "export_normals": True,
            "use_selection": use_selection,
            "use_mesh_modifiers": eff_apply,
            "use_uv_coords": True,
            "use_normals": True,
        })
    elif fmt == "blend":
        desired.update({"copy": True})

    if preset_cfg and preset_cfg.get("kwargs"):
        desired.update(preset_cfg["kwargs"])
    if isinstance(extra_options, dict):
        desired.update(extra_options)

    op_res = None
    try:
        valid_props = set(op.get_rna_type().properties.keys())
        filtered_kwargs = {k: v for k, v in desired.items() if k in valid_props}
        op_res = op(**filtered_kwargs)
    finally:
        if saved_locations:
            for name, loc in saved_locations.items():
                obj = bpy.data.objects.get(name)
                if obj is not None:
                    obj.location = loc
            bpy.context.view_layer.update()

    file_bytes = os.path.getsize(abs_path) if os.path.exists(abs_path) else 0
    if (isinstance(op_res, set) and "CANCELLED" in op_res) or file_bytes == 0:
        return {
            "error": f"Blender operator {op_id} did not write a valid '{fmt}' file to '{abs_path}' (result={op_res}).",
            "path": abs_path,
            "format": fmt,
            "operator": op_id,
            "bytes": file_bytes,
            "blender_version": bpy.app.version_string,
        }

    return {
        "path": abs_path,
        "format": fmt,
        "preset": preset_key,
        "operator": op_id,
        "bytes": file_bytes,
        "selection_only": use_selection,
        "center_origin": bool(center_origin),
        "exported": exported,
        "blender_version": bpy.app.version_string,
    }


def export_batch(
    output_dir: str,
    format: str = None,
    object_names=None,
    by_collection: bool = False,
    apply_modifiers: bool = None,
    preset: str = None,
    draco: bool = None,
    triangulate: bool = None,
    center_origin: bool = True,
    extra_options=None,
) -> dict:
    """Batch export each object or collection into individual files + export_manifest.json."""
    if not output_dir:
        return {"error": "output_dir is required"}
    abs_dir = bpy.path.abspath(output_dir)
    os.makedirs(abs_dir, exist_ok=True)

    preset_cfg = PRESETS.get((preset or "").strip().lower()) if preset else None
    fmt = (format or (preset_cfg["format"] if preset_cfg else "glb")).strip().lower().lstrip(".")
    ext = FORMAT_EXTENSIONS.get(fmt, f".{fmt}")

    groups = []
    if by_collection:
        for coll in bpy.context.scene.collection.children:
            objs = [o.name for o in coll.all_objects if o.type in ("MESH", "ARMATURE", "CURVE", "EMPTY")]
            if objs:
                groups.append((coll.name, objs))
    elif object_names:
        for name in object_names:
            if name:
                groups.append((name, [name]))
    else:
        for obj in bpy.context.scene.objects:
            if obj.parent is None and obj.type in ("MESH", "ARMATURE", "CURVE"):
                groups.append((obj.name, [obj.name]))

    items = []
    exported_count = 0
    failed_count = 0
    for label, obj_list in groups:
        out_path = os.path.join(abs_dir, safe_stem(label) + ext)
        res = export_scene(
            filepath=out_path,
            format=fmt,
            object_names=obj_list,
            apply_modifiers=apply_modifiers,
            preset=preset,
            draco=draco,
            triangulate=triangulate,
            center_origin=center_origin,
            extra_options=extra_options,
        )
        if "error" in res:
            failed_count += 1
            items.append({"name": label, "success": False, "error": res["error"]})
        else:
            exported_count += 1
            items.append({
                "name": label,
                "success": True,
                "path": res["path"],
                "bytes": res["bytes"],
                "exported": res["exported"],
            })

    manifest = {
        "output_dir": abs_dir,
        "format": fmt,
        "preset": preset,
        "by_collection": bool(by_collection),
        "exported_count": exported_count,
        "failed_count": failed_count,
        "blender_version": bpy.app.version_string,
        "items": items,
    }
    manifest_path = os.path.join(abs_dir, "export_manifest.json")
    with suppress(Exception):
        with open(manifest_path, "w", encoding="utf-8") as fh:
            json.dump(manifest, fh, indent=2)
        manifest["manifest_path"] = manifest_path
    return manifest
