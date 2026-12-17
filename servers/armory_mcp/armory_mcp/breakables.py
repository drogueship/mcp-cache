"""
Procedural Breakable Objects Generator for Blender & Armory3D (Zero External Add-ons).

Builds game-ready destructible assets directly via pure `bpy` + `bmesh`:
  - Presets: `crate`, `glass_pane`, `pot`, `pillar`
  - Generates an intact proxy mesh (`<name>_Intact`) with breakable metadata
    (`breakable=True`, `shard_prefix`, `hp`, `shatter_impulse`)
  - Generates N watertight pre-fractured shard chunks (`<name>_Shard_00..N`)
    via binary-space-partitioning `bmesh.ops.bisect_plane(..., use_fill=True)`
    so every chunk is a closed convex/near-convex solid without requiring
    Cell Fracture to be installed or enabled
  - Target-version aware materials (Principled BSDF v1 vs v2 sockets for 3.6/4.x/5.x)
  - Configures Blender Rigid Body physics with Convex Hull bounds (read natively by
    Armory3D's Bullet/Oimo physics and glTF/FBX exporters) and optionally writes & attaches
    an Armory3D Haxe `BreakableShatter.hx` trait when a project is saved.
"""

from typing import List, Optional, Tuple

from .armory import generate_haxe_trait, sanitize_haxe_class_name

BREAKABLE_PRESETS = ("crate", "glass_pane", "pot", "pillar")


def generate_breakable_armory_trait(
    name: str = "Breakable_Crate",
    shatter_impulse: float = 6.0,
    shard_life_sec: float = 6.0,
    package: str = "arm",
) -> dict:
    """Generate the companion Armory3D Haxe shatter trait for a breakable asset."""
    safe_name = name.replace('"', "").replace("'", "")
    cls_name = sanitize_haxe_class_name(f"{safe_name}_Shatter")
    return generate_haxe_trait(
        trait_name=cls_name,
        template="breakable_shatter",
        package=package,
        options={
            "shard_prefix": f"{safe_name}_Shard_",
            "shatter_impulse": float(shatter_impulse),
            "shard_life_sec": float(shard_life_sec),
        },
    )


def generate_breakable_bpy_script(
    object_type: str = "crate",
    name: str = "Breakable_Crate",
    size: Tuple[float, float, float] = (1.0, 1.0, 1.0),
    shard_count: int = 8,
    total_mass: float = 12.0,
    hp: float = 25.0,
    shatter_impulse: float = 6.0,
    location: Optional[List[float]] = None,
    seed: int = 42,
    armory_trait: bool = True,
) -> str:
    """Return a version-aware bpy script that creates an intact breakable object + pre-fractured shards."""
    kind = (object_type or "crate").strip().lower()
    if kind not in BREAKABLE_PRESETS:
        raise ValueError(f"Unsupported breakable object_type '{object_type}'. Choose from: {', '.join(BREAKABLE_PRESETS)}")

    shards = max(2, min(int(shard_count), 32))
    loc = list(location) if location is not None else [0.0, 0.0, size[2] * 0.5]
    sx, sy, sz = float(size[0]), float(size[1]), float(size[2])
    safe_name = name.replace('"', "").replace("'", "")
    trait_spec = generate_breakable_armory_trait(name=safe_name, shatter_impulse=shatter_impulse)
    trait_rel_path = trait_spec["relative_path"]
    trait_class = trait_spec["class_name"]
    trait_source_repr = repr(trait_spec["source_code"])

    return f"""
import bpy
import bmesh
import math
import os
import random
from mathutils import Vector

rng = random.Random({int(seed)})
BASE_NAME = "{safe_name}"
KIND = "{kind}"
SIZE = ({sx}, {sy}, {sz})
SHARD_COUNT = {shards}
TOTAL_MASS = {float(total_mass)}
HP = {float(hp)}
IMPULSE = {float(shatter_impulse)}
LOC = Vector(({float(loc[0])}, {float(loc[1])}, {float(loc[2])}))
WRITE_ARMORY_TRAIT = {bool(armory_trait)}
ARMORY_TRAIT_REL_PATH = "{trait_rel_path}"
ARMORY_TRAIT_CLASS = "{trait_class}"
ARMORY_TRAIT_SOURCE = {trait_source_repr}

# Clean up any previous build with the same base name
for existing in list(bpy.data.objects):
    if existing.name == f"{{BASE_NAME}}_Intact" or existing.name.startswith(f"{{BASE_NAME}}_Shard_"):
        bpy.data.objects.remove(existing, do_unlink=True)

shard_coll_name = f"{{BASE_NAME}}_Shards"
if shard_coll_name in bpy.data.collections:
    bpy.data.collections.remove(bpy.data.collections[shard_coll_name])
shard_coll = bpy.data.collections.new(shard_coll_name)
bpy.context.scene.collection.children.link(shard_coll)

# Version-aware Principled BSDF material helper (Blender 3.x vs 4.x/5.x)
def make_material(mat_name, color, roughness, metallic=0.0, transmission=0.0):
    mat = bpy.data.materials.get(mat_name) or bpy.data.materials.new(mat_name)
    mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if transmission > 0.0:
            for sock_name in ("Transmission Weight", "Transmission"):
                if sock_name in bsdf.inputs:
                    bsdf.inputs[sock_name].default_value = transmission
                    break
    return mat

PRESET_MATS = {{
    "crate":      ((0.42, 0.27, 0.14), 0.78, 0.0, 0.0),
    "glass_pane": ((0.76, 0.90, 0.96), 0.05, 0.0, 0.92),
    "pot":        ((0.62, 0.28, 0.16), 0.55, 0.0, 0.0),
    "pillar":     ((0.52, 0.51, 0.49), 0.85, 0.0, 0.0),
}}
col, rough, met, trans = PRESET_MATS[KIND]
mat = make_material(f"{{BASE_NAME}}_Mat", col, rough, met, trans)

def build_base_bmesh():
    bm = bmesh.new()
    sx, sy, sz = SIZE
    if KIND == "glass_pane":
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(sx, max(sy * 0.06, 0.02), sz), verts=bm.verts)
    elif KIND == "pot":
        segs = 14
        profile = [
            (0.28, -0.50), (0.48, -0.22), (0.50, 0.08),
            (0.32, 0.34),  (0.38, 0.50),
        ]
        rings = []
        for r_frac, z_frac in profile:
            ring = []
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                ring.append(bm.verts.new((math.cos(a) * sx * r_frac, math.sin(a) * sy * r_frac, sz * z_frac)))
            rings.append(ring)
        for ri in range(len(rings) - 1):
            for i in range(segs):
                j = (i + 1) % segs
                bm.faces.new([rings[ri][i], rings[ri][j], rings[ri + 1][j], rings[ri + 1][i]])
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    elif KIND == "pillar":
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=sx * 0.45, radius2=sx * 0.42, depth=sz)
    else:  # crate
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    return bm

def configure_physics(obj, mass, is_shard=False):
    # Blender Rigid Body physics (used natively by Blender & Armory3D Bullet/Oimo physics)
    try:
        if bpy.context.scene.rigidbody_world is None:
            bpy.ops.rigidbody.world_add()
        bpy.context.view_layer.objects.active = obj
        bpy.ops.rigidbody.object_add(type="ACTIVE")
        if obj.rigid_body:
            obj.rigid_body.mass = max(0.05, float(mass))
            obj.rigid_body.collision_shape = "CONVEX_HULL"
            obj.rigid_body.friction = 0.65
            obj.rigid_body.restitution = 0.15 if KIND != "glass_pane" else 0.05
    except Exception:
        pass

# 1. Create Intact Proxy Object
intact_mesh = bpy.data.meshes.new(f"{{BASE_NAME}}_Intact_Mesh")
bm_intact = build_base_bmesh()
bm_intact.to_mesh(intact_mesh)
bm_intact.free()
intact_obj = bpy.data.objects.new(f"{{BASE_NAME}}_Intact", intact_mesh)
intact_obj.location = LOC
intact_obj.data.materials.append(mat)
bpy.context.scene.collection.objects.link(intact_obj)
intact_obj["breakable"] = True
intact_obj["breakable_type"] = KIND
intact_obj["shard_prefix"] = f"{{BASE_NAME}}_Shard_"
intact_obj["hp"] = HP
intact_obj["shatter_impulse"] = IMPULSE
intact_obj["armory_breakable"] = True
intact_obj["armory_trait_class"] = ARMORY_TRAIT_CLASS
configure_physics(intact_obj, TOTAL_MASS, is_shard=False)

# 2. Recursively bisect into N watertight solid shards (BSP fracture, zero add-on dependencies)
def bisect_split(bm_in):
    verts = list(bm_in.verts)
    if len(verts) < 4:
        return [bm_in]
    center = sum((v.co for v in verts), Vector((0, 0, 0))) / len(verts)
    lo = Vector((min(v.co.x for v in verts), min(v.co.y for v in verts), min(v.co.z for v in verts)))
    hi = Vector((max(v.co.x for v in verts), max(v.co.y for v in verts), max(v.co.z for v in verts)))
    span = hi - lo
    axis = [span.x, span.y, span.z]
    longest = axis.index(max(axis))
    n = Vector((rng.uniform(-0.45, 0.45), rng.uniform(-0.45, 0.45), rng.uniform(-0.45, 0.45)))
    n[longest] += 1.0
    if KIND == "glass_pane":
        n.y *= 0.15  # Keep glass cuts mostly through the thin pane
    n.normalize()
    jitter = Vector((rng.uniform(-0.12, 0.12) * span.x, rng.uniform(-0.12, 0.12) * span.y, rng.uniform(-0.12, 0.12) * span.z))
    plane_co = center + jitter

    pieces = []
    for clear_inner, clear_outer in ((False, True), (True, False)):
        bm_half = bm_in.copy()
        geom = list(bm_half.verts) + list(bm_half.edges) + list(bm_half.faces)
        bmesh.ops.bisect_plane(
            bm_half,
            geom=geom,
            dist=1e-4,
            plane_co=plane_co,
            plane_no=n,
            use_snap_center=False,
            clear_inner=clear_inner,
            clear_outer=clear_outer,
        )
        boundary_edges = [e for e in bm_half.edges if e.is_boundary]
        if boundary_edges:
            try:
                bmesh.ops.contextual_create(bm_half, geom=boundary_edges)
            except Exception:
                try:
                    bmesh.ops.holes_fill(bm_half, edges=boundary_edges, sides=0)
                except Exception:
                    pass
        if len(bm_half.verts) >= 4 and len(bm_half.faces) >= 4:
            bmesh.ops.recalc_face_normals(bm_half, faces=bm_half.faces)
            pieces.append(bm_half)
        else:
            bm_half.free()
    bm_in.free()
    return pieces

chunks = [build_base_bmesh()]
while len(chunks) < SHARD_COUNT:
    chunks.sort(key=lambda b: len(b.verts), reverse=True)
    target_bm = chunks.pop(0)
    split = bisect_split(target_bm)
    if not split:
        break
    chunks.extend(split)
    if len(split) == 1:
        break

shard_mass = TOTAL_MASS / max(len(chunks), 1)
created_shards = []
for idx, bm_chunk in enumerate(chunks):
    centroid = sum((v.co for v in bm_chunk.verts), Vector((0, 0, 0))) / len(bm_chunk.verts)
    for v in bm_chunk.verts:
        v.co -= centroid
    sname = f"{{BASE_NAME}}_Shard_{{idx:02d}}"
    smesh = bpy.data.meshes.new(f"{{sname}}_Mesh")
    bm_chunk.to_mesh(smesh)
    bm_chunk.free()
    sobj = bpy.data.objects.new(sname, smesh)
    sobj.location = LOC + centroid
    sobj.data.materials.append(mat)
    shard_coll.objects.link(sobj)
    sobj["is_shard"] = True
    sobj["parent_breakable"] = intact_obj.name
    configure_physics(sobj, shard_mass, is_shard=True)
    created_shards.append(sname)

# Hide shards collection from active viewport/render until shattered
shard_coll.hide_viewport = True
shard_coll.hide_render = True

# 3. Optional Armory3D Haxe trait scaffolding & attachment (when project is saved)
trait_written = None
if WRITE_ARMORY_TRAIT and bpy.data.filepath:
    try:
        proj_dir = os.path.dirname(bpy.data.filepath)
        trait_path = os.path.join(proj_dir, *ARMORY_TRAIT_REL_PATH.split("/"))
        os.makedirs(os.path.dirname(trait_path), exist_ok=True)
        with open(trait_path, "w", encoding="utf-8") as fh:
            fh.write(ARMORY_TRAIT_SOURCE)
        trait_written = trait_path
        if hasattr(intact_obj, "arm_traitlist"):
            existing_names = [getattr(t, "name", "") for t in intact_obj.arm_traitlist]
            if ARMORY_TRAIT_CLASS not in existing_names:
                item = intact_obj.arm_traitlist.add()
                item.type_prop = "Haxe Script"
                item.name = ARMORY_TRAIT_CLASS
                if hasattr(item, "class_name_prop"):
                    item.class_name_prop = ARMORY_TRAIT_CLASS
    except Exception:
        pass

print(f"Created breakable {{KIND}} '{{intact_obj.name}}' with {{len(created_shards)}} watertight shards in '{{shard_coll_name}}'" + (f" + Armory trait '{{trait_written}}'" if trait_written else ""))
"""
