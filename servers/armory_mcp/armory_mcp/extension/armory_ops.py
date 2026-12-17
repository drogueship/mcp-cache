# SPDX-License-Identifier: GPL-3.0-or-later
"""Native Armory3D (Kha/Haxe/Iron) exporter, lifecycle, and trait scaffolding inside Blender."""

from contextlib import suppress
import os
import re

try:
    import bpy
except ImportError:
    bpy = None

from . import runtime

ARMORY_TARGETS = {
    "html5": ("html5", "webgl", "Mobile"),
    "krom": ("krom", "opengl", "Desktop"),
    "windows-hl": ("windows-hl", "direct3d11", "Desktop"),
    "linux-hl": ("linux-hl", "opengl", "Desktop"),
    "macos-hl": ("osx-hl", "metal", "Desktop"),
    "android-hl": ("android-hl", "opengl", "Mobile"),
}

TRAIT_TEMPLATES = (
    "basic",
    "rotator",
    "orbit_camera",
    "first_person",
    "breakable_shatter",
    "trigger_zone",
)


def _sanitize_package(package: str = "arm") -> str:
    parts = [re.sub(r"[^a-zA-Z0-9_]", "", p).lower() for p in (package or "arm").split(".") if p.strip()]
    parts = [p if p and not p[0].isdigit() else f"p_{p}" for p in parts if p]
    return ".".join(parts) if parts else "arm"


def _sanitize_class(name: str) -> str:
    tokens = re.findall(r"[A-Za-z0-9]+", (name or "CustomTrait").strip())
    if not tokens:
        return "CustomTrait"
    joined = "".join(t[0].upper() + t[1:] for t in tokens)
    return ("T" + joined) if joined[0].isdigit() else joined


def render_haxe_trait_source(class_name: str, template: str = "basic", package: str = "arm") -> str:
    """Render a ready-to-compile Haxe iron.Trait source file for direct UI or MCP use."""
    pkg = _sanitize_package(package)
    cls = _sanitize_class(class_name)
    tpl = (template or "basic").strip().lower()

    if tpl == "rotator":
        return f"""package {pkg};

import iron.Trait;
import iron.math.Vec4;
import iron.system.Time;

class {cls} extends Trait {{
    @prop public var speed: Float = 1.0;

    public function new() {{
        super();
        notifyOnUpdate(update);
    }}

    function update() {{
        object.transform.rotate(Vec4.zAxis(), speed * Time.delta);
    }}
}}
"""
    if tpl == "orbit_camera":
        return f"""package {pkg};

import iron.Trait;
import iron.math.Vec4;
import iron.system.Input;

class {cls} extends Trait {{
    @prop public var radius: Float = 6.0;
    @prop public var sensitivity: Float = 0.008;

    var yaw: Float = 0.0;
    var pitch: Float = 0.35;

    public function new() {{
        super();
        notifyOnUpdate(update);
    }}

    function update() {{
        var mouse = Input.getMouse();
        if (mouse.down("left")) {{
            yaw -= mouse.movementX * sensitivity;
            pitch = Math.max(-1.2, Math.min(1.2, pitch + mouse.movementY * sensitivity));
        }}
        if (mouse.wheelDelta != 0) {{
            radius = Math.max(1.5, Math.min(40.0, radius + mouse.wheelDelta * 0.5));
        }}
        object.transform.loc.set(
            Math.cos(yaw) * Math.cos(pitch) * radius,
            Math.sin(yaw) * Math.cos(pitch) * radius,
            Math.sin(pitch) * radius
        );
        object.transform.buildMatrix();
    }}
}}
"""
    if tpl == "first_person":
        return f"""package {pkg};

import iron.Trait;
import iron.math.Vec4;
import iron.system.Input;
import iron.system.Time;

class {cls} extends Trait {{
    @prop public var moveSpeed: Float = 5.0;
    @prop public var lookSpeed: Float = 0.003;

    public function new() {{
        super();
        notifyOnUpdate(update);
    }}

    function update() {{
        var kb = Input.getKeyboard();
        var mouse = Input.getMouse();
        if (mouse.down("right")) {{
            object.transform.rotate(Vec4.zAxis(), -mouse.movementX * lookSpeed);
        }}
        var dir = new Vec4();
        if (kb.down("w")) dir.add(object.transform.look());
        if (kb.down("s")) dir.sub(object.transform.look());
        if (kb.down("d")) dir.add(object.transform.right());
        if (kb.down("a")) dir.sub(object.transform.right());
        if (dir.length() > 0.0001) {{
            dir.normalize();
            dir.mult(moveSpeed * Time.delta);
            object.transform.loc.add(dir);
            object.transform.buildMatrix();
        }}
    }}
}}
"""
    if tpl == "breakable_shatter":
        return f"""package {pkg};

import iron.Scene;
import iron.Trait;
import iron.math.Vec4;
import iron.object.Object;
import iron.system.Input;
import iron.system.Time;
#if arm_physics
import armory.trait.physics.RigidBody;
#end

class {cls} extends Trait {{
    @prop public var shardPrefix: String = "Breakable_Crate_Shard_";
    @prop public var shatterImpulse: Float = 6.0;
    @prop public var triggerKey: String = "space";

    var shattered: Bool = false;

    public function new() {{
        super();
        notifyOnInit(init);
        notifyOnUpdate(update);
    }}

    function init() {{
        for (obj in Scene.active.meshes) {{
            if (StringTools.startsWith(obj.name, shardPrefix)) obj.visible = false;
        }}
    }}

    function update() {{
        if (!shattered && triggerKey != "" && Input.getKeyboard().started(triggerKey)) {{
            shatter(null);
        }}
    }}

    public function shatter(?impactPoint: Vec4) {{
        if (shattered) return;
        shattered = true;
        var origin = impactPoint != null ? impactPoint : object.transform.world.getLoc();
        object.visible = false;
        #if arm_physics
        var intactRb = object.getTrait(RigidBody);
        if (intactRb != null) intactRb.remove();
        #end
        for (obj in Scene.active.meshes) {{
            if (!StringTools.startsWith(obj.name, shardPrefix)) continue;
            obj.visible = true;
            var pos = obj.transform.world.getLoc();
            var dir = new Vec4(pos.x - origin.x, pos.y - origin.y, pos.z - origin.z + 0.35);
            if (dir.length() < 0.05) dir.set(0, 0, 1);
            dir.normalize();
            dir.mult(shatterImpulse);
            #if arm_physics
            var rb = obj.getTrait(RigidBody);
            if (rb != null) {{
                rb.activate();
                rb.applyImpulse(dir);
            }}
            #end
        }}
    }}
}}
"""
    if tpl == "trigger_zone":
        return f"""package {pkg};

import iron.Scene;
import iron.Trait;
import iron.math.Vec4;

class {cls} extends Trait {{
    @prop public var radius: Float = 2.0;
    @prop public var targetName: String = "Camera";
    var inside: Bool = false;

    public function new() {{
        super();
        notifyOnUpdate(update);
    }}

    function update() {{
        var target = Scene.active.getChild(targetName);
        if (target == null) return;
        var nowInside = Vec4.distance(object.transform.world.getLoc(), target.transform.world.getLoc()) <= radius;
        if (nowInside != inside) {{
            trace("TriggerZone " + object.name + " inside=" + nowInside);
            inside = nowInside;
        }}
    }}
}}
"""
    return f"""package {pkg};

import iron.Trait;

class {cls} extends Trait {{
    public function new() {{
        super();
        notifyOnInit(init);
        notifyOnUpdate(update);
    }}

    function init() {{
        trace("ArmoryMCP trait initialized: {cls} on " + object.name);
    }}

    function update() {{
    }}
}}
"""


def armory_status() -> dict:
    """Inspect Armory3D installation, SDK path, exporters, Haxe traits, and publish readiness."""
    arm_live = runtime.detect_armory_live()
    blend_path = bpy.data.filepath or ""
    project_dir = os.path.dirname(blend_path) if blend_path else None

    arm_world = bpy.data.worlds.get("Arm")
    exporters = []
    if arm_world is not None and hasattr(arm_world, "arm_exporterlist"):
        for idx, exp in enumerate(arm_world.arm_exporterlist):
            exporters.append({
                "index": idx,
                "name": getattr(exp, "name", f"Exporter_{idx}"),
                "target": getattr(exp, "arm_project_target", None),
                "gapi": getattr(exp, "arm_project_gapi", None),
                "render_path": getattr(exp, "arm_project_rp", None),
                "scene": getattr(getattr(exp, "arm_project_scene", None), "name", None),
            })

    scene_traits = []
    if hasattr(bpy.context.scene, "arm_traitlist"):
        for t in bpy.context.scene.arm_traitlist:
            scene_traits.append({
                "name": getattr(t, "name", ""),
                "type": getattr(t, "type_prop", None),
                "enabled": bool(getattr(t, "enabled_prop", True)),
            })

    object_traits = {}
    for obj in bpy.context.scene.objects:
        if hasattr(obj, "arm_traitlist") and len(obj.arm_traitlist) > 0:
            object_traits[obj.name] = [
                {
                    "name": getattr(t, "name", ""),
                    "type": getattr(t, "type_prop", None),
                    "enabled": bool(getattr(t, "enabled_prop", True)),
                }
                for t in obj.arm_traitlist
            ]

    hx_files = []
    if project_dir:
        sources_dir = os.path.join(project_dir, "Sources")
        if os.path.isdir(sources_dir):
            for root, _dirs, files in os.walk(sources_dir):
                for fn in files:
                    if fn.endswith(".hx"):
                        hx_files.append(os.path.relpath(os.path.join(root, fn), project_dir))

    return {
        "armory_installed": arm_live["installed"],
        "armory_version": arm_live["version"],
        "sdk_path": arm_live["sdk_path"],
        "operators": arm_live["operators"],
        "blender_version": bpy.app.version_string,
        "blend_saved": bool(blend_path),
        "blend_filepath": blend_path or None,
        "project_dir": project_dir,
        "arm_world_present": arm_world is not None,
        "project_name": getattr(arm_world, "arm_project_name", None) if arm_world else None,
        "project_package": getattr(arm_world, "arm_project_package", None) if arm_world else None,
        "physics_engine": getattr(arm_world, "arm_physics", None) if arm_world else None,
        "exporters": exporters,
        "active_exporter_index": getattr(arm_world, "arm_exporterlist_index", None) if arm_world else None,
        "scene_traits": scene_traits,
        "object_traits": object_traits,
        "haxe_sources": sorted(hx_files),
        "ready_to_publish": bool(arm_live["installed"] and blend_path),
    }


def armory_configure_exporter(
    name: str = "ArmoryMCP_HTML5",
    target: str = "html5",
    gapi: str = None,
    render_path: str = None,
    scene_name: str = None,
) -> dict:
    """Create or update an Armory3D exporter entry in bpy.data.worlds['Arm'].arm_exporterlist."""
    arm_live = runtime.detect_armory_live()
    if not arm_live["installed"]:
        return {
            "error": "Armory3D add-on is not installed/enabled in this Blender session.",
            "hint": "Install armsdk/armory.py via Edit -> Preferences -> Add-ons and set SDK Path.",
        }
    arm_world = bpy.data.worlds.get("Arm") or bpy.data.worlds.new("Arm")
    if not hasattr(arm_world, "arm_exporterlist"):
        return {"error": "Armory world lacks arm_exporterlist property; ensure Armory3D add-on is registered."}

    kha_target, def_gapi, def_rp = ARMORY_TARGETS.get((target or "html5").lower(), (target, "webgl", "Mobile"))
    gapi = gapi or def_gapi
    render_path = render_path or def_rp

    existing = None
    existing_idx = None
    for idx, item in enumerate(arm_world.arm_exporterlist):
        if getattr(item, "name", "") == name:
            existing, existing_idx = item, idx
            break

    created = False
    if existing is None:
        existing = arm_world.arm_exporterlist.add()
        existing.name = name
        existing_idx = len(arm_world.arm_exporterlist) - 1
        created = True

    applied = {}
    for attr, val in (
        ("arm_project_target", kha_target),
        ("arm_project_gapi", gapi),
        ("arm_project_rp", render_path),
    ):
        if val is not None and hasattr(existing, attr):
            with suppress(Exception):
                setattr(existing, attr, val)
                applied[attr] = getattr(existing, attr)

    target_scene = bpy.data.scenes.get(scene_name) if scene_name else bpy.context.scene
    if target_scene is not None and hasattr(existing, "arm_project_scene"):
        with suppress(Exception):
            existing.arm_project_scene = target_scene
            applied["arm_project_scene"] = target_scene.name

    if hasattr(arm_world, "arm_exporterlist_index") and existing_idx is not None:
        arm_world.arm_exporterlist_index = existing_idx

    return {
        "created": created,
        "name": existing.name,
        "index": existing_idx,
        "applied": applied,
        "total_exporters": len(arm_world.arm_exporterlist),
    }


def armory_action(action: str = "publish", exporter_name: str = None) -> dict:
    """Invoke an Armory3D play/build/publish/clean/stop operator safely via live RNA discovery."""
    act = (action or "publish").strip().lower()
    arm_live = runtime.detect_armory_live()
    if not arm_live["installed"]:
        return {
            "error": "Armory3D add-on is not installed/enabled in this Blender session.",
            "hint": "Install armsdk/armory.py in Blender Preferences -> Add-ons.",
        }

    blend_path = bpy.data.filepath
    if act in ("play", "build", "publish") and not blend_path:
        return {
            "error": "Save the .blend file into a project folder before running Armory3D play/build/publish.",
            "hint": "Use File -> Save As to create a dedicated project directory first.",
        }

    arm_world = bpy.data.worlds.get("Arm")
    if exporter_name and arm_world is not None and hasattr(arm_world, "arm_exporterlist"):
        for idx, item in enumerate(arm_world.arm_exporterlist):
            if getattr(item, "name", "") == exporter_name:
                arm_world.arm_exporterlist_index = idx
                break

    op_candidates = {
        "play": ("play", "play_in_viewport"),
        "build": ("build_project", "build"),
        "publish": ("publish_project", "publish"),
        "clean": ("clean_project", "clean_menu", "clean"),
        "stop": ("stop", "kill_build"),
    }.get(act)
    if not op_candidates:
        return {"error": f"Unknown Armory3D action '{action}'. Use: play, build, publish, clean, stop."}

    available = set(arm_live["operators"])
    chosen_name = next((c for c in op_candidates if c in available), None)
    if not chosen_name:
        return {
            "error": f"No matching bpy.ops.arm operator found for '{act}'.",
            "available_arm_operators": sorted(available),
        }

    op = getattr(bpy.ops.arm, chosen_name)
    with runtime.script_context():
        op_result = op()

    artifacts = []
    if blend_path:
        proj_dir = os.path.dirname(blend_path)
        for entry in sorted(os.listdir(proj_dir)):
            full = os.path.join(proj_dir, entry)
            if os.path.isdir(full) and (entry == "build" or entry.startswith("build_")):
                file_count = sum(len(fs) for _, _, fs in os.walk(full))
                artifacts.append({"dir": full, "files": file_count})

    return {
        "action": act,
        "operator": f"bpy.ops.arm.{chosen_name}",
        "operator_result": list(op_result) if hasattr(op_result, "__iter__") else str(op_result),
        "exporter_name": exporter_name,
        "blend_filepath": blend_path or None,
        "build_outputs": artifacts,
    }


def armory_create_trait(
    class_name: str,
    package: str = "arm",
    source_code: str = "",
    template: str = "basic",
    target_object: str = None,
    attach_to_scene: bool = False,
    project_dir: str = None,
) -> dict:
    """Write a Haxe (.hx) Armory3D trait into Sources/<package>/<ClassName>.hx and optionally attach it."""
    base_dir = project_dir or (os.path.dirname(bpy.data.filepath) if bpy.data.filepath else None)
    if not base_dir:
        return {"error": "Save the .blend file first or supply project_dir before creating a Haxe trait."}

    pkg = _sanitize_package(package)
    cls = _sanitize_class(class_name)
    code = source_code or render_haxe_trait_source(cls, template=template, package=pkg)

    pkg_parts = pkg.split(".")
    rel_path = os.path.join("Sources", *pkg_parts, f"{cls}.hx")
    full_path = os.path.join(bpy.path.abspath(base_dir), rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as fh:
        fh.write(code)

    attached_to = None
    attach_note = None
    host = None
    if target_object:
        host = bpy.data.objects.get(target_object)
        if host is None:
            attach_note = f"Target object '{target_object}' not found; trait written to disk only."
    elif attach_to_scene:
        host = bpy.context.scene

    if host is not None:
        if hasattr(host, "arm_traitlist"):
            existing = [getattr(t, "name", "") for t in host.arm_traitlist]
            if cls not in existing:
                item = host.arm_traitlist.add()
                if hasattr(item, "type_prop"):
                    item.type_prop = "Haxe Script"
                item.name = cls
                if hasattr(item, "class_name_prop"):
                    item.class_name_prop = cls
            attached_to = host.name
        else:
            host["armory_trait_class"] = f"{pkg}.{cls}"
            attach_note = "Armory3D not active; stored trait class in custom property 'armory_trait_class'."

    return {
        "written": True,
        "path": full_path,
        "relative_path": rel_path.replace("\\", "/"),
        "class_name": cls,
        "package": pkg,
        "attached_to": attached_to,
        "note": attach_note,
    }
