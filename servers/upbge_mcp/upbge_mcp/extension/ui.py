# SPDX-License-Identifier: GPL-3.0-or-later
"""View3D N-panel UI, operators, and Extension Preferences for UPBGE MCP (port 9879)."""

from contextlib import suppress

try:
    import bpy
    from bpy.app.handlers import persistent
    from bpy.props import BoolProperty, EnumProperty, IntProperty, StringProperty
except ImportError:
    bpy = None

    def persistent(fn):  # type: ignore[misc]
        return fn

from . import runtime
from .server import UPBGEServer


if bpy is not None:

    def _ensure_server_running():
        if runtime.user_stopped_server or bpy.app.background:
            return None
        prefs = runtime.get_preferences()
        if prefs is not None and not getattr(prefs, "auto_start", True):
            return None
        srv = getattr(bpy.types, "upbgemcp_server", None)
        if srv is not None and srv.is_serving():
            return None
        try:
            host = runtime.resolve_bind_address()
            port = runtime.resolve_port()
            srv = UPBGEServer(host=host, port=port)
            srv.start(register_bpy_timer=True)
            bpy.types.upbgemcp_server = srv
            if getattr(bpy.context, "scene", None) is not None:
                bpy.context.scene.upbgemcp_server_running = True
        except Exception as exc:
            print(f"UPBGEMCP auto-start skipped: {exc}")
        return None

    @persistent
    def _upbgemcp_load_post(_unused):
        if hasattr(bpy.app, "timers"):
            bpy.app.timers.register(_ensure_server_running, first_interval=0.5)

    class UPBGEMCPAddonPreferences(bpy.types.AddonPreferences):
        bl_idname = __package__ or "upbge_mcp"

        bind_address: StringProperty(
            name="Bind Address",
            description="Loopback address (127.0.0.1) for local MCP or 0.0.0.0 for LAN/network clients",
            default=runtime.DEFAULT_HOST,
        )
        port: IntProperty(
            name="UPBGE MCP Port",
            description="TCP port for UPBGE bpy + 60 FPS bge (9879 co-exists with 9876 and 9877)",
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
            box.label(text="UPBGE MCP — Native bpy + 60 FPS bge Bridge", icon="LOGIC")
            box.label(text="Zero external cloud APIs • Zero telemetry • Port 9879 (Loopback or Network)")

            col = layout.column(align=True)
            col.prop(self, "bind_address")
            col.prop(self, "port")
            col.prop(self, "target_override")
            col.separator()
            col.prop(self, "auto_start")
            col.prop(self, "allow_remote_connections")
            quick_row = layout.row(align=True)
            quick_row.operator("upbgemcp.start_server", text="Listen on Loopback", icon="LOCKED")
            quick_row.operator("upbgemcp.start_network", text="Listen on Network", icon="WORLD")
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

        srv = getattr(bpy.types, "upbgemcp_server", None)
        if srv is not None and srv.is_serving():
            if srv.host == host and srv.port == port:
                return srv, False
            srv.stop()
            bpy.types.upbgemcp_server = None

        srv = UPBGEServer(host=host, port=port)
        srv.start(register_bpy_timer=True)
        bpy.types.upbgemcp_server = srv
        if getattr(context, "scene", None) is not None:
            context.scene.upbgemcp_server_running = True
        return srv, True

    class UPBGEMCP_OT_start_server(bpy.types.Operator):
        bl_idname = "upbgemcp.start_server"
        bl_label = "Listen on Loopback"
        bl_description = "Listen on loopback only (127.0.0.1) for local UPBGE MCP clients"

        def execute(self, context):
            try:
                srv, changed = _start_or_switch_server(context, runtime.DEFAULT_HOST)
                if not changed:
                    self.report({"INFO"}, f"UPBGE MCP already listening on loopback {srv.host}:{srv.port}")
                else:
                    self.report({"INFO"}, f"UPBGE MCP listening on loopback {srv.host}:{srv.port}")
                return {"FINISHED"}
            except Exception as exc:
                self.report({"ERROR"}, f"Failed to start UPBGE MCP on loopback: {exc}")
                return {"CANCELLED"}

    class UPBGEMCP_OT_start_network(bpy.types.Operator):
        bl_idname = "upbgemcp.start_network"
        bl_label = "Listen on Network"
        bl_description = "Listen on all network interfaces (0.0.0.0) so LAN/remote MCP clients can connect"

        def execute(self, context):
            try:
                srv, changed = _start_or_switch_server(context, runtime.NETWORK_HOST)
                lan_ip = runtime.detect_lan_ip(refresh=True)
                if not changed:
                    self.report({"INFO"}, f"UPBGE MCP already listening on network 0.0.0.0:{srv.port} (LAN {lan_ip}:{srv.port})")
                else:
                    self.report({"INFO"}, f"UPBGE MCP listening on network 0.0.0.0:{srv.port} (LAN {lan_ip}:{srv.port})")
                return {"FINISHED"}
            except Exception as exc:
                self.report({"ERROR"}, f"Failed to start UPBGE MCP on network: {exc}")
                return {"CANCELLED"}

    class UPBGEMCP_OT_stop_server(bpy.types.Operator):
        bl_idname = "upbgemcp.stop_server"
        bl_label = "Stop MCP Bridge"
        bl_description = "Stop the local UPBGE MCP bridge"

        def execute(self, context):
            runtime.user_stopped_server = True
            srv = getattr(bpy.types, "upbgemcp_server", None)
            if srv is not None:
                srv.stop()
                bpy.types.upbgemcp_server = None
            context.scene.upbgemcp_server_running = False
            self.report({"INFO"}, "UPBGE MCP bridge stopped")
            return {"FINISHED"}

    class UPBGEMCP_OT_attach_game_hook(bpy.types.Operator):
        bl_idname = "upbgemcp.attach_game_hook"
        bl_label = "Attach UPBGE Game Hook"
        bl_description = "Attach UPBGEGameHook to an Empty so pressing P drains port 9879 at 60 FPS"

        def execute(self, context):
            obj = bpy.data.objects.get("UPBGEMCP_GameHook")
            if obj is None:
                obj = bpy.data.objects.new("UPBGEMCP_GameHook", None)
                context.scene.collection.objects.link(obj)
            shim_name = "upbgemcp_game_hook.py"
            txt = bpy.data.texts.get(shim_name) or bpy.data.texts.new(shim_name)
            txt.clear()
            pkg = __package__ or "upbge_mcp"
            host = runtime.resolve_bind_address(context)
            port = runtime.resolve_port(context)
            txt.write(
                "from collections import OrderedDict\n"
                "import sys\n"
                "import bge\n\n"
                f"_PKG_NAME = {pkg!r}\n\n"
                "def _get_delegate_cls():\n"
                "    mod = sys.modules.get(_PKG_NAME)\n"
                "    return getattr(mod, 'UPBGEGameHook', None) if mod is not None else None\n\n"
                "class UPBGEGameHook(bge.types.KX_PythonComponent):\n"
                "    args = OrderedDict([\n"
                f"        ('host', {host!r}),\n"
                f"        ('port', {int(port)}),\n"
                "    ])\n\n"
                "    def start(self, args):\n"
                "        cls = _get_delegate_cls()\n"
                "        self._impl = cls() if cls is not None else None\n"
                "        if self._impl is not None:\n"
                "            self._impl.object = self.object\n"
                "            self._impl.start(args)\n\n"
                "    def update(self):\n"
                "        if getattr(self, '_impl', None) is not None:\n"
                "            self._impl.update()\n\n"
                "    def dispose(self):\n"
                "        if getattr(self, '_impl', None) is not None:\n"
                "            self._impl.dispose()\n"
            )
            already_attached = any(
                getattr(c, "module", "") == "upbgemcp_game_hook" and getattr(c, "name", "") == "UPBGEGameHook"
                for c in getattr(obj.game, "components", [])
            )
            if not already_attached:
                with suppress(Exception):
                    for other in bpy.context.view_layer.objects:
                        other.select_set(False)
                    bpy.context.view_layer.objects.active = obj
                    obj.select_set(True)
                    if hasattr(bpy.ops, "logic") and hasattr(bpy.ops.logic, "python_component_register"):
                        bpy.ops.logic.python_component_register(component_name="upbgemcp_game_hook.UPBGEGameHook")
            self.report({"INFO"}, "Attached UPBGEGameHook (shares port 9879 in Play mode)")
            return {"FINISHED"}

    class UPBGEMCP_PT_main(bpy.types.Panel):
        bl_label = "UPBGE MCP"
        bl_idname = "UPBGEMCP_PT_main"
        bl_space_type = "VIEW_3D"
        bl_region_type = "UI"
        bl_category = "UPBGE MCP"

        def draw(self, context):
            layout = self.layout
            scene = context.scene
            srv = getattr(bpy.types, "upbgemcp_server", None)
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
                row.operator("upbgemcp.stop_server", text="Stop", icon="CANCEL")
            else:
                row.label(text="MCP Offline", icon="PAUSE")

            btn_row = srv_box.row(align=True)
            btn_row.operator(
                "upbgemcp.start_server",
                text="Loopback",
                icon="LOCKED" if (running and not is_network) else "PLAY",
                depress=(running and not is_network),
            )
            btn_row.operator(
                "upbgemcp.start_network",
                text="Network",
                icon="WORLD",
                depress=is_network,
            )
            srv_box.prop(scene, "upbgemcp_port", text="Port")

            info_box = layout.box()
            info_box.label(text=f"Blender {profile['blender_version']}", icon="BLENDER")
            if profile["is_upbge"]:
                info_box.label(text=f"UPBGE: {profile['upbge_version'] or 'Active'}", icon="LOGIC")
            else:
                info_box.label(text="Engine: Standard Blender (Open in UPBGE for bge)", icon="INFO")
            info_box.label(text=f"Render: {profile['api_profile']['eevee_engine']}")
            info_box.prop(scene, "upbgemcp_target_override", text="Profile")

            hook_box = layout.box()
            hook_box.label(text="60 FPS Live Game Loop (bge)", icon="PLAY")
            hook_box.operator("upbgemcp.attach_game_hook", icon="HOOK")

    _CLASSES = (
        UPBGEMCPAddonPreferences,
        UPBGEMCP_OT_start_server,
        UPBGEMCP_OT_start_network,
        UPBGEMCP_OT_stop_server,
        UPBGEMCP_OT_attach_game_hook,
        UPBGEMCP_PT_main,
    )

    def register_ui():
        for cls in _CLASSES:
            bpy.utils.register_class(cls)
        bpy.types.Scene.upbgemcp_port = IntProperty(
            name="UPBGE MCP Port", default=runtime.DEFAULT_PORT, min=1024, max=65535
        )
        bpy.types.Scene.upbgemcp_server_running = BoolProperty(name="UPBGE MCP Running", default=False)
        bpy.types.Scene.upbgemcp_target_override = EnumProperty(
            name="Target Version", items=runtime.TARGET_OVERRIDE_ITEMS, default="AUTO"
        )
        if _upbgemcp_load_post not in bpy.app.handlers.load_post:
            bpy.app.handlers.load_post.append(_upbgemcp_load_post)
        if hasattr(bpy.app, "timers"):
            bpy.app.timers.register(_ensure_server_running, first_interval=0.5)

    def unregister_ui():
        with suppress(Exception):
            if _upbgemcp_load_post in bpy.app.handlers.load_post:
                bpy.app.handlers.load_post.remove(_upbgemcp_load_post)
        srv = getattr(bpy.types, "upbgemcp_server", None)
        if srv is not None:
            srv.stop()
            bpy.types.upbgemcp_server = None
        for prop in ("upbgemcp_port", "upbgemcp_server_running", "upbgemcp_target_override"):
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
