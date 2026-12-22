"""
Armory3D Project Controller, Exporter Configuration & Haxe Trait Scaffolder for Armory MCP.

Armory3D runs natively inside standard Blender (3.6 LTS / 4.x / 5.x) and compiles scenes,
PBR materials, Logic Nodes, and Haxe (`iron.Trait`) scripts via Kha into:
  - HTML5 / WebGL (browser / static web / itch.io)
  - Krom (fast native preview)
  - Windows / Linux / macOS / Android / iOS native builds

This module provides:
  - Target & render-path validation (`ARMORY_TARGETS`, `ARMORY_RENDER_PATHS`)
  - Haxe `iron.Trait` code generation (`generate_haxe_trait`, including `breakable_shatter`)
  - Exporter specification builders for Blender's `arm_exporterlist`
  - Armory3D SDK installation & workflow guidance
"""

import re
from typing import Any, Dict, List, Optional, Tuple

ARMORY_TARGETS: Dict[str, Dict[str, str]] = {
    "html5": {
        "kha_target": "html5",
        "gapi": "webgl",
        "default_rp": "Mobile",
        "build_subdir": "build/html5",
        "description": "HTML5 / WebGL static web bundle (ideal for browsers, local HTTP servers, and itch.io).",
    },
    "krom": {
        "kha_target": "krom",
        "gapi": "opengl",
        "default_rp": "Desktop",
        "build_subdir": "build/krom",
        "description": "Krom lightweight V8/Kha runtime for instant local playtesting.",
    },
    "windows-hl": {
        "kha_target": "windows-hl",
        "gapi": "direct3d11",
        "default_rp": "Desktop",
        "build_subdir": "build/windows-hl",
        "description": "Windows HashLink native desktop build.",
    },
    "linux-hl": {
        "kha_target": "linux-hl",
        "gapi": "opengl",
        "default_rp": "Desktop",
        "build_subdir": "build/linux-hl",
        "description": "Linux HashLink native desktop build.",
    },
    "macos-hl": {
        "kha_target": "osx-hl",
        "gapi": "metal",
        "default_rp": "Desktop",
        "build_subdir": "build/osx-hl",
        "description": "macOS HashLink native build (Metal).",
    },
    "android-hl": {
        "kha_target": "android-hl",
        "gapi": "opengl",
        "default_rp": "Mobile",
        "build_subdir": "build/android-hl",
        "description": "Android native HashLink build.",
    },
    "windows": {
        "kha_target": "windows",
        "gapi": "direct3d11",
        "default_rp": "Desktop",
        "build_subdir": "build/windows",
        "description": "Windows C++ / Kinc native build.",
    },
    "linux": {
        "kha_target": "linux",
        "gapi": "opengl",
        "default_rp": "Desktop",
        "build_subdir": "build/linux",
        "description": "Linux C++ / Kinc native build.",
    },
}

ARMORY_RENDER_PATHS: Tuple[str, ...] = (
    "Desktop",
    "Mobile",
    "Forward",
    "Deferred",
    "2D",
)

HAXE_TRAIT_TEMPLATES: Tuple[str, ...] = (
    "basic",
    "rotator",
    "orbit_camera",
    "first_person",
    "breakable_shatter",
    "trigger_zone",
)


def sanitize_haxe_package(package: str = "arm") -> str:
    """Validate and normalize a Haxe dotted package name (lowercase identifiers)."""
    raw = (package or "arm").strip()
    parts = [re.sub(r"[^a-zA-Z0-9_]", "", p).lower() for p in raw.split(".") if p.strip()]
    parts = [p if p and not p[0].isdigit() else f"p_{p}" for p in parts if p]
    return ".".join(parts) if parts else "arm"


def sanitize_haxe_class_name(name: str) -> str:
    """Convert an arbitrary trait name into a valid Haxe PascalCase class identifier."""
    tokens = re.findall(r"[A-Za-z0-9]+", (name or "CustomTrait").strip())
    if not tokens:
        return "CustomTrait"
    joined = "".join(t[0].upper() + t[1:] for t in tokens)
    if joined[0].isdigit():
        joined = "T" + joined
    return joined


def normalize_armory_target(target: str = "html5") -> str:
    """Resolve friendly aliases (web, browser, win, mac) into canonical Armory target keys."""
    key = (target or "html5").strip().lower()
    aliases = {
        "web": "html5",
        "webgl": "html5",
        "browser": "html5",
        "itch": "html5",
        "win": "windows-hl",
        "win64": "windows-hl",
        "osx": "macos-hl",
        "osx-hl": "macos-hl",
        "mac": "macos-hl",
        "android": "android-hl",
    }
    key = aliases.get(key, key)
    if key not in ARMORY_TARGETS:
        raise ValueError(f"Unsupported Armory3D target '{target}'. Choose from: {', '.join(sorted(ARMORY_TARGETS))}")
    return key


def resolve_exporter_spec(
    name: Optional[str] = None,
    target: str = "html5",
    gapi: Optional[str] = None,
    render_path: Optional[str] = None,
    scene_name: Optional[str] = None,
    output_dir: Optional[str] = None,
) -> Dict[str, Any]:
    """Build a normalized Armory3D exporter configuration spec for `arm_exporterlist`."""
    canon = normalize_armory_target(target)
    meta = ARMORY_TARGETS[canon]
    return {
        "name": name or f"ArmoryMCP_{canon.upper().replace('-', '_')}",
        "target": canon,
        "kha_target": meta["kha_target"],
        "gapi": (gapi or meta["gapi"]).strip().lower(),
        "render_path": render_path or meta["default_rp"],
        "scene_name": scene_name,
        "output_dir": output_dir,
        "build_subdir": meta["build_subdir"],
        "description": meta["description"],
    }


def generate_haxe_trait(
    trait_name: str,
    template: str = "basic",
    package: str = "arm",
    options: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Generate a ready-to-compile Armory3D Haxe `iron.Trait` source file."""
    pkg = sanitize_haxe_package(package)
    cls = sanitize_haxe_class_name(trait_name)
    tpl = (template or "basic").strip().lower()
    opts = options or {}

    if tpl not in HAXE_TRAIT_TEMPLATES:
        raise ValueError(
            f"Unsupported Armory3D trait template '{template}'. Choose from: {', '.join(HAXE_TRAIT_TEMPLATES)}"
        )

    if tpl == "rotator":
        speed = float(opts.get("speed", 1.0))
        axis = str(opts.get("axis", "z")).lower()
        vec_map = {"x": "Vec4.xAxis()", "y": "Vec4.yAxis()", "z": "Vec4.zAxis()"}
        axis_expr = vec_map.get(axis, "Vec4.zAxis()")
        code = f"""package {pkg};

import iron.Trait;
import iron.math.Vec4;
import iron.system.Time;

class {cls} extends Trait {{
    @prop public var speed: Float = {speed};

    public function new() {{
        super();
        notifyOnUpdate(update);
    }}

    function update() {{
        object.transform.rotate({axis_expr}, speed * Time.delta);
    }}
}}
"""
    elif tpl == "orbit_camera":
        radius = float(opts.get("radius", 6.0))
        height = float(opts.get("height", 2.5))
        sensitivity = float(opts.get("sensitivity", 0.008))
        code = f"""package {pkg};

import iron.Trait;
import iron.math.Vec4;
import iron.system.Input;

class {cls} extends Trait {{
    @prop public var radius: Float = {radius};
    @prop public var height: Float = {height};
    @prop public var sensitivity: Float = {sensitivity};

    var yaw: Float = 0.0;
    var pitch: Float = 0.35;
    var target: Vec4 = new Vec4(0, 0, 0);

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
        var x = target.x + Math.cos(yaw) * Math.cos(pitch) * radius;
        var y = target.y + Math.sin(yaw) * Math.cos(pitch) * radius;
        var z = target.z + Math.sin(pitch) * radius + height * 0.25;
        object.transform.loc.set(x, y, z);
        object.transform.buildMatrix();
    }}
}}
"""
    elif tpl == "first_person":
        move_speed = float(opts.get("move_speed", 5.0))
        look_speed = float(opts.get("look_speed", 0.003))
        code = f"""package {pkg};

import iron.Trait;
import iron.math.Vec4;
import iron.system.Input;
import iron.system.Time;

class {cls} extends Trait {{
    @prop public var moveSpeed: Float = {move_speed};
    @prop public var lookSpeed: Float = {look_speed};

    public function new() {{
        super();
        notifyOnUpdate(update);
    }}

    function update() {{
        var kb = Input.getKeyboard();
        var mouse = Input.getMouse();
        var dt = Time.delta;

        if (mouse.down("right")) {{
            object.transform.rotate(Vec4.zAxis(), -mouse.movementX * lookSpeed);
        }}

        var dir = new Vec4();
        var fwd = object.transform.look();
        var right = object.transform.right();
        if (kb.down("w")) dir.add(fwd);
        if (kb.down("s")) dir.sub(fwd);
        if (kb.down("d")) dir.add(right);
        if (kb.down("a")) dir.sub(right);

        if (dir.length() > 0.0001) {{
            dir.normalize();
            dir.mult(moveSpeed * dt);
            object.transform.loc.add(dir);
            object.transform.buildMatrix();
        }}
    }}
}}
"""
    elif tpl == "breakable_shatter":
        shard_prefix = str(opts.get("shard_prefix", "Breakable_Crate_Shard_"))
        impulse = float(opts.get("shatter_impulse", 6.0))
        shard_life = float(opts.get("shard_life_sec", 6.0))
        code = f"""package {pkg};

import iron.Scene;
import iron.Trait;
import iron.math.Vec4;
import iron.object.Object;
import iron.system.Input;
import iron.system.Time;
#if arm_physics
import armory.trait.physics.RigidBody;
#end

/**
 * Armory MCP Armory3D Breakable Shatter Trait.
 * Swaps an intact mesh for pre-fractured rigid-body shards (`{shard_prefix}00..N`)
 * and blasts them outward with radial impulse + spin.
 * Press SPACE or call `shatter()` from another trait / Logic Node.
 */
class {cls} extends Trait {{
    @prop public var shardPrefix: String = "{shard_prefix}";
    @prop public var shatterImpulse: Float = {impulse};
    @prop public var shardLifeSeconds: Float = {shard_life};
    @prop public var triggerKey: String = "space";

    var shattered: Bool = false;
    var elapsedAfterShatter: Float = 0.0;
    var activeShards: Array<Object> = [];

    public function new() {{
        super();
        notifyOnInit(init);
        notifyOnUpdate(update);
    }}

    function init() {{
        // Hide shard templates on startup if they exist in the active scene
        for (obj in Scene.active.meshes) {{
            if (StringTools.startsWith(obj.name, shardPrefix)) {{
                obj.visible = false;
            }}
        }}
    }}

    function update() {{
        if (!shattered) {{
            var kb = Input.getKeyboard();
            if (triggerKey != "" && kb.started(triggerKey)) {{
                shatter(null);
            }}
            return;
        }}

        if (shardLifeSeconds > 0.0 && activeShards.length > 0) {{
            elapsedAfterShatter += Time.delta;
            if (elapsedAfterShatter >= shardLifeSeconds) {{
                for (shard in activeShards) {{
                    if (shard != null) shard.remove();
                }}
                activeShards = [];
            }}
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
            activeShards.push(obj);

            var pos = obj.transform.world.getLoc();
            var dir = new Vec4(
                pos.x - origin.x + (Math.random() - 0.5) * 0.4,
                pos.y - origin.y + (Math.random() - 0.5) * 0.4,
                pos.z - origin.z + 0.35
            );
            if (dir.length() < 0.05) dir.set(0, 0, 1);
            dir.normalize();
            dir.mult(shatterImpulse);

            #if arm_physics
            var rb = obj.getTrait(RigidBody);
            if (rb != null) {{
                rb.activate();
                rb.applyImpulse(dir);
                rb.applyTorque(new Vec4(
                    (Math.random() - 0.5) * shatterImpulse,
                    (Math.random() - 0.5) * shatterImpulse,
                    (Math.random() - 0.5) * shatterImpulse
                ));
            }}
            #end
        }}
    }}
}}
"""
    elif tpl == "trigger_zone":
        radius = float(opts.get("radius", 2.0))
        target_name = str(opts.get("target_name", "Camera"))
        code = f"""package {pkg};

import iron.Scene;
import iron.Trait;
import iron.math.Vec4;

class {cls} extends Trait {{
    @prop public var radius: Float = {radius};
    @prop public var targetName: String = "{target_name}";

    var inside: Bool = false;

    public function new() {{
        super();
        notifyOnUpdate(update);
    }}

    function update() {{
        var target = Scene.active.getChild(targetName);
        if (target == null) return;
        var dist = Vec4.distance(object.transform.world.getLoc(), target.transform.world.getLoc());
        var nowInside = dist <= radius;
        if (nowInside && !inside) {{
            trace("ArmoryMCP TriggerZone entered: " + object.name);
        }} else if (!nowInside && inside) {{
            trace("ArmoryMCP TriggerZone exited: " + object.name);
        }}
        inside = nowInside;
    }}
}}
"""
    else:  # basic
        code = f"""package {pkg};

import iron.Trait;

class {cls} extends Trait {{
    public function new() {{
        super();
        notifyOnInit(init);
        notifyOnUpdate(update);
    }}

    function init() {{
        trace("ArmoryMCP Armory3D trait initialized: {cls} on " + object.name);
    }}

    function update() {{
        // Per-frame Armory3D game loop hook
    }}
}}
"""

    rel_path = "/".join(["Sources", *pkg.split("."), f"{cls}.hx"])
    return {
        "package": pkg,
        "class_name": cls,
        "full_class": f"{pkg}.{cls}",
        "template": tpl,
        "relative_path": rel_path,
        "source_code": code,
    }


def get_armory_setup_guide(os_type: str = "windows") -> Dict[str, Any]:
    """Return concise offline Armory3D SDK installation & Armory MCP integration steps."""
    sdk_hint = r"C:\ArmorySDK" if os_type.lower() == "windows" else "~/ArmorySDK"
    return {
        "engine": "Armory3D (Kha + Haxe + Iron inside standard Blender)",
        "recommended_sdk_dir": sdk_hint,
        "recommended_sdk_url": "https://github.com/armory3d/armory_legacy/releases/download/26.12/Armory2612.zip",
        "helper_archives": {
            "blender_4_2_plus": "servers/armory_mcp/armory_mcp/dist/armory_mcp-1.3.0.zip",
            "blender_3_6_lts": "servers/armory_mcp/armory_mcp/dist/armory_mcp_legacy-1.3.0.zip",
        },
        "steps": [
            "1) Download Armory2612.zip from https://github.com/armory3d/armory_legacy/releases/download/26.12/Armory2612.zip (Armory targets Blender LTS 3.6/4.2/4.5; non-LTS 4.3.2 usually works via Install from Disk, with 4.2 LTS as fallback).",
            f"2) IMPORTANT: Unzip Armory2612.zip to {sdk_hint} FIRST (do not feed the whole SDK zip to Blender). Optionally set ARMORY_SDK_PATH={sdk_hint}/armsdk.",
            "3) In Blender: Edit -> Preferences -> Add-ons -> Install from Disk -> select armory.py inside the extracted SDK folder -> enable Armory and verify SDK Path.",
            "4) Also install the armory_mcp helper plugin from servers/armory_mcp/armory_mcp/dist/: armory_mcp-1.3.0.zip (Blender 4.2+ / 4.3.2) or armory_mcp_legacy-1.3.0.zip (Blender 3.6 LTS).",
            "5) Save your .blend file to a dedicated project folder BEFORE running armory_play, armory_build, or armory_publish.",
            "6) Use Armory MCP tools on port 9877: get_target_info, armory_status, armory_configure_exporter, armory_create_trait, armory_play, armory_publish.",
        ],
        "supported_targets": sorted(ARMORY_TARGETS.keys()),
        "trait_templates": list(HAXE_TRAIT_TEMPLATES),
    }
