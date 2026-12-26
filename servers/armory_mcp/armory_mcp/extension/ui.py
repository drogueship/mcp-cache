# SPDX-License-Identifier: GPL-3.0-or-later
"""View3D N-panel UI, operators, scene settings, and Extension Preferences for Armory MCP (port 9877)."""

from contextlib import suppress
import os

try:
    import bpy
    from bpy.app.handlers import persistent
    from bpy.props import (
        BoolProperty,
        EnumProperty,
        IntProperty,
        PointerProperty,
        StringProperty,
    )
except ImportError:
    bpy = None

    def persistent(fn):  # type: ignore[misc]
        return fn

from . import armory_ops, export_ops, runtime
from .server import ArmoryMCPServer

EXPORT_PRESET_ITEMS = [
    ("armory", "Armory3D (GLB)", "GLB with Y-up, animations, skins, morphs, and custom properties"),
    ("web_glb", "WebGL Draco (GLB)", "Draco-compressed GLB optimized for WebGL / HTML5 / itch.io"),
    ("godot", "Godot 4 (GLB)", "GLB configured for Godot 4 import"),
    ("unity", "Unity (FBX)", "FBX with FBX_SCALE_UNITS, baked space transform, and embedded textures"),
    ("unreal", "Unreal Engine (FBX)", "FBX with FACE smoothing, no leaf bones, and embedded textures"),
    ("3d_print", "3D Print / CAD (STL)", "Binary STL with modifiers applied and scene units preserved"),
    ("usd_asset", "Apple AR / USD (USDZ)", "USDZ with preview surface materials and animations"),
    ("archive_blend", "Packed Archive (.blend)", "Self-contained .blend copy with packed external textures"),
    ("raw", "Custom Format", "Choose any supported export format directly"),
]

EXPORT_FORMAT_ITEMS = [
    ("glb", "GLB (.glb)", "Binary glTF 2.0"),
    ("gltf", "glTF Separate (.gltf)", "glTF 2.0 with separate bin and textures"),
    ("gltf_embedded", "glTF Embedded (.gltf)", "Single embedded JSON glTF 2.0"),
    ("fbx", "FBX (.fbx)", "Autodesk FBX"),
    ("obj", "OBJ (.obj)", "Wavefront OBJ + MTL"),
    ("stl", "STL (.stl)", "Stereolithography"),
    ("usd", "USD (.usd)", "Universal Scene Description"),
    ("usdz", "USDZ (.usdz)", "Packaged Apple AR / USD"),
    ("abc", "Alembic (.abc)", "Alembic geometry cache"),
    ("ply", "PLY (.ply)", "Polygon File Format"),
    ("blend", "Packed .blend", "Self-contained packed Blender copy"),
]

ARMORY_TARGET_ITEMS = [
    ("html5", "HTML5 / WebGL", "Static web bundle (browsers / itch.io)"),
    ("krom", "Krom Preview", "Fast local native preview window"),
    ("windows-hl", "Windows (HashLink)", "Windows native desktop executable"),
    ("linux-hl", "Linux (HashLink)", "Linux native desktop executable"),
    ("macos-hl", "macOS (HashLink)", "macOS Metal native build"),
    ("android-hl", "Android (HashLink)", "Android mobile build"),
]

TRAIT_TEMPLATE_ITEMS = [
    ("basic", "Basic Trait", "Minimal iron.Trait with init and update hooks"),
    ("rotator", "Rotator", "Continuous turntable / axis rotation"),
    ("orbit_camera", "Orbit Camera", "Interactive mouse-drag & zoom inspection camera"),
    ("first_person", "First Person", "WASD + right-click mouse look controller"),
    ("breakable_shatter", "Breakable Shatter", "Swap intact mesh for rigid-body shards with impulse"),
    ("trigger_zone", "Trigger Zone", "Proximity enter/exit zone detector"),
]


if bpy is not None:

    def _ensure_server_running():
        if runtime.user_stopped_server or bpy.app.background:
            return None
        prefs = runtime.get_preferences()
        if prefs is not None and not getattr(prefs, "auto_start", True):
            return None
        srv = getattr(bpy.types, "armorymcp_server", None)
        if srv is not None and srv.is_serving():
            return None
        try:
            host = runtime.resolve_bind_address()
            port = runtime.resolve_port()
            srv = ArmoryMCPServer(host=host, port=port)
            srv.start(register_bpy_timer=True)
            bpy.types.armorymcp_server = srv
            if getattr(bpy.context, "scene", None) is not None:
                bpy.context.scene.armorymcp_server_running = True
        except Exception as exc:
            print(f"ArmoryMCP auto-start skipped: {exc}")
        return None

    @persistent
    def _armorymcp_load_post(_unused):
        if hasattr(bpy.app, "timers"):
            bpy.app.timers.register(_ensure_server_running, first_interval=0.5)

    class ArmoryMCPSceneSettings(bpy.types.PropertyGroup):
        export_preset: EnumProperty(name="Preset", items=EXPORT_PRESET_ITEMS, default="armory")
        export_format: EnumProperty(name="Format", items=EXPORT_FORMAT_ITEMS, default="glb")
        export_dir: StringProperty(
            name="Output Dir",
            description="Target directory for Quick Export and Batch Export",
            default="//exports",
            subtype="DIR_PATH",
        )
        export_selection_only: BoolProperty(name="Selection Only", default=False)
        export_apply_modifiers: BoolProperty(name="Apply Modifiers", default=True)
        export_center_origin: BoolProperty(name="Center Origin", default=False)
        export_draco: BoolProperty(name="Draco", default=False)
        export_by_collection: BoolProperty(name="By Collection", default=False)
        last_validation_status: StringProperty(name="Last Validation", default="")
        last_validation_detail: StringProperty(name="Validation Detail", default="")

        armory_target: EnumProperty(name="Target", items=ARMORY_TARGET_ITEMS, default="html5")
        trait_name: StringProperty(name="Class", default="SpinTrait")
        trait_package: StringProperty(name="Package", default="arm")
        trait_template: EnumProperty(name="Template", items=TRAIT_TEMPLATE_ITEMS, default="rotator")

    class ArmoryMCPAddonPreferences(bpy.types.AddonPreferences):
        bl_idname = __package__ or "armory_mcp"

        bind_address: StringProperty(
            name="Bind Address",
            description="Loopback address (127.0.0.1) for local MCP or 0.0.0.0 for LAN/network clients",
            default=runtime.DEFAULT_HOST,
        )
        port: IntProperty(
            name="MCP Port",
            description="TCP port for Armory MCP (9877 co-exists with blender-mcp 9876 and upbge_mcp 9879)",
            default=runtime.DEFAULT_PORT,
            min=1024,
            max=65535,
        )
        allow_remote_connections: BoolProperty(
            name="Allow Remote Connections",
            description="Permit binding non-loopback addresses (also requires Blender 'Allow Online Access')",
            default=False,
        )
        auto_start: BoolProperty(name="Auto-Start Local Server", default=True)
        target_override: EnumProperty(
            name="Target Version Profile",
            items=runtime.TARGET_OVERRIDE_ITEMS,
            default="AUTO",
        )

        def draw(self, context):
            layout = self.layout
            box = layout.box()
            box.label(text="Armory MCP — Armory3D Pipeline & Multi-Format Export Extension", icon="PLUGIN")
            box.label(text="Zero external cloud APIs • Zero telemetry • Port 9877 (Loopback or Network)")

            col = layout.column(align=True)
            col.prop(self, "bind_address")
            col.prop(self, "port")
            col.prop(self, "target_override")
            col.separator()
            col.prop(self, "auto_start")
            col.prop(self, "allow_remote_connections")
            quick_row = layout.row(align=True)
            quick_row.operator("armorymcp.start_server", text="Listen on Loopback", icon="LOCKED")
            quick_row.operator("armorymcp.start_network", text="Listen on Network", icon="WORLD")
            if self.allow_remote_connections and hasattr(bpy.app, "online_access") and not bpy.app.online_access:
                warn = layout.box()
                warn.label(text="Blender 'Allow Online Access' is OFF — remote binds will be refused.", icon="ERROR")

    def _start_or_switch_server(context, target_host: str):
        runtime.user_stopped_server = False
        port = runtime.resolve_port(context)
        host = runtime.resolve_bind_address(context, requested_host=target_host)

        prefs = runtime.get_preferences(context)
        if prefs is not None:
            with suppress(Exception):
                prefs.bind_address = host
                prefs.allow_remote_connections = (host != runtime.DEFAULT_HOST)

        srv = getattr(bpy.types, "armorymcp_server", None)
        if srv is not None and srv.is_serving():
            if srv.host == host and srv.port == port:
                return srv, False
            srv.stop()
            bpy.types.armorymcp_server = None

        srv = ArmoryMCPServer(host=host, port=port)
        srv.start(register_bpy_timer=True)
        bpy.types.armorymcp_server = srv
        if getattr(context, "scene", None) is not None:
            context.scene.armorymcp_server_running = True
        return srv, True

    class ARMORYMCP_OT_start_server(bpy.types.Operator):
        bl_idname = "armorymcp.start_server"
        bl_label = "Listen on Loopback"
        bl_description = "Listen on loopback only (127.0.0.1) for local Armory MCP clients"

        def execute(self, context):
            try:
                srv, changed = _start_or_switch_server(context, runtime.DEFAULT_HOST)
                if not changed:
                    self.report({"INFO"}, f"Armory MCP already listening on loopback {srv.host}:{srv.port}")
                else:
                    self.report({"INFO"}, f"Armory MCP listening on loopback {srv.host}:{srv.port}")
                return {"FINISHED"}
            except Exception as exc:
                self.report({"ERROR"}, f"Failed to start Armory MCP on loopback: {exc}")
                return {"CANCELLED"}

    class ARMORYMCP_OT_start_network(bpy.types.Operator):
        bl_idname = "armorymcp.start_network"
        bl_label = "Listen on Network"
        bl_description = "Listen on all network interfaces (0.0.0.0) so LAN/remote MCP clients can connect"

        def execute(self, context):
            try:
                srv, changed = _start_or_switch_server(context, runtime.NETWORK_HOST)
                lan_ip = runtime.detect_lan_ip(refresh=True)
                if not changed:
                    self.report({"INFO"}, f"Armory MCP already listening on network 0.0.0.0:{srv.port} (LAN {lan_ip}:{srv.port})")
                else:
                    self.report({"INFO"}, f"Armory MCP listening on network 0.0.0.0:{srv.port} (LAN {lan_ip}:{srv.port})")
                return {"FINISHED"}
            except Exception as exc:
                self.report({"ERROR"}, f"Failed to start Armory MCP on network: {exc}")
                return {"CANCELLED"}

    class ARMORYMCP_OT_stop_server(bpy.types.Operator):
        bl_idname = "armorymcp.stop_server"
        bl_label = "Stop MCP Bridge"
        bl_description = "Stop the local Armory MCP bridge"

        def execute(self, context):
            runtime.user_stopped_server = True
            srv = getattr(bpy.types, "armorymcp_server", None)
            if srv is not None:
                srv.stop()
                bpy.types.armorymcp_server = None
            context.scene.armorymcp_server_running = False
            self.report({"INFO"}, "Armory MCP bridge stopped")
            return {"FINISHED"}

    class ARMORYMCP_OT_validate_export(bpy.types.Operator):
        bl_idname = "armorymcp.validate_export"
        bl_label = "Validate"
        bl_description = "Run non-destructive pre-flight checks (scale, UVs, textures, poly count)"

        def execute(self, context):
            cfg = context.scene.armorymcp
            fmt = cfg.export_format if cfg.export_preset == "raw" else export_ops.PRESETS[cfg.export_preset]["format"]
            res = export_ops.validate_export(
                format=fmt,
                selection_only=cfg.export_selection_only,
                preset=cfg.export_preset,
                apply_modifiers=cfg.export_apply_modifiers,
            )
            if res["ready"] and not res["warnings"]:
                cfg.last_validation_status = f"READY ({res['mesh_count']} meshes, {res['total_polygons']} polys)"
                cfg.last_validation_detail = "No issues found."
                self.report({"INFO"}, cfg.last_validation_status)
            elif res["ready"]:
                cfg.last_validation_status = f"READY WITH {len(res['warnings'])} WARNING(S)"
                cfg.last_validation_detail = res["warnings"][0]
                self.report({"WARNING"}, f"{cfg.last_validation_status}: {cfg.last_validation_detail}")
            else:
                cfg.last_validation_status = f"BLOCKED ({len(res['errors'])} error(s))"
                cfg.last_validation_detail = res["errors"][0]
                self.report({"ERROR"}, f"{cfg.last_validation_status}: {cfg.last_validation_detail}")
            return {"FINISHED"}

    class ARMORYMCP_OT_quick_export(bpy.types.Operator):
        bl_idname = "armorymcp.quick_export"
        bl_label = "Export"
        bl_description = "Export scene or selection using the selected Armory MCP preset"

        def execute(self, context):
            cfg = context.scene.armorymcp
            out_dir = bpy.path.abspath(cfg.export_dir) if cfg.export_dir else ""
            if not out_dir or out_dir.startswith("//"):
                import tempfile
                out_dir = os.path.join(tempfile.gettempdir(), "armorymcp_exports")
            fmt = cfg.export_format if cfg.export_preset == "raw" else export_ops.PRESETS[cfg.export_preset]["format"]
            stem = export_ops.safe_stem(context.scene.name or "scene")
            out_path = os.path.join(out_dir, stem + export_ops.FORMAT_EXTENSIONS.get(fmt, f".{fmt}"))

            res = export_ops.export_scene(
                filepath=out_path,
                format=fmt,
                selection_only=cfg.export_selection_only,
                apply_modifiers=cfg.export_apply_modifiers,
                preset=cfg.export_preset,
                draco=cfg.export_draco or None,
                center_origin=cfg.export_center_origin,
            )
            if "error" in res:
                self.report({"ERROR"}, res["error"])
                return {"CANCELLED"}
            self.report({"INFO"}, f"Exported {res['format'].upper()} ({res['bytes']} bytes) -> {res['path']}")
            return {"FINISHED"}

    class ARMORYMCP_OT_batch_export(bpy.types.Operator):
        bl_idname = "armorymcp.batch_export"
        bl_label = "Batch"
        bl_description = "Batch export each root object or collection into Output Dir + export_manifest.json"

        def execute(self, context):
            cfg = context.scene.armorymcp
            out_dir = bpy.path.abspath(cfg.export_dir) if cfg.export_dir else ""
            if not out_dir or out_dir.startswith("//"):
                import tempfile
                out_dir = os.path.join(tempfile.gettempdir(), "armorymcp_batch")
            fmt = cfg.export_format if cfg.export_preset == "raw" else export_ops.PRESETS[cfg.export_preset]["format"]
            res = export_ops.export_batch(
                output_dir=out_dir,
                format=fmt,
                by_collection=cfg.export_by_collection,
                apply_modifiers=cfg.export_apply_modifiers,
                preset=cfg.export_preset,
                draco=cfg.export_draco or None,
                center_origin=cfg.export_center_origin,
            )
            if "error" in res:
                self.report({"ERROR"}, res["error"])
                return {"CANCELLED"}
            self.report({"INFO"}, f"Batch exported {res['exported_count']} asset(s) to {res['output_dir']}")
            return {"FINISHED"}

    class ARMORYMCP_OT_armory_configure_exporter(bpy.types.Operator):
        bl_idname = "armorymcp.armory_configure_exporter"
        bl_label = "Configure Exporter"
        bl_description = "Add or update the selected target in Armory3D's arm_exporterlist"

        def execute(self, context):
            cfg = context.scene.armorymcp
            target = cfg.armory_target
            res = armory_ops.armory_configure_exporter(
                name=f"ArmoryMCP_{target.upper().replace('-', '_')}",
                target=target,
            )
            if "error" in res:
                self.report({"ERROR"}, res["error"])
                return {"CANCELLED"}
            self.report({"INFO"}, f"Configured Armory3D exporter '{res['name']}' ({target})")
            return {"FINISHED"}

    class ARMORYMCP_OT_armory_action(bpy.types.Operator):
        bl_idname = "armorymcp.armory_action"
        bl_label = "Run Armory3D Action"
        bl_description = "Invoke an Armory3D play, build, publish, or clean action"

        action: StringProperty(default="play")

        def execute(self, context):
            res = armory_ops.armory_action(action=self.action)
            if "error" in res:
                self.report({"ERROR"}, res["error"])
                return {"CANCELLED"}
            self.report({"INFO"}, f"Armory3D {self.action} finished ({res.get('operator')})")
            return {"FINISHED"}

    class ARMORYMCP_OT_armory_create_trait(bpy.types.Operator):
        bl_idname = "armorymcp.armory_create_trait"
        bl_label = "Create & Attach Haxe Trait"
        bl_description = "Scaffold a Haxe iron.Trait (.hx) into Sources/ and attach it to the active object"

        def execute(self, context):
            cfg = context.scene.armorymcp
            active = getattr(context, "active_object", None)
            res = armory_ops.armory_create_trait(
                class_name=cfg.trait_name,
                package=cfg.trait_package,
                template=cfg.trait_template,
                target_object=active.name if active else None,
                attach_to_scene=(active is None),
            )
            if "error" in res:
                self.report({"ERROR"}, res["error"])
                return {"CANCELLED"}
            self.report({"INFO"}, f"Created trait {res['relative_path']}")
            return {"FINISHED"}

    class ARMORYMCP_PT_main(bpy.types.Panel):
        bl_label = "Armory MCP"
        bl_idname = "ARMORYMCP_PT_main"
        bl_space_type = "VIEW_3D"
        bl_region_type = "UI"
        bl_category = "Armory MCP"

        def draw(self, context):
            layout = self.layout
            scene = context.scene
            srv = getattr(bpy.types, "armorymcp_server", None)
            running = srv is not None and srv.is_serving()
            profile = runtime.detect_target_profile(runtime.resolve_target_override(context))

            srv_box = layout.box()
            is_network = running and srv.host != runtime.DEFAULT_HOST
            row = srv_box.row(align=True)
            if running:
                if is_network:
                    lan_ip = runtime.detect_lan_ip()
                    row.label(text=f"Network {lan_ip}:{srv.port}", icon="WORLD")
                else:
                    row.label(text=f"Loopback {srv.host}:{srv.port}", icon="CHECKMARK")
                row.operator("armorymcp.stop_server", text="Stop", icon="CANCEL")
            else:
                row.label(text="MCP Offline", icon="PAUSE")

            btn_row = srv_box.row(align=True)
            btn_row.operator(
                "armorymcp.start_server",
                text="Loopback",
                icon="LOCKED" if (running and not is_network) else "PLAY",
                depress=(running and not is_network),
            )
            btn_row.operator(
                "armorymcp.start_network",
                text="Network",
                icon="WORLD",
                depress=is_network,
            )
            srv_box.prop(scene, "armorymcp_port", text="Port")

            info_box = layout.box()
            info_box.label(text=f"Blender {profile['blender_version']}", icon="BLENDER")
            if profile["is_armory"]:
                info_box.label(text=f"Armory3D: {profile['armory_version'] or 'Active'}", icon="PLAY")
            else:
                info_box.label(text="Armory3D: Install armsdk/armory.py", icon="WORLD")
            info_box.label(text=f"Render: {profile['api_profile']['eevee_engine']}")
            info_box.prop(scene, "armorymcp_target_override", text="Profile")

    class ARMORYMCP_PT_export(bpy.types.Panel):
        bl_label = "Export Pipeline"
        bl_idname = "ARMORYMCP_PT_export"
        bl_parent_id = "ARMORYMCP_PT_main"
        bl_space_type = "VIEW_3D"
        bl_region_type = "UI"
        bl_category = "Armory MCP"

        def draw(self, context):
            layout = self.layout
            cfg = context.scene.armorymcp

            layout.prop(cfg, "export_preset")
            if cfg.export_preset == "raw":
                layout.prop(cfg, "export_format")
            layout.prop(cfg, "export_dir")

            grid = layout.grid_flow(columns=2, even_columns=True, align=True)
            grid.prop(cfg, "export_selection_only")
            grid.prop(cfg, "export_apply_modifiers")
            grid.prop(cfg, "export_center_origin")
            grid.prop(cfg, "export_draco")
            layout.prop(cfg, "export_by_collection")

            row = layout.row(align=True)
            row.operator("armorymcp.validate_export", icon="CHECKMARK")
            row.operator("armorymcp.quick_export", icon="EXPORT")
            row.operator("armorymcp.batch_export", icon="DOCUMENTS")

            if cfg.last_validation_status:
                vbox = layout.box()
                vbox.label(text=cfg.last_validation_status, icon="INFO")
                if cfg.last_validation_detail:
                    vbox.label(text=cfg.last_validation_detail[:56])

    class ARMORYMCP_PT_engine(bpy.types.Panel):
        bl_label = "Armory3D Engine"
        bl_idname = "ARMORYMCP_PT_engine"
        bl_parent_id = "ARMORYMCP_PT_main"
        bl_space_type = "VIEW_3D"
        bl_region_type = "UI"
        bl_category = "Armory MCP"

        def draw(self, context):
            layout = self.layout
            cfg = context.scene.armorymcp
            profile = runtime.detect_target_profile(runtime.resolve_target_override(context))

            arm_box = layout.box()
            arm_box.label(
                text="Armory3D Active" if profile["is_armory"] else "Armory3D (Install armsdk/armory.py)",
                icon="PLAY" if profile["is_armory"] else "INFO",
            )
            arm_box.prop(cfg, "armory_target")
            arm_box.operator("armorymcp.armory_configure_exporter", icon="PREFERENCES")

            act_row = arm_box.row(align=True)
            act_row.enabled = bool(profile["is_armory"])
            op_play = act_row.operator("armorymcp.armory_action", text="Play", icon="PLAY")
            op_play.action = "play"
            op_build = act_row.operator("armorymcp.armory_action", text="Build", icon="MOD_BUILD")
            op_build.action = "build"
            op_pub = act_row.operator("armorymcp.armory_action", text="Publish", icon="EXPORT")
            op_pub.action = "publish"

            tr_box = layout.box()
            tr_box.label(text="Haxe Trait Scaffolder (Sources/)", icon="FILE_SCRIPT")
            tr_box.prop(cfg, "trait_name")
            tr_box.prop(cfg, "trait_package")
            tr_box.prop(cfg, "trait_template")
            tr_box.operator("armorymcp.armory_create_trait", icon="ADD")

    _CLASSES = (
        ArmoryMCPSceneSettings,
        ArmoryMCPAddonPreferences,
        ARMORYMCP_OT_start_server,
        ARMORYMCP_OT_start_network,
        ARMORYMCP_OT_stop_server,
        ARMORYMCP_OT_validate_export,
        ARMORYMCP_OT_quick_export,
        ARMORYMCP_OT_batch_export,
        ARMORYMCP_OT_armory_configure_exporter,
        ARMORYMCP_OT_armory_action,
        ARMORYMCP_OT_armory_create_trait,
        ARMORYMCP_PT_main,
        ARMORYMCP_PT_export,
        ARMORYMCP_PT_engine,
    )

    def register_ui():
        for cls in _CLASSES:
            bpy.utils.register_class(cls)
        bpy.types.Scene.armorymcp = PointerProperty(type=ArmoryMCPSceneSettings)
        bpy.types.Scene.armorymcp_port = IntProperty(
            name="Armory MCP Port", default=runtime.DEFAULT_PORT, min=1024, max=65535
        )
        bpy.types.Scene.armorymcp_server_running = BoolProperty(name="Armory MCP Running", default=False)
        bpy.types.Scene.armorymcp_target_override = EnumProperty(
            name="Target Version", items=runtime.TARGET_OVERRIDE_ITEMS, default="AUTO"
        )
        if _armorymcp_load_post not in bpy.app.handlers.load_post:
            bpy.app.handlers.load_post.append(_armorymcp_load_post)
        if hasattr(bpy.app, "timers"):
            bpy.app.timers.register(_ensure_server_running, first_interval=0.5)

    def unregister_ui():
        with suppress(Exception):
            if _armorymcp_load_post in bpy.app.handlers.load_post:
                bpy.app.handlers.load_post.remove(_armorymcp_load_post)
        srv = getattr(bpy.types, "armorymcp_server", None)
        if srv is not None:
            srv.stop()
            bpy.types.armorymcp_server = None
        for prop in ("armorymcp", "armorymcp_port", "armorymcp_server_running", "armorymcp_target_override"):
            if hasattr(bpy.types.Scene, prop):
                delattr(bpy.types.Scene, prop)
        for cls in reversed(_CLASSES):
            with suppress(Exception):
                bpy.utils.unregister_class(cls)
else:
    def register_ui():
        pass

    def unregister_ui():
        pass
