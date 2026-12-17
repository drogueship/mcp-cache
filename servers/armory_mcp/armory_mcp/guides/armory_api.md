---
title: Armory3D Haxe / Iron / Kha Gameplay API Reference
summary: Practical Armory3D Haxe reference for iron.Trait lifecycle, @prop fields, input, Scene spawning, RigidBody & PhysicsWorld raycasts, animation.play, 2D HUD, audio, and offline logic testing.
---

# Armory3D Haxe / Iron / Kha Gameplay API Reference

Reference for writing Armory3D gameplay traits (`Sources/<package>/*.hx`) via `armory_mcp`.

---

## 1. `iron.Trait` Lifecycle & Inspector Properties (`@prop`)

Every Haxe script attached to a Blender object or scene extends `iron.Trait`. Register lifecycle callbacks inside the constructor (`new()`):

```haxe
package arm;

import iron.Trait;
import iron.math.Vec4;
import iron.system.Input;
import iron.system.Time;

class PlayerMover extends Trait {
    // Exposed in Blender -> Object Properties -> Armory Traits
    @prop public var moveSpeed: Float = 6.0;
    @prop public var turnSpeed: Float = 2.5;

    public function new() {
        super();

        notifyOnInit(init);
        notifyOnUpdate(update);
        // Also available: notifyOnFixedUpdate(fixedUpdate), notifyOnLateUpdate(lateUpdate),
        // notifyOnRender2D(render2D), notifyOnRemove(cleanup)
    }

    function init() {
        trace("Initialized on: " + object.name);
    }

    function update() {
        var kb = Input.getKeyboard();
        var dt = Time.delta;

        var fwd = (kb.down("w") ? 1.0 : 0.0) - (kb.down("s") ? 1.0 : 0.0);
        var turn = (kb.down("a") ? 1.0 : 0.0) - (kb.down("d") ? 1.0 : 0.0);

        if (turn != 0.0) {
            object.transform.rotate(Vec4.zAxis(), turn * turnSpeed * dt);
        }
        if (fwd != 0.0) {
            var dir = object.transform.look().normalize().mult(fwd * moveSpeed * dt);
            object.transform.loc.add(dir);
            object.transform.buildMatrix();
        }
    }
}
```

### Attaching a Custom Trait from `armory_mcp`
1. Call `armory_create_trait(trait_name="PlayerMover", template="basic", target_object="Player")` (or `attach_to_scene=True` for a scene manager trait). This creates `Sources/arm/PlayerMover.hx` and registers it in Blender's `arm_traitlist`.
2. Write your custom Haxe code into `Sources/arm/PlayerMover.hx`, then run `armory_build` or `armory_play`.

---

## 2. Input Polling (`iron.system.Input`)

```haxe
var kb = iron.system.Input.getKeyboard();
if (kb.started("space")) { /* pressed this frame */ }
if (kb.down("w"))        { /* held down */ }
if (kb.released("w"))    { /* released this frame */ }
// Arrow keys: "up", "down", "left", "right"; also "enter", "escape", "shift", "control"

var mouse = iron.system.Input.getMouse();
if (mouse.started("left")) { /* clicked this frame */ }
if (mouse.down("right"))   { /* held */ }
var dx = mouse.movementX;
var dy = mouse.movementY;
var wheel = mouse.wheelDelta;
var mx = mouse.x;
var my = mouse.y;

var pad = iron.system.Input.getGamepad(0);
if (pad != null && pad.down("a") > 0.5) { /* gamepad button */ }
```

---

## 3. Scene, Objects & Dynamic Spawning (`iron.Scene`)

```haxe
import iron.Scene;
import iron.object.Object;

var scene = Scene.active;

// Find objects by Blender name
var player: Object = scene.getChild("Player");
var cam = scene.camera;

// Spawn a copy of an existing object (e.g. prefab mesh in scene or collection)
scene.spawnObject("FoodPrefab", null, function(obj: Object) {
    obj.visible = true;
    obj.transform.loc.set(4.0, 2.0, 0.5);
    obj.transform.buildMatrix();
});

// Remove an object (and its traits/rigid body)
oldObj.remove();

// Access another trait on the same or another object
var health = player.getTrait(arm.HealthTrait);

// Switch / reload scene
Scene.setActive("MainScene", function(newScene: Object) {
    trace("Loaded scene: " + newScene.name);
});
```

### Transforms (`iron.object.Transform` & `iron.math.Vec4`)
- `object.transform.loc.set(x, y, z)` + `object.transform.buildMatrix()` — move object.
- `object.transform.scale.set(sx, sy, sz)` + `object.transform.buildMatrix()` — scale object.
- `object.transform.rotate(Vec4.zAxis(), radians)` — rotate around axis.
- `object.transform.world.getLoc()` — world-space position (`Vec4`).
- `object.transform.look()` / `right()` / `up()` — local basis vectors.

---

## 4. Physics, Collisions & Raycasting (`armory.trait.physics`)

Always guard physics imports with `#if arm_physics` so scenes without rigid bodies still compile cleanly:

```haxe
#if arm_physics
import armory.trait.physics.PhysicsWorld;
import armory.trait.physics.RigidBody;
#end

function fixedUpdate() {
    #if arm_physics
    var rb = object.getTrait(RigidBody);
    if (rb != null) {
        rb.activate();
        rb.setLinearVelocity(0.0, 5.0, 0.0);
        // Or impulses/forces:
        // rb.applyImpulse(new Vec4(0, 0, 8));
        // After manually editing object.transform.loc/rot:
        // object.transform.buildMatrix();
        // rb.syncTransform();
    }

    // Contact checks
    var contacts = PhysicsWorld.active.getContacts(rb);
    if (contacts != null) {
        for (otherRb in contacts) {
            if (otherRb.object.name == "Pickup") {
                otherRb.object.remove();
            }
        }
    }

    // Raycast
    var from = object.transform.world.getLoc();
    var to = from.clone().add(new Vec4(0, 20, 0));
    var hit = PhysicsWorld.active.rayCast(from, to);
    if (hit != null) {
        trace("Hit " + hit.rb.object.name + " at " + hit.pos);
    }
    #end
}
```
> **Physics tip:** Use `notifyOnFixedUpdate(...)` for physics velocities, impulses, and raycasts so behavior stays deterministic across frame rates.

---

## 5. Animation Playback (`object.animation`)

Works directly with Actions authored in Blender or appended from reference `.blend` files:

```haxe
if (object.animation != null) {
    // play(actionName, ?onComplete, blendTime = 0.2, speed = 1.0, loop = true)
    object.animation.play("WalkCycle", null, 0.2, 1.0, true);
}

// One-shot animation returning to Idle when done:
if (object.animation != null) {
    object.animation.play("Jump", function() {
        object.animation.play("Idle", null, 0.15, 1.0, true);
    }, 0.1, 1.0, false);
}
```
- Note: On a skinned character, `animation` lives on the **Armature** (or its child `MeshObject` depending on export). Check `object.getParentArmature(object.name)` or attach the trait to the armature and inspect `object.animation` vs `child.animation`.

---

## 6. 2D HUD (`notifyOnRender2D`) & Audio (`iron.system.Audio`)

### 2D Overlay HUD (Kha `g2`)
```haxe
import kha.Color;
import kha.graphics2.Graphics;

// Inside new():
notifyOnRender2D(render2D);

function render2D(g: Graphics) {
    g.color = Color.fromValue(0xFFD4A024); // Mustard Yellow
    g.fillRect(16, 16, 200, 32);
    // For text, load a bundled font via iron.data.Data.getFont("font.ttf", ...)
    // and set g.font = myFont; g.fontSize = 24; g.drawString("SCORE: 100", 24, 20);
}
```
- For rich menus/panels, Armory also bundles **Zui** (`zui.Zui`, `zui.Id`).

### Audio
```haxe
import iron.data.Data;
import iron.system.Audio;

Data.getSound("hit.wav", function(sound: kha.Sound) {
    Audio.play(sound, false, false); // loop=false, stream=false
});
```
*(Place `.wav`/`.ogg` files in `<project_dir>/Bundled/` so Kha packages them.)*

---

## 7. Split-Screen & Retro Rendering (Interstate '76)
- Pair `get_guide("style_interstate76")` with `armory_configure_exporter(target="html5", render_path="Mobile")` and disable Bloom, SSAO, SSR, and Filmic tonemapping on the Armory render path.
- For 2-way/3-way grindhouse split panels or kinetic typography overlays, draw hard-edged frames and rotated text inside `notifyOnRender2D(g: Graphics)`.

---

## 8. Fixed-Step Game Loop & Offline Haxe Logic Testing

Just like `upbge_mcp`, separate **pure game rules** from `iron.*` so logic tests run instantaneously without rebuilding the full Kha bundle:

```haxe
// Sources/arm/logic/SnakeLogic.hx  (ZERO iron.* / kha.* imports -> runnable via `haxe --interp`)
package arm.logic;

class SnakeLogic {
    public var width: Int;
    public var height: Int;
    public var score: Int = 0;
    public var alive: Bool = true;

    public function new(w: Int = 16, h: Int = 16) {
        this.width = w;
        this.height = h;
    }

    public function step(dir: String): Void {
        // Pure deterministic grid step
    }
}
```

Run a standalone Haxe logic test via the Haxe compiler bundled inside `armsdk` (or system `haxe`):
```bash
haxe -cp Sources -main arm.logic.SnakeLogicTest --interp
```
Then wrap `SnakeLogic` inside a thin `iron.Trait` (`Sources/arm/SnakeController.hx`) that accumulates `Time.delta`, calls `logic.step(pendingDir)`, and moves/spawns `iron.object.Object` segments in `Scene.active`.
