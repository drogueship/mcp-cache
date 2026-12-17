"""
Blender 3D Picture Frame Generator (via bpy API / mcp-for-blender socket).
Generates a 3D picture frame by taking 2D profile dimensions and extruding
vertically and horizontally with mitered joints and depth bevels.
"""
import json
import socket
from typing import Dict, Any, Tuple


def generate_frame_bpy_script(
    outer_width: float = 8.0,
    outer_height: float = 10.0,
    border_thickness: float = 1.0,
    frame_depth: float = 0.5,
    rabbet_depth: float = 0.2,
    frame_name: str = "Santa_Picture_Frame"
) -> str:
    """
    Generates a pure Blender Python (bpy) script that constructs a 3D Picture Frame.
    Steps:
      1. Creates 2D outer rectangle and 2D inner cutout (horizontal & vertical profile).
      2. Extrudes vertically in Z to give frame thickness.
      3. Adds bevel modifier for realistic decorative frame moulding.
      4. Assigns material and adds to scene collection.
    """
    inner_width = outer_width - (border_thickness * 2)
    inner_height = outer_height - (border_thickness * 2)

    script = f"""
import bpy
import bmesh

# Clean up existing frame if present
if "{frame_name}" in bpy.data.objects:
    bpy.data.objects.remove(bpy.data.objects["{frame_name}"], do_unlink=True)

# 1. Create a new mesh & object
mesh = bpy.data.meshes.new("{frame_name}_Mesh")
obj = bpy.data.objects.new("{frame_name}", mesh)
bpy.context.collection.objects.link(obj)

bm = bmesh.new()

# Outer dimensions
ow, oh = {outer_width} / 2.0, {outer_height} / 2.0
# Inner cutout dimensions
iw, ih = {inner_width} / 2.0, {inner_height} / 2.0
depth = {frame_depth}

# 2. Define vertices for 4 border quadrants (Top, Bottom, Left, Right)
# Outer 4 vertices (Z = 0)
v_out = [
    bm.verts.new((-ow, -oh, 0)),
    bm.verts.new(( ow, -oh, 0)),
    bm.verts.new(( ow,  oh, 0)),
    bm.verts.new((-ow,  oh, 0))
]

# Inner 4 cutout vertices (Z = 0)
v_in = [
    bm.verts.new((-iw, -ih, 0)),
    bm.verts.new(( iw, -ih, 0)),
    bm.verts.new(( iw,  ih, 0)),
    bm.verts.new((-iw,  ih, 0))
]

# 3. Create 4 faces joining inner and outer borders (Horizontal & Vertical extrusions)
faces = [
    bm.faces.new([v_out[0], v_out[1], v_in[1], v_in[0]]),  # Bottom border
    bm.faces.new([v_out[1], v_out[2], v_in[2], v_in[1]]),  # Right border
    bm.faces.new([v_out[2], v_out[3], v_in[3], v_in[2]]),  # Top border
    bm.faces.new([v_out[3], v_out[0], v_in[0], v_in[3]]),  # Left border
]

# 4. Extrude all faces upwards along Z axis (Vertical depth extrusion)
extruded = bmesh.ops.extrude_face_region(bm, geom=faces)
verts_to_move = [v for v in extruded['geom'] if isinstance(v, bmesh.types.BMVert)]
bmesh.ops.translate(bm, vec=(0, 0, depth), verts=verts_to_move)

bm.to_mesh(mesh)
bm.free()

# 5. Add Bevel Modifier for ornate frame moulding
bevel = obj.modifiers.new(name="Bevel", type='BEVEL')
bevel.width = {rabbet_depth}
bevel.segments = 3

print("🎅 Generated 3D Picture Frame: '{frame_name}' ({outer_width}x{outer_height}) with depth {frame_depth}")
"""
    return script


class BlenderBridge:
    def __init__(self, host: str = "127.0.0.1", port: int = 9877):
        self.host = host
        self.port = port

    def send_to_blender(self, bpy_script: str) -> Dict[str, Any]:
        """
        Sends python script over Will Blend's unified TCP socket bridge (default port 9877).
        """
        try:
            with socket.create_connection((self.host, self.port), timeout=5) as s:
                payload = json.dumps({"type": "execute_code", "params": {"code": bpy_script}}) + "\n"
                s.sendall(payload.encode("utf-8"))
                resp = s.recv(4096).decode("utf-8")
                return {"success": True, "response": resp}
        except ConnectionRefusedError:
            return {
                "success": False,
                "error": f"Blender socket not running on {self.host}:{self.port}. Open Blender and start the MCP addon."
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def create_picture_frame(self, width: float = 8.0, height: float = 10.0, border: float = 1.0, depth: float = 0.5) -> Dict[str, Any]:
        """Convenience method to generate and push frame to Blender."""
        script = generate_frame_bpy_script(
            outer_width=width,
            outer_height=height,
            border_thickness=border,
            frame_depth=depth
        )
        return self.send_to_blender(script)
