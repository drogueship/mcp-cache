# Watchface & App Tutorials

_Sections: 44_

---

# Tutorials

Source: https://developer.repebble.com/tutorials/

### Build a Watchface

Learn how to create your first watchface. This tutorial will cover basic Pebble concepts, and is the recommended starting point for new developers.

[Build with JS (Alloy)](https://developer.repebble.com/tutorials/alloy-watchface-tutorial/)[Build with C](https://developer.repebble.com/tutorials/watchface-tutorial/)

### Learn C with Pebble

A community driven, open source textbook that teaches the fundamentals of C through the scope of Pebble application development.

[Read the Book](https://pebble.gitbooks.io/learning-c-with-pebble/content/)

### Go Beyond

If you're looking to take the next step with your Pebble development, we encourage you to checkout the following resources:

- [Advanced Tutorials](https://developer.repebble.com/tutorials/advanced/)
- [Create and Publish a Pebble Packages](https://developer.repebble.com/guides/pebble-packages/creating-packages.md)
- [Integrate Pebble Packages into your project](https://developer.repebble.com/guides/pebble-packages/using-packages.md)
- [Integrate with Pebble Health](https://developer.repebble.com/guides/events-and-services/health.md)
- [Use Pebble Dictation Service](https://developer.repebble.com/guides/events-and-services/dictation.md)
- [Create Configuration Pages](https://developer.repebble.com/guides/user-interfaces/app-configuration.md)
- [Build an Android Companion Apps](https://developer.repebble.com/guides/communication/using-pebblekit-android.md)
- [Build an iOS Companion Apps](https://developer.repebble.com/guides/communication/using-pebblekit-ios.md)


---


---

# Your First Watchface

Source: https://developer.repebble.com/tutorials/watchface-tutorial/part1/


---

# Your First Watchface

This page contains some instructions that are different if you're using CloudPebble or if you're using the SDK locally on your computer.

Select whether you're using CloudPebble or the SDK below to show the relevant instructions!

[![](https://developer.repebble.com/assets/images/sdk/cloud.svg)
#### CloudPebble
](javascript:void();)[![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg)
#### SDK
](javascript:void();)

![](https://developer.repebble.com/assets/images/sdk/cloud.svg) Showing instructions for CloudPebble. [Not using CloudPebble?](javascript:%20void();)

![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg) Showing instructions for the SDK. [Using CloudPebble?](javascript:%20void();)

> The complete source code for this tutorial is [available on GitHub](https://github.com/coredevices/c-watchface-tutorial).

In this tutorial series we will build a fully-featured digital watchface from scratch using Pebble's C API. By the end you will have a watchface with weather support, user configuration, and more. But first, we need to start with the basics.

When we are done with this first part, you should have a working watchface that looks something like this:

#### aplite

#### basalt

#### chalk

#### diorite

#### emery

#### gabbro

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part1~aplite.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part1~basalt.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part1~chalk.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part1~diorite.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part1~emery.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part1~gabbro.png)

> The screenshots above show the watchface on each Pebble platform. **Aplite** is the original Pebble and Pebble Steel, **Basalt** is the Pebble Time, **Chalk** is the Pebble Time Round, **Diorite** is the Pebble 2, **Emery** is the Pebble Time 2, **Flint** is Pebble 2 Duo, and **Gabbro** is the Pebble Round 2.
> 
> Each platform has different screen dimensions and color capabilities, so it is good practice to test your watchface on all of them.
> 
> **Note** : Flint is not pictured because it is basically identical to Diorite, except for some extra features that we won't be using in this tutorial.

## Creating a New Project

Go to [CloudPebble](https://cloudpebble.repebble.com/) and click **Create** to start a new project. Choose **C** as the project type, name it "watchface", and select the **Empty project** template. Then go to **Settings** on the left and set **App Kind** to **Watchface**.

Before we begin, make sure you have the Pebble SDK installed. If you haven't done this yet, head over to the [download page](https://developer.repebble.com/sdk.md) to get set up.

Once you are ready, navigate to a directory of your choosing and create a new project:

```
$ pebble new-project --simple watchface
```

The `--simple` flag gives us a clean starting point without any sample code.

Open `package.json` in the project root and set the `watchapp` object to indicate this is a watchface:

```
"watchapp": {"watchface": true}
```

The key difference between a watchface and a watchapp is that watchfaces serve as the default display on the watch. The Up and Down buttons are reserved for the Pebble timeline, so they are not available for custom behavior.

Set an `author` of your choosing, and we are ready to write some code!

## The App Structure

Every Pebble C app follows the same basic structure. Click **Add New** next to **Source Files** in the left sidebar to create a new C file, or open the existing `main.c`. Start with the required include and three core functions:

Every Pebble C app follows the same basic structure. Open `src/c/main.c` and start with the required include and three core functions:

```
#include \<pebble.h\>static void init() {}static void deinit() {}int main(void) {init();app\_event\_loop();deinit();}
```

`main()` is the entry point. It calls `init()` to set things up, `app_event_loop()` to let the watchface wait for system events, and `deinit()` to clean up when the app exits.

## Creating a Window

Every Pebble app needs at least one [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window"). Declare a static pointer at the top of the file, below `#include`:

```
static Window \*s\_main\_window;
```

> We prefix static variables with `s_` as a naming convention to indicate they are file-scoped.

We also need two handler functions that the system will call when the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") is being loaded and unloaded. Create these above `init()`:

```
static void main\_window\_load(Window \*window) {}static void main\_window\_unload(Window \*window) {}
```

Now fill in `init()` to create the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window"), assign the handlers, set a background color, and push it onto the window stack:

```
static void init() {// Create main Window element and assign to pointers\_main\_window = window\_create();// Set the background colorwindow\_set\_background\_color(s\_main\_window, GColorBlack);// Set handlers to manage the elements inside the Windowwindow\_set\_window\_handlers(s\_main\_window, (WindowHandlers) {.load = main\_window\_load,.unload = main\_window\_unload});// Show the Window on the watch, with animated=truewindow\_stack\_push(s\_main\_window, true);}
```

Every `_create()` call must be matched with a `_destroy()` call to free memory. Add this to `deinit()`:

```
static void deinit() {// Destroy Windowwindow\_destroy(s\_main\_window);}
```

If you click the **play** button on the right side of the toolbar now, your project will compile and install on the emulator. You will see a black screen. Not very exciting yet, but it confirms everything is working!

If you run `pebble build && pebble install` now, you will see a black screen. Not very exciting yet, but it confirms everything is working!

## Displaying the Time

To show the time, we will use a [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer"). Declare it below the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") pointer:

```
static TextLayer \*s\_time\_layer;
```

Create the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") inside `main_window_load()`. We use [`PBL_IF_ROUND_ELSE()`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#PBL_IF_ROUND_ELSE "PBL\_IF\_ROUND\_ELSE") to position the layer differently on round vs rectangular displays:

```
static void main\_window\_load(Window \*window) {// Get information about the WindowLayer \*window\_layer = window\_get\_root\_layer(window);GRect bounds = layer\_get\_bounds(window\_layer);// Create the time TextLayers\_time\_layer = text\_layer\_create(GRect(0, PBL\_IF\_ROUND\_ELSE(58, 52), bounds.size.w, 50));text\_layer\_set\_background\_color(s\_time\_layer, GColorClear);text\_layer\_set\_text\_color(s\_time\_layer, GColorWhite);text\_layer\_set\_font(s\_time\_layer, fonts\_get\_system\_font(FONT\_KEY\_BITHAM\_42\_BOLD));text\_layer\_set\_text\_alignment(s\_time\_layer, GTextAlignmentCenter);// Add it as a child layer to the Window's root layerlayer\_add\_child(window\_layer, text\_layer\_get\_layer(s\_time\_layer));}
```

And destroy it in `main_window_unload()`:

```
static void main\_window\_unload(Window \*window) {text\_layer\_destroy(s\_time\_layer);}
```

The [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") is in place, but it has no text yet. We need the [`TickTimerService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md "TickTimerService") to get the current time.

## Using the TickTimerService

The [`TickTimerService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md "TickTimerService") calls a function whenever the time changes. Create a handler above `main_window_load()` matching the required signature:

```
static void tick\_handler(struct tm \*tick\_time, TimeUnits units\_changed) {update\_time();}
```

This calls `update_time()`, which we will create next. The function uses `strftime()` to format the current time into a buffer. The buffer is declared `static` so it persists across calls - the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") only stores a pointer to the text, not a copy:

```
static void update\_time() {// Get a tm structuretime\_t temp = time(NULL);struct tm \*tick\_time = localtime(&temp);// Write the current hours and minutes into a bufferstatic char s\_time\_buffer[8];strftime(s\_time\_buffer, sizeof(s\_time\_buffer), clock\_is\_24h\_style() ?"%H:%M" : "%I:%M", tick\_time);// Display this time on the TextLayertext\_layer\_set\_text(s\_time\_layer, s\_time\_buffer);}
```

`clock_is_24h_style()` respects the user's preference for 12-hour or 24-hour format.

Register the tick handler and display the initial time in `init()`, after pushing the window:

```
// Make sure the time is displayed from the startupdate\_time();// Register with TickTimerServicetick\_timer\_service\_subscribe(MINUTE\_UNIT, tick\_handler);
```

`MINUTE_UNIT` means we get a callback every minute. You could use `SECOND_UNIT` for a seconds display, but that costs extra battery.

Click the **play** button to compile and install - you should now see the current time!

Build and install - you should now see the current time!

## Adding the Date

Let's add a second [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") for the date. Declare it at the top:

```
static TextLayer \*s\_date\_layer;
```

Create it in `main_window_load()`, after the time layer:

```
// Create the date TextLayers\_date\_layer = text\_layer\_create(GRect(0, PBL\_IF\_ROUND\_ELSE(110, 104), bounds.size.w, 30));text\_layer\_set\_background\_color(s\_date\_layer, GColorClear);text\_layer\_set\_text\_color(s\_date\_layer, GColorWhite);text\_layer\_set\_font(s\_date\_layer, fonts\_get\_system\_font(FONT\_KEY\_GOTHIC\_24\_BOLD));text\_layer\_set\_text\_alignment(s\_date\_layer, GTextAlignmentCenter);// Add to Windowlayer\_add\_child(window\_layer, text\_layer\_get\_layer(s\_date\_layer));
```

Destroy it in `main_window_unload()`:

```
text\_layer\_destroy(s\_date\_layer);
```

Update `update_time()` to also set the date. Add this after the time formatting:

```
// Write the current date into a bufferstatic char s\_date\_buffer[16];strftime(s\_date\_buffer, sizeof(s\_date\_buffer), "%a %b %d", tick\_time);// Display the datetext\_layer\_set\_text(s\_date\_layer, s\_date\_buffer);
```

The format string `"%a %b %d"` produces output like "Mon Jan 01". See the [strftime documentation](http://www.cplusplus.com/reference/ctime/strftime/) for all available format specifiers.

## Conclusion

That is the basic process for creating a Pebble watchface! To recap, we:

1. Created a new Pebble project configured as a watchface.
2. Set up the basic app structure with `init()`, `deinit()`, and `main()`.
3. Created a [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") with load/unload handlers.
4. Added a [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") to display the time.
5. Subscribed to the [`TickTimerService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md "TickTimerService") to keep the time updated.
6. Added a second [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") for the date.

If you have problems with your code, check it against [the source code for this part](https://github.com/coredevices/c-watchface-tutorial/tree/main/part1).

## What's Next?

The design is functional but plain. In the next part we will spice things up by adding a custom font to give the watchface some personality.

[Go to Part 2 →](https://developer.repebble.com/tutorials/watchface-tutorial/part2.md)


---


---

# Customizing Your Watchface

Source: https://developer.repebble.com/tutorials/watchface-tutorial/part2/


---

# Customizing Your Watchface

This page contains some instructions that are different if you're using CloudPebble or if you're using the SDK locally on your computer.

Select whether you're using CloudPebble or the SDK below to show the relevant instructions!

[![](https://developer.repebble.com/assets/images/sdk/cloud.svg)
#### CloudPebble
](javascript:void();)[![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg)
#### SDK
](javascript:void();)

![](https://developer.repebble.com/assets/images/sdk/cloud.svg) Showing instructions for CloudPebble. [Not using CloudPebble?](javascript:%20void();)

![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg) Showing instructions for the SDK. [Using CloudPebble?](javascript:%20void();)

In the previous part we created a basic watchface that displays the time and date using system fonts. It works, but it looks like every other watchface out there. Let's fix that by adding a custom font.

By the end of this part, your watchface will look something like this:

#### aplite

#### basalt

#### chalk

#### diorite

#### emery

#### gabbro

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part2~aplite.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part2~basalt.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part2~chalk.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part2~diorite.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part2~emery.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part2~gabbro.png)

## How Resources Work

App resources - fonts, images, and other data files - are managed through the **Resources** section in the left sidebar. Click **Add New** next to Resources to upload files and configure their type and identifier.

App resources - fonts, images, and other data files - are managed through the `media` array in `package.json`. Each entry specifies the resource type, a name to reference it in code, and the path to the file.

All resource files must be placed inside the `resources/` directory of your project.

## Adding a Custom Font

A custom font must be a [TrueType](http://en.wikipedia.org/wiki/TrueType) font in the `.ttf` file format. For this tutorial we will use [Jersey 10](https://fonts.google.com/specimen/Jersey+10) from Google Fonts, but you can use any `.ttf` font you like.

In CloudPebble, click **Add New** next to **Resources** in the left sidebar. Upload your `.ttf` font file, set the **Resource Type** to **TrueType Font** , and set the **Identifier** to `FONT_JERSEY_56`. Then add the same font file again with the identifier `FONT_JERSEY_24`. We register the same font twice at different sizes - one large size for the time, and a smaller one for the date.

Place your font file in `resources/fonts/` and add entries to the `media` array in `package.json`. We will register the same font twice at different sizes - one large size for the time, and a smaller one for the date:

```
"resources": {"media": [{"type": "font","name": "FONT\_JERSEY\_56","file": "fonts/Jersey10-Regular.ttf","compatibility": "2.7"},{"type": "font","name": "FONT\_JERSEY\_24","file": "fonts/Jersey10-Regular.ttf","compatibility": "2.7"}]}
```

The `name` field becomes a constant you can reference in C code, prefixed with `RESOURCE_ID_`. The number at the end of the name (56, 24) is just part of the name you chose - it serves as a reminder of the intended font size.

## Loading Custom Fonts in C

Back in `main.c`, declare two [`GFont`](https://developer.repebble.com/docs/c/Graphics/Fonts.md#GFont "GFont") variables at the top of the file to hold our loaded fonts:

```
static GFont s\_time\_font;static GFont s\_date\_font;
```

Load them in `main_window_load()` using [`fonts_load_custom_font()`](https://developer.repebble.com/docs/c/Graphics/Fonts.md#fonts_load_custom_font "fonts\_load\_custom\_font") and [`resource_get_handle()`](https://developer.repebble.com/docs/c/Foundation/Resources.md#resource_get_handle "resource\_get\_handle"):

```
// Load custom fontss\_time\_font = fonts\_load\_custom\_font(resource\_get\_handle(RESOURCE\_ID\_FONT\_JERSEY\_56));s\_date\_font = fonts\_load\_custom\_font(resource\_get\_handle(RESOURCE\_ID\_FONT\_JERSEY\_24));
```

## Centering the Layout

While we're here, let's properly center the time and date on screen. The date starts 56 pixels below the time and its layer is 30 pixels tall, giving us a total block height. We center the block by subtracting half its height from the screen center:

```
// Center the time + date block verticallyint date\_height = 30;int block\_height = 56 + date\_height;int time\_y = (bounds.size.h / 2) - (block\_height / 2) - 10;int date\_y = time\_y + 56;
```

Notice the `- 10` offset at the end of the `time_y` calculation. Custom fonts often include internal padding (ascent space above the tallest glyph) that shifts the rendered text lower than the calculated position. Subtracting a small offset compensates for this and keeps the block visually centered on screen. You may need to adjust this value depending on the font you choose.

Use `time_y` and `date_y` in the [`text_layer_create()`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md#text_layer_create "text\_layer\_create") calls instead of the old [`PBL_IF_ROUND_ELSE()`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#PBL_IF_ROUND_ELSE "PBL\_IF\_ROUND\_ELSE") values:

```
s\_time\_layer = text\_layer\_create(GRect(0, time\_y, bounds.size.w, 60));
```

Now replace the system font calls with our custom fonts. Change the [`text_layer_set_font()`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md#text_layer_set_font "text\_layer\_set\_font") calls for both layers:

```
// For the time layer (was FONT\_KEY\_BITHAM\_42\_BOLD)text\_layer\_set\_font(s\_time\_layer, s\_time\_font);// For the date layer (was FONT\_KEY\_GOTHIC\_24\_BOLD)text\_layer\_set\_font(s\_date\_layer, s\_date\_font);
```

## Cleaning Up

Custom fonts must be unloaded when no longer needed. Add the cleanup calls to `main_window_unload()`, after destroying the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer")s:

```
// Unload custom fontsfonts\_unload\_custom\_font(s\_time\_font);fonts\_unload\_custom\_font(s\_date\_font);
```

> Always destroy layers before unloading the fonts they use. The layer may try to access the font during destruction.

Click the **play** button to compile and install. You should see your watchface now uses the custom font, giving it a much more distinctive look.

Compile and install with `pebble build && pebble install`. You should see your watchface now uses the custom font, giving it a much more distinctive look.

## Experimenting

Here are some things you can try:

- Use a different font file. There are many free `.ttf` fonts available online at sites like [dafont.com](http://www.dafont.com) and [Google Fonts](https://fonts.google.com).
- Adjust the font sizes by changing the `name` values in `package.json`.
- Try different Y-positions in [`text_layer_create()`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md#text_layer_create "text\_layer\_create") to adjust the layout.

> **Tip** : Not all fonts render well at small sizes on the Pebble display. Pixel-style and bitmap fonts tend to look the sharpest.

## Conclusion

In this part we learned how to:

1. Register font resources in `package.json`.
2. Load custom fonts with [`fonts_load_custom_font()`](https://developer.repebble.com/docs/c/Graphics/Fonts.md#fonts_load_custom_font "fonts\_load\_custom\_font") and [`resource_get_handle()`](https://developer.repebble.com/docs/c/Foundation/Resources.md#resource_get_handle "resource\_get\_handle").
3. Apply fonts to [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer")s.
4. Clean up font resources properly.

Your watchface now has a unique visual identity. Check your code against [the source for this part](https://github.com/coredevices/c-watchface-tutorial/tree/main/part2) if you run into any issues.

## What's Next?

In the next part we will add a battery meter and Bluetooth disconnect alerts to give users useful information at a glance.

[Go to Part 3 →](https://developer.repebble.com/tutorials/watchface-tutorial/part3.md)


---


---

# Battery Meter and Bluetooth Alerts

Source: https://developer.repebble.com/tutorials/watchface-tutorial/part3/


---

# Battery Meter and Bluetooth Alerts

This page contains some instructions that are different if you're using CloudPebble or if you're using the SDK locally on your computer.

Select whether you're using CloudPebble or the SDK below to show the relevant instructions!

[![](https://developer.repebble.com/assets/images/sdk/cloud.svg)
#### CloudPebble
](javascript:void();)[![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg)
#### SDK
](javascript:void();)

![](https://developer.repebble.com/assets/images/sdk/cloud.svg) Showing instructions for CloudPebble. [Not using CloudPebble?](javascript:%20void();)

![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg) Showing instructions for the SDK. [Using CloudPebble?](javascript:%20void();)

Our watchface tells the time with style, but a great watchface also gives useful information at a glance. In this part we will add two popular features: a battery meter and a Bluetooth disconnect alert.

By the end of this part, your watchface will look something like this:

#### aplite

#### basalt

#### chalk

#### diorite

#### emery

#### gabbro

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part3~aplite.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part3~basalt.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part3~chalk.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part3~diorite.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part3~emery.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part3~gabbro.png)

This section continues from [_Part 2_](https://developer.repebble.com/tutorials/watchface-tutorial/part2.md), so be sure to re-use your code or start with that finished project.

## The Battery Meter

### Subscribing to Battery Events

The battery level is obtained using the [`BatteryStateService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/BatteryStateService.md "BatteryStateService"). Like the [`TickTimerService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md "TickTimerService"), it works by calling a function whenever the battery state changes.

Start by declaring a variable to store the current charge level at the top of your file:

```
static Layer \*s\_battery\_layer;static int s\_battery\_level;
```

Create a callback that stores the new level and triggers a redraw:

```
static void battery\_callback(BatteryChargeState state) {// Record the new battery levels\_battery\_level = state.charge\_percent;// Update the meterlayer\_mark\_dirty(s\_battery\_layer);}
```

[`layer_mark_dirty()`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_mark_dirty "layer\_mark\_dirty") tells the system to redraw the layer at the next opportunity.

Subscribe to battery events in `init()`:

```
// Register for battery level updatesbattery\_state\_service\_subscribe(battery\_callback);// Ensure battery level is displayed from the startbattery\_callback(battery\_state\_service\_peek());
```

[`battery_state_service_peek()`](https://developer.repebble.com/docs/c/Foundation/Event_Service/BatteryStateService.md#battery_state_service_peek "battery\_state\_service\_peek") returns the current state immediately, so we have a value to display right away.

### Drawing the Battery Bar

For the meter we will use a plain [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") with a [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc") - a callback that handles all the drawing for that layer. This gives us full control over how the bar looks.

Our battery bar will have a white rounded-rectangle border and a filled bar inside that changes color based on the charge level - green when healthy, yellow when getting low, red when critical:

```
static void battery\_update\_proc(Layer \*layer, GContext \*ctx) {GRect bounds = layer\_get\_bounds(layer);// Find the width of the bar (inside the border)int bar\_width = ((s\_battery\_level \* (bounds.size.w - 4)) / 100);// Draw the bordergraphics\_context\_set\_stroke\_color(ctx, GColorWhite);graphics\_draw\_round\_rect(ctx, bounds, 2);// Choose color based on battery levelGColor bar\_color;if (s\_battery\_level \<= 20) {bar\_color = PBL\_IF\_COLOR\_ELSE(GColorRed, GColorWhite);} else if (s\_battery\_level \<= 40) {bar\_color = PBL\_IF\_COLOR\_ELSE(GColorChromeYellow, GColorWhite);} else {bar\_color = PBL\_IF\_COLOR\_ELSE(GColorGreen, GColorWhite);}// Draw the filled bar inside the bordergraphics\_context\_set\_fill\_color(ctx, bar\_color);graphics\_fill\_rect(ctx, GRect(2, 2, bar\_width, bounds.size.h - 4), 1, GCornerNone);}
```

> **Note** : [`PBL_IF_COLOR_ELSE()`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#PBL_IF_COLOR_ELSE "PBL\_IF\_COLOR\_ELSE") lets us use colors on color-capable platforms (Basalt, Chalk, Emery) while falling back to white on the monochrome Aplite and Diorite.

Create the layer in `main_window_load()` and assign the update proc. We center it horizontally and place it near the top of the screen:

```
// Create battery meter Layer - visible bar near the topint bar\_width = bounds.size.w / 2;int bar\_x = (bounds.size.w - bar\_width) / 2;int bar\_y = PBL\_IF\_ROUND\_ELSE(bounds.size.h / 8, bounds.size.h / 28);s\_battery\_layer = layer\_create(GRect(bar\_x, bar\_y, bar\_width, 8));layer\_set\_update\_proc(s\_battery\_layer, battery\_update\_proc);// Add to Windowlayer\_add\_child(window\_layer, s\_battery\_layer);
```

Clean up in `main_window_unload()`:

```
layer\_destroy(s\_battery\_layer);
```

## Bluetooth Disconnect Alert

### Subscribing to Connection Events

The [`ConnectionService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/ConnectionService.md "ConnectionService") notifies us when the Bluetooth connection changes. We will show an icon when disconnected and vibrate to alert the user.

Create a callback:

```
static void bluetooth\_callback(bool connected) {// Show icon if disconnectedlayer\_set\_hidden(bitmap\_layer\_get\_layer(s\_bt\_icon\_layer), connected);if (!connected) {// Issue a vibrating alertvibes\_double\_pulse();}}
```

When `connected` is `true`, the icon is hidden. When `false`, it is shown and the watch vibrates with a double pulse.

Subscribe in `init()`:

```
// Register for Bluetooth connection updatesconnection\_service\_subscribe((ConnectionHandlers) {.pebble\_app\_connection\_handler = bluetooth\_callback});
```

### Adding the Disconnect Icon

We need a small bitmap image to show when disconnected. Here is the icon we will use:

![](https://developer.repebble.com/assets/images/tutorials/intermediate/bt-icon.png)

In CloudPebble, click **Add New** next to **Resources** , upload the image, set the **Resource Type** to **Bitmap** , and set the **Identifier** to `IMAGE_BT_ICON`.

Save this image to `resources/images/bt-icon.png` in your project.

Add it to the `media` array in `package.json`:

```
{"type": "bitmap","name": "IMAGE\_BT\_ICON","file": "images/bt-icon.png"}
```

Declare the [`GBitmap`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmap "GBitmap") and [`BitmapLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md "BitmapLayer") at the top of your file:

```
static BitmapLayer \*s\_bt\_icon\_layer;static GBitmap \*s\_bt\_icon\_bitmap;
```

Create both in `main_window_load()`:

```
// Create the Bluetooth icon GBitmaps\_bt\_icon\_bitmap = gbitmap\_create\_with\_resource(RESOURCE\_ID\_IMAGE\_BT\_ICON);// Create the BitmapLayer to display the GBitmap - below the battery bar, centeredint bt\_y = bar\_y + 12;s\_bt\_icon\_layer = bitmap\_layer\_create(GRect((bounds.size.w - 30) / 2, bt\_y, 30, 30));bitmap\_layer\_set\_bitmap(s\_bt\_icon\_layer, s\_bt\_icon\_bitmap);bitmap\_layer\_set\_compositing\_mode(s\_bt\_icon\_layer, GCompOpSet);// Add to Windowlayer\_add\_child(window\_get\_root\_layer(window), bitmap\_layer\_get\_layer(s\_bt\_icon\_layer));
```

Show the correct initial state at the end of `main_window_load()`:

```
// Show the correct state of the BT connection from the startbluetooth\_callback(connection\_service\_peek\_pebble\_app\_connection());
```

Clean up in `main_window_unload()`:

```
gbitmap\_destroy(s\_bt\_icon\_bitmap);bitmap\_layer\_destroy(s\_bt\_icon\_layer);
```

## Testing in the Emulator

Click the **play** button to compile and install your watchface in the CloudPebble emulator.

Build and install your watchface as usual:

```
pebble build && pebble install --emulator emery
```

Once the watchface is running, you can test the battery and Bluetooth features without needing a real watch:

### Setting the Battery Level

In the CloudPebble emulator, use the gear menu to adjust the battery level. Try a few different values to see the bar color change.

Use `pebble emu-battery` to change the simulated battery level. Try a few different values to see the bar color change:

```
pebble emu-battery --percent 80
pebble emu-battery --percent 30
pebble emu-battery --percent 10
```

You should see the bar go from green to yellow to red as the level decreases.

### Toggling Bluetooth

In the CloudPebble emulator, use the gear menu to toggle the Bluetooth connection on and off.

Use `pebble emu-bt-connection` to simulate a Bluetooth disconnect and reconnect:

```
pebble emu-bt-connection --connected no
pebble emu-bt-connection --connected yes
```

When you disconnect, the Bluetooth icon should appear and the watch should vibrate. When you reconnect, the icon should disappear.

> **Note** : The emulator might take a few seconds before it realizes the connection has been lost. This is normal. Just wait a moment and the icon will appear.

## Conclusion

In this part we learned how to:

1. Subscribe to the [`BatteryStateService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/BatteryStateService.md "BatteryStateService") for charge level updates.
2. Draw custom graphics using a [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") with a [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc").
3. Use color-coded battery levels with [`PBL_IF_COLOR_ELSE()`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#PBL_IF_COLOR_ELSE "PBL\_IF\_COLOR\_ELSE").
4. Subscribe to the [`ConnectionService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/ConnectionService.md "ConnectionService") for Bluetooth events.
5. Show/hide layers and trigger vibration alerts.
6. Test battery and Bluetooth features using the emulator.

Your watchface now shows the battery level and alerts you when the phone disconnects. Check your code against [the source for this part](https://github.com/coredevices/c-watchface-tutorial/tree/main/part3).

## What's Next?

In the next part we will add weather information from the Pebble app's weather plugin - our first foray into phone-watch communication.

[Go to Part 4 →](https://developer.repebble.com/tutorials/watchface-tutorial/part4.md)


---


---

# Adding Weather with Plugins

Source: https://developer.repebble.com/tutorials/watchface-tutorial/part4/


---

# Adding Weather with Plugins

This page contains some instructions that are different if you're using CloudPebble or if you're using the SDK locally on your computer.

Select whether you're using CloudPebble or the SDK below to show the relevant instructions!

[![](https://developer.repebble.com/assets/images/sdk/cloud.svg)
#### CloudPebble
](javascript:void();)[![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg)
#### SDK
](javascript:void();)

![](https://developer.repebble.com/assets/images/sdk/cloud.svg) Showing instructions for CloudPebble. [Not using CloudPebble?](javascript:%20void();)

![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg) Showing instructions for the SDK. [Using CloudPebble?](javascript:%20void();)

Up until now, everything in our watchface has been running entirely on the watch. In this part we take a big step: communicating with the phone to get live weather data.

We will use [PebbleKit JS](https://developer.repebble.com/guides/communication/using-pebblekit-js.md) to run JavaScript on the connected phone, read the weather from the Pebble app's weather [plugin](https://developer.repebble.com/guides/plugins/preview.md), and send it to the watch using [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage"). The Pebble app already fetches the weather for the user's locations from the provider they chose, so the watchface doesn't need its own weather API, API key or location lookup.

This section continues from [_Part 3_](https://developer.repebble.com/tutorials/watchface-tutorial/part3.md).

By the end, our watchface will show the current temperature and weather conditions:

#### aplite

#### basalt

#### chalk

#### diorite

#### emery

#### gabbro

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part4~aplite.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part4~basalt.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part4~chalk.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part4~diorite.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part4~emery.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part4~gabbro.png)

## How PebbleKit JS Works

Pebble watches cannot access the internet directly. Instead, they communicate with a JavaScript environment called **PebbleKit JS** (PKJS) that runs on the connected phone. Your JS code can read data from plugins in the Pebble app, make HTTP requests, and send data back to the watch using [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage").

```
┌─────────────┐ ┌──────────────────┐ ┌──────────────────┐
│ Watch │ │ Phone (PKJS) │ │ Pebble app │
│ │ │ │ │ │
│ │ │ index.js ──┼─ sub ──> │ weather plugin │
│ │ │ │ │ │
│ <── msg ───┼──────────┤ <── updates ────┼──────────┤ │
│ │ │ │ │ │
│ request ──┼── msg ──>│ → resends the │ │ │
│ <── msg ───┼──────────┤ latest reading│ │ │
└─────────────┘ └──────────────────┘ └──────────────────┘
```

The flow for weather is:

1. When PKJS starts, it subscribes to the weather from the Pebble app's weather plugin.
2. The plugin sends the current weather right away, and again whenever it changes.
3. PKJS sends each reading to the watch via [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage").
4. The watch receives the message and updates the display.

All communication between watch and phone uses [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage") - a key-value dictionary system. You define the keys in `package.json` and they become constants in both C and JS.

## Preparing the Layout

We need a new [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") for the weather data. Add the declaration at the top of the file:

```
static TextLayer \*s\_weather\_layer;
```

Create it in `main_window_load()`. We place it at the bottom of the screen so it stays out of the way of the centered time and date block:

```
// Create weather TextLayer - aligned to the bottom of the screenint weather\_y = bounds.size.h - PBL\_IF\_ROUND\_ELSE(40, 30);s\_weather\_layer = text\_layer\_create(GRect(0, weather\_y, bounds.size.w, 25));text\_layer\_set\_background\_color(s\_weather\_layer, GColorClear);text\_layer\_set\_text\_color(s\_weather\_layer, GColorWhite);text\_layer\_set\_font(s\_weather\_layer, fonts\_get\_system\_font(FONT\_KEY\_GOTHIC\_18));text\_layer\_set\_text\_alignment(s\_weather\_layer, GTextAlignmentCenter);text\_layer\_set\_text(s\_weather\_layer, "Loading...");
```

Add it as a child layer and destroy it in `main_window_unload()`:

```
// In main\_window\_load()layer\_add\_child(window\_layer, text\_layer\_get\_layer(s\_weather\_layer));// In main\_window\_unload()text\_layer\_destroy(s\_weather\_layer);
```

## Setting Up AppMessage

[`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage") is the communication channel between the watch and phone. Messages are key-value dictionaries.

In CloudPebble, go to **Settings** on the left sidebar, scroll down to **PebbleKit JS Message Keys** and add the following keys: `TEMPERATURE`, `CONDITIONS`, and `REQUEST_WEATHER`.

First, define the message keys in `package.json`. Add these to the `pebble` section:

```
"messageKeys": ["TEMPERATURE","CONDITIONS","REQUEST\_WEATHER"]
```

The message keys become `MESSAGE_KEY_TEMPERATURE`, `MESSAGE_KEY_CONDITIONS`, and `MESSAGE_KEY_REQUEST_WEATHER` constants in C.

Now create the AppMessage callbacks in your C file. These go above `init()`:

```
static void inbox\_received\_callback(DictionaryIterator \*iterator, void \*context) {}static void inbox\_dropped\_callback(AppMessageResult reason, void \*context) {APP\_LOG(APP\_LOG\_LEVEL\_ERROR, "Message dropped!");}static void outbox\_failed\_callback(DictionaryIterator \*iterator, AppMessageResult reason, void \*context) {APP\_LOG(APP\_LOG\_LEVEL\_ERROR, "Outbox send failed!");}static void outbox\_sent\_callback(DictionaryIterator \*iterator, void \*context) {APP\_LOG(APP\_LOG\_LEVEL\_INFO, "Outbox send success!");}
```

Register the callbacks and open AppMessage in `init()`. It is important to register callbacks _before_ opening AppMessage so no messages are missed:

```
// Register AppMessage callbacksapp\_message\_register\_inbox\_received(inbox\_received\_callback);app\_message\_register\_inbox\_dropped(inbox\_dropped\_callback);app\_message\_register\_outbox\_failed(outbox\_failed\_callback);app\_message\_register\_outbox\_sent(outbox\_sent\_callback);// Open AppMessageconst int inbox\_size = 128;const int outbox\_size = 128;app\_message\_open(inbox\_size, outbox\_size);
```

## Declaring Permissions

Plugins only share data with apps that declare what they need, and the user stays in control of it. The weather is tied to the user's location, so reading it needs the `Location` permission.

Add `usesPermissions` to the `pebble` section of `package.json`:

```
"usesPermissions": ["Location"]
```

Permissions need the app to be built with `manifestVersion` 2, which is the default from SDK 4.44.

Our watchface doesn't declare `Internet`, so it can't send the user's location anywhere. By default, the Pebble app lets an app like that read the weather without asking the user. If the user has chosen to be asked, the first reading fails with `PERMISSION_DENIED` until they answer, and the user can allow or deny the permission on the app's page in the Pebble app at any time. See [Permissions](https://developer.repebble.com/guides/plugins/preview.md#permissions) for the details.

> **Note:** The watchface doesn't need the `location` capability or `navigator.geolocation`. The weather plugin already serves the weather for the user's locations.

## Writing the JavaScript

Click **Add New** next to **Source Files** in the left sidebar, select **JavaScript file** , and name it (e.g., `weather.js`). This code runs on the phone whenever the watchface is open.

Create a new file at `src/pkjs/index.js`. This code runs on the phone whenever the watchface is open.

We keep the latest reading so we can send it again whenever the watch asks for it:

```
var latestWeather = null;function sendWeather() {if (!latestWeather) {return;}Pebble.sendAppMessage(latestWeather,function(e) { console.log('Weather info sent!'); },function(e) { console.log('Error sending weather info!'); });}
```

The weather plugin reports temperatures in the units the user picked in the Pebble app, either `°C` or `°F`. Our watch code expects Celsius, so add a helper to convert:

```
function toCelsius(reading) {if (reading.unit === '°F') {return (reading.value - 32) \* 5 / 9;}return reading.value;}
```

Now subscribe to the weather with `Pebble.subscribeToSource()`. We ask for the `location` item of the `weather` category, which serves one instance per weather location the user set up in the Pebble app, in their order. We use the first one:

```
function subscribeToWeather() {Pebble.subscribeToSource({category: 'weather',item: 'location',properties: ['temperature', 'condition'],onData: function(update) {var here = update.instances[0];if (!here) {return;}// Any property can be missing, so check before using itvar temperature = here.properties.temperature;var condition = here.properties.condition;if (!temperature || !temperature.numericValue ||!condition || !condition.shortText) {return;}latestWeather = {'TEMPERATURE': Math.round(toCelsius(temperature.numericValue)),'CONDITIONS': condition.shortText.text};sendWeather();},onError: function(err) {console.log('Weather unavailable: ' + err.code + ' ' + err.message);}});}
```

Each property comes in one or more **shapes**. We read `temperature` as a `numericValue` (a number with a `unit`) and `condition` as a `shortText`, a short label like "Cloudy". `onData` is called with the current weather right away, and again whenever it changes, so we don't need to poll. An error doesn't end the subscription: the next update can still succeed.

> **Why a plugin?** The user picks their weather provider and locations once in the Pebble app, and every watchface that uses the weather plugin follows them. Your watchface works with whichever weather plugin the user has installed.

Finally, set up the event listeners:

```
Pebble.addEventListener('ready',function(e) {console.log('PebbleKit JS ready!');subscribeToWeather();});Pebble.addEventListener('appmessage',function(e) {console.log('AppMessage received!');if (e.payload['REQUEST\_WEATHER']) {sendWeather();}});
```

When the JS environment starts (`ready`), we subscribe to the weather. The `appmessage` listener checks for the `REQUEST_WEATHER` key and sends the latest reading again, so the watch can ask for it whenever it needs to.

## Processing Weather Data on the Watch

Back in the C file, fill in `inbox_received_callback()` to extract the weather data and display it:

```
static void inbox\_received\_callback(DictionaryIterator \*iterator, void \*context) {Tuple \*temp\_tuple = dict\_find(iterator, MESSAGE\_KEY\_TEMPERATURE);Tuple \*conditions\_tuple = dict\_find(iterator, MESSAGE\_KEY\_CONDITIONS);if (temp\_tuple && conditions\_tuple) {static char temperature\_buffer[8];static char conditions\_buffer[32];static char weather\_layer\_buffer[42];snprintf(temperature\_buffer, sizeof(temperature\_buffer), "%d°C", (int)temp\_tuple-\>value-\>int32);snprintf(conditions\_buffer, sizeof(conditions\_buffer), "%s", conditions\_tuple-\>value-\>cstring);snprintf(weather\_layer\_buffer, sizeof(weather\_layer\_buffer), "%s %s", temperature\_buffer, conditions\_buffer);text\_layer\_set\_text(s\_weather\_layer, weather\_layer\_buffer);}}
```

We use [`dict_find()`](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_find "dict\_find") to look up each key. Numbers arrive as `int32`, strings as `cstring`.

## Keeping the Weather Current

There's nothing more to do here. The subscription pushes a new reading whenever the weather changes, and PKJS forwards it to the watch, so the watchface stays up to date without polling.

In the emulator, the weather plugin serves sample weather and every permission is granted, so the watchface shows the weather as soon as it starts.

## Conclusion

In this part we learned how to:

1. Set up [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage") for watch-phone communication.
2. Write PebbleKit JS to run on the phone.
3. Declare the `Location` permission in `usesPermissions`.
4. Read the weather from the weather plugin with `Pebble.subscribeToSource()`.
5. Send the data to the watch.
6. Display received data in a [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer").

Your watchface now shows live weather data! Check your code against [the source for this part](https://github.com/coredevices/c-watchface-tutorial/tree/main/part4).

## What's Next?

In the next part we will add Timeline Peek support, so the watchface adapts gracefully when the system overlays part of the screen.

[Go to Part 5 →](https://developer.repebble.com/tutorials/watchface-tutorial/part5.md)


---


---

# Timeline Peek

Source: https://developer.repebble.com/tutorials/watchface-tutorial/part5/


---

# Timeline Peek

This page contains some instructions that are different if you're using CloudPebble or if you're using the SDK locally on your computer.

Select whether you're using CloudPebble or the SDK below to show the relevant instructions!

[![](https://developer.repebble.com/assets/images/sdk/cloud.svg)
#### CloudPebble
](javascript:void();)[![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg)
#### SDK
](javascript:void();)

![](https://developer.repebble.com/assets/images/sdk/cloud.svg) Showing instructions for CloudPebble. [Not using CloudPebble?](javascript:%20void();)

![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg) Showing instructions for the SDK. [Using CloudPebble?](javascript:%20void();)

Pebble's Timeline Quick View can appear at the bottom of the screen to show upcoming events. When it does, it covers part of your watchface. In this part we will use the [`UnobstructedArea`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md "UnobstructedArea") API to gracefully adapt our layout - repositioning the time, date, and weather to fit in the remaining space.

Here is what the transition looks like:

#### basalt

#### diorite

#### emery

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part5~basalt.gif)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part5~diorite.gif)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part5~emery.gif)

This section continues from [_Part 4_](https://developer.repebble.com/tutorials/watchface-tutorial/part4.md), so be sure to re-use your code or start with that finished project.

## How Timeline Quick View Works

Timeline Quick View is a system overlay that obstructs the bottom ~51 pixels of the screen (including a 2px border). Your watchface is not required to handle this, but with the [`UnobstructedArea`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md "UnobstructedArea") API you can detect the change and rearrange your layers for a better experience.

> **Note** : Timeline Quick View is not currently supported for the Round platforms (chalk and gabbro), but writing compatible code ensures your watchface handles it gracefully on all platforms.

## Getting Unobstructed Bounds

Prior to SDK 4.0, you would use [`layer_get_bounds()`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_get_bounds "layer\_get\_bounds") to get the full screen size. The [`UnobstructedArea`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md "UnobstructedArea") API adds [`layer_get_unobstructed_bounds()`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_get_unobstructed_bounds "layer\_get\_unobstructed\_bounds"), which returns only the area not covered by a system overlay:

```
GRect full\_bounds = layer\_get\_bounds(s\_window\_layer);GRect unobstructed\_bounds = layer\_get\_unobstructed\_bounds(s\_window\_layer);
```

If there is no overlay, both return the same rectangle.

## Keeping a Reference to the Window Layer

We need access to the root layer in our handler function, so store it in a file-level variable:

```
static Layer \*s\_window\_layer;
```

Set it at the start of `main_window_load()`:

```
s\_window\_layer = window\_get\_root\_layer(window);GRect bounds = layer\_get\_bounds(s\_window\_layer);
```

## Subscribing to Unobstructed Area Events

The API provides three event handlers:

- `.will_change` - fires before the obstruction appears or disappears
- `.change` - fires repeatedly during the animation
- `.did_change` - fires after the animation completes

We will use all three to demonstrate the full lifecycle. Subscribe at the end of `main_window_load()`:

```
UnobstructedAreaHandlers handlers = {.will\_change = prv\_unobstructed\_will\_change,.change = prv\_unobstructed\_change,.did\_change = prv\_unobstructed\_did\_change};unobstructed\_area\_service\_subscribe(handlers, NULL);
```

> **Important** : Construct the [`UnobstructedAreaHandlers`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md#UnobstructedAreaHandlers "UnobstructedAreaHandlers") struct before passing it to [`unobstructed_area_service_subscribe()`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md#unobstructed_area_service_subscribe "unobstructed\_area\_service\_subscribe").

## Implementing the Handlers

We use three handlers to split responsibilities cleanly:

### Before the animation - `.will_change`

This fires once before the overlay starts moving. We hide the Bluetooth disconnect icon during the transition so it does not overlap with repositioning layers:

```
static void prv\_unobstructed\_will\_change(GRect final\_unobstructed\_screen\_area,void \*context) {// Hide BT icon during the transition to reduce clutterlayer\_set\_hidden(bitmap\_layer\_get\_layer(s\_bt\_icon\_layer), true);}
```

Note the different signature - `.will_change` receives the _final_ unobstructed area as a [`GRect`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect "GRect"), so you could use it to prepare for the target layout.

### During the animation - `.change`

This fires repeatedly as the overlay slides in or out. We recalculate all positions from the current unobstructed bounds so the layers animate smoothly:

```
static void prv\_unobstructed\_change(AnimationProgress progress, void \*context) {GRect bounds = layer\_get\_unobstructed\_bounds(s\_window\_layer);// Reposition time, date, and weather to fit in the available spaceint date\_height = 30;int block\_height = 56 + date\_height;int time\_y = (bounds.size.h / 2) - (block\_height / 2) - 10;int date\_y = time\_y + 56;int weather\_y = bounds.size.h - PBL\_IF\_ROUND\_ELSE(40, 30);GRect time\_frame = layer\_get\_frame(text\_layer\_get\_layer(s\_time\_layer));time\_frame.origin.y = time\_y;layer\_set\_frame(text\_layer\_get\_layer(s\_time\_layer), time\_frame);GRect date\_frame = layer\_get\_frame(text\_layer\_get\_layer(s\_date\_layer));date\_frame.origin.y = date\_y;layer\_set\_frame(text\_layer\_get\_layer(s\_date\_layer), date\_frame);GRect weather\_frame = layer\_get\_frame(text\_layer\_get\_layer(s\_weather\_layer));weather\_frame.origin.y = weather\_y;layer\_set\_frame(text\_layer\_get\_layer(s\_weather\_layer), weather\_frame);}
```

Since we use the same `(bounds.size.h / 2) - (block_height / 2) - 10` formula as in `main_window_load()`, the time+date block stays centered in the available space - as the unobstructed bounds shrink, so does the offset, and all layers naturally slide together.

### After the animation - `.did_change`

This fires once after the overlay finishes moving. If the screen is still obstructed we keep the Bluetooth icon hidden - there is not enough room for it. If the screen is back to full size we restore the icon based on the actual connection state:

```
static void prv\_unobstructed\_did\_change(void \*context) {GRect full\_bounds = layer\_get\_bounds(s\_window\_layer);GRect bounds = layer\_get\_unobstructed\_bounds(s\_window\_layer);bool obstructed = !grect\_equal(&full\_bounds, &bounds);// Keep BT icon hidden when obstructed, otherwise restore based on connectionif (obstructed) {layer\_set\_hidden(bitmap\_layer\_get\_layer(s\_bt\_icon\_layer), true);} else {layer\_set\_hidden(bitmap\_layer\_get\_layer(s\_bt\_icon\_layer),connection\_service\_peek\_pebble\_app\_connection());}}
```

Notice that each handler has a different signature - this is a common pattern in the Pebble SDK.

### Handling Quick View on startup

Timeline Quick View may already be active when the watchface starts. Since the handlers only fire during transitions, we need to apply the correct layout immediately. Call the `.change` and `.did_change` handlers manually before subscribing, replacing the old `bluetooth_callback` call:

```
// Apply correct layout in case Quick View is already activeprv\_unobstructed\_change(0, NULL);prv\_unobstructed\_did\_change(NULL);
```

This repositions the layers and sets the BT icon visibility based on the current obstruction state, so the watchface looks correct from the first frame.

### How it all fits together

As the overlay slides in, the unobstructed bounds shrink, and all three text layers slide up together. The Bluetooth icon hides during the transition and stays hidden while the screen is obstructed. When the overlay goes away, the icon reappears if the phone is disconnected. Everything stays on screen - nothing is hidden, just repositioned.

## Testing Timeline Quick View

You can toggle Timeline Quick View using the emulator controls in CloudPebble.

You can toggle Timeline Quick View in the emulator:

```
$ pebble emu-set-timeline-quick-view on$ pebble emu-set-timeline-quick-view off
```

When enabled, you should see the time, date, and weather squeeze together into the remaining space. The Bluetooth icon hides during the transition and reappears based on connection state once it finishes. When disabled, everything returns to its original position.

## Conclusion

In this part we learned how to:

1. Use [`layer_get_unobstructed_bounds()`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_get_unobstructed_bounds "layer\_get\_unobstructed\_bounds") to find available screen space.
2. Subscribe to all three [`UnobstructedAreaHandlers`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md#UnobstructedAreaHandlers "UnobstructedAreaHandlers") callbacks.
3. Use `.will_change` to prepare, `.change` to animate, and `.did_change` to finalize.
4. Reposition layers dynamically to fit in the unobstructed area.

Your watchface now adapts gracefully to Timeline Quick View. Check your code against [the source for this part](https://github.com/coredevices/c-watchface-tutorial/tree/main/part5).

## What's Next?

In the next part we will add a settings page with Clay - letting users pick colors, toggle the date, and choose temperature units.

[Go to Part 6 →](https://developer.repebble.com/tutorials/watchface-tutorial/part6.md)


---


---

# Adding a settings page

Source: https://developer.repebble.com/tutorials/watchface-tutorial/part6/


---

# Adding a settings page

This page contains some instructions that are different if you're using CloudPebble or if you're using the SDK locally on your computer.

Select whether you're using CloudPebble or the SDK below to show the relevant instructions!

[![](https://developer.repebble.com/assets/images/sdk/cloud.svg)
#### CloudPebble
](javascript:void();)[![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg)
#### SDK
](javascript:void();)

![](https://developer.repebble.com/assets/images/sdk/cloud.svg) Showing instructions for CloudPebble. [Not using CloudPebble?](javascript:%20void();)

![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg) Showing instructions for the SDK. [Using CloudPebble?](javascript:%20void();)

The finishing touch for any great watchface is letting users make it their own. In this final part we will add a configuration page using [Clay for Pebble](https://github.com/pebble-dev/clay), which generates a settings UI on the phone from a simple JSON definition. Users will be able to pick colors, choose temperature units, and toggle the date display.

Here is an example of a customized watchface:

#### aplite

#### basalt

#### chalk

#### diorite

#### emery

#### gabbro

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part6~aplite.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part6~basalt.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part6~chalk.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part6~diorite.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part6~emery.png)

 ![](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part6~gabbro.png)

This section continues from [_Part 5_](https://developer.repebble.com/tutorials/watchface-tutorial/part5.md).

## Installing Clay

In CloudPebble, go to the **Dependencies** section in the left sidebar and add `@rebble/clay` as a NPM Dependency.

Clay is available as a Pebble Package. Install it from your project directory:

```
$ pebble package install @rebble/clay
```

This adds `@rebble/clay` to the `dependencies` in `package.json`.

## Enabling Configuration

In CloudPebble, go to **Settings** and add `configurable` to the **Capabilities** list so the gear icon appears next to your watchface in the phone app.

For the gear icon to appear next to your watchface in the phone app, add `configurable` to the `capabilities` array in `package.json`:

```
"capabilities": ["configurable"]
```

## Defining Message Keys

In CloudPebble, go to **Settings** and add the following message keys in the **PebbleKit JS Message Keys** section: `BackgroundColor`, `TextColor`, `TemperatureUnit`, and `ShowDate`.

We need message keys for each setting. Add these to the `messageKeys` array, alongside the existing weather keys:

```
"messageKeys": ["TEMPERATURE","CONDITIONS","REQUEST\_WEATHER","BackgroundColor","TextColor","TemperatureUnit","ShowDate"]
```

These become `MESSAGE_KEY_BackgroundColor`, `MESSAGE_KEY_TextColor`, etc. in C.

## Creating the Clay Configuration

Click **Add New** next to **Source Files** in the left sidebar, select **JavaScript file** , and name it `config.js`. Clay uses a simple JSON array of sections and fields:

Create `src/pkjs/config.js` with the configuration definition. Clay uses a simple JSON array of sections and fields:

```
module.exports = [{"type": "heading","defaultValue": "Watchface Settings"},{"type": "text","defaultValue": "Customize your watchface appearance and preferences."},{"type": "section","items": [{"type": "heading","defaultValue": "Colors"},{"type": "color","messageKey": "BackgroundColor","defaultValue": "0x000000","label": "Background Color"},{"type": "color","messageKey": "TextColor","defaultValue": "0xFFFFFF","label": "Text Color"}]},{"type": "section","items": [{"type": "heading","defaultValue": "Preferences"},{"type": "toggle","messageKey": "TemperatureUnit","label": "Use Fahrenheit","defaultValue": false},{"type": "toggle","messageKey": "ShowDate","label": "Show Date","defaultValue": true}]},{"type": "submit","defaultValue": "Save Settings"}];
```

Each `messageKey` matches a key in `package.json`. The `color` type provides a color picker, `toggle` gives a switch.

## Initializing Clay in JavaScript

Add three lines at the top of `src/pkjs/index.js`, before any other code:

```
var Clay = require('@rebble/clay');var clayConfig = require('./config');var clay = new Clay(clayConfig);
```

Clay automatically handles the `showConfiguration` and `webviewClosed` events. Your existing weather code works alongside Clay without changes.

## Persisting Settings on the Watch

On the C side, define a struct to hold all settings and use persistent storage to save them across app restarts.

At the top of the file:

```
#define SETTINGS\_KEY 1typedef struct ClaySettings {GColor BackgroundColor;GColor TextColor;bool TemperatureUnit; // false = Celsius, true = Fahrenheitbool ShowDate;} ClaySettings;static ClaySettings settings;
```

Add helper functions for defaults, save, and load:

```
static void prv\_default\_settings() {settings.BackgroundColor = GColorBlack;settings.TextColor = GColorWhite;settings.TemperatureUnit = false;settings.ShowDate = true;}static void prv\_save\_settings() {persist\_write\_data(SETTINGS\_KEY, &settings, sizeof(settings));}static void prv\_load\_settings() {prv\_default\_settings();persist\_read\_data(SETTINGS\_KEY, &settings, sizeof(settings));}
```

`prv_load_settings()` sets defaults first, then overwrites with any saved data. This ensures new fields always have valid defaults.

Call `prv_load_settings()` at the start of `init()`, before creating the window:

```
static void init() {prv\_load\_settings();// ... rest of init}
```

## Applying Settings to the UI

Create a function that updates all visual elements based on current settings:

```
static void prv\_update\_display() {window\_set\_background\_color(s\_main\_window, settings.BackgroundColor);text\_layer\_set\_text\_color(s\_time\_layer, settings.TextColor);text\_layer\_set\_text\_color(s\_date\_layer, settings.TextColor);text\_layer\_set\_text\_color(s\_weather\_layer, settings.TextColor);// Show/hide date based on settinglayer\_set\_hidden(text\_layer\_get\_layer(s\_date\_layer), !settings.ShowDate);layer\_mark\_dirty(s\_battery\_layer);}
```

Call this at the end of `main_window_load()` to apply saved settings on startup.

We also need to update the battery drawing. The color-coded levels from Part 3 stay the same on color platforms, but we use `settings.TextColor` for the border and as the monochrome fallback so the bar respects the user's color choice:

```
static void battery\_update\_proc(Layer \*layer, GContext \*ctx) {GRect bounds = layer\_get\_bounds(layer);// Find the width of the bar (inside the border)int bar\_width = ((s\_battery\_level \* (bounds.size.w - 4)) / 100);// Draw the border using the text colorgraphics\_context\_set\_stroke\_color(ctx, settings.TextColor);graphics\_draw\_round\_rect(ctx, bounds, 2);// Choose color based on battery levelGColor bar\_color;if (s\_battery\_level \<= 20) {bar\_color = PBL\_IF\_COLOR\_ELSE(GColorRed, settings.TextColor);} else if (s\_battery\_level \<= 40) {bar\_color = PBL\_IF\_COLOR\_ELSE(GColorChromeYellow, settings.TextColor);} else {bar\_color = PBL\_IF\_COLOR\_ELSE(GColorGreen, settings.TextColor);}// Draw the filled bar inside the bordergraphics\_context\_set\_fill\_color(ctx, bar\_color);graphics\_fill\_rect(ctx, GRect(2, 2, bar\_width, bounds.size.h - 4), 1, GCornerNone);}
```

## Handling Settings in the Inbox

The tricky part: our `inbox_received_callback` now handles two types of messages - weather data AND configuration changes. We differentiate by checking which keys are present:

```
static void inbox\_received\_callback(DictionaryIterator \*iterator, void \*context) {// Check for weather dataTuple \*temp\_tuple = dict\_find(iterator, MESSAGE\_KEY\_TEMPERATURE);Tuple \*conditions\_tuple = dict\_find(iterator, MESSAGE\_KEY\_CONDITIONS);if (temp\_tuple && conditions\_tuple) {static char temperature\_buffer[8];static char conditions\_buffer[32];static char weather\_layer\_buffer[42];int temp\_value = (int)temp\_tuple-\>value-\>int32;// Convert to Fahrenheit if setting is enabledif (settings.TemperatureUnit) {temp\_value = (temp\_value \* 9 / 5) + 32;snprintf(temperature\_buffer, sizeof(temperature\_buffer), "%d°F", temp\_value);} else {snprintf(temperature\_buffer, sizeof(temperature\_buffer), "%d°C", temp\_value);}snprintf(conditions\_buffer, sizeof(conditions\_buffer), "%s", conditions\_tuple-\>value-\>cstring);snprintf(weather\_layer\_buffer, sizeof(weather\_layer\_buffer), "%s %s", temperature\_buffer, conditions\_buffer);text\_layer\_set\_text(s\_weather\_layer, weather\_layer\_buffer);}// Check for Clay settingsTuple \*bg\_color\_t = dict\_find(iterator, MESSAGE\_KEY\_BackgroundColor);if (bg\_color\_t) {settings.BackgroundColor = GColorFromHEX(bg\_color\_t-\>value-\>int32);}Tuple \*text\_color\_t = dict\_find(iterator, MESSAGE\_KEY\_TextColor);if (text\_color\_t) {settings.TextColor = GColorFromHEX(text\_color\_t-\>value-\>int32);}Tuple \*temp\_unit\_t = dict\_find(iterator, MESSAGE\_KEY\_TemperatureUnit);if (temp\_unit\_t) {settings.TemperatureUnit = temp\_unit\_t-\>value-\>int32 == 1;}Tuple \*show\_date\_t = dict\_find(iterator, MESSAGE\_KEY\_ShowDate);if (show\_date\_t) {settings.ShowDate = show\_date\_t-\>value-\>int32 == 1;}// Save and apply if any settings were changedif (bg\_color\_t || text\_color\_t || temp\_unit\_t || show\_date\_t) {prv\_save\_settings();prv\_update\_display();// Refetch weather if the temperature unit changed so the display updatesif (temp\_unit\_t) {DictionaryIterator \*iter;app\_message\_outbox\_begin(&iter);dict\_write\_uint8(iter, MESSAGE\_KEY\_REQUEST\_WEATHER, 1);app\_message\_outbox\_send();}}}
```

Weather messages contain `TEMPERATURE` and `CONDITIONS` keys. Clay messages contain `BackgroundColor`, `TextColor`, etc. Both can be handled independently in the same callback.

Notice that when the temperature unit changes we immediately request a weather refresh. PKJS sends the latest reading again, so the display shows the new unit right away instead of waiting for the weather to change.

Also increase the AppMessage buffer sizes in `init()` to accommodate the larger Clay messages:

```
const int inbox\_size = 256;const int outbox\_size = 256;
```

## Trying It Out

Click the **play** button to compile and install, then tap the gear icon in the emulator to open the settings page.

Build and install your watchface, then use `pebble emu-app-config` to open the settings page in your browser:

```
$ pebble build && pebble install --emulator emery$ pebble emu-app-config
```

Try changing the background color, text color, and toggling the date and temperature unit - you should see the watchface update immediately.

![Settings page on phone](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part6-settings.gif)

## Updating Timeline Peek for Settings

Since our Timeline Peek handlers reposition layers rather than hiding them, no changes are needed there for Clay settings. The ShowDate toggle is handled entirely in `prv_update_display()` - when the date is hidden, it simply stays hidden regardless of the obstruction state.

## Conclusion

Congratulations! You have built a complete, feature-rich Pebble watchface. Here is everything it includes:

1. **Digital time display** with a custom font.
2. **Date display** that can be toggled on/off.
3. **Live weather** from the Pebble app's weather plugin.
4. **Battery meter** drawn with custom graphics.
5. **Bluetooth disconnect** icon and vibration alert.
6. **Timeline Peek** support with smooth animations.
7. **Clay configuration** for colors and preferences.
8. **Persistent settings** that survive app restarts.

In this final part we learned how to:

- Install and configure Clay for Pebble.
- Define a settings page with color pickers and toggles.
- Persist settings on the watch with [`persist_write_data()`](https://developer.repebble.com/docs/c/Foundation/Storage.md#persist_write_data "persist\_write\_data").
- Handle mixed message types (weather + config) in a single inbox callback.
- Apply settings dynamically to all UI elements.

Check your code against [the source for this part](https://github.com/coredevices/c-watchface-tutorial/tree/main/part6). Now it is time to [_publish your watchface_](https://developer.repebble.com/guides/appstore-publishing.md) in the Pebble appstore.


---


---

# Your First Watchface

Source: https://developer.repebble.com/tutorials/alloy-watchface-tutorial/part1/


---

# Your First Watchface

This page contains some instructions that are different if you're using CloudPebble or if you're using the SDK locally on your computer.

Select whether you're using CloudPebble or the SDK below to show the relevant instructions!

[![](https://developer.repebble.com/assets/images/sdk/cloud.svg)
#### CloudPebble
](javascript:void();)[![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg)
#### SDK
](javascript:void();)

![](https://developer.repebble.com/assets/images/sdk/cloud.svg) Showing instructions for CloudPebble. [Not using CloudPebble?](javascript:%20void();)

![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg) Showing instructions for the SDK. [Using CloudPebble?](javascript:%20void();)

> The complete source code for this tutorial is [available on GitHub](https://github.com/coredevices/alloy-watchface-tutorial).

In this tutorial series we will build a fully-featured digital watchface from scratch using Alloy, Pebble's modern JavaScript framework. By the end you will have a watchface with weather support, user settings, and more. But first, we need to start with the basics.

> **Platform Support** : Alloy currently supports Emery (Pebble Time 2) and Gabbro (Pebble Round 2).

When we are done with this first part, you should have a working watchface that displays the time and date on a black background:

#### emery

#### gabbro

 ![](https://developer.repebble.com/assets/images/tutorials/alloy-watchface-tutorial/part1~emery.png)

 ![](https://developer.repebble.com/assets/images/tutorials/alloy-watchface-tutorial/part1~gabbro.png)

## Creating a New Project

Go to [CloudPebble](https://cloudpebble.repebble.com/) and click **Create** to start a new project. Choose **JavaScript SDK (beta)** as the project type (this is Alloy) and name it "watchface". Then go to **Settings** on the left and set **App Kind** to **Watchface**.

Before we begin, make sure you have the Pebble SDK installed. If you haven't done this yet, head over to the [download page](https://developer.repebble.com/sdk.md) to get set up.

Once you are ready, navigate to a directory of your choosing and create a new Alloy project:

```
$ pebble new-project --alloy watchface
```

The most important file is `main.js` - this is where your watchface code runs on the watch.

This creates a new folder with the basic structure for an Alloy app. The most important file is `src/embeddedjs/main.js` - this is where your watchface code runs on the watch. (See the [Getting Started guide](https://developer.repebble.com/guides/alloy/getting-started.md) for more details on project structure.)

Open `package.json` and make sure the `watchapp` object indicates this is a watchface:

```
"watchapp": {"watchface": true}
```

The key difference between a watchface and a watchapp is that watchfaces serve as the default display on the watch. The Up and Down buttons are reserved for the Pebble timeline, so they are not available for custom behavior.

## Understanding Alloy Watchfaces

Every Alloy watchface follows the same basic pattern:

1. **Import Poco** for graphics rendering
2. **Create a renderer** from the `screen` global
3. **Set up fonts and colors** once at startup
4. **Register a time event** that redraws the display

Open `main.js` in the CloudPebble editor and replace its contents with:

Open `src/embeddedjs/main.js` and replace its contents with:

```
import Poco from "commodetto/Poco";const render = new Poco(screen);
```

`Poco` is a low-level graphics library for drawing on the screen. The `screen` global provides access to the Pebble display.

## Setting Up Fonts and Colors

Before we can draw anything, we need a font and some colors. Add these below the renderer:

```
// Fontsconst timeFont = new render.Font("Bitham-Bold", 42);const dateFont = new render.Font("Gothic-Bold", 24);// Colorsconst black = render.makeColor(0, 0, 0);const white = render.makeColor(255, 255, 255);
```

Alloy comes with several built-in Pebble fonts. `Bitham-Bold` at 42px is a good size for a time display - bold and easy to read at a glance.

`makeColor()` takes RGB values (0–255) and returns a color value optimized for the display.

## Displaying the Time

Now let's write a draw function. All Poco drawing happens between `begin()` and `end()` calls:

```
function draw(event) {const now = event.date;render.begin();render.fillRectangle(black, 0, 0, render.width, render.height);// Format time as HH:MMconst hours = String(now.getHours()).padStart(2, "0");const minutes = String(now.getMinutes()).padStart(2, "0");const timeStr = `${hours}:${minutes}`;// Center the time on screenlet width = render.getTextWidth(timeStr, timeFont);render.drawText(timeStr, timeFont, white,(render.width - width) / 2,(render.height / 2) - timeFont.height + 5);render.end();}
```

The `event` parameter contains a `date` property with the current `Date` object - no need to call `new Date()` yourself. We use `padStart()` to ensure single-digit hours and minutes are zero-padded (e.g., "09:05" instead of "9:5").

`getTextWidth()` measures how many pixels wide the rendered text will be, which lets us center it horizontally.

Now register the draw function for time updates:

```
watch.addEventListener("minutechange", draw);
```

`minutechange` fires once every minute. The callback is also invoked immediately when the event listener is registered, so the watchface draws right away without needing a separate startup call. You could use `secondchange` for a seconds display, but that costs extra battery.

Click the **play** button to compile and install - you should now see the current time!

Build and install - you should now see the current time!

```
$ pebble build$ pebble install --emulator emery
```

## Adding the Date

Let's add a date display below the time. We need day and month name arrays since JavaScript's `Date` only provides numeric values:

```
const DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun","Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
```

Now update the `draw()` function to include the date. Add this after the time drawing, before `render.end()`:

```
// Format date as "Mon Jan 01"const dayName = DAYS[now.getDay()];const monthName = MONTHS[now.getMonth()];const dateStr = `${dayName} ${monthName} ${String(now.getDate()).padStart(2, "0")}`;// Draw date below the timewidth = render.getTextWidth(dateStr, dateFont);render.drawText(dateStr, dateFont, white,(render.width - width) / 2,(render.height / 2) + 10);
```

Build and install. You should now see both the time and date.

## Conclusion

That is the basic process for creating a Pebble watchface with Alloy! To recap, we:

1. Created a new Alloy project configured as a watchface.
2. Imported Poco and created a renderer.
3. Set up fonts and colors.
4. Drew the time centered on screen.
5. Registered a `minutechange` event listener to keep the display updated.
6. Added a date display.

If you have problems with your code, check it against [the source code for this part](https://github.com/coredevices/alloy-watchface-tutorial/tree/main/part1).

## What's Next?

The design is functional but plain. In the next part we will switch to a more distinctive font and properly center the layout.

[Go to Part 2 →](https://developer.repebble.com/tutorials/alloy-watchface-tutorial/part2.md)


---


---

# Customizing Your Watchface

Source: https://developer.repebble.com/tutorials/alloy-watchface-tutorial/part2/


---

# Customizing Your Watchface

This page contains some instructions that are different if you're using CloudPebble or if you're using the SDK locally on your computer.

Select whether you're using CloudPebble or the SDK below to show the relevant instructions!

[![](https://developer.repebble.com/assets/images/sdk/cloud.svg)
#### CloudPebble
](javascript:void();)[![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg)
#### SDK
](javascript:void();)

![](https://developer.repebble.com/assets/images/sdk/cloud.svg) Showing instructions for CloudPebble. [Not using CloudPebble?](javascript:%20void();)

![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg) Showing instructions for the SDK. [Using CloudPebble?](javascript:%20void();)

In the previous part we created a basic watchface that displays the time and date using `Bitham-Bold`. It works, but it looks like every other watchface out there. Let's fix that by switching to a custom font - the same Jersey font used in the C watchface tutorial - and improving the layout.

By the end of this part, your watchface will look something like this:

#### emery

#### gabbro

 ![](https://developer.repebble.com/assets/images/tutorials/alloy-watchface-tutorial/part2~emery.png)

 ![](https://developer.repebble.com/assets/images/tutorials/alloy-watchface-tutorial/part2~gabbro.png)

This section continues from [_Part 1_](https://developer.repebble.com/tutorials/alloy-watchface-tutorial/part1.md), so be sure to re-use your code or start with that finished project.

## Adding a Custom Font

Alloy supports custom TrueType fonts through the Moddable SDK's font pipeline. The build system converts `.ttf` files into optimized bitmap resources that Poco can render efficiently.

### Getting the Font File

Download [Jersey10-Regular.ttf](https://fonts.google.com/specimen/Jersey+10) (it's a free Google Font).

In CloudPebble, click **Add New** next to **Resources** in the left sidebar. In the upload dialog, leave the path prefix as `assets/`, select your `Jersey10-Regular.ttf` file, and click **Upload**.

Place the font file in your project:

```
src/
  embeddedjs/
    assets/
      Jersey10-Regular.ttf
    main.js
    manifest.json
```

### Declaring Font Resources

Having the font file in your project is not enough on its own - we need to tell the Moddable build system how to process it. Font files must be declared in `manifest.json` with a size and character set so the build system can convert them into optimized bitmap resources.

Open `manifest.json` in the **Embedded JS** section of the sidebar. Update the `resources` section to declare the font at the two sizes we need:

Create `src/embeddedjs/manifest.json` (or update it if it already exists). Add the font to the `resources` section at the two sizes we need:

```
{"include": ["$(MODDABLE)/examples/manifest\_mod.json"],"modules": {"\*": "./main.js"},"resources": {"\*-alpha": [{"source": "./assets/Jersey10-Regular","size": 56,"monochrome": true,"blocks": ["Basic Latin"]},{"source": "./assets/Jersey10-Regular","size": 24,"monochrome": true,"blocks": ["Basic Latin"]}]}}
```

Key properties:

- **`source`** - path to the `.ttf` file (without the extension), relative to the manifest
- **`size`** - font size in pixels to render at
- **`monochrome`** - `true` for crisp 1-bit rendering (ideal for Pebble)
- **`blocks`** - which Unicode character blocks to include. `"Basic Latin"` covers the digits, letters, and punctuation we need. Including only the characters you need saves memory.

We declare the font at two sizes: 56 for the time display (same as the C tutorial's `FONT_JERSEY_56`) and 24 for the date.

### Loading Custom Fonts in Code

In the C SDK, you load a custom font with `fonts_load_custom_font()`. In Alloy, you load the two generated resource files (`.fnt` for metrics, `-alpha.bm4` for pixel data) and combine them:

```
import parseBMF from "commodetto/parseBMF";import parseRLE from "commodetto/parseRLE";function getFont(name, size) {const font = parseBMF(new Resource(`${name}-${size}.fnt`));font.bitmap = parseRLE(new Resource(`${name}-${size}-alpha.bm4`));return font;}
```

Now replace the built-in font declarations with custom font loading:

```
// Was: const timeFont = new render.Font("Bitham-Bold", 42);// Was: const dateFont = new render.Font("Gothic-Bold", 24);const timeFont = getFont("Jersey10-Regular", 56);const dateFont = getFont("Jersey10-Regular", 24);
```

The returned font object works exactly like a built-in font - you can pass it to `render.drawText()`, `render.getTextWidth()`, and read its `.height` property.

## Centering the Layout

In Part 1 we positioned the time and date using hardcoded offsets. Let's properly center the time+date block vertically by calculating positions based on the font metrics.

Add these calculations at the top level, after the font declarations:

```
// Precompute layout positionsconst blockHeight = timeFont.height + dateFont.height;const timeY = (render.height - blockHeight) / 2;const dateY = timeY + timeFont.height;
```

The `height` property on a font gives the line height in pixels. We center the combined block on screen by computing half the total height.

Since these values only depend on the font sizes and screen dimensions, we compute them once at startup rather than every frame. This is a good habit for embedded development - precompute what you can.

Now update the `draw()` function to use `timeY` and `dateY`:

```
function draw(event) {const now = event.date;render.begin();render.fillRectangle(black, 0, 0, render.width, render.height);// Format time as HH:MMconst hours = String(now.getHours()).padStart(2, "0");const minutes = String(now.getMinutes()).padStart(2, "0");const timeStr = `${hours}:${minutes}`;// Draw time centeredlet width = render.getTextWidth(timeStr, timeFont);render.drawText(timeStr, timeFont, white,(render.width - width) / 2, timeY);// Format date as "Mon Jan 01"const dayName = DAYS[now.getDay()];const monthName = MONTHS[now.getMonth()];const dateStr = `${dayName} ${monthName} ${String(now.getDate()).padStart(2, "0")}`;// Draw date centered below timewidth = render.getTextWidth(dateStr, dateFont);render.drawText(dateStr, dateFont, white,(render.width - width) / 2, dateY);render.end();}
```

Click the **play** button to compile and install. You should see the watchface now uses Jersey - the same distinctive font from the C tutorial - with the time and date properly centered as a block.

Compile and install with `pebble build && pebble install`. You should see the watchface now uses Jersey - the same distinctive font from the C tutorial - with the time and date properly centered as a block.

## C vs. Alloy Custom Fonts

| | C SDK | Alloy |
| --- | --- | --- |
| **Font file** | `.ttf` in `resources/fonts/` | `.ttf` in `src/embeddedjs/assets/` |
| **Declaration** | `package.json` resources array | `manifest.json` `*-alpha` resources |
| **Loading** | `fonts_load_custom_font()` | `parseBMF()` + `parseRLE()` |
| **Character subsetting** | All glyphs included | Specify `blocks` or `characters` |
| **Cleanup** | `fonts_unload_custom_font()` | Automatic (garbage collected) |

## Experimenting

Here are some things you can try:

- Switch to a different TTF font - any TrueType font works.
- Change the font sizes to see how the layout adapts.
- Add a third font size for a different text element.
- Try different `blocks` values like `"Latin Extended-A"` for accented characters.

> **Tip** : Use `"monochrome": true` for sharp text on Pebble's display. Omit it for anti-aliased rendering on higher-color displays.

## Conclusion

In this part we learned how to:

1. Add a custom TrueType font to an Alloy project.
2. Declare font resources in `manifest.json` with character subsetting.
3. Load custom fonts with `parseBMF` and `parseRLE`.
4. Center the time+date block vertically using font metrics.
5. Precompute layout positions for better performance.

Your watchface now has the same distinctive Jersey look as the C tutorial. Check your code against [the source for this part](https://github.com/coredevices/alloy-watchface-tutorial/tree/main/part2) if you run into any issues.

## What's Next?

In the next part we will add a battery meter and connection disconnect alerts to give users useful information at a glance.

[Go to Part 3 →](https://developer.repebble.com/tutorials/alloy-watchface-tutorial/part3.md)


---


---

# Battery Meter and Connection Alerts

Source: https://developer.repebble.com/tutorials/alloy-watchface-tutorial/part3/


---

# Battery Meter and Connection Alerts

This page contains some instructions that are different if you're using CloudPebble or if you're using the SDK locally on your computer.

Select whether you're using CloudPebble or the SDK below to show the relevant instructions!

[![](https://developer.repebble.com/assets/images/sdk/cloud.svg)
#### CloudPebble
](javascript:void();)[![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg)
#### SDK
](javascript:void();)

![](https://developer.repebble.com/assets/images/sdk/cloud.svg) Showing instructions for CloudPebble. [Not using CloudPebble?](javascript:%20void();)

![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg) Showing instructions for the SDK. [Using CloudPebble?](javascript:%20void();)

Our watchface tells the time with style, but a great watchface also gives useful information at a glance. In this part we will add two popular features: a battery meter and a connection disconnect alert.

By the end of this part, your watchface will look something like this:

#### emery

#### gabbro

 ![](https://developer.repebble.com/assets/images/tutorials/alloy-watchface-tutorial/part3~emery.png)

 ![](https://developer.repebble.com/assets/images/tutorials/alloy-watchface-tutorial/part3~gabbro.png)

This section continues from [_Part 2_](https://developer.repebble.com/tutorials/alloy-watchface-tutorial/part2.md), so be sure to re-use your code or start with that finished project.

## The Battery Meter

### Reading Battery State

In Alloy, battery information comes from the `Battery` sensor. Import it at the top of your file:

```
import Battery from "embedded:sensor/Battery";
```

Create a `Battery` instance with an `onSample` callback that fires whenever the battery state changes:

```
let batteryPercent = 100;const battery = new Battery({onSample() {batteryPercent = this.sample().percent;drawScreen();}});batteryPercent = battery.sample().percent;
```

`battery.sample()` returns an object with `percent` (0–100), `charging` (boolean), and `plugged` (boolean). We call `sample()` once at startup to get the initial value, and the `onSample` callback handles updates. Each update triggers a full redraw.

### Drawing the Battery Bar

We will draw the battery bar near the top of the screen. It has a white border with a filled portion that changes color based on the charge level - green when healthy, yellow when getting low, red when critical.

Add a `drawBatteryBar()` function:

```
const green = render.makeColor(0, 170, 0);const yellow = render.makeColor(255, 170, 0);const red = render.makeColor(255, 0, 0);function drawBatteryBar() {const barWidth = (render.width / 2) | 0;const barX = ((render.width - barWidth) / 2) | 0;const barY = render.height \< 180 ? 6 : 20;const barHeight = 8;// Draw borderrender.fillRectangle(white, barX, barY, barWidth, barHeight);render.fillRectangle(black, barX + 1, barY + 1, barWidth - 2, barHeight - 2);// Choose color based on battery levellet barColor;if (batteryPercent \<= 20) {barColor = red;} else if (batteryPercent \<= 40) {barColor = yellow;} else {barColor = green;}// Draw filled portionconst fillWidth = ((batteryPercent \* (barWidth - 4)) / 100) | 0;render.fillRectangle(barColor, barX + 2, barY + 2, fillWidth, barHeight - 4);}
```

The `| 0` trick truncates floating-point results to integers, which is faster than `Math.floor()` on an embedded device.

We position the bar differently based on screen height (`render.height < 180`) so it looks good on both Emery and Gabbro.

Call `drawBatteryBar()` inside `draw()`, after clearing the background.

## Connection Disconnect Alert

### Monitoring Connection State

Alloy provides connection status through the `watch.connected` object. We can listen for changes with the `connected` event:

```
let isConnected = true;function checkConnection() {isConnected = watch.connected.app;drawScreen();}watch.addEventListener("connected", checkConnection);checkConnection();
```

`watch.connected.app` is `true` when the watch is connected to the phone app, `false` when disconnected. We check immediately at startup and on every change.

### Showing the Disconnect Indicator

When the connection is lost, we draw a red "X" below the battery bar. Add this to your draw function after the battery bar:

```
// Draw disconnect indicator below battery barif (!isConnected) {const btStr = "X";const btWidth = render.getTextWidth(btStr, smallFont);const btY = render.height \< 180 ? 16 : 30;render.drawText(btStr, smallFont, red,(render.width - btWidth) / 2, btY);}
```

You will need the `smallFont` for this - add it with your other font declarations:

```
const smallFont = new render.Font("Gothic-Regular", 18);
```

## Updating the Draw Function

Since battery and connection changes now trigger redraws outside of time events, we need to handle the case where `draw()` is called without an event. Rename it to `drawScreen()` and add a fallback for the date:

```
let lastDate = new Date();function drawScreen(event) {const now = event?.date ?? lastDate;if (event?.date) lastDate = event.date;// ... rest of draw code}
```

The `event?.date` optional chaining returns `undefined` if `event` is missing or has no `date`. The `??` nullish coalescing operator falls back to `lastDate`. We save the latest date so non-time redraws still show the correct time.

Update the event listener to use the new name:

```
watch.addEventListener("minutechange", drawScreen);
```

## Testing in the Emulator

Click the **play** button to compile and install your watchface in the CloudPebble emulator.

Build and install your watchface:

```
$ pebble build && pebble install --emulator emery
```

### Setting the Battery Level

In the CloudPebble emulator, use the gear menu to adjust the battery level.

Use `pebble emu-battery` to change the simulated battery level:

```
$ pebble emu-battery --percent 80$ pebble emu-battery --percent 30$ pebble emu-battery --percent 10
```

You should see the bar go from green to yellow to red as the level decreases.

### Toggling the Connection

In the CloudPebble emulator, use the gear menu to toggle the connection on and off.

Use `pebble emu-bt-connection` to simulate a disconnect:

```
$ pebble emu-bt-connection --connected no$ pebble emu-bt-connection --connected yes
```

When disconnected, the red "X" should appear below the battery bar.

## Conclusion

In this part we learned how to:

1. Import and use the `Battery` sensor for charge level updates.
2. Draw a color-coded battery bar using Poco primitives.
3. Monitor connection status with `watch.connected` and the `connected` event.
4. Show a disconnect indicator.
5. Handle redraws triggered by non-time events.

Your watchface now shows the battery level and alerts you when the phone disconnects. Check your code against [the source for this part](https://github.com/coredevices/alloy-watchface-tutorial/tree/main/part3).

## What's Next?

In the next part we will add weather information by fetching data from the Open-Meteo API - our first foray into network communication.

[Go to Part 4 →](https://developer.repebble.com/tutorials/alloy-watchface-tutorial/part4.md)


---


---

# Adding Weather with Open-Meteo

Source: https://developer.repebble.com/tutorials/alloy-watchface-tutorial/part4/


---

# Adding Weather with Open-Meteo

This page contains some instructions that are different if you're using CloudPebble or if you're using the SDK locally on your computer.

Select whether you're using CloudPebble or the SDK below to show the relevant instructions!

[![](https://developer.repebble.com/assets/images/sdk/cloud.svg)
#### CloudPebble
](javascript:void();)[![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg)
#### SDK
](javascript:void();)

![](https://developer.repebble.com/assets/images/sdk/cloud.svg) Showing instructions for CloudPebble. [Not using CloudPebble?](javascript:%20void();)

![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg) Showing instructions for the SDK. [Using CloudPebble?](javascript:%20void();)

Up until now, everything in our watchface has been running entirely on the watch. In this part we take a big step: communicating with the phone to fetch live weather data from the web.

We will use the `Location` sensor to get the user's GPS coordinates, then the standard `fetch()` API to get weather data from the free [Open-Meteo](https://open-meteo.com) API (no API key needed!).

By the end, our watchface will show the current temperature and weather conditions:

#### emery

#### gabbro

 ![](https://developer.repebble.com/assets/images/tutorials/alloy-watchface-tutorial/part4~emery.png)

 ![](https://developer.repebble.com/assets/images/tutorials/alloy-watchface-tutorial/part4~gabbro.png)

This section continues from [_Part 3_](https://developer.repebble.com/tutorials/alloy-watchface-tutorial/part3.md).

## How Networking Works in Alloy

Alloy apps make HTTP requests using the `fetch()` API. Requests are proxied through PebbleKit JS (PKJS) running on the phone. This means you need:

1. The `@moddable/pebbleproxy` package installed
2. A phone connected to your Pebble with internet access

```
┌─────────────┐ ┌──────────────────┐ ┌──────────────┐
│ Watch │ │ Phone (PKJS) │ │ Internet │
│ │ │ │ │ │
│ fetch() ──┼── msg ──>│ pebbleproxy ──┼── HTTP ─>│ API server │
│ │ │ │ │ │
│ <── msg ───┼──────────┤ <── response ───┼──────────┤ │
│ │ │ │ │ │
│ Location ──┼── msg ──>│ → GPS lookup │ │ │
│ sensor │ │ → sends coords │ │ │
│ <── msg ───┼──────────┤ back to watch │ │ │
└─────────────┘ └──────────────────┘ └──────────────┘
```

## Setting Up the Network Proxy

In CloudPebble, go to the **Dependencies** section in the left sidebar and add `@moddable/pebbleproxy` as a NPM Dependency.

Install the `@moddable/pebbleproxy` package:

```
$ pebble package install @moddable/pebbleproxy
```

Click **Add New** next to **Source Files** , select **JavaScript file** , and name it `index.js`. Set up the proxy:

Create (or update) `src/pkjs/index.js` to set up the proxy:

```
const moddableProxy = require("@moddable/pebbleproxy");Pebble.addEventListener('ready', moddableProxy.readyReceived);Pebble.addEventListener('appmessage', moddableProxy.appMessageReceived);
```

That's it! The proxy handles forwarding `fetch()` requests and Location sensor data between the watch and phone. No custom location code is needed in PKJS.

## Adding the Location Capability

In CloudPebble, go to **Settings** and check **Uses Location** so the phone is allowed to access GPS.

Add the `location` capability to `package.json` so the phone is allowed to access GPS:

```
"capabilities": ["location"]
```

## Preparing the Layout

We need a weather display at the bottom of the screen. Add a weather variable near the top of `main.js`:

```
let weather = null;
```

In `drawScreen()`, add the weather display after the date, before `render.end()`:

```
// Draw weather at bottomconst weatherY = render.height - smallFont.height -(render.height \< 180 ? 6 : 20);if (weather) {const weatherStr = `${weather.temp}°C ${weather.conditions}`;width = render.getTextWidth(weatherStr, smallFont);render.drawText(weatherStr, smallFont, white,(render.width - width) / 2, weatherY);} else {const msg = "Loading...";width = render.getTextWidth(msg, smallFont);render.drawText(msg, smallFont, white,(render.width - width) / 2, weatherY);}
```

## Getting the User's Location

Alloy provides a `Location` sensor that follows the same ECMA-419 pattern as the Battery sensor we used in Part 3. Import it at the top of `main.js`:

```
import Location from "embedded:sensor/Location";
```

Create a `requestLocation()` function that opens a `Location` sensor. The `onSample` callback fires once the phone has obtained the GPS coordinates:

```
let location = null;function requestLocation() {location = new Location({onSample() {const sample = this.sample();console.log("Got location: " + sample.latitude + ", " + sample.longitude);this.close();fetchWeather(sample.latitude, sample.longitude);}});}
```

A few important things to note:

- **`this.close()`** - unlike Battery, we close the Location sensor after getting the first reading. Location is a one-shot request, not a continuous monitor. We wrap it in a function so we can request a fresh location each time we want to refresh the weather.
- **Coordinates come as floats** - `sample.latitude` and `sample.longitude` are standard decimal degree values (e.g., `37.7749`, `-122.4194`). No need to multiply or divide by 10000 like in the C tutorial.
- **The proxy handles everything** - the `@moddable/pebbleproxy` package handles the phone-side GPS lookup automatically. You don't need any custom PKJS code for location.

Compare this to the C approach where you need custom PKJS code with `navigator.geolocation`, `sendAppMessage`, integer coordinate encoding, `AppMessage` handlers, and `messageKeys` in `package.json`. With the Location sensor, it's just a few lines.

## Fetching Weather Data

Add a function to convert Open-Meteo weather codes:

```
function getWeatherDescription(code) {if (code === 0) return "Clear";if (code \<= 3) return "Cloudy";if (code \<= 48) return "Fog";if (code \<= 55) return "Drizzle";if (code \<= 57) return "Fz. Drizzle";if (code \<= 65) return "Rain";if (code \<= 67) return "Fz. Rain";if (code \<= 75) return "Snow";if (code \<= 77) return "Snow Grains";if (code \<= 82) return "Showers";if (code \<= 86) return "Snow Shwrs";if (code === 95) return "T-Storm";if (code \<= 99) return "T-Storm";return "Unknown";}
```

Now the fetch function itself. Notice it takes `latitude` and `longitude` as parameters - the Location sensor passes them directly:

```
async function fetchWeather(latitude, longitude) {try {const url = new URL("http://api.open-meteo.com/v1/forecast");url.search = new URLSearchParams({latitude,longitude,current: "temperature\_2m,weather\_code"});console.log("Fetching weather...");const response = await fetch(url);const data = await response.json();weather = {temp: Math.round(data.current.temperature\_2m),conditions: getWeatherDescription(data.current.weather\_code)};console.log("Weather: " + weather.temp + "C, " + weather.conditions);drawScreen();} catch (e) {console.log("Weather fetch error: " + e);}}
```

> **Why Open-Meteo?** Unlike many weather APIs, Open-Meteo is completely free and requires no API key. The URL is simple and the response is clean JSON.

Notice how clean this is compared to the C approach: no `XMLHttpRequest`, no manual JSON parsing callbacks. Alloy's `fetch()` with `async`/`await` makes the code straightforward.

## Automatic Refresh

To keep the weather current, trigger a refresh every hour using the `hourchange` event. This calls `requestLocation()`, which creates a new `Location` instance, gets fresh GPS coordinates, and chains into a weather fetch:

```
watch.addEventListener("hourchange", requestLocation);
```

Like `minutechange`, the `hourchange` event fires immediately when registered, so this also triggers the initial weather fetch at startup.

## Conclusion

In this part we learned how to:

1. Set up the `@moddable/pebbleproxy` package for network access.
2. Use the `Location` sensor to get GPS coordinates from the phone.
3. Use `fetch()` with `async`/`await` to call a web API.
4. Parse the Open-Meteo JSON response.
5. Display weather data on the watchface.
6. Set up automatic refresh via a time event.

Your watchface now shows live weather data! Check your code against [the source for this part](https://github.com/coredevices/alloy-watchface-tutorial/tree/main/part4).

## What's Next?

In the next part we will add support for Timeline Quick View - adapting the layout when the screen is partially obstructed.

[Go to Part 5 →](https://developer.repebble.com/tutorials/alloy-watchface-tutorial/part5.md)


---


---

# Timeline Peek

Source: https://developer.repebble.com/tutorials/alloy-watchface-tutorial/part5/


---

# Timeline Peek

This page contains some instructions that are different if you're using CloudPebble or if you're using the SDK locally on your computer.

Select whether you're using CloudPebble or the SDK below to show the relevant instructions!

[![](https://developer.repebble.com/assets/images/sdk/cloud.svg)
#### CloudPebble
](javascript:void();)[![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg)
#### SDK
](javascript:void();)

![](https://developer.repebble.com/assets/images/sdk/cloud.svg) Showing instructions for CloudPebble. [Not using CloudPebble?](javascript:%20void();)

![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg) Showing instructions for the SDK. [Using CloudPebble?](javascript:%20void();)

Pebble's Timeline Quick View can appear at the bottom of the screen to show upcoming events. When it does, it covers part of your watchface. In this part we will use the unobstructed area dimensions to gracefully adapt our layout - repositioning the time, date, and weather to fit in the remaining space.

#### emery

 ![](https://developer.repebble.com/assets/images/tutorials/alloy-watchface-tutorial/part5~emery.gif)

This section continues from [_Part 4_](https://developer.repebble.com/tutorials/alloy-watchface-tutorial/part4.md).

## How Timeline Quick View Works

Timeline Quick View is a system overlay that obstructs the bottom ~51 pixels of the screen (including a 2px border). Your watchface is not required to handle this, but adapting your layout gives users a better experience - the time, date, and weather stay visible instead of being hidden behind the overlay.

> **Note** : Timeline Quick View is not currently supported for the Round platforms (gabbro), but writing compatible code ensures your watchface handles it gracefully on all platforms.

## Using the Unobstructed Area

In the C SDK you would use `layer_get_unobstructed_bounds()` and subscribe to three separate event handlers. In Alloy, the Poco renderer exposes the unobstructed dimensions directly:

- `render.unobstructed.width` - width of the area not covered by a system overlay
- `render.unobstructed.height` - height of the area not covered by a system overlay

When there is no overlay, these are identical to `render.width` and `render.height`. When Timeline Quick View is active, `render.unobstructed.height` is smaller.

The key rule is simple: use `render.width`/`render.height` for clearing the full screen, and `render.unobstructed.width`/`render.unobstructed.height` for positioning content.

## Listening for Resize Events

When the overlay appears or disappears, the system fires a `resize` event. We just need to redraw:

```
watch.addEventListener("resize", drawScreen);
```

That is all. Unlike the C SDK where you subscribe to three separate callbacks (`.will_change`, `.change`, `.did_change`), Alloy fires a single `resize` event and you simply redraw using the current unobstructed dimensions.

## Updating the Layout

### Moving layout constants into drawScreen()

In Part 4, we precomputed the vertical positions at the top of the file:

```
// Remove these top-level constants:const blockHeight = timeFont.height + dateFont.height;const timeY = (render.height - blockHeight) / 2;const dateY = timeY + timeFont.height;
```

These values were computed once at startup using `render.height`. Since the unobstructed height can change at any time, we need to recompute them on every draw. Move them inside `drawScreen()` and use `render.unobstructed.height`:

```
function drawScreen(event) {const now = event?.date ?? lastDate;if (event?.date) lastDate = event.date;render.begin();render.fillRectangle(black, 0, 0, render.width, render.height);// Compute layout positions from unobstructed areaconst blockHeight = timeFont.height + dateFont.height;const timeY = (render.unobstructed.height - blockHeight) / 2;const dateY = timeY + timeFont.height;// ... rest of drawing code ...
```

Notice that the background fill still uses `render.width`/`render.height` to clear the entire screen, but `timeY` and `dateY` are now based on `render.unobstructed.height` so the time and date stay centered in the visible area.

### Updating drawBatteryBar()

Replace `render.width` and `render.height` with their unobstructed equivalents so the battery bar stays within the visible area:

```
function drawBatteryBar() {const barWidth = (render.unobstructed.width / 2) | 0;const barX = ((render.unobstructed.width - barWidth) / 2) | 0;const barY = render.unobstructed.height \< 180 ? 6 : 20;const barHeight = 8;// ... rest unchanged ...}
```

### Updating element positions in drawScreen()

Every element that was positioned with `render.width` or `render.height` now uses the unobstructed dimensions instead:

```
// Bluetooth indicatorif (!isConnected) {const btStr = "X";const btWidth = render.getTextWidth(btStr, smallFont);const btY = render.unobstructed.height \< 180 ? 16 : 30;render.drawText(btStr, smallFont, red,(render.unobstructed.width - btWidth) / 2, btY);}// Time - centered horizontally in unobstructed arealet width = render.getTextWidth(timeStr, timeFont);render.drawText(timeStr, timeFont, white,(render.unobstructed.width - width) / 2, timeY);// Date - centered horizontally in unobstructed areawidth = render.getTextWidth(dateStr, dateFont);render.drawText(dateStr, dateFont, white,(render.unobstructed.width - width) / 2, dateY);// Weather - positioned from bottom of unobstructed areaconst weatherY = render.unobstructed.height - smallFont.height -(render.unobstructed.height \< 180 ? 6 : 20);
```

## Alloy vs. C

| | C (UnobstructedArea API) | Alloy |
| --- | --- | --- |
| **Getting dimensions** | `layer_get_unobstructed_bounds()` | `render.unobstructed.width`/`.height` |
| **Event subscription** | Three handlers: `.will_change`, `.change`, `.did_change` | Single `resize` event |
| **Animation support** | `.change` fires during animation for smooth transitions | `resize` fires once; redraw with new dimensions |
| **Startup handling** | Must manually call handlers for initial state | Dimensions are always current |
| **Code changes** | Subscribe to service, implement 3 callbacks, store layer reference | Replace `render.width`/`.height` with `render.unobstructed.*`, add one event listener |

## Testing Timeline Quick View

You can toggle Timeline Quick View using the emulator controls in CloudPebble.

You can toggle Timeline Quick View in the emulator:

```
$ pebble emu-set-timeline-quick-view on$ pebble emu-set-timeline-quick-view off
```

When enabled, you should see the time, date, and weather squeeze together into the remaining space. When disabled, everything returns to its original position.

## Conclusion

In this part we learned how to:

1. Use `render.unobstructed.width` and `render.unobstructed.height` to find the available screen space.
2. Listen for `resize` events to redraw when the unobstructed area changes.
3. Move precomputed layout positions into the draw function so they update dynamically.
4. Keep the background fill at full screen size while positioning content in the unobstructed area.

Your watchface now adapts gracefully to Timeline Quick View. Check your code against [the source for this part](https://github.com/coredevices/alloy-watchface-tutorial/tree/main/part5).

## What's Next?

In the next part we will add user settings - letting users choose colors, toggle the date display, and pick temperature units - all persisted with `localStorage`.

[Go to Part 6 →](https://developer.repebble.com/tutorials/alloy-watchface-tutorial/part6.md)


---


---

# User Settings with localStorage and Clay

Source: https://developer.repebble.com/tutorials/alloy-watchface-tutorial/part6/


---

# User Settings with localStorage and Clay

This page contains some instructions that are different if you're using CloudPebble or if you're using the SDK locally on your computer.

Select whether you're using CloudPebble or the SDK below to show the relevant instructions!

[![](https://developer.repebble.com/assets/images/sdk/cloud.svg)
#### CloudPebble
](javascript:void();)[![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg)
#### SDK
](javascript:void();)

![](https://developer.repebble.com/assets/images/sdk/cloud.svg) Showing instructions for CloudPebble. [Not using CloudPebble?](javascript:%20void();)

![](https://developer.repebble.com/assets/images/sdk/sdk-box.svg) Showing instructions for the SDK. [Using CloudPebble?](javascript:%20void();)

The finishing touch for any great watchface is letting users make it their own. In this final part we will add user settings using `localStorage` - a simple key-value store built right into Alloy - and then add a phone-side configuration page using [Clay for Pebble](https://github.com/pebble-dev/clay) so users can change settings from their phone. Users will be able to choose background and text colors, toggle the date display, pick temperature units, and choose between 12-hour and 24-hour time formats.

Here is an example of a customized watchface:

#### emery

#### gabbro

 ![](https://developer.repebble.com/assets/images/tutorials/alloy-watchface-tutorial/part6~emery.png)

 ![](https://developer.repebble.com/assets/images/tutorials/alloy-watchface-tutorial/part6~gabbro.png)

This section continues from [_Part 5_](https://developer.repebble.com/tutorials/alloy-watchface-tutorial/part5.md).

## How localStorage Works in Alloy

Alloy provides the standard Web `localStorage` API for persistent storage. Data is saved to flash and survives app restarts. The API is straightforward:

- `localStorage.setItem(key, value)` - store a string value
- `localStorage.getItem(key)` - retrieve a value (or `null` if missing)
- `localStorage.removeItem(key)` - delete a value

Since `localStorage` only stores strings, we use `JSON.stringify()` and `JSON.parse()` to store structured data like our settings object.

## Defining Default Settings

Add a defaults object near the top of `main.js`, after the font declarations:

```
const DEFAULT\_SETTINGS = {backgroundColor: { r: 0, g: 0, b: 0 },textColor: { r: 255, g: 255, b: 255 },useFahrenheit: false,showDate: true,use24Hour: true};
```

We store colors as `{ r, g, b }` objects so they serialize cleanly to JSON.

## Loading and Saving Settings

Add two helper functions:

```
function loadSettings() {const stored = localStorage.getItem("settings");if (stored) {try {return { ...DEFAULT\_SETTINGS, ...JSON.parse(stored) };} catch (e) {console.log("Failed to parse settings");}}return { ...DEFAULT\_SETTINGS };}function saveSettings() {localStorage.setItem("settings", JSON.stringify(settings));}let settings = loadSettings();
```

The spread pattern `{ ...DEFAULT_SETTINGS, ...JSON.parse(stored) }` is important. It ensures that if we add new settings in a future version, they automatically get default values even when loading old saved data. This is the Alloy equivalent of the C pattern of calling `prv_default_settings()` before `persist_read_data()`.

## Creating Colors from Settings

Replace the hardcoded `black` and `white` color declarations with settings-driven ones:

```
let bgColor = render.makeColor(settings.backgroundColor.r,settings.backgroundColor.g, settings.backgroundColor.b);let textColor = render.makeColor(settings.textColor.r,settings.textColor.g, settings.textColor.b);function updateColors() {bgColor = render.makeColor(settings.backgroundColor.r,settings.backgroundColor.g, settings.backgroundColor.b);textColor = render.makeColor(settings.textColor.r,settings.textColor.g, settings.textColor.b);}
```

The `updateColors()` function recreates the Poco color values whenever settings change. Call it after loading new settings.

## Applying Settings to the Display

Update `drawScreen()` to use the settings-driven colors and respect the `showDate` toggle:

```
function drawScreen(event) {const now = event?.date ?? lastDate;if (event?.date) lastDate = event.date;render.begin();render.fillRectangle(bgColor, 0, 0, render.width, render.height);// ... battery bar and disconnect indicator ...// Format time as HH:MM (24h) or H:MM (12h)let hours = now.getHours();if (!settings.use24Hour) {hours = hours % 12 || 12;}const hoursStr = String(hours).padStart(2, "0");const minutes = String(now.getMinutes()).padStart(2, "0");const timeStr = `${hoursStr}:${minutes}`;// Draw timelet width = render.getTextWidth(timeStr, timeFont);render.drawText(timeStr, timeFont, textColor,(render.width - width) / 2, timeY);// Draw date if setting is enabledif (settings.showDate) {// ... date drawing code ...render.drawText(dateStr, dateFont, textColor,(render.width - width) / 2, dateY);}// ... weather display ...render.end();}
```

The key changes: - `bgColor` replaces `black` for the background fill - `textColor` replaces `white` for all text drawing - The date block is wrapped in `if (settings.showDate)` - Time formatting respects the `use24Hour` setting - when disabled, hours are converted to 12-hour format using `hours % 12 || 12` (the `|| 12` turns midnight's `0` into `12`)

Also update the battery bar border to use `textColor` instead of hardcoded white, so it matches the user's color choice:

```
function drawBatteryBar() {// ...render.fillRectangle(textColor, barX, barY, barWidth, barHeight);render.fillRectangle(bgColor, barX + 1, barY + 1, barWidth - 2, barHeight - 2);// ...}
```

## Temperature Unit Support

Update the weather display to show the correct unit:

```
if (weather) {const unit = settings.useFahrenheit ? "F" : "C";const weatherStr = `${weather.temp}°${unit} ${weather.conditions}`;// ...}
```

In `fetchWeather()`, pass the unit preference to Open-Meteo so the API returns the temperature in the correct unit directly:

```
async function fetchWeather(latitude, longitude) {// ...const params = {latitude,longitude,current: "temperature\_2m,weather\_code"};if (settings.useFahrenheit) {params.temperature\_unit = "fahrenheit";}const url = new URL("https://api.open-meteo.com/v1/forecast");url.search = new URLSearchParams(params);// ...}
```

Open-Meteo supports a `temperature_unit` parameter natively, so we do not need to convert on the watch - the API handles it for us.

## Caching Weather Data

Since weather data is expensive to fetch (it requires a phone connection and network request), we cache it in `localStorage` so the watchface can show recent weather immediately on startup:

```
function loadCachedWeather() {const cached = localStorage.getItem("weather");const cachedTime = localStorage.getItem("weatherTime");if (cached && cachedTime) {const age = Date.now() - Number(cachedTime);// Use cache if less than 1 hour oldif (age \< 60 \* 60 \* 1000) {try {weather = JSON.parse(cached);console.log("Using cached weather");return true;} catch (e) {console.log("Failed to parse cached weather");}}}return false;}function saveWeather() {if (weather) {localStorage.setItem("weather", JSON.stringify(weather));localStorage.setItem("weatherTime", String(Date.now()));}}
```

Call `loadCachedWeather()` at startup, and call `saveWeather()` at the end of a successful `fetchWeather()`:

```
// At module levelloadCachedWeather();// Inside fetchWeather(), after setting weather:saveWeather();drawScreen();
```

This gives users instant weather display on app launch instead of "Loading..." while waiting for the phone connection and API response.

## Adding a Settings Page with Clay

So far our settings only have default values and no way for the user to change them. Let's add a phone-side configuration page using [Clay for Pebble](https://github.com/pebble-dev/clay). Clay generates a settings UI on the phone from a simple JSON definition and sends the values to the watch via AppMessage - the same mechanism used by the C tutorial.

## Installing Clay

In CloudPebble, go to the **Dependencies** section in the left sidebar and add `@rebble/clay` as a NPM Dependency.

Clay is available as a Pebble Package. Install it from your project directory:

```
$ pebble package install @rebble/clay
```

This adds `@rebble/clay` to the `dependencies` in `package.json`.

## Enabling Configuration

In CloudPebble, go to **Settings** and tick the **Configurable** checkbox so the gear icon appears next to your watchface in the phone app.

For the gear icon to appear next to your watchface in the phone app, add `configurable` to the `capabilities` array in `package.json`:

```
"capabilities": ["location","configurable"]
```

## Defining Message Keys

In CloudPebble, go to **Settings** and add the following message keys in the **PebbleKit JS Message Keys** section: `BackgroundColor`, `TextColor`, `TemperatureUnit`, `ShowDate`, and `HourFormat`.

Clay sends settings to the watch as AppMessage key-value pairs. Add message keys for each setting to `package.json`:

```
"messageKeys": ["BackgroundColor","TextColor","TemperatureUnit","ShowDate","HourFormat"]
```

These keys are used by Clay in the PKJS layer and by the `Message` class on the watch to identify which setting is being sent.

## Creating the Clay Configuration

Click **Add New** next to **Source Files** , select **JavaScript file** , and name it `config.js`. Clay uses a simple JSON array of sections and fields:

Create `src/pkjs/config.js` with the configuration definition. Clay uses a simple JSON array of sections and fields:

```
module.exports = [{"type": "heading","defaultValue": "Watchface Settings"},{"type": "text","defaultValue": "Customize your watchface appearance and preferences."},{"type": "section","items": [{"type": "heading","defaultValue": "Colors"},{"type": "color","messageKey": "BackgroundColor","defaultValue": "0x000000","label": "Background Color"},{"type": "color","messageKey": "TextColor","defaultValue": "0xFFFFFF","label": "Text Color"}]},{"type": "section","items": [{"type": "heading","defaultValue": "Preferences"},{"type": "toggle","messageKey": "TemperatureUnit","label": "Use Fahrenheit","defaultValue": false},{"type": "toggle","messageKey": "ShowDate","label": "Show Date","defaultValue": true},{"type": "toggle","messageKey": "HourFormat","label": "Use 24-Hour Format","defaultValue": true}]},{"type": "submit","defaultValue": "Save Settings"}];
```

This is the same configuration used in the C tutorial. Each `messageKey` matches a key in `package.json`. The `color` type provides a color picker and `toggle` gives a switch.

## Initializing Clay in PKJS

Open your JavaScript file in the CloudPebble editor and initialize Clay before the proxy:

Update `src/pkjs/index.js` to initialize Clay before the proxy:

```
var Clay = require('@rebble/clay');var clayConfig = require('./config');var clay = new Clay(clayConfig);const moddableProxy = require("@moddable/pebbleproxy");Pebble.addEventListener('ready', moddableProxy.readyReceived);Pebble.addEventListener('appmessage', moddableProxy.appMessageReceived);
```

Clay automatically handles the `showConfiguration` and `webviewClosed` events (opening the settings page and sending results back). The proxy continues to handle `ready` and `appmessage` for fetch and location requests from the watch. There is no conflict since they use different event types.

## Receiving Settings on the Watch

When the user saves settings on the phone, Clay sends them as an AppMessage. On the watch side, we use the `Message` class from `pebble/message` to receive them. Add the import at the top of `main.js`:

```
import Message from "pebble/message";
```

Then add a `Message` instance at the end of the file:

```
const message = new Message({keys: ["BackgroundColor", "TextColor", "TemperatureUnit", "ShowDate", "HourFormat"],onReadable() {const msg = this.read();const bg = msg.get("BackgroundColor");if (bg !== undefined) {settings.backgroundColor = { r: (bg \>\> 16) & 0xFF, g: (bg \>\> 8) & 0xFF, b: bg & 0xFF };}const tc = msg.get("TextColor");if (tc !== undefined) {settings.textColor = { r: (tc \>\> 16) & 0xFF, g: (tc \>\> 8) & 0xFF, b: tc & 0xFF };}const tu = msg.get("TemperatureUnit");if (tu !== undefined) {settings.useFahrenheit = tu === 1;}const sd = msg.get("ShowDate");if (sd !== undefined) {settings.showDate = sd === 1;}const hf = msg.get("HourFormat");if (hf !== undefined) {settings.use24Hour = hf === 1;}saveSettings();updateColors();drawScreen();// Re-fetch weather if temperature unit changedif (tu !== undefined) {requestLocation();}}});
```

The `keys` array tells `Message` which AppMessage keys to listen for - these must match the `messageKeys` in `package.json`.

Clay sends colors as `0x00RRGGBB` int32 values. We extract the red, green, and blue components with bit shifts:

- Red: `(value >> 16) & 0xFF`
- Green: `(value >> 8) & 0xFF`
- Blue: `value & 0xFF`

Toggles arrive as int32 values where `1` means on and `0` means off.

After updating the settings object, we save to `localStorage`, recreate the Poco color values with `updateColors()`, and redraw the screen. If the temperature unit changed, we also re-fetch weather so the API returns values in the correct unit.

## Trying It Out

Click the **play** button to compile and install, then tap the gear icon in the emulator to open the settings page.

Build and install your watchface, then use `pebble emu-app-config` to open the settings page in your browser:

```
$ pebble build && pebble install --emulator emery$ pebble emu-app-config
```

Try changing the background color, text color, and toggling the date, temperature unit, and hour format - you should see the watchface update immediately.

![Settings page on phone](https://developer.repebble.com/assets/images/tutorials/watchface-tutorial/part6-settings.gif)

## Alloy vs. C Settings

| | C (Clay) | Alloy (Clay + localStorage) |
| --- | --- | --- |
| **Settings UI** | Clay JSON config on phone | Same Clay JSON config on phone |
| **Phone-side code** | Clay init in PKJS | Clay init + proxy in PKJS |
| **Receiving settings** | `inbox_received_callback` with `dict_find` | `Message` class with `onReadable` |
| **Storage** | `persist_write_data()` / `persist_read_data()` | `localStorage.setItem()` / `getItem()` |
| **Serialization** | Raw struct bytes | JSON strings |
| **New fields** | Must call defaults before load | Spread operator merges defaults |

The phone-side Clay setup is identical between C and Alloy - the same `config.js` works for both. The difference is on the watch side: C uses `dict_find` in an inbox callback to extract values, while Alloy uses the `Message` class with a readable callback.

## Conclusion

Congratulations! You have built a complete, feature-rich Pebble watchface in Alloy. Here is everything it includes:

1. **Digital time display** with the Jersey font and 12h/24h format option.
2. **Date display** that can be toggled on/off.
3. **Live weather** from Open-Meteo (no API key needed).
4. **Battery meter** with color-coded levels.
5. **Bluetooth disconnect** indicator.
6. **User settings** persisted with `localStorage`.
7. **Weather caching** for instant startup display.
8. **Clay configuration** for colors and preferences.

In this final part we learned how to:

- Use `localStorage` for persistent key-value storage.
- Define default settings with a spread-merge pattern.
- Apply color, display, and time format preferences dynamically.
- Pass unit preferences to the Open-Meteo API.
- Cache API responses for faster startup.
- Install and configure Clay for a phone-side settings page.
- Receive Clay settings on the watch with the `Message` class.
- Parse color and toggle values from AppMessages.

Check your code against [the source for this part](https://github.com/coredevices/alloy-watchface-tutorial/tree/main/part6). Now it is time to [_publish your watchface_](https://developer.repebble.com/guides/appstore-publishing.md) in the Pebble appstore.


---


---

# Vector Animations

Source: https://developer.repebble.com/tutorials/advanced/vector-animations/


---

# Vector Animations

Some of the best Pebble apps make good use of the [`Animation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation") and the [`Graphics Context`](https://developer.repebble.com/docs/c/Graphics.md "Graphics") to create beautiful and eye-catching user interfaces that look better than those created with just the standard [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") types.

Taking a good design a step further may involve using the [`Draw Commands`](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md "Draw Commands") API to load vector icons and images, and to animate them on a point-by-point basis at runtime. An additional capability of the [`Draw Commands`](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md "Draw Commands") API is the draw command sequence, allowing multiple frames to be incorporated into a single resource and played out frame by frame.

This tutorial will guide you through the process of using these types of image files in your own projects.

## What Are Vector Images?

As opposed to bitmaps which contain data for every pixel to be drawn, a vector file contains only instructions about points contained in the image and how to draw lines connecting them up. Instructions such as fill color, stroke color, and stroke width are also included.

Vector images on Pebble are implemented using the [`Draw Commands`](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md "Draw Commands") APIs, which load and display PDC (Pebble Draw Command) images and sequences that contain sets of these instructions. An example is the weather icon used in weather timeline pins. The benefit of using vector graphics for this icon is that is allows the image to stretch in the familiar manner as it moves between the timeline view and the pin detail view:

![weather](https://developer.repebble.com/assets/images/tutorials/advanced/weather.png)

By including two or more vector images in a single file, an animation can be created to enable fast and detailed animated sequences to be played. Examples can be seen in the Pebble system UI, such as when an action is completed:

![action-completed](https://developer.repebble.com/assets/images/tutorials/advanced/action-completed.gif)

The main benefits of vectors over bitmaps for simple images and icons are:

- Smaller resource size - instructions for joining points are less memory expensive than per-pixel bitmap data.

- Flexible rendering - vector images can be rendered as intended, or manipulated at runtime to move the individual points around. This allows icons to appear more organic and life-like than static PNG images. Scaling and distortion is also made possible.

- Longer animations - a side benefit of taking up less space is the ability to make animations longer.

However, there are also some drawbacks to choosing vector images in certain cases:

- Vector files require more specialized tools to create than bitmaps, and so are harder to produce.

- Complicated vector files may take more time to render than if they were simply drawn per-pixel as a bitmap, depending on the drawing implementation.

## Creating Compatible Files

The file format of vector image files on Pebble is the PDC (Pebble Draw Command) format, which includes all the instructions necessary to allow drawing of vectors. These files are created from compatible SVG (Scalar Vector Graphics) files using the [`svg2pdc`](https://github.com/pebble-examples/cards-example/blob/master/tools/svg2pdc.py) tool.

 Pebble Draw Command files can only be used from app resources, and cannot be created at runtime. 

To convert an SVG file to a PDC image of the same name:

```
$ python svg2pdc.py image.svg
```

To create a PDCS (Pebble Draw Command Sequence) from individual SVG frames, specify the directory containing the frames with the `--sequence` flag when running `svg2pdc`:

```
$ ls frames/1.svg2.svg3.svg4.svg5.svg

$ python svg2pdc.py --sequence frames/
```

In the example above, this will create an output file in the `frames` directory called `frames.pdc` that contains draw command data for the complete animation.

**Limitations**

The `svg2pdc` tool currently supports SVG files that use **only** the following elements: `g`, `layer`, `path`, `rect`, `polyline`, `polygon`, `line`, `circle`.

We recommend using Adobe Illustrator to create compatible SVG icons and images.

For simplicity, compatible image and sequence files will be provided for you to use in your own project.

## Getting Started

Begin a new project using `pebble new-project` and create a simple app that pushes a blank [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window"), such as the example below:

```
#include \<pebble.h\>static Window \*s\_main\_window;static void main\_window\_load(Window \*window) {Layer \*window\_layer = window\_get\_root\_layer(window);GRect bounds = layer\_get\_bounds(window\_layer);}static void main\_window\_unload(Window \*window) {}static void init() {s\_main\_window = window\_create();window\_set\_window\_handlers(s\_main\_window, (WindowHandlers) {.load = main\_window\_load,.unload = main\_window\_unload,});window\_stack\_push(s\_main\_window, true);}static void deinit() {window\_destroy(s\_main\_window);}int main() {init();app\_event\_loop();deinit();}
```

## Drawing a PDC Image

For this tutorial, use the example [`weather_image.pdc`](https://developer.repebble.com/assets/other/weather_image.pdc) file provided.

Add the PDC file to your project resources in `package.json` as shown below. Set the 'name' field to `WEATHER_IMAGE`, and the 'type' field to `raw`. The file is assumed to be called `weather_image.pdc`:

```
"media": [{"type": "raw","name": "WEATHER\_IMAGE","file": "weather\_image.pdc"}]
```

Drawing a Pebble Draw Command image is just as simple as drawing a normal PNG image to a graphics context, requiring only one draw call. First, load the `.pdc` file from resources, for example with the `name` defined as `WEATHER_IMAGE`, as shown below.

Declare a pointer of type [`GDrawCommandImage`](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage "GDrawCommandImage") at the top of the file:

```
static GDrawCommandImage \*s\_command\_image;
```

Create and assign the [`GDrawCommandImage`](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage "GDrawCommandImage") in `init()`, before calling `window_stack_push()`:

```
static void init() {/\* ... \*/// Create the object from resource files\_command\_image = gdraw\_command\_image\_create\_with\_resource(RESOURCE\_ID\_WEATHER\_IMAGE);/\* ... \*/}
```

Next, define the [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc") that will be used to draw the PDC image:

```
static void update\_proc(Layer \*layer, GContext \*ctx) {// Set the origin offset from the context for drawing the imageGPoint origin = GPoint(10, 20);// Draw the GDrawCommandImage to the GContextgdraw\_command\_image\_draw(ctx, s\_command\_image, origin);}
```

Next, create a [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") to display the image:

```
static Layer \*s\_canvas\_layer;
```

Next, set the [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc") that will do the rendering and add it to the desired [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window"):

```
static void main\_window\_load(Window \*window) {/\* ... \*/// Create the canvas Layers\_canvas\_layer = layer\_create(GRect(30, 30, bounds.size.w, bounds.size.h));// Set the LayerUpdateProclayer\_set\_update\_proc(s\_canvas\_layer, update\_proc);// Add to parent Windowlayer\_add\_child(window\_layer, s\_canvas\_layer);}
```

Finally, don't forget to free the memory used by the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window")'s sub-components in `main_window_unload()`:

```
static void main\_window\_unload(Window \*window) {layer\_destroy(s\_canvas\_layer);gdraw\_command\_image\_destroy(s\_command\_image);}
```

When run, the PDC image will be loaded, and rendered in the [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc"). To put the image into contrast, we will finally change the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") background color after `window_create()`:

```
window\_set\_background\_color(s\_main\_window, GColorBlueMoon);
```

The result will look similar to the example shown below.

![weather-image](https://developer.repebble.com/assets/images/tutorials/advanced/weather-image.png)

## Playing a PDC Sequence

The [`GDrawCommandSequence`](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence "GDrawCommandSequence") API allows developers to use vector graphics as individual frames in a larger animation. Just like [`GDrawCommandImage`](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandImage "GDrawCommandImage")s, each [`GDrawCommandFrame`](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandFrame "GDrawCommandFrame") is drawn to a graphics context in a [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc").

For this tutorial, use the example [`clock_sequence.pdc`](https://developer.repebble.com/assets/other/clock_sequence.pdc) file provided.

Begin a new app, with a C file containing the [template](#getting-started) provided above.

Next, add the file as a `raw` resource in the same way as for a PDC image, for example with the `name` field specified in `package.json` as `CLOCK_SEQUENCE`.

```
"media": [{"type": "raw","name": "CLOCK\_SEQUENCE","file": "clock\_sequence.pdc"}]
```

Load the PDCS in your app by first declaring a [`GDrawCommandSequence`](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence "GDrawCommandSequence") pointer:

```
static GDrawCommandSequence \*s\_command\_seq;
```

Next, initialize the object in `init()` before calling `window_stack_push()`:

```
static void init() {/\* ... \*/// Load the sequences\_command\_seq = gdraw\_command\_sequence\_create\_with\_resource(RESOURCE\_ID\_CLOCK\_SEQUENCE);/\* ... \*/}
```

Get the next frame and draw it in the [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc"). Then register a timer to draw the next frame:

```
// Milliseconds between frames#define DELTA 13static int s\_index = 0;/\* ... \*/static void next\_frame\_handler(void \*context) {// Draw the next framelayer\_mark\_dirty(s\_canvas\_layer);// Continue the sequenceapp\_timer\_register(DELTA, next\_frame\_handler, NULL);}static void update\_proc(Layer \*layer, GContext \*ctx) {// Get the next frameGDrawCommandFrame \*frame = gdraw\_command\_sequence\_get\_frame\_by\_index(s\_command\_seq, s\_index);// If another frame was found, draw itif (frame) {gdraw\_command\_frame\_draw(ctx, s\_command\_seq, frame, GPoint(0, 30));}// Advance to the next frame, wrapping if neccessaryint num\_frames = gdraw\_command\_sequence\_get\_num\_frames(s\_command\_seq);s\_index++;if (s\_index == num\_frames) {s\_index = 0;}}
```

Next, create a new [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") to utilize the [`LayerUpdateProc`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#LayerUpdateProc "LayerUpdateProc") and add it to the desired [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window").

Create the `Window` pointer:

```
static Layer \*s\_canvas\_layer;
```

Next, create the [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") and assign it to the new pointer. Set its update procedure and add it to the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window"):

```
static void main\_window\_load(Window \*window) {// Get Window informationLayer \*window\_layer = window\_get\_root\_layer(window);GRect bounds = layer\_get\_bounds(window\_layer);// Create the canvas Layers\_canvas\_layer = layer\_create(GRect(30, 30, bounds.size.w, bounds.size.h));// Set the LayerUpdateProclayer\_set\_update\_proc(s\_canvas\_layer, update\_proc);// Add to parent Windowlayer\_add\_child(window\_layer, s\_canvas\_layer);}
```

Start the animation loop using a timer at the end of initialization:

```
// Start the animationapp\_timer\_register(DELTA, next\_frame\_handler, NULL);
```

Finally, remember to destroy the [`GDrawCommandSequence`](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#GDrawCommandSequence "GDrawCommandSequence") and [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") in `main_window_unload()`:

```
static void main\_window\_unload(Window \*window) {layer\_destroy(s\_canvas\_layer);gdraw\_command\_sequence\_destroy(s\_command\_seq);}
```

When run, the animation will be played by the timer at a framerate dictated by `DELTA`, looking similar to the example shown below:

![pdcs-example](https://developer.repebble.com/assets/images/tutorials/advanced/pdcs-example.gif)

## What's Next?

You have now learned how to add vector images and animations to your apps. Complete examples for these APIs are available under the `pebble-examples` GitHub organization:

- [`pdc-image`](https://github.com/pebble-examples/pdc-image) - Example implementation of a Pebble Draw Command Image.

- [`pdc-sequence`](https://github.com/pebble-examples/pdc-sequence) - Example implementation of a Pebble Draw Command Sequence animated icon.

More advanced tutorials will be added here in the future, so keep checking back!


---


---

# Use CloudPebble

Source: https://developer.repebble.com/sdk/cloud/

CloudPebble is the fastest way to get started building Pebble apps and watchfaces - no installation required! It runs entirely in your browser.

[Go to CloudPebble](https://cloudpebble.repebble.com)

## What's included

CloudPebble is a browser-based IDE with the Pebble SDK built in. Write code, compile, and install apps on your watch or the emulator from your browser.

- **Code editor** with code completion, syntax error checking, and inline API documentation
- **Built-in compiler** - one-click build with errors linked to source lines
- **Emulator** - run your app on a virtual Pebble watch in the browser or on a server
- **On-device install** - install on your watch through the Pebble mobile app
- **Resource management** - manage images, fonts, and data files through a graphical interface
- **GitHub integration** - import from, pull from and push to GitHub repositories
- **Package support** - add dependencies from the npm package registry
- **Publishing** - submit apps to the Pebble appstore from the IDE

## Signing in

CloudPebble uses your Pebble account, the same account as the Pebble mobile app. Click **Log in with your Pebble account** and sign in with Google, GitHub or Apple. The account is also used for the Developer Connection and for publishing, so no further sign-in is needed for those.

## Project types

The **Create New Project** dialog offers three project types:

- **Pebble C SDK** - the primary language for Pebble apps and watchfaces. Builds for every platform.
- **JavaScript SDK (beta)** - [Alloy](https://developer.repebble.com/guides/alloy.md), a JavaScript framework based on the Moddable SDK, with the Piu UI framework for component-based layouts and the Poco renderer for custom graphics. This is the default type. Alloy projects build for Pebble Time 2 (emery) and Pebble Round 2 (gabbro) only; the other platforms are not offered in the project settings.
- **Pebble Package** - a reusable library of C code, JavaScript and resources that other projects can depend on. See the [Pebble Packages guides](https://developer.repebble.com/guides/pebble-packages.md).

The **Template** list fills a new project with a sample app, an empty project, or one of the SDK demos. JavaScript SDK projects have their own template list.

Project settings such as the app kind, target platforms, UUID, capabilities and message keys are edited in the **Settings** pane. CloudPebble generates `package.json` from these settings; the file itself cannot be edited.

## Importing a project

Click **Import** on the project list to bring in an existing project:

- **Upload Zip** - a zip file containing a standard Pebble project with its `package.json` or `appinfo.json`.
- **Import from GitHub** - enter the repository URL and optionally a branch. Public repositories need no GitHub sign-in. Tick **Use as Git remote** to keep the project linked for pull and push, which does need the **GitHub Repo Sync** link in your account settings.

A link of the form `https://cloudpebble.repebble.com/ide/import/github/<user>/<repo>` opens the import dialog prefilled, and `https://cloudpebble.repebble.com/ide/gist/<gist id>` creates a project from a GitHub gist. Use these to share a project from a README.

## Building and running

**Build & Run** in the sidebar compiles the project. Under **Run On** , pick **Emulator** and one of the seven platforms, or **Phone** to install on a connected watch through the [Developer Connection](https://developer.repebble.com/guides/tools-and-resources/developer-connection.md). **View app logs** streams the app's log output and **Screenshot** saves an image of the watch display.

The emulator can run in two places. The **Emulator** option in your account settings chooses between **In browser (fast, no server)** and **Cloud (server QEMU)**. The in-browser emulator starts faster and supports all platforms, screenshots, app logs and the sensor controls. It always uses your computer's clock, so the time cannot be changed, and audio only plays for emery and flint. The cloud emulator is the default.

## Timeline

The **Timeline (Preview)** pane inserts a timeline pin into the emulator. Paste the pin JSON, which needs `id`, `time` and `layout`, and click **Insert pin**. **Delete pin** removes it again. Pins can only be sent to the emulator, not to a watch. See the [Pin Structure](https://developer.repebble.com/guides/pebble-timeline/pin-structure.md) guide for the format.

## Publishing

The **Publish** pane submits a C or JavaScript SDK project to the Pebble appstore using the most recent successful build. It captures screenshots from the emulator or accepts uploads, and creates either a new listing or a new release of an existing app. Read [Publishing an App](https://developer.repebble.com/guides/appstore-publishing/publishing-an-app.md) for the details.

## Getting started

1. Go to [cloudpebble.repebble.com](https://cloudpebble.repebble.com) and sign in
2. Create a new project and choose your project type
3. Write your code and click the compile button to build
4. Test in the built-in emulator, or install on your watch via the [Pebble mobile app](https://repebble.com/app)

## Learn more

- [Build a watchface with JavaScript (Alloy)](https://developer.repebble.com/tutorials/alloy-watchface-tutorial/) - step-by-step tutorial
- [Build a watchface with C](https://developer.repebble.com/tutorials/watchface-tutorial/) - step-by-step tutorial
- [Example apps](https://developer.repebble.com/examples.md) - browse example projects
- [Alloy guides](https://developer.repebble.com/guides/alloy.md) - in-depth guides for JavaScript development with Alloy, including Moddable example apps


---


---

# Watchfaces

Source: https://developer.repebble.com/guides/alloy/watchfaces/

Watchfaces are a special type of Pebble app that displays the current time. Alloy makes it easy to create custom watchfaces using either Poco or Piu.

> **Note** : All code in this guide runs on the watch in `src/embeddedjs/main.js` unless otherwise noted.

## Configuration

To create a watchface, set `watchface` to `true` in your `package.json`:

```
{"pebble": {"watchapp": {"watchface": true}}}
```

## Time Events

Subscribe to time change events using the `watch` global. The event callback receives a `Date` instance for the current time:

```
// Called every secondwatch.addEventListener("secondchange", e =\> {updateDisplay(e.date);});// Called every minutewatch.addEventListener("minutechange", e =\> {updateDisplay(e.date);});
```

Use `secondchange` for watchfaces that show seconds, and `minutechange` for those that only show hours and minutes (saves battery). The callback is also invoked immediately when the event listener is installed, so there is no need to call your display function separately at startup.

## Basic Watchface

Here's a simple digital watchface:

```
import Poco from "commodetto/Poco";const render = new Poco(screen);const font = new render.Font("Bitham-Black", 30);const black = render.makeColor(0, 0, 0);const white = render.makeColor(255, 255, 255);function draw(e) {render.begin();render.fillRectangle(white, 0, 0, render.width, render.height);// Get current time as HH:MM:SSconst time = e.date.toTimeString().slice(0, 8);// Center the textconst width = render.getTextWidth(time, font);const x = (render.width - width) / 2;const y = (render.height - font.height) / 2;render.drawText(time, font, black, x, y);render.end();}watch.addEventListener("secondchange", draw);
```

## Getting Time Components

Use the `Date` provided by the event to get individual time components:

```
function getTimeComponents(date) {return {hours: date.getHours(),// 0-23minutes: date.getMinutes(),// 0-59seconds: date.getSeconds(),// 0-59day: date.getDate(),// 1-31month: date.getMonth(),// 0-11year: date.getFullYear(),// e.g., 2025dayOfWeek: date.getDay()// 0-6 (Sunday=0)};}
```

### Formatting Time

```
function formatTime(hours, minutes) {const h = String(hours).padStart(2, "0");const m = String(minutes).padStart(2, "0");return `${h}:${m}`;}function format12Hour(hours, minutes) {const period = hours \>= 12 ? "PM" : "AM";const h = hours % 12 || 12;const m = String(minutes).padStart(2, "0");return `${h}:${m} ${period}`;}
```

## Watchface with Date

```
import Poco from "commodetto/Poco";const render = new Poco(screen);const timeFont = new render.Font("Leco-Regular", 42);const dateFont = new render.Font("Gothic-Regular", 18);const black = render.makeColor(0, 0, 0);const white = render.makeColor(255, 255, 255);const DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun","Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];function draw(e) {const now = e.date;render.begin();render.fillRectangle(white, 0, 0, render.width, render.height);// Time (HH:MM)const hours = String(now.getHours()).padStart(2, "0");const minutes = String(now.getMinutes()).padStart(2, "0");const timeStr = `${hours}:${minutes}`;let width = render.getTextWidth(timeStr, timeFont);render.drawText(timeStr, timeFont, black,(render.width - width) / 2,(render.height - timeFont.height) / 2 - 15);// Date (e.g., "Mon, Jan 15")const dayName = DAYS[now.getDay()];const monthName = MONTHS[now.getMonth()];const dateStr = `${dayName}, ${monthName} ${now.getDate()}`;width = render.getTextWidth(dateStr, dateFont);render.drawText(dateStr, dateFont, black,(render.width - width) / 2,(render.height - dateFont.height) / 2 + 30);render.end();}watch.addEventListener("minutechange", draw);
```

## Analog Watchface Concepts

For analog watchfaces, calculate hand positions based on time:

```
function getHandAngles(now) {const hours = now.getHours() % 12;const minutes = now.getMinutes();const seconds = now.getSeconds();// Angles in degrees (0 = 12 o'clock)const secondAngle = seconds \* 6;// 360/60 = 6 degrees per secondconst minuteAngle = minutes \* 6 + seconds \* 0.1;const hourAngle = hours \* 30 + minutes \* 0.5; // 360/12 = 30 degrees per hourreturn { hourAngle, minuteAngle, secondAngle };}
```

### Drawing Clock Hands

```
function drawHand(cx, cy, angle, length, color, thickness) {// Convert angle to radians (0 degrees = up)const radians = (angle - 90) \* Math.PI / 180;const endX = cx + Math.cos(radians) \* length;const endY = cy + Math.sin(radians) \* length;render.drawLine(cx, cy, endX, endY, color, thickness);}function drawAnalogClock(e) {const cx = render.width / 2;const cy = render.height / 2;const { hourAngle, minuteAngle, secondAngle } = getHandAngles(e.date);render.begin();render.fillRectangle(white, 0, 0, render.width, render.height);// Hour handdrawHand(cx, cy, hourAngle, 35, black, 4);// Minute handdrawHand(cx, cy, minuteAngle, 55, black, 3);// Second handdrawHand(cx, cy, secondAngle, 60, red, 1);// Center dotrender.drawCircle(black, cx, cy, 4, 0, 360);render.end();}
```

## Using Piu for Watchfaces

You can also build watchfaces with the Piu framework:

```
import {} from "piu/MC";const backgroundSkin = new Skin({ fill: "white" });const timeStyle = new Style({ font: "42px Bitham-Black", color: "black" });class ClockBehavior extends Behavior {onDisplaying(label) {this.updateTime(label);}updateTime(label, date) {const h = String(date.getHours()).padStart(2, "0");const m = String(date.getMinutes()).padStart(2, "0");label.string = `${h}:${m}`;}}const WatchfaceApp = Application.template($ =\> ({skin: backgroundSkin,contents: [Label($, {anchor: "TIME",style: timeStyle,Behavior: ClockBehavior})],Behavior: class extends Behavior {onCreate(app, data) {this.data = data;watch.addEventListener("minutechange", e =\> {this.data.TIME.delegate("updateTime", e.date);});}}}));export default new WatchfaceApp({}, {});
```

## Battery and Connection Status

Good watchfaces show battery and connection status:

```
import Battery from "embedded:sensor/Battery";let batteryPercent = 100;let isConnected = false;// Battery monitoringconst battery = new Battery({onSample() {batteryPercent = this.sample().percent;updateDisplay();}});batteryPercent = battery.sample().percent;// Connection monitoringfunction checkConnection() {isConnected = watch.connected.app;console.log("Connected: " + isConnected);updateDisplay();}watch.addEventListener('connected', checkConnection);checkConnection();function drawStatusBar() {// Battery indicatorconst batteryText = batteryPercent + "%";render.drawText(batteryText, smallFont, gray, 10, 5);// Connection indicator (show X when disconnected)if (!isConnected) {render.drawText("X", smallFont, gray, render.width - 20, 5);}}
```

## Performance Tips

1. **Use minutechange when possible** : Updating every minute instead of every second significantly improves battery life.

2. **Minimize redraw area** : Use `render.begin(x, y, w, h)` to only update changed portions of the screen.

3. **Precompute values** : Calculate font sizes, positions, and colors once at startup.

4. **Avoid complex calculations in draw** : Do math outside the render begin/end block when possible.

5. **Use the provided Date** : Use the `Date` instance from the event instead of creating your own.

## Complete Example: Minimal Watchface

```
import Poco from "commodetto/Poco";import Battery from "embedded:sensor/Battery";const render = new Poco(screen);const timeFont = new render.Font("Leco-Regular", 42);const dateFont = new render.Font("Gothic-Regular", 18);const black = render.makeColor(0, 0, 0);const white = render.makeColor(255, 255, 255);const gray = render.makeColor(128, 128, 128);const DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday","Thursday", "Friday", "Saturday"];let batteryPercent = 100;const battery = new Battery({onSample() {batteryPercent = this.sample().percent;}});batteryPercent = battery.sample().percent;function draw(e) {const now = e.date;render.begin();render.fillRectangle(black, 0, 0, render.width, render.height);// Timeconst h = String(now.getHours()).padStart(2, "0");const m = String(now.getMinutes()).padStart(2, "0");const timeStr = `${h}:${m}`;let width = render.getTextWidth(timeStr, timeFont);render.drawText(timeStr, timeFont, white,(render.width - width) / 2,(render.height / 2) - timeFont.height);// Day of weekconst dayStr = DAYS[now.getDay()];width = render.getTextWidth(dayStr, dateFont);render.drawText(dayStr, dateFont, gray,(render.width - width) / 2,(render.height / 2) + 10);// Batteryconst batteryStr = `${batteryPercent}%`;width = render.getTextWidth(batteryStr, dateFont);render.drawText(batteryStr, dateFont, gray,(render.width - width) / 2,render.height - dateFont.height - 10);render.end();}watch.addEventListener("minutechange", draw);
```

## Examples

The [Pebble Examples](https://github.com/Moddable-OpenSource/pebble-examples) repository includes watchface examples:

- [`hellowatchface`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/hellowatchface) - simple digital watchface using Poco
- [`piu/watchfaces/cupertino`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/piu/watchfaces/cupertino) - classic macOS cursor clock
- [`piu/watchfaces/london`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/piu/watchfaces/london) - Big Ben-inspired analog watchface
- [`piu/watchfaces/helsinki`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/piu/watchfaces/helsinki) - Nokia style digital watchface
- [`piu/watchfaces/redmond`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/piu/watchfaces/redmond) - classic Windows clock
- [`piu/watchfaces/zurich`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/piu/watchfaces/zurich) - Swiss train station clock


---


---

# GDB tutorial

Source: https://developer.repebble.com/pebbleos/docs/development/debugging/gdb_tutorial/

This tutorial debugs the firmware in the emulator with GDB, on the command line. Nothing in it needs a watch, and on a watch only starting the session differs: see [On a watch](#on-a-watch). The native simulator runs under LLDB on macOS, with the same steps in other words: see [In the native simulator](#in-the-native-simulator).

## Start a session

Build the firmware for the emulator and start it:

```
pbl configure --board qemu_emery
pbl build
pbl run
```

In another terminal, attach GDB:

```
pbl debug
```

GDB stops the firmware wherever it was, most of the time idling:

```
Remotedebuggingusing:1233arch\_cpu\_idle()at./kernel/arch/arm/include/pbl\_arch\_idle.h:1616\_\_asmvolatile("isb 0xf":::"memory");(gdb)
```

The emulator is frozen until `continue`. `Ctrl-C` stops it again, and `quit` detaches GDB and leaves the firmware running.

## Look at the threads

Each kernel thread is a GDB thread, with its name and state:

```
(gdb)infothreadsIdTargetIdFrame\*1Thread1.1(IDLE0x2001E8B0:Running)pbl\_soc\_idle(max\_ticks=max\_ticks@entry=33)at./soc/qemu/idle.c:194Thread1.536989952(SysWorkqHigh0x2001D100:Blocked)0x00143666inarch\_irq\_unlock()at./kernel/arch/arm/include/pbl\_arch\_irq.h:765Thread1.536989376(NimbleHost0x2001CEC0:Blocked)0x00143666inarch\_irq\_unlock()at./kernel/arch/arm/include/pbl\_arch\_irq.h:766Thread1.536989184(App\<Launcher\>0x2001CE00:Blocked)0x00143666inarch\_irq\_unlock()at./kernel/arch/arm/include/pbl\_arch\_irq.h:76...
```

A blocked thread’s stack shows what it waits for. Switch to one and print its backtrace:

```
(gdb)thread5[Switchingtothread5(Thread1.536989376)]#0 0x00143666 in arch\_irq\_unlock () at ./kernel/arch/arm/include/pbl\_arch\_irq.h:7676\_\_asmvolatile("msr basepri, %0"::"r"(0U):"memory");(gdb)bt#0 0x00143666 in arch\_irq\_unlock () at ./kernel/arch/arm/include/pbl\_arch\_irq.h:76#1 pbl\_irq\_unlock () at ./kernel/irq.c:16#2 0x000eceee in sched\_block (wq=wq@entry=0x2000cb38 \<g\_eventq\_dflt+20\>, timeout=timeout@entry=...)at./kernel/sched.c:192#3 0x0014333a in pbl\_msgq\_get (q=0x2000cb24 \<g\_eventq\_dflt\>, msg=msg@entry=0x2000336c \<s\_host\_task\_stack+4972\>,timeout=...)at./kernel/msgq.c:81#4 0x00014bee in npl\_pebble\_eventq\_get (evq=evq@entry=0x2000cb24 \<g\_eventq\_dflt\>, tmo=tmo@entry=4294967295)at./third\_party/nimble/port/src/npl\_os\_pebble.c:31#5 0x00016270 in ble\_npl\_eventq\_get (evq=0x2000cb24 \<g\_eventq\_dflt\>, tmo=4294967295)at./third\_party/nimble/port/include/nimble/nimble\_npl\_os.h:98#6 prv\_host\_task\_main (unused=\<optimized out\>) at ./subsys/bluetooth/init.c:104
```

The Bluetooth host thread is waiting on its event queue.

## Set breakpoints

A breakpoint stops the firmware when it reaches a function, or a line of a file:

```
(gdb)breakFUNCTION(gdb)breakFILE:LINE(gdb)continue
```

`tbreak` sets one that is deleted once hit, `condition N EXPR` makes breakpoint `N` stop only when `EXPR` is true, `info breakpoints` lists them and `delete` removes them all. GDB reports the stop with the function and its arguments, and the line about to run, e.g. on `event_put`:

```
Breakpoint1,event\_put(event=event@entry=0x2000960c\<s\_sys\_high\_stack+1292\>)at./pebble/kernel/events.c:222222uintptr\_tsaved\_lr=(uintptr\_t)PBL\_RETURN\_ADDRESS(0);
```

## Inspect a stop

`bt` prints how the firmware got there; `bt N` only the innermost `N` frames:

```
(gdb)bt4#0 event\_put (event=event@entry=0x2000960c \<s\_sys\_high\_stack+1292\>) at ./pebble/kernel/events.c:222#1 0x12154dce in launcher\_task\_add\_callback (callback=\<optimized out\>, data=\<optimized out\>) at ./pebble/kernel/event\_loop.c:95#2 0x120982b0 in prv\_work (work=work@entry=0x2002bc60) at ./pebble/services/evented\_timer/service.c:152#3 0x1206cb86 in pbl\_workq\_thread (arg=\<optimized out\>) at ./kernel/work.c:121(Morestackframesfollow...)
```

`frame N` moves to another frame, where `info args` and `info locals` show its arguments and variables. `print` evaluates any C expression, following pointers and calling firmware functions:

```
(gdb) print event->type
$1 = PEBBLE_CALLBACK_EVENT
(gdb) print pbl_cur->name
$2 = "SysWorkqHigh\000\000\000"
```

`x/8x ADDRESS` dumps memory, and `display EXPR` prints an expression at every stop. The firmware is optimized for size, so some variables are `<optimized out>`; building with `-DCONFIG_DEBUG_OPTIMIZATIONS=y` keeps more of them.

## Step

From a stop, `next` runs to the next line, stepping over calls, `step` into them, `finish` to the end of the current function, and `until LINE` to a later line. Interrupts and other threads can run during a step, so it can stop somewhere else when a breakpoint hits there. `continue` lets the firmware run until the next breakpoint or `Ctrl-C`.

## Use the PebbleOS commands

The `pbl` commands read the firmware’s own structures. `pbl` lists them; a few examples:

```
(gdb)pblheapstats&s\_kernel\_heapHeapstart0x20023780Heapend0x2004377cHeaptotalsize131068Heapallocated14192Heaphighwatermark51900Heapfreeblocks:116876bytes,8blocksHeapallocblocks:14192bytes,64blocksHeaplargestfreeblock:77720(gdb)pblmetadataBuildTimestamp:2026-10-2909:54:22+01:00VersionTag:"v4.43.0-131-ga855823dd8"VersionShort:"a855823"IsRecovery:FalseHWPlatform:NoneHWBoardName:FirmwareMetadataPlatformPebbleEmeryEmuHWBoardNum:245
```

`pbl layer-tree` prints the layers of the window on screen, and `pbl to_png` saves the framebuffer as an image.

## Leave

`quit` detaches GDB and stops the proxy; the firmware carries on:

```
(gdb)quitDetachingfrom program:build/pebbleos.elf,process1Endingremotedebugging.[Inferior1(process1)detached]
```

## On a watch

The session is the same on a watch, once the firmware is flashed with [pbl run](https://developer.repebble.com/pebbleos/docs/pbl/run.md) and the build is the one on the watch. Release builds are not meant for debugging. Attach:

```
pbl debug
```

A serial-based debugger also needs the programmer’s port, given with `--tty`; [Debugging](https://developer.repebble.com/pebbleos/docs/development/debugging.md) covers what to look out for with those.

The watch stops for real while GDB has it: its display freezes and it may drop its Bluetooth connection if it stays stopped for long. The core has a handful of hardware breakpoints, which GDB uses for code in flash, so only that many breakpoints can be set at a time.

## In the native simulator

Build a native board and run it under the debugger:

```
pbl configure --board native_emery
pbl build
pbl debug
```

The program waits for `run` (`r`) to start. The steps above apply, with LLDB’s commands on macOS:

| 

GDB

 | 

LLDB

 |
| --- | --- |
| 

`break FUNCTION`

 | 

`b FUNCTION`

 |
| 

`continue`

 | 

`c`

 |
| 

`next`

 | 

`n`

 |
| 

`bt 4`

 | 

`bt 4`

 |
| 

`info threads`

 | 

`thread list`

 |
| 

`thread 5`

 | 

`thread select 5`

 |
| 

`print EXPR`

 | 

`p EXPR`

 |
| 

`info locals`

 | 

`frame variable`

 |

Each kernel thread is a host thread, named after it:

```
(lldb)bapp\_manager\_launch\_new\_app(lldb)rProcess84855stopped\*thread#10, name = 'KernelMain', stop reason = breakpoint 1.1frame#0: 0x00000001000f9a28 pebbleos`app\_manager\_launch\_new\_app(config=0x00000001702e6d70) at app\_manager.c:713:43 [opt](lldb)threadlist...\*thread#10: tid = 0x3c26550, ... app\_manager\_launch\_new\_app(config=0x00000001702e6d70) at app\_manager.c:713:43, name = 'KernelMain'thread#11: tid = 0x3c26551, ... libsystem\_kernel.dylib`\_\_psynch\_cvwait + 8, name = 'SysWorkqHigh'thread#15: tid = 0x3c2655a, ... libsystem\_kernel.dylib`\_\_psynch\_cvwait + 8, name = 'IDLE'thread#17: tid = 0x3c2657a, ... libsystem\_kernel.dylib`\_\_psynch\_cvwait + 8, name = 'NimbleHost'thread#21: tid = 0x3c2657e, ... libsystem\_kernel.dylib`\_\_psynch\_cvwait + 8, name = 'App \<Launcher\>'
```

The unnamed threads are the host’s: the window, the timer, the serial ports. `Ctrl-C` stops the firmware; the console is on TCP port 12345 meanwhile, where [pbl console](https://developer.repebble.com/pebbleos/docs/pbl/console.md) attaches.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/development/debugging/gdb\_tutorial.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/development/debugging/gdb_tutorial.md).


---


---

# Introducing Rocky.js Watchfaces!

Source: https://developer.repebble.com/blog/2016/08/15/introducing-rockyjs-watchfaces/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 15 August 2016
- [Jon Barlow](https://developer.repebble.com/blog/authors/jonb/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2016/08/15/introducing-rockyjs-watchfaces.md#comments)

We're incredibly excited and proud to announce the first public beta version of Rocky.js watchfaces for Pebble. Rocky.js is ECMAScript 5.1 JavaScript running natively on Pebble smartwatches, thanks to [our collaboration](https://github.com/Samsung/jerryscript/wiki/JerryScriptWorkshopApril2016) with [JerryScript](https://github.com/pebble/jerryscript). This is an incredible feat of engineering!

## It's JavaScript on the freakin' watch!

```
var rocky = require('rocky');rocky.on('minutechange', function(event) {rocky.requestDraw();});rocky.on('draw', function(event) {var ctx = event.context;ctx.clearRect(0, 0, ctx.canvas.clientWidth, ctx.canvas.clientHeight);ctx.fillStyle = 'white';ctx.textAlign = 'center';var w = ctx.canvas.unobstructedWidth;var h = ctx.canvas.unobstructedHeight;ctx.fillText('JavaScript\non the watch!', w / 2, h / 2);});
```

![Rocky](https://developer.repebble.com/assets/images/blog/2016-08-16-jotw.png)

Right now we're giving you early access to this game-changing environment to create watchfaces entirely in JavaScript. Feel free to share your code, to install it on the emulator and on your watch (with the upcoming firmware 4.0), but please don't upload apps to the appstore as they will stop working in a future release.

**Appstore Publishing**

Rocky.js JavaScript watchfaces must not be published into the appstore at this time.

We can't wait to hear your feedback and see what amazing watchfaces you create!

Enough hype, let's dive into the eye of the tiger!

## Rocky.js Projects

Things are a little different in the JavaScript world, so let's take a closer look at the structure of a Rocky.js project:

```
package.json
src/rocky/index.js
src/pkjs/index.js
common/*.js
```

#### package.json

The format of the `package.json` file remains roughly the same as existing Pebble projects, with some minor differences:

- `"projectType": "rocky"`.
- Aplite `targetPlatform` is not supported.
- `resources` are not currently supported, but will consume space in your PBW if specified.
- `messageKeys` are not permitted.

#### src/rocky/index.js

This is now the main entry point into our application on the watch. This is where our Rocky.js JavaScript code resides. All code within this file will be executed on the smartwatch. Additional scripts may be placed in this folder, see [below](#additional-scripts).

#### src/pkjs/index.js

This file contains our [PebbleKit JS](https://developer.repebble.com/docs/pebblekit-js.md) (pkjs) JavaScript code. This code will execute on the mobile device connected to the smartwatch. Additional scripts may be placed in this folder, see [below](#additional-scripts).

For Rocky.js projects only, we've added a new simplified communication channel [`postMessage()`](https://developer.repebble.com/docs/rockyjs/rocky/#postMessage) and [`on('message', ...)`](https://developer.repebble.com/docs/rockyjs/rocky/#on) which allows you to send and receive JavaScript JSON objects between the phone and smartwatch.

#### Additional Scripts

Both the `rocky` and `pkjs` folders support the use of multiple .js files, which helps to keep your code clean and modular. Use the [CommonJS Module](http://www.commonjs.org/specs/modules/1.0/) format for your additional scripts, then `require()` them in your `index.js`.

```
// file: src/rocky/additional.jsfunction test() {console.log('Additional File');}module.exports.test = test;
```

```
// file: src/rocky/index.jsvar additional = require('./additional');additional.test();
```

#### common/\*.js

If you need to share code between `rocky` and `pkjs`, you can create a `common` folder, then add your JavaScript files.

```
// file: src/common/shared.jsfunction test() {console.log('Hello from shared code');}module.exports.test = test;
```

```
// file: src/rocky/index.jsvar shared = require('../common/shared');shared.test();
```

```
// file: src/pkjs/index.jsvar shared = require('../common/shared');shared.test();
```

## Available APIs

In this initial release of Rocky.js, we have focused on the ability to create watchfaces only. We will be adding more and more APIs as time progresses, and we're determined for JavaScript to have feature parity with the rest of the Pebble developer ecosystem.

We've developed our API in-line with standard Web APIs, which may appear strange to existing Pebble developers, but we're confident that this will facilitate code re-use and provide a better experience overall.

### System Events

We've provided a series of events which every watchface will likely require, and each of these events allow you to provide a callback method which is emitted when the event occurs.

Existing Pebble developers will be familiar with the tick style events, including: [`secondchange`](https://developer.repebble.com/docs/rockyjs/rocky/#on), [`minutechange`](https://developer.repebble.com/docs/rockyjs/rocky/#on), [`hourchange`](https://developer.repebble.com/docs/rockyjs/rocky/#on) and [`daychange`](https://developer.repebble.com/docs/rockyjs/rocky/#on). By using these events, instead of [`setInterval`](https://developer.repebble.com/docs/rockyjs), we're automatically kept in sync with the wall clock time.

We also have a [`message`](https://developer.repebble.com/docs/rockyjs/rocky/#on) event for receiving JavaScript JSON objects from the `pkjs` component, and a [`draw`](https://developer.repebble.com/docs/rockyjs/rocky/#on) event which you'll use to control the screen updates.

```
rocky.on('minutechange', function(event) {// Request the screen to be redrawn on next passrocky.requestDraw();});
```

### Drawing Canvas

The canvas is a 2D rendering context and represents the display of the Pebble smartwatch. We use the canvas context for drawing text and shapes. We're aiming to support standard Web API methods and properties where possible, so the canvas has been made available as a [CanvasRenderingContext2D](https://developer.repebble.com/docs/rockyjs/CanvasRenderingContext2D/).

> Please note that the canvas isn't fully implemented yet, so certain methods and properties are not available yet. We're still working on this, so expect more in future updates!

```
rocky.on('draw', function(event) {var ctx = event.context;ctx.fillStyle = 'red';ctx.textAlign = 'center';ctx.font = '14px Gothic';var w = ctx.canvas.unobstructedWidth;var h = ctx.canvas.unobstructedHeight;ctx.fillText('Rocky.js Rocks!', w / 2, h / 2);});
```

## Limitations

We are still in the early beta phase and there are some limitations and restrictions that you need to be aware of:

- Don't publish Rocky.js watchfaces to the Pebble appstore yet, they will stop working.
- Rocky.js watchfaces only run on the 4.0 emulators/firmware. The 4.0 firmware will be available soon for Basalt, Chalk and Diorite.
- No support for custom fonts, images and other resources, yet.
- No C code allowed.
- No messageKeys.
- There are file size and memory considerations with your Rocky.js projects. If you include a large JS library, it probably won't work.

## SDK 4.0

We have published an updated version of [CloudPebble](https://cloudpebble.repebble.com/) which now supports creating Rocky.js watchfaces in JavaScript.

If you prefer our local tools, we've also published everything you need to begin creating Rocky.js watchfaces. Run the following command to install the Pebble Tool and 4.0 SDK:

```
$ brew upgrade pebble-sdk$ pebble sdk install latest
```

## How to Get Started

We created a [2-part tutorial](https://developer.repebble.com/tutorials/js-watchface-tutorial/part1/) for getting started with Rocky.js watchfaces. It explains everything you need to know about creating digital and analog watchfaces, plus how to retrieve weather conditions from the internet.

If you're looking for more detailed information, check out the [API Documentation](https://developer.repebble.com/docs/rockyjs).

## Sample Watchfaces

We've already created a few sample watchfaces:

- [Tictoc](https://github.com/pebble-examples/rocky-watchface-tutorial-part1) - Simple analog watchface.
- [Tictoc Weather](https://github.com/pebble-examples/rocky-watchface-tutorial-part2) - Simple analog watchface with weather data from a REST API.
- [Leco with Weather](https://github.com/orviwan/rocky-leco-weather) - Simple digital watchface with weather data from a REST API.
- [Leco with Clay](https://github.com/orviwan/rocky-leco-clay) - Simple analog watchface which uses Clay for configurable settings.
- [Simplicity](https://github.com/orviwan/simplicity-rockyjs) - Rocky.js version of the classic Simplicity watchface.

## Feedback and Help

We hope you're as exicited about Rocky.js as we are. If you need assistance, have feedback or just want to send us some love, we're in #rockyjs on Discord or the [Pebble developer forums](https://forums.pebble.com/c/development).

We're already working on the next update of Rocky.js and your feedback will help shape the future!

* * *


---


---

# Introducing Clay - App configuration made easy

Source: https://developer.repebble.com/blog/2016/06/24/introducing-clay/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 24 June 2016
- [Keegan Lillo](https://developer.repebble.com/blog/authors/keegan/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2016/06/24/introducing-clay.md#comments)

It is with great pleasure that I present to you, Clay, a Pebble package that makes it easy to add offline configuration pages to your Pebble apps. All you need to get started is a couple lines of JavaScript and a JSON file; no servers, HTML or CSS required.

![Clay Example](https://developer.repebble.com/assets/images/blog/2016-06-24-introducing-clay/clay-example.png)

## How to get started

This post aims to provide high level explanation of how the framework works and how it came to be. Below is a quick overview of how easy it is to make your app configurable with Clay. If you would like to learn how to integrate Clay into your project, read our guide on [app configuration](https://developer.repebble.com/guides/user-interfaces/app-configuration.md) or read the full documentation on the project [GitHub repository.](https://github.com/pebble/clay#clay)

**1) Install the module via [Pebble Packages](https://developer.repebble.com/guides/pebble-packages/using-packages.md)** - SDK: `$ pebble package install pebble-clay` - CloudPebble: Add `pebble-clay`, version `^1.0.0` to your project dependencies.

**2) Create a configuration file that looks something like:**

```
module.exports = [{"type": "heading","defaultValue": "Example App"},{"type": "section","items": [{"type": "color","messageKey": "BackgroundColor","defaultValue": "0x000000","label": "Background Color"},{"type": "toggle","messageKey": "Animations","label": "Enable Animations","defaultValue": false}]},{"type": "submit","defaultValue": "Save Settings"}];
```

**3) Update your project settings with the matching `messageKeys` from the config above.**

**4) Add a few lines to your `index.js`**

```
var Clay = require('pebble-clay');var clayConfig = require('./config');var clay = new Clay(clayConfig);
```

**5) Retrieve the values on the C side using standard [app messages](https://developer.repebble.com/guides/communication/sending-and-receiving-data.md) or alternatively let [enamel](https://github.com/gregoiresage/enamel) do the work for you.**

## Why I created Clay

Clay began as a side project of mine. Whilst developing my [Segment watchface](https://apps.pebble.com/applications/560ae4754d43a36393000001), I wanted to add a configuration page to allow users to customize the colors of the watchface. However, I soon discovered this process to be rather fiddly. The old way of doing things required you to create and host HTML pages even for simple things like changing a background color or toggling an option. You would also need to write a bunch of boilerplate JavaScript to serialize and send the settings to the watch. Best case, for developers, this is super tedious. Worst case, it is terrifying. By day, I work as a web developer (mainly front-end) so if I was finding the process tiresome, I could only imagine how challenging it would be for someone who wasn't familiar with web technologies. And so I decided to create a framework that would alleviate this barrier for developers. I had a number of requirements that needed to be met in order for the framework to achieve my goals:

- It should not require developers to write any HTML or CSS.
- It should use JSON to define the generated config page.
- It should all work offline
- Developers should be able to add interactivity to the config page without manually manipulating DOM.
- Developers should be able to create and share their own custom components.
- The config page should be able to be versioned with the rest of the code in the project.
- It should have extensive unit tests with 100% test coverage.

## How Clay Actually Works

Clay has two main components. The first is a very long string that is compiled from all the HTML, CSS and JavaScript that forms the skeleton of the generated config page. The second is the module that gets included in your `index.js`. This module is in charge of bundling all the dynamic elements set by the developer into a format that can be opened using `Pebble.openURL()`. It is also in charge of listening for the `webviewclosed` event and persisting the user's settings to local storage. I use Gulp and a series of Browserify transforms to compile all these components into a single module. The advantage of using a system such as Browserify, is that later, Clay can be made into a stand alone module to be used by developers who have very advanced use cases that require Clay to be run in a hosted HTML page.

The most challenging item on the requirements list was making the whole thing work offline. Neither of the Pebble mobile apps allow file system access from the config page's webview, so I had to get a little creative. It turns out that [Data URIs](https://en.wikipedia.org/wiki/Data_URI_scheme) work with more than images. You can in fact encode an entire HTML page into the URI. This was the solution to making the config pages offline. It sounds crazy but this method actually provides other advantages for developers beyond offline access. By bundling all the HTML, CSS and JavaScript into the Clay package, the version of Clay being used by the developer will not change without the developer rebuilding their app. This means developers do not need to worry about the behavior of their app's configuration page potentially breaking as new versions of Clay get released.

## Advanced Use

If developers want to add additional functionality to their config page, they can. Clay allows developers to inject, what I call a [`custom function`](https://github.com/pebble/clay#custom-function) into the generated config page. This allows developers control of their config page without needing to manipulate the DOM. Clay achieves this by exposing an API that provides a consistent way of interacting with the config page as well as making AJAX requests. Instead of manually updating the values of HTML elements, developers can use the much simpler Clay API.

## Where to find more information

- [App configuration guide.](https://developer.repebble.com/guides/user-interfaces/app-configuration.md)
- [Clay GitHub repository including full documentation.](https://github.com/pebble/clay)
- Chat to us in the `#clay` channel on Discord.
- Visit the [Pebble Forums](https://forums.pebble.com/)
- Tweet at [@pebbledev](https://twitter.com/pebbledev)

## How to get involved

Clay is open source and welcomes pull requests from anybody. Have a look at the [contributing guide](https://github.com/pebble/clay/blob/master/CONTRIBUTING.md) for instructions on how you can help make Clay even better. Regardless of your skill level, if you have any ideas on how Clay could be improved or if you find any bugs, we would love you to [submit an issue on GitHub](https://github.com/pebble/clay/issues/new).

* * *


---


---

# Pebble Emulator 2/2 - JavaScript and CloudPebble

Source: https://developer.repebble.com/blog/2015/01/30/Pebble-Emulator-JavaScript-Simulation/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 30 January 2015
- [Katharine Berry](https://developer.repebble.com/blog/authors/katharine/)
- [Down the Rabbit Hole](https://developer.repebble.com/blog/tags/down-the-rabbit-hole/)
- [Comments](https://developer.repebble.com/blog/2015/01/30/Pebble-Emulator-JavaScript-Simulation.md#comments)

This is another in a series of technical articles provided by the members of the Pebble software engineering team. This article describes some recent work done at Pebble to develop a Pebble emulator based on the QEMU project (QEMU, short for Quick EMUlator, is a generic, open source machine emulator and virtualizer).

> This post is part 2 of 2, and details the work undertaken to provide emulation of the PebbleKit JS and CloudPebble aspects of emulating a Pebble in its entirety. Read [_Pebble Emulator 1/2 - QEMU For Pebble_](https://developer.repebble.com/blog/2015/01/30/Development-Of-The-Pebble-Emulator.md) for information on the creation of the Pebble Emulator.

For developers of third-party apps it is insufficient to emulate just the Pebble itself, as most non-trivial apps also run JavaScript on the phone to provide the watchapp with additional information. Furthermore, some apps are written entirely in JavaScript using Pebble.js; it is important to support those as well.

We therefore decided to implement support for running JavaScript in tandem with the emulated Pebble. The JavaScript simulator is called [_pypkjs_](https://github.com/pebble/pypkjs).

## JavaScript Runtimes

Since our JavaScript environment primarily consists of standard HTML5 APIs, we initially tried building on top of [PhantomJS](http://phantomjs.org). However, we quickly ran into issues with the very old version of WebKit it uses and a lack of flexibility in implementing the functionality we needed, so we abandoned this plan.

Our second attempt was to use [node.js](http://nodejs.org), but this proved impractical because it was difficult to inject additional APIs into modules before loading them, by which time they may have already tried to use them. Furthermore, some libraries detected that they were running in node and behaved differently than they would in the mobile apps; this discrepancy proved tricky to eliminate.

We ultimately chose to build directly on top of [Google’s V8 JavaScript Engine](https://code.google.com/p/v8/), making use of the [PyV8](https://code.google.com/p/pyv8/) Python bindings to reduce the effort involved in writing our APIs. This gave us the flexibility to provide exactly the set of APIs we wanted, without worrying about the namespace already being polluted. PyV8 made it easy to define these without worrying about the arcana of the C++ V8 interface.

## Threading and Event Handling

JavaScript is intrinsically single-threaded, and makes heavy use of events. In order to provide event handling, we used [gevent](http://www.gevent.org) to provide support the key support for our event loop using greenlets. The “main thread” of the interpreter is then a single greenlet, which first evaluates the JavaScript file and then enters a blocking event loop. The PebbleKit JS program is terminated when this event loop ends. Any calls to asynchronous APIs will then spawn a new greenlet, which will ultimately add a callback to the event queue to take effect on the main thread.

PebbleKit JS provides for single and repeating timers, which can take either a function to call or a string to be evaluated when the timer expires. We implemented these timers by spawning a new greenlet that sleeps for the given period of time, then places either the function call or a call to eval on the event queue.

## HTML5 APIs

Since we are using V8 without any additions (e.g. from Chromium), none of the standard HTML5 APIs are present. This works in our favour: we only support a restricted subset for PebbleKit JS. Our Android and iOS apps differ in their support, so we chose to make the emulator support only the common subset of officially supported APIs: XMLHttpRequest, localStorage, geolocation, timers, logging and performance measurement. We implemented each of these in Python, exposing them to the app via PyV8. We additionally support standard JavaScript language features; these are provided for us by V8.

## LocalStorage

LocalStorage provides persistent storage to PebbleKit JS apps. It is a tricky API to implement, as it has properties that are unlike most objects in JavaScript. In particular, it can be accessed using either a series of method calls (`getItem`, `setItem`, `removeItem`, etc.), as well as via direct property access. In either case, the values set should be immediately converted to strings and persisted. Furthermore, iterating over the object should iterate over exactly those keys set on it, without any additional properties. Correctly capturing all of these properties took three attempts.

Our first approach was to directly provide a Python object to PyV8, which implemented the python magic methods ` __setattr__ `, ` __delattr__ ` and ` __getattr__ ` to catch attribute access and handle them appropriately. However, this resulted in ugly code and made it impossible to correctly implement the LocalStorage iteration behaviour as PyV8 does not translate non-standard python iterators.

The second approach was to create a native JavaScript object using Object.create, set the functions on it such that they would not appear in iteration, and use an ECMAScript 6 (“ES6”) Observer to watch for changes to the object that should be handled. This approach failed on two fronts. The primary issue was that we could not catch use of the delete operator on keys set using property accessors, which would result in values not being removed. Secondly, Observers are asynchronous. This made it impossible to implement the immediate cast-to-string that LocalStorage performs.

The final approach was to use an ES6 Proxy to intercept all calls to the object. This enabled us to synchronously catc property accesses to cast and store them. It also provided the ability to provide custom iteration behaviour. This approach lead to a clean, workable and fully-compliant implementation.

## Timers

PebbleKit JS provides for single and repeating timers, which can take either a function to call or a string to be evaluated when the timer expires. We implemented these timers by spawning a new greenlet that sleeps for the given period of time, then places either the function call or a call to eval on the event queue.

## Geolocation

PebbleKit JS provides access to the phone’s geolocation facilities. According to the documentation, applications must specify that they will use geolocation by giving the ‘location’ capability in their manifest file. In practice, the mobile apps have never enforced this restriction, and implementing this check turned out to break many apps. As such, geolocation is always permitted in the emulator, too.

Since there is no geolocation capability readily available to the emulator, it instead uses the MaxMind GeoIP database to look up the user’s approximate location. In practice, this works reasonably well as long as the emulator is actually running on the user’s computer. However, when the emulator is _not_ running on the user’s computer (e.g. when using CloudPebble), the result isn’t very useful.

## XMLHttpRequest

Support for XMLHttpRequest is primarily implemented using the Python [_requests_ library](http://docs.python-requests.org/en/latest/). Since requests only supports synchronous requests, and XMLHttpRequest is primarily asynchronous, we spawn a new greenlet to process the send request and fire the required callbacks. In synchronous mode we join that greenlet before returning. In synchronous mode we must also place the _creation_ of the events on the event queue, as creating events requires interacting with V8, which may cause errors while the main greenlet is blocked.

## Pebble APIs

PebbleKit JS provides an additional Pebble object for communicating with the watch and handling Pebble accounts. Unlike the HTML5 APIs, these calls have no specification, instead having two conflicting implementations and often vague or inaccurate documentation that ignores the behaviour of edge cases. Testing real apps with these, especially those that do not strictly conform to the documentation, has required repeated revisions to the emulated implementation to match what the real mobile apps do. For instance, it is not clear what should be done when an app tries to send the float _NaN_ as an integer.

## Watch Communication

The PebbleKit JS runtime creates a connection to a TCP socket exposed by QEMU and connected to the qemu\_serial device. Messages from PebbleKit JS are exclusively Pebble Protocol messages sent to the bluetooth channel exposed over the Pebble QEMU Protocol. A greenlet is spawned to read from this channel.

The primary means of communication available to apps over this channel is AppMessage, a mechanism for communicating dictionaries of key-value pairs to the watch. These are constructed from the provided JavaScript object. It is possible for applications to use string keys; these are replaced with integer keys from the app’s manifest file before sending. If no such key can be found an exception is thrown. This is the documented behaviour, but diverges from the implemented behaviour; both mobile apps will silently discard the erroneous key.

When messages are received, a new JavaScript object is created and the messages parsed into JavaScript objects. Here we perform the reverse mapping, converting received integers to string keys, if any matching keys are specified in the app’s manifest. An event is then dispatched to the event loop on the main greenlet.

A method is also provided for showing a “simple notification”; again, it is not clear what sort of notification this should be. This implementation sends an SMS notification, which appears to be consistent with what the iOS app does.

## Configuration Pages

PebbleKit JS provides the option for developers to show a “configuration page” in response to the user pressing a Settings button in the Pebble mobile app. These configuration pages open a webview containing a user-specified webpage. The mobile apps capture navigation to the special URL ‘pebblejs://close’, at which point they dismiss the webview and pass the URL fragment to the PebbleKit JS app.

However, our emulator does not have the ability to present a webview and handle the custom URL scheme, so another approach is required. We therefore pass a new query parameter, ‘return\_to’, to which we pass a URL that should be used in place of the custom URL scheme. Configuration pages therefore must be modified slightly: instead of using the fixed URL, they should use the value of the ‘return\_to’ parameter, defaulting to the old pebblejs://close URL if it is absent.

When a URL is opened, the PebbleKit JS simulator starts a temporary webserver and gives a URL for it in the ‘return\_to’ parameter. When that page is loaded, it terminates the webserver and passes the result to the PebbleKit JS app.

## Exception Handling

There are three potential sources of exceptions: errors in the user’s JavaScript, error conditions for which we generate exceptions (e.g. invalid AppMessage keys), and unintentional exceptions thrown inside our JavaScript code. In all cases, we want to provide the user with useful messages and JavaScript stack traces.

PyV8 supports exceptions, and will translate exceptions between Python and JavaScript: most exceptions from JavaScript will become JSErrors in Python, and exceptions from Python will generally become Exceptions in JavaScript. JSErrors have a stack trace attached, which can be used to report to the user. PyV8 also has some explicit support for IndexErrors (RangeErrors in JavaScript), ReferenceErrors, SyntaxErrors and TypeErrors. When such an exception passes the Python/JavaScript boundary, it is converted to its matching type.

This exception conversion support causes a complication: when a support exception crosses from JavaScript to Python, it is turned into a standard Python exception rather than a JSError, and so has no stack trace or other JavaScript information attached. Since many exceptions become one of those (even when thrown from inside JavaScript), and all exception handling occurs in Python, many exceptions came through without any useful stack trace.

To resolve this issue, we [forked PyV8](https://github.com/pebble/pyv8) and changed its exception handling. We now define new exceptions for each of the four supported classes that multiple- inherit from their respective Python exceptions and JSError, and still have JavaScript stack information attached. We can then catch these exceptions and display exception information as appropriate.

Due to the asynchronous nature of JavaScript, and the heavily greenlet-based implementation of pypkjs, we must ensure that every point at which we call into developer-provided JavaScript does something useful with any exceptions that may be thrown so that JavaScript traces can be passed back to the developer. Fortunately, the number of entry points is relatively small: the event system and the initial evaluation are the key points to handle exceptions.

## Sandboxing

While PyV8 makes it very easy to just pass Python objects into JavaScript programs and have them treated like standard JavaScript objects, this support is an approximation. The resulting objects still feature all the standard Python magic methods and properties, which the JavaScript program can access and call. Furthermore, Python has no concept of private properties; any object state that the Python code has access to can also be accessed by the JavaScript program.

While this behaviour is good enough when working with JavaScript programs that expect to be running in this environment, the programs that will be run here are not expecting to run in this environment. Furthermore, they are untrusted; with access to the runtime internals, they could potentially wreak havoc.

In order to present a cleaner interface to the JavaScript programs, we instead define JavaScript extensions that, inside a closure, feature a ‘native function’ call. These objects then define proxy functions that call the equivalent functions in the Python implementation. By doing this, we both present genuine JavaScript objects that act like real objects in all ways, and prevent access to the implementation details of the runtime.

## Emulation in CloudPebble

The majority of our developers use our web-based development environment, CloudPebble. The QEMU Pebble emulator and PebbleKit JS simulator described above are designed for desktop use, and so would not in themselves be useful to the majority of our developers. Some arrangement therefore had to be made for those developers.

We decided to run a cluster of backend servers which would run QEMU on behalf of CloudPebble’s users; CloudPebble would then interact with these servers to handle input and display.

## Displaying the Screen

Displaying a remote framebuffer is a common problem; the most common solution to this problem is VNC’s Remote Framebuffer Protocol. QEMU has a VNC server built- in, making this the obvious choice to handle displaying the screen.

CloudPebble’s VNC client is based on [noVNC](https://github.com/kanaka/noVNC), an HTML5 JavaScript-based VNC client. Since JavaScript cannot create raw socket connections, noVNC instead connects to the QEMU VNC server via VNC-over-websockets. QEMU already had support for this protocol, but crashed on receiving a connection. We made a minor change to initialisation to resolve this.

While it would appear to make sense to use indexed colour instead of 24-bit true colour for our 1-bit display, QEMU does not support this mode. In practice, performance of the true colour display is entirely acceptable, so we did not pursue this optimisation.

## Communicating With the Emulator

CloudPebble expects to be able to communicate with the watch to install apps, retrieve logs, take screenshots, etc. With physical watches, this is done by connecting to the phone and communicating over the Pebble WebSocket Protocol (PWP). Due to restrictions on WebSocket connections within local networks, CloudPebble actually connects to an authenticated WebSocket proxy which the phone also connects to. In addition, this communication occurs over bluetooth — but the PebbleKit JS runtime is already connected to the qemu\_serial socket, which can only support one client at a time.

We therefore chose to implement PWP in the PebbleKit JS simulator. This neatly the issue with multiple connections to the same socket, closely mimics how the real phone apps behave, and minimises the scope of the changes required to CloudPebble. CloudPebble’s use of a WebSocket proxy provides further opportunity to imitate that layer as well, enabling us to take advantage of the existing authentication mechanisms in CloudPebble.

The PebbleKit JS simulator was thus split out to have two ‘runners’; one that provides the standard terminal output (sendings logs to stdout and interacting with the user’s local machine) and one that implements PWP. The WebSocket runner additionally hooks into the low-level send and receive methods in order to provide the message echoing functionality specified by PWP. Since the emulator requires some communication that is not necessary with real phones, there are were some extensions added that are used only by the emulator. However, for the most part, existing code works exactly as before once pointed to the new WebSocket URL.

## Configuration Pages

The mechanism previously designed for configuration pages is only usable when running locally. To trigger a configuration page, CloudPebble sends a request using an extension to the PWP. If the PebbleKit JS app implements a configuration page, it receives a response giving it the developer’s intended URL. CloudPebble then inserts a return\_to parameter and opens a new window with the developer’s page. Once the page navigates to the return URL, the page is closed and the configuration data sent back over the WebSocket.

Due to restrictions on how windows may communicate, CloudPebble must poll the new window to discover if it has navigated to the return URL. Once the navigation is detected, CloudPebble sends it a message and receives the configuration data in reply, after which the window closes.

A further complication is pop-up blockers. These usually only permit window opens in response to direct user action. Since we had to request a URL from the PebbleKit JS app before we could open the window, an active popup blocker will tend to block the window. We worked around this by detecting the failure of the window to open and providing a button to click, which will usually bypass the popup blocker.

## Input

Originally, button input from CloudPebble was performed by sending keypresses over VNC directly to QEMU. However, this turned out to cause issues with key- repeat and long button presses. Resolving these issues proved to be difficult, so we instead avoided sending VNC keypresses at all. Instead, another extension was added to the PWP that permitted sending arbitrary PQP messages to the emulator. We then sent packets indicating the state of each button to the emulator via PWP. However, mouse clicks tend to be quicker than Pebble watch button presses, and the time that the buttons appeared to be ‘pressed’ was too short for the firmware to react. To avoid this problem, we rate limited CloudPebble to send state changes no more rapidly than once every 100ms; more rapid changes are queued to be sent later.

The channel for sending PQP messages over PWP is also used to set the battery state and toggle bluetooth; in the future, we will also use it to set the accelerometer and compass readings.

## Compass and Accelerometer Sensors

Most computers do not have a compass or an accelerometer — and even if they did, it would be impractical to pick up the computer and shake it, tilt it, or rotate it to test apps. To deal with this, we took advantage of a piece of hardware owned by all Pebble owners, and likely most Pebble developers: their phones.

When developers want to use their phones to provide sensor data, a six-digit code is generated and stored with the information required to connect to the emulator. The user is prompted to open a short URL (cpbl.io) on their phone and enter the code on that webpage. The code is looked up and, if found, a connection to the emulator is established from the webpage on their phone. The webpage then collects accelerometer and compass data using the [HTML5 DeviceOrientation APIs](http://w3c.github.io/deviceorientation/spec-source-orientation.html) and streams it to the emulator.

The generated codes expire a few minutes after being generated.

## Emulator Management

CloudPebble must manage multiple emulators on potentially multiple hosts. Management is split between CloudPebble itself and a [controller program](https://github.com/pebble/cloudpebble-qemu-controller) responsible for managing the lifecycle of individual emulator instances.

CloudPebble is aware of a pool of emulator hosts. When a user requests an emulator, it picks one at random and requests that its manager spin up an emulator. If this is possible, it returns connection details for the emulator to the client; if not (e.g. because that host has reached capacity), it picks another host and tries again. If no hosts are available a failure message is reported to the client and logged in our analytics system.

The manager program selects some unused ports and spawns instances of QEMU and pypkjs configured to work together, and reports back a UUID and public port numbers for the VNC and Pebble WebSocket Protocol servers. The manager then expects to be pinged for that emulator periodically; if too long passes without being pinged or either QEMU or pypkjs fail, the QEMU and pypkjs instances will be terminated.

A complication arose when attempting to run this system over the Internet. Some users, especially behind corporate firewalls, cannot make connections to the non-standard ports that the manager was selecting. To avoid this issue, the manager (which runs on the standard HTTPS port 443) can proxy connections to the VNC and PWP websockets.

Finally, in order to restrict abuse and provide continuity across client reloads, CloudPebble tracks emulators assigned to users in a Redis database. If a user who already has an emulator requests one and CloudPebble can ping their emulator, they are given the same instance again. A new instance can be requested by explicitly killing the emulator in the CloudPebble UI, or closing the client and waiting for the manager to time out and kill the emulator.

* * *


---


---

# Pebble Smartwatch Emulator in CloudPebble!

Source: https://developer.repebble.com/blog/2015/01/22/cloudpebble-pebble-emulator/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 22 January 2015
- [Katharine Berry](https://developer.repebble.com/blog/authors/katharine/)
- [CloudPebble](https://developer.repebble.com/blog/tags/cloudpebble/), [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2015/01/22/cloudpebble-pebble-emulator.md#comments)

We're thrilled to announce the latest addition to CloudPebble: a Pebble smartwatch emulator!

![Love Weather running in CloudPebble](https://developer.repebble.com/assets/images/blog/cloudpebble-emulator-hero.png)

To use the emulator, just head over to [CloudPebble](https://cloudpebble.repebble.com/) and run your project. The emulator is now used by default; to install to your phone, change tabs from the Compilation pane:

![Phone / Emulator pane](https://developer.repebble.com/assets/images/blog/cloudpebble-emulator-device-switch.png)

The emulator supports running both strictly native apps and those with a PebbleKit JS component, including Pebble.js apps.

To interact with the emulator, click on the buttons on the sides, or click in the screen and then use the arrow keys for the buttons. In keyboard mode you can also press X, Y, or Z for a tap in the positive direction, or shift-X, shift-Y, or shift-Z for a tap in the negative direction.

You can also adjust the battery state using the settings popover:

![Settings popover](https://developer.repebble.com/assets/images/blog/cloudpebble-emulator-config-popover.png)

This pane also lets you shut down the emulated Pebble smartwatch and open your app's configuration page if it has one. However, you will have to make a minor adjustment to your configuration page: you will be passed a query parameter called `return_to`; if you're passed that, you should use it in place of `pebblejs://close#`.

For instance, something like this:

```
// Something like this to get query variables.function getQueryParam(variable, default\_) {var query = location.search.substring(1);var vars = query.split('&');for (var i = 0; i \< vars.length; i++) {var pair = vars[i].split('=');if (pair[0] == variable)return decodeURIComponent(pair[1]);}return default\_ || false;}var return\_to = getQueryParam('return\_to', 'pebblejs://close#');document.location = return\_to + encodeURIComponent(JSON.stringify(some\_settings));
```

We hope this makes developing for the Pebble smartwatch easier than ever! Please [let us know](mailto:cloudpebble@getpebble.com) if it doesn't work with your app.

Finally, for those who are interested, we'll have some technical posts soon about how we made this work!

* * *


---


---

# New Developer Site, CloudPebble Improvements, New Android Beta and Meetups!

Source: https://developer.repebble.com/blog/2014/11/15/New-Developer-Site-CloudPebble-Improvements-Android-Beta-Meetups/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 15 November 2014
- [Chris Lewis](https://developer.repebble.com/blog/authors/chrislewis/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2014/11/15/New-Developer-Site-CloudPebble-Improvements-Android-Beta-Meetups.md#comments)

![](https://developer.repebble.com/assets/images/blog/1112-rackspace.jpg)

There was so much to pack into the last newsletter, we had to make a blog post about it!

## New Developer Site

![devsite](https://developer.repebble.com/assets/images/blog/1112-devsite.png)

We've created a new [developer site](https://developer.repebble.com/index.md) to make it much easier to use all the resources available. Have a look around and try out the improved search feature, which will show you all the blog posts, guides and documentation related to your query.

As a bonus, we've also improved the Developer Guides and made it easier to find all the great work by the Pebble community. We want submissions of events, example apps, tools and libraries from YOU! Read the [submission instructions](https://developer.repebble.com/community/submission.md) to get started.

## CloudPebble Improvements

![cp-locale](https://developer.repebble.com/assets/images/blog/1112-cp-locale.png)

[CloudPebble](https://cloudpebble.repebble.com/) is now available in four languages! Use the drop-down box at the bottom of the page to choose a language. We currently support English, French, German and Spanish. This translation was crowdsourced in less than a day with the help of a group of [awesome community members](https://github.com/pebble/cloudpebble/blob/master/translators.md)!

![cp-autocomplete](https://developer.repebble.com/assets/images/blog/1112-cp-autocomplete.png)

CloudPebble also now includes fuzzy code completion, including your own symbols! You can now type your code faster, and be made aware of any mistakes while you type. You can also use this feature to see which SDK functions are available and what arguments they require.

## Android App Beta Testing

![beta](https://developer.repebble.com/assets/images/blog/1112-beta.png)

We're beta testing a new version of the Pebble Android app, which you can help us with by signing up to the [beta channel group](https://groups.google.com/forum/#!forum/pebble-android-beta). We've re-written it from the ground up to be more stable and provide a much better base for new features in the future. You can also now choose which notifications you want to see on Pebble - from all your installed apps! If you find any bugs, be sure to let us know using the Support option.

**Note that this version is required for use of CloudPebble features such as installation and viewing app logs.**

## PebbleKit Android 2.6

We have also released a new version of PebbleKit Android that contains various improvements and bug fixes. It is backward compatible with older versions in all respects except for data logging, which is not backward compatible with versions of the Pebble Android app before 2.1. You can get this version by updating your build.gradle file in Android Studio to reference this version number, or [download the new .jar file](https://oss.sonatype.org/service/local/repositories/releases/content/com/getpebble/pebblekit/2.6.0/pebblekit-2.6.0-eclipse.jar) for use in Eclipse. The source code is available on the [GitHub repo](https://github.com/pebble/pebble-android-sdk).

## Awesome Community Links

Here are some of the things we've seen in the Pebble community recently. If you see something you think should be included, let us know!

[How to submit your app on the Pebble appstore (by @thatpatrickguy)](http://www.sitepoint.com/submit-pebble-app-app-store/)

[ZSH Completion for the pebble tool (by @iNeal)](https://github.com/Neal/pebble-zsh-completion)

[Writing Pebble apps in C++ (by Pebble Forums user Wayne06)](https://forums.getpebble.com/discussion/17349/writing-pebble-apps-in-c-mild-success-one-stumbling-block-resolved)

## Meetups

### Pebble Meetup Next Week in San Francisco!

If you're in the SF Bay Area, come to our next Pebble Developer Meetup event on November 20th! Meet other Pebble developers and enthusiasts, see lighting talks by fellow developers and learn how to develop great apps for Pebble. Anyone interested in Pebble development — hardcore or just getting started — is welcome to attend. Register to attend on the [Pebble SF Meetup group](http://www.meetup.com/PebbleSF/)!

### Pebble Meetups in London!

In addition to the meetups in San Francisco, we'll also be organizing events in other countries closer to you, starting with London, UK! At Innovation Warehouse on November 27th you can meet up with other UK based developers and enthusiasts. Register to attend this event on the [Pebble London Meetup group](http://www.meetup.com/PebbleLDN/)!

### Other Upcoming Events

Want to #MakeAwesomeHappen locally? Here is a list of events happening soon that Pebble is sponsoring! If you want more details about these events check out our [events page](https://developer.repebble.com/community/events.md)!

**November 15-16th - Hack Shanghai in New York University, Shanghai, China** [http://www.hackshanghai.com/](http://www.hackshanghai.com/)

**December 6-7th - RobotsConf at the Omni Amelia Island Resort in Florida, USA** [http://2014.robotsconf.com/](http://2014.robotsconf.com/)

**Submit your own meetups on the new [Community Events page](https://developer.repebble.com/community/events.md). If you want to host a meetup in your area Pebble can sponsor you!**

* * *


---


---

# New CloudPebble Code Completion

Source: https://developer.repebble.com/blog/2014/10/09/CloudPebble-code-completion/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 09 October 2014
- [Katharine Berry](https://developer.repebble.com/blog/authors/katharine/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/), [CloudPebble](https://developer.repebble.com/blog/tags/cloudpebble/)
- [Comments](https://developer.repebble.com/blog/2014/10/09/CloudPebble-code-completion.md#comments)

CloudPebble today gains significantly enhanced support for code completion, as well as inline syntax checking and the ability to "go to definition".

Check it out!

In particular, the new code completion now features:

- Fuzzy matching! You can now enter abbrevations (e.g. `tlst` for `text_layer_set_text`) and CloudPebble will know what you mean
- Complete your own symbols! The code completion is now aware of your own symbols and will include them in its suggestions
- Struct members and unions are now suggested as appropriate, instead of suggesting members that do not exist.

Real-time sanity checking of your code means we will highlight errors and warnings in red and yellow, respectively; you can hover over the icon on the left to see the complaint.

![](https://developer.repebble.com/assets/images/blog/cloudpebble-inline-warning.png) ![](https://developer.repebble.com/assets/images/blog/cloudpebble-inline-error.png)

Note: if you are suddenly seeing red all over a header file it's probably missing a `#include` or some type definitions.

Finally, you can now ⌘-click (Mac) or ctrl-click (Windows, Linux) on symbol names to jump to their definitions in your code - for instance, on a `#define` to see its value, or on a struct to see its definition.

We appreciate your feedback! Please let us know by commenting here or emailing us at [cloudpebble@getpebble.com](mailto:cloudpebble@getpebble.com).

* * *


---


---

# CloudPebble Graphical UI Editor

Source: https://developer.repebble.com/blog/2014/08/08/CloudPebble-Graphical-UI-Editor/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 08 August 2014
- [Katharine Berry](https://developer.repebble.com/blog/authors/katharine/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/), [CloudPebble](https://developer.repebble.com/blog/tags/cloudpebble/)
- [Comments](https://developer.repebble.com/blog/2014/08/08/CloudPebble-Graphical-UI-Editor.md#comments)

Today we're adding a new feature to [CloudPebble](https://cloudpebble.repebble.com/) that will make it easier than ever to build your watchfaces and watchapps! The new UI Editor will let you graphically build the user interface for your C app; you can then use the generated C to build anything you like.

![](https://developer.repebble.com/assets/images/blog/ib-lead.png)

The UIs you build here can be exported from and imported to CloudPebble, and can be used both in CloudPebble and with the native SDK.

## Getting Started

The easiest way to get started with the UI Editor is to create a new, empty C project in [CloudPebble](https://cloudpebble.repebble.com/).

To create your first window, click "Add New" next to "Source Files", select "Window Layout", and name your new window:

![](https://developer.repebble.com/assets/images/blog/ib-new-window.png)

This will create two new files, `your_window.c` and `your_window.h`. You will build your user interface in `your_window.c`.

Click on the "Toolkit", then select some layers (e.g. [`TextLayers`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer")) to add. You can drag these UI elements around on the canvas and set proprties such as the text font or colour from the Properties tab to the right. We recommend changing the auto-generated "Layer ID" fields to something more obvious, as this is what the variables in the generated code will be called.

When your UI is ready you can add functionality by clicking the pencil and ruler on the far right of the window and adding code in and around the `show_your_window` and `hide_your_window` functions. Note that you should not change the code between the comments; nor should you change the comments themselves.

When you want to display your window you will have to set up something to show it — this is what the `show_your_window` function is for. Create a new C file called `main.c` and fill it with something like this:

```
#include \<pebble.h\>#include "your\_window.h"int main() {show\_your\_window();app\_event\_loop();return 0;}
```

Of course, you should always replace `your_window` in these examples with whatever you called your window.

Make sure you have saved everything, then go ahead and build your project!

## Going Further

Beyond simply displaying text, you can also upload fonts or black and white images and use those, too. Just add them as resources as you usually would; they will become available in the appropriate dropdowns for [TextLayers](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer"), [BitmapLayers](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md "BitmapLayer") and [ActionBarLayers](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md "ActionBarLayer")).

You can create multiple windows and register click handlers on those windows to move between them; take a look at [our user interface guide](https://developer.repebble.com/guides/user-interfaces.md) for details on how to do that. You can show new windows by including the `some_window.h` file and calling the relevant `show_some_window` function. Note, however, that single window cannot be reused again in the window stack.

If you want to add layers to your window that the UI editor does not support, you can still use the editor for the rest of the UI; then add code to create the extra elements in the `show_your_window` function.

And remember: this is just the first iteration! We plan to regularly enhance the UI editor to expand its capabilities. We would appreciate your feedback! If you have any comments, send them to [cloudpebble@getpebble.com](mailto:cloudpebble@getpebble.com) or post them [on our forum](https://forums.getpebble.com/categories/developer-discussion).

If you want to go further still, come visit us! We recently [announced our second annual Developer Retreat](https://developer.repebble.com/events/developer-retreat-2014/) and applications to attend are now open.

* * *


---


---

# Pebble SDK Tutorial (Part 2)

Source: https://developer.repebble.com/blog/2014/06/18/Your-First-Watchface/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 18 June 2014
- Chris Lewis

## Your First Watchface

### Previous Tutorial Parts

[Pebble SDK Tutorial (Part 1): Your First Watchapp](https://developer.repebble.com/blog/2014/06/10/Pebble-SDK-Tutorial-1.md)

### Introduction

This is the second in a series of articles aimed at helping developers new and experienced begin creating their own watchapps. In this section we will be using the [`TickTimerService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md "TickTimerService") to display the current time, which is the basis of all great watchfaces. After this, we will use [`GBitmap`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmap "GBitmap")s and [`BitmapLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md "BitmapLayer")s to improve the aesthetics of our watchface. By the end of this section, our app will look like this:

![final](https://developer.repebble.com/assets/images/blog/tut_2_frame_added.png "final")

### Getting Started

To begin creating this watchface, we will be using the [source code](https://gist.github.com/C-D-Lewis/a911f0b053260f209390) from the last post as a starting point, which you can import into [CloudPebble](https://cloudpebble.repebble.com/) as a new project [here](https://cloudpebble.net/ide/gist/a911f0b053260f209390).

As you may have noticed, the current watchapp is started from the Pebble main menu, and not on the watchface carousel like other watchfaces. To change this, go to 'Settings' in your CloudPebble project and change the 'App Kind' to 'Watchface'. This will cause the app to behave in the same way as any other watchface. If you were using the native SDK, this change would be done in the `appinfo.json` file.

Once this is done, we will modify the main C file to prepare it for showing the time. Remove the call to [`text_layer_set_text()`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md#text_layer_set_text "text\_layer\_set\_text") to prevent the watchface showing anything irrelevant before the time is shown. For reference, `window_load()` should now look like this:

```
void window\_load(Window \*window){//We will add the creation of the Window's elements here soon!g\_text\_layer = text\_layer\_create(GRect(0, 0, 144, 168));text\_layer\_set\_background\_color(g\_text\_layer, GColorClear);text\_layer\_set\_text\_color(g\_text\_layer, GColorBlack);layer\_add\_child(window\_get\_root\_layer(window), text\_layer\_get\_layer(g\_text\_layer));}
```

### Telling the Time

Now we can use the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") we created earlier to display the current time, which is provided to us once we register a [`TickHandler`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md#TickHandler "TickHandler") with the system. The first step to do this is to create an empty function in the format dictated by the [`TickHandler`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md#TickHandler "TickHandler") documentation page. This is best placed before it will be used, which is above `init()`:

```
void tick\_handler(struct tm \*tick\_time, TimeUnits units\_changed){}
```

This function is called by the system at a fixed tick rate depending on the [`TimeUnits`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md#TimeUnits "TimeUnits") value supplied when we register the handler. Let's do this now in `init()` before [`window_stack_push()`](https://developer.repebble.com/docs/c/User_Interface/Window_Stack.md#window_stack_push "window\_stack\_push"), using the [`MINUTE_UNIT`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md#MINUTE_UNIT "MINUTE\_UNIT") value to get an update every minute change:

```
tick\_timer\_service\_subscribe(MINUTE\_UNIT, (TickHandler)tick\_handler);
```

Now that we have subscribed to the [`TickTimerService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md "TickTimerService"), we can add code to the `tick_handler()` function to use the time information provided in the `tick_time` parameter to update the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer"). The data stored within this structure follows the [ctime struct tm format](http://www.cplusplus.com/reference/ctime/tm/). This means that we can access the current hour by using `tick_time->tm_hour` and the current minute by using `tick_time->tm_min`, for example. Instead, we will use a function called `strftime()` that uses the `tick_time` parameter to write a time-formatted string into a buffer we provide, called `buffer`. Therefore the new tick handler will look like this:

```
void tick\_handler(struct tm \*tick\_time, TimeUnits units\_changed){//Allocate long-lived storage (required by TextLayer)static char buffer[] = "00:00";//Write the time to the buffer in a safe mannerstrftime(buffer, sizeof("00:00"), "%H:%M", tick\_time);//Set the TextLayer to display the buffertext\_layer\_set\_text(g\_text\_layer, buffer);}
```

Now every time a minute passes `tick_handler()` will create a new string in the buffer and display it in the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer"). This is the basis of every watchface. However, the text contained in the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") is difficult to read because the default system font is very samll, so we will change some of the layout properties to better suit its purpose. Modify `window_load()` to add the relevant [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") functions like so:

```
void window\_load(Window \*window){//Create the TextLayerg\_text\_layer = text\_layer\_create(GRect(0, 59, 144, 50));text\_layer\_set\_background\_color(g\_text\_layer, GColorClear);text\_layer\_set\_text\_color(g\_text\_layer, GColorBlack);//Improve the layout to be more like a watchfacetext\_layer\_set\_font(g\_text\_layer, fonts\_get\_system\_font(FONT\_KEY\_BITHAM\_42\_BOLD));text\_layer\_set\_text\_alignment(g\_text\_layer, GTextAlignmentCenter);layer\_add\_child(window\_get\_root\_layer(window), text\_layer\_get\_layer(g\_text\_layer));}
```

Now the watchface should look more like a classic watchface with a larger font and centered text:

![largetext](https://developer.repebble.com/assets/images/blog/tut_2_largetext.png "large text")

### Adding Bitmaps

The next logical way to improve the watchface is to add some complementary images. These take the form of [`GBitmap`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmap "GBitmap")s, and are referenced by a `RESOURCE_ID` specified in CloudPebble Settings or `appinfo.json` when working with the native SDK. The first bitmap we wil add will be a smart border for the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer"), shown for you to use below:

![frame](https://developer.repebble.com/assets/images/blog/tut_2_frame.png "frame")

To add this image to our project in CloudPebble, click "Add New" next to Resources, navigate to your stored copy of the image above and give it an ID such as "FRAME", then click Save.

Once this is done, we can add it to the watchface. The first step is to declare two new global items: A [`GBitmap`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmap "GBitmap") to hold the loaded image and a [`BitmapLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md "BitmapLayer") to show it. Add these to the top of the file, alongside the existing global variables:

```
GBitmap \*g\_frame\_bitmap;BitmapLayer \*g\_frame\_layer;
```

The next step is to allocate the [`GBitmap`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmap "GBitmap"), show it using the [`BitmapLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md "BitmapLayer") and add it as a child of the main [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window"). [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer")s are drawn in the order they are added to their parent, so be sure to add the [`BitmapLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md "BitmapLayer") **before** the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer"). This will ensure that the time is drawn on top of the image, and not the other way around:

```
//Create and add the imageg\_frame\_bitmap = gbitmap\_create\_with\_resource(RESOURCE\_ID\_FRAME);g\_frame\_layer = bitmap\_layer\_create(GRect(7, 56, 129, 60));bitmap\_layer\_set\_bitmap(g\_frame\_layer, g\_frame\_bitmap);layer\_add\_child(window\_get\_root\_layer(window), bitmap\_layer\_get\_layer(g\_frame\_layer));
```

Once again, remember to add calls to `_destroy()` for each element to free memory in `window_unload()`:

```
void window\_unload(Window \*window){//We will safely destroy the Window's elements here!text\_layer\_destroy(g\_text\_layer);gbitmap\_destroy(g\_frame\_bitmap);bitmap\_layer\_destroy(g\_frame\_layer);}
```

With these steps completed, a re-compile of your project should yield something similar to that shown below:

![frameadded](https://developer.repebble.com/assets/images/blog/tut_2_frame_added.png "frame added")

The [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") is now surrounded by a crisp frame border. It's not amazing, but it's the start on a journey to a great watchface!

### Conclusion

There you have it: turning your simple watchapp into a basic watchface. In summary:

1. Modify the App Kind to be a watchface instead of a watchapp.
2. Add a subscription to the [`TickTimerService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md "TickTimerService") to get the current time.
3. Modify the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") layout to better suit the task of telling the time.
4. Add an image resource to the project
5. Display that image using a combination of [`GBitmap`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmap "GBitmap") and [`BitmapLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md "BitmapLayer").

From there you can add more images, change the text font and size and more to further improve the look of the watchface. In future posts you will learn how to use [`Timer`](https://developer.repebble.com/docs/c/Foundation/Timer.md "Timer")s and [`Animation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation")s to make it even better!

### Source Code

Just like last time, the full source code file can be found [here](https://gist.github.com/C-D-Lewis/17eb11ab355950595ca2) and directly imported into CloudPebble [as a new project](https://cloudpebble.net/ide/gist/17eb11ab355950595ca2). If your code doesn't compile, have a look at this and see where you may have gone wrong.

Send any feedback or questions to [@PebbleDev](http://twitter.com/PebbleDev) or [@Chris\_DL](http://twitter.com/Chris_DL).

* * *


---


---

# Pebble SDK Tutorial (Part 1)

Source: https://developer.repebble.com/blog/2014/06/10/Pebble-SDK-Tutorial-1/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 10 June 2014
- Chris Lewis

## Your First Watchapp

### Introduction

This is the first in a series of articles that will hopefully help newcomers and seasoned programmers alike begin to flex their creative muscles and make their own Pebble watchapps. If you prefer a more visual approach, Thomas has made videos you can watch [here](https://www.youtube.com/channel/UCFnawAsyEiux7oPWvGPJCJQ) to help you get started.

Firstly, make sure you are familiar with the following basic C language concepts. Pebble has [Developer Guides](https://developer.repebble.com/guides.md) that may help:

- Variables and variable scope (local or global?)
- Functions (definitions and calls)
- Structures
- Pointers
- Program flow (if, else etc.)
- Preprocessor statements (`#define`, `#include` etc.)

Up to speed? Good! Let's create our first watchapp.

### Development Environment

The easiest way to get started is to use [CloudPebble](https://cloudpebble.repebble.com/) , a free online IDE for Pebble. This approach requires no installations to start making watchapps. Advanced users can install the SDK on Linux, OS X or Windows (via VM such as [VirtualBox](https://www.virtualbox.org/)) for a more hands-on approach. Instructions for installing the native SDK can be found on the [Pebble Developer site](https://developer.repebble.com/sdk/install/linux/) . For this tutorial, we will be using CloudPebble.

### First Steps

To get started, log into [CloudPebble](https://cloudpebble.repebble.com/) and choose 'Create Project'.

1. Enter a suitable name for the project such as 'My First App'.
2. Set the project type to 'Pebble C SDK'.
3. Set the template as 'Empty project'.
4. Confirm with 'Create'.

To start entering code, choose 'New C file' on the left hand pane. C language source files typically have the extension '.c'. A suggested standard name is `main.c`, although this can be anything you like.

### Setting Up the Basics

The power behind the C language comes from its ability to be adapted for many different devices and platforms, such as the Pebble watch, through the use of SDKs such as this one. Therefore, to be able to use all the features the Pebble SDK has to offer us, we must include it at the start of the file by using the `#include` preprocessor statement (meaning it is processed before the rest of the code):

```
#include \<pebble.h\>
```

All C applications begin with a call to a function called `main()` by the host operating system, also known as the ‘entry point’ of the program. This must contain [`app_event_loop()`](https://developer.repebble.com/docs/c/Foundation/App.md#app_event_loop "app\_event\_loop"), and by convention also contains two other functions to manage the start and end of the watchapp's life:

- `init()` - Used to create (or initialize) our app.
- [`app_event_loop()`](https://developer.repebble.com/docs/c/Foundation/App.md#app_event_loop "app\_event\_loop") - Handles all events that happen from the start of the app to the end of its life.
- `deinit()` - Used to clean up after ourselves and make sure any memory we use is free for apps that are run after us.

Following these rules, our first function, `main()` looks like this:

```
int main(void){init();app\_event\_loop();deinit();}
```

All functions we call must be defined before they are used so that they are known to the compiler when the first call is encountered. To this end we will define our `init()` and `deinit()` functions before they are called in `main()` by placing them after the `#include` preprocessor statement and before the definition of `main()` itself. The resulting code file now looks like this:

```
#include \<pebble.h\>void init(){//Create app elements here}void deinit(){//Destroy app elements here}int main(void){init();app\_event\_loop();deinit();}
```

### Using the SDK

With the boilerplate app structure done, let's begin using the Pebble C SDK to create our first watchapp. The first element we will use is the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window"). We will declare our first instance of a [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") outside the scope of any function in what is known as a 'global variable', before it is first used. The reason for this is for us to be able to use this reference from any location within the program. By convention, a global variable's name is prefixed with `g_` to make it easily identifiable as such. An ideal place for these declarations is below the preprocessor statements in the source file.

Declare a pointer to a [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") structure to be created later like so:

```
Window \*g\_window;
```

At the moment, this pointer does not point anywhere and is unusable. The next step is to use the [`window_create()`](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_create "window\_create") function to construct a [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") element for the pointer to point to. Once this is done, we also register two references to the `window_load()` and `window_unload()` functions (known as handlers) which will manage the creation and destruction of the elements within that window. This is shown below:

```
void init(){//Create the app elements here!g\_window = window\_create();window\_set\_window\_handlers(g\_window, (WindowHandlers) {.load = window\_load,.unload = window\_unload,});}
```

The next logical step is to define what we mean by `window_load()` and `window_unload()`. In a similar fashion to `init()` and `deinit()`, these must be defined before they are first used; above `init()`, but below the definition of `g_window` at the top of the file. Think of them as the `init()` and `deinit()` equivalent functions for the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window"):

```
void window\_load(Window \*window){//We will add the creation of the Window's elements here soon!}void window\_unload(Window \*window){//We will safely destroy the Window's elements here!}
```

This modular approach to app creation allows a developer to create apps with all relevant sub-elements managed within the life of that particular [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window"). This process is shown visually in the diagram below:

![Lifecycle](https://developer.repebble.com/assets/images/blog/tut_1_lifecycle.png "Lifecycle")

As a responsible app developer, it is a good practice to free up any memory we use to the system when our app is closed. Pebble SDK elements use functions suffixed with `_destroy` for this purpose, which can be done for our [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") element in `deinit()`:

```
void deinit(){//We will safely destroy the Window's elements here!window\_destroy(g\_window);}
```

The final step in this process is to make the app actually appear when it is chosen from the Pebble menu. To do this we push our window to the top of the window stack using [`window_stack_push()`](https://developer.repebble.com/docs/c/User_Interface/Window_Stack.md#window_stack_push "window\_stack\_push"), placing it in the foreground in front of the user. This is done after the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") is created, and so we will place this call at the end of `init()`:

```
window\_stack\_push(g\_window, true);
```

The second argument denotes whether we want the push to be animated. This looks cool, so we use `true`! The app will now launch, but will be completely blank. Let's rectify that.

### Displaying Content

So far we have created and pushed an empty [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") element. So far so good. Now let's add our first sub-element to make it show some text. Introducing the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer")! This is an element used to show any standard string of characters in a pre-defined area, called a 'frame'. As with any element in the SDK, we begin with a global pointer to a structure-to-be of that type:

```
TextLayer \*g\_text\_layer;
```

The rest of the process of using the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") is very similar to that of the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window"). This is by design, and means it is easy to tell which functions to use as they are named in a 'plain English' style. Creating the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") will be done within the `window_load()` function, as it will be shown within the parent [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") (here called `g_window`).

The functions we call to perform this setup are almost self-explanatory, but I will go through them after the following segment. Can you spot the pattern in the SDK function names?

```
g\_text\_layer = text\_layer\_create(GRect(0, 0, 144, 168));text\_layer\_set\_background\_color(g\_text\_layer, GColorClear);text\_layer\_set\_text\_color(g\_text\_layer, GColorBlack);layer\_add\_child(window\_get\_root\_layer(window), text\_layer\_get\_layer(g\_text\_layer));
```

Now the explanation:

1. [`text_layer_create()`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md#text_layer_create "text\_layer\_create") - This creates the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") and sets its frame to that in the [`GRect`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect "GRect") supplied as its only argument to x = 0, y = 0, width = 144 pixels and height = 168 pixels (this is the size of the entire screen). Just like [`window_create()`](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_create "window\_create"), this function returns a pointer to the newly created [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer")
2. [`text_layer_set_background_color()`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md#text_layer_set_background_color "text\_layer\_set\_background\_color") - This also does what it says: sets the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer")'s background color to [`GColorClear`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types/Color_Definitions.md#GColorClear "GColorClear"), which is transparent.
3. [`text_layer_set_text_color()`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md#text_layer_set_text_color "text\_layer\_set\_text\_color") - Similar to the last function, but sets the text color to [`GColorBlack`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types/Color_Definitions.md#GColorBlack "GColorBlack").
4. [`layer_add_child()`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_add_child "layer\_add\_child") - This is used to add the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer")'s "root" [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer") (which is the part drawn to the screen) as a 'child' of the [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window")'s root layer. Simply put, all child [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer")s are drawn in front of their 'parents' and allows us to control layering of [`Layer`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#Layer "Layer")s and in which order they are drawn.

As should always be the case, we must add the required destruction function calls to free up the memory we used in creating the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer"). This is done in the parent [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window")'s `window_unload()` function, which now looks like this:

```
void window\_unload(Window \*window){//We will safely destroy the Window's elements here!text\_layer\_destroy(g\_text\_layer);}
```

Now for what we have been working towards all this time - making the app show any text we want! After creating the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer"), add a call to [`text_layer_set_text()`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md#text_layer_set_text "text\_layer\_set\_text") to set the text it should display, such as the example below:

```
text\_layer\_set\_text(g\_text\_layer, "Anything you want, as long as it is in quotes!");
```

Now you should be ready to see the fruits of your labor on your wrist! To do this we must compile our C source code into a `.pbw` package file that the Pebble app will install for us.

### Compilation and Installation

To do this, make sure you save your C file. Then go to the 'Compilation' screen in the left pane and click 'Run build'. After the compiler returns 'Succeeded', you can use either of the following options to install the app on your Pebble:

- Ensure you have enabled the [Pebble Developer Connection](https://developer.repebble.com/guides/tools-and-resources/developer-connection.md) and enter the IP address shown into the 'Phone IP' box. Click 'Install and Run' to install your app.
- Use the 'Get PBW' button in your phone's browser to install via the Pebble app.

If your code does not compile, compare it to the [sample code](https://gist.github.com/C-D-Lewis/a911f0b053260f209390) to see where you might have made an error. Once this is successful, you should see something similar to the screenshot below:

![Screenshot](https://developer.repebble.com/assets/images/blog/tut_1_preview.png "Screenshot")

### Conclusions

There you have it, a _very_ simple watchapp to show some text of your choosing. This was done by:

1. Setting up boilerplate app structure.
2. Creating a [`Window`](https://developer.repebble.com/docs/c/User_Interface/Window.md "Window") with a child layer, in this case the [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer").
3. Creating a [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") to show text on the screen.

By adding more types of layers such as [`BitmapLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/BitmapLayer.md "BitmapLayer") and `InverterLayer` we create much more sophisticated apps. By extension with [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage")s and [`Clicks`](https://developer.repebble.com/docs/c/User_Interface/Clicks.md "Clicks") we can begin to respond to user data and input. All this and more to come in future instalments!

### Source Code

The full source code file we have built up over the course of this article can be found [here](https://gist.github.com/C-D-Lewis/a911f0b053260f209390) and directly imported into CloudPebble [as a new project](https://cloudpebble.net/ide/gist/a911f0b053260f209390). If your code doesn't compile, have a look at this and see where you may have gone wrong.

Best of luck, and let me know what you come up with! Send any feedback or questions to [@PebbleDev](http://twitter.com/PebbleDev) or [@Chris\_DL](http://twitter.com/Chris_DL).

* * *


---


---

# API documentation now inside CloudPebble

Source: https://developer.repebble.com/blog/2014/04/14/API-documentation-in-CloudPebble/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 14 April 2014
- [Katharine Berry](https://developer.repebble.com/blog/authors/katharine/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/), [CloudPebble](https://developer.repebble.com/blog/tags/cloudpebble/)
- [Comments](https://developer.repebble.com/blog/2014/04/14/API-documentation-in-CloudPebble.md#comments)

To help make your Pebble development experience even better, CloudPebble can now display the API documentation for any function directly in the editor view.

First up, a brief summary of each function now appears at the bottom of the autocomplete popup, explaining the purpose of that function. This could help you remember, for instance, whether you wanted to set a layer's _bounds_ or _frame_.

![autocomplete summary view](https://developer.repebble.com/assets/images/blog/cloudpebble-autocomplete-fn-summary.png)

For more detail on any API function, you can hold down the 'alt' key (or 'option' on Macs) and click the function's name, which will show a popover including a description of the function, explanations of its parameters and return values, and any important considerations when using it:

![property_animation_create_layer_frame popover](https://developer.repebble.com/assets/images/blog/cloudpebble-api-popover.png)

This popover can be dismissed by clicking elsewhere or hitting the Escape key.

In addition to alt-clicking, you can also produce this popover using a keyboard shortcut. If you are using a mac, that shortcut is cmd-ctrl-shift-/ (which is the same as cmd-ctrl-? on US/UK keyboards). Otherwise, use ctrl-alt-shift-/ (or ctrl-alt-?). A popover explaining the function your caret is inside will appear:

![window_long_click_subscribe popover](https://developer.repebble.com/assets/images/blog/cloudpebble-api-popover-keyboard.png)

Again, this can be dismissed using the Escape key or by clicking elsewhere.

We hope this makes creating apps for Pebble easier and more enjoyable. And if you have suggestions on how we can make your development experience better, let us know [on GitHub](https://github.com/CloudPebble/CloudPebble/issues?state=open)!

* * *


---


---

# Easier app deployment from CloudPebble

Source: https://developer.repebble.com/blog/2014/04/04/Easier-app-deployment-from-Cloudpebble/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 04 April 2014
- [Katharine Berry](https://developer.repebble.com/blog/authors/katharine/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/), [CloudPebble](https://developer.repebble.com/blog/tags/cloudpebble/)
- [Comments](https://developer.repebble.com/blog/2014/04/04/Easier-app-deployment-from-Cloudpebble.md#comments)

We now have an even easier way for you to deploy apps to your watches! No longer will you have to launch the app, turn on the development server, and type in your IP address. Instead, you now simply need to select your phone from a list.

![CloudPebble phone list](https://developer.repebble.com/assets/images/blog/cloudpebble-phone-list.png)

Once you've selected your phone from the list, you can click any of the buttons below it as usual. If your phone's screen is on and the Pebble app is displayed, you don't need to do anything – it's entirely automatic. If your phone is on but the Pebble app is not running, you will see a notification like this, which you can just tap to complete setup.

![CloudPebble banner notice](https://developer.repebble.com/assets/images/blog/cloudpebble-ios-banner-notice.png)

If your phone's screen is off, you will receive a notification like this on your lock screen; swipe it to the right to complete the setup process.

![CloudPebble lock screen notice](https://developer.repebble.com/assets/images/blog/cloudpebble-ios-lock-screen-notice.png)

Do keep in mind that you must first enable Pebble Developer Mode in the iOS Settings app; if you haven't done this, CloudPebble will ask you to do so and try again. Don't worry about turning on the development server, it'll be switched on for you.

This feature requires that you have updated to iOS app 2.1.1. Unfortunately, it does not yet support Android. If we detect that you have no compatible devices we will automatically switch you to the manual IP entry view, where you can proceed as you have in the past.

![Legacy IP entry](https://developer.repebble.com/assets/images/blog/cloudpebble-legacy-ip-entry.png)

If you _do_ have supported devices but want to install on some other device for any reason, you can also enter the IP manually by clicking the "Enter phone IP manually." link under the dropdown.

We hope this makes it easier for you to get apps on to your watch!

* * *


---


---

# Build a Watchface

Source: https://developer.repebble.com/blog/2014/03/28/Build-a-Watchface/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 28 March 2014
- [Thomas Sarlandie](https://developer.repebble.com/blog/authors/thomas/)
- [Beautiful Code](https://developer.repebble.com/blog/tags/beautiful-code/)
- [Comments](https://developer.repebble.com/blog/2014/03/28/Build-a-Watchface.md#comments)

In this video we walk you through your first Pebble Watchface.

Learn how to:

- Build a Pebble app that behaves like a watchface
- Display the time and the date
- Arrange text fields on the screen
- Use the various system fonts
- Invert colors in one part of the screen

This is a follow up to our first video: "Introduction to Pebble development" - We recommend you start [with that one](https://developer.repebble.com/blog/2014/03/27/Introduction-to-Pebble-development.md) if you are new to Pebble.

This series of videos is intended for anyone with previous development experience. You certainly do not need to be a C expert but if you have never programmed, we recommend starting with [the Watchface Generator](http://www.watchface-generator.de/) or [Pebble Canvas](https://play.google.com/store/apps/details?id=com.pennas.pebblecanvas) (Android app).

The blog post mentioned in the video with all the Pebble system fonts [is available here](https://developer.repebble.com/blog/2013/07/24/Using-Pebble-System-Fonts.md).

This is the complete source code built in this video:

Cheers!

* * *


---


---

# CloudPebble now supports Simply.js

Source: https://developer.repebble.com/blog/2014/03/14/CloudPebble-now-supports-Simplyjs/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 14 March 2014
- [Katharine Berry](https://developer.repebble.com/blog/authors/katharine/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/), [CloudPebble](https://developer.repebble.com/blog/tags/cloudpebble/)
- [Comments](https://developer.repebble.com/blog/2014/03/14/CloudPebble-now-supports-Simplyjs.md#comments)

It's now even easier to get started with Pebble development or prototype new ideas!

CloudPebble recently gained support for building Simply.js projects – which means you can now write, build and install simple apps entirely in JavaScript and inside your web browser.

To get started, [head to CloudPebble](https://cloudpebble.repebble.com/) and create a Simply.js project:

![Create Simply.js project](https://developer.repebble.com/assets/images/blog/cloudpebble-simplyjs-create.png)

Once you've created the project you will be presented with a project containing a single file, `app.js`. This file will contain the standard Simply.js demo program, which demonstrates reacting to button clicks and accelerometer events. You can modify this script to contain anything you like; you can find some documentation and examples on the [Simply.js website](http://simplyjs.io/). We'll handily highlight lines with syntax errors as you type your code.

Once you've written your app, you can easily get it on your watch. Head to the compilation page and hit the blue Run build button. In a couple of seconds you'll be able to install your new app!

Make sure you have Wi-Fi enabled on your phone, enable developer mode, and enter the IP the app presents into the box. Then just hit Install & Run and you're set! Each time you change your Javascript code, you'll need to save the file, build it, and install.

Once your app is installed, you can use the View app logs button to view any output from your `console.log` statements.

And behold! Your own app, entirely in JavaScript:

![Simply Demo!](https://developer.repebble.com/assets/images/blog/cloudpebble-simplyjs-watch-screenshot.png)

You can install as many of these CloudPebble/Simply.js apps as you can fit on your watch. Have fun!

* * *


---


---

# Screenshot Barcodes Tutorials And Mao

Source: https://developer.repebble.com/blog/2013/07/26/Screenshot-Barcodes-Tutorials-And-Mao/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 26 July 2013
- [Thomas Sarlandie](https://developer.repebble.com/blog/authors/thomas/)
- [#makeawesomehappen](https://developer.repebble.com/blog/tags/makeawesomehappen/)
- [Comments](https://developer.repebble.com/blog/2013/07/26/Screenshot-Barcodes-Tutorials-And-Mao.md#comments)

It seems the summer days are only increasing the energy of Pebble developers! There were lots of new watchfaces [announced on the forums](https://forums.getpebble.com/categories/watchapp-directory) this week. It's getting hard to try all of them!

Watchfaces are a very visible part of the work they are doing but they are also inventing new ways to use the Pebble SDK. Featured this week: how to take screenshots of your apps, getting facebook and twitter on your wrist (for iOS and Android), wearing barcodes and paying your respect to an old Chinese custom!

## Taking screenshots of Pebble apps

The current SDK offers no easy way to make screenshots of your applications and most developers have resolved to either take pictures of their watch or mockup their interface in [Photoshop](https://forums.getpebble.com/discussion/4557/how-can-i-take-a-screenshot-of-a-pebble-watch-face) or with [HTML Canvas](http://blog.gazler.com/blog/2013/01/30/writing-your-first-pebble-watchface/).

This was not good enough for [Edward](https://github.com/epatel/) who decided to hack around the SDK a little bit (we will forgive you this time!) and wrote a [small library](https://github.com/epatel/pblindex/blob/capture/src/pblcapture.c) that developers can embed in an existing app to export screen captures.

The captures are received on an iPhone by his companion app and for those of you using httpebble, he has [even made a fork](https://github.com/epatel/httpebble-ios) of httpebble that includes screen capturing and sharing.

Here is a little demo:

Pretty awesome!

## Twitter, Facebook and more on the wrist

[Mybucketz](http://www.mybucketz.com/) is a free service to aggregate all your social medias. [Al took the time](https://forums.getpebble.com/discussion/6694/watch-app-mybucketz-lets-you-see-your-facebook-and-twitter-feeds-on-your-wrist-httpebble#latest) to write [a mybucketz watch application](http://www.mypebblefaces.com/view?fID=5074&aName=mybucketz&pageTitle=Facebook%2FTwitter+Feed+%28mybucketz%29&auID=6107) that works on Android and iOS (with httpebble) and allows you to get all your timelines on your wrist.

![Mybucketz screenshot](http://media.tumblr.com/6a78dd497fb864285b9456dcf2d65dae/tumblr_inline_mqd83aDvMs1qz4rgp.jpg)

## Wear your barcode

We already knew that you could load your [starbucks card](https://twitter.com/nickdube/status/331835268728512512) in a watchface and use it to pay for drinks at Starbucks. This has also been [reported to work](http://www.modaco.com/topic/363454-turn-your-pebble-into-a-tesco-clubcard-with-a-custom-watchface/) at Tesco in the UK.

So far the [technique used](http://www.reddit.com/r/pebble/comments/1dze2a/grocery_store_loyalty_card_on_pebble/) involved generating an image online and creating a new watchface with that image embedded (thanks to [http://www.watchface-generator.de/](http://www.watchface-generator.de/) for example).

This is now getting even easier thanks to [frethop](https://forums.getpebble.com/profile/1181/frethop) _Wear Your Barcode_ watchface. It is available on [mypebblefaces.com](http://www.mypebblefaces.com/view?fID=5165&aName=frethop&pageTitle=WYB%3A+Wear+Your+Barcode&auID=1336) and works with a companion [Android app](https://play.google.com/store/apps/details?id=com.kabestin.android.wristbarcode.view&hl=en): It supports carrying several barcodes in one watchface and you can save existing barcodes by scanning them with your phone.

So what barcode will you wear? Let us know in the comments!

## Tutorials

Still dreaming about developing for Pebble? This week brought more tutorials to help you get started!

[This three page tutorial on The Register](http://www.theregister.co.uk/2013/07/18/how_to_write_apps_for_the_pebble_smartwatch/) is a great way to discover the SDK. It covers how to do some basic graphics on Pebble, using the buttons and pushing your app to the watch. By the end of this tutorial, you will have a nice bouncing ball type of app, like demonstrated in this video:

If you want to dive deeper in the SDK, [Chris](http://twitter.com/Chris_DL) has just published [part 7](http://ninedof.wordpress.com/2013/07/21/pebble-watch-face-sdk-7-scrolllayers/) of his SDK Tutorial, covering `ScrollLayers`. If you missed them, the first part provided a good primer of basic C and the following posts cover different APIs of the SDK: installation, building a first watch face, animations, fonts and two-way communications.

## Dev Challenge

When you are done reading those tutorials, you might want to give this [developer challenge](http://www.reddit.com/r/pebble/comments/1imaq5/dev_challenge_chairman_mao_watch_for_pebble) a try!

The goal is to create a watchface that reproduces a classic Mao watch:

> If you have ever visited China, an almost essential souvenir is the infamous Chairman Mao watch. The watch features a picture of Chairman Mao and his hand waves as it runs. It defininitely falls into the so-tacky-it's-awesome camp, and is a "communist kitsch" must have! The other thing about the watches is that, being cheaply made in China, they are also almost guaranteed to break after a few days of use....

![Mao watch](https://developer.repebble.com/assets/images/blog/maowatch.gif)

## Coming up next week

We cannot wait to see what new cool apps will come over the next week, make sure to let us know about your creations!

* * *


---

