# SPDX-License-Identifier: GPL-3.0-or-later
"""Blender scene inspection, viewport capture, RNA lookup, and code execution handlers."""

from contextlib import redirect_stdout, suppress
import io
import json
import re
import traceback

try:
    import bpy
    import mathutils
except ImportError:
    bpy = None
    mathutils = None

from . import runtime

MAX_SNAPSHOT_OBJECTS = 4000
MAX_SNAPSHOT_SELECTED = 1000
_PICK_RADIUS_PX = 18.0
_PICK_BY_ORIGIN = {"EMPTY", "LIGHT", "CAMERA", "SPEAKER", "LIGHT_PROBE"}

_FACTORY_RESET_RE = re.compile(r"\bread_factory_settings\b")
FACTORY_RESET_MESSAGE = (
    "bpy.ops.wm.read_factory_settings() is refused: it resets Blender preferences, "
    "which disables the Will Blend extension and closes this connection. "
    "To start from an empty scene, use bpy.ops.wm.read_homefile(use_empty=True)."
)


def _object_detail(obj) -> str:
    detail = f"{obj.type.title()} object"
    users_coll = getattr(obj, "users_collection", None)
    if users_coll:
        detail += f" in collection '{users_coll[0].name}'"
    return detail


def _get_aabb(obj):
    if obj.type != "MESH" or not getattr(obj, "bound_box", None):
        return None
    corners = [obj.matrix_world @ mathutils.Vector(c) for c in obj.bound_box]
    return [
        [round(min(v.x for v in corners), 4), round(min(v.y for v in corners), 4), round(min(v.z for v in corners), 4)],
        [round(max(v.x for v in corners), 4), round(max(v.y for v in corners), 4), round(max(v.z for v in corners), 4)],
    ]


def get_scene_info() -> dict:
    scene = bpy.context.scene
    scene_info = {
        "name": scene.name,
        "object_count": len(scene.objects),
        "objects": [],
        "materials_count": len(bpy.data.materials),
        "target_family": runtime.detect_target_profile(runtime.resolve_target_override())["target_family"],
        "render_engine": scene.render.engine,
    }
    for i, obj in enumerate(scene.objects):
        if i >= 20:
            break
        scene_info["objects"].append({
            "name": obj.name,
            "type": obj.type,
            "location": [round(float(obj.location.x), 3), round(float(obj.location.y), 3), round(float(obj.location.z), 3)],
        })
    return scene_info


def list_scene_items(query: str = "", limit: int = 30) -> dict:
    needle = (query or "").strip().lower()
    limit = max(1, min(int(limit or 30), 100))

    material_users = {}
    for obj in bpy.context.scene.objects:
        for slot in getattr(obj, "material_slots", None) or []:
            if slot.material:
                material_users.setdefault(slot.material.name, []).append(obj.name)

    candidates = []
    for obj in bpy.context.scene.objects:
        candidates.append(("object", obj.name, _object_detail(obj)))
    for mat in bpy.data.materials:
        users = material_users.get(mat.name, [])
        detail = (
            f"Material on {', '.join(users[:3])}" + (f" and {len(users) - 3} more" if len(users) > 3 else "")
            if users else "Material not used by any object in this scene"
        )
        candidates.append(("material", mat.name, detail))
    for coll in getattr(bpy.data, "collections", []):
        candidates.append(("collection", coll.name, f"Collection with {len(coll.all_objects)} objects"))

    matches = []
    for order, (kind, name, detail) in enumerate(candidates):
        lowered = name.lower()
        if needle and needle not in lowered:
            continue
        rank = 0 if not needle or lowered.startswith(needle) else 1
        matches.append((rank, order, {"kind": kind, "name": name, "detail": detail}))
    matches.sort(key=lambda m: (m[0], m[1]))
    return {"items": [m[2] for m in matches[:limit]], "total": len(matches)}


def get_world_state_snapshot() -> dict:
    scene = bpy.context.scene
    objs = list(scene.objects)
    selected = [o.name for o in bpy.context.selected_objects[:MAX_SNAPSHOT_SELECTED]]
    active = getattr(bpy.context.view_layer.objects, "active", None)
    entries = []
    for obj in objs[:MAX_SNAPSHOT_OBJECTS]:
        item = {
            "name": obj.name,
            "type": obj.type,
            "parent": obj.parent.name if obj.parent else None,
            "location": [round(float(v), 4) for v in obj.matrix_world.translation],
            "visible": bool(obj.visible_get()) if hasattr(obj, "visible_get") else True,
        }
        aabb = _get_aabb(obj)
        if aabb:
            item["world_aabb"] = aabb
        entries.append(item)
    return {
        "scene": scene.name,
        "file": bpy.data.filepath or "(unsaved)",
        "engine": scene.render.engine,
        "frame_current": scene.frame_current,
        "active": active.name if active else None,
        "selected": selected,
        "object_count": len(objs),
        "truncated": len(objs) > MAX_SNAPSHOT_OBJECTS,
        "objects": entries,
    }


def get_object_info(name: str) -> dict:
    obj = bpy.data.objects.get(name)
    if not obj:
        raise ValueError(f"Object not found: {name}")
    info = {
        "name": obj.name,
        "type": obj.type,
        "location": [float(obj.location.x), float(obj.location.y), float(obj.location.z)],
        "rotation": [float(obj.rotation_euler.x), float(obj.rotation_euler.y), float(obj.rotation_euler.z)],
        "scale": [float(obj.scale.x), float(obj.scale.y), float(obj.scale.z)],
        "visible": bool(obj.visible_get()) if hasattr(obj, "visible_get") else True,
        "materials": [s.material.name for s in getattr(obj, "material_slots", []) if s.material],
        "modifiers": [m.type for m in getattr(obj, "modifiers", [])],
    }
    if obj.type == "MESH":
        info["world_bounding_box"] = _get_aabb(obj)
        if obj.data:
            info["mesh"] = {
                "vertices": len(obj.data.vertices),
                "edges": len(obj.data.edges),
                "polygons": len(obj.data.polygons),
            }
    return info


def get_viewport_screenshot(max_size: int = 800, filepath=None, format: str = "png") -> dict:
    if not filepath:
        return {"error": "No filepath provided"}
    area = region = space = None
    for a in bpy.context.screen.areas:
        if a.type == "VIEW_3D":
            area, space = a, a.spaces.active
            region = next((r for r in a.regions if r.type == "WINDOW"), None)
            break
    if not area or region is None or space is None:
        return {"error": "No 3D viewport found"}

    method = "offscreen"
    view = None
    origin = {"file": bpy.data.filepath, "scene": bpy.context.scene.name}
    try:
        import gpu
        import numpy as np

        r3d = space.region_3d
        src_w, src_h = region.width, region.height
        if max(src_w, src_h) > max_size:
            s = max_size / max(src_w, src_h)
            width, height = max(1, int(src_w * s)), max(1, int(src_h * s))
        else:
            width, height = src_w, src_h

        offscreen = gpu.types.GPUOffScreen(width, height)
        try:
            offscreen.draw_view3d(
                bpy.context.scene, bpy.context.view_layer, space, region,
                r3d.view_matrix, r3d.window_matrix, do_color_management=True,
            )
            buf = offscreen.texture_color.read()
        finally:
            offscreen.free()

        buf.dimensions = width * height * 4
        pixels = np.asarray(buf, dtype=np.float32) / 255.0
        image = bpy.data.images.new("armorymcp_viewport", width, height, alpha=True)
        try:
            image.pixels.foreach_set(pixels.ravel())
            image.filepath_raw = filepath
            image.file_format = format.upper()
            image.save()
        finally:
            bpy.data.images.remove(image)

        view = {
            **origin,
            "view_matrix": [list(row) for row in r3d.view_matrix],
            "window_matrix": [list(row) for row in r3d.window_matrix],
            "width": width,
            "height": height,
        }
    except Exception:
        method = "window_grab"
        if hasattr(bpy.context, "temp_override"):
            with bpy.context.temp_override(area=area):
                bpy.ops.screen.screenshot_area(filepath=filepath)
        else:
            bpy.ops.screen.screenshot_area({"area": area}, filepath=filepath)
        img = bpy.data.images.load(filepath)
        try:
            width, height = img.size
            if max(width, height) > max_size:
                s = max_size / max(width, height)
                width, height = max(1, int(width * s)), max(1, int(height * s))
                img.scale(width, height)
                img.file_format = format.upper()
                img.save()
        finally:
            bpy.data.images.remove(img)

    result = {
        "success": True,
        "width": width,
        "height": height,
        "filepath": filepath,
        "method": method,
        **origin,
        "scene_count": len(bpy.data.scenes),
    }
    if view:
        result["view"] = view
    return result


def pick_viewport_object(view_matrix, window_matrix, width, height, x, y, file=None, scene=None) -> dict:
    from mathutils import Matrix, Vector

    if file is not None and file != bpy.data.filepath:
        return {"object": None, "mismatch": "file", "current": bpy.data.filepath}
    if scene is not None and scene != bpy.context.scene.name:
        return {"object": None, "mismatch": "scene", "current": bpy.context.scene.name}

    cur_scene = bpy.context.scene
    projection = Matrix(window_matrix) @ Matrix(view_matrix)
    unproject = projection.inverted()
    ndc_x, ndc_y = 2.0 * float(x) - 1.0, 1.0 - 2.0 * float(y)

    def at_depth(z):
        p = unproject @ Vector((ndc_x, ndc_y, z, 1.0))
        return p.xyz / p.w

    origin = at_depth(-1.0)
    direction = (at_depth(1.0) - origin).normalized()
    picked, picked_depth = None, float("inf")
    hit, location, _normal, _index, hit_obj, _matrix = cur_scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(), origin, direction
    )
    if hit and hit_obj is not None:
        picked = getattr(hit_obj, "original", hit_obj)
        picked_depth = (location - origin).length

    click_x, click_y = float(x) * width, float(y) * height
    nearest = _PICK_RADIUS_PX
    for obj in cur_scene.objects:
        if obj.type not in _PICK_BY_ORIGIN or not obj.visible_get():
            continue
        p = projection @ obj.matrix_world.translation.to_4d()
        if p.w <= 0:
            continue
        screen_x = (p.x / p.w + 1.0) / 2.0 * width
        screen_y = (1.0 - p.y / p.w) / 2.0 * height
        distance = ((screen_x - click_x) ** 2 + (screen_y - click_y) ** 2) ** 0.5
        depth = (obj.matrix_world.translation - origin).length
        if distance <= nearest and depth < picked_depth:
            picked, nearest = obj, distance

    if picked is None:
        return {"object": None}
    return {
        "object": {
            "name": picked.name,
            "type": picked.type,
            "detail": _object_detail(picked),
            "location": list(picked.matrix_world.translation),
        }
    }


def execute_code(code: str) -> dict:
    if _FACTORY_RESET_RE.search(code):
        raise Exception(FACTORY_RESET_MESSAGE)
    try:
        namespace = {"bpy": bpy}
        capture_buffer = io.StringIO()
        with redirect_stdout(capture_buffer), runtime.script_context():
            exec(code, namespace)
        return {"executed": True, "result": capture_buffer.getvalue()}
    except BaseException as exc:
        message = (
            "The script called sys.exit(); it stopped there and Blender kept running."
            if isinstance(exc, SystemExit)
            else str(exc)
        )
        raise Exception(json.dumps({
            "exception_type": type(exc).__name__,
            "message": message,
            "traceback": traceback.format_exc(),
        }))


def _describe_property(prop) -> dict:
    entry = {"identifier": prop.identifier, "name": prop.name, "type": prop.type, "description": prop.description}
    for attr in ("is_required", "is_readonly", "is_argument_optional", "array_length"):
        val = getattr(prop, attr, None)
        if val is not None:
            entry[attr] = val
    if prop.type == "ENUM":
        with suppress(Exception):
            entry["enum_items"] = [item.identifier for item in prop.enum_items]
        with suppress(Exception):
            entry["default"] = prop.default
    elif prop.type in ("FLOAT", "INT"):
        with suppress(Exception):
            entry["default"] = list(prop.default_array) if getattr(prop, "array_length", 0) else prop.default
        for attr in ("hard_min", "hard_max", "soft_min", "soft_max", "subtype", "unit", "step"):
            val = getattr(prop, attr, None)
            if val is not None:
                entry[attr] = val
    elif prop.type in ("BOOLEAN", "STRING"):
        with suppress(Exception):
            entry["default"] = prop.default
    elif prop.type == "POINTER":
        fixed = getattr(prop, "fixed_type", None)
        if fixed is not None:
            entry["pointer_type"] = fixed.identifier
    elif prop.type == "COLLECTION":
        fixed = getattr(prop, "fixed_type", None)
        if fixed is not None:
            entry["collection_type"] = fixed.identifier
    return entry


def describe_node_type(bl_idname: str, property_overrides=None) -> dict:
    node_cls = getattr(bpy.types, bl_idname, None)
    if node_cls is None or not (isinstance(node_cls, type) and issubclass(node_cls, bpy.types.Node)):
        candidates = [name for name in dir(bpy.types) if "Node" in name and bl_idname.lower() in name.lower()]
        return {"error": f"Unknown node type: {bl_idname}", "did_you_mean": sorted(candidates)[:15]}

    node = tree = used_tree_type = None
    attempts = []
    for tree_type in ("ShaderNodeTree", "GeometryNodeTree", "CompositorNodeTree", "TextureNodeTree"):
        tmp_tree = None
        try:
            tmp_tree = bpy.data.node_groups.new(name="__armorymcp_introspect__", type=tree_type)
            node = tmp_tree.nodes.new(type=bl_idname)
            tree, used_tree_type = tmp_tree, tree_type
            break
        except Exception as exc:
            attempts.append(f"{tree_type}: {exc}")
            if tmp_tree is not None:
                with suppress(Exception):
                    bpy.data.node_groups.remove(tmp_tree)

    if node is None:
        return {"error": f"Could not instantiate node '{bl_idname}'", "attempts": attempts}

    try:
        warnings = []
        for key, value in (property_overrides or {}).items():
            try:
                setattr(node, key, value)
            except Exception as exc:
                warnings.append(f"Could not set property '{key}' = {value!r}: {exc}")

        base_props = set(bpy.types.Node.bl_rna.properties.keys())
        properties = [_describe_property(p) for p in node.bl_rna.properties if p.identifier not in base_props]

        def describe_sockets(sockets):
            out = []
            for idx, sock in enumerate(sockets):
                entry = {
                    "index": idx,
                    "identifier": sock.identifier,
                    "name": sock.name,
                    "type": sock.type,
                    "is_multi_input": getattr(sock, "is_multi_input", False),
                    "hide_value": getattr(sock, "hide_value", False),
                    "is_linked": sock.is_linked,
                }
                if hasattr(sock, "default_value"):
                    with suppress(Exception):
                        dv = sock.default_value
                        entry["default_value"] = list(dv) if hasattr(dv, "__len__") and not isinstance(dv, str) else dv
                out.append(entry)
            return out

        result = {
            "bl_idname": bl_idname,
            "label": node.bl_label,
            "instantiated_in": used_tree_type,
            "blender_version": bpy.app.version_string,
            "properties": properties,
            "inputs": describe_sockets(node.inputs),
            "outputs": describe_sockets(node.outputs),
            "applied_property_overrides": property_overrides or {},
        }
        if warnings:
            result["warnings"] = warnings
        return result
    finally:
        with suppress(Exception):
            bpy.data.node_groups.remove(tree)


def bpy_api_lookup(query: str) -> dict:
    query = (query or "").strip()
    if not query:
        return {"error": "Empty query"}
    q = query[4:] if query.startswith("bpy.") else query

    if q.startswith("ops."):
        op_parts = [p.split("(")[0] for p in q[4:].split(".") if p]
        if len(op_parts) < 2:
            return {"error": f"Incomplete operator path: bpy.{q}"}
        category, op_name = op_parts[0], op_parts[1]
        op_group = getattr(bpy.ops, category, None)
        op = getattr(op_group, op_name, None) if op_group is not None else None
        if op is None:
            return {"error": f"Unknown operator: bpy.ops.{category}.{op_name}"}
        rna = op.get_rna_type()
        return {
            "kind": "operator",
            "idname": f"bpy.ops.{category}.{op_name}",
            "blender_version": bpy.app.version_string,
            "label": rna.name,
            "description": rna.description,
            "parameters": [_describe_property(p) for p in rna.properties if p.identifier != "rna_type"],
        }

    parts = [p for p in q.split(".") if p and p != "types"]
    if not parts:
        return {"error": "Empty query"}
    type_name = parts[0]
    node_cls = getattr(bpy.types, type_name, None)
    if node_cls is None:
        matches = sorted(name for name in dir(bpy.types) if type_name.lower() in name.lower())
        return {"error": f"Unknown type: {type_name}", "did_you_mean": matches[:15]}

    if len(parts) == 1:
        return {
            "kind": "type",
            "bl_idname": type_name,
            "blender_version": bpy.app.version_string,
            "description": node_cls.bl_rna.description,
            "properties": [_describe_property(p) for p in node_cls.bl_rna.properties if p.identifier != "rna_type"],
            "functions": [
                {
                    "identifier": fn.identifier,
                    "description": fn.description,
                    "parameters": [_describe_property(p) for p in fn.parameters if not p.is_output],
                    "returns": [_describe_property(p) for p in fn.parameters if p.is_output],
                }
                for fn in node_cls.bl_rna.functions
            ],
        }

    member_name = parts[1]
    prop = node_cls.bl_rna.properties.get(member_name)
    if prop is not None:
        entry = _describe_property(prop)
        entry.update({"kind": "property", "owner_type": type_name})
        return entry
    fn = node_cls.bl_rna.functions.get(member_name)
    if fn is not None:
        return {
            "kind": "function",
            "owner_type": type_name,
            "identifier": fn.identifier,
            "description": fn.description,
            "parameters": [_describe_property(p) for p in fn.parameters if not p.is_output],
            "returns": [_describe_property(p) for p in fn.parameters if p.is_output],
        }
    available = sorted(list(node_cls.bl_rna.properties.keys()) + list(node_cls.bl_rna.functions.keys()))
    return {
        "error": f"'{type_name}' has no property or function named '{member_name}'",
        "did_you_mean": [n for n in available if member_name.lower() in n.lower()][:15],
    }
