"""
Procedural 3D Mechanical Generators (bpy + bmesh) for Will Blend.
Turns classic Wikipedia mechanical GIFs into animated Blender/UPBGE rigs
using LINEAR keyframes and CYCLES fcurve modifiers.
"""

import math


_ANIM_HELPER = """
def _set_linear_cycles(obj):
    ad = obj.animation_data
    if not ad or not ad.action:
        return
    if hasattr(ad, "action_slot"):
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
        fcs = list(cb.fcurves) if cb else []
    else:
        fcs = list(ad.action.fcurves)
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
        fc.modifiers.new("CYCLES")
"""


def generate_geneva_drive_bpy(
    slots: int = 4,
    crank_radius: float = 2.0,
    thickness: float = 0.4,
    frames: int = 120,
) -> str:
    """Generates a 3D Geneva drive (crank + drive pin + slotted wheel) with cyclic keyframes."""
    step_angle = 2.0 * math.pi / max(3, slots)
    wheel_radius = crank_radius / math.sin(step_angle / 2.0)
    center_dist = crank_radius / math.tan(step_angle / 2.0)

    return f"""import bpy
import bmesh
import math

{_ANIM_HELPER}

for name in ("Geneva_Crank", "Geneva_Pin", "Geneva_Wheel"):
    if name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)

def _make_cylinder(name, radius, depth, loc=(0, 0, 0), segs=32):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=depth)
    bm.to_mesh(mesh)
    bm.free()
    obj.location = loc
    return obj

crank = _make_cylinder("Geneva_Crank", {crank_radius * 0.85:.4f}, {thickness}, (0, 0, 0))
pin = _make_cylinder("Geneva_Pin", {crank_radius * 0.12:.4f}, {thickness * 1.4:.4f}, ({crank_radius:.4f}, 0, {thickness * 0.5:.4f}))
pin.parent = crank

wheel = _make_cylinder("Geneva_Wheel", {wheel_radius:.4f}, {thickness}, ({center_dist:.4f}, 0, {thickness * 0.6:.4f}), segs={slots * 4})

scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, {frames}

crank.rotation_euler.z = 0.0
crank.keyframe_insert("rotation_euler", index=2, frame=1)
crank.rotation_euler.z = 2.0 * math.pi
crank.keyframe_insert("rotation_euler", index=2, frame={frames})
_set_linear_cycles(crank)

# Intermittent dwell + step on the Geneva wheel
dwell_end = int({frames} * 0.7)
wheel.rotation_euler.z = 0.0
wheel.keyframe_insert("rotation_euler", index=2, frame=1)
wheel.keyframe_insert("rotation_euler", index=2, frame=dwell_end)
wheel.rotation_euler.z = {step_angle:.6f}
wheel.keyframe_insert("rotation_euler", index=2, frame={frames})
_set_linear_cycles(wheel)
"""


def generate_scotch_yoke_bpy(
    crank_radius: float = 1.5,
    yoke_width: float = 0.6,
    thickness: float = 0.4,
    frames: int = 120,
) -> str:
    """Generates a 3D Scotch yoke (rotating crank + reciprocating slotted yoke)."""
    return f"""import bpy
import bmesh
import math

{_ANIM_HELPER}

for name in ("Scotch_Crank", "Scotch_Pin", "Scotch_Yoke"):
    if name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)

def _box(name, sx, sy, sz, loc=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj.location = loc
    return obj

crank = _box("Scotch_Crank", {crank_radius * 2.0:.4f}, {yoke_width * 0.5:.4f}, {thickness}, (0, 0, 0))
pin = _box("Scotch_Pin", {yoke_width * 0.35:.4f}, {yoke_width * 0.35:.4f}, {thickness * 1.5:.4f}, ({crank_radius:.4f}, 0, {thickness * 0.5:.4f}))
pin.parent = crank
yoke = _box("Scotch_Yoke", {yoke_width:.4f}, {crank_radius * 2.4:.4f}, {thickness}, ({crank_radius:.4f}, 0, {thickness * 0.8:.4f}))

scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, {frames}

crank.rotation_euler.z = 0.0
crank.keyframe_insert("rotation_euler", index=2, frame=1)
crank.rotation_euler.z = 2.0 * math.pi
crank.keyframe_insert("rotation_euler", index=2, frame={frames})
_set_linear_cycles(crank)

for f in range(1, {frames} + 1, max(1, {frames} // 12)):
    theta = 2.0 * math.pi * (f - 1) / {frames}
    yoke.location.x = {crank_radius:.4f} * math.cos(theta)
    yoke.keyframe_insert("location", index=0, frame=f)
_set_linear_cycles(yoke)
"""


def generate_spur_gear_pair_bpy(
    teeth_a: int = 12,
    teeth_b: int = 24,
    module: float = 0.25,
    thickness: float = 0.4,
    frames: int = 120,
) -> str:
    """Generates two meshing spur gears with exact -teeth_a/teeth_b counter-rotation."""
    r_a = (teeth_a * module) / 2.0
    r_b = (teeth_b * module) / 2.0
    center_dist = r_a + r_b
    ratio = -float(teeth_a) / float(max(1, teeth_b))

    return f"""import bpy
import bmesh
import math

{_ANIM_HELPER}

for name in ("Spur_Gear_A", "Spur_Gear_B"):
    if name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)

def _gear(name, teeth, radius, depth, loc):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=teeth * 2, radius1=radius, radius2=radius, depth=depth)
    bm.to_mesh(mesh)
    bm.free()
    obj.location = loc
    return obj

gear_a = _gear("Spur_Gear_A", {teeth_a}, {r_a:.4f}, {thickness}, (0, 0, 0))
gear_b = _gear("Spur_Gear_B", {teeth_b}, {r_b:.4f}, {thickness}, ({center_dist:.4f}, 0, 0))

scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, {frames}

gear_a.rotation_euler.z = 0.0
gear_a.keyframe_insert("rotation_euler", index=2, frame=1)
gear_a.rotation_euler.z = 2.0 * math.pi
gear_a.keyframe_insert("rotation_euler", index=2, frame={frames})
_set_linear_cycles(gear_a)

gear_b.rotation_euler.z = 0.0
gear_b.keyframe_insert("rotation_euler", index=2, frame=1)
gear_b.rotation_euler.z = 2.0 * math.pi * ({ratio:.6f})
gear_b.keyframe_insert("rotation_euler", index=2, frame={frames})
_set_linear_cycles(gear_b)
"""
