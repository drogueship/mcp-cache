---
title: Rigging & Animation (UPBGE)
summary: Building armatures from Python in Editor mode, bone-parented mechanical rigs, Rigify caveats for UPBGE, skinning/weights, keyframing Actions, and playing them in bge.
---

# Rigging & Animation (UPBGE)

Rigging, skinning, and Action keyframing are authored in **Editor mode (`bpy`)** via `execute_blender_code`—you do **not** need a pre-rigged source `.blend`. Once authored, the rig plays at 60 FPS in **Play mode (`bge`)** via `playAction(...)`.

## Before rigging

- Apply scale and rotation (`scale == (1, 1, 1)`), place the mesh at the origin on the ground (`min_z == 0`), and keep consistent forward facing (`+Y` for UPBGE/Interstate '76 scenes, or `-Y` if matching Blender's Rigify metarig default).
- Merge duplicate vertices (`bmesh.ops.remove_doubles`) and remove loose parts. Disconnected mesh islands make automatic bone-heat weighting fail.
- Characters skin best in A-pose or T-pose with a slight bend at elbows and knees.

## Simple or game-ready rigs from scratch

Build deform bones directly in Edit Mode—this works in every UPBGE version (0.36 / 0.4x / 0.5x+) and even under `UPBGE_MCP_SAFE_MODE=1`:

```python
import bpy

arm_data = bpy.data.armatures.new("HeroRig")
rig = bpy.data.objects.new("HeroRig", arm_data)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)

bpy.ops.object.mode_set(mode="EDIT")
root = arm_data.edit_bones.new("root")
root.head = (0.0, 0.0, 0.0)
root.tail = (0.0, 0.0, 0.3)

spine = arm_data.edit_bones.new("spine")
spine.head = (0.0, 0.0, 0.8)
spine.tail = (0.0, 0.0, 1.4)
spine.parent = root

arm_l = arm_data.edit_bones.new("upper_arm.L")
arm_l.head = (0.2, 0.0, 1.35)
arm_l.tail = (0.6, 0.0, 1.1)
arm_l.parent = spine
bpy.ops.object.mode_set(mode="OBJECT")
```

## Mechanical / rigid rigs (no skinning needed)

Doors, turrets, wheels, pistons, and blocky robots usually look better and run faster with **bone parenting** instead of mesh deformation:

```python
part.parent = rig
part.parent_type = "BONE"
part.parent_bone = "turret"
```

Rigid bone parenting never produces collapsed joints or weight-bleed artifacts.

## Humanoids: Rigify (with UPBGE runtime caveats)

```python
import addon_utils
import bpy

addon_utils.enable("rigify", default_set=True)   # ships with Blender/UPBGE
bpy.ops.object.armature_human_metarig_add()      # needs a 3D viewport override
metarig = bpy.context.active_object
```

1. Align metarig `edit_bones` to the mesh joints and verify with `look(mode="angles", shading="xray", views=["front", "right"])`.
2. With the metarig active, run `bpy.ops.pose.rigify_generate()` and skin to the generated rig (not the metarig).
3. **UPBGE runtime caveat:** UPBGE's `bge` runtime evaluates deform bones and standard keyframed Actions reliably, but complex Rigify Python drivers/constraints can break or be ignored in Play mode. Either use a simple custom deform skeleton for game characters, or bake Rigify control animations down to `DEF-*` deform bones (`bpy.ops.nla.bake(..., visual_keying=True, clear_constraints=True)`).
4. **Safe Mode note:** `UPBGE_MCP_SAFE_MODE=1` blocks `import addon_utils` and `driver_add`. Build manual `bpy` armatures when safe mode is enabled.

## Skinning & weights

### Automatic weights
Select the mesh, make the armature active, then parent with automatic weights:

```python
bpy.ops.object.select_all(action="DESELECT")
mesh_obj.select_set(True)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
```

If Blender reports *"Bone Heat Weighting: failed to find solution for one or more bones"*:
- Merge vertices by distance and remove interior/non-manifold faces, then retry.
- Scale both mesh and armature up 10x, skin, then scale back down and apply scale.
- Or skin a voxel-remeshed copy and transfer weights back via a Data Transfer modifier (vertex groups, nearest face interpolated).

### Procedural / low-poly vertex groups (deterministic fallback)
For low-poly procedural characters, assigning vertex groups directly in Python avoids heat-weighting failures completely:

```python
mod = mesh_obj.modifiers.new("Armature", "ARMATURE")
mod.object = rig
mesh_obj.parent = rig

vg = mesh_obj.vertex_groups.new(name="spine")
vg.add([v.index for v in mesh_obj.data.vertices if v.co.z >= 0.7], 1.0, "REPLACE")
```

## Keyframing Actions & playing them in UPBGE

Author Actions on `pose.bones` in Editor mode:

```python
rig.animation_data_create()
action = bpy.data.actions.new("Hero_Walk")
rig.animation_data.action = action

pb = rig.pose.bones["upper_arm.L"]
pb.rotation_mode = "XYZ"

pb.rotation_euler.x = -0.5
pb.keyframe_insert("rotation_euler", frame=1)
pb.rotation_euler.x = 0.5
pb.keyframe_insert("rotation_euler", frame=12)
pb.rotation_euler.x = -0.5
pb.keyframe_insert("rotation_euler", frame=24)
```

> **Blender 4.4+ / UPBGE 0.5x fcurves note:** If inspecting or modifying fcurves directly (e.g. setting `LINEAR` interpolation), check `hasattr(ad, "action_slot")` and use `bpy_extras.anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves` instead of `ad.action.fcurves`.

### Physics pairing in UPBGE (`obj.game`)
Never put `DYNAMIC` or `RIGID_BODY` collision directly on a deforming skinned mesh—Bullet Physics uses the un-deformed mesh bounds and can fight the armature:
- Put `CHARACTER` or `DYNAMIC` physics (`collision_bounds_type = "CAPSULE"` or `"BOX"`) on a parent collision proxy (or the root armature).
- Set the skinned child mesh to `mesh_obj.game.physics_type = "NO_COLLISION"`.

### Playing Actions at 60 FPS (`bge`)
In your `KX_PythonComponent` (see `get_guide("bge_api")` Section 6):

```python
arm = self.object  # or child armature KX_GameObject
arm.playAction(
    "Hero_Walk",
    start_frame=1,
    end_frame=24,
    layer=0,
    priority=0,
    blendin=4.0,
    play_mode=bge.logic.KX_ACTION_MODE_LOOP,
)
```

## Verify before pressing P

1. Run `get_scene_info(fields=["weights"], query="Hero")` — verify unweighted vertices and deform bones without vertex groups are both zero.
2. Inspect bone alignment through the mesh with `look(mode="angles", target=["Hero"], shading="xray", views=["front", "right"])`.
3. Scrub key poses with `look(mode="camera", frame=1)` and `look(mode="camera", frame=12)` to check elbows, shoulders, knees, and hips for collapsing or stretching.
4. Reset test poses (`for pb in rig.pose.bones: pb.matrix_basis.identity()`) before saving if you posed bones without keying them.
