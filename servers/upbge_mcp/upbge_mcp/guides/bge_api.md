---
title: UPBGE bge API & Game Authoring Reference
summary: Practical UPBGE 0.36/0.4x/0.5x reference for KX_PythonComponent, bpy scene wiring, obj.game physics, input, collisions, raycasts, playAction, HUD, audio, and offline logic testing.
---

# UPBGE `bge` API & Game Authoring Reference

Reference for writing UPBGE games (UPBGE 0.36 / 0.4x / 0.5x+) through `upbge_mcp`.

---

## 1. Writing & Attaching a `KX_PythonComponent`

A `KX_PythonComponent` is the preferred modern way to attach per-frame Python logic to a UPBGE object without building large Logic Brick graphs.

### Component Template (stored in a Blender Text datablock or `.py` next to the `.blend`)
```python
from collections import OrderedDict
import bge


class PlayerController(bge.types.KX_PythonComponent):
    # Exposed in Properties -> Object -> Components
    args = OrderedDict([
        ("Move Speed", 6.0),
        ("Turn Speed", 2.5),
    ])

    def start(self, args):
        # Called once when the scene starts or the object is spawned
        self.move_speed = float(args.get("Move Speed", 6.0))
        self.turn_speed = float(args.get("Turn Speed", 2.5))
        self.scene = self.object.scene

    def update(self):
        # Called every logic tick (60 FPS by default)
        dt = 1.0 / max(bge.logic.getLogicTicRate(), 1.0)
        kb = bge.logic.keyboard.inputs

        forward = (1.0 if kb[bge.events.WKEY].active else 0.0) - (1.0 if kb[bge.events.SKEY].active else 0.0)
        turn = (1.0 if kb[bge.events.AKEY].active else 0.0) - (1.0 if kb[bge.events.DKEY].active else 0.0)

        self.object.applyMovement((0.0, forward * self.move_speed * dt, 0.0), True)
        self.object.applyRotation((0.0, 0.0, turn * self.turn_speed * dt), True)

    def dispose(self):
        # Optional cleanup when the object ends or the scene exits
        pass
```

### Registering a Component from Editor Mode (`execute_blender_code`)
```python
import bpy

script_name = "player_controller.py"
txt = bpy.data.texts.get(script_name) or bpy.data.texts.new(script_name)
txt.clear()
txt.write(COMPONENT_SOURCE)

obj = bpy.data.objects["Player"]
bpy.context.view_layer.objects.active = obj
obj.select_set(True)

# Component path is "<module_without_.py>.<ClassName>"
bpy.ops.logic.python_component_register(component_name="player_controller.PlayerController")
```
> **Tip:** To reload updated `args` after editing a component's `args` dict, call `bpy.ops.logic.python_component_reload(index=0)`. If `bpy.ops.logic.python_component_register` needs a context, inspect its RNA first with `bpy_api_lookup("logic.python_component_register")`.
>
> **Internal Text Block Gotcha:** When UPBGE imports a component from `bpy.data.texts`, `__file__` is **not** guaranteed to be defined. Always guard with `if "__file__" in globals():` and use `bge.logic.expandPath("//")` to locate sibling `.py` modules next to the `.blend`.

### Logic Bricks Fallback (from `bpy`)
When you only need a simple Always → Python Module trigger:
```python
bpy.context.view_layer.objects.active = obj
bpy.ops.logic.sensor_add(type="ALWAYS", name="Tick")
bpy.ops.logic.controller_add(type="PYTHON", name="RunLogic")
sens = obj.game.sensors["Tick"]
sens.use_pulse_true_level = True
ctrl = obj.game.controllers["RunLogic"]
ctrl.mode = "MODULE"
ctrl.module = "game_loop.tick"
sens.link(ctrl)
```

---

## 2. Physics & Prefab Setup in Editor Mode (`obj.game`)

Configure Bullet Physics properties in Editor mode before pressing **P**:

```python
def set_game_physics(obj, ptype="DYNAMIC", mass=1.0, bounds="BOX", ghost=False):
    g = obj.game
    g.physics_type = ptype          # NO_COLLISION, STATIC, DYNAMIC, RIGID_BODY, SOFT_BODY, CHARACTER, SENSOR
    g.mass = float(mass)
    g.use_ghost = bool(ghost)       # True for trigger volumes / pickups
    g.use_collision_bounds = True
    g.collision_bounds_type = bounds  # BOX, SPHERE, CYLINDER, CAPSULE, CONVEX_HULL, TRIANGLE_MESH
```

### Spawnable Prefabs (`scene.objectsInactive` & Cross-Version Pattern)
To spawn objects dynamically with `scene.addObject(...)` across UPBGE 0.36, 0.4x, and 0.5x+:
1. Create a dedicated Blender collection (e.g. `Prefabs`) and place template meshes well below the ground (e.g. `z = -50.0`).
2. **UPBGE 0.36 warning:** Do **not** rely on `layer_collection.children["Prefabs"].exclude = True` — in UPBGE 0.36 an excluded view-layer collection may be skipped entirely instead of populating `scene.objectsInactive`. Keep the collection enabled (or use an active hidden template parked at `z = -50.0`, hidden in `start()` via `tpl.visible = False`), and resolve templates with a fallback:
   ```python
   def spawn_prefab(scene, name, ref_obj, lifetime=0.0):
       if name in scene.objectsInactive:
           inst = scene.addObject(name, ref_obj, lifetime)
       elif name in scene.objects:
           inst = scene.addObject(scene.objects[name], ref_obj, lifetime)
       else:
           return None
       inst.visible = True
       return inst
   ```

---

## 3. Input Polling (`bge.logic.keyboard`, `bge.logic.mouse`, `bge.events`)

Prefer `.inputs` (`SCA_InputEvent`) over the legacy `.events` dict:

```python
kb = bge.logic.keyboard.inputs
mouse = bge.logic.mouse.inputs

# Convenience booleans on SCA_InputEvent:
if kb[bge.events.SPACEKEY].activated:   # True ONLY on the frame pressed
    pass
if kb[bge.events.WKEY].active:          # True every frame held
    pass
if kb[bge.events.WKEY].released:        # True ONLY on the frame released
    pass

# Equivalent explicit queue check:
if bge.logic.KX_INPUT_JUST_ACTIVATED in kb[bge.events.RKEY].queue:
    bge.logic.getCurrentScene().restart()

# Mouse buttons & normalized position ((0, 0) top-left to (1, 1) bottom-right):
if mouse[bge.events.LEFTMOUSE].activated:
    mx, my = bge.logic.mouse.position
```

**Common `bge.events` constants:**
- Letters/numbers: `WKEY`, `AKEY`, `SKEY`, `DKEY`, `EKEY`, `RKEY`, `PKEY`, `ONEKEY`..`ZEROKEY`
- Navigation/control: `UPARROWKEY`, `DOWNARROWKEY`, `LEFTARROWKEY`, `RIGHTARROWKEY`, `SPACEKEY`, `RETKEY`, `ESCKEY`, `LEFTSHIFTKEY`, `LEFTCTRLKEY`
- Mouse: `LEFTMOUSE`, `RIGHTMOUSE`, `MIDDLEMOUSE`, `WHEELUPMOUSE`, `WHEELDOWNMOUSE`

> **UPBGE Launch-Key Gotcha:** Because **`P`** starts Play mode in the UPBGE viewport, `PKEY` can still read as activated on frame 1. Use `SPACEKEY` for Pause or ignore `PKEY` during the first ~15 frames. For maximum UPBGE 0.36/0.4x/0.5x safety, check `.inputs[key].activated` / `KX_INPUT_JUST_ACTIVATED in .inputs[key].queue` with a fallback to `bge.logic.keyboard.events`.

---

## 4. `KX_Scene` & `KX_GameObject` Essentials

```python
scene = bge.logic.getCurrentScene()

# Lookup & lifecycle (`CListValue` in UPBGE 0.36 supports `in` + `[]`, NOT always `.get()`)
obj = scene.objects["Player"] if "Player" in scene.objects else None
tpl = scene.objectsInactive["Bullet"] if "Bullet" in scene.objectsInactive else None
spawned = scene.addObject("Bullet", obj, 120.0)  # 120 frames lifetime
spawned.endObject()                     # Remove from scene

# Transforms (mathutils.Vector / Matrix)
obj.worldPosition = (0.0, 2.0, 1.0)
pos = obj.worldPosition.copy()
obj.applyMovement((0.0, 0.1, 0.0), True)     # local=True
obj.applyRotation((0.0, 0.0, 0.05), True)
obj.alignAxisToVect((0.0, 1.0, 0.0), 1, 1.0) # align local +Y to vector

# Physics (for DYNAMIC / RIGID_BODY)
obj.localLinearVelocity = (0.0, 8.0, 0.0)
obj.applyForce((0.0, 0.0, 50.0), False)      # global force
obj.applyImpulse(obj.worldPosition, (0.0, 5.0, 2.0), False)
obj.applyTorque((0.0, 0.0, 3.0), True)

# Custom game properties
obj["hp"] = 100
obj["team"] = "red"
hp = obj.get("hp", 0)

# Scene control
scene.restart()
bge.logic.addScene("HUD")               # Overlay scene
bge.logic.endGame()
```

---

## 5. Collisions, Raycasting & Character Controller

### Python Collision Callbacks (`collisionCallbacks`)
Register once inside `start(self, args)`:
```python
def start(self, args):
    self.object.collisionCallbacks.append(self.on_collision)

def on_collision(self, other, point, normal, points):
    # Also accepts single-argument signature: def on_collision(self, other):
    if other.get("pickup"):
        other.endObject()
        self.object["score"] = self.object.get("score", 0) + 1
```

### Raycasting
```python
start = self.object.worldPosition
end = start + self.object.getAxisVect((0.0, 1.0, 0.0)) * 20.0
hit_obj, hit_pos, hit_normal = self.object.rayCast(end, start, 20.0, "shootable")
if hit_obj:
    print("Hit:", hit_obj.name, hit_pos)
```

### Character Physics (`KX_CharacterWrapper`)
For objects with `obj.game.physics_type = "CHARACTER"`:
```python
char = bge.constraints.getCharacter(self.object)
char.maxJumps = 2
char.walkDirection = (dx, dy, 0.0)
if kb[bge.events.SPACEKEY].activated and char.onGround:
    char.jump()
```

---

## 6. Animation Playback (`playAction`)

Use `playAction` on an Armature or animated `KX_GameObject` (works seamlessly with Actions appended/linked from reference `.blend` files):

```python
arm = self.object  # or child armature object
arm.playAction(
    "WalkCycle",
    start_frame=1,
    end_frame=24,
    layer=0,
    priority=0,
    blendin=4.0,
    play_mode=bge.logic.KX_ACTION_MODE_LOOP,   # or KX_ACTION_MODE_PLAY / KX_ACTION_MODE_PING_PONG
    playback_speed=1.0,
)

if not arm.isPlayingAction(0):
    arm.playAction("Idle", 1, 30, layer=0, play_mode=bge.logic.KX_ACTION_MODE_LOOP)
```
Useful companions: `arm.stopAction(layer=0)`, `arm.getActionFrame(layer=0)`, `arm.setActionFrame(frame, layer=0)`.

---

## 7. HUD, Split-Screen Cameras & Audio

### Simple 3D / Overlay Text HUD
- Add a Blender `FONT` object (e.g. `HUD_Score`) parented to the camera or placed in an overlay scene (`bge.logic.addScene("HUD")`), then update `scene.objects["HUD_Score"].text = f"SCORE: {score}"` in `update()`.
- **Camera-parented 16:9 HUD framing:** For a `35mm` lens (`36mm` sensor width) placed at camera-local `z = -2.5`, the visible vertical range is roughly `Y ∈ [-0.72, +0.72]` (place top HUD around `Y = 0.53..0.64`, bottom status around `Y = -0.64`, and drop shadows offset by `(+0.006, -0.006, -0.004)`).

### Split-Screen Viewports (Native `KX_Camera`)
```python
w, h = bge.render.getWindowWidth(), bge.render.getWindowHeight()
cam_left = scene.objects["Cam_P1"]
cam_right = scene.objects["Cam_P2"]

cam_left.useViewport = True
cam_left.setViewport(0, 0, w // 2, h)

cam_right.useViewport = True
cam_right.setViewport(w // 2, 0, w, h)
```

### Audio (`aud`)
```python
import aud

device = aud.Device()
sound = aud.Sound(bge.logic.expandPath("//sfx/hit.wav"))
handle = device.play(sound)
handle.volume = 0.7
```

---

## 8. Persistent Global State
```python
bge.logic.globalDict["high_score"] = 420
bge.logic.saveGlobalDict()
# Later / next launch:
bge.logic.loadGlobalDict()
```

---

## 9. Fixed-Tick Game Loop & Offline Logic Testing Pattern

For deterministic mechanics (grid games like Snake, scoring, wave spawners, turn/combat rules), **separate pure logic from `bge`** so you can run a fast Python `unittest` suite before launching UPBGE:

```python
# 1) Pure Python module (zero bge imports -> testable with `python -m unittest`)
class GridGameState:
    def __init__(self, width=16, height=16):
        self.width = width
        self.height = height
        self.score = 0
        self.alive = True

    def step(self, command=None):
        # Pure deterministic state transition
        ...
```

```python
# 2) Thin UPBGE KX_PythonComponent adapter with fixed-step accumulator
from collections import OrderedDict
import bge

class GridGameComponent(bge.types.KX_PythonComponent):
    args = OrderedDict([("Tick Interval", 0.15)])

    def start(self, args):
        self.tick_interval = float(args.get("Tick Interval", 0.15))
        self.accum = 0.0
        self.pending_cmd = None
        self.state = GridGameState()

    def update(self):
        # Poll input every 60 FPS frame so taps are never missed
        kb = bge.logic.keyboard.inputs
        if kb[bge.events.WKEY].activated:
            self.pending_cmd = "UP"
        elif kb[bge.events.SKEY].activated:
            self.pending_cmd = "DOWN"

        dt = 1.0 / max(bge.logic.getLogicTicRate(), 1.0)
        self.accum += dt
        if self.accum >= self.tick_interval:
            self.accum -= self.tick_interval
            self.state.step(self.pending_cmd)
            self.pending_cmd = None
            self.sync_scene_objects()

    def sync_scene_objects(self):
        # Project self.state onto scene.objects transforms / addObject / HUD text
        ...
```
