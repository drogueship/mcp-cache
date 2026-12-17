# Pebble SDK, CLI & Platforms

_Sections: 222_

---

# Pebble Developer Documentation

SDK 4.44. 848 pages. Index: https://developer.repebble.com/llms.txt


---

# Installing the Pebble SDK

Source: https://developer.repebble.com/sdk/

The easiest way to start building a Pebble watchface or app is with [CloudPebble](https://cloudpebble.repebble.com) - no installation required. It runs entirely in your browser!

Otherwise, if you are somewhat command-line knowledgeable, you can follow the instructions below to install the SDK locally on your computer.

## Install dependencies

#### MacOS

You will need to install Node.js and libpng. The easiest way is with [Homebrew](https://brew.sh/):

```
brew install node libpng
```

#### Ubuntu

You will need to install a few dependencies to make the SDK run:

```
sudo apt install nodejs npm libsdl2-2.0-0 libglib2.0-0 libpixman-1-0 zlib1g libsndio7.0
```

> Note: if you already have `node` installed, you can install only:

```
sudo apt install libsdl2-2.0-0 libglib2.0-0 libpixman-1-0 zlib1g libsndio7.0
```

#### Fedora

```
sudo dnf install nodejs SDL2 glib2 pixman zlib sndio
```

#### Windows

The Pebble SDK does not run on Windows, but you can use WSL. Install Ubuntu in WSL, and then use the instructions above to install dependencies.

## Download the Pebble CLI

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), a fast package manager for Python.

Then, run:

```
uv tool install pebble-tool
```

> Note: The `pebble` tool requires Python 3.10 to 3.13. Python 3.14 is not supported yet.

Not every language and feature is available on every watch. See the platform support table in [_Hardware Information_](https://developer.repebble.com/guides/tools-and-resources/hardware-information.md).

The `sdkVersion` field in `package.json` stays `"3"` for every app, including apps built with SDK 4.x. The version of the `pebble` tool (5.x) is not the version of the SDK (4.x); run `pebble sdk list` to see which SDKs are installed.

## Next Steps

Now that you have the Pebble SDK downloaded and installed on your computer, it is time to create your first app!

#### Create a Pebble app

Install the latest SDK:

```
pebble sdk install latest
```

Create a project (for example, called myproject):

```
pebble new-project myproject
```

Compile the project (after `cd`ing to your project directory):

```
pebble build
```

Install the app on an emulator for the Pebble Time:

```
pebble install --emulator basalt
```

Or, install the app on the watch through the Pebble mobile app (install it from [repebble.com/app](https://repebble.com/app)). In the Pebble mobile app, sign in with your Pebble account, open the _Devices_ tab, tap the three dot icon on your watch and enable the _Dev Connection_ toggle. Then, on your computer, sign in to the same Pebble account and install:

```
pebble login
pebble install --cloudpebble
```

See [_Developer Connection_](https://developer.repebble.com/guides/tools-and-resources/developer-connection.md) for details and for the LAN connection, which works without signing in.

#### Learn more

The best way to learn is by checking out our examples apps: [weather](https://github.com/pebble-examples/pebblekit-js-weather/), [simple game](https://github.com/pebble-hacks/pandas-and-bananas/), [concentricity watchface](https://github.com/pebble-examples/concentricity/), and [many more](https://developer.repebble.com/examples.md)! Or try [tutorials](https://developer.repebble.com/tutorials.md) for a step-by-step guide on how to write a simple C Pebble application.

#### Using an AI coding agent

`pebble new-project --ai myproject` also writes instruction files for Claude Code and Cursor, and every page of this site has a Markdown version for agents to read. See [_Building with AI Agents_](https://developer.repebble.com/guides/ai-agents.md) for the files, the documentation index at `/llms.txt` and the emulator commands an agent can use to check its work.

### Installation Problems?

On Linux, check the following first:

- On WSL2, install `build-essential` before installing the SDK: `sudo apt install build-essential`.
- The emulator needs glibc 2.38 or newer. Ubuntu 22.04 ships an older glibc, so use Ubuntu 24.04 or newer.
- On Fedora, the emulator needs `libsndio`: `sudo dnf install sndio`.

If the emulator gets into a strange state, for example it will not boot, keeps an app you have removed, or an install times out, run `pebble kill` to stop it and `pebble wipe` to reset its stored data, then install again.

Check the [FAQ](https://developer.repebble.com/faqs.md) next - common install, emulator, and `pebble` tool errors are answered there.

If you're still stuck, ask on the [Pebble Developer Forum](https://forum.repebble.com/c/developers-ask-questions-and-get-help/7). Please provide as many details as you can about the issues you may have encountered.

**Tip:** Copying and pasting commands from your Terminal output will help a great deal.


---


---

# Pebble SDK 4.44 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.44/

_Release Date: November 4 2026_

This release rolls up everything that shipped in firmware 4.34 through 4.44.3. The headline features are microphone access for apps, phone-side plugins with manifest version 2, and larger apps on Emery and Gabbro.

### Changes to Firmware

- Apps built with SDK 2.x or 3.x no longer crash when they open an [`ActionMenu`](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md "ActionMenu") or draw a menu (fixed in 4.44.2). Menu drawing used more stack than their 2 KiB allows.
- Text that uses styled Latin letters and digits (the Mathematical Alphanumeric Symbols, Letterlike Symbols and fullwidth forms often found in display and channel names) now renders with the plain glyphs instead of wildcard boxes.
- When the active language pack has no glyph for a character, the other installed language packs are searched before the fallback font, so for example Chinese text renders while another language pack is active.
- [`wakeup_schedule()`](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#wakeup_schedule "wakeup\_schedule") now only returns `E_RANGE` when the new wakeup is within a minute of one of the calling app's own wakeups. Other apps can no longer block a time slot. Wakeups from different apps that are due at the same time are spaced out when they fire instead.
- Dictation now vibrates when it fails.
- Characters in Supplementary Private Use Area-A (U+F0000 to U+FFFFD), where icon fonts such as Nerd Fonts put their glyphs, are no longer dropped before the font lookup, so custom fonts can draw them.
- A wakeup that fires after the watch has been still for 30 minutes now takes the watch out of its low power stationary mode, so the app can vibrate and turn the backlight on as usual. Vibrations and the backlight used to stay off in these wakeups.
- The "Listening" indicator shown while an app uses the microphone has a new design. On Emery and Flint, a bar slides up from the bottom of the screen and after 3 seconds shrinks into a square in the bottom-left corner. On Gabbro, a red dome with a microphone icon rises from the bottom edge. The height the indicator reserves doesn't change when the bar shrinks, so apps laid out with the unobstructed area don't move again.
- [`layer_get_unobstructed_bounds()`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_get_unobstructed_bounds "layer\_get\_unobstructed\_bounds") now takes the layer's position within its parent into account. A layer that doesn't start at its parent's origin, such as a content layer below a status bar, used to get bounds that reached into the obstructed area.

### Changes to SDK

- Added the Microphone API for the Emery, Flint and Gabbro platforms. Both parts are only available to foreground watchapps (never watchfaces), and the system shows a "Listening" indicator that reduces the unobstructed area while the microphone is running. Streaming and capture can't run at the same time. The Microphone API requires firmware 4.44.3. See the new [Microphone guide](https://developer.repebble.com/guides/events-and-services/microphone.md). 
  - [`mic_stream_to_phone_start()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_stream_to_phone_start "mic\_stream\_to\_phone\_start"), [`mic_stream_to_phone_stop()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_stream_to_phone_stop "mic\_stream\_to\_phone\_stop") and [`mic_stream_to_phone_is_active()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_stream_to_phone_is_active "mic\_stream\_to\_phone\_is\_active") stream the microphone to the app's PebbleKit JS companion. The phone delivers 16 kHz, 16-bit mono PCM to JavaScript as `audiostreamstart`, `audiostream` and `audiostreamstop` events.
  - [`mic_capture_start()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_capture_start "mic\_capture\_start"), [`mic_capture_stop()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_capture_stop "mic\_capture\_stop") and [`mic_capture_is_active()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_capture_is_active "mic\_capture\_is\_active") capture 16 kHz ([`MIC_CAPTURE_SAMPLE_RATE`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MIC_CAPTURE_SAMPLE_RATE "MIC\_CAPTURE\_SAMPLE\_RATE")) mono 16-bit PCM on the watch, delivered to the app in 20 ms frames.
  - Apps must declare `WatchMicrophone` in `usesPermissions` and use manifest version 2. Otherwise the phone refuses the request (capture returns `MicCaptureStartErrPermissionDenied`). The build now warns when an app calls [`mic_capture_start()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_capture_start "mic\_capture\_start") or [`mic_stream_to_phone_start()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_stream_to_phone_start "mic\_stream\_to\_phone\_start") without that permission.
  - [`layer_get_mic_accessory_bounds()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#layer_get_mic_accessory_bounds "layer\_get\_mic\_accessory\_bounds") returns the space next to the "Listening" indicator once it has shrunk into the corner, so apps can show their own status there, such as an elapsed time or a level meter. It is always `false` on Gabbro.
- pbws are now built with `manifestVersion` 2 by default. A version 2 app only gets the permissions and network access it declares, so the build warns when an app with PebbleKit JS declares no `usesPermissions`. Version 1 is still available, but asking for it together with `plugin`, `usesPermissions` or `configPage` now fails the build.
- Added the `pebble convert-manifest` command, which converts an existing project's `package.json` to the new manifest version 2 format. Manifest version 1 is deprecated and may stop building in a future SDK release, so we recommend converting your projects now.
- Added build support for phone-side plugins. The plugin script and bundled config page declared in the `plugin` block of `package.json` are packed into the pbw, the block is validated when the project is configured, and the new `projectType` `"plugin"` builds a plugin with no watchapp.
- Apps on Emery and Gabbro can now use more than 64 KiB of code and static data, up to the platform's 128 KiB app segment. The app header now records 24-bit load and virtual sizes. Apps that use more than 64 KiB require firmware 4.40 or later.
- C++ static constructors and destructors, ` __attribute__ ((constructor))`/` __attribute__ ((destructor))` functions and `atexit()` handlers now run in apps. Constructors run before `main()`, and destructors and `atexit()` handlers run after `main()` returns (not when calling `exit()`). Apps are now linked without the toolchain startup files.
- The build now prints the toolchain it uses.
- Added the `waf clangdb` build command, which writes the compile commands the app build runs to `build/compile_commands.json`. `pebble compile-commands` uses it from pebble-tool 5.1.1, so editors see the flags, include paths and sources the project's `wscript` sets up, including sources outside `src/` and C++.
- Fonts in the resource schema now document the `pixelHeight` key.
- Fixed rebuilds not picking up changes to `messageKeys` and timeline resources.
- Welcome Linux-aarch64! While we have been supplying toolchains for it, you couldnt use it without building your own pypkjs. Now you can!
- The SDK now requires pebble-tool 5.1.0 or later.

### Changes to Alloy

- The 60 px Leco fonts (Leco-Regular 60 and Leco-Bold 60) can now be used from Alloy.
- Fatal errors in Alloy apps, such as drawing text with a compressed `*-mask` font, now end the app and show the reason in the fatal error dialog instead of rebooting the watch. Use the uncompressed `*-alpha` fonts.
- Allocation failures in Alloy apps now raise a JavaScript exception instead of crashing the app. Previously this could leave a watchface in a reboot loop.

### Changes to Emulator

- The emulator now supports the microphone. `pebble emu-mic` feeds it audio and `pebble emu-permission` changes app permissions (both require pebble-tool 5.1.0).


---


---

# Pebble SDK 4.33.1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.33.1/

_Release Date: August 14 2026_

This is a hotfix for [SDK 4.33](https://developer.repebble.com/sdk/changelogs/4.33.md). Apps compiled with SDK 4.33.1 still install and run on firmware 4.33 and 4.33.1, but the recognizer crash fix below only ships on firmware 4.33.2; this hotfix only updates the emulator.

### Changes to Firmware

- Fixed a crash when adding the new touch recognizers ([`app_touch_navigation_enable()`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TouchService.md#app_touch_navigation_enable "app\_touch\_navigation\_enable")) to an app.

### Changes to SDK

None.

### Changes to Emulator

- The emulator now runs firmware 4.33.2, which includes the recognizer crash fix.


---


---

# Pebble SDK 4.33 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.33/

_Release Date: August 12 2026_

This release rolls up everything that shipped in firmware 4.18 through 4.33. The headline features are touch support for apps, heart rate variability sampling, and a major Alloy (Moddable) update.

### Changes to Firmware

- Touch navigation is now enabled by default on watches with a touchscreen. Taps and swipes are translated into button events for menus, scroll views, action bars and action menus.
- Shake and tap events caused by the watch's own vibration are now filtered out, so [`accel_tap_service_subscribe()`](https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService.md#accel_tap_service_subscribe "accel\_tap\_service\_subscribe") subscribers no longer receive spurious events during notifications.
- Daily health metrics no longer saturate at 16-bit values, so step counts and calories above 65,535 are reported correctly by [`health_service_sum_today()`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_sum_today "health\_service\_sum\_today").
- Fixed the Back+Up button combination in left-handed mode.

### Changes to SDK

- Added a touch gesture Recognizer API for apps: [`tap_recognizer_create()`](https://developer.repebble.com/docs/c/User_Interface/Gesture_Recognizers.md#tap_recognizer_create "tap\_recognizer\_create"), [`pan_recognizer_create()`](https://developer.repebble.com/docs/c/User_Interface/Gesture_Recognizers.md#pan_recognizer_create "pan\_recognizer\_create") and [`swipe_recognizer_create()`](https://developer.repebble.com/docs/c/User_Interface/Gesture_Recognizers.md#swipe_recognizer_create "swipe\_recognizer\_create") create recognizers that report started/updated/completed/cancelled events to a callback, with helpers to query the tap point ([`tap_recognizer_get_tap_point()`](https://developer.repebble.com/docs/c/User_Interface/Gesture_Recognizers.md#tap_recognizer_get_tap_point "tap\_recognizer\_get\_tap\_point")), pan deltas and velocity ([`pan_recognizer_get_total_delta()`](https://developer.repebble.com/docs/c/User_Interface/Gesture_Recognizers.md#pan_recognizer_get_total_delta "pan\_recognizer\_get\_total\_delta"), [`pan_recognizer_get_delta_since_start()`](https://developer.repebble.com/docs/c/User_Interface/Gesture_Recognizers.md#pan_recognizer_get_delta_since_start "pan\_recognizer\_get\_delta\_since\_start"), [`pan_recognizer_get_delta_since_prev()`](https://developer.repebble.com/docs/c/User_Interface/Gesture_Recognizers.md#pan_recognizer_get_delta_since_prev "pan\_recognizer\_get\_delta\_since\_prev"), [`pan_recognizer_get_velocity()`](https://developer.repebble.com/docs/c/User_Interface/Gesture_Recognizers.md#pan_recognizer_get_velocity "pan\_recognizer\_get\_velocity")) and swipe direction and velocity ([`swipe_recognizer_get_direction()`](https://developer.repebble.com/docs/c/User_Interface/Gesture_Recognizers.md#swipe_recognizer_get_direction "swipe\_recognizer\_get\_direction"), [`swipe_recognizer_get_velocity()`](https://developer.repebble.com/docs/c/User_Interface/Gesture_Recognizers.md#swipe_recognizer_get_velocity "swipe\_recognizer\_get\_velocity")). Recognizers are attached to a window with [`window_attach_recognizer()`](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_attach_recognizer "window\_attach\_recognizer"), and [`recognizer_set_simultaneous_with()`](https://developer.repebble.com/docs/c/User_Interface/Gesture_Recognizers.md#recognizer_set_simultaneous_with "recognizer\_set\_simultaneous\_with") / [`recognizer_set_fail_after()`](https://developer.repebble.com/docs/c/User_Interface/Gesture_Recognizers.md#recognizer_set_fail_after "recognizer\_set\_fail\_after") control how multiple recognizers interact.
- Added [`app_touch_navigation_enable()`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TouchService.md#app_touch_navigation_enable "app\_touch\_navigation\_enable") so apps can opt in to system touch navigation (existing apps are opted out by default), and [`window_set_touch_bridge_disabled()`](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_set_touch_bridge_disabled "window\_set\_touch\_bridge\_disabled") to keep the system from bridging touches to button events on a window that handles its own touch input.
- [`TouchEvent`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TouchService.md#TouchEvent "TouchEvent") gained a `non_navigational` flag, set on touches that arrive while no interaction session is active.
- Added heart rate variability APIs: the [`HealthEventHRVUpdate`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthEventHRVUpdate "HealthEventHRVUpdate") event, [`health_service_peek_hrv_ppi_ms()`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_peek_hrv_ppi_ms "health\_service\_peek\_hrv\_ppi\_ms") to read the latest peak-to-peak interval, and [`health_service_set_hrv_sample_period()`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_set_hrv_sample_period "health\_service\_set\_hrv\_sample\_period") to request HRV sampling. HRV and heart rate sample periods are independent requests that share the app's sensor subscription.
- Added [`alarm_service_peek_next()`](https://developer.repebble.com/docs/c/Foundation/Event_Service/AlarmService.md#alarm_service_peek_next "alarm\_service\_peek\_next") to query the next scheduled system alarm, e.g. for an alarm indicator on a watchface.
- The maximum app binary size on Emery and Gabbro is now 128 KiB (up from 64 KiB). The loaded image and RAM footprint are still limited to 64 KiB each; the extra room is available for relocation data.
- [`ACTION_BAR_WIDTH`](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#ACTION_BAR_WIDTH "ACTION\_BAR\_WIDTH") on Gabbro changed from 34 to 40 pixels. Apps that derive layout from this constant will adapt automatically when rebuilt.
- [`ScrollLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md "ScrollLayer") (and by extension [`MenuLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md "MenuLayer")) carries internal touch navigation state; `sizeof(ScrollLayer)` grows when recompiling apps that embed one by value.
- The app loader now accepts binaries produced by newer ARM toolchains (unaligned relocation tables and targets) and rejects malformed binaries cleanly instead of corrupting memory.
- The firmware C library backing the SDK's standard library functions ([`snprintf`](https://developer.repebble.com/docs/c/Standard_C/Format.md#snprintf "snprintf"), [`strftime`](https://developer.repebble.com/docs/c/Standard_C/Time.md#strftime "strftime"), etc.) is now picolibc.

### Changes to Alloy

- Updated Moddable (Alloy) to SDK 8.3.1, bringing the XS engine to 17.8 with Explicit Resource Management: `using` declarations, `Symbol.dispose`, `DisposableStack` and `SuppressedError` are now available. Every closable Alloy class (buttons, sensors, messages, files, network clients and more) aliases `Symbol.dispose` to its `close()` method, so they can be managed with `using`.
- Added the `pebble/health` module, a JavaScript interface to the Health service: read current metrics (`Health.metric.get()`), query sums and averages over time ranges (`Health.metric.query()`), check availability and permissions (`Health.metric.accessible()`), register metric threshold alerts (`Health.metric.Alert`), inspect activities (`Health.activity.get()` / `iterate()`), control the heart rate sample period (`Health.heartRate.samplePeriod`) and read minute-by-minute history (`Health.history.byMinute()`).
- Added a `"health"` event on the `watch` global, delivering `"significant"`, `"movement"`, `"sleep"`, `"metric"`, `"heart rate"` and `"heart rate variability"` updates.
- `pebble/button` now supports click recognizers: configure `single` (with an optional repeat interval), `long` (with an optional delay), `multi` (with click count and timeout options) or `raw` handling per button, and the `onPush` callback now also reports which recognizer fired, the click count and whether it is a repeat. Existing code using the previous press/release behavior continues to work unchanged (`raw` is the default).
- `trace()` output now goes to the app log when the xsbug debugger is not connected, so it shows up in `pebble logs`.
- Fixed a crash when timers or app messages fired while an app was exiting.
- Compatibility note: apps built with this SDK use XS 17.8 byte code and require firmware 4.32 or later. Apps built with older SDKs (4.17 or lower) continue to install and run on new firmware without a rebuild.

### Changes to Emulator

- The emulator now supports injecting health metrics (steps, distance, calories, active time, sleep).


---


---

# Pebble SDK 4.17 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.17/

_Release Date: June 23 2026_

Welcome to another SDK release! We've taken quite some time on this one we hope you'll enjoy it!

### Changes to SDK

- Added [`persist_get_max_size()`](https://developer.repebble.com/docs/c/Foundation/Storage.md#persist_get_max_size "persist\_get\_max\_size") to query the per-app persistent storage limit at runtime.
- Added [`speaker_is_muted()`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#speaker_is_muted "speaker\_is\_muted") to check the system-wide speaker mute state.
- Added a backlight service for apps: [`backlight_service_subscribe()`](https://developer.repebble.com/docs/c/Foundation/Event_Service/BacklightService.md#backlight_service_subscribe "backlight\_service\_subscribe") / [`backlight_service_unsubscribe()`](https://developer.repebble.com/docs/c/Foundation/Event_Service/BacklightService.md#backlight_service_unsubscribe "backlight\_service\_unsubscribe") with a [`BacklightHandler`](https://developer.repebble.com/docs/c/Foundation/Event_Service/BacklightService.md#BacklightHandler "BacklightHandler") callback that fires when the backlight turns on or off.
- Added [`launch_button()`](https://developer.repebble.com/docs/c/Foundation/Launch_Reason.md#launch_button "launch\_button") and [`launch_get_quick_launch_action()`](https://developer.repebble.com/docs/c/Foundation/Launch_Reason.md#launch_get_quick_launch_action "launch\_get\_quick\_launch\_action") (with the new [`AppQuickLaunchAction`](https://developer.repebble.com/docs/c/Foundation/Launch_Reason.md#AppQuickLaunchAction "AppQuickLaunchAction") type) so apps can tell how they were quick launched.
- Exposed the speaker playback limits [`SPEAKER_MAX_NOTES`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SPEAKER_MAX_NOTES "SPEAKER\_MAX\_NOTES") (256), [`SPEAKER_MAX_TRACKS`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SPEAKER_MAX_TRACKS "SPEAKER\_MAX\_TRACKS") (4), and [`SPEAKER_MAX_SAMPLE_BYTES_TOTAL`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SPEAKER_MAX_SAMPLE_BYTES_TOTAL "SPEAKER\_MAX\_SAMPLE\_BYTES\_TOTAL") (16 KiB) so apps can validate input before calling the Speaker API.
- Added the [`kModdableCreationFlagDebug`](https://developer.repebble.com/docs/c/Foundation/Alloy.md#kModdableCreationFlagDebug "kModdableCreationFlagDebug") flag for Alloy (Moddable) apps to enable xsbug debugging.
- Updated Moddable (Alloy) to SDK 8.2.3.
- Added FFI (Foreign Function Interface) support to Alloy, letting JavaScript apps call native C functions directly.
- Expanded the Alloy JavaScript API with new modules and globals: 
  - `pebble/dictation` - capture speech as text.
  - `pebble/wakeup` - schedule the app to launch at a future time, with a `"wakeup"` event and `watch.wake` launch info.
  - `pebble/vibes` - short/long/double pulses and custom vibration patterns.
  - `watch.light()` - control the backlight.
  - `watch` / `screen` / `device` info (`watch.model`, `watch.firmwareVersion`, `watch.hour12`, `watch.launch`, `screen.width` / `height` / `round` / `color`, `device.sensor`).
  - App lifecycle and display events on `watch`: `"willFocus"`, `"didFocus"`, and `"resize"`.
- Added a `pebble build --debug` mode that compiles your app without optimizations (`-O0`) and defines `PBL_DEBUG` for easier debugging. For Alloy (Moddable) apps it also enables the xsbug JavaScript debugger. Debug builds are written to a `_debug.pbw` bundle.
- `pebble install` now auto-launches xsbug and bridges the JavaScript debugger over the connection when installing a `--debug` Alloy build, so the debugger is attached before the app boots. (`pebble logs` likewise prefers the `_debug` bundle when present.)
- Requires `pebble-tool` ≥5.0.38.


---


---

# Pebble SDK 4.9.169 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.9.169/

_Release Date: May 1 2026_

### Changes to Firmware

- Added speaker playback support, including an app-facing Speaker API.
- Added RGB backlight support with a new backlight color preference and modal preempt behavior when the color changes.
- Added a Touch toggle in Settings and a global touch enable flag; touch events trigger the backlight while a touch app is subscribed.
- Added a Health Tracking on/off toggle in Settings, plus a setting to toggle heart-rate tracking during activities. HRM activity tracking is now off by default.
- Added music app settings for volume controls and a progress bar.
- Emery layout improvements: adapted alarm and calendar timeline layouts, adjusted kickstart and watchface offsets, used larger LECO font on the low-power watchface, and used larger workout fonts on big displays.
- Added QEMU virtual platforms and drivers for `qemu_emery`, `qemu_flint`, and `qemu_gabbro` (including RGB backlight, Audio, and a QEMU touch driver).
- Various bug fixes and stability improvements.

### Changes to SDK

- Added Speaker API for apps, gated by the new `PBL_SPEAKER` define (set on Emery and Flint).
- Exposed the touch service API to apps, with a new `PBL_TOUCH` define on Emery and Gabbro and an `is_enabled` query plus per-task state.
- Added [`light_set_color`](https://developer.repebble.com/docs/c/User_Interface/Light.md#light_set_color "light\_set\_color") / [`light_set_system_color`](https://developer.repebble.com/docs/c/User_Interface/Light.md#light_set_system_color "light\_set\_system\_color") and the new `PBL_RGB_BACKLIGHT` define on Emery for full-tint backlight control; [`light_set_color_rgb888()`](https://developer.repebble.com/docs/c/User_Interface/Light.md#light_set_color_rgb888 "light\_set\_color\_rgb888") is also available.
- Added [`rot_bitmap_layer_get_layer()`](https://developer.repebble.com/docs/c/User_Interface/Layers/RotBitmapLayer.md#rot_bitmap_layer_get_layer "rot\_bitmap\_layer\_get\_layer") and the [`AppGlanceSliceLayout`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md#AppGlanceSliceLayout "AppGlanceSliceLayout") type to the public API.
- Updated Moddable (Alloy) to SDK 8.0.0, adding Pebble Touch support.
- Built `.pbw` files now have private metadata stripped.
- Fixed the aplite check in [`PBL_PLATFORM_SWITCH_DEFAULT`](https://developer.repebble.com/docs/c/Foundation/Platform.md#PBL_PLATFORM_SWITCH_DEFAULT "PBL\_PLATFORM\_SWITCH\_DEFAULT").
- Requires `pebble-tool` ≥5.0.32.


---


---

# Pebble SDK 4.9.148 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.9.148/

_Release Date: March 26 2026_

**Important:** Due to an oversight in SDK 4.9.127, all Alloy apps compiled with that version need to be recompiled with SDK 4.9.148. We apologize for the inconvenience.

### Changes to Firmware

- Added Hebrew language support, including Heebo fonts and improved right-to-left / bidirectional text rendering.
- Added support for Unicode space characters (em space, en space, non-breaking space, etc.) with correct widths and line-breaking behavior.
- Added manual time and date setting in the Settings menu, with a toggle between automatic (phone sync) and manual time sources.
- Added Back + Up button combo as a new quick launch shortcut from the watchface.
- Added deep sleep tracking display on black-and-white watches.
- Added heart rate monitoring interval setting.
- Improved display rendering: fixed bitblt overflow crash on displays wider than 255 pixels, forced display refresh on orientation changes, and fixed reversed bezel-mode animation direction.
- Removed RockyJS / JerryScript runtime support. JavaScript apps should use the Alloy (Moddable) framework introduced in SDK 4.9.127.
- Various bug fixes and stability improvements.

### Changes to SDK

- Added `RESOURCE_ID_LECO_60_NUMBERS_AM_PM` and `RESOURCE_ID_LECO_60_BOLD_NUMBERS_AM_PM` system font resources.
- Added [`kModdableCreationFlagLogInstrumentation`](https://developer.repebble.com/docs/c/Foundation/Alloy.md#kModdableCreationFlagLogInstrumentation "kModdableCreationFlagLogInstrumentation") flag for Alloy apps to enable XS instrumentation logging. Only really needed for advanced use-cases!
- Updated Moddable (XS engine) to version 7.2.1.


---


---

# Pebble SDK 4.9.127 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.9.127/

_Release Date: February 20 2026_

After some test releases and a lot of hard work, we're excited to announce the release of Pebble SDK 4.9.127! This release includes a number of new features and improvements, such as the new Alloy JavaScript framework, support for Pebble Round 2, and much more. We also made various bug fixes and stability improvements to ensure a better development experience.

### Changes to Firmware

- Added QEMU virtual platforms for development: `silk_flint`, `snowy_emery`, and `spalding_gabbro`.
- Added legacy app rendering mode, allowing apps compiled for older platforms to run scaled on larger displays.
- Added Arabic text shaping and right-to-left (RTL) text support, including mixed RTL-LTR text with correct justification.
- Added SpO2 support in the HRM manager.
- Added accent/highlight color settings with contrast-compatible colors.
- Added display orientation / left-handed mode support.
- Added QR code rendering support.
- Notification improvements: custom vibration patterns, timed mute options, alternative notification designs, and expanded known app icon mappings.
- Various bug fixes and stability improvements!

### Changes to SDK

- Added Alloy, a modern JavaScript framework based on the Moddable SDK, for building Pebble apps with support for the latest features and platforms.
- Ported all SDK scripts and tools to Python 3.
- Updated WAF build system to 2.1.4.
- Updated Toolchain to GCC 14 (note that this may cause some warnings in older code).
- Added `ctx.pbl_suppress_newer_gcc_warnings()` to suppress warnings in legacy code when using the new toolchain. (Add to configure in your wscript)
- Added BDF and PBF font support for resources.
- Added `moddable` project type to create apps using the Alloy framework.
- Added `Flint` and `Gabbro` platforms.
- Increased `MAX_FONT_GLYPH_SIZE` to 512 for emery and gabbro.
- Added 1% battery reporting granularity on new QEMU platforms.
- Requires `pebble-tool` ≥5.0.23.


---


---

# Pebble SDK 4.3 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.3/

_Release Date: November 23 2016_

### Changes to Firmware

- Added heart rate zones to the Health app.
- Added a heart rate measurement characteristic to the Pebble GATT profile, enabling mobile apps to retrieve live heart rate data from Pebble watches with a built-in heart rate monitor.
- Added [`HealthMetricHeartRateRawBPM`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricHeartRateRawBPM "HealthMetricHeartRateRawBPM") to allow access to raw heart rate measurements from supported watches.
- Added Kickstart watchface.
- Added the display of heart rate measurements in the sports app when a 3rd party app uses the Sports API.
- Added voice reminders on Pebble for iOS users.
- Improved measurements of heart rate on Pebble 2 devices.
- Bug fixes and improvements.

### Changes to SDK

- Fixed a bug where the Rocky.js `minutechange` event was not emitted when the hour or day changed.
- Added [`quiet_time_is_active`](https://developer.repebble.com/docs/c/User_Interface/Preferences.md#quiet_time_is_active "quiet\_time\_is\_active") to permit C apps to check if Quiet Time is active on a watch.
- Added the alias `app_package.json` to the webpack.config.js file, to allow Pebble Packages to `require('app_package.json')`, which will require an app's package.json or appinfo.json file during JS bundling.
- Added support for specifying custom PebbleKit JS and Rocky.js entry points from within a Rocky.js project's package.json file.

### Changes to PebbleKit Android (v4.0.1)

- Added new APIs for sending custom HR data and a custom label/value from a mobile companion app, using the Sports API.
- Added a helper object that will automatically manage state and message construction for updates to the Sports app on a Pebble watch.
- Updated the Constant `ICON_MAX_DIMENSIONS` to be 25px, to be consistent with watches running 4.0 firmware. If your provided icon exceeds 25px x 25px, you will encounter a runtime error when calling `customizeWatchApp`.

### Changes to PebbleKit iOS (v4.0.0)

- Added support for Diorite and Emery watches.
- Added new APIs for sending custom HR data and a custom label/value from a mobile app.
- Added a helper object that will automatically manage state and message construction for updates to the Sports app on a Pebble watch.
- Removed Bluetooth Classic support. Mobile apps compiled with this version of PebbleKit will only communicate with watches running FW 3.8 and later, which use BLE for communications. Mobile apps using PebbleKit iOS 4.0.0 and later will no longer need to be whitelisted for use with Pebble.


---


---

# Pebble SDK 4.2.2 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.2.2/

_Release Date: November 2 2016_

This is a hotfix for [SDK 4.2](https://developer.repebble.com/sdk/changelogs/4.2.md). No corresponding firmware exists.

### Changes to Firmware

- The glyph size limit for Emery has been increased. It will be increased for Basalt, Chalk, and Diorite in a future update.

### Changes to SDK

- App builds now generate a sourcemap for PebbleKit JS code, which the pebble tool can use to resolve line numbers in debug output.


---


---

# Pebble SDK 4.2.1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.2.1/

_Release Date: October 19 2016_

This is a hotfix for [SDK 4.2](https://developer.repebble.com/sdk/changelogs/4.2.md). No corresponding firmware exists.

### Changes to Firmware

None.

### Changes to SDK

- Removed the use of `eval` in JavaScript bundling that was causing incorrect behavior when running in the emulator and on iOS.

### Known issues

- JavaScript errors do not have a useful filename or line number. You may find it helpful to look up the line in build/pebble-js-app.js to determine what the error is referring to.


---


---

# Pebble SDK 4.2 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.2/

_Release Date: October 18 2016_

### Changes to Firmware

- Emery can now run apps compiled for Basalt (SDK 4.1 or earlier) or Aplite (SDK 3.7 or earlier) in "bezel mode".
- Fixed [`health_service_metric_accessible`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_metric_accessible "health\_service\_metric\_accessible") for heartrate-related metrics. 
  - Note that, as heartrate data is only retained for two hours, HRM accessibility checks going back further than two hours will always return `false`.
- Rocky.js: The reliability of the `postMessage` API has been improved.
- Rocky.js: `postmessageconnected`, `postmessagedisconnected` and `postmessageerror` events have been added.
- Rocky.js: Using regular expressions no longer results in substantial app log spam.
- Rocky.js: The coordinate system was adjusted by 0.5 pixels; (0, 0) now refers to top left of the first pixel, rather than the center of the pixel.
- Rocky.js: The `memorypressure` event has been added. When fired with `{level: 'high'}`, the app must free up sufficient memory or it will be terminated.
- Rocky.js: Content size is exposed via `UserPreferences`.
- Rocky.js: `watchInfo.platform` now works as expected in the emulator.
- Rocky.js: Removed the global `print()` function; use `console.log()`.
- Rocky.js: Fixed a crash when passing invalid values to `clearTimeout` or `clearInterval`.
- Rocky.js: Provided constructors for `CanvasRenderingContext2D`, `RockyCanvasElement` and `Event`.
- Rocky.js: Removed unimplemented methods that previously threw an exception when called, allowing for polyfills of those methods.
- Rocky.js: Added the ability to unsubscribe from events using [`removeEventListener`](https://developer.repebble.com/docs/pebblekit-js/Pebble.md#removeEventListener "removeEventListener") or `off`.
- Bug fixes and improvements.

### Changes to SDK

- Added support for the Emery platform.
- Rocky.js is now considered stable, and can be used to submit apps to the appstore.
- Rocky.js: The default app template has been improved.
- Added [`preferred_content_size()`](https://developer.repebble.com/docs/c/User_Interface/Preferences.md#preferred_content_size "preferred\_content\_size") to retrieve the user's preferred font size.
- All JS bundling is now performed using [webpack](https://webpack.github.io)
  - Only JavaScript files that are actually used are now bundled.


---


---

# Pebble SDK 4.2-beta5 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.2-beta5/

_Release Date: October 14 2016_

This is a developer preview for SDK 4.2. No firmware is provided.

### Changes to Firmware

- Rocky.js: assorted postMessage fixes.

### Changes to SDK

- Fixed apps that use an external bundler and expect `require` to exist at runtime. 
  - This also fixes Clay.


---


---

# Pebble SDK 4.2-beta4 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.2-beta4/

_Release Date: October 12 2016_

This is a developer preview for SDK 4.2. No firmware is provided.

### Changes to Firmware

- Emery can now run apps compiled for Basalt (SDK 4.1 or earlier) or Aplite (SDK 3.7 or earlier) in "bezel mode".
- Fixed [`health_service_metric_accessible`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_metric_accessible "health\_service\_metric\_accessible") for heartrate-related metrics.
- Rocky.js: The reliability of the `postMessage` API has been improved.
- Rocky.js: `postmessageconnected`, `postmessagedisconnected` and `postmessageerror` events have been added.
- Rocky.js: Using regular expressions no longer results in substantial app log spam.
- Rocky.js: The default app template has been improved.
- Rocky.js: The coordinate system was adjusted by 0.5 pixels; (0, 0) now refers to top left of the first pixel, rather than the center of the pixel.
- Rocky.js: The `memorypressure` event has been added. When fired with `{level: 'high'}`, the app must free up sufficient memory or it will be terminated.
- Rocky.js: Content size is exposed via `UserPreferences`.
- Rocky.js: `watchInfo.`platform now works as expected in the emulator.
- Rocky.js: Removed the global `print()` function; use `console.log()`.
- Rocky.js: Fixed a crash when passing invalid values to `clearTimeout` or `clearInterval`.
- Rocky.js: Provided constructors for `CanvasRenderingContext2D`, `RockyCanvasElement` and `Event`.
- Rocky.js: Removed unimplemented methods that previously threw an exception when called, allowing for polyfills of those methods.
- Rocky.js: Added the ability to unsubscribe from events using [`removeEventListener`](https://developer.repebble.com/docs/pebblekit-js/Pebble.md#removeEventListener "removeEventListener") or `off`.
- Bug fixes and improvements.

### Changes to SDK

- Added support for the Emery platform.
- Rocky.js is now considered stable, and can be used to submit apps to the appstore.
- Added [`preferred_content_size()`](https://developer.repebble.com/docs/c/User_Interface/Preferences.md#preferred_content_size "preferred\_content\_size") to retrieve the user's preferred font size.
- All JS bundling is now performed using [webpack](https://webpack.github.io)
  - Only JavaScript files that are actually used are now bundled.

### Known Issues

- Clay does not work after building with SDK 4.2-beta4.
- Apps that use an external bundler and therefore expect `require` to exist at runtime in order to `require('message_keys')` will not work.


---


---

# Pebble SDK 4.1.4 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.1.4/

_Release Date: October 5 2016_

This is a hotfix for [SDK 4.1](https://developer.repebble.com/sdk/changelogs/4.1.md). No corresponding firmware exists.

### Changes to Firmware

None.

### Changes to SDK

- Fixed a build failure when using only tagged icons.
- Fixed a failure to validate the correct icon or published resource when using tagged resources.

(This is the same as 4.1.1, but the fixes were inadvertently reverted in 4.1.2.)

### Known issues

- [`health_service_metric_accessible`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_metric_accessible "health\_service\_metric\_accessible") always returns `false` when checking the accessibility of [`HealthMetricHeartRateBPM`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricHeartRateBPM "HealthMetricHeartRateBPM"). Instead, use `health_service_metric_aggregate_averaged_accessible(HealthMetricHeartRateBPM, time_start, time_end, HealthAggregationAvg, HealthServiceTimeScopeOnce)`


---


---

# Pebble SDK 4.1.2 and 4.1.3 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.1.2/

_Release Date: October 4 2016_

4.1.2 is a hotfix for [firmware 4.1](https://developer.repebble.com/sdk/changelogs/4.1.md). 4.1.3 removes some debug apps that were inadvertently included in 4.1.2.

### Changes to Firmware

- Fixed an issue where the Rocky.js `Date` constructor did not work for dates in October on a leap year. This also fixes an issue where Tic-Toc would fail after one minute.

### Changes to SDK

None.

### Known issues

- [`health_service_metric_accessible`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_metric_accessible "health\_service\_metric\_accessible") always returns `false` when checking the accessibility of [`HealthMetricHeartRateBPM`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricHeartRateBPM "HealthMetricHeartRateBPM"). Instead, use `health_service_metric_aggregate_averaged_accessible(HealthMetricHeartRateBPM, time_start, time_end, HealthAggregationAvg, HealthServiceTimeScopeOnce)`


---


---

# Pebble SDK 4.1.1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.1.1/

_Release Date: September 29 2016_

This is a hotfix for [SDK 4.1](https://developer.repebble.com/sdk/changelogs/4.1.md). No corresponding firmware exists.

### Changes to Firmware

None.

### Changes to SDK

- Fixed a build failure when using only tagged icons.
- Fixed a failure to validate the correct icon or published resource when using tagged resources.

### Known issues

- [`health_service_metric_accessible`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_metric_accessible "health\_service\_metric\_accessible") always returns `false` when checking the accessibility of [`HealthMetricHeartRateBPM`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricHeartRateBPM "HealthMetricHeartRateBPM"). Instead, use `health_service_metric_aggregate_averaged_accessible(HealthMetricHeartRateBPM, time_start, time_end, HealthAggregationAvg, HealthServiceTimeScopeOnce)`


---


---

# Pebble SDK 4.1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.1/

_Release Date: September 27 2016_

### Changes to Firmware

- Added support for Pebble 2 and the Diorite platform.
- New and improved launcher animations for rectangular watches.
- Fully implemented heartrate APIs.
- Fixed a crash when using the compass in the emulator.
- Fixed a _different_ crash when using the compass on a real watch.
- Fixed a crash when using templated AppGlance strings on Pebble 2 watches.
- Fixed Rocky apps crashing on Chalk.
- Improved launcher performance.
- Updated the timezone database.

### Changes to SDK

- Added some missing heartrate-related aplite compatibility macros.
- Added Pebble 2 color codes to [`WatchInfoModel`](https://developer.repebble.com/docs/c/Foundation/WatchInfo.md#WatchInfoModel "WatchInfoModel").
- Timeline past is now accessible in the SDK shell using the up button.
- Oversized menu icons will now fail at build time instead of runtime.
- `publishedMedia` can now reference resources inside Pebble Packages.

### Known issues

- If you use platform tags on your menu icon (e.g. `icon~bw.png` and `icon~color.png`, but no `icon.png`), your build will fail. You can work around this by creating an unused, un-tagged icon. This file will be validated, so it must be a valid icon.
- [`health_service_metric_accessible`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_metric_accessible "health\_service\_metric\_accessible") always returns `false` when checking the accessibility of [`HealthMetricHeartRateBPM`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricHeartRateBPM "HealthMetricHeartRateBPM"). Instead, use `health_service_metric_aggregate_averaged_accessible(HealthMetricHeartRateBPM, time_start, time_end, HealthAggregationAvg, HealthServiceTimeScopeOnce)`


---


---

# Pebble SDK 4.0.1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.0.1/

_Release Date: September 6 2016_

This is a hotfix for [SDK 4.0](https://developer.repebble.com/sdk/changelogs/4.0.md).  
 The #pebblepast will be televized.

### Changes to Firmware

- Timeline Past can now be assigned to a Quick Launch button.
- Fixed an issue causing the Tylt Vü to not function.
- Fixed a number of issues with AppGlance icons.

### Changes to SDK

- Restored the functionality of `pebble gdb` (requires pebble tool 4.4.1)

### Known issues

- Timeline Past is still not available in the emulator; it will be restored in a later update.


---


---

# Pebble SDK 4.0 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.0/

_Release Date: August 30 2016_

### Changes to Firmware

- Added support for [Pebble 2](https://www.kickstarter.com/projects/597507018/pebble-2-time-2-and-core-an-entirely-new-3g-ultra).
- Added [AppGlances](https://developer.repebble.com/guides/user-interfaces/appglance-c.md) and [Timeline Quick View](https://developer.repebble.com/guides/user-interfaces/unobstructed-area.md).
- Removed Timeline Past.

### Changes to SDK

- Added the new "Diorite" platform for the Pebble 2.
- Added support for writing watchfaces in JavaScript running directly on the watch using [Rocky.js](https://developer.repebble.com/blog/2016/08/15/introducing-rockyjs-watchfaces.md).
- Added `PBL_COMPASS`, `PBL_SMARTSTRAP_POWER`, and `PBL_PLATFORM_DIORITE` defines.
- Added [`preferred_result_display_duration`](https://developer.repebble.com/docs/c/User_Interface/Preferences.md#preferred_result_display_duration "preferred\_result\_display\_duration") to get the recommended number of milliseconds a result window should be visible before it should be closed.
- Added [`AppExitReason`](https://developer.repebble.com/docs/c/Foundation/Exit_Reason.md#AppExitReason "AppExitReason") and [`exit_reason_set`](https://developer.repebble.com/docs/c/Foundation/Exit_Reason.md#exit_reason_set "exit\_reason\_set") for an application to be able to notify the system of [the reason it is exiting](https://developer.repebble.com/guides/user-interfaces/app-exit-reason.md).
- Added [`AppGlanceSlice`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md#AppGlanceSlice "AppGlanceSlice"), [`AppGlanceResult`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md#AppGlanceResult "AppGlanceResult"), [`AppGlanceReloadSession`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md#AppGlanceReloadSession "AppGlanceReloadSession"), [`app_glance_add_slice`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md#app_glance_add_slice "app\_glance\_add\_slice"), [`AppGlanceReloadCallback`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md#AppGlanceReloadCallback "AppGlanceReloadCallback") and [`app_glance_reload`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md#app_glance_reload "app\_glance\_reload"). to support [AppGlances](https://developer.repebble.com/guides/user-interfaces/appglance-c.md).
- Added [Unobstructed Area APIs](https://developer.repebble.com/guides/user-interfaces/unobstructed-area.md): [`UnobstructedAreaWillChangeHandler`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md#UnobstructedAreaWillChangeHandler "UnobstructedAreaWillChangeHandler"), [`UnobstructedAreaChangeHandler`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md#UnobstructedAreaChangeHandler "UnobstructedAreaChangeHandler"), [`UnobstructedAreaDidChangeHandler`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md#UnobstructedAreaDidChangeHandler "UnobstructedAreaDidChangeHandler"), [`UnobstructedAreaHandlers`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md#UnobstructedAreaHandlers "UnobstructedAreaHandlers"), [`layer_get_unobstructed_bounds`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_get_unobstructed_bounds "layer\_get\_unobstructed\_bounds"), [`unobstructed_area_service_subscribe`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md#unobstructed_area_service_subscribe "unobstructed\_area\_service\_subscribe") and [`unobstructed_area_service_unsubscribe`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md#unobstructed_area_service_unsubscribe "unobstructed\_area\_service\_unsubscribe") to enable a watchface to adapt to overlays partially obstructing it, such as during a Timeline Quick View.
- The compass service will now return [`CompassStatusUnavailable`](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassStatusUnavailable "CompassStatusUnavailable") on diorite watches, which do not have a compass. Apps built with SDK 2 or SDK 3 will still see [`CompassStatusDataInvalid`](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassStatusDataInvalid "CompassStatusDataInvalid").
- Report memory usage for Pebble Packages at build time.
- Fixed bug causing zero-length JS files to result in build failures.

### Changes to Documentation

- Added [AppGlances Guide](https://developer.repebble.com/guides/user-interfaces/appglance-c.md)
- Added [Unobstructed Area Guide](https://developer.repebble.com/guides/user-interfaces/unobstructed-area.md)
- Added [AppExitReason Guide](https://developer.repebble.com/guides/user-interfaces/app-exit-reason.md)
- Added [One Click Action Guide](https://developer.repebble.com/guides/design-and-interaction/one-click-actions.md)
- Added API documentation for new [`App Glance`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md "App Glance"), [`UnobstructedArea`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md "UnobstructedArea") and [`AppExitReason`](https://developer.repebble.com/docs/c/Foundation/Exit_Reason.md#AppExitReason "AppExitReason") APIs.

### Known Issues

- `pebble gdb` is currently broken.
- AppGlances cannot currently use system icons.
- Custom AppGlance icons may not work if the assigned published media ID does not happen to also be a standard resource ID. This can usually be worked around by assigning published media IDs starting at 1 and counting up.
- For apps not using AppGlances, the system default icon may appear instead of the app-specified menu icon if the resources defined for the app vary between platforms. This can be worked around by defining the menu icon resource before defining any resources that use the `targetPlatforms` attribute.


---


---

# Pebble SDK 4.0-rc20 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.0-rc20/

_Release Date: August 29 2016_

This is a developer release candidate for SDK 4.0. No firmware is provided.

### Changes to Firmware

- Apps now correctly launch when installed in the SDK shell.
- Rocky bugfixes.
- Other bugfixes.

### Changes to SDK

- This SDK will not install in any pebble tool prior to 4.4-rc1.
- Corrected outdated AppGlance-related definitions in the aplite compatibility header.

### Known Issues

- Using system icons for appglances is currently broken. Using custom icons for them, however, works fine.
- `pebble gdb` is currently broken.


---


---

# Pebble SDK 4.0-beta17 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.0-beta17/

_Release Date: August 16 2016_

This is a developer preview release of SDK 4.0. No firmware is provided.

### Changes to Firmware

- Added support for [running developer apps written in JavaScript](https://developer.repebble.com/blog/2016/08/15/introducing-rockyjs-watchfaces.md)

### Changes to SDK

- AppGlance icons must now be provided as references to `publishedMedia` in package.json. Providing plain resource IDs will not work.
- Custom timeline icons can now be created via `publishedMedia`.
- Added support initial for building JavaScript apps. These apps won't support aplite.

### Known Issues

- `publishedMedia` is completely undocumented. Updated documentation will be available soon. In the interim, continue using 4.0-dp3 to develop appglances.


---


---

# Pebble SDK 4.0-dp3 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.0-dp3/

_Release Date: July 6 2016_

This is a developer preview release of SDK 4.0. No firmware is provided.

### Changes to Firmware

- Fixed diorite vibrating on boot until cancelled.
- App icons can now be provided in PDC format.
- Changed the watchfaces icon!

### Changes to SDK

- Renamed AppGlanceSlice.layout's `template_string` to `subtitle_template_string` and `icon_resource_id` to `icon`. You will need to update your apps appropriately for them to compile.
- The compass service will now return [`CompassStatusUnavailable`](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassStatusUnavailable "CompassStatusUnavailable") on diorite watches, which do not have a compass. Apps built with SDK 2 or SDK 3 will still see [`CompassStatusDataInvalid`](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassStatusDataInvalid "CompassStatusDataInvalid").
- Added a `PBL_API_EXISTS` macro, for checking if an API is available in a the current SDK at compile time. This macro was also added to SDK 3.14.
- Fixed a bug that caused messageKeys containing an underscore to be mangled.

### Known Issues

- The `UnobstructedAreaHandler` object must be created before being passed into the `unobstructed_area_service_subscribe` method.


---


---

# Pebble SDK 3.14 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.14/

_Release Date: July 6 2016_

This firmware was released only for the Pebble Time series.

### Changes to Firmware

- Adjusted the Health alerts to be more positive and less condescending.
- "Average" is now "Typical", to match the phone apps.
- Improved the smart alarm algorithm.
- Improved syncing of health data to the phone.
- Fixed a potential crash loop when receiving unexpected ANCS data on iOS.

### Changes to SDK

- Added `PBL_API_EXISTS` macro, to test whether a function exists in a given SDK at compile time. This macro will also be added to the 4.0-dp3 preview.
- Fixed a bug that caused messageKeys containing an underscore to be mangled.


---


---

# Pebble SDK 4.0-dp2 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.0-dp2/

_Release Date: June 22 2016_

This is a developer preview release of SDK 4.0. No firmware is provided.

### Changes to Firmware

- Fixed a bug causing [`APP_GLANCE_SLICE_NO_EXPIRATION`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md#APP_GLANCE_SLICE_NO_EXPIRATION "APP\_GLANCE\_SLICE\_NO\_EXPIRATION") to mean "expire immediately" rather than the intended "expire never".
- Fixed a bug causing empty app glances (i.e. attempts to remove all glances) to be ignored.

### Changes to SDK

- None.

### Known Issues

- The `UnobstructedAreaHandler` object must be created before being passed into the `unobstructed_area_service_subscribe` method.
- The Diorite emulator is still a little shy and will occassionally shake upon starting. If your emulator doesn't stop shaking, try installing an app - that usually brings it out of its shell.


---


---

# Pebble SDK 4.0-dp1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/4.0-dp1/

_Release Date: June 15 2016_

This is the first Developer Preview release of the brand new Pebble SDK 4.0. This changelog collects only changes visible to developers using the emulator. A complete changelog will be provided when 4.0 ships on physical watches.

### Changes to Firmware

- Added support for [Pebble 2](https://www.kickstarter.com/projects/597507018/pebble-2-time-2-and-core-an-entirely-new-3g-ultra).
- Added [AppGlances](https://developer.repebble.com/guides/user-interfaces/appglance-c.md) and Timeline ~~Peek~~ Quick View.

### Changes to SDK

- Added the new "Diorite" platform for the Pebble 2.
- Added `PBL_COMPASS`, `PBL_SMARTSTRAP_POWER`, and `PBL_PLATFORM_DIORITE` defines.
- Added [`preferred_result_display_duration`](https://developer.repebble.com/docs/c/User_Interface/Preferences.md#preferred_result_display_duration "preferred\_result\_display\_duration") to get the recommended number of milliseconds a result window should be visible before it should closed.
- Added [`AppExitReason`](https://developer.repebble.com/docs/c/Foundation/Exit_Reason.md#AppExitReason "AppExitReason") and [`exit_reason_set`](https://developer.repebble.com/docs/c/Foundation/Exit_Reason.md#exit_reason_set "exit\_reason\_set") for an application to be able to notify the system of [the reason it is exiting](https://developer.repebble.com/guides/user-interfaces/app-exit-reason.md).
- Added [`AppGlanceSlice`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md#AppGlanceSlice "AppGlanceSlice"), [`AppGlanceResult`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md#AppGlanceResult "AppGlanceResult"), [`AppGlanceReloadSession`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md#AppGlanceReloadSession "AppGlanceReloadSession"), [`app_glance_add_slice`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md#app_glance_add_slice "app\_glance\_add\_slice"), [`AppGlanceReloadCallback`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md#AppGlanceReloadCallback "AppGlanceReloadCallback") and [`app_glance_reload`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md#app_glance_reload "app\_glance\_reload"). to support [AppGlances](https://developer.repebble.com/guides/user-interfaces/appglance-c.md).
- Added [Unobstructed Area APIs](https://developer.repebble.com/guides/user-interfaces/unobstructed-area.md): [`UnobstructedAreaWillChangeHandler`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md#UnobstructedAreaWillChangeHandler "UnobstructedAreaWillChangeHandler"), [`UnobstructedAreaChangeHandler`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md#UnobstructedAreaChangeHandler "UnobstructedAreaChangeHandler"), [`UnobstructedAreaDidChangeHandler`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md#UnobstructedAreaDidChangeHandler "UnobstructedAreaDidChangeHandler"), [`UnobstructedAreaHandlers`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md#UnobstructedAreaHandlers "UnobstructedAreaHandlers"), [`layer_get_unobstructed_bounds`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_get_unobstructed_bounds "layer\_get\_unobstructed\_bounds"), [`unobstructed_area_service_subscribe`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md#unobstructed_area_service_subscribe "unobstructed\_area\_service\_subscribe") and [`unobstructed_area_service_unsubscribe`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md#unobstructed_area_service_unsubscribe "unobstructed\_area\_service\_unsubscribe") to enable a watchface to adapt to overlays partially obstructing it, such as during a Timeline ~~Peek~~ Quick View.
- Added [`HealthMetricAlert`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricAlert "HealthMetricAlert"), [`HealthAggregation`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthAggregation "HealthAggregation"), [`health_service_peek_current_value`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_peek_current_value "health\_service\_peek\_current\_value"), [`health_service_peek_current_value`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_peek_current_value "health\_service\_peek\_current\_value"), [`health_service_aggregate_averaged`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_aggregate_averaged "health\_service\_aggregate\_averaged"), [`health_service_aggregate_averaged`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_aggregate_averaged "health\_service\_aggregate\_averaged"), [`health_service_metric_aggregate_averaged_accessible`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_metric_aggregate_averaged_accessible "health\_service\_metric\_aggregate\_averaged\_accessible"), [`health_service_register_metric_alert`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_register_metric_alert "health\_service\_register\_metric\_alert"), [`health_service_register_metric_alert`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_register_metric_alert "health\_service\_register\_metric\_alert") and [`health_service_cancel_metric_alert`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_cancel_metric_alert "health\_service\_cancel\_metric\_alert") in preparation for heart rate support. Note that these are not yet implemented.
- Report memory usage for Pebble Packages at build time.

### Changes to Documentation

- Added [AppGlances Guide](https://developer.repebble.com/guides/user-interfaces/appglance-c.md)
- Added [Unobstructed Area Guide](https://developer.repebble.com/guides/user-interfaces/unobstructed-area.md)
- Added [AppExitReason Guide](https://developer.repebble.com/guides/user-interfaces/app-exit-reason.md)
- Added [One Click Action Guide](https://developer.repebble.com/guides/design-and-interaction/one-click-actions.md)
- Added API documentation for new [`HealthService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md "HealthService"), [`App Glance`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md "App Glance"), [`UnobstructedArea`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md "UnobstructedArea") and [`AppExitReason`](https://developer.repebble.com/docs/c/Foundation/Exit_Reason.md#AppExitReason "AppExitReason") APIs.

### Known Issues

- Creating an [`AppGlanceSlice`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md#AppGlanceSlice "AppGlanceSlice") with a .expiration\_time of `APP_GLANCE_SLICE_NO_EXPIRATION_TIME` results in an AppGlanceSlice that is never displayed.
- The [`UnobstructedAreaHandlers`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md#UnobstructedAreaHandlers "UnobstructedAreaHandlers") object must be created before being passed into the [`unobstructed_area_service_subscribe`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md#unobstructed_area_service_subscribe "unobstructed\_area\_service\_subscribe") method.
- The Diorite emulator is still a little shy and will occassionally shake upon starting. If your emulator doesn't stop shaking, try installing an app - that usually brings it out of its shell.


---


---

# Pebble SDK 3.13 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.13.1/

_Release Date: June 10 2016_

This is a hotfix for [SDK 3.13](https://developer.repebble.com/sdk/changelogs/3.13.md). This is an SDK-only release; no corresponding firmware exists.

### Changes to SDK

- Use the value of package.json's `pebble.displayName` for the app's name everywhere, instead of sometimes using `name`, which is subject to npm naming restrictions.
- When using a block AppMessage key (e.g. `Elements[6]`), the name of the base key is no longer usable directly and must be accessed numerically. This change was made to ensure that it _could_ be accessed numerically, which is the standard use-case for these array-like keys.
- Library capabilities (e.g. `location`) are now correctly merged with app capabilities.


---


---

# Pebble SDK 3.13 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.13/

_Release Date: June 7 2016_

This firmware was released only for the Pebble Time series.

### Changes to Firmware

- Added the Weather app (requires mobile app 3.13).
- Reduced confusion between walking and sleeping in Pebble Health.
- Added U+1F525 FIRE (🔥) to the supported emoji.
- `layer_set_value()` functions now always mark the layer as dirty.
- Removed complaints about sleeping less than usual if you none-the-less slept plenty.
- Improved Pebble Health summary notifications
- [`gcolor_equal()`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gcolor_equal "gcolor\_equal") now considers all transparent functions to be equivalent. This change only affects apps built with SDK 3.13 or later.

### Changes to SDK

- [We launched Pebble Packages](https://developer.repebble.com/blog/2016/06/07/pebble-packages.md), our new, npm-based package solution! 
  - Check out our [Pebble Package guides](https://developer.repebble.com/guides/pebble-packages.md)!
  - **appinfo.json** is deprecated; long live **package.json**! Use `pebble convert-project` to update your app.
  - We now include Pebble Packages that you have installed in your `node_modules` folder for use in the C or PebbleKit JS code of your app.
  - We also include standard node modules for use in PebbleKit JS (but compatibility varies).
  - We can now create packages as a new project type. Try `pebble new-package`!
  - Packages can also use [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage") and resources without identifier conflicts.
- `require` in PebbleKit JS now requires explicitly using relative paths when loading files in your app (i.e. prefixing filenames with `./`).
- [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage") keys are now included in your C code with a `MESSAGE_KEY_` prefix. They are also included in your PebbleKit JS code as the return value of `require("message_keys")`.
- [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage") keys can be auto-assigned, so numbers don't have to be picked explicitly for communication between C and PebbleKit JS. This is designed to enable libraries to function without conflicts.


---


---

# Pebble SDK 3.12 and 3.12.1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.12/

_Release Date: May 10 2016_

### Changes to Firmware

- Added Smart Alarms, which are smarter than regular alarms because they try to avoid waking you from a deep sleep.
- Added support for the Send Text app on iOS with Time-series watches and supported carriers.
- iOS users with Time-series watches and supported carriers can now respond to phone calls with text messages.
- Added Pebble Health notifications for runs and long walks, and daily activity and sleep.
- Added notification icons for Amazon, LinkedIn, Slack, Google Maps, Google Photos and the iOS Photos app (only on Time-series watches).
- Restored the ability to control general vibration strength (lost in 3.11 on Time-series watches).
- Removed weekly activity and sleep charts from the health app (they're in the phone app now).
- The default watchface, TicToc, is now written in and running as JavaScript on Pebble Time and Pebble Time Steel.
- [`health_service_get_minute_history`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_get_minute_history "health\_service\_get\_minute\_history") now correctly rounds the start time down to the nearest minute.
- Fixed an issue where snooze on reminders sometimes never reminded you again.
- Fixed popups still showing after entering low-power mode.
- Fixed a crash when a notification is dismissed on the phone while performing a voice reply to that notification.
- Fixed the watch briefly freezing after backing out of a progress window.
- Fixed some incorrect timezone data.
- Improved rendering of the sleep ring in the Health app after more than twelve hours of sleep.
- Improved rendering of adjacent deep sleep sessions in the Health app.

### Changes to SDK

- Each line of build output now indicates which platform it applies to.

### Changes to Documentation

- Improved description of [`MenuLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md "MenuLayer")-related constants.


---


---

# Pebble SDK 3.11.1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.11.1/

_Release Date: April 4 2016_

This is a hotfix for [SDK 3.11](https://developer.repebble.com/sdk/changelogs/3.11.md)

### Changes to Firmware

- Removed a non-functional app called `JavascriptTest` from the launcher menu.

### Changes to SDK

None.


---


---

# Pebble SDK 3.11 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.11/

_Release Date: April 4 2016_

### Changes to Firmware

- Added a vibrations settings menu with new custom vibration patterns.
- Added sleep classification for naps and a pin to the timeline when a nap is completed.
- Changed the cutoff time for completed sleep sessions to be 9pm so sleep sessions ending after 9pm are recorded on the following day.
- Sleep summary screens are now hidden if no sleep data is collected overnight, and sleep graphs are hidden if no sleep data has been collected for the last week.
- Added a pin to the timeline when a long walk or run is completed, displaying distance, calorie burn and duration.
- Improved step-counting algorithm for Pebble Health.
- Fixed display of jumboji for larger font sizes.
- Fixed bug causing app resources not to be removed when uninstalling an application.
- Fixed watch reset on disconnecting smartstrap during communication.
- Fixed replying to SMS on iOS when a notification contains an attachment.
- Improved low battery screen and icons.
- Improved rendering of upper-case accented characters.
- Fixed watch crash caused by invalid ANCS messages that occur when two notification-receiving devices are connected.
- Fixed bug causing the "Dismiss" action to delete voicemails when a "Dismiss" option is not available for the notification in iOS.
- Fixed never-ending phone calls on iOS8 when a second phone call is received before the first call is ended.
- Fixed a watch crash when using the "Send Text" app caused by an animation not being cleaned up.

### Changes to SDK

- Added new [`gdraw_command_frame_get_command_list`](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#gdraw_command_frame_get_command_list "gdraw\_command\_frame\_get\_command\_list") API.
- Fixed project build failures when the project path contained unicode.

### Changes to Documentation

- Added documentation of method arguments for `smartstrap_set_timeout`, `smartstrap_service_is_available`, `smartstrap_attribute_get_service_id`, `smartstrap_attribute_get_attribute_id`, and `smartstrap_attribute_end_write`.
- Improved description of [`CompassHeadingData`](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassHeadingData "CompassHeadingData") and how to convert to a heading using [`CompassHeadingData`](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassHeadingData "CompassHeadingData").


---


---

# Pebble SDK 3.10.1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.10.1/

_Release Date: March 10 2016_

This is a hotfix for [SDK 3.10](https://developer.repebble.com/sdk/changelogs/3.10.md).

### Changes to Firmware

- Restored the following emoji that were inadvertently removed: 
  - U+2192 RIGHTWARDS ARROW: →
  - U+25BA BLACK RIGHT-POINTING POINTER: ►
  - U+2605 BLACK STAR: ★
  - U+1F3A4 MICROPHONE: 🎤
  - U+1F3A5 MOVIE CAMERA: 🎥
  - U+1F435 MONKEY FACE: 🐵
  - U+1F4AA FLEXED BICEPS: 💪
  - U+1F4F7 CAMERA: 📷
  - U+1F648 SEE-NO-EVIL MONKEY: 🙈
  - U+1F3B5 MUSICAL NOTE: 🎵
  - U+1F381 WRAPPED PRESENT: 🎁
  - Note that these emoji are only available on Time-series Pebbles due to hardware constraints.
- Made another attempt at fixing the charging modals. Third time's the charm!

### Changes to SDK

None.


---


---

# Pebble SDK 3.10 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.10/

_Release Date: March 7 2016_

### Changes to Firmware

- Added energy (Calorie) usage to the Health app.
- Changed "till" to "'til" in the low battery modals.
- [`rand`](https://developer.repebble.com/docs/c/Standard_C/Math.md#rand "rand") is now seeded from the hardware RNG on app start, as it was in firmware 3.4 and earlier.
- Notifications containing only an emoji will now fill the screen with that emoji, if that emoji supports this.
- Added support for filtering notifications by app on iOS (requires iOS app 3.10).
- Fixed a window stack crash affecting some 2.x apps running on 3.9 watches.
- Fixed an error on Pebble Classic and Pebble Steel where reminders did not include their description.
- An issue causing the sleep graph to sometimes be blank on the deep sleep display of the Health app was resolved.
- Improved Health accuracy.
- Improved firmware stability.

### Changes to SDK

- Added support for debugging apps with gdb, in conjunction with pebble tool 4.2.
- Added [`health_service_get_measurement_system_for_display`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_get_measurement_system_for_display "health\_service\_get\_measurement\_system\_for\_display") to retrieve the user's unit preference.
- Added [`health_service_sum_averaged`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_sum_averaged "health\_service\_sum\_averaged") and [`health_service_metric_averaged_accessible`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_metric_averaged_accessible "health\_service\_metric\_averaged\_accessible") to access average health data. These can be used to determine the goal line used by the Pebble Health app.
- Added [`HealthMetricRestingKCalories`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricRestingKCalories "HealthMetricRestingKCalories") and [`HealthMetricActiveKCalories`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricActiveKCalories "HealthMetricActiveKCalories") to retrieve Calorie burn information from Pebble Health.
- `CFLAGS` and `LINKFLAGS` env variables are now correctly honored by the app build process.
- JSON files under the `src/js/` directory are available to `require` in newly-created projects.
- [`persist_write_bool`](https://developer.repebble.com/docs/c/Foundation/Storage.md#persist_write_bool "persist\_write\_bool") and [`persist_write_int`](https://developer.repebble.com/docs/c/Foundation/Storage.md#persist_write_int "persist\_write\_int") are now correctly documented to return the number of bytes written on success.


---


---

# Pebble SDK 3.10-beta6 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.10-beta6/

_Release Date: March 4 2016_

This is a pre-release SDK, containing a preview of the new Pebble Health API.

The following release notes list only changes since [3.10-beta2](https://developer.repebble.com/sdk/changelogs/3.10-beta2.md).

### Changes to Firmware

- Improved Health accuracy.
- Improved firmware stability.

### Changes to SDK

- Added information necessary to debug workers as well as apps.
- Added information about SDK calls to gdb.


---


---

# Pebble SDK 3.10-beta2 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.10-beta2/

_Release Date: February 19 2016_

This is a pre-release SDK, containing a preview of the new Pebble Health API.

The following release notes list only changes since [3.10-beta1](https://developer.repebble.com/sdk/changelogs/3.10-beta1.md).

### Changes to Firmware

- [`health_service_get_measurement_system_for_display`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_get_measurement_system_for_display "health\_service\_get\_measurement\_system\_for\_display") no longer crashes when called on real watches.
- [`rand`](https://developer.repebble.com/docs/c/Standard_C/Math.md#rand "rand") is now seeded from the hardware RNG on app start, as it was in firmware 3.4 and earlier.
- An issue causing the sleep graph to sometimes be blank on the deep sleep display of the Health app was resolved.

### Changes to SDK

- `CFLAGS` and `LINKFLAGS` env variables are now correctly honored by the app build process.
- JSON files under the `src/js/` directory are available to `require` in newly-created projects.
- [`persist_write_bool`](https://developer.repebble.com/docs/c/Foundation/Storage.md#persist_write_bool "persist\_write\_bool") and [`persist_write_int`](https://developer.repebble.com/docs/c/Foundation/Storage.md#persist_write_int "persist\_write\_int") are now correctly documented to return the number of bytes written on success.


---


---

# Pebble SDK 3.10-beta1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.10-beta1/

_Release Date: February 15 2016_

This is a pre-release SDK, containing a preview of the new Pebble Health API.

### Changes to Firmware

- Added energy (Calorie) usage to the Health app.
- Changed "till" to "'til" in the low battery modals.
- Improved firmware stability.

### Changes to SDK

- Added [`health_service_get_measurement_system_for_display`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_get_measurement_system_for_display "health\_service\_get\_measurement\_system\_for\_display") to retrieve the user's unit preference.
- Added [`health_service_sum_averaged`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_sum_averaged "health\_service\_sum\_averaged") and [`health_service_metric_averaged_accessible`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_metric_averaged_accessible "health\_service\_metric\_averaged\_accessible") to access average health data. These can be used to determine the goal line used by the Pebble Health app.
- Added [`HealthMetricRestingKCalories`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricRestingKCalories "HealthMetricRestingKCalories") and [`HealthMetricActiveKCalories`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricActiveKCalories "HealthMetricActiveKCalories") to retrieve Calorie burn information from Pebble Health.


---


---

# Pebble SDK 3.9.2 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.9.2/

_Release Date: February 9 2016_

### Changes to Firmware

- Resolved the backlight not activating on Kickstarter-era Pebbles on which the backlight intensity had never been set.
- Fixed a potential crash after updating the firmware with a low battery.

### Changes to SDK

- Fixed an error when attempting to `require()` JSON files.


---


---

# Pebble SDK 3.9.1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.9.1/

_Release Date: February 4 2016_

### Changes to Firmware

- Fixed a number of DST-related timezone errors introduced in 3.9.

### Changes to SDK

None; no SDK was shipped.


---


---

# Pebble SDK 3.9 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.9/

_Release Date: February 3 2016_

### Changes to Firmware

- Resolved confusion caused by manipulating the window stack while it is animating.
- Fixed a crash when enabling text pagination on aplite.
- Improved the reliability of smartstrap communication when the system is busy.
- Fixed calendar pins sometimes omitting the location on aplite.
- Reduced the memory overhead for PNG decompression to 1152 bytes (plus space for both the compressed and decompressed versions of the image).
- Fixed an issue causing "call back" on missed call pins on iOS to not actually call back.
- Fixed an issue causing sleep graphs to not be drawn at all on the deep sleep screen in the Health app unless there was deep sleep to display.
- Multiple timezone fixes, including Uruguay and Cancun.
- Made system watchface transitions snappier on Pebble Time.
- Redesigned the watch-only mode watchface.
- Changed the low-battery percentage warnings to time estimates.
- Added U+1F3B5 MUSICAL NOTE 🎵 and U+1F381 WRAPPED PRESENT 🎁 to the notification font.
- Added an indicator of picture notifications on iOS.
- Redesigned Tic-Toc on the Rose Gold Pebble Time Round.
- Moved the hands on Tic-Toc on Pebble Time Round one pixel to the left.
- Assorted health tracking improvements.
- Assorted stability improvements.
- Assorted localization improvements.

### Changes to SDK

- Added the new [Health API](https://developer.repebble.com/guides/events-and-services/health.md)! 
  - This enables you to read information from Pebble Health and include it in your app or watchface.
- Added support for multiple JavaScript files! Check out [the blog post](https://developer.repebble.com/blog/2016/01/29/Multiple-JavaScript-Files.md) for more details.
- Fixed an issue introduced in 3.8.2 causing some _successful_ font builds to hang the build process indefinitely.
- Added [`PBL_IF_MICROPHONE_ELSE`](https://developer.repebble.com/docs/c/Foundation/Dictation.md#PBL_IF_MICROPHONE_ELSE "PBL\_IF\_MICROPHONE\_ELSE"), `PBL_IF_SMARTSTRAP_ELSE`, and [`PBL_IF_HEALTH_ELSE`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#PBL_IF_HEALTH_ELSE "PBL\_IF\_HEALTH\_ELSE") macros, for consistency with [`PBL_IF_COLOR_ELSE`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#PBL_IF_COLOR_ELSE "PBL\_IF\_COLOR\_ELSE") and friends. This also includes new `PBL_MICROPHONE`, `PBL_SMARTSTRAP`, and `PBL_HEALTH` defines.


---


---

# Pebble SDK 3.9-beta8 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.9-beta8/

_Release Date: February 1 2016_

This is a pre-release SDK, containing a preview of the new Pebble Health API.

**Important note** : We have changed the values of [`HealthServiceAccessibilityMask`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask "HealthServiceAccessibilityMask"). This is not a binary compatible change, so you _must_ recompile watchfaces that use [`health_service_metric_accessible`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_metric_accessible "health\_service\_metric\_accessible") or [`health_service_any_activity_accessible`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_any_activity_accessible "health\_service\_any\_activity\_accessible"). Additionally, [`HealthServiceAccessibilityMaskAvailable`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMaskAvailable "HealthServiceAccessibilityMaskAvailable") is no longer zero, so code that tried to compare with zero will need to be updated.

The following release notes list only changes since [3.9-beta7](https://developer.repebble.com/sdk/changelogs/3.9-beta7.md).

### Changes to Firmware

- Fixed [`health_service_get_minute_history`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_get_minute_history "health\_service\_get\_minute\_history") sometimes returning empty minutes.
- Fixed a bug causing the backlight to get stuck on at full intensity.
- Reduced watchface transition animation choppiness.
- Improved firmware stability.

### Changes to SDK

- Changed the values of ``HealthServiceAccessibilityMask` so that [`HealthServiceAccessibilityMaskAvailable`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMaskAvailable "HealthServiceAccessibilityMaskAvailable") is nonzero. This is an ABI incompatible change, and watchfaces must be recompiled with beta8 to run correctly on beta8 or later firmware.
- Added support for `require`ing a JSON file from PebbleKit JS, if the wscript is adjusted appropriately.


---


---

# Pebble SDK 3.9-beta7 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.9-beta7/

_Release Date: January 29 2016_

This is a pre-release SDK, containing a preview of the new Pebble Health API.

The following release notes list only changes since [3.9-beta5](https://developer.repebble.com/sdk/changelogs/3.9-beta5.md)

### Changes to Firmware

- Fixed a crash when calling [`health_service_any_activity_accessible`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_any_activity_accessible "health\_service\_any\_activity\_accessible").
- Ensured that [`HealthEventSignificantUpdate`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthEventSignificantUpdate "HealthEventSignificantUpdate") is called immediately when subscribing to the health service, as documented.
- Fixed a failure to correctly read the ambient light sensor.
- Further watchface transition tweaks.
- Improved firmware stability.
- Improved bluetooth reliability.

### Changes to SDK

- `HealthLightLevel` was renamed to [`AmbientLightLevel`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#AmbientLightLevel "AmbientLightLevel")
- Added `PBL_HEALTH` and `PBL_IF_HEALTH_ELSE` macros.
- Added support for multiple JavaScript files! Check out [the blog post](https://developer.repebble.com/blog/2016/01/29/Multiple-JavaScript-Files.md) for more details.


---


---

# Pebble SDK 3.9-beta5 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.9-beta5/

_Release Date: January 19 2016_

This is a pre-release SDK, containing a preview of the new Pebble Health API.

### Known Issues

- `HealthLightLevel` will be renamed to [`AmbientLightLevel`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#AmbientLightLevel "AmbientLightLevel") before SDK 3.9 ships.
- Bluetooth may be more unreliable in this beta release.

### Changes to Firmware

- Resolved confusion caused by manipulating the window stack while it is animating.
- Fixed a crash when enabling text pagination on aplite.
- Improved the reliability of smartstrap communication when the system is busy.
- Fixed calendar pins sometimes omitting the location on aplite.
- Reduced the memory overhead for PNG decompression to 1152 bytes (plus space for both the compressed and decompressed versions of the image).
- Fixed an issue causing "call back" on missed call pins on iOS to not actually call back.
- Fixed an issue causing sleep graphs to not be drawn at all on the deep sleep screen in the Health app unless there was deep sleep to display.
- Multiple timezone fixes, including Uruguay and Cancun.
- Made system watchface transitions snappier on Pebble Time.
- Redesigned the watch-only mode watchface.
- Changed the low-battery percentage warnings to time estimates.
- Added U+1F3B5 MUSICAL NOTE 🎵 and U+1F381 WRAPPED PRESENT 🎁 to the notification font.
- Added an indicator of picture notifications on iOS.
- Redesigned Tic-Toc on the Rose Gold Pebble Time Round.
- Moved the hands on Tic-Toc on Pebble Time Round one pixel to the left.
- Assorted health tracking improvements.
- Assorted stability improvements.
- Assorted localization improvements.

### Changes to SDK

- Added the new [Health API](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md "HealthService")! 
  - This enables you to read information from Pebble Health and include it in your app or watchface.
  - We are interested in feedback on this API! Let us know what you think on the [developer forum](https://forum.repebble.com/c/developers-ask-questions-and-get-help/7)!
- Fixed an issue introduced in 3.8.2 causing some _successful_ font builds to hang the build process indefinitely.
- Added [`PBL_IF_MICROPHONE_ELSE`](https://developer.repebble.com/docs/c/Foundation/Dictation.md#PBL_IF_MICROPHONE_ELSE "PBL\_IF\_MICROPHONE\_ELSE") and `PBL_IF_SMARTSTRAP_ELSE` macros, for consistency with [`PBL_IF_COLOR_ELSE`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#PBL_IF_COLOR_ELSE "PBL\_IF\_COLOR\_ELSE") and friends.


---


---

# Pebble SDK 3.8.2 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.8.2/

_Release Date: December 21 2015_

This release also includes the changes from [3.8.1](https://developer.repebble.com/sdk/changelogs/3.8.1.md), which was not shipped on physical watches.

### Changes to Firmware

- Fixed a crash when trying to unload a cached app.
- Fixed a crash showing health pins when using a non-English language pack.

### Changes to SDK

- Fixed an issue causing font processing failures to lead to the build system hanging until forcibly terminated.


---


---

# Pebble SDK 3.8.1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.8.1/

_Release Date: December 16 2015_

This release is currently SDK-only. In particular, the timeline text color fix will not be available on watches until we ship a new firmware build ~~later this~~ next week.

### Changes to Firmware

- Fixed a timeline crash that only occurred on Aplite when run in an SDK emulator in a release build.
- Fixed timeline `foregroundColor` being used inappropriately in the timeline list view, sometimes leading to white-on-white text.

### Changes to SDK

- None


---


---

# Pebble SDK 3.8 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.8/

_Release Date: December 15 2015_

### Changes to Firmware

- Added support for Pebble Classic and Pebble Steel watches! 
  - You can read more [on our blog](https://developer.repebble.com/blog/2015/12/02/Bringing-the-Family-Back-Together.md)
  - This is a major change! Please test your aplite apps thoroughly after rebuilding with SDK 3.8.
- Added Pebble Health! 
  - No API is yet available to access health information, but one will be added in an upcoming release.
- Improved the rendering of [`NumberWindow`](https://developer.repebble.com/docs/c/User_Interface/Window/NumberWindow.md "NumberWindow").
- Fixed a race when exiting an [`ActionMenuLevel`](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#ActionMenuLevel "ActionMenuLevel").
- Timeline pins no longer require icons, and will pick a sane default.
- Resolved an issue causing alarms to not vibrate in standby mode
- Added `shortSubtitle` property to all timeline layouts. 
  - This string, if provided, will be used as the subtitle in the timeline list view.
- Added a `displayTime` enum to the timeline weather layout. 
  - If `none`, it will not display a time. If `pin`, it will display the time of the pin in the title. The default is `pin`.
- Timeline pins were no longer last updated in 1970.
- Resolved a memory leak in [`DictationSession`](https://developer.repebble.com/docs/c/Foundation/Dictation.md#DictationSession "DictationSession").
- Restored the double vibration when _disabling_ Quiet Time (enabling is still a single vibration).
- Restored the missing "Call back" button to iOS missed call pins.
- Assorted minor design changes.

### Changes to SDK

- Deprecated `png`, `pbi` and `pbi8` in favor of a new `bitmap` resource type. [Read more on our blog!](https://developer.repebble.com/blog/2015/12/02/Bitmap-Resources.md).
- Added `PBL_MICROPHONE` and `PBL_SMARTSTRAP` macros, which will be defined when a microphone or a smartstrap connector is available, respectively. Note that the runtime availability of the services should still be tested, as the presence of hardware is not sufficient.
- Font resources are now somewhat smaller than they used to be.

### Changes to Pebble Tool

SDK 3.8 is the first version exclusively available via the [new pebble tool](https://developer.repebble.com/blog/2015/12/01/A-New-Pebble-Tool.md).

No future SDK packages will contain the tool, or any changes to the tool.

### Changes to Emulator/Phonesim

As with the pebble tool, the emulator and phone simulator are no longer coupled to the SDK.


---


---

# Pebble SDK 3.8-beta12 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.8-beta12/

_Release Date: December 14 2015_

This is a pre-release version of the Pebble SDK. Only changes since beta10 are included.

### Changes to Firmware

- [`graphics_fill_radial`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_fill_radial "graphics\_fill\_radial") will now produce dithered 50% gray on Aplite where appropriate.
- Fixed an issue causing reduced stack availability after using dictation.
- Slightly reduced stack usage in general.
- Added support for 3.8 to 2.9 downgrades (but no data is retained when doing this).
- Restored the missing "Call back" button to iOS missed call pins.
- Improved stability.

### Changes to SDK

- Fixed an issue causing SDK 3.8 apps to install on firmware 3.6 and 3.7, but then potentially crash at runtime. They now display a compatibility error when launched.


---


---

# Pebble SDK 3.8-beta10 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.8-beta10/

_Release Date: December 9 2015_

This is a pre-release version of the Pebble SDK. Only changes since beta8 are included.

### Changes to Firmware

- Resolved an issue causing alarms to not vibrate in standby mode
- Added `shortSubtitle` property to all timeline layouts. 
  - This string, if provided, will be used as the subtitle in the timeline list view.
- Added a `displayTime` enum to the timeline weather layout. 
  - If `none`, it will not display a time. If `pin`, it will display the time of the pin in the title. The default is `pin`.
- Timeline pins were no longer last updated in 1970.
- Resolved some minor layout issues.

### Changes to SDK

- Added `PBL_MICROPHONE` and `PBL_SMARTSTRAP` macros, which will be defined when a microphone or a smartstrap connector is available, respectively. Note that the runtime availability of the services should still be tested, as the presence of hardware is not sufficient.
- Removed spuriously exported `_EMOJI` fonts. Emoji symbols will display in system fonts as before.
- Fixed an issue causing the generation of indexed PBIs containing non-black transparent pixels to fail.


---


---

# Pebble SDK 3.8-beta8 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.8-beta8/

_Release Date: December 2 2015_

This is a pre-release version of the Pebble SDK.

### Changes to Firmware

- Added support for Pebble Classic and Pebble Steel watches! 
  - You can read more [on our blog](https://developer.repebble.com/blog/2015/12/02/Bringing-the-Family-Back-Together.md)
  - This is a major change! Please test your aplite apps thoroughly after rebuilding with SDK 3.8.
- Improved the rendering of [`NumberWindow`](https://developer.repebble.com/docs/c/User_Interface/Window/NumberWindow.md "NumberWindow").
- Fixed a race when exiting an [`ActionMenuLevel`](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md#ActionMenuLevel "ActionMenuLevel").
- Timeline pins no longer require icons, and will pick a sane default.
- Restored the double vibration when _disabling_ Quiet Time (enabling is still a single vibration).
- Resolved a memory leak in [`DictationSession`](https://developer.repebble.com/docs/c/Foundation/Dictation.md#DictationSession "DictationSession").
- Assorted minor design changes.

### Changes to SDK

- Deprecated `png`, `pbi` and `pbi8` in favor of a new `bitmap` resource type. [Read more on our blog!](https://developer.repebble.com/blog/2015/12/02/Bitmap-Resources.md).
- Font resources are now somewhat smaller than they used to be.

### Changes to Pebble Tool

SDK 3.8 is the first version exclusively available via the [new pebble tool](https://developer.repebble.com/blog/2015/12/01/A-New-Pebble-Tool.md).

No future SDK packages will contain the tool, or any changes to the tool.

### Changes to Emulator/Phonesim

As with the pebble tool, the emulator and phone simulator are no longer coupled to the SDK.


---


---

# Pebble SDK 3.7 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.7/

_Release Date: November 23 2015_

Firmware 3.7 will not appear to be available unless you have the latest version of the iOS or Android app.

### Changes to Firmware

- Added support for SMS notification replies on iOS, if you use AT&T.
- Added the date to the icon in calendar timeline pins.
- Restored the reminder icon to reminder notifications on Pebble Time Round.
- Fixed text clipping in the incoming call window in some cases.
- Improved rendering of clipped, antialiased GPaths.

### Changes to SDK

- Resolved an issue present since SDK 3.3 causing JavaScript changes to be ignored by incremental builds.

### Changes to Pebble Tool

- None.

### Changes to Emulator/Phonesim

- Added an option to block access to local IP addresses to the phonesim. This blocking is only active on CloudPebble.


---


---

# Pebble SDK 3.6.2 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.6.2/

_Release Date: November 4 2015_

This SDK corresponds with firmware 3.6.2, which only shipped on Pebble Time Round.

### Changes to Firmware

- Action bars are now less curved on Chalk.
- Added Chalk support to the sports API.
- Improved text rendering in unfocused menu layer cells on Chalk.
- Some missing animations were added on Chalk.
- Resolved an issue with alarms when DST starts or ends.

### Changes to SDK

- The recommended menu layer heights on Chalk have changed. [`MENU_CELL_ROUND_FOCUSED_SHORT_CELL_HEIGHT`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MENU_CELL_ROUND_FOCUSED_SHORT_CELL_HEIGHT "MENU\_CELL\_ROUND\_FOCUSED\_SHORT\_CELL\_HEIGHT"), [`MENU_CELL_ROUND_FOCUSED_TALL_CELL_HEIGHT`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MENU_CELL_ROUND_FOCUSED_TALL_CELL_HEIGHT "MENU\_CELL\_ROUND\_FOCUSED\_TALL\_CELL\_HEIGHT"), [`MENU_CELL_ROUND_UNFOCUSED_SHORT_CELL_HEIGHT`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MENU_CELL_ROUND_UNFOCUSED_SHORT_CELL_HEIGHT "MENU\_CELL\_ROUND\_UNFOCUSED\_SHORT\_CELL\_HEIGHT") and [`MENU_CELL_ROUND_UNFOCUSED_TALL_CELL_HEIGHT`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MENU_CELL_ROUND_UNFOCUSED_TALL_CELL_HEIGHT "MENU\_CELL\_ROUND\_UNFOCUSED\_TALL\_CELL\_HEIGHT") were updated accordingly.

### Changes to Pebble Tool

- Resolved an issue causing emulator launches that raise EINTR to fail.

### Changes to Emulator/Phonesim

- None.


---


---

# Pebble SDK 3.6 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.6/

_Release Date: October 14 2015_

This changelog contains all changes since SDK 3.4. SDK 3.5 was never shipped.

### Known Issues

- Unfocused menu layer cells on Chalk may have their content inappropriately truncated. This behavior will improve before Pebble Time Round is released.

### Changes to Firmware

- Added support for [circular watches](https://developer.repebble.com/guides/user-interfaces/round-app-ui.md).
- Window stack animations were disabled on Chalk.
- Adjusted the display of [`ActionBarLayers`](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md "ActionBarLayer") for circular watches.
- Adjusted the display of [`ActionMenus`](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md "ActionMenu") for circular watches.
- Increased the height of the [`StatusBarLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/StatusBarLayer.md "StatusBarLayer") on Chalk (16 to 24 pixels).
- Improved backlight behavior when dictating text.
- Added support for 8 KiB AppMessage buffers.

### Changes to SDK

- Added the new "Chalk" platform for the Pebble Time Round.
- Added the [Dictation API](https://developer.repebble.com/guides/pebble-apps/sensors/dictation/), enabling voice input on the Basalt and Chalk platforms.
- Added `PBL_ROUND`, `PBL_RECT` and `PBL_PLATFORM_CHALK` defines.
- Added [`PBL_IF_ROUND_ELSE`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#PBL_IF_ROUND_ELSE "PBL\_IF\_ROUND\_ELSE"), [`PBL_IF_RECT_ELSE`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#PBL_IF_RECT_ELSE "PBL\_IF\_RECT\_ELSE"), [`PBL_IF_COLOR_ELSE`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#PBL_IF_COLOR_ELSE "PBL\_IF\_COLOR\_ELSE") and [`PBL_IF_BW_ELSE`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#PBL_IF_BW_ELSE "PBL\_IF\_BW\_ELSE") macros. [`COLOR_FALLBACK`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#COLOR_FALLBACK "COLOR\_FALLBACK") is now considered deprecated.
- Added [`graphics_fill_radial`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_fill_radial "graphics\_fill\_radial") and [`graphics_draw_arc`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_draw_arc "graphics\_draw\_arc"), for drawing partial circles.
- Added [`gpoint_from_polar`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#gpoint_from_polar "gpoint\_from\_polar") and [`grect_centered_from_polar`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#grect_centered_from_polar "grect\_centered\_from\_polar") for conversion from polar to cartesian coordinates.
- Added [`ContentIndicator`](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#ContentIndicator "ContentIndicator"), which provides a visual indicator of content above or below the display.
- Added [`menu_layer_set_center_focused`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_center_focused "menu\_layer\_set\_center\_focused"), which forces the highlighted menu item to always be in the center of the display. This is the default configuration for menus on Chalk.
- Added [`menu_layer_is_index_selected`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_is_index_selected "menu\_layer\_is\_index\_selected").
- Added constants for the heights of menu cells on Chalk: [`MENU_CELL_ROUND_FOCUSED_SHORT_CELL_HEIGHT`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MENU_CELL_ROUND_FOCUSED_SHORT_CELL_HEIGHT "MENU\_CELL\_ROUND\_FOCUSED\_SHORT\_CELL\_HEIGHT"), [`MENU_CELL_ROUND_FOCUSED_TALL_CELL_HEIGHT`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MENU_CELL_ROUND_FOCUSED_TALL_CELL_HEIGHT "MENU\_CELL\_ROUND\_FOCUSED\_TALL\_CELL\_HEIGHT"), [`MENU_CELL_ROUND_UNFOCUSED_SHORT_CELL_HEIGHT`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MENU_CELL_ROUND_UNFOCUSED_SHORT_CELL_HEIGHT "MENU\_CELL\_ROUND\_UNFOCUSED\_SHORT\_CELL\_HEIGHT") and [`MENU_CELL_ROUND_UNFOCUSED_TALL_CELL_HEIGHT`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MENU_CELL_ROUND_UNFOCUSED_TALL_CELL_HEIGHT "MENU\_CELL\_ROUND\_UNFOCUSED\_TALL\_CELL\_HEIGHT").
- Added [`DEG_TO_TRIGANGLE`](https://developer.repebble.com/docs/c/Foundation/Math.md#DEG_TO_TRIGANGLE "DEG\_TO\_TRIGANGLE"), the inverse of the pre-existing [`TRIGANGLE_TO_DEG`](https://developer.repebble.com/docs/c/Foundation/Math.md#TRIGANGLE_TO_DEG "TRIGANGLE\_TO\_DEG").
- Added [`GBitmapFormat8BitCircular`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat8BitCircular "GBitmapFormat8BitCircular"), the new framebuffer format used on Chalk.
- Added [`gbitmap_get_data_row_info`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_get_data_row_info "gbitmap\_get\_data\_row\_info"), because [`GBitmapFormat8BitCircular`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat8BitCircular "GBitmapFormat8BitCircular") does not have a constant number of bytes per row. This should now be used for all framebuffer manipulation.
- Added the [`GTextAttributes`](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#GTextAttributes "GTextAttributes") structure, with methods for defining text flow and paging on a circular display.
- Added support for [`GTextAttributes`](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#GTextAttributes "GTextAttributes") to [`graphics_draw_text`](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#graphics_draw_text "graphics\_draw\_text"). That `NULL` parameter that you've been tacking on the end for two and a half years now actually does something.
- Added methods to [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") for flowing and paging text on a circular display.
- Added paging support to [`ScrollLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md "ScrollLayer").

### Changes to Pebble Tool

- Added support for Chalk and circular displays.
- Added the [`pebble transcribe` command](https://developer.repebble.com/guides/tools-and-resources/pebble-tool.md), enabling testing dictation in the emulator.
- Added the [`pebble data-logging` command](https://developer.repebble.com/guides/tools-and-resources/pebble-tool.md), to download stored datalogging from the watch to the computer.
- Added the [`pebble emu-time-format` commmand](https://developer.repebble.com/guides/tools-and-resources/pebble-tool.md), allowing switching of the emulator between 12-hour and 24-hour formats.

### Changes to Emulator/Phonesim

- Added support for Chalk and circular displays.
- Fixed a JavaScript runtime crash when sending non-ASCII characters by AppMessage.


---


---

# Pebble SDK 3.6-dp8 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.6-dp8/

_Release Date: October 9 2015_

This changelog covers only changes since 3.6-dp7.

### Known Issues

- Unfocused menu layer cells on Chalk may have their content inappropriately truncated. This behavior will improve before the final 3.6 release.

### Changes to Firmware

- Fixed an issue causing the voice API to not return a transcription when confirmation is enabled.

### Changes to SDK

- None.

### Changes to Pebble Tool

- None.

### Changes to Emulator/Phonesim

- None.


---


---

# Pebble SDK 3.6-dp7 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.6-dp7/

_Release Date: October 9 2015_

This changelog covers only changes since 3.6-dp6.

### Known Issues

- Unfocused menu layer cells on Chalk may have their content inappropriately truncated. This behavior will improve before the final 3.6 release.

### Changes to Firmware

- MenuLayers will now correctly enable center focus by default on Chalk.
- Resolved an issue causing iOS notifications to cease after invoking the "call back" action.
- Pebble Time Round no longer vibrates when charging is completed.
- The action menu nub is now slightly larger on Pebble Time Round.

### Changes to SDK

- [`DEG_TO_TRIGANGLE`](https://developer.repebble.com/docs/c/Foundation/Math.md#DEG_TO_TRIGANGLE "DEG\_TO\_TRIGANGLE") no longer inappropriately normalizes angles.

### Changes to Pebble Tool

- None.

### Changes to Emulator/Phonesim

- Fixed a JavaScript runtime crash when sending non-ASCII characters by AppMessage.


---


---

# Pebble SDK 3.6-dp6 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.6-dp6/

_Release Date: October 7 2015_

This changelog covers only changes since 3.6-dp5.

### Known Issues

- Unfocused menu layer cells on Chalk may have their content inappropriately truncated. This behavior will improve before the final 3.6 release.

### Changes to Firmware

- Added window stack transition animations on Chalk (subject to change).
- Correctly centred the loading bar for the voice API on Chalk.
- Removed an unexpected artifact at the end of ActionMenus on Chalk.

### Changes to SDK

- Added [`menu_layer_is_index_selected`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_is_index_selected "menu\_layer\_is\_index\_selected").
- Added constants for the heights of menu cells on Chalk.

### Changes to Pebble Tool

- None.

### Changes to Emulator/Phonesim

- Fixed a series of issues causing AppMessages larger than 2048 bytes to be lost.


---


---

# Pebble SDK 3.6-dp5 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.6-dp5/

_Release Date: October 2 2015_

This changelog covers only changes since 3.6-dp2. Developer previews 3 and 4 were never shipped.

### Changes to Firmware

- Made the status bar on Chalk (Pebble Time Round) four pixels taller (from 20 to 24 pixels).
- Resolved an issue causing AppMessages to sometimes be dropped when sending both ways.
- Improved backlight behaviour when dictating text.
- Fixed a calculation error in [`grect_centered_from_polar`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#grect_centered_from_polar "grect\_centered\_from\_polar").
- Resolved multiple issues that occured when reusing a [`DictationSession`](https://developer.repebble.com/docs/c/Foundation/Dictation.md#DictationSession "DictationSession").

### Changes to SDK

- Added the [`GTextAttributes`](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#GTextAttributes "GTextAttributes") structure, with methods for defining text flow and paging on a circular display.
- Added support for [`GTextAttributes`](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#GTextAttributes "GTextAttributes") to [`graphics_draw_text`](https://developer.repebble.com/docs/c/Graphics/Drawing_Text.md#graphics_draw_text "graphics\_draw\_text"). That `NULL` parameter that you've been tacking on the end for two and a half years now actually does something.
- Added methods to [`TextLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/TextLayer.md "TextLayer") for flowing and paging text on a circular display.
- Added paging support to [`ScrollLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md "ScrollLayer").
- Improved the return codes from the dictation API.

### Changes to Pebble Tool

- Added the [`pebble transcribe` command](https://developer.repebble.com/guides/tools-and-resources/pebble-tool.md), enabling testing dictation in the emulator.
- Added the [`pebble data-logging` command](https://developer.repebble.com/guides/tools-and-resources/pebble-tool.md), to download stored datalogging from the watch to the computer.

### Changes to Emulator/Phonesim

- Added a translucent ring around the inside of the emulator to remind you of masked pixels.
- Resolved an issue causing appmessage events to fire repeatedly.
- Resolved an issue causing app installs to frequently fail on Linux.
- Resolved an issue causing emulated Bluetooth to be broadly unreliable.


---


---

# Pebble SDK 3.6-dp2 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.6-dp2/

_Release Date: September 23 2015_

This changelog collects only changes visible to developers using the emulator. A complete changelog will be provided when 3.6 ships on physical watches.

### Changes to Firmware

- Added support for [circular watches](https://developer.repebble.com/guides/user-interfaces/round-app-ui.md).
- Window stack animations were disabled on Chalk.
- Adjusted the display of [`ActionBarLayers`](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md "ActionBarLayer") for circular watches.
- Adjusted the display of [`ActionMenus`](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md "ActionMenu") for circular watches.
- Increased the height of the [`StatusBarLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/StatusBarLayer.md "StatusBarLayer") on Chalk (16 to 20 pixels).

### Changes to SDK

- Added the new "Chalk" platform for the Pebble Time Round.
- Added `PBL_ROUND`, `PBL_RECT` and `PBL_PLATFORM_CHALK` defines.
- Added [`PBL_IF_ROUND_ELSE`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#PBL_IF_ROUND_ELSE "PBL\_IF\_ROUND\_ELSE"), [`PBL_IF_RECT_ELSE`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#PBL_IF_RECT_ELSE "PBL\_IF\_RECT\_ELSE"), [`PBL_IF_COLOR_ELSE`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#PBL_IF_COLOR_ELSE "PBL\_IF\_COLOR\_ELSE") and [`PBL_IF_BW_ELSE`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#PBL_IF_BW_ELSE "PBL\_IF\_BW\_ELSE") macros. [`COLOR_FALLBACK`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#COLOR_FALLBACK "COLOR\_FALLBACK") is now considered deprecated.
- Added [`graphics_fill_radial`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_fill_radial "graphics\_fill\_radial") and [`graphics_draw_arc`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_draw_arc "graphics\_draw\_arc"), for drawing partial circles.
- Added [`gpoint_from_polar`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#gpoint_from_polar "gpoint\_from\_polar") and [`grect_centered_from_polar`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#grect_centered_from_polar "grect\_centered\_from\_polar") for conversion from polar to cartesian coordinates.
- Added [`ContentIndicator`](https://developer.repebble.com/docs/c/User_Interface/Layers/ScrollLayer.md#ContentIndicator "ContentIndicator"), which provides a visual indicator of content above or below the display.
- Added [`menu_layer_set_center_focused`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_center_focused "menu\_layer\_set\_center\_focused"), which forces the highlighted menu item to always be in the center of the display. This is the preferred configuration for menus on Chalk.
- Added [`DEG_TO_TRIGANGLE`](https://developer.repebble.com/docs/c/Foundation/Math.md#DEG_TO_TRIGANGLE "DEG\_TO\_TRIGANGLE"), the inverse of the pre-existing [`TRIGANGLE_TO_DEG`](https://developer.repebble.com/docs/c/Foundation/Math.md#TRIGANGLE_TO_DEG "TRIGANGLE\_TO\_DEG").
- Added [`GBitmapFormat8BitCircular`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat8BitCircular "GBitmapFormat8BitCircular"), the new framebuffer format used on Chalk.
- Added [`gbitmap_get_data_row_info`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_get_data_row_info "gbitmap\_get\_data\_row\_info"), because [`GBitmapFormat8BitCircular`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmapFormat8BitCircular "GBitmapFormat8BitCircular") does not have a constant number of bytes per row. This should now be used for all framebuffer manipulation.

### Changes to Pebble Tool

- Added support for Chalk and circular displays.

### Changes to Emulator/Phonesim

- Added support for Chalk and circular displays.


---


---

# Pebble SDK 3.4 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.4/

_Release Date: September 9 2015_

### Changes to Firmware

- Improved calendar and reminder pin display.
- Added support for internationalization and localization.
- Added standby mode (disables bluetooth when the watch is not being worn). 
  - This can be toggled in Settings \> System \> Stand-by Mode.
- Renamed "Do Not Disturb" to "Quiet Time" and expanded functionality. 
  - Can now disable notifications during calendar events.
  - Holding back from a watchface will now toggle Quiet Time.
  - Quiet Time can be enabled from notifications.
- Increased timeline paragraph length limit.

### Changes to SDK

- Enabled [timeline HTTP actions](https://developer.repebble.com/guides/pebble-timeline/pin-structure.md) (requires iOS app 3.2 or Android app 3.4).
- Added [Smartstrap APIs](https://developer.repebble.com/guides/smartstraps.md).

### Changes to Pebble Tool

- Added the [`pebble emu-control` command](https://developer.repebble.com/guides/tools-and-resources/pebble-tool.md), which enables sending real-time accelerometer and compass data from phones to the pebble emulator.

### Changes to Emulator/Phonesim

None.


---


---

# Pebble SDK 3.3 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.3/

_Release Date: August 19 2015_

### Changes to Firmware

- Screenshots once again work reliably. The display will now freeze briefly while taking a screenshot.
- Added "relationship bars" to the timeline, which indicate whether events overlap, are back-to-back, or have time between them.
- Added the date to timeline day separators.
- Added groundwork for improved Android notification behavior (requires a future Android update).
- Further improved rendering of long paragraphs in timeline pins.
- Fixed MenuLayer animations in non-full-screen menu layers.
- Fixed a crash when passing [`data_logging_log`](https://developer.repebble.com/docs/c/Foundation/DataLogging.md#data_logging_log "data\_logging\_log") a NULL pointer.
- Fixed timezone error in Chile.
- Resolved a privilege escalation exploit.

### Changes to SDK

- Added [`ActionMenu`](https://developer.repebble.com/docs/c/User_Interface/Window/ActionMenu.md "ActionMenu"), for easy hierarchical menus as seen in notifications, timeline, and throughout the system UI.
- Added [`app_focus_service_subscribe_handlers`](https://developer.repebble.com/docs/c/Foundation/Event_Service/AppFocusService.md#app_focus_service_subscribe_handlers "app\_focus\_service\_subscribe\_handlers"), which enables apps to better synchronize with system animations.
- Exported [`property_animation_update_gcolor8`](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_update_gcolor8 "property\_animation\_update\_gcolor8"), for animating between colors.

### Changes to Pebble Tool

None.

### Changes to Emulator/Phonesim

None.

### Changes to Documentation

None.


---


---

# Pebble SDK 3.2.1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.2.1/

_Release Date: August 12 2015_

This is a hotfix release for [SDK 3.2](https://developer.repebble.com/sdk/changelogs/3.2.md).

### Known issues

- Taking screenshots from physical watches running firmware 3.2 or 3.2.1 usually doesn't work. We expect to fix this in firmware 3.3.

### Changes to Firmware

- Apps compiled using SDK versions earlier than 3.2 which caused heap corruption but did not crash will now emit warnings instead of crashing. Apps compiled using SDK 3.2 or later will crash when a corrupt heap is detected.
- Resolved an issue causing emojis to display as boxes when replying to a notification using the large notification font.
- Resolved multiple issues caused by having unsupported language packs installed.

### Changes to the SDK

None.

### Changes to the Pebble Tool

- Fixed a crash in the pebble tool when receiving a log containing a non-ASCII character.

### Changes to the emulator and phone simulator

- Fixed JavaScript apps crashing when attempting to log non-ASCII characters.

### Changes to documentation

None.


---


---

# Pebble SDK 3.2 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.2/

_Release Date: July 22 2015_

### Known issues

- Taking screenshots from physical watches running firmware 3.2 usually doesn't work. We expect to fix this in firmware 3.3.

### Changes to Firmware

- Improved the reliability of app wakeup service when it is in use by multiple apps.
- Added generic icons to the Watchfaces app for watchfaces without one.
- Improved rendering of non-antialiased rounded rectangles.
- Improved rendering of timeline pins with long body text.
- Improved rendering of notifications.
- Improved rendering of timeline pins using the Reminder layout.
- Improved the music app on Android, in conjunction with the Pebble Time Android app version 3.2.
- Added settings for backlight brightness and duration.
- Added settings for notification font size and vibration intensity.
- Restored the "dismiss all" action on notifications (long press or use the menu).
- Significantly improved music control reliability on iOS.
- Improved music control on Android, in conjunction with version 3.2 of the Android app.
- Fixed a crash when forcibly terminating the launcher.
- Improved the behavior of the app fetch UI after a bluetooth reconnection.

### Changes to SDK

- [`ANIMATION_PLAY_COUNT_INFINITE`](https://developer.repebble.com/docs/c/User_Interface/Animation.md#ANIMATION_PLAY_COUNT_INFINITE "ANIMATION\_PLAY\_COUNT\_INFINITE") got lost, but it's back now.
- Added [`gcolor_legible_over`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gcolor_legible_over "gcolor\_legible\_over"), which returns a color legible over some background color.

### Changes to Pebble Tool

We scrapped everything and rewrote it from scratch!

- Introducing [libpebble2](https://github.com/coredevices/libpebble3), the successor to libpebble. If you want to write tools that interact with a watch, this is the library to use.
- Also introducing [pebble-tool](https://github.com/pebble/pebble-tool), the successor to the old 'pebble' command, which was also part of libpebble.

The following user-visible changes were made:

- You can now connect to your phone via the CloudPebble proxy, even if the network blocks local connections. Pass `--cloudpebble` to do this.
- The pebble tool will now prompt you to opt in to analytics on first launch. While this is optional, it would be very helpful if you said yes. 
  - If you had previously opted out, that will still be respected and the question will be skipped.
- Analytics are no longer collected synchronously, which should reduce pauses while using the pebble tool.
- Launching and connecting to the emulator should now be much more reliable.
- Both aplite and basalt emulators can now run concurrently.
- There is no longer a default action if no connection is specified. However, if exactly one emulator is running, that will be used by default.
- Screenshots are now color-corrected by default. Use `--no-correction` to disable correction.
- You can now pass a filename to the screenshot command.
- On OS X, screenshots will automatically open once they are taken. This can be disabled by passing `--no-open`.
- Screenshots now display a progress bar while the are taken.
- `--debug` and `--debug-phonesim` have both been removed. They have been replaced by `-v`. 
  - You can use up to four v's (`-vvvv`) for increased verbosity. At this level, all protocol messages will be displayed in both deserialised and binary forms.
- `pebble build` now respects `-v` (up to three v's) to increase the verbosity of build output.
- `pebble build` can now pass arguments to your wscript; place them after a `--`.
- Log output from `pebble logs` and `pebble install --logs` is now in color.
- Added `pebble logout`.
- `pebble wipe` now only wipes data for the current SDK version, and will not log you out. 
  - To wipe _everything_, use `pebble wipe --everything`.
- `pebble app-config` has been renamed to `pebble emu-app-config`.
- The following commands have been removed: `list`, `rm`, `current`, `uuids`, `coredump`.
- The environment produced by `pebble repl` has changed: it now provides a libpebble2 [`PebbleConnection`](http://libpebble2.readthedocs.org/en/v0.0.7/connection/#libpebble2.communication.PebbleConnection) object named `pebble` and places the pebble protocol messages under `protocol`.
- Lightblue support was removed, but direct serial connections are still available using `--serial`, e.g. `--serial /dev/cu.PebbleTimeDF7C-SerialPo`.

### Changes to Emulator/Phonesim

- Updated the phone simulator to use libpebble2.

### Changes to Documentation

- [PebbleKit JS is now documented](https://developer.repebble.com/docs/pebblekit-js.md).
- [A PebbleKit Android tutorial was added](https://developer.repebble.com/getting-started/android-tutorial/part1/).
- [A PebbleKit iOS tutorial was added](https://developer.repebble.com/getting-started/ios-tutorial/part1/).


---


---

# Pebble SDK 3.1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.1/

_Release Date: June 30 2015_

### Changes to Firmware

- Fix watch reset on calling [`compass_service_subscribe`](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#compass_service_subscribe "compass\_service\_subscribe") from a worker.
- Fix bug where setting click config is ignored if a notification is displayed.
- Fix app crash on calling [`gdraw_command_sequence_destroy`](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md#gdraw_command_sequence_destroy "gdraw\_command\_sequence\_destroy").
- Fix bug causing valid PNG8 images with a zero-length `tRNS` chunk to not load.
- Fix app crashes on 2.x apps using MenuLayers.
- Fix app crashes on 2.x apps using ScrollLayer.
- Fix ActionBarLayer being drawn as white when set to GColorClear.
- Fix bug causing [`menu_cell_title_draw`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_cell_title_draw "menu\_cell\_title\_draw") and [`menu_cell_basic_header_draw`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_cell_basic_header_draw "menu\_cell\_basic\_header\_draw") to always render text in black.
- Fix alarms sometimes crashing the watch after vibrating for ten minutes.
- Fix transparent zero-radius circles rendering incorrectly.
- Improve rendering of zero-length lines with stroke width greater than one.
- Correctly display a sloth after deleting all pins on the timeline.
- Improve Bluetooth reliability.
- Reduced applog output from the launcher menu.
- Fix multiple cells being highlighted when setting the Do Not Disturb time range.
- Improve responsiveness when returning to a watchface from the launcher.

### Changes to SDK

- `window_set_status_bar_icon` is now deprecated.

### Changes to Emulator/Phonesim

- Fix WebSocket connections staying open after closing the app.
- Improve reliability of Aplite emulator installs when there are many timeline pins
- XMLHttpRequest now correctly returns a Uint8Array instead of ArrayBuffer.

### Changes to Pebble Tool

- Add support for `pebble app-config` command.
- Modify `pebble rm` command to use --bank or --uuid on 2.x, and --uuid on 3.x
- Modify `pebble current`, `pebble list` and `pebble uuids` commands to return a no-op message on 3.x.
- Remove login warning when not using emulator/phonesim.
- Improve error logging for JSON parsing errors.
- Fix a minor analytics bug.
- Fix requirements.txt bug.

### Changes to Documentation

- Update documentation for `window_set_fullscreen`.
- Update documentation for [`clock_to_timestamp`](https://developer.repebble.com/docs/c/Foundation/Wall_Time.md#clock_to_timestamp "clock\_to\_timestamp").
- Fix typo in documentation for [`MenuLayerDrawBackgroundCallback`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#MenuLayerDrawBackgroundCallback "MenuLayerDrawBackgroundCallback").


---


---

# Pebble SDK 3.0 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.0/

_Release Date: May 27 2015_

This is the first public release of SDK 3.0. It includes a number of small fixes to polish the timeline ui as well as improve stability.

## Detailed List of Changes:

### Changes for Firmware:

- Added a crash dialogue when watchfaces crash. 

### Changes to SDK:

_No changes_

### Changes for SDK Tools:

- The emulator now supports WebSockets
- The emulator now persists JavaScript `localStorage` between emulator launches
- The emulator now caches app JavaScript between emulator launches
- The SDK no longer depends on cython to install correctly.

### Changes to Timeline:

- Fixed a bug where text would overlay in calendar reminders.

### Changes for Examples:

_No changes_

### Changes for Documentation:

- Fixed documentation for [`clock_to_timestamp`](https://developer.repebble.com/docs/c/Foundation/Wall_Time.md#clock_to_timestamp "clock\_to\_timestamp") to specify that it returns a timestamp in localtime on aplite.


---


---

# Pebble SDK 3.0-beta12 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.0-beta12/

_Release Date: May 17 2015_

This SDK release includes improvements to stability including fixes for timeline and timezone. There's also a new guide for making your apps compatible on both platforms.

## Detailed List of Changes:

### Changes for Firmware:

- Fixed a bug with timezone that would result in reporting the incorrect time. 
- Ongoing timeline events that started less than 10 minutes ago now show up in the future. 

### Changes to SDK:

- Fixed `Pebble.getAccountToken` on Android to return the same token as iOS. To learn how to convert a new token to an old one for the same account, read the Migration Guide.

### Changes for SDK Tools:

- Fixed a bug with the `pebble analyze-size` command caused by an incorrect elf file location.

### Changes to Timeline:

- Fixed a bug where [Reminders](https://developer.repebble.com/guides/pebble-timeline/pin-structure.md) would not be shown at the precise time they were set. 

### Changes for Examples:

- Updated the layout and content of the [Examples](https://developer.repebble.com/examples.md) page.

### Changes for Documentation:

- Added a new guide, [Building For Every Pebble](https://developer.repebble.com/guides/best-practices/building-for-every-pebble.md); this covers the best practices for building an app compatible with both platforms.


---


---

# Pebble SDK 3.0-beta11 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.0-beta11/

_Release Date: May 10 2015_

This is the second beta release of Pebble SDK 3.0. It includes a number of fixes to improve stability as well as new guide for Design and Interaction.

## Detailed List of Changes:

### Changes for Firmware:

- Crashes within [`worker`](https://developer.repebble.com/docs/c/Worker.md "Worker") will now show up with a crash dialog on the watch.
- Fixed bug where `Timeline` events displayed improper start/finish times.
- Fixed bug where images were drawn incorrectly if bounds in [`layer_set_bounds`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_set_bounds "layer\_set\_bounds") were set differently than (0, 0, size.w, size.h). 

### Changes to SDK:

- Fixed a bug where apps would fail to wake up because [`Wakeup`](https://developer.repebble.com/docs/c/Foundation/Wakeup.md "Wakeup") expected time in UTC.

### Changes for SDK Tools:

_No changes_

### Changes to Timeline:

_No changes_

### Changes for Examples:

_No changes_

### Changes for Documentation:

- Added [Design and Interaction](https://developer.repebble.com/guides/design-and-interaction.md) guides.


---


---

# Pebble SDK 3.0-beta10 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.0-beta10/

_Release Date: April 30 2015_

This is the first beta release of Pebble SDK 3.0.

All applications compiled with previous SDK should work on 3.0 and up. However, we have made several changes to the APIs in this release that will require source code changes.

We **strongly recommend** that all developers rebuild and retest their apps with this version of the SDK.

_All apps built with beta10 will build with future releases of the SDK._

## Detailed List of Changes:

### Changes for Firmware:

- The PDC format has changed. PDCs created for developer preview 9 or earlier will no longer work.

### Changes to SDK:

- Add new [`StatusBarLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/StatusBarLayer.md "StatusBarLayer") that you should use in apps that you want to have a status bar. We've added a section to the 3.0 migration guide with example code and screenshots.
- Added `PBL_SDK_2` and `PBL_SDK_3` or detecting the major version of the SDK at compile time.
- Added new `buffer_size` parameter to [`clock_get_timezone`](https://developer.repebble.com/docs/c/Foundation/Wall_Time.md#clock_get_timezone "clock\_get\_timezone").
- Added Pebble Time Steel models to [`WatchInfoModel`](https://developer.repebble.com/docs/c/Foundation/WatchInfo.md#WatchInfoModel "WatchInfoModel").

### Changes for SDK Tools:

- The emulator now works on 32 bit Linux machines.
- The timeline now works with Python 2.7.9.

### Changes to Timeline:

- Apps in sandbox mode no longer have a whitelist by default. Existing timeline apps are not affected. Take a look at the [Enabling the Timeline](https://developer.repebble.com/guides/pebble-timeline.md) guide for further information.
- There are more new icons you can use in your pins. Check out the [guide on pin structure](https://developer.repebble.com/guides/pebble-timeline/pin-structure.md) for more details.

### Changes for Examples:

_No changes_

### Changes for Documentation:

_No changes_


---


---

# Pebble SDK 3.0-dp9 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.0-dp9/

_Release Date: April 27 2015_

This is the ninth Developer Preview release of Pebble SDK 3.0.

## Detailed List of Changes:

### Changes for Firmware:

_No changes_

### Changes to SDK:

- Added [`menu_layer_set_normal_colors`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_normal_colors "menu\_layer\_set\_normal\_colors") and [`menu_layer_set_highlight_colors`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_highlight_colors "menu\_layer\_set\_highlight\_colors") to make using [`MenuLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md "MenuLayer")s much simpler.
- Renamed `GColorEq` to [`gcolor_equal`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gcolor_equal "gcolor\_equal") to be more consistent with similar methods.
- `InverterLayer` has been deprecated and removed from the SDK.

### Changes for SDK Tools:

- The pebble tool will now use any running emulator before attempting to launch the default Basalt emulator
- Fixed a bug causing an incorrect color for foregroundColor and backgroundColor on timeline pins

### Changes to Timeline:

- There are now many more icons you can use in your timeline pins. Check out the [guide on pin structure](https://developer.repebble.com/guides/pebble-timeline/pin-structure.md#pin-icons) for more details. **Note:** All the existing icons have been renamed.

### Changes for Examples:

- Deprecated feature-inverter-layer SDK example (see deprecation notice on [GitHub](https://github.com/pebble-examples/feature-inverter-layer))

### Changes for Documentation:

_No changes_


---


---

# Pebble SDK 3.0-dp8 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.0-dp8/

_Release Date: April 16 2015_

This is the eighth Developer Preview release of Pebble SDK 3.0. This week we were focussed on the firmware UI and so this release does not contain many changes that are visible to developers.

## Detailed List of Changes:

### Changes for Firmware:

- Updated the timeline UI.
- In preparation for the new 3.0 design style, we have removed the old system status bar and all 3.0 apps are now fullscreen by default. We will be releasing a new StatusLayer in the future.

### Changes to SDK:

- Added [`Pebble.getActiveWatchInfo()`](https://developer.repebble.com/guides/communication/using-pebblekit-js.md) for getting details about the currently connected Pebble watch.

### Changes for SDK Tools:

- Fixed incorrect values when reporting the maximum sizes of apps.
- Added SDK emulator support to the [pebble command line tools](https://developer.repebble.com/guides/publishing-tools/pebble-tool) for `emu_tap`, `emu_bt_connection`, `emu_compass`, `emu_battery` and `emu_accel`.
- Fixed the issues with installing apps to the emulator.

### Changes to Timeline:

_No changes_

### Changes for Examples:

_No changes_

### Changes for Documentation:

_No changes_


---


---

# Pebble SDK 3.0-dp7 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.0-dp7/

_Release Date: April 9 2015_

This is the seventh Developer Preview release of Pebble SDK 3.0.

## Detailed List of Changes:

### Changes for Firmware:

_No changes_

### Changes to SDK:

- Added [`graphics_draw_rotated_bitmap`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_draw_rotated_bitmap "graphics\_draw\_rotated\_bitmap") for drawing rotated bitmaps to a GContext.
- Added new [`Draw Commands`](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md "Draw Commands") which allow for doing vector-like graphics and even animating them.
- Added [`action_bar_layer_set_icon_press_animation`](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_set_icon_press_animation "action\_bar\_layer\_set\_icon\_press\_animation") for setting the direction of the animation when selecting actions in the [`ActionBarLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md "ActionBarLayer").
- Updated [`MenuLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md "MenuLayer") with new methods and callbacks to support color highlighting.

### Changes for SDK Tools:

- You are no longer required to log in to the Pebble tool. If you want to use the Pebble timeline in the emulator you will still need to log in.

### Changes to Timeline:

- Added `foregroundColor`, `backgroundColor`, `headings`, and `paragraphs` as new fields on the Layout object for Pins. Check out the [Pin Structure guide](https://developer.repebble.com/guides/pebble-timeline/pin-structure.md) for more details.

### Changes for Examples:

- Created [cards-example](https://github.com/pebble-examples/cards-example) to demonstrate the new [Pebble Draw Commands](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md "Draw Commands").

### Changes for Documentation:

_No changes_


---


---

# Pebble SDK 3.0-dp6 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.0-dp6/

_Release Date: April 3 2015_

This is the sixth Developer Preview release of Pebble SDK 3.0.

## Detailed List of Changes:

### Changes for Firmware:

- The action bar has been updated for 3.0. It is now 30px wide and has new animations when the buttons are selected.
- The antialiasing added in 3.0-dp5 has been improved.

### Changes to SDK:

- [`ActionBarLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md "ActionBarLayer") uses the new 3.0 action bar, which provides one new API function: [`action_bar_layer_set_icon_animated`](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md#action_bar_layer_set_icon_animated "action\_bar\_layer\_set\_icon\_animated").

### Changes for SDK Tools:

_No changes_

### Changes to Timeline:

- `createMessage` and `updateMessage` have been renamed to `createNotification` and `updateNotification`. The [Node.js pebble-api](https://www.npmjs.org/package/pebble-api) client has been updated to match.

### Changes for Examples:

_No changes_

### Changes for Documentation:

_No changes_


---


---

# Pebble SDK 3.0-dp5 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.0-dp5/

_Release Date: March 27 2015_

This is the fifth Developer Preview release of Pebble SDK 3.0.

The biggest new features with this release are [antialiasing and stroke width](https://developer.repebble.com/guides/graphics-and-animations/drawing-primitives-images-and-text.md).

## Detailed List of Changes:

### Changes for Firmware:

- Antialiasing is enabled by default for all apps built with SDK 3.0 or higher.

### Changes to SDK:

- Added [`graphics_context_set_antialiased`](https://developer.repebble.com/docs/c/Graphics/Graphics_Context.md#graphics_context_set_antialiased "graphics\_context\_set\_antialiased") to toggle adding antialiasing to the graphics\_draw\_\* functions. See our [Drawing Graphics](https://developer.repebble.com/guides/graphics-and-animations/drawing-primitives-images-and-text.md) guide for more details.
- Added [`graphics_context_set_stroke_width`](https://developer.repebble.com/docs/c/Graphics/Graphics_Context.md#graphics_context_set_stroke_width "graphics\_context\_set\_stroke\_width") to set the stroke width for drawing routines. See our [Drawing Graphics](https://developer.repebble.com/guides/graphics-and-animations/drawing-primitives-images-and-text.md) guide for more details.

### Changes for SDK Tools:

- Fixed bug where projects with png-trans resources would cause build failures.

### Changes for Examples:

- Added [ks-clock-face](https://github.com/pebble-examples/ks-clock-face) example to demonstrate the new antialiasing and stroke width APIs.

### Changes for Documentation:

- Documented the [new pebble commands](https://developer.repebble.com/guides/tools-and-resources/pebble-tool.md) for working with the emulator, and improved the rest of the tool documentation.


---


---

# Pebble SDK 3.0-dp4 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.0-dp4/

_Release Date: March 19 2015_

This is the fourth Developer Preview release of Pebble SDK 3.0.

## Detailed List of Changes:

### Changes for Firmware:

- Added basic timeline interface for testing and development purposes. **This is not the finished timeline UI**.
- Pressing the up/down button from the main emulator screen will now open the timeline.
- Made the generic, sports, weather and calendar layout available to timeline pins (see the [timeline guides](https://developer.repebble.com/guides/pebble-timeline.md) for more information).

### Changes to SDK:

- Fixed [`property_animation_clone()`](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md#property_animation_clone "property\_animation\_clone") compatibility macro (for Aplite binaries).
- Added [`launch_get_args()`](https://developer.repebble.com/docs/c/Foundation/Launch_Reason.md#launch_get_args "launch\_get\_args") for getting the `launchCode` attribute from an [`openWatchApp`](https://developer.repebble.com/guides/pebble-timeline/pin-structure.md#pin-actions) timeline pin action.

### Changes for SDK Tools:

- Emulator now has the proper timezone set automatically (in firmware and in JavaScript).
- Added the `insert-pin` and `delete-pin` commands to the emulator to interact with the timeline locally.
- Added the `pebble login` command to connect your emulator to your Pebble account. _This is required for the timeline to work_.
- Fix a bug where the build would fail if the project contains a space in the name.
- The [`targetPlatforms` attribute is now supported on resources](https://developer.repebble.com/guides/app-resources/platform-specific.md). You can use it to specify that a resource should only be available on one platform.

#### Known Issues

The timeline will not work if you have Python 2.7.8+. Please use Python 2.7.6 if you want to work with the new timeline APIs.

### Changes for Examples:

Examples have been removed from the SDK download, and our old examples repository has been deprecated.

You can now find all our examples on [pebble-examples on GitHub](https://github.com/pebble-examples/).

### Changes for Documentation:

_No changes_


---


---

# Pebble SDK 3.0-dp3 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.0-dp3/

_Release Date: March 13 2015_

This is the third Developer Preview release of Pebble SDK 3.0.

We have slightly modified the build process in this release to separate out logs from Aplite and Basalt when building your app.

In order to take advantage of this change, you will need to update your wscript. The easiest way to do is to create a new project and copy the wscript.

## Detailed List of Changes:

### Changes for Firmware:

- Multiple stability improvements.

### Changes for SDK Tools:

- Separated Aplite, Basalt and bundling log output when building an app.
- Added new [`hiddenApp`](https://developer.repebble.com/guides/tools-and-resources/app-metadata.md) property to appinfo.json.

### Changes for Examples:

Updated examples with new wscript.

### Changes for Documentation:

- Multiple improvements to various 3.0 documentation, including fixing broken links and undocumented function parameters.


---


---

# Pebble SDK 3.0-dp2 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.0-dp2/

_Release Date: March 5 2015_

This is the second Developer Preview release of Pebble SDK 3.0.

We have updated the Aplite SDK to include some macros that make developing apps for both platforms easier. For example, you can now use `GColorEq` on both Aplite and Basalt and the SDK will take care of the platform differences.

## Detailed List of Changes:

### Changes for Firmware:

Multiple stability improvements.

### Changes for SDK Tools:

- Running the Pebble emulator on Mac OS X will no longer use up 100% CPU.
- Apps built with 3.0-dp2 will install correctly on iOS
- Fixed `png2pblpng` for case of 1 color causing bitdepth of 0.

### Changes for Examples:

_No changes_

### Changes for Documentation:

_No changes_


---


---

# Pebble SDK 3.0-dp1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/3.0-dp1/

_Release Date: February 26 2015_

This is the first Developer Preview release of the brand new Pebble SDK 3.0.

We will not be providing a comprehensive changelog for this release, but you can take a look at our guide to [What's New in SDK 3.0](https://developer.repebble.com/sdk/whats-new/) and our 3.0 migration guide.


---


---

# Pebble SDK 2.9 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.9/

_Release Date: February 10 2015_

This release introduces actionable notifications for Android and minor stability improvements.

## Detailed List of Changes:

### Changes for Firmware:

- Add support for [Android actionable notifications](https://developer.repebble.com/blog/2014/12/19/Leverage-Android-Actionable-Notifications.md)
- Fix bug that caused crashes when [`mktime()`](https://developer.repebble.com/docs/c/Standard_C/Time.md#mktime "mktime") was used 
- Fix behavior of [`window_stack_pop_all`](https://developer.repebble.com/docs/c/User_Interface/Window_Stack.md#window_stack_pop_all "window\_stack\_pop\_all") so that only the last window is animated
- Compiler will now show an error when the resources limit is reached
- Improve the stability of [`Worker`](https://developer.repebble.com/docs/c/Worker.md "Worker")on launch
- Fix bug where a [`Worker`](https://developer.repebble.com/docs/c/Worker.md "Worker") selected from the Activity menus would not be set to default
- Fix bug where a [`Worker`](https://developer.repebble.com/docs/c/Worker.md "Worker") launched by a new app would not be set to default after the default worker was deleted
- Fix an issue that caused [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage") to report sends as failed when sending/recieving a high volume of messages
- Notification date format is standardized: "Wednesday 11, February" -\> "Wednesday, February 11"

### Changes for SDK Tools:

No changes

### Changes for Examples:

- Update openweather apis used in example apps.

### Changes for Documentation:

No changes


---


---

# Pebble SDK 2.8.1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.8.1/

_Release Date: December 9 2014_

This release fixes a number of bugs and improves BLE pairing on iOS. See [FW 2.8 Changelog](https://developer.repebble.com/sdk/changelogs/2.8.md) for new features and major fixes.

## Detailed List of Changes:

### Changes for Firmware:

- Fix bug that would cause the watch to crash when [`accel_data_service_unsubscribe`](https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService.md#accel_data_service_unsubscribe "accel\_data\_service\_unsubscribe") was called in a `window_unload` handler
- Revert error return values from [`resource_load_byte_range`](https://developer.repebble.com/docs/c/Foundation/Resources.md#resource_load_byte_range "resource\_load\_byte\_range") to pre-2.8 behavior
- Speed up BLE pairing on iOS
- Fix a bug that would cause an app to be built incorrectly if the first resource in appinfo.json was declared twice.
- Reduce stack usage of resource handling to prevent stack overflows introduced in 2.8
- Fix several strings in non-English languages
- Fix bug in [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage") that would cause the watch to crash

### Changes for SDK Tools:

- Fix an issue where the SDK failed to build apps with non-ascii characters in the name.
- Include locale.h in pebble.h

### Changes for Examples:

No changes

### Changes for Documentation:

No changes


---


---

# Pebble SDK 2.8 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.8/

_Release Date: November 20 2014_

This release changes the rendering behaviour of custom fonts in apps compiled with SDK 2.8. The change improves the visual appearance of fonts, but also causes them to be slightly larger. If you rebuild with SDK 2.8 and text no longer fits, you can revert to the old behaviour by setting `"compatibility": "2.7"` in the resource block for that font, like so:

```
{"type": "font","file": "fonts/something.ttf","name": "FONT\_SOMETHING\_24","compatibility": "2.7"}
```

System fonts are unaffected by this change.

## Detailed List of Changes:

### Changes for Firmware:

- All system `GOTHIC` fonts are expanded to contain 351 characters
- Add [`setlocale`](https://developer.repebble.com/docs/c/Standard_C/Locale.md#setlocale "setlocale") and [`i18n_get_system_locale`](https://developer.repebble.com/docs/c/Foundation/Internationalization.md#i18n_get_system_locale "i18n\_get\_system\_locale") APIs in preparation for internationalization support
- Fix an issue that could cause an incorrect accelerometer sampling rate to be used
- Fix an issue causing wakeup events scheduled less than thirty seconds in the future to fail
- Improve the performance of very small resource reads
- Fix an issue where iOS calendar alert notifications sometimes did not appear
- Fix an issue sometimes causing spurious "Loading..." notifications to appear on iOS
- Improve behaviour when trying to boot with a critically low battery

### Changes for SDK Tools:

- Improve font rendering for custom fonts when compiling with SDK 2.8 
  - This can change the font metrics. If the font no longer fits, add the flag `"compatibility": "2.7"` to the resource entry for that font.

### Changes for Examples:

No changes

### Changes for Documentation:

- Fix explanation of the timezone of timestamps passed to [`wakeup_schedule`](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#wakeup_schedule "wakeup\_schedule")


---


---

# Pebble SDK 2.7 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.7/

_Release Date: October 16 2014_

## Detailed List of Changes:

### Changes for Firmware:

- Add [`Wakeup`](https://developer.repebble.com/docs/c/Foundation/Wakeup.md "Wakeup") API
- Add [`launch_reason`](https://developer.repebble.com/docs/c/Foundation/Launch_Reason.md#launch_reason "launch\_reason") API
- Fix a bug that caused [`watch_info_get_color`](https://developer.repebble.com/docs/c/Foundation/WatchInfo.md#watch_info_get_color "watch\_info\_get\_color") to crash the app when used
- Add [`clock_to_timestamp`](https://developer.repebble.com/docs/c/Foundation/Wall_Time.md#clock_to_timestamp "clock\_to\_timestamp") API
- Add [`clock_is_timezone_set`](https://developer.repebble.com/docs/c/Foundation/Wall_Time.md#clock_is_timezone_set "clock\_is\_timezone\_set") API. In firmware 2.7, this function will always return false as timezone support is not yet implemented
- Improve Bluetooth reliability
- Fix bug showing 0% battery warning

### Changes for SDK Tools:

No changes

### Changes for Examples:

- Add [wakeup example](https://github.com/pebble-examples/feature-app-wakeup)

### Changes for Documentation:

- Add [`Wakeup`](https://developer.repebble.com/docs/c/Foundation/Wakeup.md "Wakeup") API documentation
- Fix bug with missing [`snprintf`](https://developer.repebble.com/docs/c/Standard_C/Format.md#snprintf "snprintf") specifier documentation


---


---

# Pebble SDK 2.6.1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.6.1/

_Release Date: October 1 2014_

> This release is a hotfix for the SDK 2.6 release

### Changes for SDK Tools:

- Fix bug preventing use of `pebble analyze-size`
- Fix bug that caused compile errors with the use of custom fonts

* * *

### Pebble SDK 2.6 Release Summary ([full changelog](https://developer.repebble.com/sdk/changelogs/2.6.md))

##### Major Changes:

- Add support for [background apps](https://developer.repebble.com/guides/events-and-services/background-worker.md) with [`AppWorker`](https://developer.repebble.com/docs/c/Foundation/AppWorker.md "AppWorker")
- Add [`graphics_capture_frame_buffer`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_capture_frame_buffer "graphics\_capture\_frame\_buffer"), [`graphics_release_frame_buffer`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_release_frame_buffer "graphics\_release\_frame\_buffer"), [`graphics_frame_buffer_is_captured`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_frame_buffer_is_captured "graphics\_frame\_buffer\_is\_captured") APIs to expose framebuffer
- Add [`WatchInfo`](https://developer.repebble.com/docs/c/Foundation/WatchInfo.md "WatchInfo") APIs to expose watch color, watch model, and firmware version
- Add quick launch support
- Bring back select-button-to-dismiss-notification on Android & iOS \< 8
- Add --worker option to `pebble new-project` to create file structure for apps with background workers
- Add background worker [example](https://github.com/pebble-examples/feature-background-counter)


---


---

# Pebble SDK 2.6 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.6/

_Release Date: September 30 2014_

> The symbols for `NUM_ANIMATION_CURVE` and `AnimationTimingFunction` have been removed in SDK 2.6. They were exposed in pebble.h in a previous release, but were not documented and are not used for [`Animation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation") or [`PropertyAnimation`](https://developer.repebble.com/docs/c/User_Interface/Animation/PropertyAnimation.md "PropertyAnimation") APIs.

## Detailed List of Changes:

### Changes for Firmware:

- Add support for [background apps](https://developer.repebble.com/guides/events-and-services/background-worker.md) with [`AppWorker`](https://developer.repebble.com/docs/c/Foundation/AppWorker.md "AppWorker") \> NOTE: The Background Worker API is not intended to be used as a wakeup mechanism for timer-based events or activities. SDK 2.7 will include a new Wakeup API that will allow you to set a timer that automatically launches your app in the foreground. Please do not use the Background Worker API to set such wakeups.
- Improve bluetooth connection service by only reporting disconnections of a certain length in time
- Add [`graphics_capture_frame_buffer`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_capture_frame_buffer "graphics\_capture\_frame\_buffer"), [`graphics_release_frame_buffer`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_release_frame_buffer "graphics\_release\_frame\_buffer"), [`graphics_frame_buffer_is_captured`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_frame_buffer_is_captured "graphics\_frame\_buffer\_is\_captured") APIs to expose framebuffer
- Add [`WatchInfo`](https://developer.repebble.com/docs/c/Foundation/WatchInfo.md "WatchInfo") APIs to expose watch color, watch model, and firmware version
- Fix bug where reading an existing key from persistent storage would fail
- Fixed Sports API bug causing menu item to not always appear in app launcher
- Fix bug with PebbleKit iOS and AppMessage timeouts
- Add quick launch support
- Bring back select-button-to-dismiss-notification on Android & iOS \< 8
- Re-enable vibration when done charging
- Improve battery life

### Changes for SDK Tools:

- Add a --generate command line option to the coredump command
- Add --worker option to `pebble new-project` to create file structure for apps with background workers

### Changes for Examples:

- Add background worker [example](https://github.com/pebble-examples/feature-background-counter)

### Changes for Documentation:

- Add [AppWorker Guide](https://developer.repebble.com/guides/events-and-services/background-worker.md)
- Add documentation for [`Worker`](https://developer.repebble.com/docs/c/Worker.md "Worker"), [`AppWorker`](https://developer.repebble.com/docs/c/Foundation/AppWorker.md "AppWorker"), [`WatchInfo`](https://developer.repebble.com/docs/c/Foundation/WatchInfo.md "WatchInfo")


---


---

# Pebble SDK 2.5 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.5/

_Release Date: September 18 2014_

> If you are upgrading from a previous version of the SDK, you will need to run the `pebble clean` command before using the SDK 2.5 with your project.

## Major Changes

- FW 2.5 includes an optimized version of [`snprintf`](https://developer.repebble.com/docs/c/Standard_C/Format.md#snprintf "snprintf") (and related functions like [`APP_LOG`](https://developer.repebble.com/docs/c/Foundation/Logging.md#app_log "app\_log"), etc) that does not support some length format specifiers previously supported (%hh, %ll, %j, %z, %t). The list of supported specifiers has been updated in the [`snprintf`](https://developer.repebble.com/docs/c/Standard_C/Format.md#snprintf "snprintf") documentation. For those of you that use these previously-supported specifiers, please do not hesitate to [contact us](https://developer.repebble.com/contact.md) and we'd be happy to assist you with updating your code.
- Added [compass](https://developer.repebble.com/guides/events-and-services/compass.md) support.
- Enforced versionLabel formatting in appinfo.json in preparation for app auto updates.
- Added support for Pebble app relaunch on iOS when a Pebble watch is in proximity.
- Added notification dismissal support on iOS8.
- Added emoji support to Pebble notifications and system fonts.

## Detailed List of Changes:

### Changes for Firmware:

- Added functions [`heap_bytes_free`](https://developer.repebble.com/docs/c/Foundation/Memory_Management.md#heap_bytes_free "heap\_bytes\_free") and [`heap_bytes_used`](https://developer.repebble.com/docs/c/Foundation/Memory_Management.md#heap_bytes_used "heap\_bytes\_used") to view current heap memory usage.
- Added support for [`uuid_equal`](https://developer.repebble.com/docs/c/Foundation/DataStructures/UUID.md#uuid_equal "uuid\_equal") and [`uuid_to_string`](https://developer.repebble.com/docs/c/Foundation/DataStructures/UUID.md#uuid_to_string "uuid\_to\_string").
- Added function [`accel_raw_data_service_subscribe`](https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService.md#accel_raw_data_service_subscribe "accel\_raw\_data\_service\_subscribe") to get accelerometer data with a single timestamp for all samples (significantly reduces memory usage for apps that do not depend on timestamps).
- Added [compass](https://developer.repebble.com/guides/events-and-services/compass.md) support.
- Added emoji support to Pebble notifications and system fonts `GOTHIC_24_BOLD`, `GOTHIC_18` and `GOTHIC_18_BOLD`.
- Fixed a bug that would cause a crash if a screen shot was taken while one was already in progress.
- Fixed an issue where Pebble APIs would use non-reentrant versions of standard C functions causing unexpected changes to return values.
- Fixed a bug with accel\_service that could result in memory being freed twice.
- Fixed a bug where Golf API would show stale information on disconnect.
- Fixed a bug that prevented calling [`menu_layer_set_selected_index`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_selected_index "menu\_layer\_set\_selected\_index") before [`menu_layer_set_callbacks`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md#menu_layer_set_callbacks "menu\_layer\_set\_callbacks").
- Fixed a bug which would sometimes cause the command line logging tool to crash when a watchapp crashed.
- Fixed a bug that would cause the sample rate of the accelerometer to be reset when subscribing.
- Added support for Pebble app relaunch on iOS when a Pebble watch is in proximity.
- Added support for notification dismissal on iOS8.
- Fixed numerous bluetooth reliability & connection issues.
- Fixed a reset and other various bugs related to Data Logging.
- Fixed a bug that allowed backing out of FW update screen.
- Fixed a bug that would cause animations between windows to be slow.
- Fixed a bug where the Date UI would allow selection of invalid dates.
- Fixed a bug which would prevent the down button from scrolling through notification history.
- Fixed a bug with AVRCP that could lead to a crash.
- Set backlight to stay on during alarm ringing.
- Changed the default backlight setting to AUTO.
- Fixed a bug which would allow developers to ask for more than 25 accel samples per update.
- Added check for NULL parameter in [`gpath_draw_filled`](https://developer.repebble.com/docs/c/Graphics/Drawing_Paths.md#gpath_draw_filled "gpath\_draw\_filled").

### Changes for PebbleKit iOS:

PebbleKit iOS has been removed from the SDK download. Please find the latest PebbleKit iOS on [GitHub](https://github.com/pebble/pebble-ios-sdk) or on [CocoaPods](http://cocoapods.org/) under 'PebbleKit'.

### Changes for PebbleKit Android:

PebbleKit Android has been removed from the SDK download. Please find the latest PebbleKit Android on [GitHub](https://github.com/pebble/pebble-android-sdk).

### Changes for SDK Tools:

- Enforced versionLabel formatting in appinfo.json in preparation for app auto updates.

### Changes for Examples:

- Added [compass example](https://github.com/pebble-examples/feature-compass) application.

### Changes for Documentation:

- Added [`CompassService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md "CompassService") API document.
- Added missing [`calloc`](https://developer.repebble.com/docs/c/Standard_C/Memory.md#calloc "calloc") and [`realloc`](https://developer.repebble.com/docs/c/Standard_C/Memory.md#realloc "realloc") documentation.
- Improved [`tick_timer_service_subscribe`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md#tick_timer_service_subscribe "tick\_timer\_service\_subscribe") documentation.
- Added missing [`RotBitmapLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/RotBitmapLayer.md "RotBitmapLayer") documentation.
- Corrected [`window_single_click_subscribe`](https://developer.repebble.com/docs/c/User_Interface/Window.md#window_single_click_subscribe "window\_single\_click\_subscribe") API entry.
- Corrected time\_t time() function to specify that epoch adjusts for timezone and DST.
- Fixed typo in the [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage") documentation.
- Improved [`gbitmap_create_with_data`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#gbitmap_create_with_data "gbitmap\_create\_with\_data") documentation.
- Fixed typo in documentation for [`resource_get_handle`](https://developer.repebble.com/docs/c/Foundation/Resources.md#resource_get_handle "resource\_get\_handle").


---


---

# Pebble SDK 2.4.1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.4.1/

_Release Date: August 12 2014_

## Detailed List of Changes:

### Changes for Firmware:

- Fix a compilation problem that caused firmware 2.4 to reduce the amount of memory available to apps

### Changes for PebbleKit iOS:

No changes

### Changes for PebbleKit Android:

No changes

### Changes for SDK Tools:

No changes

### Changes for Examples:

No changes

### Changes for Documentation:

No changes


---


---

# Pebble SDK 2.4 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.4/

_Release Date: August 11 2014_

## Detailed List of Changes:

### Changes for Firmware:

- Fix a potential crash when using scroll layers or animations
- Added support for realloc
- Added a gbitmap\_create\_blank function to create empty bitmaps of a fixed size
- Added number\_window\_get\_window()
- Fixed a crash with atan2\_lookup when high input values were used
- Fixed a bug where TupletInteger could not be used with unsigned integers
- Fixed several bluetooth reliability issues
- Fixed a case where the "Setup notifications" banner would erroneously show in the iOS Pebble app
- Fixed a bug with the music app where media playing faster than real time could not be paused
- Fixed a bug where the notifications view could show a rapidly increasing counter for number of notifications when first displayed
- Fixed a bug where switching watchfaces could cause the same watchface to be relaunched

### Changes for PebbleKit iOS:

No changes

### Changes for PebbleKit Android:

No changes

### Changes for SDK Tools:

No changes

### Changes for Examples:

No changes

### Changes for Documentation:

- Improved documentation around click handling


---


---

# Pebble SDK 2.3 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.3/

_Release Date: June 30 2014_

## Detailed List of Changes:

### Changes for Firmware:

- Don't generate multiple single click events on release if a repeating click handler is also used
- Fixed a small memory leak when destroying number\_layer objects
- Fixed a menu\_layer display bug when header height is set to 0
- Allow app developers to supply their own ldscript
- Give a better error message when an unsupported libc function is used
- \*\_destroy functions now correctly do nothing when called with NULL pointers
- Fixed some BT LE connectivity issues
- Fixed a crash when we ran out of persist space
- Fixed a crash on reconnect when a user had a lot of pending iOS notifications
- Fixed an issue where the watch would continue to vibrate after a call is ended
- Fixed a display issue in Bluetooth settings when the status bar incorrectly says "Now Discoverable" in airplane mode
- Fixed a display issue with the notification font settings
- Fixed a display issue with the music app showing stale information when bluetooth is disconnected.
- Added the ability to skip to the next and previous notification by double clicking the up and down buttons
- Disabled the use of the back button for the Bluetooth pairing screen and the Alarm screen
- Show a status bar icon when notifications are set to "Phone Calls Only"

### Changes for PebbleKit iOS:

- Removed Bluetooth LE code from PebbleKit
- Improvements to data logging to help troubleshoot issues
- Removed PBWatch+PhoneVersion and +Polling
- Made PBWatch+Version report the correct version
- Fixed a crash when calling PBNumber description
- Changed imports from \<PebbleKit/HeaderName.h\> to "HeaderName.h" format
- Fixed on rare race-condition when sending data between phone and watch
- Made PebbleKit.podspec pass most-recent CocoaPod linter
- Prefixed internally used logging classes to fix conflict when using CocoaLumberjack in your app
- Made existing logging more descriptive

### Changes for PebbleKit Android:

No changes

### Changes for SDK Tools:

No changes

### Changes for Examples:

No changes

### Changes for Documentation:

- Added documentation for the calloc libc function
- Documented that text drawing functions use UTF-8 and will return errors on invalid input


---


---

# Pebble SDK 2.2 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.2/

_Release Date: June 4 2014_

## Detailed List of Changes:

### Changes for Firmware:

- Music app redesign to fix some layout issues & add progress bar
- Fix persist reads returning too little data if previously partially read
- Additional stability improvements
- Alarm now vibrates for 10 min instead of 1 min
- Launcher menu is now re-orderable. Hold the select button to enter reorder mode
- Volume control in the music app. Hold the select button in the music app to enter volume control mode

### Changes for PebbleKit iOS:

- Removed PBWatch+PhoneVersion (moved to PebblePrivateKit)
- Make PBWatch+Version report the correct version
- Fixed a crash when calling PBNumber description

### Changes for PebbleKit Android:

No changes

### Changes for SDK Tools:

No changes

### Changes for Examples:

No changes

### Changes for Documentation:

No changes


---


---

# Pebble SDK 2.1.1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.1.1/

_Release Date: May 8 2014_

## What has changed since 2.1

This release fixes a bug which caused the `pebble` tool to throw an exception when a Pebble app crashed. This is the only fix and we are not releasing a firmware 2.1.1, only the SDK is updated.

## What has changed since SDK 2.0.2

Overview:

- Pebble dynamic memory allocation has been improved and will now detect when you try to free() memory twice. 
  - With Pebble 2.1 your application will be killed and a message is shown in the console so you can detect and fix this problem, instead of potentially causing a memory corruption issue.
- IMPORTANT: You will need to update your Pebble to run apps built with the 2.1 SDK. Applications compiled with the SDK 2.1 will not appear in the menu and will not run on Pebble firmware 2.0.

## Detailed List of Changes:

### Changes for Firmware:

- Fixed crash caused by calling number\_window\_set\_label
- Fixed white line at the bottom of MenuLayer when last row is selected
- Fixed an issue where the watch would get into a reset loop after boot
- Fixed issue that sometimes caused persistent storage values to not persist
- Fixed issue where caller ID shows info from the previous call
- Fixed caller ID sometimes not displaying on outgoing calls
- Pebble dynamic memory allocation has been improved. Your application will now be killed when you try to free() memory twice
- Apps can no longer crash the watch on app exit
- Bluetooth reconnection is more reliable
- Battery monitor is more consistent
- Multiple power reduction improvements
- Documentation improvements
- Clip text instead of truncating when vertical space is inadequate
- Notifications can be cleared via the Notification section in the Settings menu

### Changes for PebbleKit iOS:

- Some improvements to datalogging to help troubleshoot issues

### Changes for PebbleKit Android:

- No changes

### Changes for SDK Tools:

- Allow firmware bundles to be installed with the install command
- Allow SDK location to be overridden by the `PEBBLE_SDK_PATH` environment variable
- Replaced PIL with pypng for taking screenshots
- Fixed extra row always being added to screenshots

### Changes for Examples:

- Removed ToDoList demo from SDK examples

### Changes for Documentation:

- Various documentation fixes and improvements


---


---

# Pebble SDK 2.1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.1/

_Release Date: May 6 2014_

## What has changed since SDK 2.0.2

Overview:

- Pebble dynamic memory allocation has been improved and will now detect when you try to free() memory twice. 
  - With Pebble 2.1 your application will be killed and a message is shown in the console so you can detect and fix this problem, instead of potentially causing a memory corruption issue.
- IMPORTANT: You will need to update your Pebble to run apps built with the 2.1 SDK. Applications compiled with the SDK 2.1 will not appear in the menu and will not run on Pebble firmware 2.0.

## Detailed List of Changes:

### Changes for Firmware:

- Fixed crash caused by calling number\_window\_set\_label
- Fixed white line at the bottom of MenuLayer when last row is selected
- Fixed an issue where the watch would get into a reset loop after boot
- Fixed issue that sometimes caused persistent storage values to not persist
- Fixed issue where caller ID shows info from the previous call
- Fixed caller ID sometimes not displaying on outgoing calls
- Pebble dynamic memory allocation has been improved. Your application will now be killed when you try to free() memory twice
- Apps can no longer crash the watch on app exit
- Bluetooth reconnection is more reliable
- Battery monitor is more consistent
- Multiple power reduction improvements
- Documentation improvements
- Clip text instead of truncating when vertical space is inadequate
- Notifications can be cleared via the Notification section in the Settings menu

### Changes for PebbleKit iOS:

- Some improvements to datalogging to help troubleshoot issues

### Changes for PebbleKit Android:

- No changes

### Changes for SDK Tools:

- Allow firmware bundles to be installed with the install command
- Allow SDK location to be overridden by the `PEBBLE_SDK_PATH` environment variable
- Replaced PIL with pypng for taking screenshots
- Fixed extra row always being added to screenshots

### Changes for Examples:

- Removed ToDoList demo from SDK examples

### Changes for Documentation:

- Various documentation fixes and improvements


---


---

# Pebble SDK 2.0.2 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.0.2/

_Release Date: March 18 2014_

This is another minor update to the Pebble SDK and the Pebble firmware.

## What has changed since 2.0.1

Overview:

- Fixes issue that prevented some users from being able to upgrade to 2.0.
- Support for XCode 5.1
- Removed Pillow as dependency for the SDK

## Known bugs and issues

None.

## Detailed list of changes

### Changes for Firmware:

- Fix a bug that could prevent installation fo the firmware

### Changes for PebbleKit iOS:

- No changes.

### Changes for PebbleKit Android:

- No changes.

### Changes for SDK Tools:

- LibPebble upgrade to remove PIL dependency
- replaced PIL with pypng for taking screenshots

### Changes for Examples:

- Update the todolist example to use graphics\_text\_layout\_get\_content\_size instead of graphics\_text\_layout\_get\_max\_used\_size
- Port improvements to simplicity from firmware to examples
- Update quotes app for ready event

### Changes for Documentation:

- Fixed error in API docs for accel
- Fix javascript close URL in the javascript doc


---


---

# Pebble SDK 2.0.1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.0.1/

_Release Date: February 20 2014_

This is a minor update to the Pebble SDK and the Pebble firmware.

## What has changed since 2.0.0

Overview:

- We have re-enabled data logging in the Pebble firmware

## Known bugs and issues

- PebbleKit iOS 2.0.0

## Detailed list of changes

### Changes for Firmware:

- We have re-enabled the data logging APIs.

### Changes for PebbleKit iOS:

- No changes.

### Changes for PebbleKit Android:

- No changes.

### Changes for SDK Tools:

- No changes.

### Changes for Examples:

- Reduce the accel discs step time

### Changes for Documentation:

- Updated documentation on Android intents
- Updated documentation on AppMessage, AppSync, Dictionary, Typlets


---


---

# Pebble SDK 2.0.0 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.0.0/

_Release Date: February 3 2014_

This is the first public release of Pebble SDK 2.0 and Pebble firmware 2.0.

## What has changed since BETA7

Overview:

- We have fixed various crashes in the firmware (this was pre-released as 2.0-RC, 2.0-RC2 and 2.0-RC3)
- We have restored support for direct Bluetooth connection from the computer to the pebble in the `pebble` tool
- PebbleKit iOS now includes armv7s, arm64 and x86\_64 libraries - There is a known bug in PebbleKit iOS 2.0.0 that can cause your application to crash when it is in the background. Please do not use this version to submit an application to Apple.

## Known bugs and issues

- DataLogging disabled

- PebbleKit iOS 2.0.0

### Changes for Firmware:

Changes since 2.0-RC3:

- fix a deadlock when sending datalogging information
- remove the "Your Pebble has reset" message

The changes between 2.0-BETA7 and 2.0-RC3 were:

- fixes a number of crashes
- app no longer gets killed when it cancels an invalid timer
- removes “persist\_raw -9” message
- low battery message always uses the right icon
- fixes crash on watch shutdown
- fixes crash when using accel

### Changes for PebbleKit iOS:

- Updated our version of CocoaLumberJack to fix a crash that could happen when logging in the background
- Updated the build script to actually produce armv7s, arm64 and x86\_64 dynamic libraries
- Improve the datalogging protocol (between PebbleApp and PebbleKit) to be more efficient

### Changes for PebbleKit Android:

No changes.

### Changes for SDK Tools:

- We have restored support for direct Bluetooth connection from the computer to the pebble in the `pebble` tool
- Better handling of timeout errors with the websockets

### Changes for Examples:

No changes.

### Changes for Documentation:

- Add parameter `did_vibrate` to AccelData and explanation.
- Add parameter `timestamp` to AccelData and explanation.


---


---

# Pebble SDK 2.0 BETA7 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.0-BETA7/

_Release Date: January 23 2014_

Pebble SDK 2.0 is still in BETA and is **recommended only** for developers working on new applications for the upcoming Pebble appstore.

## Update Jan 31st: 2.0 Release Candidate 3

We fixed two more crashes. iOS user will automatically get the update. Android users can download it from this site.

Not sending an email to everyone this time because it really is a small changes and we want to spare your inbox before the week-end.

## Update Jan 30th: 2.0 Release Candidate 2

On January 30th, we released a 2.0 Release Candidate version of the firmware with the following changes:

- fixes a number of crashes
- app no longer gets killed when it cancels an invalid timer
- removes “persist\_raw -9” message
- low battery message always uses the right icon
- fixes crash on watch shutdown
- fixes crash when using accel

## Updated Jan 29th: 2.0 Release Candidate

On January 29th, we released a 2.0 Release Candidate version of the firmware with the following changes:

- Fixed numerous crashes
- %Z flag passed to strftime no longer crashes the watch
- Fixed iOS connected but not receiving anything issue
- Firmware will now delete all data logging data on factory reset
- Rate limit logging to prevent apps from crashing app with logging loops
- Fixed issues were buttons become unresponsive
- Fixed gpath getting clipped in some cases
- Fixed accel lockup issue
- Fixed accel not using the right sampling rate
- Added low battery warning
- Cancel snooze timer when alarm is deleted

Please continue using BETA7 versions of the SDK and mobile applications.

## What has changed since BETA6

Overview:

- More random crashes fixed in the firmware
- Seriously improved datalogging on iOS (and some bugfixes on Android)
- Fixed the URL scheme to install Pebble applications. It did not work in Beta6.
- Added support for `getAccountToken()` in PebbleKit JS (iOS only at the moment)
- iOS application and PebbleKit iOS are now 64 bits compatible
- iOS application does not crash on iPhone 4 anymore
- Some breaking changes in PebbleKit iOS: We cannot use NSNumber categories in 64 bit because their size is unknown. We added a new PBNumber class. This class is returned if you use the NSNumber Pebble category.

### Known Problems and limitations

- Android does not include the Pebble appstore yet
- PebbleKit iOS apps may see error messages about parsing firmware in their logs. This will be removed soon and does not impact anything in PebbleKit iOS.

### Changes for Firmware:

- fix bugs with modal windows over fullscreen apps
- fix bugs where action bar buttons could get "stuck"
- reduced the power used by Pebble Steel LEDs
- fix some data logging corruption issues on Pebble
- fix a bug where the time of a notification would not be displayed properly
- adjusted the battery charged thresholds so that Pebble Steel turns green when apps show 100%
- fix a bug where you could get 110% battery
- fix a bug where datalogging session could be incompletely initialized when pushed
- fix a bug that could happen when looking for notifications
- fix a bug where some original Pebbles (ev2\_4) would never hit 100% battery
- fix infinite loop if you push a modal while one is closing
- fix some button problems on Pebble Steel

### Changes for Pebble iOS App:

- added support for 64bits compilation
- fix a bug where 64 bit devices would not display the bluetooth accessory picker
- native login / signup screen
- fix some button sizes to display text properly
- calculate the area of the buttons on the left menu to highlight them dynamically
- data logging: do not print error messages for partially fetched data - unless we are actually done
- fix some bugs around the Bluetooth accessory picker
- better management of the screens stack in onboarding process. allows users to go back.
- do not display icon for watchfaces in the my pebble screen
- fix bug where appstore url-scheme would not work
- add link to terms and conditions
- deal with timeout errors while installing apps
- downloading apps in the Caches directory instead of Documents since that one gets pruned automatically by the system (Fixes pebblekit#39)
- only allow to start dragging the center view if you start dragging from the left edge
- fix crash for iPhone 4 users
- fix bug where datalogging would try to send data to the Pebble app (instead of 3rd party apps)
- lazy loading the web appstore views to improve loading speed
- sort apps alphabetically in the locker
- memory optimization to stay in the background longer
- getAccountToken() now working in JavaScript
- fix a bug where the configuration view was not sometimes not dismissed
- rename the "Done" button of the configuration view to "Cancel"
- send empty string back to the JS if the user cancels the configuration view (as per documentation)
- only show the "notifications not set up" if there's a watch connected
- fix a JS bug where in some conditions the 'showConfiguration' event might be fired before the 'ready' event

### Changes for Pebble Android App:

- Datalogging: if a session contains bad data, just remove it at startup

### Changes for PebbleKit iOS:

- PebbleKit iOS is now 64 bits (armv7s) compatible
- We cannot use NSNumber categories in 64 bit because their size is unknown. We added a new PBNumber class. This class is returned if you use the NSNumber Pebble category.
- Do not start the datalogging server if appUUID is all zeros

### Changes for PebbleKit Android:

No changes.

### Changes for SDK Tools:

No changes.

### Changes for Examples:

- Classio-battery-connection is a watchface
- Onthebutton is a watchface
- Rumbletime is a watchface
- Fuzzy Time is a watchface
- Changed example UUID's to avoid appstore collisions

### Changes for Documentation:

- Add note about datalogging size


---


---

# Pebble SDK 2.0 BETA6 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.0-BETA6/

_Release Date: January 17 2014_

- Pebble SDK 2.0 is currently in BETA and intended for developers only.
- Applications written for Pebble 1.x are not compatible with SDK 2.0
- If a 2.0 version of an application exists, the Pebble mobile applications will automatically install it when when a user upgrades her/his Pebble.

> **IMPORTANT NOTES FOR iOS Users** :
> 
> - You must delete the Pebble app on your phone before installing this new version. It will now be called "Pebble Dev" and not "Pebble.". You must also re-install all of your JavaScript apps after installing this new version.
> 
> - iPhone5S, iPad Air and Retina iPad Mini users will need to manually pair in the **Settings** of the phone.

## What has changed since BETA5

Overview:

- The iOS Application distributed with BETA6 includes the new Pebble appstore
- The firmware fixes a number of hard to reproduce crashes with system timers. This will fix a lot of the "Dangerously rebooting" Pebble crashes.

### Known Problems and limitations

- `getAccountToken()` (in PebbleKit JS) is not working yet. It currently returns a random string. In an upcoming update (before 2.0) it will return a unique token linked to the Pebble user account. This is tied with appstore functionnalities and not available yet in this beta build.
- The bugs that were reported on datalogging-iOS on BETA5 are not fixed yet in this release

### Changes for Firmware:

- Rework the system timer to fix all timer related crashes
- Add support for Pebble Steel LED to show charging status
- Round rather than floor the battery charge percentage
- Reverted timings for stm32 for 64MHz system clock based on stable 16Hz SPI clock. Fixes display flicker at 30Hz, as well as saving power at the lower system clock (80-\>64) and sleeping more often due to faster display updates.
- Fix a crash when canceling the bluetooth pairing dialog
- Fix a bug where pushing a window in a window\_unload callback would cause a crash
- Export AccelData structure in the API doc
- Vibrate when an app or watchface is installed
- Fix a bug where the phone modal window would not update properly
- Fix the light threshold for Pebble Steel

### Changes for Pebble iOS App:

- Added the Pebble appstore
- Added support for In-App Notifications
- Add support for migrating 1.x apps into 2.0 apps
- Fix a bug where the iOS app could crash when you switch away from a JavaScript app that has an ongoing network connection
- PebbleKit JS iOS: sendAppMessage() now returns a transaction id

### Changes for Pebble Android App:

- No changes.

### Changes for PebbleKit iOS:

- add isNewer convenience call to PBWatch+Version
- move NSJSONSerialization helper to PebbleVendor
- add isEqualVersionOnly to just compare version number components, ignoring timestamp & hash

### Changes for PebbleKit Android:

- No changes.

### Changes for SDK Tools:

- Fix spelling in an error message (s/Insure/Ensure/)

### Changes for Examples:

- No changes.

### Changes for Documentation:

- Fix a 404 on the pebble tool link in the JS guide
- Fix the persistence guide to reflect the new standardized parameters orders
- Fix a typo in the title of the UI framework guide
- Added designer resources in the UX design chapter


---


---

# Pebble SDK 2.0 BETA5 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.0-BETA5/

_Release Date: January 10 2014_

- Pebble SDK 2.0 is currently in BETA and intended for developers only.
- Applications written for Pebble 1.x are not compatible with SDK 2.0
- If a 2.0 version of an application exists, the Pebble mobile applications will automatically install it when when a user upgrades her/his Pebble.

**You can start uploading your application to the Pebble appstore TODAY - [Please do so](https://developer.repebble.com/dashboard)!**

## What has changed since BETA4

Overview:

- Fixed Android datalogging bugs where data would get duplicated
- Merged datalogging fixes for iOS that were supposed to be in BETA4 (sorry)
- Added an end of session message on Android datalogging
- Fixed accelerometer bugs where the accelerometer would stop sending data
- Changed the animation when switching from one watchface to the next ...
- Changed the battery API to return values going up to 100%

### Known Problems and limitations

- **Accelerometer locking up** : Although we have fixed several bugs around the accelerometer, we have noticed a few instance of the accelerometer locking up and the accel callback not being called anymore. If you see this happen again, please use the "Contact Support" button to send us logs. Make sure you change the subject to "Accelerometer lockup". Thank you very much!

- `getAccountToken()` (in PebbleKit JS) is not working yet. It currently returns a random string. In an upcoming update (before 2.0) it will return a unique token linked to the Pebble user account. This is tied with appstore functionnalities and not available yet in this beta build.

- Some crash due to internal timers and deadlock conditions are still being investigated.

- This version will reset your persistent storage when you install it

### Changes for Firmware:

- Added a script in the SDK to help analyze app memory usage (analyze\_static\_memory\_usage)
- Changed the animation between watchfaces
- Fix various composition bugs during animations
- Several fix to the Pebble filesystem to fix problems occuring in persistent storage and datalogging
- Add `bitmap_layer_get_bitmap()`
- s/1 minutes/1 minute/ in the alarm app
- Do not crash when loading a font from a NULL resource (can happen when memory is tight!)
- Ignore buttons while animating from one window to another
- Fix the back button in the getting started
- Fix simplicity to show the time immediately
- Fix sliding text to animate the time in immediately
- Change simplicity to load the fonts as system fonts
- Invert modal window status bar icons
- Reworked `gpath_draw_filled()` to use less memory and use heap instead of stack
- Improve persistent storage behaviour under tight memory
- Enforce file size limits
- Improve number of sectors of the filesystem
- Fix a bug where in some condition going up and down after installing a watchface would not return to it
- Fix a bug where `text_layer_get_content_size()` could return values that caused the text to be truncated
- Do not crash in `gpath_draw_filled()` if called with 0 points
- Added event service unsubscribe for app\_focus\_event (fixes a crash for Glance and Upright)
- Changed the battery API to return values going up to 100%

### Changes for Pebble iOS App:

- Fixes to datalogging to avoid duplicated data and iOS app getting stuck

### Changes for Pebble Android App:

- Added an intent sent when a data logging session is finished
- Fix a problem where JavaScript would not start on android 4.0
- Fix some bluetooth scanning bugs that could cause timeouts or pebbles not detected
- Improved bluetooth pairing screens for various Android versions

### Changes for PebbleKit iOS:

- Fix some threading/deadlock bugs

### Changes for PebbleKit Android:

- Do not retransmit same datalogging blocks more than once
- Add a callback when the datalogging session is finished

### Changes for SDK Tools:

- Added command `pebble analyze-size` to dump sections and symbol sizes
- Increase timeout of the wsclient (could be triggered when installing firmware)
- Added `--simple` option to `pebble new-project` to create a minimalist app
- Updated to websocket-client 1.12 and removed dependency to io\_sock

### Changes for Examples:

- Update classio-battery-connection example to peek() the bluetooth connection status at startup

### Changes for Documentation:

- Updated JS configuration example
- Added link to the pebble-hacks/configurable project in the JS doc
- Removed reference to the 1Hz acc sampling rate (RIP)
- Added an example use of the `pebble install` command in the example page
- Updated the `app_focus_subscribe` documentation in the event guide
- Added a note in the datalogging guide to mention it's not a realtime system
- Added doc for `only_shown_on_communication` in the anatomy of a pebble app chapter
- Added that you can call `app_message_outbox_begin` in `outbox_sent` and `outbox_failed` now
- Fixed formatting of the appinfo.json example in the anatomy of a pebble app chapter


---


---

# Pebble SDK 2.0 BETA4 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.0-BETA4/

_Release Date: December 23 2013_

- Pebble SDK 2.0 is currently in BETA and intended for developers only.
- SDK 2.0 will be released early next year as an over-the-air update to all Pebble users.
- Applications written for Pebble 1.x are not compatible with SDK 2.0
- If a 2.0 version of an application exists, the Pebble mobile applications will automatically install it when when a user upgrades her/his Pebble.

**You can start uploading your application to the Pebble appstore TODAY - [Please do so](https://developer.repebble.com/dashboard)!**

## What has changed since BETA3

Overview:

- Fixed a problem where the iOS app would get killed after a few minutes in the background
- Lots of Data Logging fixes on the firmware and on Android
- Added timestamps on accelerometer samples
- Improved error handling for PebbleKit JS apps on iOS and Android

### Firmware

- Developers of apps can now register single and multi click handlers on the back button
- Holding down the back button for 1.5s will force quit an existing app
- Fixed bugs and optimize the filesystem: faster persist times, less problems with persistent storage, fix a bunch of rather complex problems where the recovery firmware could be damaged
- Fixed scroll offset bug when displaying notifications
- Dismiss missed call notfication after 180s
- Fixed a bug where unicode characters were not supported in appinfo.json
- Changed graphics\_text\_layout\_get\_max\_used\_size() to _not_ require a graphic context
- Fixed a few more bluetooth bugs
- Fixed a bug where Pebble could crash when you delete the last alarm
- Fixed memory read exception that can occur when using a malloc-ed appsync buffer
- Save notifications to storage during do not disturb
- Document AccelAxisType in API Documentation
- Fixed Music UI problems
- Automatically center on screen a selected cell in a SimpleMenuLayer
- Fixed bug where snprintf could crash the watch
- Display an error message if a 2.0 pebble is connected to a 1.x mobile app
- Fixed a bug where calling atoi() would crash an app
- Many DataLogging improvements and fixes based on new unit tests
- Display an alert on Pebble when we reset due to a system crash
- Ignore NULL pointer passed to text\_layer\_destroy()
- Limit the number of datalogging sessions to 20
- Fixed a race condition that occurs when you set the sampling rate immediately after subscribing to the accel service
- Keep persistent storage intact when upgrading an application
- Added timestamps on accelerometer samples and a flag indicating if the watch was vibrating at the time of the sample
- Fixed a bug where psleep could crash pebble
- Fixed a bug where text\_layer could add ellipsis to the wrong line

### iOS App

- Fixed a bug where the iOS app would get killed in the background after just a few minutes
- Show a local notification if a developer is connected but the app is about to get killed
- PebbleKit JS: Fixed a bug where apps could not access localStorage with the array syntax
- PebbleKit JS: Fixed a bug where a space in an URL opened with XmlHTTPRequest could crash the iOS app
- PebbleKit JS: Fixed a bug where sending a byte array with 0xff in it would send 0x00 instead

### Android App

- PebbleKit JS: Fixed a bug where a byte array would not be sent properly for named keys
- Use new Android KitKat (4.4) APIs to do pairing on 4.4
- PebbleKit JS: Do not send ack for ack/nack messages
- Fixed Android crashing with OutOfMemory error when using Data Logging
- Fixed Android Data Logging of byte array that was not working

### PebbleKit iOS

- Do not ack ACKs...

### PebbleKit Android

- No changes

### SDK Tools

- Added support to libpebble to trigger reboot to recovery firmware
- Added support for computers where python2 and python3 co-exist
- Fixed an exception when receiving APP\_LOG with extended characters
- Fixed a bug where unicode characters were not supported in characterRegex field of `appinfo.json`
- Fixed 30 second delay that can occur when building pebble apps on Ubuntu when there is no internet access
- Added Pillow python dependency: needed for the screenshot functionality
- Detect PIL/Pillow conflict and suggest a fix to the user

### Examples

- Added a License to the examples


---


---

# Pebble SDK 2.0 BETA3 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.0-BETA3/

_Release Date: December 12 2013_

- Pebble SDK 2.0 is currently in BETA and intended for developers only.
- SDK 2.0 will be released later this year as an over-the-air update to all Pebble users.
- Applications written for Pebble 1.x are not compatible with SDK 2.0
- If a 2.0 version of an application exists, the Pebble mobile applications will automatically install it when when a user upgrades her/his Pebble.

## What has changed since BETA2

Overview:

- The Android app fixes a large number of JS-related bugs.
- The Android app fixes a bug where all messages sent to android would be automatically acknowledged. Your application should acknowledge app messages.
- Some new user features in the firmware: Notification settings (with Do Not Disturb), better Alarms
- Lots of small UI and stability fixes in Pebble.

Known problems and bugs:

### Firmware

- added a Notification menu in the Settings to disable Notifications and configure a DoNotDisturb time frame
- much better Alarm app with a nicer UI, snooze support, disabled alarms support
- fix bugs where incoming calls could cause the vibration to stay on continuously
- fix a rare condition where the accelerometer would crash if an interrupt comes too late or the accelerometer sent 0 samples
- fix accelerometer behaviour when only 1 sample is requested: only send one sample (instead of 2)
- fix a bug where an iOS device could disconnect just 1-2 seconds after connecting
- automatically reconnect when user leaves Airplane Mode
- show (in settings) that vibrations are disabled when Pebble is plugged
- improved the set date/time UI to use the new DateTime UI (as in Alarms)
- adjust the framebuffer offset for modal window transitions
- reduced BLE connection interval
- log more information when an application crashes
- do not crash if an app\_message section is re-opened - display warning instead
- fix a bug which caused firmware updates to fail under some conditions (mostly android)
- appsync will only update a dictionary if it has enough memory to do so (instead of finding out half-way that it does not have enough memory)
- always return to the launcher after an app crash (to avoid a crash loop on a watchface)
- \*\_destroy() will accept NULL pointers without errors
- always go back to the top of the menu when launching the menu from a watchface (to make "blind" navigation easier)
- fix a bug where an actionbar button would still be "pressed"
- show Bluetooth Name on getting started screen
- automatically delete old apps that are not compatible with this firmware version
- accelerate scrolling on the menu
- use modal window icon in the status bar as long as the modal window is displayed
- Export dict\_size so external developers don't have to do pointer math :)
- fix a bug where scrolling in a long list of notifications could cause the display to "bounce"
- fix a bug where lots of app logging messages could overflow the system task queue and kill app message
- API documentation completely reviewed and updated
- missed call modal views will timeout after 180s
- force quit app when the back button is held for 2 seconds
- menu\_cell\_basic\_draw() now automatically center the text in the cell. If you do not want a subtitle, pass NULL (otherwise, space will be reserved for the subtitle).
- fixed some bluetooth settings to avoid duplicated messages (could cause screenshot to go over 100%, duplicated log entries, firmware upgrade to fail, etc)
- `peek()`ing the accelerometer is not allowed anymore when you have also subscribed to receive updates
- fix a bug where the accelerometer would get stuck after a few hours

### iOS App

- fix a bug where datalogging could dump messages to another phone on your local network
- fix a bug where datalogging would get into a deadlock
- fix a bug where the developer connection would appear active but would be closed

### Android App

- fix a number of cases where a JS app would not be launched
- fix bug where clicking the configure icon would not open the configuration view of an app
- fix a bug which caused every AppMessage sent to Android to be acknowledged by the system
- Select the Google Play Music App as the default music player
- fix support email to use the Pebble bluetooth name instead of the last four digits of the serial
- if there is an error when uploading an app, do not dismiss the update screen right away
- do not dump large logs if stats json is not found
- check for firmware update when foregrounded
- fix bug where a canceled app install would be reported as completed
- fix bug where an install would fail silently because the resources could not be loaded
- display specific error message when a user tries to install a 2.0 app on a 1.x Pebble
- fix a bug where the android app would display error message "Could not update" while looking for updates in the background

### PebbleKit iOS

- allow one iOS application to exchange messages with several Pebble apps (with different UUIDs)
- fix a crash trying to parse invalid firmware version
- add CocoaPods support (see pebblekit-ios readme for more info)
- enabled "all warnings" and fixed errors

### PebbleKit Android

No changes.

### SDK Tools

- added support to upload any bundle (including firmware)
- added test to detect missing tools
- better implementation of the --debug flag
- fix bug where tools would fail when installed in a folder with a space in it
- fix bug where tools would fail on project with a space in the name
- some 1.x to 2.x conversion bugs fixed
- automatically re-enable applog when the watch reconnects

### Examples

- fix crashing bugs in 91Dub


---


---

# Pebble SDK 2.0 BETA2 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.0-BETA2/

_Release Date: November 14 2013_

- Pebble SDK 2.0 is currently in BETA and intended for developers only.
- SDK 2.0 will be released later this year as an over-the-air update to all Pebble users.
- Applications written for Pebble 1.x are not compatible with SDK 2.0

## What has changed since BETA1

Overview:

- We have included ANCS in 2.0 - iOS users will get all notifications
- We have added a screenshot tool
- We have increased the AppMessage buffer size for PebbleKit JS Apps
- We have changed a few firmware APIs to always pass parameter in this order: (buffer, size)
- We have fixed many bugs

Known problems and bugs:

- We are still working actively on improving datalogging on iOS and Android. If you wish to use this framework, please get in touch with us and tell us about your experience.
- JavaScript apps on Android will only run if the phone is turned on and the Pebble app running (the easiest way to check this is to bring it to the foreground). This will be fixed soon.

- If you downloaded the SDK before 5pm PST on 2013-11-14, your API documentation is probably broken. We have fixed this and pushed a new release without updating the version number because there are absolutely no changes (except the doc is now there ;).

### Firmware

- Added support for ANCS
- Fix UI bug when getting phone calls
- Improved address book lookups when getting phone calls
- Changed the behaviour when an app is closed from PebbleKit: return to the last running app or watchface (instead of the launcher)
- Show malloc and free in the generated documentation
- Fix doc for AccelAxisType
- Do not animation a window disappearing if the window was pushed without animation
- Add `GCornersRight` in the documentation of `GCornerMask`
- Document `GTextOverflowMode`
- Document the return value of the `persist_*` functions
- Document `AppTimerCallback`
- When exiting an app, all unload handlers will be called for loaded windows
- Changed the order of parameters for `persist_read_data()`, `persist_read_string()`, `persist_write_data()`, `dict_calc_buffer_size()`, `dict_serialize_tuplets_to_buffer_with_iter()`: always ask for the pointer first and then the count or size
- Fix bug where the status bar would not be displayed properly
- Enabled Accelerometer high resolution output
- Automatically reset the accelerometer when app exits
- Removed the 1Hz accelerometer settings because it breaks the shake to backlight - Use peek() instead if you only need one sample per second.
- Updated the guaranteed minimum buffer sizes for appmessage. They are in fact 124 / 636.
- Fix bug where appLaunch commands would not be ACK'd
- Increased AppMessage buffer sizes for JavaScript apps: they get 2k in and out.

### iOS App

- Fixed several dataLogging bugs
- Fixed most common crashes reported by TestFlight

### Android App

- Fixed several dataLogging bugs
- Fixed most common crashes reported by TestFlight

### PebbleKit iOS

- DataLogging apps do not need to include an `appInfo.json` file anymore
- Use `setAppUUID` to give the UUID of the app you want to talk to

### PebbleKit Android

- Add `getWatchFWVersion()` to get a `FirmwareVersionInfo` object
- Add `isDataLoggingSupported`

### SDK Tools

- Added a `screenshot` command to the `pebble` tool
- Revert the change in the tool where we would enforce a specific range of uuids
- Improved error messages when the tools cannot be found
- Do not truncate log messages coming from the JavaScript console
- Only log app\_log (and not system log) by default. Use `--verbose` to get all the logs.

### Examples

- Fix a bug in the dataspooling demo where sealions and pelicans got mixed up
- Fix PebbleKit Examples for the new `setAppUUID` style
- Fix examples to use the new parameter orders for `persist` functions


---


---

# Pebble SDK 2.0 BETA1 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.0-BETA1/

_Release Date: November 6 2013_

- Pebble SDK 2.0 is currently in BETA and intended for developers only.
- SDK 2.0 will be released later this year as an over-the-air update to all Pebble users.
- Applications written for Pebble 1.x are not compatible with SDK 2.0
- ANCS Notifications (aka BLE notifications) are not supported for iOS users in this version

Updates:

- 2013 11 07: Added a firmware for watch with serial number starting with a 'Q' (aka hardware 1.5)

## What has changed since BETA0

### User Bug Fixes and Feature Enhancements

- Fixed crashing bugs on the iOS app. Users should experience improved stability.
- New iOS users no longer need to manage access to their address book in order to see Caller ID on their Pebble.
- The iOS app does not overflow the banner bar (at the top of the screen) on iOS7
- The Pebble now can show \>80 unread notifications, up from 8 previously.
- Backlight is triggered on a tap from any of the 6 axes of the watch
- Android app stability has been improved
- On Android, switching orientation while updating firmware does not stop the firmware update
- The music app now stays open rather than switching back to the menu after 1 minute

### Known User Issues

- The status indication button in the main screen sometimes repeatedly throbs green then red, repeatedly.
- (iOS7 users, iPhone4S and higher) If you select "Enable Notifications" and select the Cancel button in the system alert that comes up, it can take up to 30 seconds for the iOS app to allow selection of "Enable Notifications" again. As a workaround, if you launched this screen from the Status screen, you can hit the up arrow, then the red "Not receiving notifications" button, and retry enabling notifications again.
- In certain conditions if you enable and disable Airplane mode on your Pebble, you may need to restart the Pebble iOS app completely in order to re-enable notifications again
- On Android, you may need to restart the Pebble app after installing a new version of a JavaScript app to ensure that your changes are successfully loaded.
- On Android, use of HTML5 local storage does not guarantee data will be saved across sessions.
- Duplicate APP\_LOG messages can be received while using the pebble tool; these are intermittent and developers should use timestamps to identify duplicates
- If there is not enough app heap remaining, some essential functions that allocate on that heap will fail, such as system fonts or persistent storage
- The iOS app can sometimes crash when opening a PBW file if it is not already running

### Developer Bug Fixes and Enhancements (Major Feature Enhancements are covered in the SDK)

- Apps now only need one Pebble specific header, pebble.h
- Exiting an app showing no windows will now not crash the Pebble
- Pebble will not crash when cancelling an already cancelled timer
- Pebble will not crash when cancelling an unregistered timer
- Holding the up or down buttons now cause repeated clicks in menus
- Changed the default stroke color to Black instead of White, as the default background color is White
- Apps now cannot overwrite the system memory, and will be terminated if they attempt to
- Int type changes on many APIs to ensure future compatability
- User data can be attached to a window
- The pebble tool displays an error message if you try to install an application that is not compatible with the target firmware
- The menu icon resource is displayed even if it is not the first resource
- Libpebble times out if no apps are installed
- The valid range for UUIDs has changed - see the developer documentation
- The Android app now installs bundles in Gmail attachments
- System fonts now show capital W, Q and O
- `pebble Install`` will now install even if the Android app is left in the “Update” screen
- Apps will not crash if a text layer is not large enough to hold the requested text
- `pebble install --logs` proceeds to tail logs even when install fails
- Apps will not crash when popping/removing already popped/removed windows from the stack


---


---

# Pebble SDK 2.0 BETA0 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.0-BETA0/

_Release Date: November 1 2013_

This version is a preview of what will be publicly released soon as a BETA. This means that it is the last time we introduce large changes to the APIs, they will be much more stable in the future.

It includes some last significant changes that will impact every application.

- We have changed the format of the `wscript` file. **You must update your wscript file.** The easiest way to do this is to generate a new project with `pebble new-project` and use the generated `wscript`.
- Header files `pebble_os.h`, `pebble_app.h` and `pebble_fonts.h` are replaced by `pebble.h`
- `click_config_provider()` signature has changed and instead of filling a struct, you call `window_*_click_subscribe`. Please refer to the Migration Guide.
- On AppMessage: 
  - We have changed the signature of most AppMessage functions. Please refer to the Migration Guide.
  - We have added functions to query the size of the AppMessage buffers. They still return the same value that in previous versions ... for now.
- We have added a [Mobile Developer Guide](https://developer.repebble.com/guides/communication.md) covering PebbleKit iOS and Android. Please take a look at them, they should answer lots of questions.
- [PebbleKit Android Documentation](https://developer.repebble.com/guides/communication/using-pebblekit-android.md) is now available on the website and in the SDK `Documentation` folder.
- We have done a lot of work on PebbleKit JavaScript: 
  - The [documentation](https://developer.repebble.com/guides/communication/using-pebblekit-js.md) describes the new model for loading and stopping JavaScript apps. You should take a look.
  - On Android only (for now) apps will automatically start when they get a message from Pebble.
  - On Android only (for now) you can use the gear icon to open a configuration window on the phone.
  - You can now call `Pebble.addEventListener` instead of `PebbleEventListener.addEventListener`
- DataLogging is now supported on Android, iOS6 and iOS7

- And of course we have fixed a large quantities of bugs.

This is a private release under NDA.


---


---

# Pebble SDK 2.0 DP3 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.0-DP3/

_Release Date: October 21 2013_

This version brings some major improvements and a lot of bugfixes. In a nutshell, the big changes are:

- PebbleKit JavaScript now supports geolocation on all platforms
- Pebble supports the ANCS protocol. See details below.

This is a private release under NDA.

### Pebble and ANCS

Pebble has been working on integrating Bluetooth Low Energy (BLE) technology into our upcoming software releases. The initial goal for this work is to greatly enhance the notification experience between a Pebble and a BLE-capable iOS7 device (the iPhone4S and later) - this leverages the "ANCS" notification feature of iOS7. A requirement for the public release of BLE-capable Pebble SW is that it will not change the Android experience. We will work on enhancing the BLE experience specifically for Android users in future SW releases.

If you wish to help Pebble test BLE and ANCS, please read this carefully, this is pre-release software and there are still areas of the experience we are actively enhancing. We greatly appreciate your help in testing these important features :-)

Pebble SDK DP3 (and up) include BLEs capabilities. Download the firmware and mobile apps as instructed in the installation instructions. You do not need anything else.

To configure ANCS and BLE:

- If you already had email configured in the iOS Pebble app, go into the Pebble app and turn that OFF. With ANCS, email notifications will automatically mirror the notifications that show up on your phone.
- The first time you set this up (after you install BLE/ANCS firmware) you will need to pair your phone with the watch to make the BTLE connection. 
  - On the watch, go into the "Settings" view, and select "Bluetooth".
  - On your iOS7 iPhone go into the "Settings" app, select "Bluetooth".
  - You should see an entry called "Pebble-LExxxx" where xxxx is the 4 digit code that is shown at the top of the Pebble's Bluetooth screen. Select that entry, and confirm pairing.
- Ensure that BOTH traditional Bluetooth and BLE are paired. You will not be able to perform all of the functions (such as handling phone calls) if the Bluetooth-Classic connection is not working.
- We are actively working on enhancements to pairing, so this process will change as we near public release.

Known issues:

- Only pairing from iOS BT Settings works for now. In-Pebble-app pairing is still TODO.
- If you have a red bar "Notifications require additional setup" in your iOS app, this will not disappear when LE is paired / ANCS is activated. You can safely ignore it.
- Gmail/IMAP in Pebble app + ANCS = Duplicate emails. We recommend turning off email accounts from the Pebble iOS app.
- "Forget" from the watch's BT settings menu doesn't work as expected. iDevice immediately reconnects again.
- All notifications have same icon
- Max message length is shorter than Bluetooth Classic.
- Impact on battery life: we are actively characterizing and working on this, but it is currently less than Bluetooth-Classic only.

Please report any bugs by email to: [ancsbug@getpebble.com](mailto:ancsbug@getpebble.com)!

**Remember, this release is under NDA. Please do not share word of this new feature. Thanks a lot!**

### Known problems and bugs

- Data Logging still does not work on iOS7
- On iOS, to try the "openURL()" function, you must first click the "Details Indicator" button on the table view that lists the JavaScript process
- On Android, to upgrade an existing JavaScript app, you must first kill it in the "JS App Processes" view (look for the Skull And Bones button)
- On some Android phones running 4.1, we have encountered a situation where location services were not working. This problem and the appropriate fix is described by Google [in this forum post](http://productforums.google.com/forum/#!msg/mobile/LEPcl9e3dYE/3LZEhiWACigJ).

### Pebble Firmware

- Fix a bug where Pebble would keep vibrating after answering a call

### Pebble SDK

- Fix a bug which caused all apps to share the same persistent storage file

### PebbleKit iOS/Android

- Removed some deprecated/private APIs call from PebbleKit-iOS
- Update PebbleKit-iOS project files to Xcode 5
- Fix PebbleKit Android build - moved libraries to libs/

### PebbleKit JavaScript

- Getting current location now works on iOS and Android. It is also possible to watch the current position and be notified when it changes.
- Fixed a bug on iOS where sending multiple digits number would not work
- Fixed a bug with the 2.1 release on Android where it would be impossible to use AppMessage (with PebbleKit JS)
- Receiving byte arrays now also works on iOS
- Added Pebble.getAccountToken() to get a unique token for the current user account (Note: this is not documented yet.)

### pebble tool

- Do not return 0 if something bad happened
- Display the footprint of the app in RAM and the available heap space

### Pebble iOS Application

- Fixed a UI bug on iOS7 when deleting an app
- Fixed the Developer Mode UI on iOS7

#### 2013 10 25 - 2.0-DP3.1

We have release a 3.1 update for the iOS application which should fix the most common crash for the app.

### Pebble Android application

- Fixed a bug where the Android app would continuously try to connect to the Pebble even after disconnecting/unpairing
- Fixed a bug where Facebook notifications would have duplicated content in the name field and the main field
- Automatically start an app after installation
- Fixed a bug where it would be impossible to skip the onboarding process
- Fixed a bug where switching the device orientation during firmware upgrade would cause the upgrade to start again

### Pebble SDK Examples

- Fixed a crash in dropzone
- Improved the weatherjs example to use geolocation and display the name of the city
- Added a very cool arcade game to demonstrate use of persistent storage (watchapps/pebble\_arcade)

### Documentation

- Simplified installation instructions for Linux
- Fixed a lot of broken links
- Added a chapter on iOS whitelisting
- Added a chapter on fonts
- Reworked most of the developer guides


---


---

# Pebble SDK 2.0 DP2 - Changelog

Source: https://developer.repebble.com/sdk/changelogs/2.0-DP2/

_Release Date: September 24 2013_

> 2.0 DP2.1
> 
> We do not like making releases twice a week but we really wanted to fix the iOS/PebbleKit JS bug and so here it is. PebbleKit JS can now receive message on iOS and on Android. You only need to update your SDK for this to work. We will not release new versions of the mobile apps.
> 
> The rest of the DP2 release notice below still applies.

### Known problems and bugs

- Data Logging does not work on iOS7
- The watch can run out of memory if the applications do not release the memory properly
- On iOS, PebbleKit JS can not receive app messages (fixed in the DP2.1 release)

### In a nutshell

- The format of applications has changed. Every application now requires an `appinfo.json` file in its base directory. This file contains the UUID, name and resources of the application. For PebbleKit JS apps, it may also contain the keys used for app\_message communication.
- The `pb-sdk` tool is gone. It is replaced by the `pebble` command line.
- Instead of having the phone connect to the developer box, the developer tools will connect to the mobile application. When you turn on developer mode on your phone, it will display the IP address that you should use to connect to the phone. You can set a `PEBBLE_PHONE` environment variable to avoid retyping this all the time.
- Fixed most blocking bugs reported on Developer Preview 1 (details below)
- The Developer Guide has been completely rewritten and also includes a migration guide.

### Pebble Firmware

- Fixed a bug where launching an application through the bluetooth protocol would cause the app to be re-launched if it was already running.
- Added support for the middle button in the Golf app. This will send a message that is received by PebbleKit on iOS and Android.
- Tap event is now disabled during a vibration (to avoid triggering the event)
- Bumped firmware version and added tests to make sure that old apps will not run on the new firmware and vice-versa
- Fixed various issue with firmware updates
- AppLog does not need to be enabled manually anymore. It is automatically enabled by the `pebble` tool.

### Pebble SDK

- Finalized conversion to new dynamic memory model: all \_init functions have been replaced by \_create() equivalent that return a pointer to a newly allocated and initialized structure (gbitmap\_init functions, gpath\_init, property\_animation\_init and app\_sync\_init have been updated to the new style)
- Trigger a battery event when the percentage of battery charge changes (will trigger every 2%)
- Data Spooling now takes a `void*` pointer (to avoid useless casting in developer code)
- Data spooling session ids are now random
- persist\_read\_int now returns 0 if the key does not exist (as per documentation)
- Global static variables were not initialized properly
- Fix a dataspooling bug where sometimes the close message did not contain the correct session id
- Added a bluetooth\_connection\_service\_peek() function
- Export atol/atoi functions
- Export app\_comm\_get\_sniff\_interval
- As a developer, I can call the atan()/atan2() function to compute an arc-tangent
- Renamed DataSpooling into DataLogging
- Defined a new Design Pattern to subclass layers and included an example based on the famous Progress Bar layer (`watchapps/feature_layer_data`)

### PebbleKit iOS/Android

- Redesigned completely the Android API for Data Logging (ex data spooling)

### PebbleKit JavaScript

- Fixed a bug where only single digit integers would be passed as integers
- On Android, the apps are now available in the "Webapps" menu
- On iOS and Android, applications will keep on running once they are started (but they do not start automatically yet)
- On iOS, you need to tap the appname to run it.
- On iOS, to allow for `openURL` to work, you need to open the javascript console first
- On iOS and Android, javascript `console.log` are sent over the developer connection (available with `pebble logs`)
- You can now send array of bytes by passing an array of integers to `sendAppMessage()`
- The keys in the appinfo.json file is now optional and you can use integers in strings as keys
- If a received message as a key that is not listed in the `appKeys` block, the integer will be converted to a string
- A bug where the navigation stack could be corrupted when calling `openURL` is fixed

### pb-sdk

- Renamed pb-sdk into pebble
- Added a --version option
- Added a command to clean current project
- Added an example of using APPLOG in the default generated project
- Return meaningful error codes to the shell
- Fixed a bug where `pb-sdk list` would fail if no apps are installed
- Added a --javascript option to `pb-sdk new-project` to create a template of JS code and automatically generate the appinfo.json
- Automatically detect old projects, refuse to build and offer the option to update the project
- Added `convert-project` command to update old projects to the new style (note: this will not update the source code)
- Added clean error message if a resource is missing

### iOS Application

- The developer preview iOS application will automatically offer new version of the beta firmware
- Added support for middle button in golf app
- Some iOS7 fixes
- Switched to TestFlight for distribution and crash reports

### Android Application

- The developer preview Android application will automatically offer new version of the beta firmware
- Added support for middle button in golf app
- Switched to TestFlight for distribution and crash reports

### Pebble SDK Examples

- Added an example for the persistent storage APIs
- Fixed all the iOS examples to build out of the box
- Reworked the Ocean Data Survey example


---


---

# Pebble Draw Command File Format

Source: https://developer.repebble.com/guides/app-resources/pdc-format/

Pebble [`Draw Commands`](https://developer.repebble.com/docs/c/Graphics/Draw_Commands.md "Draw Commands") (PDCs) are vector image files that consist of a binary resource containing the instructions for each stroke, fill, etc. that makes up the image. The byte format of all these components are described in tabular form below.

> **Important** : All fields are in the little-endian format!

An example implementation with some [usage limitations](https://developer.repebble.com/tutorials/advanced/vector-animations.md#creating-compatible-files) can be seen in [`svg2pdc.py`](https://github.com/pebble-examples/cards-example/blob/master/tools/svg2pdc.py).

## Component Types

A PDC binary file consists of the following key components, in ascending order of abstraction:

- [Draw Command](#pebble-draw-command) - an instruction for a single line or path to be drawn.

- [Draw Command List](#pebble-draw-command-list) - a set of Draw Commands that make up a shape.

- [Draw Command Frame](#pebble-draw-command-frame) - a Draw Command List with configurable duration making up one animation frame. Many of these are used in a Draw Command Sequence.

- [Draw Command Image](#pebble-draw-command-image) - A single vector image.

- [Draw Command Sequence](#pebble-draw-command-sequence) - A set of Draw Command Frames that make up an animated sequence of vector images.

## Versions

| PDC Format Version | Implemented |
| --- | --- |
| 1 | Firmware 3.0 |

## File Format Components

### Point

| Field | Offset (bytes) | Size (bytes) | Description |
| --- | --- | --- | --- |
| X | 0 | 2 | X axis coordinate. Has one of two formats depending on the Draw Command type (see below):  
  
Path/Circle type: signed integer.   
Precise path type: 13.3 fixed point. |
| Y | 2 | 2 | Y axis coordinate. Has one of two formats depending on the Draw Command type (see below):  
  
Path/Circle type: signed integer.   
Precise path type: 13.3 fixed point. |

### View Box

| Field | Offset (bytes) | Size (bytes) | Description |
| --- | --- | --- | --- |
| Width | 0 | 2 | Width of the view box (signed integer). |
| Height | 2 | 2 | Height of the view box (signed integer). |

### Pebble Draw Command

| Field | Offset (bytes) | Size (bytes) | Description |
| --- | --- | --- | --- |
| Type | 0 | 1 | Draw command type. Possible values are:   
  
`0` - Invalid   
`1` - Path  
`2` - Circle  
`3` - Precise path |
| Flags | 1 | 1 | Bit 0: Hidden (Draw Command should not be drawn).   
 Bits 1-7: Reserved. |
| Stroke color | 2 | 1 | Pebble color (integer). |
| Stroke width | 3 | 1 | Stroke width (unsigned integer). |
| Fill color | 4 | 1 | Pebble color (integer). |
| Path open/radius | 5 | 2 | Path/Precise path type: Bit 0 indicates whether or not the path is drawn open (`1`) or closed (`0`).  
Circle type: radius of the circle. |
| Number of points | 7 | 2 | Number of points (n) in the point array. See below. |
| Point array | 9 | n x 4 | The number of points (n) points. |

### Pebble Draw Command List

| Field | Offset (bytes) | Size (bytes) | Description |
| --- | --- | --- | --- |
| Number of commands | 0 | 2 | Number of Draw Commands in this Draw Command List. (`0` is invalid). |
| Draw Command array | 2 | n x size of Draw Command | List of Draw Commands in the format [specified above](#pebble-draw-command). |

### Pebble Draw Command Frame

| Field | Offset (bytes) | Size (bytes) | Description |
| --- | --- | --- | --- |
| Duration | 0 | 2 | Duration of the frame in milliseconds. If `0`, the frame will not be shown at all (unless it is the last frame in a sequence). |
| Command list | 2 | Size of Draw Command List | Pebble Draw Command List in the format [specified above](#pebble-draw-command-list). |

### Pebble Draw Command Image

| Field | Offset (bytes) | Size (bytes) | Description |
| --- | --- | --- | --- |
| Version | 8 | 1 | File version. |
| Reserved | 9 | 1 | Reserved field. Must be `0`. |
| [View box](#view-box) | 10 | 4 | Bounding box of the image. All Draw Commands are drawn relative to the top left corner of the view box. |
| Command list | 14 | Size of Draw Command List | Pebble Draw Command List in the format [specified above](#pebble-draw-command-list). |

### Pebble Draw Command Sequence

| Field | Offset (bytes) | Size (bytes) | Description |
| --- | --- | --- | --- |
| Version | 8 | 1 | File version. |
| Reserved | 9 | 1 | Reserved field. Must be `0`. |
| [View box](#view-box) | 10 | 4 | Bounding box of the sequence. All Draw Commands are drawn relative to the top left corner of the view box. |
| Play count | 14 | 2 | Number of times to repeat the sequence. A value of `0` will result in no playback at all, whereas a value of `0xFFFF` will repeat indefinitely. |
| Frame count | 16 | 2 | Number of frames in the sequence. `0` is invalid. |
| Frame list | 18 | n x size of Draw Command Frame | Array of Draw Command Frames in the format [specified above](#pebble-draw-command-frame). |

## File Formats

### Pebble Draw Command Image File

| Field | Offset (bytes) | Size (bytes) | Description |
| --- | --- | --- | --- |
| Magic word | 0 | 4 | ASCII characters spelling "PDCI". |
| Image size | 4 | 4 | Size of the Pebble Draw Command Image (in bytes). |
| Image | 8 | Size of Pebble Draw Command Image. | The Draw Command Image in the format [specified above](#pebble-draw-command-image). |

### Pebble Draw Command Sequence File

| Field | Offset (bytes) | Size (bytes) | Description |
| --- | --- | --- | --- |
| Magic word | 0 | 4 | ASCII characters spelling "PDCS". |
| Sequence size | 4 | 4 | Size of the Pebble Draw Command Sequence (in bytes). |
| Sequence | 8 | Size of Draw Command Sequence | The Draw Command Sequence in the format [specified above](#pebble-draw-command-sequence). |


---


---

# Platform-specific Resources

Source: https://developer.repebble.com/guides/app-resources/platform-specific/

You may want to use different versions of a resource on one or more of the Aplite, Basalt or Chalk platforms. To enable this, it is now possible to "tag" resource files with the attributes that make them relevant to a given platform.

The follows tags exist for each platform:

| Aplite | Basalt | Chalk | Diorite | Emery | Flint |
| --- | --- | --- | --- | --- | --- |
| rect | rect | round | rect | rect | rect |
| bw | color | color | bw | color | bw |
| aplite | basalt | chalk | diorite | emery | flint |
| 144w | 144w | 180w | 144w | 200w | 144w |
| 168h | 168h | 180h | 168h | 228h | 168h |
| compass | compass | compass | | compass | compass |
| | mic | mic | mic | mic | mic |
| | strap | strap | strap | strap | |
| | strappower | strappower | | strappower | |
| | health | health | health | health | health |

To tag a resource, add the tags after the file's using tildes (`~`) — for instance, `example-image~color.png` to use the resource on only color platforms, or `example-image~color~round.png` to use the resource on only platforms with round, color displays. All tags must match for the file to be used. If no file matches for a platform, a compilation error will occur.

If the correct file for a platform is ambiguous, an error will occur at compile time. You cannot, for instance, have both `example~color.png` and `example~round.png`, because it is unclear which image to use when building for Chalk. Instead, use `example~color~rect.png` and `example~round.png`. If multiple images could match, the one with the most tags wins.

We recommend avoiding the platform specific tags (aplite, basalt etc). When we release new platforms in the future, you will need to create new files for that platform. However, if you use the descriptive tags we will automatically use them as appropriate. It is also worth noting that the platform tags are _not_ special: if you have `example~basalt.png` and `example~rect.png`, that is ambiguous (they both match Basalt) and will cause a compilation error.

An example file structure is shown below.

```
my-project/
  resources/
    images/
      example-image~bw.png
      example-image~color~rect.png
      example-image~color~round.png
  src/
    main.c
  package.json
  wscript
```

This resource will appear in `package.json` as shown below.

```
"resources": {"media": [{"type": "bitmap","name": "EXAMPLE\_IMAGE","file": "images/example-image.png"}]}
```

**Single-platform Resources**

If you want to only include a resource on a **specific** platform, you can add a `targetPlatforms` field to the resource's entry in the `media` array in `package.json`. For example, the resource shown below will only be included for the Basalt build.

```
"resources": {"media": [{"type": "bitmap","name": "BACKGROUND\_IMAGE","file": "images/background.png","targetPlatforms": ["basalt"]}]}
```


---


---

# Datalogging

Source: https://developer.repebble.com/guides/communication/datalogging/

In addition to the more realtime [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage") API, the Pebble SDK also includes the [`Datalogging`](https://developer.repebble.com/docs/c/Foundation/DataLogging.md "DataLogging") API. This is useful for applications where data can be sent in batches at time intervals that make the most sense (for example, to save battery power by allowing the watch to spend more time sleeping).

Datalogging also allows upto 640 kB of data to be buffered on the watch until a connection is available, instead of requiring a connection be present at all times. If data is logged while the watch is disconnected, it will be transferred to the Pebble mobile app in batches for processing at the next opportunity. The data is then passed on to any [_PebbleKit Android_](https://developer.repebble.com/guides/communication/using-pebblekit-android.md) or [_PebbleKit iOS_](https://developer.repebble.com/guides/communication/using-pebblekit-ios.md) companion app that wishes to process it.

## Collecting Data

Datalogging can capture any values that are compatible with one of the [`DataLoggingItemType`](https://developer.repebble.com/docs/c/Foundation/DataLogging.md#DataLoggingItemType "DataLoggingItemType") `enum` (byte array, unsigned integer, and integer) values, with common sources including accelerometer data or compass data.

### Creating a Session

Data is logged to a 'session' with a unique identifier or tag, which allows a single app to have multiple data logs for different types of data. First, define the identifier(s) that should be used where appropriate:

```
// The log's ID. Only one required in this example#define TIMESTAMP\_LOG 1
```

Next, a session must first be created before any data can be logged to it. This should be done during app initialization, or just before the first time an app needs to log some data:

```
// The session reference variablestatic DataLoggingSessionRef s\_session\_ref;
```

```
static void init() {// Begin the sessions\_session\_ref = data\_logging\_create(TIMESTAMP\_LOG, DATA\_LOGGING\_INT, sizeof(int), true);/\* ... \*/}
```

> Note: The final parameter of [`data_logging_create()`](https://developer.repebble.com/docs/c/Foundation/DataLogging.md#data_logging_create "data\_logging\_create") allows a previous log session to be continued, instead of starting from screatch on each app launch.

### Logging Data

Once the log has been created or resumed, data collection can proceed. Each call to [`data_logging_log()`](https://developer.repebble.com/docs/c/Foundation/DataLogging.md#data_logging_log "data\_logging\_log") will add a new entry to the log indicated by the [`DataLoggingSessionRef`](https://developer.repebble.com/docs/c/Foundation/DataLogging.md#DataLoggingSessionRef "DataLoggingSessionRef") variable provided. The success of each logging operation can be checked using the [`DataLoggingResult`](https://developer.repebble.com/docs/c/Foundation/DataLogging.md#DataLoggingResult "DataLoggingResult") returned:

```
const int value = 16;const uint32\_t num\_values = 1;// Log a single valueDataLoggingResult result = data\_logging\_log(s\_session\_ref, &value, num\_values);// Was the value successfully stored? If it failed, print the reasonif(result != DATA\_LOGGING\_SUCCESS) {APP\_LOG(APP\_LOG\_LEVEL\_ERROR, "Error logging data: %d", (int)result);}
```

### Finishing a Session

Once all data has been logged or the app is exiting, the session must be finished to signify that the data is to be either transferred to the connected phone (if available), or stored for later transmission.

```
// Finish the session and sync data if appropriatedata\_logging\_finish(s\_session\_ref);
```

> Note: Once a session has been finished, data cannot be logged to its [`DataLoggingSessionRef`](https://developer.repebble.com/docs/c/Foundation/DataLogging.md#DataLoggingSessionRef "DataLoggingSessionRef") until it is resumed or began anew.

## Receiving Data

> Note: Datalogging data cannot be received via PebbleKit JS.

Data collected with the [`Datalogging`](https://developer.repebble.com/docs/c/Foundation/DataLogging.md "DataLogging") API can be received and processed in a mobile companion app using PebbleKit Android or PebbleKit iOS. This enables it to be used in a wide range of general applications, such as detailed analysis of accelerometer data for health research, or transmission to a third-party web service.

### With PebbleKit Android

PebbleKit Android allows collection of data by registering a `PebbleDataLogReceiver` within your `Activity` or `Service`. When creating a receiver, be careful to provide the correct UUID to match that of the watchapp that is doing that data collection. For example:

```
// The UUID of the watchappprivate UUID APP\_UUID = UUID.fromString("64fcb54f-76f0-418a-bd7d-1fc1c07c9fc1");
```

Use the following overridden methods to collect data and determine when the session has been finished by the watchapp. In the example below, each new integer received represents the uptime of the watchapp, and is displayed in an Android `TextView`:

```
// Create a receiver to collect logged dataPebbleKit.PebbleDataLogReceiver dataLogReceiver = new PebbleKit.PebbleDataLogReceiver(APP\_UUID) {@Overridepublic void receiveData(Context context, UUID logUuid, Long timestamp, Long tag, int data) {// super() (removed from IDE-generated stub to avoid exception)Log.i(TAG, "New data for session " + tag + "!");// Cumulatively add the new data item to a TextView's current textString current = dataView.getText().toString();current += timestamp.toString() + ": " + data + "s since watchapp launch.\n";dataView.setText(current);}@Overridepublic void onFinishSession(Context context, UUID logUuid, Long timestamp, Long tag) {Log.i(TAG, "Session " + tag + " finished!");}};// Register the receiverPebbleKit.registerDataLogReceiver(getApplicationContext(), dataLogReceiver);
```

**Important**

If your Java IDE automatically adds a line of code to call super() when you create the method, the code will result in an UnsupportedOperationException. Ensure you remove this line to avoid the exception.

Once the `Activity` or `Service` is closing, you should attempt to unregister the receiver. However, this is not always required (and will cause an exception to be thrown if invoked when not required), so use a `try, catch` statement:

```
@Overrideprotected void onPause() {super.onPause();try {unregisterReceiver(dataLogReceiver);} catch(Exception e) {Log.w(TAG, "Receiver did not need to be unregistered");}}
```

### With PebbleKit iOS

The process of collecing data via a PebbleKit iOS companion mobile app is similar to that of using PebbleKit Android. Once your app is a delegate of [`PBDataLoggingServiceDelegate`](https://developer.repebble.com/docs/pebblekit-ios/Protocols/PBDataLoggingServiceDelegate.md "PBDataLoggingServiceDelegate") (see [_PebbleKit iOS_](https://developer.repebble.com/guides/communication/using-pebblekit-ios.md) for details), simply register the class as a datalogging delegate:

```
// Get datalogging data by becoming the delegate[[PBPebbleCentral defaultCentral] dataLoggingServiceForAppUUID:myAppUUID].delegate = self;
```

Being a datalogging delegate allows the class to receive two additional [callbacks](https://developer.repebble.com/docs/pebblekit-ios/Protocols/PBDataLoggingServiceDelegate.md) for when new data is available, and when the session has been finished by the watch. Implement these callbacks to read the new data:

```
-(BOOL)dataLoggingService:(PBDataLoggingService \*)servicehasSInt32s:(const SInt32 [])datanumberOfItems:(UInt16)numberOfItemsforDataLog:(PBDataLoggingSessionMetadata \*)log {NSLog(@"New data received!");// Append newest data to displayed stringNSString \*current = self.dataView.text;NSString \*newString = [NSString stringWithFormat:@"New item: %d", data[0]];current = [current stringByAppendingString:newString];self.dataView.text = current;return YES;}-(void)dataLoggingService:(PBDataLoggingService \*)servicelogDidFinish:(PBDataLoggingSessionMetadata \*)log {NSLog(@"Finished data log: %@", log);}
```

### Special Considerations for iOS Apps

- The logic to deal with logs with the same type of data (i.e., the same tag/type) but from different sessions (different timestamps) must be created by the developer using the delegate callbacks.

- To check whether the data belongs to the same log or not, use `-isEqual:` on `PBDataLoggingSessionMetadata`. For convenience, `PBDataLoggingSessionMetadata` can be serialized using `NSCoding`.

- Using multiple logs in parallel (for example to transfer different kinds of information) will require extra logic to re-associate the data from these different logs, which must also be implemented by the developer.


---


---

# Pebble Health

Source: https://developer.repebble.com/guides/events-and-services/health/

**PLATFORM NOTICE**  
 This guide does not apply to apps built to run on the Aplite platform (Pebble Classic and Pebble Steel).

[Pebble Health](https://blog.getpebble.com/2015/12/15/health/) provides builtin health data tracking to allow users to improve their activity and sleep habits. With SDK 3.9, the [`HealthService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md "HealthService") API opens this data up to developers to include and use within their apps. For example, a watchface could display a brief summary of the user's activity for the day.

## API Availability

In order to use the [`HealthService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md "HealthService") (and indeed Pebble Health), the user must enable the 'Pebble Health' app in the 'Apps/Timeline' view of the official Pebble mobile app. If this is not enabled health data will not be available to apps, and API calls will return values to reflect this.

In addition, any app using the [`HealthService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md "HealthService") API must declare the 'health' capability in order to be accepted by the [developer dashboard](https://developer.repebble.com/dashboard). This can be done in `package.json` in the SDK:

```
"capabilities": ["health"]
```

Since Pebble Health is not available on the Aplite platform, developers should check the API return values and hence the lack of [`HealthService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md "HealthService") on that platform gracefully. In addition, the `PBL_HEALTH` define and `PBL_IF_HEALTH_ELSE()` macro can be used to selectively omit affected code.

## Available Metrics

The [`HealthMetric`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric "HealthMetric") `enum` lists the types of data (or 'metrics') that can be read using the API. These are described below:

| Metric | Description |
| --- | --- |
| `HealthMetricStepCount` | The user's step count. |
| `HealthMetricActiveSeconds` | Duration of time the user was considered 'active'. |
| `HealthMetricWalkedDistanceMeters` | Estimation of the distance travelled in meters. |
| `HealthMetricSleepSeconds` | Duration of time the user was considered asleep. |
| `HealthMetricSleepRestfulSeconds` | Duration of time the user was considered in deep restful sleep. |
| `HealthMetricRestingKCalories` | The number of kcal (thousand calories) burned due to resting metabolism. |
| `HealthMetricActiveKCalories` | The number of kcal (thousand calories) burned due to activity. |
| `HealthMetricHeartRateBPM` | The heart rate, in beats per minute. |

## Subscribing to HealthService Events

Like other Event Services, an app can subscribe a handler function to receive a callback when new health data is available. This is useful for showing near-realtime activity updates. The handler must be a suitable implementation of [`HealthEventHandler`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthEventHandler "HealthEventHandler"). The `event` parameter describes the type of each update, and is one of the following from the [`HealthEventType`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthEventType "HealthEventType") `enum`:

| Event Type | Value | Description |
| --- | --- | --- |
| `HealthEventSignificantUpdate` | `0` | All data is considered as outdated, apps should re-read all health data. This can happen on a change of the day or in other cases that significantly change the underlying data. |
| `HealthEventMovementUpdate` | `1` | Recent values around `HealthMetricStepCount`, `HealthMetricActiveSeconds`, `HealthMetricWalkedDistanceMeters`, and `HealthActivityMask` changed. |
| `HealthEventSleepUpdate` | `2` | Recent values around `HealthMetricSleepSeconds`, `HealthMetricSleepRestfulSeconds`, `HealthActivitySleep`, and `HealthActivityRestfulSleep` changed. |
| `HealthEventHeartRateUpdate` | `4` | The value of `HealthMetricHeartRateBPM` has changed. |
| `HealthEventHRVUpdate` | `5` | A new heart rate variability peak-to-peak interval reading is available. See the [_Heart Rate Monitor guide_](https://developer.repebble.com/guides/events-and-services/hrm.md#heart-rate-variability). |

A simple example handler is shown below, which outputs to app logs the type of event that fired the callback:

```
static void health\_handler(HealthEventType event, void \*context) {// Which type of event occurred?switch(event) {case HealthEventSignificantUpdate:APP\_LOG(APP\_LOG\_LEVEL\_INFO,"New HealthService HealthEventSignificantUpdate event");break;case HealthEventMovementUpdate:APP\_LOG(APP\_LOG\_LEVEL\_INFO,"New HealthService HealthEventMovementUpdate event");break;case HealthEventSleepUpdate:APP\_LOG(APP\_LOG\_LEVEL\_INFO,"New HealthService HealthEventSleepUpdate event");break;case HealthEventHeartRateUpdate:APP\_LOG(APP\_LOG\_LEVEL\_INFO,"New HealthService HealthEventHeartRateUpdate event");break;}}
```

The subscription is then registered in the usual way, optionally providing a `context` parameter that is relayed to each event callback. The return value should be used to determine whether the subscription was successful:

```
#if defined(PBL\_HEALTH)// Attempt to subscribeif(!health\_service\_events\_subscribe(health\_handler, NULL)) {APP\_LOG(APP\_LOG\_LEVEL\_ERROR, "Health not available!");}#elseAPP\_LOG(APP\_LOG\_LEVEL\_ERROR, "Health not available!");#endif
```

## Reading Health Data

Health data is collected in the background as part of Pebble Health regardless of the state of the app using the [`HealthService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md "HealthService") API, and is available to apps through various [`HealthService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md "HealthService") API functions.

Before reading any health data, it is recommended to check that data is available for the desired time range, if applicable. In addition to the [`HealthServiceAccessibilityMask`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask "HealthServiceAccessibilityMask") value, health-related code can be conditionally compiled using `PBL_HEALTH`. For example, to check whether any data is available for a given time range:

```
#if defined(PBL\_HEALTH)// Use the step count metricHealthMetric metric = HealthMetricStepCount;// Create timestamps for midnight (the start time) and now (the end time)time\_t start = time\_start\_of\_today();time\_t end = time(NULL);// Check step data is availableHealthServiceAccessibilityMask mask = health\_service\_metric\_accessible(metric,start, end);bool any\_data\_available = mask & HealthServiceAccessibilityMaskAvailable;#else// Health data is not available herebool any\_data\_available = false;#endif
```

Most applications will want to read the sum of a metric for the current day's activity. This is the simplest method for accessing summaries of users' health data, and is shown in the example below:

```
HealthMetric metric = HealthMetricStepCount;time\_t start = time\_start\_of\_today();time\_t end = time(NULL);// Check the metric has data available for todayHealthServiceAccessibilityMask mask = health\_service\_metric\_accessible(metric,start, end);if(mask & HealthServiceAccessibilityMaskAvailable) {// Data is available!APP\_LOG(APP\_LOG\_LEVEL\_INFO, "Steps today: %d",(int)health\_service\_sum\_today(metric));} else {// No data recorded yet todayAPP\_LOG(APP\_LOG\_LEVEL\_ERROR, "Data unavailable!");}
```

For more specific data queries, the API also allows developers to request data records and sums of metrics from a specific time range. If data is available, it can be read as a sum of all values recorded between that time range. You can use the convenience constants from [`Time`](https://developer.repebble.com/docs/c/Standard_C/Time.md "Time"), such as [`SECONDS_PER_HOUR`](https://developer.repebble.com/docs/c/Standard_C/Time.md#SECONDS_PER_HOUR "SECONDS\_PER\_HOUR") to adjust a timestamp relative to the current moment returned by [`time()`](https://developer.repebble.com/docs/c/Standard_C/Time.md "Time").

> Note: The value returned will be an average since midnight, weighted for the length of the specified time range. This may change in the future.

An example of this process is shown below:

```
// Make a timestamp for nowtime\_t end = time(NULL);// Make a timestamp for the last hour's worth of datatime\_t start = end - SECONDS\_PER\_HOUR;// Check data is availableHealthServiceAccessibilityMask result =health\_service\_metric\_accessible(HealthMetricStepCount, start, end);if(result & HealthServiceAccessibilityMaskAvailable) {// Data is available! Read itHealthValue steps = health\_service\_sum(HealthMetricStepCount, start, end);APP\_LOG(APP\_LOG\_LEVEL\_INFO, "Steps in the last hour: %d", (int)steps);} else {APP\_LOG(APP\_LOG\_LEVEL\_ERROR, "No data available!");}
```

## Representing Health Data

Depending on the locale of the user, the conventional measurement system used to represent distances may vary between metric and imperial. For this reason it is recommended to query the user's preferred [`MeasurementSystem`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#MeasurementSystem "MeasurementSystem") before formatting distance data from the [`HealthService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md "HealthService"):

> Note: This API is currently only meaningful when querying the [`HealthMetricWalkedDistanceMeters`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricWalkedDistanceMeters "HealthMetricWalkedDistanceMeters") metric. [`MeasurementSystemUnknown`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#MeasurementSystemUnknown "MeasurementSystemUnknown") will be returned for all other queries.

```
const HealthMetric metric = HealthMetricWalkedDistanceMeters;const HealthValue distance = health\_service\_sum\_today(metric);// Get the preferred measurement systemMeasurementSystem system = health\_service\_get\_measurement\_system\_for\_display(metric);// Format accordinglystatic char s\_buffer[32];switch(system) {case MeasurementSystemMetric:snprintf(s\_buffer, sizeof(s\_buffer), "Walked %d meters", (int)distance);break;case MeasurementSystemImperial: {// Convert to imperial firstint feet = (int)((float)distance \* 3.28F);snprintf(s\_buffer, sizeof(s\_buffer), "Walked %d feet", (int)feet);} break;case MeasurementSystemUnknown:default:APP\_LOG(APP\_LOG\_LEVEL\_INFO, "MeasurementSystem unknown or does not apply");}// Display to user in correct unitstext\_layer\_set\_text(s\_some\_layer, s\_buffer);
```

## Obtaining Averaged Data

The [`HealthService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md "HealthService") also allows developers to read average values of a particular [`HealthMetric`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric "HealthMetric") with varying degrees of scope. This is useful for apps that wish to display an average value (e.g.: as a goal for the user) alongside a summed value.

In this context, the `start` and `end` parameters specify the time period to be used for the daily average calculation. For example, a start time of midnight and an end time ten hours later will return the average value for the specified metric measured until 10 AM on average across the days specified by the scope.

The [`HealthServiceTimeScope`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceTimeScope "HealthServiceTimeScope") specified when querying for averaged data over a given time range determines how the average is calculated, as detailed in the table below:

| Scope Type | Description |
| --- | --- |
| `HealthServiceTimeScopeOnce` | No average computed. The result is the same as calling [`health_service_sum()`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_sum "health\_service\_sum"). |
| `HealthServiceTimeScopeWeekly` | Compute average using the same day from each week (up to four weeks). For example, every Monday if the provided time range falls on a Monday. |
| `HealthServiceTimeScopeDailyWeekdayOrWeekend` | Compute average using either weekdays (Monday to Friday) or weekends (Saturday and Sunday), depending on which day the provided time range falls. |
| `HealthServiceTimeScopeDaily` | Compute average across all days of the week. |

> Note: If the difference between the start and end times is greater than one day, an average will be returned that takes both days into account. Similarly, if the time range crosses between scopes (such as including weekend days and weekdays with [`HealthServiceTimeScopeDailyWeekdayOrWeekend`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceTimeScopeDailyWeekdayOrWeekend "HealthServiceTimeScopeDailyWeekdayOrWeekend")), the start time will be used to determine which days are used.

Reading averaged data values works in a similar way to reading sums. The example below shows how to read an average step count across all days of the week for a given time range:

```
// Define query parametersconst HealthMetric metric = HealthMetricStepCount;const HealthServiceTimeScope scope = HealthServiceTimeScopeDaily;// Use the average daily value from midnight to the current timeconst time\_t start = time\_start\_of\_today();const time\_t end = time(NULL);// Check that an averaged value is accessibleHealthServiceAccessibilityMask mask =health\_service\_metric\_averaged\_accessible(metric, start, end, scope);if(mask & HealthServiceAccessibilityMaskAvailable) {// Average is available, read itHealthValue average = health\_service\_sum\_averaged(metric, start, end, scope);APP\_LOG(APP\_LOG\_LEVEL\_INFO, "Average step count: %d steps", (int)average);}
```

## Detecting Activities

It is possible to detect when the user is sleeping using a [`HealthActivityMask`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthActivityMask "HealthActivityMask") value. A useful application of this information could be to disable a watchface's animations or tick at a reduced rate once the user is asleep. This is done by checking certain bits of the returned value:

```
// Get an activities maskHealthActivityMask activities = health\_service\_peek\_current\_activities();// Determine which bits are set, and hence which activity is activeif(activities & HealthActivitySleep) {APP\_LOG(APP\_LOG\_LEVEL\_INFO, "The user is sleeping.");} else if(activities & HealthActivityRestfulSleep) {APP\_LOG(APP\_LOG\_LEVEL\_INFO, "The user is sleeping peacefully.");} else {APP\_LOG(APP\_LOG\_LEVEL\_INFO, "The user is not currently sleeping.");}
```

## Read Per-Minute History

The [`HealthMinuteData`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMinuteData "HealthMinuteData") structure contains multiple types of activity-related data that are recorded in a minute-by-minute fashion. This style of data access is best suited to those applications requiring more granular detail (such as creating a new fitness algorithm). Up to seven days worth of data is available with this API.

> See [_Notes on Minute-level Data_](#notes-on-minute-level-data) below for more information on minute-level data.

The data items contained in the [`HealthMinuteData`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMinuteData "HealthMinuteData") structure are summarized below:

| Item | Type | Description |
| --- | --- | --- |
| `steps` | `uint8_t` | Number of steps taken in this minute. |
| `orientation` | `uint8_t` | Quantized average orientation, encoding the x-y plane (the "yaw") in the lower 4 bits (360 degrees linearly mapped to 1 of 16 values) and the z axis (the "pitch") in the upper 4 bits. |
| `vmc` | `uint16_t` | Vector Magnitude Counts (VMC). This is a measure of the total amount of movement seen by the watch. More vigorous movement yields higher VMC values. |
| `is_invalid` | `bool` | `true` if the item doesn't represent actual data, and should be ignored. |
| `heart_rate_bpm` | `uint8_t` | Heart rate in beats per minute (if available). |

These data items can be obtained in the following manner, similar to obtaining a sum.

```
// Create an array to store dataconst uint32\_t max\_records = 60;HealthMinuteData \*minute\_data = (HealthMinuteData\*)malloc(max\_records \* sizeof(HealthMinuteData));// Make a timestamp for 15 minutes ago and an hour before thattime\_t end = time(NULL) - (15 \* SECONDS\_PER\_MINUTE);time\_t start = end - SECONDS\_PER\_HOUR;// Obtain the minute-by-minute recordsuint32\_t num\_records = health\_service\_get\_minute\_history(minute\_data,max\_records, &start, &end);APP\_LOG(APP\_LOG\_LEVEL\_INFO, "num\_records: %d", (int)num\_records);// Print the number of steps for each minutefor(uint32\_t i = 0; i \< num\_records; i++) {APP\_LOG(APP\_LOG\_LEVEL\_INFO, "Item %d steps: %d", (int)i,(int)minute\_data[i].steps);}
```

Don't forget to free the array once the data is finished with:

```
// Free the arrayfree(minute\_data);
```

### Notes on Minute-level Data

Missing minute-level records can occur if the watch is reset, goes into low power (watch-only) mode due to critically low battery, or Pebble Health is disabled during the time period requested.

[`health_service_get_minute_history()`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_get_minute_history "health\_service\_get\_minute\_history") will return as many **consecutive** minute-level records that are available after the provided `start` timestamp, skipping any missing records until one is found. This API behavior enables one to easily continue reading data after a previous query encountered a missing minute. If there are some minutes with missing data, the API will return all available records up to the last available minute, and no further. Conversely, records returned will begin with the first available record after the provided `start` timestamp, skipping any missing records until one is found. This can be used to continue reading data after a previous query encountered a missing minute.

The code snippet below shows an example function that packs a provided [`HealthMinuteData`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMinuteData "HealthMinuteData") array with all available values in a time range, up to an arbitrary maximum number. Any missing minutes are collapsed, so that as much data can be returned as is possible for the allocated array size and time range requested.

> This example shows querying up to 60 records. More can be obtained, but this increases the heap allocation required as well as the time taken to process the query.

```
static uint32\_t get\_available\_records(HealthMinuteData \*array, time\_t query\_start,time\_t query\_end, uint32\_t max\_records) {time\_t next\_start = query\_start;time\_t next\_end = query\_end;uint32\_t num\_records\_found = 0;// Find more records until no more are returnedwhile (num\_records\_found \< max\_records) {int ask\_num\_records = max\_records - num\_records\_found;uint32\_t ret\_val = health\_service\_get\_minute\_history(&array[num\_records\_found],ask\_num\_records, &next\_start, &next\_end);if (ret\_val == 0) {// a 0 return value means no more data is availablereturn num\_records\_found;}num\_records\_found += ret\_val;next\_start = next\_end;next\_end = query\_end;}return num\_records\_found;}static void print\_last\_hours\_steps() {// Query for the last hour, max 60 minute-level records// (except the last 15 minutes)const time\_t query\_end = time(NULL) - (15 \* SECONDS\_PER\_MINUTE);const time\_t query\_start = query\_end - SECONDS\_PER\_HOUR;const uint32\_t max\_records = (query\_end - query\_start) / SECONDS\_PER\_MINUTE;HealthMinuteData \*data =(HealthMinuteData\*)malloc(max\_records \* sizeof(HealthMinuteData));// Populate the arraymax\_records = get\_available\_records(data, query\_start, query\_end, max\_records);// Print the resultsfor(uint32\_t i = 0; i \< max\_records; i++) {if(!data[i].is\_invalid) {APP\_LOG(APP\_LOG\_LEVEL\_INFO, "Record %d contains %d steps.", (int)i,(int)data[i].steps);} else {APP\_LOG(APP\_LOG\_LEVEL\_INFO, "Record %d was not valid.", (int)i);}}free(data);}
```


---


---

# Pebble Timeline

Source: https://developer.repebble.com/guides/pebble-timeline/

The Pebble timeline is a system-level display of chronological events that apps can insert data into to deliver user-specific data, events, notifications and reminders. These items are called pins and are accessible outside the running app, but are deeply associated with an app the user has installed on their watch.

Every user can view their personal list of pins from the main watchface by pressing Up for the past and Down for the future. The Pebble mobile app inserts pins for weather, calendar events and missed calls, and apps insert their own pins, such as sports scores or news items, from PebbleKit JS.

## Contents

- [**Creating Pins**](https://developer.repebble.com/guides/pebble-timeline/pin-structure.md) - How to create timeline pins with reminders, actions, and layouts.

- [**Local Pins**](https://developer.repebble.com/guides/pebble-timeline/timeline-local-pins.md) - How to insert pins into the timeline directly from PebbleKit JS, without a web server or timeline API keys.

- [**Subscriptions and Tokens**](https://developer.repebble.com/guides/pebble-timeline/timeline-js.md) - The PebbleKit JS timeline subscription and token APIs, and what to use instead.

## Adding Pins

Apps add pins from PebbleKit JS with `Pebble.insertTimelinePin()` and remove them with `Pebble.deleteTimelinePin()`. The Pebble mobile app creates the pin and syncs it to the watch. No timeline token, API key or appstore listing is needed, so sideloaded apps can add pins. See [_Local Pins_](https://developer.repebble.com/guides/pebble-timeline/timeline-local-pins.md) for the API and [_Creating Pins_](https://developer.repebble.com/guides/pebble-timeline/pin-structure.md) for the pin format.

> Note: The timeline web API is no longer available. The Pebble mobile app does not sync pins from a server, and `Pebble.timelineSubscribe()`, `Pebble.timelineUnsubscribe()` and `Pebble.timelineSubscriptions()` do not work. Use [_local pins_](https://developer.repebble.com/guides/pebble-timeline/timeline-local-pins.md) instead.


---


---

# Creating Pebble Packages

Source: https://developer.repebble.com/guides/pebble-packages/creating-packages/

## Getting Started

To get started creating a package, run `pebble new-package some-name`. Make `some-name` something meaningful and unique; it is what you'll be publishing it under. You can check if it's taken on [npm](https://npmjs.org). If you'll be including a JavaScript component, you can add `--javascript` for a sample javascript file.

## Components of a Package

### C code

**Notice**  

**Tip** : If you want to use an [`Event Service`](https://developer.repebble.com/docs/c/Foundation/Event_Service.md "Event Service"), you should use the [pebble-events](https://www.npmjs.com/package/pebble-events) package to handle subscriptions from multiple packages.

Packages can export C functions to their consumers, and the default package exports `somelib_find_truth` as an example. To export a function, it simply has to be declared in a C file in `src/c/`, and declared in a header file in `include/`. For instance:

`src/c/somelib.c`:

```
#include \<pebble.h\>#include "somelib.h"bool somelib\_find\_truth(void) {return true;}
```

`include/somelib.h`:

```
#pragma oncebool somelib\_find\_truth(void);
```

Notice that `include/` is already in the include path when building packages, so include files there can be included easily. By convention, packages should prefix their non-static functions with their name (in this case `somelib`) in order to avoid naming conflicts. If you don't want to export a function, don't include it in a file in `includes/`; you can instead use `src/c/`. You should still prefix any non-static symbols with your library name to avoid conflicts.

Once the package is imported by a consumer — either an app or package — its include files will be in a directory named for the package, and so can be included with `#include <somelib/somelib.h>`. There is no limit on the number or structure of files in the `include` directory.

### JavaScript code

Packages can export JavaScript code for use in PebbleKit JS. The default JavaScript entry point for packages is always in `src/js/index.js`. However, files can also be required directly, according to [standard node `require` rules](https://nodejs.org/api/modules.html). In either case they are looked up relative to their root in `src/js/`.

JavaScript code can export functions by attaching them to the global `exports` object:

`src/js/index.js`:

```
exports.addNumbers = function(a, b) {return a + b;};
```

Because JavaScript code is scoped and namespaced already, there is no need to use any naming convention.

### Resources

Packages can include resources in the same way as apps, and those resources can then be used by both the package and the app. They are included in `package.json` in [the same manner as they are for apps](https://developer.repebble.com/guides/app-resources.md). To avoid naming conflicts, packages should prefix their resource names with the package name, e.g. `SOMELIB_IMAGE_LYRA`.

It's best practice to define an image resource using the package name as a prefix on the resource `name`:

```
"resources": {"media": [{"name": "MEDIA\_PACKAGE\_IMAGE\_01\_TINY","type": "bitmap","file": "images/01-tiny.png"},//...]}
```

Create a `publishedMedia` entry if you want to make the images available for [_AppGlance slices_](https://developer.repebble.com/guides/user-interfaces/appglance-c.md) or [_Timeline pins_](https://developer.repebble.com/guides/pebble-timeline/pin-structure.md).

```
"resources": {//..."publishedMedia": [{"name": "MEDIA\_PACKAGE\_IMAGE\_01","glance": "MEDIA\_PACKAGE\_IMAGE\_01\_TINY","timeline": {"tiny": "MEDIA\_PACKAGE\_IMAGE\_01\_TINY","small": "MEDIA\_PACKAGE\_IMAGE\_01\_SMALL","large": "MEDIA\_PACKAGE\_IMAGE\_01\_LARGE"}}]}
```

> Note: Do NOT assign an `id` when defining `publishedMedia` within packages, see [_Using Packages_](https://developer.repebble.com/guides/pebble-packages/using-packages.md).

Resource IDs are not assigned until the package has been linked with an app and compiled, so `RESOURCE_ID_*` constants cannot be used as constant initializers in packages. To work around this, either assign them at runtime or reference them directly. It is also no longer valid to try iterating over the resource id numbers directly; you must use the name defined for you by the SDK.

### AppMessage Keys

Libraries can use AppMessage keys to reduce friction when creating a package that needs to communicate with the phone or internet, such as a weather package. A list of key names can be included in `package.json`, under `pebble.messageKeys`. These keys will be allocated numbers at app build time. We will inject them into your C code with the prefix `MESSAGE_KEY_`, e.g. `MESSAGE_KEY_CURRENT_TEMP`.

If you want to use multiple keys as an 'array', you can specify a name like `ELEMENTS[6]`. This will create a single key, `ELEMENTS`, but leave five empty spaces after it, for a total of six available keys. You can then use arithmetic to access the additional keys, such as `MESSAGE_KEY_ELEMENTS + 5`.

To use arrays in JavaScript you will need to know the actual numeric values of your keys. They will exist as keys on an object you can access via `require('message_keys')`. For instance:

```
var keys = require('message\_keys');var elements = ['honesty', 'generosity', 'loyalty', 'kindness', 'laughter', 'magic'];var dict = {}for (var i = 0; i \< 6; ++i) {dict[keys.ELEMENTS + i] = elements[i];}Pebble.sendAppMessage(dict, successCallback, failureCallback);
```

## Building and testing

Run `pebble build` to build your package. You can install it in a test project using `pebble package install ../path/to/package`. Note that you will have to repeat both steps when you change the package. If you try symlinking the package, you are likely to run into problems building your app.

## Publishing

Publishing a Pebble Package requires you to have an npm account. For your convenience, you can create or log in to one using `pebble package login` (as distinct from `pebble login`). Having done this once, you can use `pebble package publish` to publish a package.

Remember to document your package! It isn't any use to anyone if they can't figure out how to use it. README.md is a good place to include some documentation.

Adding extra metadata to package.json is also worthwhile. In particular, it is worth specifying:

- `repository`: if your package is open source, the repo you can find it in. If it's hosted on github, `"username/repo-name"` works; otherwise a git URL.
- `license`: the license the package is licensed under. If you're not sure, try [choosealicense.com](http://choosealicense.com). You will also want to include a copy of the full license text in a file called LICENSE.
- `description`: a one-sentence description of the package.

For more details on package.json, check out [npm's package.json documentation](https://docs.npmjs.com/getting-started/using-a-package.json).


---


---

# Pebble Packages

Source: https://developer.repebble.com/guides/pebble-packages/

It is very common to want to use some piece of common functionality that we do not provide directly in our SDK: for instance, show the weather or swap our colors in a bitmap.

To provide this functionality, developers can create _Pebble Packages_, which provide developers with easy ways to share their code.

## Contents

- [**Creating Pebble Packages**](https://developer.repebble.com/guides/pebble-packages/creating-packages.md) - How to create Pebble Packages

- [**Using Pebble Packages**](https://developer.repebble.com/guides/pebble-packages/using-packages.md) - How to use Pebble Packages


---


---

# Using Pebble Packages

Source: https://developer.repebble.com/guides/pebble-packages/using-packages/

## Getting started

Using pebble packages is easy:

1. Find a package. We will have a searchable listing soon, but for now you can [browse the pebble-package keyword on npm](https://www.npmjs.com/browse/keyword/pebble-package).
2. Run `pebble package install pebble-somelib` to install pebble-somelib.
3. Use the package.

It is possible to use _some_ standard npm packages. However, packages that depend on being run in node, or in a real web browser, are likely to fail. If you install an npm package, you can use it in the usual manner, as described below.

### C code

Packages should document their specific usage. However, in general, for C packages you can include their headers and call them like so:

```
#include \<pebble-somelib/somelib.h\>int main() {somelib\_do\_the\_thing();}
```

All of the package's include files will be in a folder named after the package. Packages may have any structure inside that folder, so you are advised to read their documentation.

**Notice**  

**Tip** : If you want to use an [`Event Service`](https://developer.repebble.com/docs/c/Foundation/Event_Service.md "Event Service"), you should use the [pebble-events](https://www.npmjs.com/package/pebble-events) package to avoid conflicting with handlers registered by packages.

### JavaScript code

JavaScript packages are used via the `require` function. In most cases you can just `require` the package by name:

```
var somelib = require('pebble-somelib');somelib.doTheThing();
```

### Resources

If the package you are using has included image resources, you can reference them directly using their `RESOURCE_ID_*` identifiers.

```
static GBitmap \*s\_image\_01;s\_image\_01 = gbitmap\_create\_with\_resource(RESOURCE\_ID\_MEDIA\_PACKAGE\_IMAGE\_01\_TINY);
```

### Published Media

If the package you are using has defined `publishedMedia` resources, you can either reference the resources using their resource identifier (as above), or you can create an alias within the `package.json`. The `name` you specify in your own project can be used to reference that `publishedMedia` item for AppGlances and Timeline pins, eg. `PUBLISHED_ID_<name>`

For example, if the package exposes the following `publishedMedia`:

```
"resources": {//..."publishedMedia": [{"name": "MEDIA\_PACKAGE\_IMAGE\_01","glance": "MEDIA\_PACKAGE\_IMAGE\_01\_TINY","timeline": {"tiny": "MEDIA\_PACKAGE\_IMAGE\_01\_TINY","small": "MEDIA\_PACKAGE\_IMAGE\_01\_SMALL","large": "MEDIA\_PACKAGE\_IMAGE\_01\_LARGE"}}]}
```

You could define the following `name` and `alias` with a unique `id` in your `package.json`:

```
"resources": {//..."publishedMedia": [{"name": "SHARED\_IMAGE\_01","id": 1,"alias": "MEDIA\_PACKAGE\_IMAGE\_01"}]}
```

You can then proceed to use that `name`, prefixed with `PUBLISHED_ID_`, within your code:

```
const AppGlanceSlice entry = (AppGlanceSlice) {.layout = {.icon = PUBLISHED\_ID\_SHARED\_IMAGE\_01,.subtitle\_template\_string = "message"}};
```


---


---

# Minimum level of verbosity$ pebble install -v


---

# Maximum logging verbosity$ pebble install -vvvv
```

## Installing Watchapps

In addition to interacting with a physical Pebble watch, the Pebble emulator included in the local SDK can be used to run and debug apps without any physical hardware.

Build an app, then use `pebble install` with the `--emulator` flag to choose an emulator platform: `aplite`, `basalt`, `chalk`, `diorite`, `emery`, `flint` or `gabbro`. This allows developers to test out apps on all platforms before publishing to the Pebble appstore. For example, to emulate Pebble Time or Pebble Time Steel:

```
$ pebble install --emulator basalt
```

> Note: If no `--emulator` parameter is specified, the running emulator will be used.

Two options apply to `--emulator`: `--sdk VERSION` launches the emulator with an installed SDK other than the active one, and `--vnc` starts a VNC server for the emulator display.

With a suitable color app installed, the emulator will load and display it:

![](https://developer.repebble.com/assets/images/guides/publishing-tools/emulator.png)

The Pebble physical buttons are emulated with the following mapping:

| Button | Key |
| --- | --- |
| Back | `Q`, left arrow |
| Up | `W`, up arrow |
| Select | `S`, right arrow |
| Down | `X`, down arrow |

## Pebble Timeline in the Emulator

With the emulator, it is also possible to view any past and future pins on the Pebble timeline by pressing Up or Down from the main watchface screen:

| ![](https://developer.repebble.com/assets/images/guides/publishing-tools/timeline-past.png) | ![](https://developer.repebble.com/assets/images/guides/publishing-tools/timeline-future.png) |
| Timeline, past view | Timeline, future view |

## Commands

This section summarizes the available commands that can be used in conjunction with the `pebble` tool, on the applicable SDK versions. Most are designed to interact with a watch with `--phone` or the emulator with `--emulator`.

### Project Management

#### new-project

```
$ pebble new-project [--c | --alloy] [--simple] [--javascript] [--worker] [--ai] NAME
```

Create a new project called `NAME`. This will create a directory in the location the command is used, containing all essential project files.

There are also a number of optional parameters that allow developers to choose features of the generated project to be created automatically:

- `--simple` - Initializes the main `.c` file with a minimal app template.

- `--javascript` - Creates a new application including a `./src/pkjs/index.js` file to quickly start an app with a PebbleKit JS component. Read [_PebbleKit JS_](https://developer.repebble.com/guides/communication/using-pebblekit-js.md) for more information.

- `--worker` - Creates a new application including a ` ./worker_src/NAME_worker.c` file to quickly start an app with a background worker. Read [_Background Worker_](https://developer.repebble.com/guides/events-and-services/background-worker.md) for more information.

- `--ai` - Adds instruction files for Claude Code and Cursor to the project, so an AI coding agent can build and test it.

- `--alloy` - Creates a new [_Alloy_](https://developer.repebble.com/guides/alloy.md) project, with JavaScript that runs on the watch in `src/embeddedjs/`. The C-specific options above do not apply.

- `--c` - Creates a C project. This is the default.

#### new-package

```
$ pebble new-package [--javascript] NAME
```

Create a new Pebble package called `NAME`, for publishing a library to npm rather than an app. `--javascript` adds a `js` directory. Read [_Pebble Packages_](https://developer.repebble.com/guides/pebble-packages.md) for more information.

#### build

```
$ pebble build [--debug]
```

Compile and build the project into a `.pbw` file that can be installed on a watch or the emulator. `--debug` builds without optimizations for easier debugging with `pebble gdb`. Any further arguments are passed to `waf`.

#### install

```
$ pebble install [FILE] [--logs] [--force] [--throttle [SECONDS]] [--qemu_logs]
```

Install the current project to the watch connected to the phone with the given `IP` address, or to the emulator on the `PLATFORM`. See [_Hardware Information_](https://developer.repebble.com/guides/tools-and-resources/hardware-information.md) for a list of available platforms.

For example, the Aplite platform is specified as follows:

```
$ pebble install --emulator aplite
```

It is also possible to use this command to install a pre-compiled `.pbw` `FILE`. In this case, the specified file will be installed instead of the current project.

> Note: A `FILE` parameter is not required if running `pebble install` from inside a buildable project directory. In this case, the `.pbw` package is found automatically in `./build`.

- `--logs` - Display app logs after installing, as `pebble logs` does.

- `--force` - Install even if the `.pbw` does not support the connected platform.

- `--throttle [SECONDS]` - Slow down the transfer to avoid QEMU timeouts with large apps. Defaults to 0.004 seconds between packets when given without a value.

- `--qemu_logs` - Show the QEMU serial log while installing on the emulator.

#### clean

```
$ pebble clean
```

Delete all build files in `./build` to prepare for a clean build, which can resolve some state inconsistencies that may prevent the project from building.

#### convert-project

```
$ pebble convert-project
```

Convert an existing Pebble project to the current SDK.

> Note: This will only convert the project, the source code will still have to updated to match any new APIs.

#### analyze-size

```
$ pebble analyze-size [ELF] [--summary] [--verbose]
```

Print the size of each section of the built app, to see how much of the platform's app memory the code and static data use. `ELF` defaults to the build output of the current project. `--summary` prints one line per section and `--verbose` adds a per-symbol breakdown.

#### package

```
$ pebble package install [PACKAGE]$ pebble package uninstall PACKAGE$ pebble package login$ pebble package publish
```

Manage the [_Pebble Packages_](https://developer.repebble.com/guides/pebble-packages.md) a project depends on. `install` adds an npm package to `package.json` and installs it, `uninstall` removes one, `login` signs in to npm and `publish` publishes the current package to npm.

#### publish

```
$ pebble publish [--release-notes TEXT] [--is-published] [--non-interactive] [--all-platforms] [--no-gif-all-platforms]
```

Build the project and upload it as a new release to the app's listing on the [Developer Dashboard](https://developer.repebble.com/dashboard). Requires `pebble login`. If the app does not have a listing yet, the command prompts for the details to create one. `--non-interactive` uses flags (`--name`, `--version`, `--description`, `--source`, `--category`, `--icon-small`, `--icon-large`, `--screenshots FILE...`) instead of prompts, for CI. By default the command captures a rollover GIF on the emulator for each platform the app supports before uploading; `--no-gif-all-platforms` skips this and `--all-platforms` captures static screenshots as well. Uploaded releases are published immediately; `--is-published` is accepted but has no effect in the current version.

For a plugin project the command uploads a plugin listing instead: it asks for a plugin category, skips screenshots, and generates a line icon if you don't provide one. If the plugin declares OAuth connectors, the command then offers to set up any that aren't set up yet; `--reconfigure-oauth` asks about every one. See [_Publishing Plugins_](https://developer.repebble.com/guides/plugins/publishing-plugins.md).

#### oauth-connector

```
$ pebble oauth-connector [show|set|delete] [--slug SLUG] [--app-id ID]
```

Show, set up or delete the OAuth connectors of the current plugin project's appstore listing. `set` prompts for the provider's authorization URL, token URL, scopes, client ID and client secret; for CI pass them as flags (`--provider-label`, `--authorize-url`, `--token-url`, `--scopes`, `--client-id`), with the secret in `--client-secret-file` or `PEBBLE_OAUTH_CLIENT_SECRET`, and add `--non-interactive`. Requires `pebble login`.

### SDK Management

#### sdk

```
$ pebble sdk list$ pebble sdk install VERSION$ pebble sdk activate VERSION$ pebble sdk uninstall [--keep-data] VERSION$ pebble sdk set-channel CHANNEL$ pebble sdk include-path PLATFORM [--sdk VERSION]
```

Manage the installed SDKs. `list` shows the installed SDKs and the versions available for download, `install` downloads and installs a version (`latest` for the newest), `activate` selects which installed SDK `pebble build` and the emulator use, and `uninstall` removes one, keeping its emulator data with `--keep-data`. `set-channel` selects the release channel that `list` and `install` read from. `include-path` prints the directory of SDK headers for `PLATFORM`, for editor and language server configuration.

Several SDK versions can be installed side by side. The SDK version (4.x) is separate from the version of the `pebble` tool itself (5.x).

### Pebble Interaction

#### logs

```
$ pebble logs
```

Continuously display app logs from the watch connected to the phone with the given `IP` address, or from a running emulator.

App log output is colorized according to log level. This behavior can be forced on or off by specifying `--color` or `--no-color` respectively.

#### screenshot

```
$ pebble screenshot [FILENAME] [--no-correction] [--no-open]$ pebble screenshot --all-platforms$ pebble screenshot --gif-all-platforms [--gif-fps FPS]
```

Take a screenshot of the watch connected to the phone with the given `IP` address, or from any running emulator. If provided, the output is saved to `FILENAME`.

Color correction may be disabled by specifying `--no-correction`. The auto-opening of screenshots may also be disabled by specifying `--no-open`.

`--all-platforms` takes a screenshot on the emulator for each platform the current project supports, building the project first only if `build/` has no `.pbw` yet; run `pebble build` before it to capture current code. `--gif-all-platforms` does the same but records a rollover GIF of the app on each platform, capped at `--gif-fps` frames per second (default 30). These are the images `pebble publish` uploads.

#### ping

```
$ pebble ping
```

Send a `ping` to the watch connected to the phone with the given `IP` address, or to any running emulator.

#### repl

```
$ pebble repl
```

Launch an interactive python shell with a `pebble` object to execute methods on, using the watch connected to the phone with the given `IP` address, or to any running emulator.

#### send-app-message

```
$ pebble send-app-message [--int KEY=VALUE ...] [--uint KEY=VALUE ...] [--string KEY=VALUE ...] [--bytes KEY=HEX ...] [--bytes-file KEY=FILE ...] [--app-uuid UUID]
```

Send an [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage") dictionary to the running watchapp, to test its inbox handler without a PebbleKit JS or companion app. Keys are integers. Each option takes one or more `KEY=VALUE` entries, for example `--int 1=42 2=43 --string 3=hello`. Give each option once; a repeated option replaces the earlier entries. `--app-uuid` selects the target app when it is not the current project.

#### fw

```
$ pebble fw install FILE [--slot {0,1}]$ pebble fw install-lang FILE$ pebble fw coredump [FILENAME] [--fresh]$ pebble fw flash-logs --board BOARD$ pebble fw enter-prf
```

Firmware management for a connected watch. `install` installs a `.pbz` firmware bundle (`--slot` selects the slot for multi-slot bundles), `install-lang` installs a language pack, `coredump` downloads the most recent coredump from the watch (`--fresh` requires one that has not been read yet), `flash-logs` dumps the firmware's flash log for the given board, and `enter-prf` reboots the watch into the recovery firmware.

#### data-logging

##### list

```
$ pebble data-logging list
```

List the current data logging sessions on the watch.

##### download

```
$ pebble data-logging download --session-id SESSION-ID FILENAME
```

Downloads the contents of the data logging session with the given ID (as given by `pebble data-logging list`) to the given filename.

##### disable-sends

```
pebble data-logging disable-sends
```

Disables automatically sending data logging to the phone. This enables downloading data logging information without the phone's interference. It will also suspend any other app depending on data logging, which includes some firmware functionality. You should remember to enable it once you are done testing.

##### enable-sends

```
pebble data-logging enable-sends
```

Re-enables automatically sending data logging information to the phone.

##### get-sends-enabled

```
pebble data-logging get-sends-enabled
```

Indicates whether data logging is automatically sent to the phone. Change state with `enable-sends` and `disable-sends`.

### Emulator Interaction

> Note: If the emulator does not boot, keeps apps that were uninstalled or stays on one screen, run `pebble kill` to stop it and then `pebble wipe` to delete its stored data. The next `pebble install` starts the emulator with a fresh flash image.

#### gdb

```
$ pebble gdb
```

Use [GDB](https://www.gnu.org/software/gdb/) to step through and debug an app running in an emulator. Some useful commands are displayed in a cheat sheet when run with `--help` and summarized in the table below:

> Note: Emulator commands that rely on interaction with the emulator (e.g. `emu-app-config`) will not work while execution is paused with GDB.

| Command | Description |
| --- | --- |
| ctrl-C | Pause app execution. |
| `continue` or `c` | Continue app execution. The app is paused while a `(gdb)` prompt is available. |
| ctrl-D or `quit` | Quit gdb. |
| `break` or `b` | Set a breakpoint. This can be either a symbol or a position:   
- `b function_name` to break when entering a function.  
- `b file_name.c:45` to break on line 45 of `file_name.c`. |
| `step` or `s` | Step forward one line. |
| `next` or `n` | Step _over_ the current line, avoiding stopping for any functions it calls into. |
| `finish` | Run forward until exiting the current stack frame. |
| `backtrace` or `bt` | Print out the current call stack. |
| `p [expression]` | Print the result of evaluating the given `expression`. |
| `info args` | Show the values of arguments to the current function. |
| `info locals` | Show local variables in the current frame. |
| `bt full` | Show all local variables in all stack frames. |
| `info break` | List break points (#1 is `<app_crashed>`, and is inserted by the `pebble` tool). |
| `delete [n]` | Delete breakpoint #n. |

Read [_Debugging with GDB_](https://developer.repebble.com/guides/debugging/debugging-with-gdb.md) for help on using GDB to debug app.

#### emu-control

```
$ pebble emu-control [--port PORT]
```

Send near real-time accelerometer and compass readings from a phone, tablet, or computer to the emulator. When run, a QR code will be displayed in the terminal containing the IP address the device should connect to. Scanning the code will open this address in the device's browser. The IP address itself is also printed in the terminal for manual entry. `PORT` may be specified in order to make bookmarking the page easier.

![qr-code](https://developer.repebble.com/assets/images/guides/publishing-tools/qr-code.png)

After connecting, the device's browser will display a UI with two modes of operation.

![accel-ui](https://developer.repebble.com/assets/images/guides/publishing-tools/accel-ui.png)

The default mode will transmit sensor readings to the emulator as they are recorded. By unchecking the 'Use built-in sensors?' checkbox, manual values for the compass bearing and each of the accelerometer axes can be transmitted to the emulator by manipulating the compass rose or axis sliders. Using these UI elements will automatically uncheck the aforementioned checkbox.

The values shown in bold are the Pebble SDK values, scaled relative to [`TRIG_MAX_ANGLE`](https://developer.repebble.com/docs/c/Foundation/Math.md#TRIG_MAX_ANGLE "TRIG\_MAX\_ANGLE") in the case of the compass bearing value, and in the range of +/-4000 (+/- 4g) for the accelerometer values. The physical measurements with associated units are shown beside in parentheses.

#### emu-app-config

```
$ pebble emu-app-config [--file FILE]
```

Open the app configuration page associated with the running app, if any. Uses the HTML configuration `FILE` if provided.

See [_App Configuration_](https://developer.repebble.com/guides/user-interfaces/app-configuration.md) to learn about emulator- specific configuration behavior.

#### emu-tap

```
$ pebble emu-tap [--direction DIRECTION]
```

Send an accelerometer tap event to any running emulator. `DIRECTION` can be one of `x+`, `x-`, `y+`, `y-`, `z+`, or `z-`.

#### emu-bt-connection

```
$ pebble emu-bt-connection --connected STATE
```

Send a Bluetooth connection event to any running emulator. `STATE` can be either `yes` or `no` for connected and disconnected events respectively.

> Note: The disconnected event may take a few seconds to occur.

#### emu-compass

```
$ pebble emu-compass --heading BEARING [--uncalibrated | --calibrating | --calibrated]
```

Send a compass update event to any running emulator. `BEARING` must be a number between `0` and `359` to be the desired compass bearing. Use any of `--uncalibrated`, `--calibrating`, or `--calibrated` to set the calibration state.

#### emu-battery

```
$ pebble emu-battery [--percent LEVEL] [--charging]
```

Send a battery update event to any running emulator. `LEVEL` must be a number between `0` and `100` to represent the new battery level. The presence of `--charging` will determine whether the charging cable is plugged in.

#### emu-accel

```
$ pebble emu-accel DIRECTION [FILE]
```

Send accelerometer data events to any running emulator. `DIRECTION` can be any of `tilt-left`, `tilt-right`, `tilt-forward`, `tilt-back`, `gravity+x`, `gravity-x`, `gravity+y`, `gravity-y`, `gravity+z`, `gravity-z`, `none` and `custom`. If `custom` is selected, give a `FILE` with one line per reading of comma-separated x, y and z values.

#### transcribe

```
$ pebble transcribe [message] [--error {connectivity,disabled,no-speech-detected}]
```

Run a server that will act as a transcription service. Run it before invoking the [`Dictation`](https://developer.repebble.com/docs/c/Foundation/Dictation.md "Dictation") service in an app. If `message` is provided, the dictation will be successful and that message will be provided. If `--error` is provided, the dictation will fail with the given error. Exactly one of `message` and `--error` is required.

```
$ pebble transcribe "Hello, Pebble!"
```

#### kill

```
$ pebble kill [--force]
```

Kill both the Pebble emulator and phone simulator. `--force` sends `SIGKILL`.

#### emu-time-format

```
pebble emu-time-format --format FORMAT
```

Set the time format of the emulator to either 12-hour or 24-hour format, with a `FORMAT` value of `12h` or `24h` respectively.

#### emu-set-timeline-quick-view

```
$ pebble emu-set-timeline-quick-view STATE
```

Show or hide the Timeline Quick View system overlay. STATE can be `on` or `off`.

#### emu-set-content-size

```
$ pebble emu-set-content-size SIZE
```

Set the system content size on the emulator, as the user does in _Settings_. `SIZE` can be `small`, `medium`, `large` or `x-large`. Read [_Content Size_](https://developer.repebble.com/guides/user-interfaces/content-size.md) for how apps respond to it.

#### emu-set-time

```
$ pebble emu-set-time TIME [--utc]
```

Set the emulator's clock. `TIME` is either `HH:MM:SS` for a time today, or a Unix timestamp in seconds. `--utc` interprets `HH:MM:SS` as UTC rather than local time.

#### emu-button

```
$ pebble emu-button {click,push,release} [BUTTON ...] [--duration MS] [--repeat N] [--interval MS]
```

Press buttons on the emulator from the command line. `click` presses and releases, `push` holds a button down and `release` lets it go. `BUTTON` is one or more of `back`, `up`, `select` and `down`; several buttons are pressed together. `--duration` sets the click length in milliseconds (default 100), `--repeat` the number of clicks (default 1) and `--interval` the gap between them (default 200).

#### wipe

```
$ pebble wipe
```

Delete the data stored for the emulator of every platform in the current SDK, including the flash image that holds installed apps and settings and the phone simulator's PebbleKit JS storage, but not the logged in Pebble account. Run `pebble kill` first so that a running emulator does not keep the old data. To wipe **all** data for every SDK version and log out, specify `--everything`.

### Pebble Account Management

#### login

```
$ pebble login [--status] [--no-open-browser]
```

Sign in to your Pebble account. The command opens a browser window to complete the sign in; `--no-open-browser` prints the URL instead, for use over SSH. Signing in is required for the CloudPebble connection (`--cloudpebble`) and for `pebble publish`. `--status` prints whether you are signed in and whether the account is linked to a Developer Dashboard account, then exits.

#### logout

```
$ pebble logout
```

Logs out the currently logged in Pebble account from this instance of the command line tool.

### Pebble Timeline Interaction

#### insert-pin

```
$ pebble insert-pin FILE [--id ID] [--app-uuid UUID]
```

Insert a JSON pin from `FILE` into the timeline of the connected watch or emulator. `-` reads the pin from standard input. `--id` supplies the pin `id` when the file has none; if both are given they must match. `--app-uuid` sets the pin's parent app when it is not the current project.

#### delete-pin

```
$ pebble delete-pin --id ID
```

Delete a pin previously inserted with `insert-pin`, specifying the same pin `ID`.


---


---

# Testing with the Pebble Mobile App

Source: https://developer.repebble.com/guides/tools-and-resources/testing-with-the-mobile-app/

The `pebble` tool runs its own PebbleKit JS environment next to the emulator, which is enough for most development. Some things only the Pebble mobile app does: the phone-side settings screen that opens configuration pages, the appstore locker, timeline pins created by PebbleKit JS and the real JavaScript runtimes described in [_PebbleKit JS_](https://developer.repebble.com/guides/communication/using-pebblekit-js.md#differences-in-the-pebble-mobile-app). To test those without a watch, the Pebble mobile app can connect to a PebbleOS emulator over TCP in place of a Bluetooth watch.

This needs the PebbleOS emulator built from source, since the Pebble mobile app connects to the emulator's Pebble Protocol port and only one client can use that port at a time. The emulator started by `pebble install --emulator` is already attached to the `pebble` tool's own PebbleKit JS runtime, so it cannot be used.

## Running the PebbleOS Emulator

Follow the build instructions in the [PebbleOS repository](https://github.com/coredevices/pebbleos) to build one of the `qemu_emery`, `qemu_flint` or `qemu_gabbro` boards, then start it:

```
$ pbl configure --board=qemu_emery$ pbl build$ pbl qemu
```

The emulator serves the Pebble Protocol on TCP port 12344 of the computer. The `pebble` tool connects to this port with `--qemu`, so apps can still be installed and their logs read from the command line while the phone is connected:

```
$ pebble install --qemu localhost:12344$ pebble logs --qemu localhost:12344
```

> Note: Only one client can be attached to the emulator's port at a time. When the Pebble mobile app is connected, disconnect it before using `--qemu` from the `pebble` tool, or install apps from the phone instead.

## iOS Simulator

The iOS version of the Pebble mobile app accepts the emulator address as a launch argument. This is only possible from `simctl` or Xcode, so it works in the iOS Simulator and not on an iPhone. Build the app from the [mobileapp repository](https://github.com/coredevices/mobileapp), install it in a booted simulator and launch it with:

```
$ xcrun simctl launch booted coredevices.coreapp -qemu 127.0.0.1:12344
```

The simulator runs on the same computer as the emulator, so `127.0.0.1` is the emulator's address.

## Android

On Android the emulator can be reached from a device or an emulator image connected with `adb`. Forward the emulator's port to the phone, then tell the app to add the emulator as a watch:

```
$ adb reverse tcp:12344 tcp:12344$ adb shell am broadcast -a coredevices.coreapp.ADD_QEMU_WATCH \
    -n coredevices.coreapp/coredevices.coreapp.debug.QemuSetupReceiver \
    --es host 127.0.0.1 --ei port 12344
```

The broadcast is only accepted from `adb`; another app on the phone cannot send it. After the broadcast the emulator appears in the _Devices_ tab like a watch, and the app connects to it.

### Faking a Location

Apps that use `navigator.geolocation` in PebbleKit JS need a location on the phone. On an Android device without GPS reception, or an Android emulator image, set a test location with `adb`. Repeat the last command periodically so the fix does not go stale:

```
$ adb shell appops set com.android.shell android:mock_location allow$ for p in gps fused; do
    adb shell cmd location providers add-test-provider $p
    adb shell cmd location providers set-test-provider-enabled $p true
    adb shell cmd location providers set-test-provider-location $p \
        --location 37.4438,-122.1650
  done
```

## Sideloading Apps

Opening a `.pbw` file on the phone installs it on the connected watch. On Android the Pebble mobile app registers for `.pbw`, `.pbl` and `.pbz` files, so a file received by email, downloaded in the browser or shared from another app opens in the Pebble mobile app. On iOS the app declares the same document types, so a `.pbw` can be opened from the Files app, Mail, AirDrop or a share sheet. The app is added to the locker with the version marked _(sideloaded)_, and it is installed from there like an appstore app.

Sideloaded apps have no appstore listing, so `Pebble.getTimelineToken()` returns nothing, and `Pebble.getAccountToken()` and `Pebble.getWatchToken()` return different values from the ones the same app gets once it is published. Read [_Tokens_](https://developer.repebble.com/guides/communication/using-pebblekit-js.md#tokens) for details.

The simplest way to get a `.pbw` onto a phone during development is still the [_Developer Connection_](https://developer.repebble.com/guides/tools-and-resources/developer-connection.md), which installs the build directly from the `pebble` tool or CloudPebble.


---


---

# C SDK Documentation

Source: https://developer.repebble.com/docs/c/

This is the contents page for the [Pebble C SDK](https://developer.repebble.com/sdk.md). Here you will find information on all the available modules, functions and objects that can be used to create watchapps and watchfaces for Pebble.

The C SDK is broken down into these 5 top level modules. Click on them to browse around the rest of the SDK.

You can also use the search bar at the top of the page to find what you are looking for.

#### [Foundation](https://developer.repebble.com/docs/c/Foundation.md)

The core of the Pebble SDK.

#### [Graphics](https://developer.repebble.com/docs/c/Graphics.md)

Low-level drawing routines.

#### [User Interface](https://developer.repebble.com/docs/c/User_Interface.md)

Everything related to user interface.

#### [Worker](https://developer.repebble.com/docs/c/Worker.md)

Run a background worker alongside the foreground app to collect data or respond to events while the app is not running. See the [Background Worker](https://developer.repebble.com/guides/events-and-services/background-worker.md) guide.

#### [Standard C](https://developer.repebble.com/docs/c/Standard_C.md)

&nbsp;


---


---

# DataLogging

Source: https://developer.repebble.com/docs/c/Foundation/DataLogging/

Enables logging data asynchronously to a mobile app

In Pebble OS, data logging is a data storage and transfer subsystem that allows watchapps to save data on non-volatile storage devices when the phone is not available to process it. The API provides your watchapp with a mechanism for short-term data buffering for asynchronous data transmission to a mobile app.

Using this API, your Pebble watchapp can create an arbitrary number of logs, but you’re limited in the amount of storage space you can use. Note that approximately 640K is available for data logging, which is shared among all watchapps that use it. This value is subject to change in the future. When the data spool is full, an app will start overwriting its own data. An app cannot overwrite another apps's data. However, the other app might have 0 bytes for data logging.

Your app can log data to a session. Every new block of data is appended to the session. The data is then sent to the associated phone application at the earliest convenience. If a phone is available, the data is sent directly to the phone. Otherwise, it is saved to the watch storage until the watch is connected to a phone.

For example:

To create a data logging session for 4-byte unsigned integers with a tag of 0x1234, you would do this:

```
DataLoggingSessionRef logging\_session = data\_logging\_create(0x1234, DATA\_LOGGING\_UINT, 4,false);// Fake creating some data and logging it to the session.uint32\_t data[] = { 1, 2, 3};data\_logging\_log(logging\_session, &data, 3);// Fake creating more data and logging that as well.uint32\_t data2[] = { 1, 2 };data\_logging\_log(logging\_session, &data, 2);// When we don't need to log anything else, we can close off the session.data\_logging\_finish(logging\_session);
```

## Function Documentation

DataLoggingSessionRef data\_logging\_create([uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) tag, [DataLoggingItemType](https://developer.repebble.com/docs/c/Foundation/DataLogging.md#DataLoggingItemType) item\_type, [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) item\_length, bool resume)

Create a new data logging session.

#### Parameters
 tag

A tag associated with the logging session.

 item\_type

The type of data stored in this logging session

 item\_length

The size of a single data item in bytes

 resume

True if we want to look for a logging session of the same tag and resume logging to it. If this is false and a session with the specified tag exists, that session will be closed and a new session will be opened.

#### Returns

An opaque reference to the data logging session

void data\_logging\_finish(DataLoggingSessionRef logging\_session)

Finish up a data logging\_session. Logging data is kept until it has successfully been transferred over to the phone, but no data may be added to the session after this function is called.

#### Parameters
 logging\_session

a reference to the data logging session previously allocated using data\_logging\_create

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

[DataLoggingResult](https://developer.repebble.com/docs/c/Foundation/DataLogging.md#DataLoggingResult) data\_logging\_log(DataLoggingSessionRef logging\_session, const void \* data, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) num\_items)

Add data to the data logging session. If a phone is available, the data is sent directly to the phone. Otherwise, it is saved to the watch storage until the watch is connected to a phone.

#### Parameters
 logging\_session

a reference to the data logging session you want to add the data to

 data

a pointer to the data buffer that contains multiple items

 num\_items

the number of items to log. This means data must be at least (num\_items \* item\_length) long in bytes

#### Returns

DATA\_LOGGING\_SUCCESS on success

DATA\_LOGGING\_NOT\_FOUND if the logging session is invalid

DATA\_LOGGING\_CLOSED if the sesion is not active

DATA\_LOGGING\_BUSY if the sesion is not available for writing

DATA\_LOGGING\_INVALID\_PARAMS if num\_items is 0 or data is NULL

[DataLoggingResult](https://developer.repebble.com/docs/c/Foundation/DataLogging.md#DataLoggingResult) data\_logging\_log(DataLoggingSessionRef logging\_session, const void \* data, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) num\_items)

Add data to the data logging session. If a phone is available, the data is sent directly to the phone. Otherwise, it is saved to the watch storage until the watch is connected to a phone.

#### Parameters
 logging\_session

a reference to the data logging session you want to add the data to

 data

a pointer to the data buffer that contains multiple items

 num\_items

the number of items to log. This means data must be at least (num\_items \* item\_length) long in bytes

#### Returns

DATA\_LOGGING\_SUCCESS on success

DATA\_LOGGING\_NOT\_FOUND if the logging session is invalid

DATA\_LOGGING\_CLOSED if the sesion is not active

DATA\_LOGGING\_BUSY if the sesion is not available for writing

DATA\_LOGGING\_INVALID\_PARAMS if num\_items is 0 or data is NULL

[DataLoggingResult](https://developer.repebble.com/docs/c/Foundation/DataLogging.md#DataLoggingResult) data\_logging\_log(DataLoggingSessionRef logging\_session, const void \* data, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) num\_items)

Add data to the data logging session. If a phone is available, the data is sent directly to the phone. Otherwise, it is saved to the watch storage until the watch is connected to a phone.

#### Parameters
 logging\_session

a reference to the data logging session you want to add the data to

 data

a pointer to the data buffer that contains multiple items

 num\_items

the number of items to log. This means data must be at least (num\_items \* item\_length) long in bytes

#### Returns

DATA\_LOGGING\_SUCCESS on success

DATA\_LOGGING\_NOT\_FOUND if the logging session is invalid

DATA\_LOGGING\_CLOSED if the session is not active

DATA\_LOGGING\_BUSY if the session is not available for writing

DATA\_LOGGING\_INVALID\_PARAMS if num\_items is 0 or data is NULL

## Enum Documentation

enum DataLoggingItemType

The different types of session data that Pebble supports. This type describes the type of a singular item in the data session. Every item in a given session is the same type and size.

#### Enumerators
DATA\_LOGGING\_BYTE\_ARRAY

Array of bytes. Remember that this is the type of a single item in the logging session, so using this type means you'll be logging multiple byte arrays (each a fixed length described by item\_length) for the duration of the session.

DATA\_LOGGING\_UINT

Unsigned integer. This may be a 1, 2, or 4 byte integer depending on the item\_length parameter.

DATA\_LOGGING\_INT

Signed integer. This may be a 1, 2, or 4 byte integer depending on the item\_length parameter.

enum DataLoggingResult

Enumerated values describing the possible outcomes of data logging operations.

#### Enumerators
DATA\_LOGGING\_SUCCESS

Successful operation.

DATA\_LOGGING\_BUSY

Someone else is writing to this logging session.

DATA\_LOGGING\_FULL

No more space to save data.

DATA\_LOGGING\_NOT\_FOUND

The logging session does not exist.

DATA\_LOGGING\_CLOSED

The logging session was made inactive.

DATA\_LOGGING\_INVALID\_PARAMS

An invalid parameter was passed to one of the functions.

DATA\_LOGGING\_INTERNAL\_ERR

An internal error occurred.

## Typedef Documentation

 typedef void \* DataLoggingSessionRef


---


---

# Logging

Source: https://developer.repebble.com/docs/c/Foundation/Logging/

Functions related to logging from apps.

This module contains the functions necessary to log messages through Bluetooth.

## Function Documentation

void app\_log(uint8\_t log\_level, const char \* src\_filename, int src\_line\_number, const char \* fmt, ...)

## Enum Documentation

enum AppLogLevel

Suggested log level values.

#### Enumerators
APP\_LOG\_LEVEL\_ERROR

Error level log message.

APP\_LOG\_LEVEL\_WARNING

Warning level log message.

APP\_LOG\_LEVEL\_INFO

Info level log message.

APP\_LOG\_LEVEL\_DEBUG

Debug level log message.

APP\_LOG\_LEVEL\_DEBUG\_VERBOSE

Verbose Debug level log message.

## Macro Definition Documentation

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define APP\_LOG ( level, fmt, args...)

A helper macro that simplifies the use of the app\_log function.

#### Parameters
 level

The log level to log output as

 fmt

A C formatting string

 args

The arguments for the formatting string

#define APP\_LOG ( level, fmt, args...)

A helper macro that simplifies the use of the app\_log function.

#### Parameters
 level

The log level to log output as

 fmt

A C formatting string

 args

The arguments for the formatting string

#define APP\_LOG ( level, fmt, args...)

A helper macro that simplifies the use of the app\_log function.

#### Parameters
 level

The log level to log output as

 fmt

A C formatting string

 args

The arguments for the formatting string


---


---

# Platform

Source: https://developer.repebble.com/docs/c/Foundation/Platform/

## Enum Documentation

enum PlatformType

#### Enumerators
PlatformTypeAplitePlatformTypeBasaltPlatformTypeChalkPlatformTypeDioritePlatformTypeEmeryPlatformTypeFlintPlatformTypeGabbro

## Macro Definition Documentation

#define PBL\_PLATFORM\_TYPE\_CURRENT PlatformTypeEmery

#define PBL\_PLATFORM\_SWITCH\_DEFAULT ( PLAT, DEFAULT, APLITE, BASALT, CHALK, DIORITE, EMERY, FLINT, GABBRO)

#define PBL\_PLATFORM\_SWITCH ( PLAT, APLITE, BASALT, CHALK, DIORITE, EMERY, FLINT, GABBRO)


---


---

# FirmwareMetadataPlatform Constants Reference

Source: https://developer.repebble.com/docs/pebblekit-ios/Constants/FirmwareMetadataPlatform/

| Declared in | PBFirmwareMetadata.h |

### FirmwareMetadataPlatform

Values specifying the Pebble hardware platform variant.

#### Definition
`typedef NS_ENUM(uint8_t, FirmwareMetadataPlatform ) {    FirmwareMetadataPlatformUnknown = 0,    FirmwareMetadataPlatformPebbleOneEV1 = 1,    FirmwareMetadataPlatformPebbleOneEV2 = 2,    FirmwareMetadataPlatformPebbleOneEV2_3 = 3,    FirmwareMetadataPlatformPebbleOneEV2_4 = 4,    FirmwareMetadataPlatformPebbleOnePointFive = 5,    FirmwareMetadataPlatformPebbleTwoPointZero = 6,    FirmwareMetadataPlatformPebbleSnowyEVT2 = 7,    FirmwareMetadataPlatformPebbleSnowyDVT = 8,    FirmwareMetadataPlatformPebbleSpaldingEVT = 9,    FirmwareMetadataPlatformPebbleBobbySmilesPVT = 10,    FirmwareMetadataPlatformPebbleSpalding = 11,    FirmwareMetadataPlatformPebbleSilkEVT = 12,    FirmwareMetadataPlatformPebbleRobertEVT = 13,    FirmwareMetadataPlatformPebbleSilk = 14,    FirmwareMetadataPlatformPebbleOneBigboard = 0 xff,    FirmwareMetadataPlatformPebbleOneBigboard2 = 0 xfe,    FirmwareMetadataPlatformPebbleSnowyBigboard = 0 xfd,    FirmwareMetadataPlatformPebbleSnowyBigboard2 = 0 xfc,    FirmwareMetadataPlatformPebbleSpaldingBigboard = 0 xfb,    FirmwareMetadataPlatformPebbleSilkBigboard = 0 xfa,    FirmwareMetadataPlatformPebbleRobertBigboard = 0 xf9,    FirmwareMetadataPlatformPebbleSilkBigboard2 = 0 xf8,    FirmwareMetadataPlatformPebbleRobertBigboard2 = 0 xf7, };`

#### Constants
`FirmwareMetadataPlatformUnknown`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleOneEV1`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleOneEV2`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleOneEV2_3`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleOneEV2_4`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleOnePointFive`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleTwoPointZero`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleSnowyEVT2`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleSnowyDVT`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleSpaldingEVT`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleBobbySmilesPVT`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleSpalding`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleSilkEVT`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleRobertEVT`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleSilk`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleOneBigboard`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleOneBigboard2`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleSnowyBigboard`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleSnowyBigboard2`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleSpaldingBigboard`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleSilkBigboard`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleRobertBigboard`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleSilkBigboard2`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

`FirmwareMetadataPlatformPebbleRobertBigboard2`

Values specifying the Pebble hardware platform variant.

Declared In `PBFirmwareMetadata.h`.

#### Declared In

`PBFirmwareMetadata.h`


---


---

# PBDataLoggingService Class Reference

Source: https://developer.repebble.com/docs/pebblekit-ios/Classes/PBDataLoggingService/

| Inherits from | NSObject |
| Declared in | PBDataLoggingService.h |

## Overview

The data logging service. Assign a [delegate](#//api/name/delegate) object in order to receive data from your watchapp.

### delegate

The delegate that has the responsility of handling callbacks from the data logging service.

`@property (atomic, readwrite, weak) id<PBDataLoggingServiceDelegate> delegate`

#### Declared In

`PBDataLoggingService.h`

### –&nbsp;setDelegateQueue:

Sets the queue on which [delegate](#//api/name/delegate) methods will be executed. Callbacks are intended to be processed in the order as they come in, so it you must use a serial queue. If set to nil (default) the main queue is used.

`- (void)setDelegateQueue:(dispatch_queue_t)delegateQueue`

#### Parameters
_delegateQueue_The queue on which the delegate methods will be executed.

#### Declared In

`PBDataLoggingService.h`

### –&nbsp;pollForData

Query the latestConnectedWatch for data logging data. ( **Deprecated:** Use pollForDataFromWatch:)

`- (void)pollForData`

#### Declared In

`PBDataLoggingService.h`

### –&nbsp;pollForDataFromWatch:

Query the watch for data logging data.

`- (void)pollForDataFromWatch:(PBWatch *)watch`

#### Parameters
_watch_The watch to query data from.

#### Declared In

`PBDataLoggingService.h`


---


---

# PBDataLoggingServiceDelegate Protocol Reference

Source: https://developer.repebble.com/docs/pebblekit-ios/Protocols/PBDataLoggingServiceDelegate/

| Conforms to | NSObject |
| Declared in | PBDataLoggingService.h |

## Overview

Data logging delegate protocol. The object that implements this protocol is responsible for handling incoming data.

### –&nbsp;dataLoggingService:hasByteArrays:numberOfItems:forDataLoggingSession:

Called by the service every time there is data available that has not been consumed yet.

`- (BOOL)dataLoggingService:(PBDataLoggingService *)service hasByteArrays:(const uint8_t *const)bytes numberOfItems:(uint16_t)numberOfItems forDataLoggingSession:(PBDataLoggingSessionMetadata *)session`

#### Parameters
_service_The data logging service._bytes_Pointer to the array of bytes. The array contains (numberOfItems \* session.itemSize) bytes._numberOfItems_The number of items that the array contains._session_The metadata of the session.

#### Return Value

YES if the data was consumed and the service can discard the data. Return NO if the data was not be consumed after the method returned. If NO is returned, the next time this callback is invoked for the session, the data argument will (also) contain the data of the items of the previous invocation of the callback.

#### Declared In

`PBDataLoggingService.h`

### –&nbsp;dataLoggingService:hasUInt8s:numberOfItems:forDataLoggingSession:

Called by the service every time there is data available that has not been consumed yet.

`- (BOOL)dataLoggingService:(PBDataLoggingService *)service hasUInt8s:(const uint8_t [])data numberOfItems:(uint16_t)numberOfItems forDataLoggingSession:(PBDataLoggingSessionMetadata *)session`

#### Parameters
_service_The data logging service._data_Pointer to the array of UInt8`s._numberOfItems_The number of items that the array contains._session_The metadata of the session.

#### Return Value

YES if the data was consumed and the service can discard the data. Return NO if the data was not be consumed after the method returned. If NO is returned, the next time this callback is invoked for the session, the data argument will (also) contain the data of the items of the previous invocation of the callback.

#### Declared In

`PBDataLoggingService.h`

### –&nbsp;dataLoggingService:hasUInt16s:numberOfItems:forDataLoggingSession:

Called by the service every time there is data available that has not been consumed yet.

`- (BOOL)dataLoggingService:(PBDataLoggingService *)service hasUInt16s:(const uint16_t [])data numberOfItems:(uint16_t)numberOfItems forDataLoggingSession:(PBDataLoggingSessionMetadata *)session`

#### Parameters
_service_The data logging service._data_Pointer to the array of UInt16`s._numberOfItems_The number of items that the array contains._session_The metadata of the session.

#### Return Value

YES if the data was consumed and the service can discard the data. Return NO if the data was not be consumed after the method returned. If NO is returned, the next time this callback is invoked for the session, the data argument will (also) contain the data of the items of the previous invocation of the callback.

#### Declared In

`PBDataLoggingService.h`

### –&nbsp;dataLoggingService:hasUInt32s:numberOfItems:forDataLoggingSession:

Called by the service every time there is data available that has not been consumed yet.

`- (BOOL)dataLoggingService:(PBDataLoggingService *)service hasUInt32s:(const uint32_t [])data numberOfItems:(uint16_t)numberOfItems forDataLoggingSession:(PBDataLoggingSessionMetadata *)session`

#### Parameters
_service_The data logging service._data_Pointer to the array of UInt32`s._numberOfItems_The number of items that the array contains._session_The metadata of the session.

#### Return Value

YES if the data was consumed and the service can discard the data. Return NO if the data was not be consumed after the method returned. If NO is returned, the next time this callback is invoked for the session, the data argument will (also) contain the data of the items of the previous invocation of the callback.

#### Declared In

`PBDataLoggingService.h`

### –&nbsp;dataLoggingService:hasSInt8s:numberOfItems:forDataLoggingSession:

Called by the service every time there is data available that has not been consumed yet.

`- (BOOL)dataLoggingService:(PBDataLoggingService *)service hasSInt8s:(const int8_t [])data numberOfItems:(uint16_t)numberOfItems forDataLoggingSession:(PBDataLoggingSessionMetadata *)session`

#### Parameters
_service_The data logging service._data_Pointer to the array of SInt8`s._numberOfItems_The number of items that the array contains._session_The metadata of the session.

#### Return Value

YES if the data was consumed and the service can discard the data. Return NO if the data was not be consumed after the method returned. If NO is returned, the next time this callback is invoked for the session, the data argument will (also) contain the data of the items of the previous invocation of the callback.

#### Declared In

`PBDataLoggingService.h`

### –&nbsp;dataLoggingService:hasSInt16s:numberOfItems:forDataLoggingSession:

Called by the service every time there is data available that has not been consumed yet.

`- (BOOL)dataLoggingService:(PBDataLoggingService *)service hasSInt16s:(const int16_t [])data numberOfItems:(uint16_t)numberOfItems forDataLoggingSession:(PBDataLoggingSessionMetadata *)session`

#### Parameters
_service_The data logging service._data_Pointer to the array of SInt16`s._numberOfItems_The number of items that the array contains._session_The metadata of the session.

#### Return Value

YES if the data was consumed and the service can discard the data. Return NO if the data was not be consumed after the method returned. If NO is returned, the next time this callback is invoked for the session, the data argument will (also) contain the data of the items of the previous invocation of the callback.

#### Declared In

`PBDataLoggingService.h`

### –&nbsp;dataLoggingService:hasSInt32s:numberOfItems:forDataLoggingSession:

Called by the service every time there is data available that has not been consumed yet.

`- (BOOL)dataLoggingService:(PBDataLoggingService *)service hasSInt32s:(const int32_t [])data numberOfItems:(uint16_t)numberOfItems forDataLoggingSession:(PBDataLoggingSessionMetadata *)session`

#### Parameters
_service_The data logging service._data_Pointer to the array of SInt32`s._numberOfItems_The number of items that the array contains._session_The metadata of the session.

#### Return Value

YES if the data was consumed and the service can discard the data. Return NO if the data was not be consumed after the method returned. If NO is returned, the next time this callback is invoked for the session, the data argument will (also) contain the data of the items of the previous invocation of the callback.

#### Declared In

`PBDataLoggingService.h`

### –&nbsp;dataLoggingService:sessionDidFinish:

Called by the service every time a session is finished. This is guaranteed to be called only after all data has been received and consumed by the application.

`- (void)dataLoggingService:(PBDataLoggingService *)service sessionDidFinish:(PBDataLoggingSessionMetadata *)session`

#### Parameters
_service_The data logging service._session_The metadata of the session.

#### Declared In

`PBDataLoggingService.h`


---


---

# PBDataLoggingSessionMetadata Class Reference

Source: https://developer.repebble.com/docs/pebblekit-ios/Classes/PBDataLoggingSessionMetadata/

| Inherits from | NSObject |
| Conforms to | NSCopying  
NSSecureCoding |
| Declared in | PBDataLoggingService.h |

## Overview

The metadata of a data logging session. Used to identify a session.

### tag

A tag associated with the session.

`@property (nonatomic, readonly) uint32_t tag`

#### Declared In

`PBDataLoggingService.h`

### timestamp

The timestamp of the moment the session was created by the watchapp.

`@property (nonatomic, readonly) uint32_t timestamp`

#### Declared In

`PBDataLoggingService.h`

### type

The type of data stored in this session.

`@property (nonatomic, readonly) PBDataLoggingType type`

#### Declared In

`PBDataLoggingService.h`

### itemSize

The size of a data item.

`@property (nonatomic, readonly) uint16_t itemSize`

#### Declared In

`PBDataLoggingService.h`

### serialNumber

The serial number of the watch that created the sessions.

`@property (nonatomic, copy, readonly) NSString *serialNumber`

#### Declared In

`PBDataLoggingService.h`

### +&nbsp;metadataWithTag:timestamp:type:itemSize:serialNumber:

Creates a new data logging session metadata object, given all its property values. This method is provided to create a metadata object that can be used to compare it with a metadata object that is passed into one of the [PBDataLoggingServiceDelegate](../../Protocols/PBDataLoggingServiceDelegate/) methods.

`+ (instancetype)metadataWithTag:(uint32_t)tag timestamp:(uint32_t)timestamp type:(PBDataLoggingType)type itemSize:(uint16_t)itemSize serialNumber:(NSString *)serialNumber`

#### Parameters
_tag_The tag associated with the session_timestamp_The timestamp of the creation of the session_type_The type of data stored in the session_itemSize_The size of a data item_serialNumber_The serial number of the watch that created the session

#### Return Value

A session metadata object with the specified information

#### Declared In

`PBDataLoggingService.h`

### –&nbsp;isEqual:

Tests the equality of the recipient and the given object.

`- (BOOL)isEqual:(nullable id)object`

#### Parameters
_object_The object to check against.

#### Return Value

`YES` if all the property values of the receiver are equal to the property values of the other object.

#### Discussion

This method can be used to compare two sessions’ metadata objects to check whether they are referring to the same session or not.

#### Declared In

`PBDataLoggingService.h`

### –&nbsp;isEqualToDataLoggingSessionMetadata:

Tests the equality of two data logging sessions’ metadata objects.

`- (BOOL)isEqualToDataLoggingSessionMetadata:(PBDataLoggingSessionMetadata *)sessionMetadata`

#### Parameters
_sessionMetadata_The session metadata to compare against.

#### Return Value

`YES` if all the property values of the receiver are equal to the property values of the given session.

#### Discussion

This method can be used to compare two sessions’ metadata objects to check whether they are referring to the same session or not.

**Note:** Equivalent to [[PBDataLoggingSessionMetadata isEqual:]](#//api/name/isEqual:)

#### Declared In

`PBDataLoggingService.h`


---


---

# PBDataLoggingType Constants Reference

Source: https://developer.repebble.com/docs/pebblekit-ios/Constants/PBDataLoggingType/

| Declared in | PBDataLoggingService.h |

### PBDataLoggingType

Data logging datatypes.

#### Definition
`typedef NS_ENUM(uint8_t, PBDataLoggingType ) {    PBDataLoggingTypeByteArray = 0,    PBDataLoggingTypeUInt = 2,    PBDataLoggingTypeInt = 3, };`

#### Constants
`PBDataLoggingTypeByteArray`

Data logging datatypes.

Declared In `PBDataLoggingService.h`.

`PBDataLoggingTypeUInt`

Data logging datatypes.

Declared In `PBDataLoggingService.h`.

`PBDataLoggingTypeInt`

Data logging datatypes.

Declared In `PBDataLoggingService.h`.

#### Declared In

`PBDataLoggingService.h`


---


---

# PBPebbleKitLogging Class Reference

Source: https://developer.repebble.com/docs/pebblekit-ios/Classes/PBPebbleKitLogging/

| Inherits from | NSObject |
| Declared in | PBLog+Public.h |

## Overview

Every log produced by PebbleKit will be sent through this type.

By default the logs are simply sent to `NSLog`, but the callback can be overriden to send the logs to another logging facility.

The maximum log level can be also modified. The default callback handles the log level automatically, but any customized logging callbacks will need to handle the log level themselves.

It is advised to call these methods before making any other calls to PebbleKit, for example in your AppDelegate’s `application:willFinishLaunchingWithOptions:` before state restoration happens.

### +&nbsp;setLogLevel:

Configures which events should be logged.

`+ (void)setLogLevel:(PBPebbleKitLogLevel)logLevel`

#### Parameters
_logLevel_One of the values in PBPebbleKitLogLevel, which will be the maximum level that will be logged. You can use PBPebbleKitLogLevelOff to disable all logging.

#### Declared In

`PBLog+Public.h`

### +&nbsp;setLoggingCallback:

Sets a [new](#//api/name/new) logging callback that will be invoked for each of the log records emitted by PebbleKit.

`+ (void)setLoggingCallback:(nullable PBPebbleKitLoggingCallback)loggingCallback`

#### Parameters
_loggingCallback_A block that will be invoked for each of the log records emitted by PebbleKit. Set this value to nil to return to the default NSLog logging.

#### Declared In

`PBLog+Public.h`

### +&nbsp;new

You should not create instances of this type.

`+ (instancetype)new`

#### Discussion

**Note:** You should not create instances of this type.

#### Declared In

`PBLog+Public.h`

### –&nbsp;init

You should not create instances of this type.

`- (instancetype)init`

#### Discussion

**Note:** You should not create instances of this type.

#### Declared In

`PBLog+Public.h`


---


---

# PBPebbleKitLoggingCallback Block Reference

Source: https://developer.repebble.com/docs/pebblekit-ios/Blocks/PBPebbleKitLoggingCallback/

| Declared in | PBLog+Public.h |

#### Block Definition

### PBPebbleKitLoggingCallback

A logging callback invoked whenever PebbleKit wants to add some message to the log.

`typedef void (^PBPebbleKitLoggingCallback) (BOOL asynchronous, PBPebbleKitLogLevel level, PBPebbleKitLogFlag flag, NSInteger context, const char, * file, const char, * function, NSUInteger line, id __nullable, tag ,, NSString *format, va_list args)`

#### Discussion

It’s important to notice that your logging callback should not block if possible, unless the asynchronous flag is NO, in which case blocking is allowed.

**Note:** See CocoaLumberjack documentation for more information about the usage of the paramaters and what they exactly mean: [https://github.com/CocoaLumberjack/CocoaLumberjack/tree/master/Documentation](https://github.com/CocoaLumberjack/CocoaLumberjack/tree/master/Documentation)

#### Declared In
`PBLog+Public.h`


---


---

# SDK Documentation

Source: https://developer.repebble.com/docs/

Welcome to the API Documentation section of the Pebble Developers site!

Here you will find complete listings of all the classes, objects, methods and functions available across all the parts of the Pebble API.

## Pebble Smartwatch APIs

Pebble's smartwatch APIs provide developers with a means of developing applications that run natively on Pebble smartwatches.

### [Pebble C API](https://developer.repebble.com/docs/c.md)

The Pebble C API, used for creating native **watchapps and watchfaces** in C. The Pebble C API can be used in combination with _any_ of the PebbleKit APIs listed below to extend the application's functionality.

### [Moddable API (Alloy)](https://www.moddable.com/documentation/readme)

Alloy is a modern JavaScript framework for building native Pebble **watchapps and watchfaces** , based on the Moddable SDK. It provides a rich set of APIs for creating complex user interfaces, accessing sensors, and communicating with the phone. Alloy is actively developed with new features and improvements.

## PebbleKit APIs

The PebbleKit APIs provides developers with a means to extend their application's functionality by communicating with an application on the mobile device it is paired to.

### [PebbleKit JS](https://developer.repebble.com/docs/pebblekit-js.md)

PebbleKit JS enables developers to extend their Pebble projects by adding a JavaScript component that is managed by the Pebble mobile app. PebbleKit JS is capable of bidirectional communication with with application running on the Pebble smartwatch

### [PebbleKit iOS](https://developer.repebble.com/docs/pebblekit-ios.md)

PebbleKit iOS is an Objective-C library that enables developers to create companion apps for iOS devices that are capable for bi-directional communication with their Pebble API projects.

### [PebbleKit Android](https://github.com/pebble-dev/PebbleKitAndroid2)

PebbleKit Android is a Java library that enables developers to create companion apps for Android devices that are capable for bi-directional communication with their Pebble API projects.


---


---

# Logging

Source: https://developer.repebble.com/pebbleos/docs/subsystems/logging/

`subsys/logging/` passes leveled log messages to backends, such as the serial console and a circular buffer in flash. Its public API is `include/pbl/logging/logging.h`; the [API reference](https://developer.repebble.com/pebbleos/apidoc/d8/dff/group__logging.html) covers every macro.

## Levels

Use the level-named macros as their names suggest: `PBL_LOG_ERR()` and `PBL_LOG_WRN()` for errors and warnings, `PBL_LOG_DBG()` for routine lifecycle and state-transition messages, and `PBL_LOG_INFO()` only for events that deserve attention in a default-level capture. A code path that can fire repeatedly in normal use must not log at INFO.

## Modules

A source file can belong to a log module with its own Kconfig level. Declare the level with the Kconfig template:

```
module = TASK_WDT
module-str = Task watchdogsource "subsys/logging/Kconfig.template.log\_level"
```

and bind the file to it:

```
#include \<pbl/logging/logging.h\>PBL\_LOG\_MODULE\_DEFINE(task\_wdt, CONFIG\_TASK\_WDT\_LOG\_LEVEL);PBL\_LOG\_DBG("channel %d armed", id);
```

Messages above the module level are compiled out. Files without a module use the default level.

## Backends

A backend receives every message at or below its level, in the context of the caller. It is defined anywhere in the firmware with `PBL_LOG_BACKEND_DEFINE()` from `include/pbl/logging/backend.h`, and provides a `process` operation, plus optional `init` (run by `pbl_log_init()`) and `panic` (run by `pbl_log_panic()` before a software reset) operations:

```
#include \<pbl/logging/backend.h\>static void prv\_process(const struct pbl\_log\_backend \*backend,const struct pbl\_log\_msg \*msg) {...}static const struct pbl\_log\_backend\_api s\_api = {.process = prv\_process,};PBL\_LOG\_BACKEND\_DEFINE(mine, s\_api, LOG\_LEVEL\_INFO, true);
```

Messages carry flags: `PBL_LOG_MSG_ASYNC` when the message may be written later, and `PBL_LOG_MSG_FAULT` for messages from fault handlers, where OS services are unavailable. Messages logged by apps carry the app UUID. A backend skips the messages it cannot handle in the current context.

Backends start enabled unless defined otherwise, and are enabled, disabled and given a level at runtime with `pbl_log_backend_enable()`, `pbl_log_backend_disable()` and `pbl_log_backend_set_level()`. The `log backends` shell command lists them, and `log level <backend> [level]` reads or sets a level.

| 

Backend

 | 

Option

 | 

Writes

 |
| --- | --- | --- |
| 

`uart`

 | 

`CONFIG_LOG_BACKEND_UART`

 | 

Text lines on the serial console, above the shell prompt

 |
| 

`flash`

 | 

`CONFIG_LOG_BACKEND_FLASH`

 | 

The debug flash region, one generation per boot; not app or fault messages

 |
| 

`app_log`

 | 

`CONFIG_SERVICE_APP_LOG_ENDPOINT`

 | 

App messages to the phone, while it asks for them

 |

Each backend in `subsys/logging/backends/` takes its initial level from `CONFIG_LOG_BACKEND_<BACKEND>_LEVEL_<LEVEL>`.

## Hashing

With `CONFIG_LOG_HASHED`, which the firmware enables, format strings are replaced by tokens at build time: the binary only carries a hash and the arguments, and the console dehashes them with the dictionary the build writes (see [pbl console](https://developer.repebble.com/pebbleos/docs/pbl/console.md)). A hashed message takes at most 7 conversions, 2 of them `%s`, 32-bit arguments and no `%%`; do not mix `%s` with `%x` or `%X` in one message.

## Configuration
`CONFIG_DEFAULT_LOG_LEVEL_<LEVEL>`:

Default log level, where `<LEVEL>` is one of `ERROR`, `WARNING`, `INFO` (default), `DEBUG` or `DEBUG_VERBOSE`.

`CONFIG_LOG_HASHED`:

Hash log messages. This saves ROM, but logs need the dictionary of the build to decode.

`CONFIG_<MODULE>_LOG_LEVEL_RUNTIME=y`:

Keep all log messages of a module in the image and filter them at runtime, using `CONFIG_<MODULE>_LOG_LEVEL` as the initial level. The level is changed with `PBL_LOG_MODULE_LEVEL_SET(name, level)` and read with `PBL_LOG_MODULE_LEVEL_GET(name)`, where `name` is the one given to `PBL_LOG_MODULE_DEFINE`. Messages accepted by the module level skip the backend level filters. This increases ROM usage for that module.

The **Settings → System → Debugging → Vibe Log Info** preference sets the alert UI, vibe score and vibe pattern modules to DEBUG, so their traces reach bug reports. Normal firmware enables runtime levels for these modules by default. Disabling the preference restores each module’s configured level; the preference is also applied at boot. Recovery firmware keeps compile-time logging by default.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/subsystems/logging.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/subsystems/logging.md).


---


---

# Pebble protocol

Source: https://developer.repebble.com/pebbleos/docs/subsystems/pp/

The Pebble protocol carries messages between the watch and the Pebble mobile app (notifications, firmware updates, app installs, settings sync, …), which also relays what third party phone apps exchange with their watch apps. Every message is addressed to an _endpoint_, a 16-bit ID naming the service that handles it, such as Put Bytes or BlobDB.

`subsys/pp/` implements it. Its public API is in `include/pbl/pp/`:

| 

Header

 | 

For

 |
| --- | --- |
| 

`protocol.h`

 | 

Wire definitions: message header, endpoint IDs, capabilities

 |
| 

`session.h`

 | 

Finding sessions, their capabilities, session listeners

 |
| 

`send.h`

 | 

Queueing outbound messages

 |
| 

`endpoint.h`

 | 

Handling inbound messages

 |
| 

`transport.h`

 | 

Links that carry sessions

 |
| 

`main.h`

 | 

The main thread, which the application provides

 |
| 

`transports/*.h`

 | 

Entry points of each transport for the code that drives its link

 |

- [Wire protocol](https://developer.repebble.com/pebbleos/docs/subsystems/pp/protocol.md)
- [Transports](https://developer.repebble.com/pebbleos/docs/subsystems/pp/transports.md)

[Wire protocol](https://developer.repebble.com/pebbleos/docs/subsystems/pp/protocol.md) describes the messages on the wire, and [Transports](https://developer.repebble.com/pebbleos/docs/subsystems/pp/transports.md) the links that carry them.

## Layers

The subsystem has three layers, each knowing only the one below:

```
flowchart TB
  subgraph users["Endpoints, senders, listeners"]
    direction LR
    pb["Put Bytes"]
    blob["BlobDB"]
    music["Music"]
    more["..."]
  end
  subgraph core["Sessions (subsys/pp)"]
    direction LR
    rx["Receive<br/>header parsing,<br/>endpoint lookup"]
    tx["Send queue<br/>send buffers, jobs"]
    sess["Session registry<br/>lookup, capabilities,<br/>listeners"]
  end
  subgraph transports["Transports (subsys/pp/transports)"]
    direction LR
    gatt["GATT<br/>(PPoGATT)"]
    console["Console"]
  end
  users --> core
  core --> transports
  gatt --- ble["Kernel LE client"]
  console --- cons["Console frames"]

  classDef app fill:#fa4a36,stroke:#fa4a36,color:#ffffff
  classDef system fill:#fd8a7c,stroke:#fd8a7c,color:#171717
  classDef base fill:#525252,stroke:#525252,color:#ffffff
  class pb,blob,music,more app
  class rx,tx,sess system
  class gatt,console,ble,cons base
```

- Endpoints and senders use sessions and know nothing about transports.

- Sessions parse, dispatch and queue messages, and know nothing about the links.

- Transports move bytes over a link and open and close sessions. The code that drives each link (the kernel LE client, the console) calls its transport through the transport’s header. The firmware adds a transport of its own for the emulator’s serial link.

## Sessions

A session is a Pebble protocol connection with the Pebble mobile app over one transport. It has a destination:

| 

Destination

 | 

Traffic

 |
| --- | --- |
| 

System

 | 

The system’s only

 |
| 

Hybrid

 | 

The system’s and that of PebbleKit apps, which the mobile app relays

 |

`pbl_pp_session_get_system()` returns the session. When more than one is open, for example the console next to PPoGATT during development, the one on the transport with the highest priority wins. `pbl_pp_session_get_app()` returns the session that carries PebbleKit traffic, a hybrid one. The `app_session` service applies this to the running app, and gives PebbleKit JS apps the system session.

Opening a session closes the existing one through its transport, unless either is on a _shared_ transport like the console. This keeps one Pebble mobile app connection at a time: when the app comes back over another link, or relaunches after a crash, the last session to open wins.

```
stateDiagram-v2
  direction LR
  [*] --> Open: pbl_pp_session_open()
  Open --> Open: messages, capabilities
  Open --> Closed: pbl_pp_session_close()<br/>by its transport
  Open --> Closed: a new system session<br/>closes it
  Closed --> [*]
```

When a session opens, it asks the phone for its version and capabilities (see [Version and capabilities](https://developer.repebble.com/pebbleos/docs/subsystems/pp/protocol.md#pp-version)). Code checks them with `pbl_pp_session_has_capability()` before using a feature the phone may not support.

Sessions close at any time. A session pointer is a handle that every call validates, so code may keep one around and find out later that it is gone; calls on a closed session fail, or do nothing.

### Listeners

Code that reacts to sessions defines a listener next to its own code. The subsystem collects listeners at link time and calls each for every event:

| 

Event

 | 

When

 |
| --- | --- |
| 

`PBL_PP_SESSION_OPENED`

 | 

The session opened

 |
| 

`PBL_PP_SESSION_CLOSED`

 | 

The session is closing; it is still valid during the call

 |
| 

`PBL_PP_SESSION_CAPABILITIES`

 | 

The phone announced the session’s capabilities

 |

```
static void prv\_session\_cb(struct pbl\_pp\_session \*session, enum pbl\_pp\_session\_event event,void \*user\_data) {if (event == PBL\_PP\_SESSION\_CLOSED) {pbl\_sys\_work\_call(prv\_handle\_disconnect, NULL);}}PBL\_PP\_SESSION\_LISTENER\_DEFINE(my\_service, prv\_session\_cb, NULL);
```

Data logging, analytics and the cache of the session’s capabilities are listeners. Listeners run in the context of the transport, which may hold its own lock, so they must not block. Apps learn about sessions through `PEBBLE_COMM_SESSION_EVENT`, which a listener of the firmware (`pebble/kernel/pp.c`) puts for every session that opens or closes.

## Main thread

The subsystem needs one thread of the application, the main thread: transports send from it, and some endpoint handlers run on it. The application implements `pbl_pp_main_call()` and `pbl_pp_main_is_current()` (`include/pbl/pp/main.h`) for it. In the firmware it is KernelMain. It must not be SysWorkq, where the other handlers run and may wait for a transport to make room.

## Endpoints

Each endpoint is defined next to the code that handles it, and collected at link time. The ID comes from `protocol.h`, where all of them are listed:

```
static void prv\_ping\_handler(struct pbl\_pp\_session \*session, const uint8\_t \*data,size\_t length) {...}PBL\_PP\_ENDPOINT\_DEFINE(PBL\_PP\_ENDPOINT\_PING, prv\_ping\_handler);
```

| 

Macro

 | 

Handling

 |
| --- | --- |
| 

`PBL_PP_ENDPOINT_DEFINE()`

 | 

The default receiver copies the payload to the kernel heap and runs the handler on SysWorkq

 |
| 

`PBL_PP_ENDPOINT_DEFINE_MAIN()`

 | 

The same, on the main thread, for handlers whose events must stay ordered with `PEBBLE_COMM_SESSION_EVENT`

 |
| 

`PBL_PP_ENDPOINT_DEFINE_RECEIVER()`

 | 

A receiver of the endpoint’s own buffers the message, such as Put Bytes into its download buffer or AppMessage into the app’s inbox

 |

Messages for unknown endpoints are answered on the meta endpoint (see [Meta endpoint](https://developer.repebble.com/pebbleos/docs/subsystems/pp/protocol.md#pp-meta)).

An endpoint exists if the code defining it is built. Endpoints left out of recovery firmware are guarded with `CONFIG_RECOVERY_FW`, which keeps PRF to the few endpoints it needs to update the firmware. Each definition is a symbol named after its ID, so defining an ID twice fails to link, and the handler’s type is checked.

### Receiving

```
sequenceDiagram
  participant L as Link
  participant T as Transport
  participant S as Session
  participant R as Receiver
  participant H as Handler (SysWorkq or main thread)
  L->>T: bytes
  T->>S: pbl_pp_session_receive()
  Note over S: collect the 4-byte header,<br/>look the endpoint up
  alt unknown
    S-->>S: meta error, skip the payload
  else accepted
    S->>R: prepare(length)
    loop payload bytes, split anywhere
      T->>S: pbl_pp_session_receive()
      S->>R: write()
    end
    S->>R: finish()
    R->>H: queue the message
    H->>H: handler(session, payload, length)
  end
```

The transport may split the bytes anywhere: a header may arrive in pieces and a write may hold the end of one message and the start of the next. Each session has one message in progress at a time. The default receiver drains one queue per task, one message per callback, so a slow handler cannot starve the task watchdog and bursts cannot overflow the task queue.

## Sending

| 

API

 | 

Use

 |
| --- | --- |
| 

`pbl_pp_send()`

 | 

A complete message, copied

 |
| 

`pbl_pp_send_buffer_begin()`, `_write()`, `_end()`

 | 

A message built piecemeal

 |
| 

`pbl_pp_send_buffer_begin_bulk()`

 | 

The same, for bulk transfers

 |
| 

`pbl_pp_send_job_submit()`

 | 

A message whose memory the caller owns, queued without a copy

 |

Send buffers come from two budgets of about 1 KiB each, normal and bulk, so that bulk transfers such as data logging or screenshots cannot starve interactive messages; a shared reserve lets either go a little further. Beginning a buffer blocks until there is room or the timeout expires.

```
sequenceDiagram
  participant C as Caller
  participant S as Session
  participant M as Main thread
  participant T as Transport
  participant L as Link
  C->>S: pbl_pp_send_buffer_begin()
  Note over S: wait for room in the budget
  C->>S: pbl_pp_send_buffer_write()
  C->>S: pbl_pp_send_buffer_end()
  S->>S: append to the send queue
  S->>M: schedule send_next (once)
  M->>T: send_next(session)
  T->>S: copy or peek queued bytes
  T->>L: send
  L-->>T: delivered (acknowledged)
  T->>S: pbl_pp_session_send_queue_consume()
  S->>S: free the buffer, wake waiting senders
```

When the caller is the main thread, which runs `send_next`, waiting would never end: beginning a buffer then sends the queue right away instead.

Sending may block, so it must not be done while holding a lock the transports take.

## Locking

The session layer has one lock. It protects the session list and each session’s send queue, flags and capabilities, and is never held while calling a transport, a receiver’s handler or a listener.

Each transport protects its own state with its own lock, a mutex each. It may hold that lock while calling into the session, so the lock order is always transport, then session.

Since the session layer calls transports without its lock, a transport callback may race with the transport closing the session. Callbacks therefore receive the session rather than the transport’s context: the transport looks the session up among its own, under its own lock, and ignores the call if it no longer owns it.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/subsystems/pp/index.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/subsystems/pp/index.md).


---


---

# Pebble 2 Duo (asterix)

Source: https://developer.repebble.com/pebbleos/docs/boards/asterix/

## Overview

[![](https://developer.repebble.com/pebbleos/docs/images/asterix1.webp)](https://developer.repebble.com/pebbleos/docs/images/asterix1.webp)Board:

`asterix`

SoC:

Nordic nRF52840

Pebble 2 Duo, announced as Core 2 Duo, is a rectangular black and white watch built around the Nordic nRF52840.

## Hardware

- **SoC** : [Nordic nRF52840](https://www.nordicsemi.com/Products/nRF52840), with an Arm Cortex-M4 with FPU, an integrated Bluetooth Low Energy radio, 1 MiB flash and 256 KiB RAM

- **Flash** : [GigaDevice GD25LQ255E](https://www.gigadevice.com/product/flash/spi-nor-flash/gd25lq255e), 32 MiB NOR

- **Display** : 144 × 168 black and white Sharp LS013B7DH01 memory LCD

- **Backlight** : PWM driven

- **Accelerometer and gyroscope** : [ST LSM6DSO](https://www.st.com/en/mems-and-sensors/lsm6dso.html)

- **Magnetometer** : [MEMSIC MMC5603NJ](https://www.memsic.com/magnetometer-2)

- **Pressure** : [Bosch BMP390](https://www.bosch-sensortec.com/products/environmental-sensors/pressure-sensors/bmp390/) barometric pressure sensor

- **Ambient light** : [TI OPT3001](https://www.ti.com/product/OPT3001)

- **Vibration** : [TI DRV2604](https://www.ti.com/product/DRV2604) haptic driver

- **Microphone** : PDM, on the nRF52840 PDM interface

- **Speaker** : [Renesas DA7212](https://www.renesas.com/en/products/da7212) audio codec

- **Power** : [Nordic nPM1300](https://www.nordicsemi.com/Products/nPM1300) PMIC and battery charger

## Connecting a programmer

Pebble 2 Duo is programmed with the [Core B2B v2](https://developer.repebble.com/pebbleos/docs/programmers/core_b2b_v2.md), the programmer of its firmware development kit. The mainboard has a B2B (board-to-board) connector, a Molex 5050040812, that gives access to:

- MCU VDD, VUSB and GND

- MCU SWCLK, SWDIO and RESET

- Debug UART RX/TX

![../../_images/b2b-pinout.webp](https://developer.repebble.com/pebbleos/docs/images/b2b-pinout.webp)
_Pebble 2 Duo B2B connector pinout_

Plug the Core B2B v2 into the B2B connector as shown below, then connect it to the host over USB:

![../../_images/core-b2b-v2-connection.webp](https://developer.repebble.com/pebbleos/docs/images/core-b2b-v2-connection.webp)
_Core B2B v2 connected to a Pebble 2 Duo mainboard_

Warning

Connect the programmer in **exactly** this orientation. Any other orientation renders the watch unusable.

Press the connector until it clicks: when it is not fully seated, the serial console shows output but does not accept input. The programmer’s page explains its switches and firmware updates.

Once connected, the [pbl commands](https://developer.repebble.com/pebbleos/docs/pbl.md) flash, debug and reach the console of the watch.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/boards/asterix/index.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/boards/asterix/index.md).


---


---

# Pebble Round 2 (getafix)

Source: https://developer.repebble.com/pebbleos/docs/boards/getafix/

## Overview

[![](https://developer.repebble.com/pebbleos/docs/images/getafix1.webp)](https://developer.repebble.com/pebbleos/docs/images/getafix1.webp)Board:

`getafix`

Revisions:

`dvt`, `dvt2`

SoC:

SiFli SF32LB52

Pebble Round 2 is a round color watch with a touchscreen, built around the SiFli SF32LB52.

## Hardware

- **SoC** : [SiFli SF32LB52](https://www.sifli.com/en/sf32lb52x), with an Arm STAR-MC1 (Armv8-M) application core with FPU, a Bluetooth Low Energy controller on its own core, and 512 KiB SRAM

- **Flash** : [GigaDevice GD25Q256E](https://www.gigadevice.com/product/flash/spi-nor-flash/gd25q256e), 32 MiB NOR

- **Display** : 260 × 260, 64-color round JDI memory-in-pixel, driven by the SF32LB52 LCD controller

- **Backlight** : [Awinic AW9364E](https://www.awinic.com/en/productDetail/AW9364EDNR) LED driver

- **Touch** : Hynitron CST816 capacitive touch controller

- **Accelerometer** : [ST LIS2DW12](https://www.st.com/en/mems-and-sensors/lis2dw12.html)

- **Magnetometer** : [MEMSIC MMC5603NJ](https://www.memsic.com/magnetometer-2)

- **Ambient light** : W1160

- **Vibration** : [Awinic AW86225](https://www.awinic.com/en/productDetail/AW86225CSR) haptic driver (`dvt2`), or Awinic AW8623X (`dvt`), with a linear resonant actuator

- **Microphone** : PDM, on the SF32LB52 PDM interface

- **Power** : [Nordic nPM1300](https://www.nordicsemi.com/Products/nPM1300) PMIC and battery charger

### Revisions

| 

Revision

 | 

Description

 |
| --- | --- |
| 

`dvt`

 | 

Design validation units, with an AW8623X haptic driver

 |
| 

`dvt2`

 | 

Second design validation build, with an AW86225 haptic driver

 |

## Connecting a programmer

Pebble Round 2 is programmed with a [pblprog-sifli](https://developer.repebble.com/pebbleos/docs/programmers/pblprog_sifli.md), over the watch’s debug UART:

1. Connect the programmer’s flex cable to the B2B connector on the watch mainboard.

2. Connect the programmer to the host over USB-C.

3. Turn the `CHG` switch on to power the watch from USB while programming, so it stays reachable whatever its battery level.

The programmer’s page describes its connector, reset and charge switch.

Once connected, the [pbl commands](https://developer.repebble.com/pebbleos/docs/pbl.md) flash the watch and reach its console.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/boards/getafix/index.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/boards/getafix/index.md).


---


---

# Pebble Time 2 (obelix)

Source: https://developer.repebble.com/pebbleos/docs/boards/obelix/

## Overview

[![](https://developer.repebble.com/pebbleos/docs/images/obelix1.webp)](https://developer.repebble.com/pebbleos/docs/images/obelix1.webp)Board:

`obelix`

Revisions:

`bb2`, `dvt`, `pvt`

SoC:

SiFli SF32LB52

Pebble Time 2 is a rectangular color watch with a touchscreen and a heart rate monitor, built around the SiFli SF32LB52.

## Hardware

- **SoC** : [SiFli SF32LB52](https://www.sifli.com/en/sf32lb52x), with an Arm STAR-MC1 (Armv8-M) application core with FPU, a Bluetooth Low Energy controller on its own core, and 512 KiB SRAM

- **Flash** : [GigaDevice GD25Q256E](https://www.gigadevice.com/product/flash/spi-nor-flash/gd25q256e), 32 MiB NOR

- **Display** : 200 × 228, 64-color JDI memory-in-pixel, driven by the SF32LB52 LCD controller

- **Backlight** : Awinic AW2016 LED driver

- **Touch** : Hynitron CST816 capacitive touch controller

- **Accelerometer and gyroscope** : [ST LSM6DSO](https://www.st.com/en/mems-and-sensors/lsm6dso.html)

- **Magnetometer** : [MEMSIC MMC5603NJ](https://www.memsic.com/magnetometer-2)

- **Heart rate** : Goodix GH3X2X optical sensor

- **Ambient light** : W1160

- **Vibration** : [Awinic AW86225](https://www.awinic.com/en/productDetail/AW86225CSR) haptic driver, with a linear resonant actuator

- **Microphone** : PDM, on the SF32LB52 PDM interface

- **Speaker** : on the SF32LB52 audio codec

- **Power** : [Nordic nPM1300](https://www.nordicsemi.com/Products/nPM1300) PMIC and battery charger

### Revisions

| 

Revision

 | 

Description

 |
| --- | --- |
| 

`bb2`

 | 

Bring-up board (big board)

 |
| 

`dvt`

 | 

Design validation units

 |
| 

`pvt`

 | 

Production validation units

 |

## Connecting a programmer

Pebble Time 2 is programmed with a [pblprog-sifli](https://developer.repebble.com/pebbleos/docs/programmers/pblprog_sifli.md), over the watch’s debug UART:

1. Connect the programmer’s flex cable to the B2B connector on the watch mainboard.

2. Connect the programmer to the host over USB-C.

3. Turn the `CHG` switch on to power the watch from USB while programming, so it stays reachable whatever its battery level.

The programmer’s page describes its connector, reset and charge switch.

Once connected, the [pbl commands](https://developer.repebble.com/pebbleos/docs/pbl.md) flash the watch and reach its console.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/boards/obelix/index.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/boards/obelix/index.md).


---


---

# Application SDK

Source: https://developer.repebble.com/pebbleos/docs/sdk/

Watchfaces, watchapps and background workers are third-party programs, built outside this repository against the application SDK. The SDK is the contract between them and the firmware: the API apps can use, and the binary interface through which they call it.

The SDK is generated from the firmware, by the same build:

- `pebble.h` and `pebble_worker.h` declare the API: the functions, types and constants of `pebble/applib/` that are exported. One header serves every platform of an ABI.

- `libpebble.a` is what apps link against. It holds no implementation, only one small trampoline per exported function, which jumps into the firmware.

- The app project templates, the resource tools and the CMake package app developers build with ([Building apps](https://developer.repebble.com/pebbleos/docs/sdk/app_build.md)) complete the distribution, along with the deprecated `waf` build.

App developers do not use these files directly: the [`pebble` tool](https://github.com/coredevices/pebble-tool) downloads a released SDK and builds apps with it.

## Platforms

An app is built once per platform it supports, and each build sees the SDK for that platform: its display size, shape and color depth, and the functions only some platforms have.

| 

Platform

 | 

Display

 | 

Watches

 |
| --- | --- | --- |
| 

Flint

 | 

144 × 168, black and white

 | 

Pebble 2 Duo

 |
| 

Emery

 | 

200 × 228, color

 | 

Pebble Time 2

 |
| 

Gabbro

 | 

260 × 260 round, color

 | 

Pebble Round 2

 |

[Platforms](https://developer.repebble.com/pebbleos/docs/sdk/platforms.md) describes what a platform is made of and how one is added.

## Versions and compatibility

Every app records the SDK version it was built with, a major and a minor number, in its header. The firmware runs an app when the major matches its own and the minor is not newer: apps built with an older SDK keep working on newer firmware, while an app built with a newer SDK is refused, as it may call functions the firmware does not have.

Each SDK version adds exported functions without moving the existing ones, so new firmware stays compatible with every app built before it. [Exporting a function](https://developer.repebble.com/pebbleos/docs/sdk/exporting.md) describes how that is kept, and [How it works](https://developer.repebble.com/pebbleos/docs/sdk/how_it_works.md) how an app’s calls reach the firmware.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/sdk/index.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/sdk/index.md).


---


---

# Building the SDK

Source: https://developer.repebble.com/pebbleos/docs/sdk/building/

The SDK is generated by the firmware build, from the firmware’s own headers, so it always matches the firmware it is built with.

## The generator

The generator (`tools/generate_native_sdk/generate_pebble_native_sdk_files.py`) runs automatically as part of the firmware build (normal variant only — PRF and test builds skip it). It exports the white-listed functions, `typedef`s and `#define`s from the firmware tree and produces the files needed to build native watchapps, all under `build/`:

- `build/sdk/<abi>/include/pebble.h` — typedefs, defines and function prototypes for apps (plus `pebble_worker.h` for background workers and a few version/fonts headers). Exported declarations are copied verbatim and use `pbl/kernel/compiler.h` macros rather than raw ` __attribute__ `; the generator rewrites those into their GCC spellings, so the SDK ships no firmware headers. Only macros that alias an attribute or forward their arguments to a builtin can be exported.

- `build/sdk/<abi>/lib/libpebble.a` — static library containing trampolines that call the exported functions in flash

- `build/pebble/pebble.auto.c` — `g_pbl_system_tbl`, the table of function pointers the trampolines use to find an exported function’s address; compiled into the firmware image

The headers and the library are those of the ABI, `armv7m`, not of the platform the firmware is built for: every board of the ABI generates the same ones. The few defines that differ between platforms, such as `PBL_IF_COLOR_ELSE` and `PBL_PLATFORM_TYPE_CURRENT`, are decided in the header by the defines the app build passes for the platform it builds for (`PBL_COLOR`, `PBL_PLATFORM_EMERY`, …), see [Exporting a function](https://developer.repebble.com/pebbleos/docs/sdk/exporting.md). The generator checks that this gives the build’s platform what its firmware has.

## Packaging

The rest of the distribution is packaged by the firmware build’s `sdk` target, which fills in the same `build/sdk/` tree:

```
pbl configure --board $BOARDpbl build sdk
```

`tools/cmake/sdk.py` copies the common files from `sdk/` into `build/sdk/common/` — the app project templates under `sdk/defaults/`, and the tools and resource pipeline the app build shares with the firmware — and the CMake package apps are built with, `sdk/cmake/`, into `build/sdk/cmake/` ([Building apps](https://developer.repebble.com/pebbleos/docs/sdk/app_build.md)). It also bundles `sdk/waftools/` into the deprecated `waf` binary older projects build with. That waf is the only one left in the tree: everything it needs lives under `sdk/`, and it is built out of tree, so packaging leaves the checkout untouched.

It also writes `build/sdk/<platform>/platform.json`, the description of the platform out of the build’s Kconfig. The SDK has no other record of what its platforms are like: the app build derives the `PBL_*` defines, resource tags and size limits of each platform from that file. An SDK put together from several firmware builds needs the `platform.json` of each, and nothing else of them: a platform’s directory needs no headers and no library.

The app build takes the headers and the library from the platform’s own directory if it has them, and from the directory of its ABI otherwise. The frozen platforms have their own, as their headers stop at the SDK revision they were frozen at. For tools that only look in a platform’s directory, `include` and `lib` there are links to those of the ABI.

## The whole SDK

A released SDK holds every platform. [pbl sdk](https://developer.repebble.com/pebbleos/docs/pbl/sdk.md) builds it:

```
pbl sdk $VERSION --frozen $FROZEN --tarball
```

Each platform is packaged from one board, listed in `sdk/boards.yml`. For each of them the command configures a build of the SDK shell firmware and builds two targets:

- `sdk`, as above;

- `sdk_emulator`, on boards that run in QEMU, which adds what the `pebble` tool emulates the platform with to `build/sdk/<platform>/qemu/`: the firmware, the SPI flash image with the system resources, and the timeline layouts.

The headers and the library of the ABI have to come out the same from every board, and the command stops if they do not. It then adds the frozen platforms, whose headers `tools/build_sdk.py` generates at the SDK revision each was frozen at, and whose `libpebble.a` and emulator come from the directory given with `--frozen`, as they are the ones those platforms were frozen with. The result is `build-sdk/sdk-core/`:

```
sdk-core/manifest.jsonversionandrequirements,forthepebbletoolpackage.json,requirements.txt,use\_requirements.jsonpebble/cmake/,common/,wafwhattheplatformssharearmv7m/include/,lib/:whattheplatformsoftheABIshare\<platform\>/platform.json,qemu/,linkstoinclude/andlib/\<frozenplatform\>/include/,lib/,qemu/
```

Both app builds read `package.json` through `sdk/tools/pebble_project.py`; the CMake build’s steps are `sdk/tools/pebble_build.py`.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/sdk/building.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/sdk/building.md).


---


---

# Gesture recognizers (touch SDK)

Source: https://developer.repebble.com/pebbleos/docs/sdk/recognizers/

Gesture recognizers let a third-party app react to raw touch gestures — tap, pan (single-axis drag) and swipe — on touch-capable hardware. They are the building block for a fully custom scroll or drag interaction, as opposed to the fixed behaviour of the built-in `ScrollLayer` / `MenuLayer`.

A recognizer is an opaque object created by one of the constructor functions, attached to a `Window`, and driven by the touch service. When the gesture it watches for progresses, it invokes the `RecognizerEventCb` you supplied with a `RecognizerEvent` describing the transition (`Started`, `Updated`, `Completed`, `Cancelled`). Inside the callback you read the current gesture data with the per-recognizer getters.

## Exported API

Constructors (each returns an owned `Recognizer *`):

- `tap_recognizer_create(event_cb, user_data)`

- `pan_recognizer_create(event_cb, user_data, axis)` — `axis` is `PanAxis_Horizontal` or `PanAxis_Vertical`

- `swipe_recognizer_create(event_cb, user_data, direction_mask)` — a bitwise-OR of `SwipeDirection` values

Gesture data getters (call from the event callback):

- Tap: `tap_recognizer_get_tap_point()`

- Pan: `pan_recognizer_get_total_delta()`, `pan_recognizer_get_delta_since_start()`, `pan_recognizer_get_delta_since_prev()`, `pan_recognizer_get_velocity()`

- Swipe: `swipe_recognizer_get_direction()`, `swipe_recognizer_get_velocity()`

Lifecycle and configuration:

- `window_attach_recognizer(window, recognizer)` / `window_detach_recognizer(window, recognizer)`

- `recognizer_destroy(recognizer)` — destroys an _un-owned_ recognizer; a recognizer owned by a window is destroyed with the window

- `recognizer_set_simultaneous_with(recognizer, cb)` — allow this recognizer to be evaluated at the same time as another

- `recognizer_set_fail_after(recognizer, other)` — only evaluate this recognizer once `other` has failed (e.g. run a tap only after a pan fails)

## Custom live scroll example

A pan recognizer locked to the vertical axis drives a scroll offset that follows the finger in real time. `pan_recognizer_get_delta_since_start()` is exactly `(0, 0)` at the instant the pan Starts, so the content does not jump when the gesture begins.

```
#include \<pebble.h\>static Window \*s\_window;static Layer \*s\_content\_layer;static Recognizer \*s\_pan;static int16\_t s\_scroll\_base;// committed offset (updated on Complete)static int16\_t s\_scroll\_offset; // live offset shown while draggingstatic void content\_update\_proc(Layer \*layer, GContext \*ctx) {// Draw your content shifted by s\_scroll\_offset (negative scrolls up).// ... application-specific drawing ...}static void pan\_handler(const Recognizer \*recognizer, RecognizerEvent event) {switch (event) {case RecognizerEvent\_Started:// Nothing to do: delta\_since\_start is (0, 0) here.break;case RecognizerEvent\_Updated: {GPoint d = pan\_recognizer\_get\_delta\_since\_start(recognizer);s\_scroll\_offset = s\_scroll\_base + d.y;layer\_mark\_dirty(s\_content\_layer);break;}case RecognizerEvent\_Completed:// Commit the live offset. You could also kick off inertial scrolling// here using pan\_recognizer\_get\_velocity().s\_scroll\_base = s\_scroll\_offset;break;case RecognizerEvent\_Cancelled:// Roll back to the last committed position.s\_scroll\_offset = s\_scroll\_base;layer\_mark\_dirty(s\_content\_layer);break;}}static void window\_load(Window \*window) {Layer \*root = window\_get\_root\_layer(window);GRect bounds = layer\_get\_bounds(root);s\_content\_layer = layer\_create(bounds);layer\_set\_update\_proc(s\_content\_layer, content\_update\_proc);layer\_add\_child(root, s\_content\_layer);// Create a vertical pan and let the window own it.s\_pan = pan\_recognizer\_create(pan\_handler, NULL, PanAxis\_Vertical);window\_attach\_recognizer(window, s\_pan);// Attaching alone is not enough while the system recognizer set is live: see// "The competition contract" below for opting the window out of the bridge.}static void window\_unload(Window \*window) {// The window owns s\_pan and destroys it; just drop our own layer.layer\_destroy(s\_content\_layer);}int main(void) {s\_window = window\_create();window\_set\_window\_handlers(s\_window, (WindowHandlers) {.load = window\_load,.unload = window\_unload,});window\_stack\_push(s\_window, true);app\_event\_loop();window\_destroy(s\_window);}
```

## The competition contract

Touch input is dispatched to a single, ordered set of recognizers at a time. The system installs a **global system recognizer set** (the back-swipe, the built-in scrolling, etc.) and that set is evaluated **first**. Because the first set to claim a touch sequence wins, simply attaching your own recognizers to a window is **not enough** while the system set is live — the system recognizers consume the gesture before your app ever sees it, and your recognizers sit in a dead zone.

To take over touch input, an app must opt out of the system set for its window using `window_set_touch_bridge_disabled()`. With the touch bridge disabled on a window, the system recognizer set **fails on Touchdown** for touches on that window, which lets evaluation fall through to the app’s own recognizers — they then receive the full gesture from the first touch event.

The contract in short:

1. System recognizer set is evaluated before app recognizers.

2. While it is live, app recognizers attached to a window never win.

3. `window_set_touch_bridge_disabled()` fails the system set on Touchdown for that window, handing every touch to the app’s recognizers.

Note

`window_set_touch_bridge_disabled()` is exported in this same SDK revision as the recognizer API above, so a live-scroll app can call it in `window_load` to opt its window out of the system bridge and take over touch input.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/sdk/recognizers.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/sdk/recognizers.md).


---


---

# Pebble Firmware

Source: https://developer.repebble.com/pebbleos/docs/pebble/

The Pebble watch firmware, under `pebble/`, is the largest application built on PebbleOS. It is built like any other application (see [Applications](https://developer.repebble.com/pebbleos/docs/development/build_system/applications.md)), and adds on top of PebbleOS:

Services

`pebble/services`, the watch’s features: they own shared resources, persist state, talk to the phone and feed events to apps.

Application framework

`pebble/applib` is the API watch apps are written against, from windows and layers to graphics and text. Its exported part is the [Application SDK](https://developer.repebble.com/pebbleos/docs/sdk.md).

Watch apps

System apps (launcher, settings, notifications, health, …) are built into the firmware from `pebble/apps`; third-party watchfaces, apps and background workers are installed from the phone. They run unprivileged; [How it works](https://developer.repebble.com/pebbleos/docs/sdk/how_it_works.md) describes the boundary.

Its main thread runs the event loop: services and drivers post events to it, and it forwards what concerns the app to the app’s own thread. Only one app and one worker run at a time.

It builds in two variants: **normal** , the full firmware, and **recovery (PRF)**, a minimal one kept in its own slot, from which the phone can reinstall the normal one. A **platform** is what watch apps see: display size, shape and colors, and capabilities; boards of the same watch model share one.

The [Playground](https://developer.repebble.com/pebbleos/docs/playground.md) runs it in the browser.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/pebble/index.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/pebble/index.md).


---


---

# Platforms

Source: https://developer.repebble.com/pebbleos/docs/sdk/platforms/

A platform is what apps are built against. It is a name and a description:

| 

Part

 | 

Values

 |
| --- | --- |
| 

Display

 | 

width and height; rectangular or round; colour (8-bit) or black and white (1-bit)

 |
| 

Features

 | 

`microphone`, `smartstrap`, `smartstrap_power`, `health`, `compass`, `touch`, `rgb_backlight`, `speaker`, `barometer`

 |
| 

Limits

 | 

what an app may take: code and memory, worker memory, resources, the largest font glyph

 |
| 

ABI

 | 

what app binaries are compiled for; `armv7m` is Cortex-M3 Thumb code with soft float

 |

The name labels the platform’s directory in the SDK and in a `.pbw`. Everything the builds need to know of a platform follows from its description.

## Where platforms are defined

The platform is the firmware’s: nothing below it (the kernel, the drivers, a board) knows of it, and another application built on PebbleOS has none. `pebble/Kconfig.platform` lists the platforms and declares what a platform is described by. Each platform states its own values in `pebble/platforms/Kconfig.<name>`. The firmware picks one for each board it runs on, in its settings for the board, `pebble/boards/<board>.conf`:

```
CONFIG_PLATFORM_EMERY=y
```

Neither a board nor these settings can describe or alter a platform, so two boards of one platform cannot differ. The frozen platforms (Aplite, Basalt, Chalk and Diorite), which no firmware is built for, are described in `tools/pebble_sdk_platform.py`.

## Adding a platform

Hardware that fits no platform gets one of its own: an entry in the choice of `pebble/Kconfig.platform`,

```
config PLATFORM_SLATEbool "Slate"
```

and a `pebble/platforms/Kconfig.slate` with a default for each property it has. What it leaves out keeps the default of `Kconfig.platform`: black and white, rectangular, no feature, 64K for an app.

```
if PLATFORM_SLATEconfig PLATFORM_NAMEdefault "slate"config PLATFORM_COLORdefault yconfig PLATFORM_DISPLAY_WIDTHdefault 240config PLATFORM_DISPLAY_HEIGHTdefault 240config PLATFORM_MICROPHONEdefault yendif # PLATFORM\_SLATE
```

The board its SDK is packaged from is added to `sdk/boards.yml` ([Building the SDK](https://developer.repebble.com/pebbleos/docs/sdk/building.md)).

The same file states the RAM of its apps, `APP_RAM_4X_SEGMENT_SIZE` and `APP_RAM_4X_RUNTIME_SIZE`. The RAM of the 2.x and 3.x apps it runs follows from its shape and colour depth.

No tool is told about the platform. `tools/pebble_sdk_platform.py` derives from the description what the builds read:

- the defines apps are compiled with: `PBL_PLATFORM_SLATE`, `PBL_COLOR` or `PBL_BW`, `PBL_RECT` or `PBL_ROUND`, `PBL_DISPLAY_WIDTH` and `_HEIGHT`, one per feature, such as `PBL_MICROPHONE`, and `PBL_MODDABLE` if it runs Moddable apps;

- the tags of resource file names: `slate`, `color`, `rect`, `mic`, `240w`, `240h`;

- the size limits.

What the system draws differently per platform (the status bar, the action bar, default text sizes) is that of the nearest of Emery, Flint and Gabbro: Gabbro if the display is round, Emery if it is rectangular and colour, Flint otherwise.

## In the SDK

`pbl build sdk` writes the description of the build’s platform to `build/sdk/<platform>/platform.json`:

```
{"version": 1,"name": "emery","abi": "armv7m","display": { "width": 200, "height": 228, "shape": "rect", "color": true },"features": ["microphone", "smartstrap", "smartstrap\_power", "health","compass", "touch", "rgb\_backlight", "speaker"],"limits": { "app\_binary": 131072, "app\_memory": 131072,"worker\_memory": 10240, "resources": 1048576,"resources\_appstore": 262144, "font\_glyph": 512 },"moddable": true}
```

The app build lists the platforms of an SDK from these files. The headers and the library are shared by the platforms of an ABI ([Building the SDK](https://developer.repebble.com/pebbleos/docs/sdk/building.md)), so a platform is added to an SDK by adding a directory with this file and nothing else. A project picks among them by name, with `targetPlatforms` ([Building apps](https://developer.repebble.com/pebbleos/docs/sdk/app_build.md)).

## Flexible binaries

A binary built for a platform is right for one display, and a watch with another display shows it in a bezel. A flexible binary is built for a _class_ instead, a display shape and colour depth such as `rect-color`, and is meant for every watch of that class. `flexible_build()` in `tools/pebble_sdk_platform.py` says what it is compiled with:

- `PBL_FLEXIBLE`, `PBL_COLOR` or `PBL_BW`, and `PBL_RECT` or `PBL_ROUND`. Shape and colour depth are the class, so `PBL_IF_ROUND_ELSE`, `PBL_IF_COLOR_ELSE`, `COLOR_FALLBACK`, `ACTION_BAR_WIDTH` and `STATUS_BAR_LAYER_HEIGHT` are the constants they are in any build.

- No `PBL_DISPLAY_WIDTH` and `PBL_DISPLAY_HEIGHT`, so a size written into the source does not compile. The app lays out from the bounds of its window.

- No `PBL_PLATFORM_<NAME>`. `PBL_PLATFORM_TYPE_CURRENT` is the platform the class is most like.

- No feature define, as watches of a class differ in their features. The app asks the watch it runs on with `platform_has_feature()`, and `PBL_IF_MICROPHONE_ELSE` and `PBL_IF_HEALTH_ELSE` do so too: both of their arguments are compiled, and they are no longer constants. `PBL_IF_SMARTSTRAP_ELSE` stays the constant it is without the define.

- The define of each feature the binary _requires_. Such a binary is only for watches that have the feature, so there it is the constant it is in a build for a platform.

`platform_has_feature()` is answered by the firmware from its platform’s description, without a system call. It is part of the SDK since revision 116, in every build.

A flexible build has a name, its class and the resource tags of the features it requires joined by `+`: `rect-color`, `rect-color+mic`. The builds look it up by that name like a platform, and it is the binary’s directory in the pbw. It is given 64K for its code and heap, which every platform gives, unless its project asks for more; its other limits are the smallest any platform of its class in the SDK has. [Building apps](https://developer.repebble.com/pebbleos/docs/sdk/app_build.md) says how a project asks for flexible binaries.

## What an app binary says

An app binary says what the platform it was built for is like, in a 16-byte `PebblePlatformInfo` that follows the GNU build ID note. Neither the `PebbleProcessInfo` header nor the note moves, so firmware that predates the record finds both where they were. `PROCESS_INFO_HAS_PLATFORM_INFO` in the header’s flags says the record is there.

| 

Offset

 | 

Size

 | 

Field

 |
| --- | --- | --- |
| 

0xA8

 | 

1

 | 

version (1)

 |
| 

0xA9

 | 

1

 | 

length of the record in bytes (16)

 |
| 

0xAA

 | 

1

 | 

ABI (1 is `armv7m`)

 |
| 

0xAB

 | 

1

 | 

display shape: 0 rectangular, 1 round

 |
| 

0xAC

 | 

2

 | 

display width

 |
| 

0xAE

 | 

2

 | 

display height

 |
| 

0xB0

 | 

4

 | 

features, one bit each in the order of the list above

 |
| 

0xB4

 | 

2

 | 

app memory the binary needs, in KiB

 |
| 

0xB6

 | 

1

 | 

bits of colour of a pixel: 1 for black and white, 6 for 64 colours

 |
| 

0xB7

 | 

1

 | 

flags: bit 0 is set in a flexible binary, bit 1 in one with a set of resource packs

 |

Fields are only added at the end and the length grows with them, so a reader skips what it does not know. It also ignores the feature bits it does not know, and takes a display shape it does not know as one it cannot show.

A flexible binary has a display width and height of zero, and the app memory it asks for. Its features are those it _requires_: the firmware does not launch it on a watch that lacks one of them and tells the user so, and gives it a framebuffer of the display’s size. The features of any other binary say what its platform has and are not held against the watch. Firmware that predates the flag cannot read a record without a display size and takes the binary to be for its own platform.

A binary with bit 1 set works with any of several resource packs ([below](#resource-packs)). The `resource_timestamp` of its `PebbleProcessInfo` is then the ID of the set, and the firmware launches it with resources whose manifest has that ID for a timestamp, where it otherwise asks for the pack whose CRC is the header’s `resource_crc`. The ID is never zero, which is the timestamp of a pack of no set.

A platform that `PebbleProcessInfoFlags` has no value for, and every flexible binary, is `PROCESS_INFO_PLATFORM_OTHER` there. Firmware that predates the record takes such an app to be for its own platform. Apps for the frozen platforms carry no record: the firmware knows those platforms, and their SDK does not know the record.

## What a pbw says

The `manifest.json` of each binary’s directory in a pbw describes the platform the binary was built for, so whoever installs the pbw can match a binary to a watch without knowing the platform’s name:

```
"platform": {"version": 1,"name": "flint","abi": "armv7m","display": { "width": 144, "height": 168, "shape": "rect", "color": false },"features": ["microphone", "health", "compass", "speaker", "barometer"],"limits": { "app\_memory": 65536 }}
```

It is the part of `platform.json` a binary is matched by. A directory whose manifest has no `platform` is of the platform it is named after.

A flexible binary has no display size, and lists the features it requires in place of those of a platform:

```
"platform": {"version": 1,"name": "rect-color+mic","abi": "armv7m","flexible": true,"display": { "shape": "rect", "color": true },"requires": ["microphone"],"limits": { "app\_memory": 65536 }}
```

A reader that predates flexible binaries cannot read a display without a size, and passes the directory over.

### Resource packs

An image drawn for a small display is not right on a large one. A flexible binary may come with several resource packs, each for displays of at least a size, and whatever installs the pbw sends the one for the watch. They sit beside the default pack and the manifest lists them:

```
"resources": { "name": "app\_resources.pbpack", "size": 4252, "crc": 2913461832, "timestamp": 1779213600 },"resourcePacks": [{ "name": "app\_resources~144w.pbpack", "minWidth": 144, "minHeight": 0, "size": 4253, "crc": 626061606 },{ "name": "app\_resources~200w.pbpack", "minWidth": 200, "minHeight": 0, "size": 4254, "crc": 295332425 }]
```

- Every pack has the same resources under the same IDs. They differ in which file of the project each resource was made from.

- The pack to send is the one with the largest `minWidth`, and of those the largest `minHeight`, among the packs whose minimums the watch’s display meets. If none does, or the installer knows nothing of packs, it is the default pack under `resources`, which is for the smallest displays.

- All packs of a binary carry the ID of their set, so the binary launches with any of them and with no pack of another build.

## What a watch says

A watch says what its own platform is like in its answer to the version request (Pebble protocol endpoint `0x0010`), so a phone or tool can pick a binary for a platform it has never heard of. The description follows everything the answer held before, 155 bytes in, and capability bit 30 of the same answer says it is there. Readers that do not know it ignore the extra bytes.

| 

Offset

 | 

Size

 | 

Field

 |
| --- | --- | --- |
| 

0

 | 

1

 | 

version (1)

 |
| 

1

 | 

1

 | 

length of the description in bytes (32)

 |
| 

2

 | 

1

 | 

ABI

 |
| 

3

 | 

1

 | 

display shape

 |
| 

4

 | 

2

 | 

display width

 |
| 

6

 | 

2

 | 

display height

 |
| 

8

 | 

4

 | 

features

 |
| 

12

 | 

2

 | 

app memory the watch gives an app, in KiB

 |
| 

14

 | 

1

 | 

bits of colour of a pixel

 |
| 

15

 | 

1

 | 

reserved, zero

 |
| 

16

 | 

16

 | 

name of the platform, padded with zeros

 |

The fields before the name are those of `PebblePlatformInfo`, with the same values, but big endian like the rest of the answer. Here too fields are only added at the end, and the length grows with them. A watch whose answer has no description is of the platform its hardware revision stands for.

## Apps built for a smaller display

A watch runs an app built for a display of its own shape that is no larger than its own in either direction. The app draws to a framebuffer of the size it was built for, taken from its `PebblePlatformInfo`, or from its platform when the binary carries none, and the compositor shows it either

- centered in a black bezel, the only way on black and white displays, or

- scaled up as far as its aspect ratio allows, with black bars beside it or above and below it.

On boards with `CONFIG_APP_SCALING` the user picks between the two in the display settings. An app is not stretched, with one exception that predates this: on Emery and Gabbro a scaled app of a legacy size (144x168, or 180x180 on Gabbro) fills the display, as it always has. No other platform does that. A round display only shows the sizes that have a row table: its own and 180x180.

## Which binary a watch runs

Whatever installs a pbw, the phone app or `pebble-tool`, picks one of its binaries for the watch. It compares what the watch says of its platform with what each directory’s manifest says, by one rule.

A binary **fits** a watch when

- it is of the watch’s ABI,

- its display has the watch’s shape and is no larger in either direction,

- it has no colour if the watch has none, and

- it needs no more app memory than the watch gives.

A flexible binary has no display size to compare. It fits when the watch also has every feature it requires, and a feature the installer has not heard of is one the watch lacks. The features of a binary built for a platform are not part of the rule: the firmware answers for hardware that is missing. Among the binaries that fit, the best is, in this order,

1. that of the watch’s own platform,

2. one for the very display of the watch,

3. a flexible one of the watch’s colour depth, and of several the one that requires the most features,

4. one for the largest display, where a flexible binary counts as one for the watch’s display,

5. one of the watch’s colour depth,

6. that of the newest platform, where a platform the installer has not heard of is newer than those it has, and

7. the first by name.

Watches of the frozen platforms are not asked: they take the directories they always took.

`tools/tests/platform_fit_cases.json` is a table of watches, binaries and the order they come out in, which every implementation of the rule is held to. `tools/platform_fit.py` is one, there to check the table. The native simulator, which installs a pbw itself, goes by directory names: after the binary of its own platform it takes a flexible one whose name lists only features it has, then the binaries of other platforms in the order above.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/sdk/platforms.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/sdk/platforms.md).


---


---

# Logging: Levels

Source: https://developer.repebble.com/pebbleos/docs/samples/subsys/logging/levels/

This sample has a [log module](https://developer.repebble.com/pebbleos/docs/subsystems/logging.md) of its own. Its `Kconfig` sources the log level template, which defines `CONFIG_SAMPLE_LOG_LEVEL` and `CONFIG_SAMPLE_LOG_LEVEL_RUNTIME`; `prj.conf` picks the debug level, and `src/sensor.c` joins the module with `PBL_LOG_MODULE_DECLARE()`.

It logs once at each level: the verbose message is dropped. With a runtime level, `PBL_LOG_MODULE_LEVEL_SET()` then raises it to warnings, and only the error and the warning remain. Without one, the level is fixed when building, and messages above it are not even in the image.

Run:

`pbl samples samples/subsys/logging/levels`

Boards:

every board

## Sources

Kconfig

```
mainmenu "Logging sample"

source "Kconfig.pebbleos"

module = SAMPLE
module-str = Sample
source "subsys/logging/Kconfig.template.log_level"
```

prj.conf

```
CONFIG_CONSOLE=y
CONFIG_CONSOLE_STDOUT=y
CONFIG_LOG=y
CONFIG_SAMPLE_LOG_LEVEL_DEBUG=y
CONFIG_SAMPLE_LOG_LEVEL_RUNTIME=y
CONFIG_KERNEL_MAIN_STACK_SIZE=2048
```

src/main.c

```
#include "sensor.h"#include \<stdint.h\>#include \<stdio.h\>#include \<pbl/logging/logging.h\>/\* The sample's Kconfig defines CONFIG\_SAMPLE\_LOG\_LEVEL from the log level template. \*/PBL\_LOG\_MODULE\_DEFINE(sample, CONFIG\_SAMPLE\_LOG\_LEVEL);static void prv\_log\_each\_level(void) {PBL\_LOG\_ERR("an error");PBL\_LOG\_WRN("a warning");PBL\_LOG\_INFO("an event worth attention");PBL\_LOG\_DBG("a routine state change");PBL\_LOG\_VERBOSE("a detail");}int main(void) {uint8\_t data[16];/\* The module starts at its configured level, debug: verbose messages are dropped. \*/prv\_log\_each\_level();if (sensor\_read(data, sizeof(data)) == 0) {PBL\_LOG\_HEXDUMP\_INFO(data, sizeof(data));}(void)sensor\_read(data, 32U);/\* Built with CONFIG\_SAMPLE\_LOG\_LEVEL\_RUNTIME, the level can change while running. \*/PBL\_LOG\_MODULE\_LEVEL\_SET(sample, LOG\_LEVEL\_WARNING);PBL\_LOG\_WRN("level now %d, warning", PBL\_LOG\_MODULE\_LEVEL\_GET(sample));prv\_log\_each\_level();printf("Sample done\n");return 0;}
```

src/sensor.c

```
#include "sensor.h"#include \<errno.h\>#include \<pbl/logging/logging.h\>/\* Another file of the same module: it shares its level. \*/PBL\_LOG\_MODULE\_DECLARE(sample, CONFIG\_SAMPLE\_LOG\_LEVEL);int sensor\_read(uint8\_t \*buf, size\_t len) {if (len \> 16U) {PBL\_LOG\_WRN("read of %zu bytes, at most 16", len);return -EINVAL;}for (size\_t i = 0; i \< len; i++) {buf[i] = (uint8\_t)(0xa0U + i);}PBL\_LOG\_DBG("read %zu bytes", len);return 0;}
```

## Output

```
E .* sample: an error
W .* sample: a warning
I .* sample: an event worth attention
D .* sample: a routine state change
D .* sample: read 16 bytes
I .* 0000 a0 a1 a2 a3 a4 a5 a6 a7 a8 a9 aa ab ac ad ae af
W .* sample: read of 32 bytes, at most 16
W .* sample: level now 50, warning
E .* sample: an error
W .* sample: a warning
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/subsys/logging/levels.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/subsys/logging/levels.md).


---


---

# pbl sdk

Source: https://developer.repebble.com/pebbleos/docs/pbl/sdk/

Package the SDK of every platform into the `sdk-core` tree the `pebble` tool installs.

```
pbl sdk 4.44
pbl sdk 4.44 --frozen ../sdk-core/pebble --tarball
```

Where `pbl build sdk` packages the SDK of the one platform a build is configured for, this builds each platform from the board `sdk/boards.yml` lists for it, in a build directory of its own under `build-sdk/`, and puts the results together in `build-sdk/sdk-core/`. [Building the SDK](https://developer.repebble.com/pebbleos/docs/sdk/building.md) describes what it is made of.

The headers and `libpebble.a` are those of the ABI and go into one directory, `armv7m/`. Every board has to build the same ones.

The frozen platforms get their headers from this checkout. Their `libpebble.a` and emulator are the ones they were frozen with, which are not in this repository: `--frozen` names a directory holding them as `<platform>/lib/libpebble.a` and `<platform>/qemu/`, such as the `pebble/` directory of an earlier SDK. Without it the tree is complete for the other platforms only.

## Options

```
pbl sdk [-h] [-b DIR] [--dry-run] [--lab FILE] [--watch NAME]
        [--wait [SECONDS]] [--board BOARD] [--frozen DIR] [--tarball]
        VERSION
```

`VERSION`

Version of the SDK, e.g. 4.44

`--board BOARD`

Board to package a platform from; repeat for more (default: the boards of sdk/boards.yml)

`--frozen DIR`

Directory with the libpebble.a and emulator of the frozen platforms, as \<platform\>/lib/libpebble.a and \<platform\>/qemu

`--tarball`

Also write sdk-core.tar.gz

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/pbl/sdk.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/pbl/sdk.md).


---


---

# Pebble protocol: PPoGATT

Source: https://developer.repebble.com/pebbleos/docs/samples/subsys/pp/gatt/

This sample is a peripheral that opens a Pebble protocol session with a phone app over PPoGATT (`pbl/pp/transports/gatt.h`) and answers its pings, on the protocol subsystem and NimBLE alone.

Once a phone connects, the sample asks it to secure the link, and then starts the transport: it looks for the PPoGATT services of the phone, reads what each says about its app, subscribes to its data and opens a session with it. The sample prints the sessions as they open and close, and what the phone app tells about itself.

## Main thread

The subsystem asks the application for the thread it runs on, with `pbl_pp_main_call()` and `pbl_pp_main_is_current()` (`pbl/pp/main.h`). The sample gives it a work queue of its own. It cannot be the system work queue: the handlers of the endpoints run there, and may wait for the transport to make room while they send.

What NimBLE reports on its host thread, the link being secured or gone, is passed on to that thread, where the transport is started and stopped.

## Endpoint

The sample defines the ping endpoint: its handler prints the cookie of each ping, and sends it back in a pong. The subsystem brings the endpoints every session needs, to ask the phone app for its version and to refuse the messages nothing handles.

## Transport callbacks

PPoGATT asks the application for the serial number it sends to the phone, and to apply the connection response time a session asks for. The sample has a made-up serial number, and leaves the connection as the phone set it.

## Bluetooth

The sample advertises with `pbl/bluetooth/adv.h`: one advertisement, on air whenever there is no connection, at 100 ms for a minute and at 1 s from then on.

The bond is kept by NimBLE’s config store in RAM, its default without settings: it is lost when the watch resets, and the phone, which keeps its own, then has to forget the watch and pair again.

Run:

`pbl samples samples/subsys/pp/gatt`

Boards:

every board

### Sources

src/main.c

```
#include "sample.h"#include \<stdint.h\>#include \<stdio.h\>#include \<string.h\>#include \<pbl/bluetooth/adv.h\>#include \<pbl/kernel/sem.h\>#include \<pbl/kernel/types.h\>#include \<pbl/util/size.h\>#include \<host/ble\_hs.h\>#include \<host/util/util.h\>#include \<nimble/nimble\_port.h\>#include \<nimble/nimble\_port\_pebble.h\>#include \<services/gap/ble\_svc\_gap.h\>#include \<services/gatt/ble\_svc\_gatt.h\>#define NAME "PebbleOS"/\* A minute at 100 ms to be found fast, then at 1 s. \*/#define SHORT\_INTERVAL\_MS 100#define LONG\_INTERVAL\_MS 1000#define SHORT\_S 60static PBL\_SEM\_DEFINE(s\_synced, 0, 1);static int prv\_gap\_event(struct ble\_gap\_event \*event, void \*arg);static int prv\_set\_adv\_data(void) {const struct ble\_hs\_adv\_fields fields = {.flags = BLE\_HS\_ADV\_F\_DISC\_GEN | BLE\_HS\_ADV\_F\_BREDR\_UNSUP,};const struct ble\_hs\_adv\_fields rsp\_fields = {.name = (const uint8\_t \*)NAME,.name\_len = strlen(NAME),.name\_is\_complete = 1,};int rc;rc = ble\_gap\_adv\_set\_fields(&fields);if (rc != 0) {return rc;}return ble\_gap\_adv\_rsp\_set\_fields(&rsp\_fields);}static void prv\_adv\_changed(const struct pbl\_bt\_adv \*adv, bool short\_interval) {if (adv != nullptr && short\_interval) {printf("pp\_gatt: advertising as %s\n", NAME);}}/\* The one advertisement: on air whenever there is no connection. \*/static struct pbl\_bt\_adv s\_adv = {.set\_data = prv\_set\_adv\_data,.resume\_short\_secs = SHORT\_S,};static struct pbl\_bt\_adv \*const s\_advs[] = {&s\_adv};static const struct pbl\_bt\_adv\_config s\_adv\_config = {.advs = s\_advs,.num\_advs = PBL\_ARRAY\_SIZE(s\_advs),.short\_interval\_ms = SHORT\_INTERVAL\_MS,.long\_interval\_ms = LONG\_INTERVAL\_MS,.gap\_event = prv\_gap\_event,.changed = prv\_adv\_changed,};/\* Runs on the host thread. \*/static int prv\_gap\_event(struct ble\_gap\_event \*event, void \*arg) {struct ble\_gap\_conn\_desc desc;switch (event-\>type) {case BLE\_GAP\_EVENT\_CONNECT:if (event-\>connect.status != 0) {break;}printf("pp\_gatt: connected\n");/\* The session is only opened over an encrypted link. \*/(void)ble\_gap\_security\_initiate(event-\>connect.conn\_handle);break;case BLE\_GAP\_EVENT\_DISCONNECT:printf("pp\_gatt: disconnected, reason 0x%03x\n", event-\>disconnect.reason);sample\_pp\_stop();break;case BLE\_GAP\_EVENT\_ENC\_CHANGE:if (event-\>enc\_change.status != 0) {printf("pp\_gatt: encryption failed (%d)\n", event-\>enc\_change.status);break;}sample\_pp\_start(event-\>enc\_change.conn\_handle);break;case BLE\_GAP\_EVENT\_REPEAT\_PAIRING:/\* A bonded peer that lost its keys: forget ours, and pair again. \*/if (ble\_gap\_conn\_find(event-\>repeat\_pairing.conn\_handle, &desc) == 0) {(void)ble\_store\_util\_delete\_peer(&desc.peer\_id\_addr);}return BLE\_GAP\_REPEAT\_PAIRING\_RETRY;default:break;}return 0;}static void prv\_on\_sync(void) {pbl\_sem\_give(&s\_synced);}int main(void) {int rc;sample\_pp\_init();nimble\_port\_init();ble\_hs\_cfg.sync\_cb = prv\_on\_sync;ble\_hs\_cfg.store\_status\_cb = ble\_store\_util\_status\_rr;ble\_store\_config\_init();ble\_svc\_gap\_init();ble\_svc\_gatt\_init();rc = ble\_svc\_gap\_device\_name\_set(NAME);if (rc != 0) {printf("pp\_gatt: setting the name failed (%d)\n", rc);return rc;}nimble\_port\_pebble\_init();pbl\_sem\_take(&s\_synced, PBL\_FOREVER);rc = ble\_hs\_util\_ensure\_addr(0);if (rc != 0) {printf("pp\_gatt: no address (%d)\n", rc);return rc;}pbl\_bt\_adv\_start(&s\_adv\_config);pbl\_bt\_adv\_enable(&s\_adv, SHORT\_S);return 0;}
```

src/pp.c

```
#include "sample.h"#include \<stdio.h\>#include \<pbl/kernel/assert.h\>#include \<pbl/kernel/compiler.h\>#include \<pbl/kernel/thread.h\>#include \<pbl/kernel/work.h\>#include \<pbl/pp/endpoint.h\>#include \<pbl/pp/main.h\>#include \<pbl/pp/protocol.h\>#include \<pbl/pp/send.h\>#include \<pbl/pp/session.h\>#include \<pbl/pp/transports/gatt.h\>#include \<pbl/util/byteorder.h\>#define MAIN\_STACK\_SIZE 4096#define MAIN\_CALLS 32enum : uint8\_t {CMD\_PING = 0,CMD\_PONG = 1,};struct PBL\_PACKED ping\_msg {uint8\_t cmd;uint32\_t cookie;};/\* The main thread of the protocol: a work queue of the sample. \*/static PBL\_WORKQ\_DEFINE(s\_main\_q);static PBL\_WORK\_POOL\_DEFINE(s\_main\_pool, MAIN\_CALLS);static struct pbl\_thread s\_main\_thread;PBL\_THREAD\_STACK\_DEFINE(s\_main\_stack, MAIN\_STACK\_SIZE);void pbl\_pp\_main\_call(void (\*fn)(void \*data), void \*data) {/\* A call from the main thread itself does not wait for a slot, and none may be lost. \*/const int rc = pbl\_work\_call(&s\_main\_q, &s\_main\_pool, fn, data, PBL\_FOREVER);PBL\_ASSERTN(rc == 0);}bool pbl\_pp\_main\_is\_current(void) {return pbl\_workq\_is\_current(&s\_main\_q);}/\* No response times: the sample leaves the connection as the phone set it. \*/static const struct pbl\_pp\_gatt\_config s\_gatt\_config = {.serial\_number = "SAMPLE000001",};static void prv\_session\_cb(struct pbl\_pp\_session \*session, enum pbl\_pp\_session\_event event,void \*user\_data) {switch (event) {case PBL\_PP\_SESSION\_OPENED:printf("pp\_gatt: session opened\n");break;case PBL\_PP\_SESSION\_CLOSED:printf("pp\_gatt: session closed\n");break;case PBL\_PP\_SESSION\_CAPABILITIES:printf("pp\_gatt: capabilities 0x%08x\n",(unsigned int)pbl\_pp\_session\_get\_capabilities(session));break;case PBL\_PP\_SESSION\_REMOTE\_INFO:printf("pp\_gatt: phone app runs on OS %u\n", pbl\_pp\_session\_get\_remote\_os(session));break;}}PBL\_PP\_SESSION\_LISTENER\_DEFINE(sample, prv\_session\_cb, nullptr);/\* Runs on the system work queue, where sending may wait for room. \*/static void prv\_ping\_handler(struct pbl\_pp\_session \*session, const uint8\_t \*data, size\_t length) {const struct ping\_msg \*ping = (const struct ping\_msg \*)data;struct ping\_msg pong;int rc;if (length \< sizeof(\*ping) || ping-\>cmd != CMD\_PING) {return;}printf("pp\_gatt: ping %u\n", (unsigned int)pbl\_be32\_to\_cpu(ping-\>cookie));pong = (struct ping\_msg){.cmd = CMD\_PONG, .cookie = ping-\>cookie};rc = pbl\_pp\_send(session, PBL\_PP\_ENDPOINT\_PING, (const uint8\_t \*)&pong, sizeof(pong),PBL\_PP\_DEFAULT\_TIMEOUT\_MS);if (rc != 0) {printf("pp\_gatt: pong not sent (%d)\n", rc);}}PBL\_PP\_ENDPOINT\_DEFINE(PBL\_PP\_ENDPOINT\_PING, prv\_ping\_handler);static void prv\_start\_cb(void \*data) {pbl\_pp\_gatt\_destroy();pbl\_pp\_gatt\_create();pbl\_pp\_gatt\_discover((uint16\_t)(uintptr\_t)data);}static void prv\_stop\_cb(void \*data) {pbl\_pp\_gatt\_destroy();}void sample\_pp\_init(void) {const struct pbl\_thread\_attr attr = {.name = "pp",.entry = pbl\_workq\_thread,.arg = &s\_main\_q,.prio = CONFIG\_KERNEL\_MAIN\_THREAD\_PRIO,.privileged = true,.stack = s\_main\_stack,.stack\_size = sizeof(s\_main\_stack),};pbl\_pp\_gatt\_configure(&s\_gatt\_config);pbl\_thread\_create(&s\_main\_thread, &attr);}void sample\_pp\_start(uint16\_t conn\_handle) {pbl\_pp\_main\_call(prv\_start\_cb, (void \*)(uintptr\_t)conn\_handle);}void sample\_pp\_stop(void) {pbl\_pp\_main\_call(prv\_stop\_cb, nullptr);}
```

prj.conf

```
CONFIG_CONSOLE=y
CONFIG_CONSOLE_STDOUT=y
CONFIG_NIMBLE=y
CONFIG_NIMBLE_STORE_CONFIG=y
CONFIG_NIMBLE_BLE_SM_SC=y
CONFIG_NIMBLE_BLE_SM_BONDING=y
CONFIG_NIMBLE_BLE_SM_OUR_KEY_DIST=3
CONFIG_NIMBLE_BLE_SM_THEIR_KEY_DIST=3
CONFIG_BT_ADV=y
CONFIG_PP=y
CONFIG_PP_TRANSPORT_GATT=y
```

### Output

```
pp_gatt: advertising as PebbleOS
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/subsys/pp/gatt.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/subsys/pp/gatt.md).


---


---

# Online Pebble Communities

Source: https://developer.repebble.com/community/online/

We have loads of online communities where you can interact with other Pebble developers, get help with your apps or just hang out and chat.

### [Developer Forum](https://forum.repebble.com/c/developers-ask-questions-and-get-help/7)

The [developer forum](https://forum.repebble.com/c/developers-ask-questions-and-get-help/7) is the best place to ask questions and get help with Pebble development.


---


---

# Java Pebble Timeline

Source: https://developer.repebble.com/community/libraries/java-pebble-timeline/

## java-pebble-timeline

This is a Java library for the Pebble timeline API. Documentation for the full API can be found [here](https://developer.repebble.com/guides/timeline/pin-structure/).

### Installation

Using maven:

```
\<dependency\>\<groupId\>nl.palolem\</groupId\>\<artifactId\>pebble-timeline\</artifactId\>\<version\>1.1\</version\>\</dependency\>
```

### Usage

```
Pin pin = new Pin.Builder().id("example-pin-generic-1")
                .time(new Date())
                .layout(new GenericPin.Builder()
                        .title("News at 6 o'clock")
                        .tinyIcon(Icon.NOTIFICATION_FLAG)
                        .build())
                .build();

Timeline.sendPin("my-token", pin);
```

See [tests](https://github.com/idserda/java-pebble-timeline/tree/master/src/test/java/nl/palolem/timeline) for more examples.


---


---

# Pebble Api Php

Source: https://developer.repebble.com/community/libraries/pebble-api-php/

Library for interacting with Pebble Timeline Pin from a server running php.

**Work In Progress:** This project is currently under development, basic features are already functional. Feel free to contribute.

## Advantages

Tested, object-oriented, leveraging Guzzle.

## Usage

```
php composer.phar require dav-m85/pebble-api-php:dev-master
```

```
$client = new PebbleApi\Client();// Create (or update) a pin$pin = new PebbleApi\Pin("reservation-1395203", array( "id" =\> "reservation-1395203", "time" =\> "2014-03-07T09:01:10.229Z", "layout" =\> array( ... )));$user = new PebbleApi\User($userToken);$client-\>put($user, $pin);// Delete a pin$client-\>delete($user, $pin);// Create a pin for all users (shared pin)$sharedTopic = new PebbleApi\SharedTopic($apiToken, array('baseball', 'giants'));$client-\>put($sharedTopic, $pin);
```


---


---

# Pebble Timeline Api Ruby

Source: https://developer.repebble.com/community/libraries/pebble-timeline-api-ruby/

A Ruby wrapper for the Pebble Timeline API

This is currently a work in progress and contributions are welcome. It currently offers the ability to push/delete/update shared pins or user pins.

## Installation

Add this line to your application's Gemfile:

```
gem 'pebble\_timeline'
```

And then execute:

```
$ bundle
```

Or install it yourself as:

```
$ gem install pebble_timeline
```

## Usage

```
require 'pebble\_timeline'api = PebbleTimeline::API.new(ENV['PEBBLE\_TIMELINE\_API\_KEY'])# Shared pinspins = PebbleTimeline::Pins.new(api)pins.create(id: "test-1", topics: 'test', time: "2015-06-10T08:01:10.229Z", layout: { type: 'genericPin', title: 'test 1' })pins.delete("test-1")# User pinsuser\_pins = PebbleTimeline::Pins.new(api, 'user', USER\_TOKEN)user\_pins.create(id: "test-1", time: "2015-06-12T16:42:00Z", layout: { type: 'genericPin', title: 'test 1' })user\_pins.delete("test-1")
```


---


---

# Php Pebble Timeline

Source: https://developer.repebble.com/community/libraries/php-pebble-timeline/

PHPebbleTimeline is a library for making use the Timeline API through PHP.

## Setup

Copy the TimelineAPI Folder to your project's directory and include the required files.

## Documentation

See [https://github.com/fletchto99/PHPebbleTimeline/blob/master/Readme.md](https://github.com/fletchto99/PHPebbleTimeline/blob/master/Readme.md) for indepth documentation regarding the API.

## Sample

```
//Include the timeline APIrequire\_once 'TimelineAPI/Timeline.php';//Import the required classesuse TimelineAPI\Pin;use TimelineAPI\PinLayout;use TimelineAPI\PinLayoutType;use TimelineAPI\PinIcon;use TimelineAPI\PinReminder;use TimelineAPI\Timeline;//Create some layouts which our pin will use$reminderlayout = new PinLayout(PinLayoutType::GENERIC\_REMINDER, 'Sample reminder!', null, null, null, PinIcon::NOTIFICATION\_FLAG);$pinlayout = new PinLayout(PinLayoutType::GENERIC\_PIN, 'Our title', null, null, null, PinIcon::NOTIFICATION\_FLAG);//Create a reminder which our pin will push before the event$reminder = new PinReminder($reminderlayout, (new DateTime('now')) -\> add(new DateInterval('PT10M')));//Create the pin$pin = new Pin('\<YOUR USER TOKEN HERE\>', (new DateTime('now')) -\> add(new DateInterval('PT5M')), $pinlayout);//Attach the reminder$pin -\> addReminder($reminder);//Push the pin to the timelineTimeline::pushPin('sample-userToken', $pin);
```


---


---

# Guidelines for Using Pebble Trademarks and Copyrights

Source: https://developer.repebble.com/legal/pebble-trademark/

## tl;dr

> This is a brief summary of the [full guidelines](#official-guidelines), which you can read below.

You may not use "Pebble" in the name of your app, company or service, except in a referential manner. For example, " **Awesome App for Pebble**" is acceptable, but " **Pebble Awesome**" is not.

You may not use the Pebble logo or any other Pebble-owned graphic symbols or icons.

* * *

## Official Guidelines

These guidelines are for Pebble licensees, authorized resellers, developers, customers, and other parties wishing to use Pebble’s trademarks, service marks or images in promotional, advertising, instructional, or reference materials, or on their web sites, products, labels, or packaging. Use of any Pebble logo for commercial purposes without the prior written consent of Pebble may constitute trademark infringement and unfair competition in violation of federal and state laws. Use of Pebble trademarks may be prohibited, unless expressly authorized.

If you are a licensee of a Pebble trademark or logo and have been provided with special trademark usage guidelines with your license agreement, please follow those guidelines. If your license agreement does not provide usage guidelines, then follow these guidelines. If you are a Pebble Authorized Reseller or member of a Pebble program, you may be subject to additional restrictions.

Pebble’s trademarks, service marks, trade names, and trade dress are valuable assets. In following these guidelines, you help us protect our valuable trademark rights and strengthen our corporate and brand identities. By using a Pebble trademark, in whole or in part, you are acknowledging that Pebble is the sole owner of the trademark and promising that you will not interfere with Pebble’s rights in the trademark, including challenging Pebble’s use, registration of, or application to register such trademark, alone or in combination with other words, anywhere in the world, and that you will not harm, misuse, or bring into disrepute any Pebble trademark. The goodwill derived from using any part of a Pebble trademark exclusively inures to the benefit of and belongs to Pebble. Except for the limited right to use as expressly permitted under these Guidelines, no other rights of any kind are granted hereunder, by implication or otherwise. If you have any questions regarding these guidelines, submit your query to Core Devices through the [contact page](https://developer.repebble.com/contact.md).

### Authorized Use of Pebble Trademarks

1. **1.**  **Advertising, Promotional, and Sales Materials:** Only Pebble and its authorized resellers and licensees may use a Pebble logo in advertising, promotional, and sales materials. Such authorized parties may use a Pebble logo only as specified in their agreement with Pebble and any associated Guidelines and such use must always be in conjunction with the appropriate terms that define the relationship authorized by their contract with Pebble.

2. **2.**  **Compatibility:** Developers may use Pebble or any other Pebble word mark (but not a Pebble logo or other Pebble-owned graphic symbol) in a **referential phrase** on packaging or promotional/advertising materials to describe that the third party product is compatible with the referenced Pebble product or technology, provided they comply with the following requirements:

3. **2.1** The Pebble word mark is not part of the product name.

4. **2.2** The Pebble word mark is used in a referential phrase such as “runs on,” “for use with,” “for,” or “compatible with.”

5. **2.3** The Pebble word mark appears less prominent than the product name.

6. **2.4** The product is in fact compatible with, or otherwise works with, the referenced Pebble product.

7. **2.5** The reference to Pebble does not create a sense of endorsement, sponsorship, or false association with Pebble or Pebble products or services.

8. **2.6** The use does not show Pebble or its products in a false or derogatory light.

9. **3.**  **Publications, Seminars, and Conferences:** You may use a Pebble word mark in connection with book titles, magazines, periodicals, seminars, or conferences provided you comply with the following requirements:

10. **3.1** The use is referential and less prominent than the rest of the title. Acceptable: XYZ CONFERENCE for Pebble Users.

11. **3.2** The use reflects favorably on both Pebble and Pebble products or technology.

12. **3.3** Your name and logo appear more prominent than the Pebble word mark on all printed materials related to the publication, seminar or conference.

13. **3.4** Any Pebble-owned graphic symbol, logo, icon or image does not appear on or in the publication or on any materials related to the publication, seminar, or conference without express written permission from Pebble.

14. **3.5** A disclaimer of sponsorship, affiliation, or endorsement by Pebble, similar to the following, is included on the publication and on all related printed materials: “(Title) is an independent (publication) and has not been authorized, sponsored, or otherwise approved by Core Devices LLC.”

15. **3.6** A trademark attribution notice is included in the credit section giving notice of Pebble’s ownership of its trademark(s). Please refer to the section below titled “Proper Trademark Notice and Attribution.”

16. **4.**  **Web Sites:** Web sites that serve only as noncommercial electronic informational forums concerning a Pebble product or technology may use the appropriate Pebble word mark, provided such use complies with the guidelines set forth in Section 3 above.

### Unauthorized Use of Pebble Trademarks

1. **1.**  **Company, Product, or Service Name:** You may not use or register, in whole or in part, Pebble or any other Pebble trademark, including Pebble-owned graphic symbols, logos, icons, or an alteration thereof, as or as part of a company name, trade name, product name, or service name except as specifically noted in these guidelines.

2. **2.**  **Pebble’s Logos and Pebble-owned Graphic Symbols:** You may not use a Pebble logo or any other Pebble-owned graphic symbol or icon on or in connection with web sites, products, packaging, manuals, promotional/advertising materials, or for any other purpose except pursuant to an express written trademark license from Pebble, such as a reseller agreement.

3. **3.**  **Variations, Takeoffs or Abbreviations:** You may not use a variation of a Pebble logo for any purpose. Third parties cannot use a variation, phonetic equivalent, foreign language equivalent, takeoff, or abbreviation of a Pebble trademark for any purpose. For example:

Not acceptable:

- Pebbletree
- Pebble Cart
- PebMart
- RunPeb
- SoccerPebble

1. **4.**  **Disparaging Manner:** You may not use a Pebble trademark or any other Pebble-owned graphic symbol, logo, or icon in a disparaging manner.

2. **5.**  **Endorsement or Sponsorship:** You may not use Pebble or any other Pebble trademark, including Pebble-owned graphic symbols/logos, or icons, in a manner that would imply Pebble’s affiliation with or endorsement, sponsorship, or support of a third party product or service.

3. **6.**  **Merchandise Items:** You may not manufacture, sell or give-away merchandise items, such as T-shirts and mugs, bearing Pebble or any other Pebble trademark, including symbols, logos, or icons, except pursuant to an express written trademark license from Pebble.

4. **7.**  **Pebble’s Trade Dress:** You may not imitate the distinctive Pebble packaging, web site design, logos, or typefaces.

5. **8.**  **Slogans and Taglines:** You may not use or imitate a Pebble slogan or tagline. For example: “Tiny Moments of Awesome.”

6. **9.**  **Domain Names:** You may not use an identical or virtually identical Pebble trademark as a second level domain name.

Not acceptable:

- “pebble.com”
- “peble.com”
- “pebblee.com”

### Rules for Proper Use of Pebble Trademarks

1. **1.** Trademarks are adjectives used to modify nouns; the noun is the generic name of a product or service.

2. **2.** As adjectives, trademarks may not be used in the plural or possessive form.

Correct: I bought two Pebble smartwatches.

Not Correct: I bought two Pebbles.

1. **3.** An appropriate generic term must appear after the trademark the first time it appears in a printed piece, and as often as is reasonable after that.

2. **4.** Always spell and capitalize Pebble’s trademarks in accordance with their registration. Do not shorten or abbreviate Pebble product names. Do not make up names that contain Pebble trademarks.

### Proper Trademark Notice and Attribution

1. **1.**  **Distribution Within the United States Only:**

2. **1.1** On product, product documentation, or other product communications that will be distributed only in the United States, use the appropriate trademark symbol (TM, SM, ®) the first time the Pebble trademark appears in the text of the advertisement, brochure, or other material.

3. **1.2** Properly display the correct trademark symbol, spelling of the trademark, and generic term to use with the trademark.

4. **1.3** Include an attribution of Pebble’s ownership of its trademarks within the credit notice section of your product, product documentation, or other product communication. Following are the correct formats:

5. **2.**  **Distribution Outside the United States:**

6. **2.1** Do not use trademark symbols on products, product documentation, or other product communications that will be distributed outside the United States.

7. **2.2** Use one of the following international credit notices:

\_\_\_\_\_\_\_\_\_ is a trademark of Core Devices LLC, registered in the U.S. and other countries.

\_\_\_\_\_\_\_\_\_ is a trademark of Core Devices LLC

### Depictions of Pebble Products

1. **1.**  **Endorsement or Sponsorship:** Pebble does not support the use of its logos, company names, product names, or images of Pebble products by other parties in marketing, promotional or advertising materials as their use may create the perception that Pebble endorses or sponsors the product, service or promotion.

2. **2.**  **Compatibility:** If you are a developer, you may show an image of a Pebble product in your promotional/advertising materials to depict that your product is compatible with, or otherwise works with, the Pebble product or technology, provided you comply with the following requirements:

3. **2.1** Your product is in fact compatible with, or otherwise works with, the referenced Pebble product.

4. **2.2** The image is an actual photograph of the genuine Pebble product and not an artist’s rendering (Note: You must obtain express written permission from Pebble before using any photograph owned or licensed by Pebble).

5. **2.3** The Pebble product is shown only in the best light, in a manner or context that reflects favorably on the Pebble products and on Core Devices LLC.

6. **2.4** The reference to Pebble does not create a sense of endorsement or sponsorship by, or other false association with, Pebble or Pebble products.

For further information with respect to Pebble’s copyrights, please submit your request in writing through the [contact page](https://developer.repebble.com/contact.md).


---


---

# Pebble Developer Distribution Agreement

Source: https://developer.repebble.com/legal/distribution/

**THIS AGREEMENT CONTAINS A BINDING ARBITRATION PROVISION AND TIME LIMIT ON SUBMITTING CLAIMS THAT AFFECT YOUR RIGHTS. PLEASE READ THESE TERMS AND CONDITIONS CAREFULLY.**

## 1. Definitions.

1. **1.1.**  **"Agreement"** means this Pebble Developer Distribution Agreement.
2. **1.2.**  **"Brand Features"** means the trade names, trademarks, service marks, logos, domain names, and other distinctive brand features of each party, respectively, as owned (or licensed) by such party from time to time.
3. **1.3.**  **"Companion Apps"** means software applications for Companion Devices that connect to and communicate with Devices through the Pebble Mobile App(s).
4. **1.4.**  **"Companion Devices"** means Android and iOS mobile devices that can connect to and communicate with Devices via the Pebble Mobile App(s) and/or Companion Apps.
5. **1.5.**  **"Developer Account"** means your registered developer account that is required for you to be able to distribute Products via the Pebble Mobile App(s).
6. **1.6.**  **"Devices"** means an authorized Pebble smartwatch or other device made, distributed or licensed by Pebble to use the Pebble Platform.
7. **1.7.**  **"Pebble"** means Core Devices LLC.
8. **1.8.** **"Pebble Mobile App(s)"** means the mobile applications made available by Pebble for use with Android or iOS mobile devices that provide a marketplace that enables users to search for Products to download to use with Devices and with Companion Devices.
9. **1.9.**  **"Products"** means software applications and related digital materials that are distributed via the Pebble Mobile App(s). Products may be applications for use on a Device and/or may be Companion Apps.
10. **1.10.**  **"Pebble Platform"** means the Pebble hardware mobile device firmware and software application platform.

## 2. Agreement Formation.

1. **2.1.**  **Acceptance of this Agreement.** You must accept this Agreement before you distribute or install your Products through the Pebble Mobile App(s). By submitting any Product for distribution via the Pebble Mobile App(s), or by clicking to accept this Agreement, you hereby agree to the terms and conditions of this Agreement. Do not accept this Agreement or submit any Products for distribution via the Pebble Mobile App(s) if you or your company is barred from use of the Pebble Mobile App(s) or the distribution of your Products under the laws or regulations of the United States or any other country.
2. **2.2.**  **Authority.** You represent and warrant that you are of the legal age of majority in the country in which you reside (typically 18) or that you have your parent or legal guardian's permission to agree to these terms. If you are agreeing to be bound by this Agreement on behalf of your employer or another entity, you represent and warrant that you have full legal authority to bind your employer or such entity to this Agreement. If you do not have such legal authority, you may not accept this Agreement or submit Products for the Pebble Mobile App(s) on behalf of your employer or any other entity.

## 3. License Grants.

1. **3.1.** You grant to Pebble a non-exclusive, worldwide and royalty-free license to: (a) copy, perform, display and use the Products for administrative and demonstration purposes in connection with the operation and marketing of the Pebble Mobile App(s); and (b) use the Products to make improvements to the Pebble Platform.
2. **3.2.** You grant to Pebble a non-exclusive and royalty-free license to distribute the Products according to any publishing options selected by you on the Product upload for the Pebble Mobile App(s). You further grant Pebble a non- exclusive and royalty-free license to copy the JavaScript included in your Product and store that code in a central location in the iOS version of the Smartwatch App for review and approval by Apple Corporation.
3. **3.3.** Pebble may use consultants and other contractors in connection with the performance of its obligations and to exercise its rights under this Agreement, provided that such consultants and contractors are subject to the same obligations as Pebble. After termination of this Agreement, Pebble will not distribute your Product, but may retain and use copies of the Product for support purposes.
4. **3.4.** You grant to the user a non-exclusive, worldwide and perpetual license to perform, display and use the Product on the Devices and/or Companion Devices, as applicable. If you choose, you may include a separate end user license agreement in your Product that will govern the user's rights to the Product in lieu of the previous sentence.
5. **3.5.** You represent and warrant that you have all intellectual property rights, including all necessary patent, trademark, trade secret, copyright or other proprietary rights, in and to your Products. If you use third-party materials, you represent and warrant that you have the right to distribute the third- party materials in your Products. You agree that you will not submit material to Pebble that is copyrighted, protected by trade secret or otherwise subject to third-party proprietary rights, including patent, privacy and publicity rights, unless you are the owner of such rights or have sufficient permission from their rightful owner to submit the material in accordance with this Agreement.

## 4. Brand Features and Publicity.

1. **4.1.**  **Brand feature Ownership and License.** Each party will own all right, title and interest (including, without limitation, all intellectual property rights) in and to its Brand Features. Except to the limited extent expressly provided in this Agreement, neither party grants, nor will the other party acquire, any right, title or interest (including, without limitation, any implied license) in or to any Brand Features of the other party. Subject to the terms and conditions of this Agreement, you grant to Pebble a limited, non-exclusive license during the term of this Agreement to display your Brand Features, submitted by you to Pebble, for use in connection with the distribution and sale of your Products through the Pebble Mobile App(s) and/or to otherwise fulfill Pebble's obligations under this Agreement. If you discontinue the distribution of specific Products on the Pebble Mobile App(s), Pebble will cease use of the discontinued Products' Brand Features pursuant to this Section 4.1, except as necessary to allow Pebble to facilitate any reinstalls for users who downloaded the Products prior to the date you removed them from the Pebble Mobile App(s).
2. **4.2.**  **No Confusion.** Unless you have received Pebble's express written permission, you will not otherwise use any trademark, service mark, commercial symbol or other proprietary right of Pebble as part of the title for any of your Products.
3. **4.3.**  **Publicity.** In addition to the license granted in 4.1 above, for purposes of marketing the presence and distribution of the your Products via the Pebble Mobile App(s), Pebble may include your Brand Features submitted by you to Pebble: (a) within the Pebble Mobile App(s) and in any Pebble-owned online or mobile properties; (b) in other online or mobile communications; (c) in presentations; and (d) in customer lists, which appear either online or on mobile devices (which includes, without limitation, customer lists posted on Pebble websites). If you discontinue the distribution of specific Products via the Pebble Mobile App(s), Pebble will cease use of the discontinued Products' Brand Features for such marketing purposes within a reasonable period of time. Pebble grants to you a limited, non-exclusive, worldwide, royalty-free license to use the Pebble Brand Features for the term of this Agreement solely for marketing of your Products and only in accordance with the Pebble Brand Guidelines, which can be found at [https://developer.repebble.com/legal/pebble-trademark/](https://developer.repebble.com/legal/pebble-trademark.md).

## 5. Your Use of the Pebble Mobile App(s) Market.

1. **5.1.**  **Limited License.** Except for the license rights granted by you in Sections 3 and 4 above, Pebble agrees that it obtains no right, title or interest from you (or your licensors) under this Agreement in or to any of your Products, including any intellectual property rights in those Products.
2. **5.2.**  **Use of Apps.** You agree to use the Pebble Mobile App(s) and related market only for purposes that are permitted by: (a) this Agreement; and (b) any applicable law, regulation or generally accepted practices or guidelines in the relevant jurisdictions in which your Products are distributed or used (including any laws regarding the export of data or software to and from the United States or other relevant countries).
3. **5.3.**  **Protection of Users.** You agree that if you use the Pebble Mobile App(s) to distribute your Products, you will protect the privacy and legal rights of your users, prominently display a privacy policy that describes to your users the information that is collected by you and your Products and how such information is used and shared. You will obtain all required consents from your users regarding the collection, use and disclosure of your users' personal information. You will maintain and process all user data in accordance with your privacy policy and all applicable laws and regulations in any countries in which your Products are distributed or used.
4. **5.4.**  **Prohibited Actions.** You agree that you will not engage in any activity with the Pebble Mobile App(s) and/or the related market, including the development or distribution of Products, which interferes with, disrupts, damages or accesses in an unauthorized manner the devices, servers, networks or other properties or services of any third party, including, but not limited to, those related to the providers of the Companion Devices and their users, Pebble or any mobile network operator.
5. **5.5.**  **Non-Compete.** You may not use the Pebble Mobile App(s) to distribute or make available any Product whose primary purpose is to facilitate the distribution of software applications for Android and/or iOS mobile devices that do not make use of, do not interact with and/or are unrelated to the Devices.
6. **5.6.**  **Sole Responsibility.** You agree that you are solely responsible for (and that Pebble has no responsibility to you or to any third party for) any Products you distribute through the Pebble Mobile App(s) and for the consequences of your actions (including any loss or damage that Pebble may suffer as a result). You agree that you are solely responsible for (and that Pebble has no responsibility to you or to any third party for) any breach of your obligations under this Agreement, any applicable third-party contract or terms of service, or any applicable law or regulation and for the consequences (including any loss or damage which Pebble or any third party may suffer) of any such breach.
7. **5.7.**  **Product Ratings.** The Pebble Mobile App(s) and the related web pages offered by Pebble will allow users to rate Products. Product ratings will be used to determine the placement of Products on the Pebble Mobile App(s), with higher- rated Products generally given better placement, subject to Pebble's ability to change such placement in Pebble's sole discretion. The Pebble Mobile App(s) may also assign you a composite score for any Product that has not received user ratings. A composite score will be a representation of the quality of your Product based on your history and will be determined in Pebble's sole discretion. For new developers without Product history, Pebble may use or publish performance measurements, such as uninstall rates, to identify or remove Products that are not meeting acceptable standards, as determined by Pebble in Pebble's sole discretion. Pebble reserves the right to display Products to users in a manner that will be determined in Pebble's sole discretion. Your Products may be subject to user ratings to which you may not agree. You may contact Pebble if you have any questions or concerns regarding such ratings.
8. **5.8.** **Uploading Products to Pebble Mobile App(s).** You will be responsible for uploading your Products to the Pebble Mobile App(s), providing required Product information to users and accurately disclosing the security permissions necessary for the Product to function on user Devices and/or Companion Devices, as applicable. Products that are not properly uploaded will not be published in the Pebble Mobile App(s).
9. **5.9.**  **Restricted Content.** Any Product you distribute on the Pebble Mobile App(s) must adhere to the Developer Program Policies, which can be found at [https://play.google/developer-content-policy/](https://play.google/developer-content-policy/).

## 6. Product Takedowns.

1. **6.1.**  **Your Takedowns.** You may remove your Products from future distribution via the Pebble Mobile App(s) at any time, but you must comply with this Agreement for any Products distributed through the Pebble Mobile App(s) prior to removal. Removing your Products from future distribution does not: (a) affect the license rights of users who have previously downloaded your Products; (b) remove your Products from Devices or from any part of the location where previously purchased or downloaded applications are stored by Pebble on behalf of users; or (c) change your obligation to deliver or support Products or services that have been previously downloaded by users.

2. **6.2.**  **Pebble Takedowns.** While Pebble does not undertake any obligations to monitor the Products or their content, if Pebble is notified by you or otherwise becomes aware and determines in its sole discretion that a Product, or any portion thereof, or your Brand Features: (a) violates the intellectual property rights or any other rights of any third party; (b) violates any applicable law or is subject to an injunction; (c) is pornographic, obscene or otherwise violates Pebble's hosting policies or other terms of service as may be updated by Pebble from time to time in its sole discretion; (d) is being distributed by you improperly; (e) may create liability for Pebble or a third party app store provider; (f) is deemed by Pebble to have a virus or is deemed to be malware, spyware or have an adverse impact on Pebble's or a third-party communication carrier's network; (g) violates the terms of this Agreement; or (h) display of the Product is impacting the integrity of Pebble's servers (i.e., users are unable to access such content or otherwise experience difficulty), Pebble may remove the Product from the Pebble Mobile App(s) or reclassify the Product in its sole discretion. Pebble reserves the right to suspend and/or bar any developer and the related Products from the Pebble Mobile App(s) in its sole discretion.

Pebble enters into distribution agreements with device manufacturers and communication carriers to place the Pebble Mobile App(s) on the app stores for Companion Devices. These distribution agreements may require the involuntary removal of Products in violation of the Companion Device manufacturer's or communication carrier's terms of service.

## 7. Privacy.

Pebble may collect certain usage statistics from the Devices using your Products, including, but not limited to, information of how the Products and Devices are being used. This information will be collected and used in accordance with the Pebble Privacy Policy, which can be found at [https://rePebble.com/legal/privacy/](https://rePebble.com/legal/privacy/).

## 8. Fees and Payments.

At this time, Pebble does not charge any fees to upload a Product for distribution via the Pebble Mobile App(s) and does not have in place any mechanism to enable you to charge any fees for the use of your Product. If this changes in the future, Pebble will update this Agreement to reflect the changes in accordance with the terms of Section 15.

## 9. Term and Termination.

This Agreement is effective until terminated by Pebble or you as described below.

1. **9.1.** You may terminate this Agreement by providing Pebble with thirty (30) days' prior written notice, unless this Agreement otherwise terminates pursuant to Section 9.2.
2. **9.2.** Pebble may terminate this Agreement at any time if: (a) you have breached any provision of the this Agreement; (b) Pebble is legally required to do so; or (c) Pebble decides not to provide the Pebble Mobile App(s) or services related to the Pebble Mobile App(s) to users in the country in which you reside.
3. **9.3.** The provisions of Sections 1, 4.3, 7, 9.3, and 10 through 16 of this Agreement will survive any termination or expiration of this Agreement.

## 10. No Warranty.

YOU EXPRESSLY ACKNOWLEDGE AND AGREE THAT YOUR USE OF THE PEBBLE MOBILE APP(S) IS AT YOUR SOLE RISK AND THAT THE PEBBLE MOBILE APP(S) ARE PROVIDED TO YOU ON AN "AS IS" BASIS AND WITHOUT WARRANTY OF ANY KIND. PEBBLE DISCLAIMS ALL WARRANTIES, STATUTORY, EXPRESS OR IMPLIED, RELATING TO THE SMARTWATCH APP(S), INCLUDING, BUT NOT LIMITED TO, THE WARRANTIES OF NON-INFRINGEMENT OF THIRD PARTY RIGHTS, MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE. YOU AGREE THAT YOUR USE OF THE PEBBLE MOBILE APP(S) IS AT YOUR OWN DISCRETION AND RISK AND YOU ARE SOLELY RESPONSIBLE FOR ANY DAMAGE TO YOUR COMPUTER SYSTEM OR OTHER DEVICE OR ANY LOSS OF DATA THAT RESULTS FROM SUCH USE. YOU ACKNOWLEDGE AND AGREE THAT PEBBLE CANNOT ENSURE THAT PRODUCTS SUBMITTED BY OR ON BEHALF OF YOU WILL BE PROTECTED FROM THEFT OR MISUSE OR FREE OF VIRUSES OR OTHER DESTRUCTIVE FEATURES, AND THAT PEBBLE WILL HAVE NO LIABILITY ARISING FROM A FAILURE OF ANY SECURITY TECHNOLOGY OR PROCEDURE OR OF ANY USER TO COMPLY WITH ANY TERMS OF USE REGARDING THE PEBBLE MOBILE APP(S) OR OTHERWISE.

## 11. Limitation of Liability.

1. **11.1.**  **No Liability for Consequential Damages.** TO THE MAXIMUM EXTENT PERMITTED BY LAW, IN NO EVENT WILL PEBBLE BE LIABLE FOR ANY LOSS OF USE, INTERRUPTION OF BUSINESS, OR INDIRECT, SPECIAL, INCIDENTAL OR CONSEQUENTIAL DAMAGES OF ANY KIND (INCLUDING LOST PROFITS) ARISING OUT OF THE USE OF THE PEBBLE MOBILE APP(S) OR THE DISTRIBUTION AND USE OF YOUR PRODUCTS REGARDLESS OF THE FORM OF ACTION, WHETHER IN CONTRACT, TORT (INCLUDING NEGLIGENCE), STRICT PRODUCT LIABILITY OR OTHERWISE, EVEN IF PEBBLE HAS BEEN ADVISED OF THE POSSIBILITY OF SUCH DAMAGES.
2. **11.2.**  **Limitation on Direct Damages.** IN NO EVENT WILL PEBBLE'S AGGREGATE LIABILITY TO YOU UNDER THIS AGREEMENT EXCEED ONE HUNDRED DOLLARS (USD $100).
3. **11.3.**  **Allocation of Risk.** You and Pebble agree that the foregoing warranty disclaimer and limitation of liability in Sections 10 and 11, respectively, fairly allocate the risks in this Agreement between the parties. You and Pebble further agree that this allocation is an essential element of the basis of the bargain between the parties, that Pebble would not have entered this Agreement without these limitations, and that the limitations will apply notwithstanding any failure of the essential purpose of this Agreement or any limited remedy hereunder.

## 12. Indemnification.

To the maximum extent permitted by law, you agree to defend, indemnify and hold harmless Pebble, its affiliates and their respective directors, officers, employees, agents and representatives from and against any and all claims, actions, suits or proceedings, as well as any and all losses, liabilities, damages, costs and expenses (including reasonable attorneys' fees) arising out of or allegedly based (in whole or in part) on: (a) your use of the Pebble Mobile App(s); (b) your Product(s) (and any content contained therein); (c) any violation by you of any applicable law or regulation, including, without limitation, the violation of any privacy law or regulation; or (d) any non- compliance by you with the terms of this Agreement.

## 13. Export.

You acknowledge and agree that you will not import, export, or re-export, directly or indirectly, any commodity (including, without limitation, the Product to any country in violation of the laws and regulations of any applicable jurisdiction. This restriction expressly includes, without limitation, the export regulations of the United States, and the import and export restrictions of the various European countries. You further agree to defend, indemnify and hold harmless Pebble, its affiliates and their respective directors, officers, employees, agents and representatives from any losses, costs, claims or other liabilities arising out of your breach of this Section 13.

## 14. Dispute Resolution and Binding Arbitration Provision.

**Definitions.** As used in this Arbitration Provision, the terms **" Pebble ," "we," "us,"** and **"our"** refer to **Core Devices LLC** , including its subsidiaries and agents; the terms **" you"** and **" your"** refer to you as an individual as well as other individuals you allow to access or use the Products, and any legal entity you control, work for, or represent when you access or use the Products. The word " Products" means your access to and/or use of any Pebble website, advertisement or promotion and any product, service, or software that you obtain from or through Pebble. The word "Claims" means all claims, disputes, or controversies between you and us of any nature or kind, whether pre-existing, present, or future, that arise from or relate to the Products. This includes but is not limited to disagreements about the validity, enforceability, or scope of this Arbitration Provision.

Informal Efforts to Resolve Dispute. If a dispute arises between you and Pebble, you should first attempt to resolve it by sending the details of your complaint, including your contact information for a response, through the [contact page](https://developer.repebble.com/contact.md). We will attempt in good faith to resolve all Claims submitted this way within fifteen (15) days of receipt.

Agreement to Arbitrate; Right to Opt Out. If informal efforts to resolve Claims fail or are not used, you agree that any and all Claims will be resolved exclusively by binding arbitration as described herein, except that: (i)you may assert Claims in a small claims court in the United States if your Claims meet the court's jurisdictional requirements; and (ii) either party may pursue Claims and relief in a court of competent jurisdiction regarding the validity and/or infringement of a party's intellectual property rights.

There is no judge or jury in arbitration, and court review of an arbitration award is very limited. However, an arbitrator can award to you on an individual basis the same damages and forms of relief as a court could (including injunctive and declaratory relief as well as statutory damages), and must follow the law and terms of this Agreement as a court would. Any arbitration under this Agreement will take place on an individual basis; class arbitrations and class actions and private attorney general actions are not permitted.

**IF YOU DO NOT WISH TO BE BOUND BY THIS ARBITRATION PROVISION, YOU MUST NOTIFY PEBBLE IN WRITING WITHIN 30 DAYS FROM THE DATE THAT YOU FIRST ACCEPT OR HAVE ACCESS TO THIS AGREEMENT BY SUBMITTING AN OPT-OUT REQUEST THROUGH THE [CONTACT PAGE](https://developer.repebble.com/contact.md). YOUR WRITTEN NOTIFICATION MUST INCLUDE YOUR NAME, ADDRESS, the email address you used to register with PEBBLE, AND A clear STATEMENT THAT YOU DO NOT WISH TO RESOLVE DISPUTES WITH us THROUGH ARBITRATION. YOUR DECISION TO OPT OUT OF THIS ARBITRATION PROVISION WILL HAVE NO ADVERSE EFFECT ON YOUR RELATIONSHIP WITH us OR THE DELIVERY OF PRODUCTS TO YOU by us. IF YOU HAVE PREVIOUSLY NOTIFIED us OF YOUR DECISION TO OPT OUT OF ARBITRATION, YOU DO NOT NEED TO DO SO AGAIN.**

**Arbitration Fees.** The allocation and payment of all filing, administration and arbitrator fees will be governed by the JAMS's rules which limit the amount a consumer is required to pay. If the arbitrator determines that your Claims are not frivolous applying the standards of the Federal Rules of Civil Procedure, we agree to reimburse you the amount of all filing, administration and arbitrator fees you are required to pay for the arbitration.

**Arbitration Rules.** The arbitration will be conducted by the JAMS ("JAMS") under its rules if you are a resident of the United States; if your use of the Products has been principally for personal or household use, the JAMS' procedures for consumer-related disputes including the minimum fairness standards will also apply. If you are a resident of a country other than the United States, the arbitration will be conducted by the JAMS in San Francisco, California, under its rules for international arbitration, and you and we agree to submit to the personal jurisdiction of the U.S. federal court in San Francisco, California in order to compel arbitration, to stay proceedings pending arbitration, or to confirm, modify, vacate or enter judgment on the award entered by the arbitrator. In the event of a conflict or inconsistency between the applicable arbitration rules and this Arbitration Provision, this Arbitration Provision shall govern and control.

The arbitration will be conducted in the English language by a single arbitrator who is an attorney-at-law with at least fifteen years' experience in consumer and technology transactions and who is also a member of the JAMS roster of arbitrators. If you and we can't agree on a mutually acceptable arbitrator within fifteen (15) days after the arbitration is initiated, then the JAMS will pick a neutral arbitrator who meets the qualifications. The JAMS rules are available at [http://www.jamsadr.com](http://www.jamsadr.com) , or by calling 1- 800 – 352- 5267 from inside the United States or +44 207 583 9808 from outside the United States.

**Initiating Arbitration.** To begin an arbitration proceeding, you must follow the procedures specified by the applicable JAMS rules as described on their website at [http://www.jamsadr.com](http://www.jamsadr.com).

**Time Restriction.** YOU MUST FILE A COMPLAINT WITH JAMS OR A PERMITTED COURT WITHIN ONE (1) YEAR OF THE DATE OF THE OCCURRENCE OF THE EVENT OR FACTS GIVING RISE TO A CLAIM, OR YOU WAIVE THE RIGHT TO PURSUE ANY CLAIM BASED UPON SUCH EVENT, FACTS OR DISPUTE.

**Arbitration Process.** Because appearing in person for arbitration can be unduly burdensome in the circumstances, arbitration under this Arbitration Provision shall not require any personal appearance by the parties or witnesses unless mutually agreed. Either or both parties may participate by written submissions, telephone calls, or other means of remote communication as allowed by the arbitrator. The arbitration proceedings will be conducted in the English language at a location designated by the JAMS that is the most convenient for you.

The arbitration can only decide Claim(s) between you and us, and may not consolidate or join the claims of other persons that may have similar claims. There shall be no pre-arbitration discovery except as provided for in the applicable JAMS rules. The arbitrator will honor claims of privilege recognized by law and will take reasonable steps to protect customer account information and other confidential or proprietary information.

In conducting the arbitration proceeding, the arbitrator will apply the law of the State of California (without regard to its conflicts of law provisions) including U.S. federal law for matters covered by federal law (_e.g._ the Federal Arbitration Act). The confidentiality provisions of this Agreement will be enforceable under the provisions of the California Uniform Trade Secrets Act, California Civil Code Section 3426, as amended. At the request of any party, the arbitrator shall provide a brief written explanation of the basis for the decision and award. Judgment upon the award rendered by the arbitrator may be entered in any court having jurisdiction. The arbitrator's decision will be final and binding on the parties except for any right to appeal under the JAMS rules or the Federal Arbitration Act.

**Recovery and Attorneys' Fees.** If the arbitrator rules in your favor on the merits of any Claim you bring against us and issues you an award that is greater in monetary value than our last written settlement offer made to you before written submissions are made to the arbitrator, then we will (i) pay you 150% of your arbitration damages award, up to $1,000 over and above your damages award; and (ii) pay your attorneys, if any, the amount of attorneys' fees, and reimburse any expenses (including expert witness fees and costs) that you or your attorney reasonably incurred for investigating, preparing, and pursuing your Claim in arbitration. The arbitrator may make rulings and resolve disputes as to the payment and reimbursement of such fees, expenses, and the alternative payment and the attorney premium at any time during the proceeding and upon request from either party made within 14 days of the arbitrator's ruling on the merits. The right to attorneys' fees and expenses discussed above supplements any right to attorneys' fees and expenses you may have under applicable law, although you may not recover duplicative awards of attorneys' fees or costs. If your use of the Products was principally for personal or household use, neither party will be entitled to any award of punitive or special damages and Pebble waives any right it may have to seek an award of attorneys' fees and expenses from you in connection with any arbitration of Claims between us.

**Confidentiality.** You and we shall keep confidential any information exchanged during the arbitration as well as the decision of the arbitrator made with respect to any Claim(s) arbitrated under this Arbitration Provision and, with the exception of disclosure to your or our attorneys, accountants, auditors, and other legal or financial advisors, neither party shall disclose such information or decision to any other person unless required to do so by law.

**Continuing Obligation to Arbitrate; Severability.** This Arbitration Provision shall survive termination of your access to or use of any Products and related agreements. If any portion of this Arbitration Provision is deemed invalid or unenforceable at law, such invalid or unenforceable provision will be interpreted, construed or reformed to the extent required to make it valid and enforceable, and this shall not invalidate the remaining portions of this Arbitration Provision.

**Contact:**

Core Devices LLC, ATTN: **LEGAL/ARBITRATION** , through the [contact page](https://developer.repebble.com/contact.md).

## 15. Changes to the Agreement.

Pebble may make changes to this Agreement at any time by sending you notice by email describing the modifications made. Pebble will also post a notification on the Pebble web site. The changes will become effective, and will be deemed accepted by you: (a) immediately for those who first register with a Pebble Developer Account after the notification is posted; or (b) upon your acceptance of the modified Agreement for pre-existing developers; provided, however, that changes required by law will be deemed to be accepted and effective upon any use by you of the Pebble Mobile App(s) to distribute your Products after Pebble posts notice of such change. In the event that you do not agree with the modifications to the Agreement within thirty (30) days after the date the email is sent, then your rights under this Agreement will terminate automatically, which termination will be your sole and exclusive remedy.

## 16. General Provisions.

This Agreement is not assignable or transferable, in whole or in part, by you, whether involuntarily, by merger, operation of law or otherwise without Pebble's prior written consent. Any amalgamation or merger of a party with any third party, or the purchase or all or substantially all of the assets of a party, will be deemed an assignment requiring consent. Any attempted transfer in violation of this section is void. A waiver of any default hereunder or of any of the terms and conditions of this Agreement will not be deemed to be a continuing waiver or a waiver of any other default or of any other term or condition, but will apply solely to the instance to which such waiver is directed. The exercise of any right or remedy provided in this Agreement will be without prejudice to the right to exercise any other right or remedy provided by law or equity, except as expressly limited by this Agreement. Captions in this Agreement are for the convenience of the parties only and will not affect the interpretation or construction of this Agreement. In the event any provision of this Agreement is held to be invalid or unenforceable, such provision will be severed from the remainder of this Agreement, and such remainder will remain in force and effect. The parties agree to replace any such invalid provision with a valid provision that most closely approximates the intent and economic effect of the invalid provision. This Agreement constitutes the entire agreement between the parties relating to this subject matter and supersedes all prior and/or simultaneous representations, discussions, negotiations and agreements relating to the Pebble Mobile App(s), whether written or oral.


---


---

# Pebble Developer Program Policies

Source: https://developer.repebble.com/legal/program-policies/

The policies listed below play an important role in maintaining a positive experience for everyone using the Pebble Mobile App(s) and the related Products. Defined terms used here have the same meaning as in the Pebble Developer Distribution Agreement. Be sure to check back from time to time, as these policies may change.

## 1. Content Policies.

Our content policies apply to any content your Product displays or links to, including any ads it shows to users and any user-generated content it hosts or links to. Further, our content policies apply to any content from your Developer Account, which is publicly displayed in the Pebble Mobile App(s), or any webpages or marketing materials for your Products.

1. **1.1.**  **Sexually Explicit Material.** Products that contain or promote pornography are prohibited. This includes sexually explicit or erotic content, icons, titles, or descriptions. Pebble has a zero-tolerance policy against child sexual abuse imagery. If we become aware of content with child sexual abuse imagery, we will report it to the appropriate authorities and delete the accounts of those involved with the distribution.

2. **1.2.**  **Violence and Bullying.** Depictions of gratuitous violence are not allowed. Products should not contain materials that threaten, harass or bully other users.

3. **1.3.**  **Hate Speech.** Pebble does not allow content advocating against groups of people based on their race or ethnic origin, religion, disability, gender, age, veteran status or sexual orientation/gender identity.

4. **1.4.**  **Impersonation or Deceptive Behavior.** Don't pretend to be someone else and don't represent that your Products are authorized by or produced by another company or organization if that is not the case. Products, apps or the ads they contain also must not mimic functionality or warnings from the operating system or other apps. Products must not contain false or misleading information in any content, title, icon, description or screenshots. Developers must not divert users or provide links to any other site that mimics or passes itself off as another app or service. Products and apps must not have names or icons that appear confusingly similar to existing products or to apps supplied with the Device.

5. **1.5.**  **Intellectual Property.** Don't infringe on the intellectual property rights of others (including, without limitation, patent, trademark, trade secret, copyright and other proprietary rights) or encourage or induce infringement of intellectual property rights. We will respond to clear notices of alleged copyright infringement. For more information or to file a Digital Millennium Copyright Act request, please see our Terms of Service, which can be found at [https://rePebble.com/legal/terms\_of\_use](https://rePebble.com/legal/terms_of_use).

6. **1.6.**  **Personal and Confidential Information.** We don't allow unauthorized publishing or disclosure of people's private and confidential information, such as credit card numbers, government identification numbers, driver's and other license numbers, non-public contacts or any other information that is not publicly accessible.

7. **1.7.**  **Illegal Activities.** Keep it legal. Don't engage in unlawful activities on your Products, such as the sale of prescription drugs without a prescription.

8. **1.8.**  **Gambling.** We don't allow content or services that facilitate online gambling, including, but not limited to, online casinos, sports betting and lotteries, or games of skill that offer prizes of cash or other value.

9. **1.9.**  **Dangerous Products.** We don't allow Products that harm, interfere with the operation of, or access in an unauthorized manner, networks, servers or other infrastructure. Don't transmit or link to viruses, worms, defects, Trojan horses, malware or any other items that may introduce security vulnerabilities to or harm user Devices, apps or personal data. Products that collect information (such as the user's location or behavior) without the user's knowledge (spyware) are prohibited. Malicious scripts and password phishing scams are also prohibited on the Pebble Marketplace, as are apps that cause users to unknowingly download or install apps from sources outside of the Pebble Marketplace. A Product downloaded from the Pebble Mobile App(s) may not modify, replace or update its own binary code using any method other than the update mechanism of the Pebble Mobile App(s).

## 2. System Interference.

1. **2.1.**  **Consent to Changes.** Products downloaded from the Pebble Mobile App(s) (or its components or derivative elements) must not make changes to the user's Device and/or Companion Device outside of the app without the user's knowledge and consent. This includes behavior, such as replacing or reordering the default presentation of apps, widgets or the settings on the Device. If an app makes such changes with the user's knowledge and consent, it must be clear to the user which app has made the change and the user must be able to reverse the change easily or uninstall the app altogether.

2. **2.2.**  **Advertisements.** Products and their ads must not display advertisements through system level notifications on the user's Device, unless the notifications derive from an integral feature provided by the installed app (e.g., an airline app that notifies users of special deals or a game that notifies users of in-game promotions).

3. **2.3.**  **Disabling of Third-Party Apps.** Products must not encourage, incentivize or mislead users into removing or disabling third-party apps, except as part of a security service provided by the Product.

## 3. Network Usage and Terms.

Products must not create unpredictable network usage that has an adverse impact on a user's service charges or their carrier's network. Products also may not knowingly violate any third-party terms of service for allowed usage.

## 4. Spam and Placement in the Marketplace.

1. **4.1.** Do not post repetitive content.

2. **4.2.** Do not use irrelevant, misleading or excessive keywords in the Products' or apps' descriptions, titles or metadata.

3. **4.3.** Developers must not attempt to change the placement of any Products in the Pebble Mobile App(s) or manipulate any product ratings or reviews by unauthorized means, such as fraudulent installs, paid or fake reviews or ratings, or by offering incentives to rate Products.

4. **4.4.** Products that are created by an automated tool or wizard service must not be submitted to the Pebble Mobile App(s) by the operator of that service on behalf of other persons.

5. **4.5.** Do not post an app where the primary functionality is to: (a) drive affiliate traffic to a website; or (b) provide a view of a website not owned or administered by you (unless you have permission from the website owner/administrator to do so).

6. **4.6.** Do not send SMS, email or other messages on behalf of the user without providing the user with the ability to confirm content and intended recipient.

## 5. Promotion.

Products published on the Pebble Mobile App(s) may not directly or indirectly engage in or benefit from the following behavior: (a) promotion via deceptive ads on websites, apps or other properties, including simulated system, service or app notifications or alerts; (b) promotion or install tactics that cause redirection to the Pebble Mobile App(s) or the download of the app without informed user action; or (c) unsolicited promotion via SMS services. It is your responsibility to ensure that no ad network or affiliate uses such methods to direct users to pages that make your Products available for download.

## 6. Ad Policy.

The policy below covers all ads that are implemented in and bundled with Products and apps. This policy is important in maintaining a positive experience for everyone using the Pebble Platform. Be sure to check back from time to time, as these policies may change.

1. **6.1.**  **Developer Terms Apply to the Entire User Experience of Your Products and Apps.** Please be aware that Pebble's Developer Distribution Agreement and these Pebble Developer Program Policies (collectively, the **"Developer Terms"** ) apply to each of your Products, as well as any ads or third-party libraries bundled or made available through such Products. Ads are considered part of your Products and apps for purposes of content review and compliance with the Developer Terms. Please take care to use advertising that does not violate the Developer Terms. Ads that are inconsistent with a Product's content rating also violate our Developer Terms.

2. **6.2.**  **Ads Context.** Ads must not simulate or impersonate the user interface of any Products or notification and warning elements of an operating system. It must be clear to the user which Products or app each ad is associated with or implemented in.

3. **6.3.**  **Ad Walls and Interstitial Ads.** Interstitial ads may only be displayed inside of the Products they came with. Forcing a user to click on ads or submit personal information for advertising purposes in order to fully use a Product is prohibited. A prominent and accessible target must be made available to users in any interstitial ad so they may dismiss the ad without penalty or inadvertent click-through.

4. **6.4.**  **Interfering with Products and Third-Party Ads.** Ads associated with your Products must not interfere with other Products or their ads.

## 7. Policy Enforcement.

In the event that your Product is removed from the Pebble Mobile App(s), you will receive an email notification to that effect. If you have any questions or concerns regarding a removal, you may contact us at [https://developer.repebble.com/contact/](https://developer.repebble.com/contact.md). Serious or repeated violations of the Developer Terms will result in the termination of your Developer Account. Repeated infringement of intellectual property rights, including copyright, will also result in termination of your Developer Account.


---


---

# Pebble Legal Agreements

Source: https://developer.repebble.com/legal/

This developer site, CloudPebble, the Developer Dashboard and the Pebble appstore are operated by Core Devices LLC. Your use of them is governed by the Core Devices [Terms of Service](https://repebble.com/terms) and [Privacy Policy](https://repebble.com/privacy). See [Terms of Use](https://developer.repebble.com/legal/terms-of-use.md).

The [SDK License](https://developer.repebble.com/legal/sdk-license.md) page states the licenses the Pebble SDK, the `pebble` tool and this site are distributed under:

- The SDK is built from PebbleOS and is distributed under the Apache License, Version 2.0. You can use, modify and redistribute it under that license.
- "Pebble" is a trademark and there are restrictions on how you can use this word in the name and description of your app. See the [Trademark Usage Guidelines](https://developer.repebble.com/legal/pebble-trademark.md) for more details.
- You are responsible for making sure that you have the rights to all the assets (code, images, fonts, etc.) that you include in your applications.
- If you are collecting user, device or location data, or any personally identifiable information, you must get the user's consent first.

To distribute your applications on the Pebble appstore, you will also need to read and agree to the [Pebble Developer Distribution Agreement](https://developer.repebble.com/legal/distribution.md) and the [Pebble Developer Program Policies](https://developer.repebble.com/legal/program-policies.md).

- The applications you submit on the Pebble appstore do not go through a review process, but Core Devices can take down your app at any time if it does not comply with the agreement and the [Developer Program Policies](https://developer.repebble.com/legal/program-policies.md).
- If your app has been taken down and you believe that it should not have been removed, [contact us](https://developer.repebble.com/contact.md).
- In case of repeated takedowns, Core Devices can suspend and bar your developer account.
- You may not distribute apps designed to interfere with, disrupt or damage the user's Pebble or mobile device.
- You authorize Core Devices to use your submission (app binary, screenshots, etc.) to promote Pebble in marketing materials.


---


---

# Pebble SDK License

Source: https://developer.repebble.com/legal/sdk-license/

The Pebble SDK is built from the [PebbleOS](https://github.com/coredevices/pebbleos) source tree and is distributed under the [Apache License, Version 2.0](https://github.com/coredevices/pebbleos/blob/main/LICENSE). The license permits you to use, modify and redistribute the SDK, including as part of your own tools and apps, under the conditions set out in the license text.

The `pebble` tool is distributed under the [MIT License](https://github.com/coredevices/pebble-tool/blob/main/LICENSE).

The content of this developer site is licensed under the [Apache License, Version 2.0](https://github.com/coredevices/sdk-docs/blob/main/LICENSE) unless a page states otherwise.

Apps you build with the SDK are yours. Distributing them through the Pebble appstore is covered by the [Pebble Developer Distribution Agreement](https://developer.repebble.com/legal/distribution.md) and the [Pebble Developer Program Policies](https://developer.repebble.com/legal/program-policies.md). Use of the Pebble name and logo is covered by the [Trademark Usage Guidelines](https://developer.repebble.com/legal/pebble-trademark.md).


---


---

# Pebble Terms of Use

Source: https://developer.repebble.com/legal/terms-of-use/

This developer site, CloudPebble, the Developer Dashboard and the Pebble appstore are operated by Core Devices LLC.

Your use of these services is governed by the Core Devices [Terms of Service](https://repebble.com/terms) and [Privacy Policy](https://repebble.com/privacy).


---


---

# Pebble Open Source

Source: https://developer.repebble.com/open-source/

The Pebble firmware, SDK, mobile app and developer tools are open source. This page lists the repositories, along with SDKs written by the community.

All Core Devices repositories are on GitHub at [https://github.com/coredevices/](https://github.com/coredevices/).

## Firmware and SDK

### [PebbleOS](https://github.com/coredevices/pebbleos/)

The watch firmware. The Pebble SDK is built from this source tree. See the [PebbleOS section](https://developer.repebble.com/pebbleos.md) of this site to build it, run it in the emulator and contribute.

### [pebble-tool](https://github.com/coredevices/pebble-tool/)

The `pebble` command line tool, which builds, installs and debugs apps and manages SDKs.

### [SDK documentation](https://github.com/coredevices/sdk-docs/)

The source of this developer site.

### [Pebble examples](https://github.com/pebble-examples/)

Example apps and watchfaces in C and PebbleKit JS, one repository per example.

### [Alloy examples](https://github.com/Moddable-OpenSource/pebble-examples/)

Example apps and watchfaces written in JavaScript with Alloy.

### [Pebble watchface agent skill](https://github.com/coredevices/pebble-watchface-agent-skill/)

A skill for AI coding agents that builds and tests Pebble watchfaces with the SDK and the emulator.

## Mobile App and Tools

### [Pebble mobile app](https://github.com/coredevices/mobileapp/)

The Pebble mobile app for Android and iOS, including libpebble3, the Kotlin multiplatform library for talking to Pebble watches.

### [CloudPebble](https://github.com/coredevices/cloudpebble/)

The web IDE for building Pebble apps in the browser.

### [QEMU](https://github.com/coredevices/qemu/)

Fork of QEMU with Pebble machine types, used by the SDK emulator.

### [pypkjs](https://github.com/coredevices/pypkjs/)

Python implementation of PebbleKit JS, used by the SDK emulator.

## Community SDKs

### [zig-pebble-sdk](https://github.com/vsergeev/zig-pebble-sdk/)

Build Pebble watchapps and watchfaces in Zig, with access to the Pebble C API.

### [rust4pebble](https://github.com/jbellerb/rust4pebble/)

Rust bindings for the Pebble SDK.


---


---

# Welcome to the Pebble Developer Site

Build apps and watchfaces for Pebble smartwatches. [Don't have a Pebble? Get one here.](https://repebble.com)

## Get Started

Install the SDK locally or use CloudPebble, a browser-based IDE with no setup required.

[Get the SDK](https://developer.repebble.com/sdk.md)[Go to CloudPebble](https://cloudpebble.repebble.com)[Build with an AI Agent](https://developer.repebble.com/guides/ai-agents.md)

## Tutorials

Learn how to write your first Pebble app. Great for both new and experienced developers!

[Build with JavaScript](https://developer.repebble.com/tutorials/alloy-watchface-tutorial/)[Build with C](https://developer.repebble.com/tutorials/watchface-tutorial/)

## PebbleOS

Pebble watch firmware is now open source ([thanks Google!](https://ericmigi.com/blog/why-were-bringing-pebble-back/#todays-big-news-goog)). Build it, run it in the emulator, flash it to a watch and contribute changes.

[Develop PebbleOS](https://developer.repebble.com/pebbleos.md)

## Index 01

Connect [Index 01](https://repebble.com/index) ring to your own services with webhooks and MCP servers, and extend it with plugins.

[Build on Index 01](https://developer.repebble.com/index-01.md)


---


---

# Pebble is back!

Source: https://developer.repebble.com/weareback/

### Pebble is back!

In early 2025, Google open sourced PebbleOS (thank you Goog) and our new company Core Devices sprung up to begin making new Pebble watches.

[Get a new Pebble](https://store.repebble.com)[Get the SDK](https://developer.repebble.com/sdk.md)[PebbleOS Github](https://github.com/coredevices/PebbleOS)[Read the blog](https://ericmigi.com)


---


---

# Pebble.js - Pebble Package Edition!

Source: https://developer.repebble.com/blog/2016/12/22/pebblejs-package/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 22 December 2016
- [Jon Barlow](https://developer.repebble.com/blog/authors/jonb/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2016/12/22/pebblejs-package.md#comments)

We're pleased to announce that [Pebble.js](https://pebble.github.io/pebblejs/) has now been [published](https://www.npmjs.com/package/pebblejs) as a [_Pebble Package_](https://developer.repebble.com/guides/pebble-packages.md). Pebble.js lets developers easily create Pebble applications using JavaScript by executing the JavaScript code within the mobile application on a user's phone, rather than on the watch.

![Pebble.js as a Pebble Package](https://developer.repebble.com/assets/images/blog/2016-12-22-pebble-js.jpg)

Making Pebble.js a Pebble Package means Pebble.js projects can be converted to standard Pebble C projects. This gives benefits like the ability to easily utilize other Pebble Packages, such as [Clay for Pebble](https://www.npmjs.com/package/pebble-clay), or easily importing and exporting the project with [CloudPebble](https://cloudpebble.repebble.com/).

The Pebble.js package is using the [`develop`](https://github.com/pebble/pebblejs/tree/develop) branch from the [Pebble.js repository](https://github.com/pebble/pebblejs) on Github, and can be updated independently from CloudPebble deployments.

**It also supports the Diorite platform!**.

## Creating a New Project

The initial steps vary if you're using CloudPebble or the Local SDK. Follow the appropriate steps below to create a new project.

#### CloudPebble

If you're using CloudPebble, follow these initial steps:

1. Create a new project:

2. Add the following dependency:

3. Add a new `main.c` file and an `index.js` file.

Now continue to add the [default project files](#default-project-files).

#### Local SDK

If you're using the Local SDK, just create a new C project with Javascript support:

```
$ pebble new-project PROJECTNAME --javascript
```

Now continue to add the [default project files](#default-project-files).

#### Default Project Files

Copy and paste these default project files into your project, replacing any existing file contents:

**your-main.c**

```
#include \<pebble.h\>#include "pebblejs/simply.h"int main(void) {Simply \*simply = simply\_create();app\_event\_loop();simply\_destroy(simply);}
```

**index.js**

```
require('pebblejs');var UI = require('pebblejs/ui');var card = new UI.Card({title: 'Hello World',body: 'This is your first Pebble app!',scrollable: true});card.show();
```

At this point you should be able to compile and run your new project.

## Migrating an Existing Project

Unfortunately there isn't an automated way to migrate your existing Pebble.js project, but the steps are fairly straightforward.

1. Create a new project, following the [steps above](#creating-a-new-project).

2. Change the project settings to match your old project settings, including the UUID.

3. Copy your project resources (images, fonts etc.), and source files into the new project.

4. Compile and enjoy your new C project with Pebble.js support.

> Note: `index.js` is a direct replacement for `app.js`, which may be your old Javascript file.

## Next Steps?

Want to add Clay support to your project? It's now easy by following the standard Clay [Getting Started](https://github.com/pebble/clay#clay) instructions!

If you have any questions or problems, post the details on the [developer forum](https://forums.pebble.com/t/pebble-js-pebble-package-edition/27315) or [Discord](http://discord.gg/aRUAYFN).

Happy Holidays!

Jon Barlow + Team #PEBBLExFITBIT

* * *


---


---

# Announcing Pebble SDK 4.3

Source: https://developer.repebble.com/blog/2016/11/23/Announcing-Pebble-SDK-4.3/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 23 November 2016
- [Jon Barlow](https://developer.repebble.com/blog/authors/jonb/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2016/11/23/Announcing-Pebble-SDK-4.3.md#comments)

Things have been a bit 'quiet' recently, but we're back with another fresh Pebble SDK! In this release we've included one of the most frequently requested APIs, exposed the raw HRM sensor value, released PebbleKit 4.0, plus added an exciting new BLE HRM mode.

## It's. Oh. So quiet. Ssshhhhhh.

We've added an often requested method for developers to detect if _Quiet Time_ is enabled. To say that we had a lot of requests for this would be an understatement.

_Quiet Time_ can be enabled manually, via calendar events, or via scheduled times, so we've made a simple method for querying whether it's currently active.

All you need to do is check each minute if it's active. This is easily done within the tick event, as follows:

```
static void handle\_tick(struct tm \*tick\_time, TimeUnits units\_changed) {if (units\_changed & MINUTE\_UNIT) {if (quiet\_time\_is\_active()) {// It's nice and quiet} else {// Starts another big riot}}}
```

You may also peek this value, for example, to prevent your application from vibrating during _Quiet Time_:

```
static void do\_vibration() {if (!quiet\_time\_is\_active()) {vibes\_short\_pulse();}}
```

## Raw HRM BPM

The Pebble [Health API](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md "HealthService") now exposes the raw BPM value from the Heart Rate Monitor sensor. This raw value is not filtered and is useful for applications which need to display the real-time sensor value, similar to the Pebble Workout app.

For example, in order to peek the current real-time HRM sensor, you would do the following:

```
HealthServiceAccessibilityMask hr = health\_service\_metric\_accessible(HealthMetricHeartRateRawBPM, time(NULL), time(NULL));if (hr & HealthServiceAccessibilityMaskAvailable) {HealthValue val = health\_service\_peek\_current\_value(HealthMetricHeartRateRawBPM);if(val \> 0) {// Display raw HRM valuestatic char s\_hrm\_buffer[8];snprintf(s\_hrm\_buffer, sizeof(s\_hrm\_buffer), "%lu BPM", (uint32\_t)val);text\_layer\_set\_text(s\_hrm\_layer, s\_hrm\_buffer);}}
```

Find out more in the [_Heart Rate Monitor API guide_](https://developer.repebble.com/guides/events-and-services/hrm.md).

## PebbleKit 4.0

PebbleKit for [iOS](https://github.com/pebble/pebble-ios-sdk/) and [Android](https://github.com/pebble/pebble-android-sdk/) facilitates communication between Pebble watchapps and 3rd party companion phone apps. Version 4.0 introduces a number of new features and bug fixes, including:

- Support for Pebble 2 _(required for iOS only)_
- Removal of Bluetooth Classic (iOS)
- Sports API - Support 3rd party HRM
- Sports API - Custom data field and label
- Sports API - Helper object to simplify usage, and minimize updates via Bluetooth

For further information about the specific platform changes, view the full [iOS](https://github.com/pebble/pebble-ios-sdk/), or [Android](https://github.com/pebble/pebble-android-sdk/) changelogs.

## BLE HRM Mode

Ever wanted to use your _Pebble 2 HRM_ as a dedicated BLE HRM device with your favourite mobile fitness app? Well now you can! Firmware 4.3 now implements the standard [Bluetooth Heart Rate Service profile](https://www.bluetooth.org/docman/handlers/downloaddoc.ashx?doc_id=239866). In order to enable this profile, users must enable 'Pebble Health', then enable 'Heart Rate Monitoring' within the `Pebble Health` settings within the Pebble mobile app.

Developers who are looking to integrate directly with this profile should be aware of the following:

The Heart Rate Service UUID will be present in the advertising payload of Pebble, but you must open the Bluetooth settings on the Pebble to make it advertise and be discoverable over Bluetooth.

Because it's highly likely that the Pebble is already connected to the phone, it will not be advertising. Therefore, we recommend that your mobile app also enumerates already connected devices, to see if any of them support the Heart Rate Service. This is in addition to scanning for advertisements to find new devices that support HRS. By enumerating connected devices, you improve the user experience: users will not have to go into the Bluetooth settings menu on Pebble if their Pebble is already connected to the phone.

The first time an application subscribes to the Heart Rate Measurement characteristic, a UI prompt will appear on the Pebble, asking the user to allow sharing of their heart rate data. This permission is stored for the duration of the Bluetooth connection.

When HR data sharing is active, the HR sensor will run continuously at ~1Hz sample rate. This means there is a significant battery impact when using this feature for an extended period of time.

When all applications have unsubscribed from the Heart Rate Measurement characteristic, the HR sensor automatically returns to its default state.

Mobile apps should unsubscribe from the Heart Rate Measurement characteristic as soon as the data is no longer required. For example, a workout app should unsubscribe when the workout has finished and/or the application is exited.

If the Heart Rate Service is used continuously for a prolonged period of time (currently 4hrs), a notification is presented on the watch to remind the user that the HR data is still being shared.

The user can stop sharing HRM data from _Settings \> Bluetooth \> Device_. If the user chooses to stop sharing, the Bluetooth connection is briefly disconnected and reconnected to forcefully remove all subscribers. Unfortunately the Bluetooth GATT specification does not provide a better mechanism for a service to unsubscribe subscribers, only subscribers can unsubscribe themselves.

Service Characteristics Notes:

- 'Sensor Contact' field is used.
- 'Body Sensor' characteristic is used. The value is constant though (It will read "Wrist" / 0x02)
- 'RR Interval' is currently NOT used.
- 'Energy Expended' field is currently NOT used.
- 'Heart Rate Control Point' characteristic is currently NOT used.

## What's Next

Check out the [release notes](https://developer.repebble.com/sdk/changelogs/4.3.md) for a full list of changes and fixes that were included in SDK 4.3.

Let us know on [Twitter](https://twitter.com/pebble/) if you built something cool using the new APIs! We'd love to hear about your experiences with the SDK.

Happy Hacking!

Team Pebble

* * *


---


---

# 4.2-beta4 SDK - Emery Edition!

Source: https://developer.repebble.com/blog/2016/10/11/Emery-SDK-Beta/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 11 October 2016
- [Jon Barlow](https://developer.repebble.com/blog/authors/jonb/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2016/10/11/Emery-SDK-Beta.md#comments)

We're incredibly excited to announce the first public beta of the Pebble SDK 4.2. This is the first time that developers can experience the new 'Emery' platform which is specifically created for the upcoming [Pebble Time 2](https://www.pebble.com/buy-pebble-time-2-smartwatch).

![Pebble Time 2](https://developer.repebble.com/assets/images/blog/2016-10-11-intro.jpg)

## All About Those Pixels

The new display on the _Pebble Time 2_ is almost 53% physically larger, and the [Pixels per inch](https://en.wikipedia.org/wiki/Pixel_density) (PPI) has been increased from 182 PPI to 202 PPI. This is a massive 200x228 pixels, compared to 144x168 on the _Pebble Time Steel_, that's an 88% increase in the total amount of pixels!.

Take a look at our [_Hardware guide_](https://developer.repebble.com/guides/tools-and-resources/hardware-information.md) for further information about the specifications of the Pebble Time 2.

Watchfaces and watchapps that have not been updated for the Emery platform will run in _Bezel Mode_. This means they will appear centered on screen at their original resolution (144x168), but due to the change in PPI, they appear slightly smaller.

![Pebble Time 2 Bezel](https://developer.repebble.com/assets/images/blog/2016-10-11-bezel.png)

Left: Pebble Time Steel, Middle: Pebble Time 2 - Bezel Mode, Right: Optimized for Pebble Time 2.  
[Concentricity Watchface](https://github.com/pebble-examples/concentricity)

The increased number of pixels would immediately make you think that you can just add more elements to your watchface design, but due to the increase in PPI, existing elements and fonts may feel slightly smaller than expected when viewed on an actual device.

The image below simulates how the PPI difference makes a bezel mode application feel smaller on the Pebble Time 2.

![Pebble Time 2 PPI](https://developer.repebble.com/assets/images/blog/2016-10-11-dpi-comparison.png)

Left: Pebble Time Steel, Right: Pebble Time 2 - Bezel Mode.

We've now seen that the increased amount of pixels doesn't necessarily equate to bigger text on our devices, due to the change in PPI, that's why we've created the new [ContentSize](https://developer.repebble.com/docs/c/User_Interface/Preferences.md#preferred_content_size) API.

## Introducing the ContentSize API

All existing Pebble smartwatches provide the ability for users to change the size of text for notifications and some system UI components using _Settings \> Notifications \> Text Size_.

The new [ContentSize](https://developer.repebble.com/docs/c/User_Interface/Preferences.md#preferred_content_size) API now exposes this setting to developers, in order for them to adapt their application design and layout based on this user preference.

In the previous section, we saw how the PPI increase on Pebble Time 2 affected the relative size of a watchface. In the image below you can see precisely how text sizes are affected by the PPI change.

![Pebble Time 2 ContentSize](https://developer.repebble.com/assets/images/blog/2016-10-11-contentsize.png)

Yellow: Pebble Time Steel, Green: Pebble Time 2.

To negate the effects of this reduced font size, the Emery platform uses larger fonts by default. Developers can use the [ContentSize](https://developer.repebble.com/docs/c/User_Interface/Preferences.md#preferred_content_size) API to match this behaviour within their own applications.

The following table explains how the text size setting affects the content size on each platform:

| Platform | Text Size: Small | Text Size: Medium | Text Size: Large |
| --- | --- | --- | --- |
| Aplite, Basalt, Chalk, Diorite | ContentSize: Small | ContentSize: Medium | ContentSize: Large |
| Emery | ContentSize: Medium | ContentSize: Large | ContentSize: Extra Large |

Developers should aim to implement designs which adapt to the capabilities of the device, but also the accessibility requirements of the user. The [ContentSize](https://developer.repebble.com/docs/c/User_Interface/Preferences.md#preferred_content_size) API satisfies both of these goals.

For more information, read the [_ContentSize guide_](https://developer.repebble.com/guides/user-interfaces/content-size.md).

## New for Rocky.js

With the release of SDK 4.2, we're extremely proud to announce that [Rocky.js](https://developer.repebble.com/docs/rockyjs/) watchfaces can be published into the Pebble appstore! As usual, don't publish apps with the beta SDK into the appstore, please wait for the final release.

In addition to finalizing the memory contract for Rocky.js apps, we've also added a few new APIs to work with:

### Memory Pressure

The `memorypressure` event has been added to allow developers to handle the situations which occur when the amount of memory available to their application has changed. Initially we've only implemented the `high` memory pressure level, which occurs right before your application is about to be terminated, due to a lack of memory. If you can free sufficient memory within the callback for this event, your application will continue to run. Please refer to the Rocky.js [documentation](https://developer.repebble.com/docs/rockyjs/rocky/#RockyMemoryPressureCallback) and the memory pressure [example application](https://github.com/pebble-examples/rocky-memorypressure).

### UserPreferences

The first watchface setting exposed in the new `UserPreferences` object is `contentSize`. This exposes the new [ContentSize](https://developer.repebble.com/docs/c/User_Interface/Preferences.md#preferred_content_size) API to Rocky.js watchface developers. Find out more in the Rocky.js [UserPreferences documentation](https://developer.repebble.com/docs/rockyjs/rocky/#userPreferences).

## What's Next

Check out the [release notes](https://developer.repebble.com/sdk/changelogs/4.2-beta4.md) for a full list of changes and fixes that were included in SDK 4.2-beta4.

Let us know on [Twitter](https://twitter.com/pebble/) if you built something cool using the new APIs! We'd love to hear about your experiences with the SDK.

Happy Hacking!

Team Pebble

* * *


---


---

# Ready for Pebble 2

Source: https://developer.repebble.com/blog/2016/10/04/ready-for-pebble-2/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 04 October 2016
- [Jon Barlow](https://developer.repebble.com/blog/authors/jonb/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2016/10/04/ready-for-pebble-2.md#comments)

The latest 4.1 releases of the firmware, mobile apps and SDK bring support for the new Pebble 2 smartwatches, which have started appearing on the wrists of developers and reviewers around the globe.

![Pebble 2 in the Wild](https://developer.repebble.com/assets/images/blog/2016-09-27-silk-in-the-wild.jpg)

Pebble 2 smartwatches are on their way to Kickstarter backers, and firmware 4.1 will be ready and waiting for them.

## Heart Rate Monitor API

The HRM APIs allow allow developers to query the user's current and historical heart rates. We've provided a simple to use API which caters for the most common use-cases.

![HRM](https://developer.repebble.com/assets/images/blog/2016-09-27-heart-beat.gif)

Find out more in the [_Heart Rate Monitor API guide_](https://developer.repebble.com/guides/events-and-services/hrm.md).

## AppGlance REST API

The AppGlance REST API enables developers to programmatically set the icon and subtitle that appears alongside their app in the launcher. Developers can push slices to the their app's glance using their own backend servers by sending HTTPS requests to the timeline endpoint.

![HRM](https://developer.repebble.com/assets/images/blog/2016-05-24-kickstarter-3/launcher.gif)

Find out more about [`App Glance`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md "App Glance") in the SDK documentation, or read the [AppGlance REST API guide](https://developer.repebble.com/guides/user-interfaces/appglance-rest/).

## What's Next

Check out the [release notes](https://developer.repebble.com/sdk/changelogs/4.1.md) for a full list of changes and fixes that were included in SDK 4.1.

Let us know on [Twitter](https://twitter.com/pebble/) if you built something cool using the new APIs! We'd love to hear about your experiences with the SDK.

Happy Hacking!

Team Pebble

* * *


---


---

# Announcing Pebble SDK 4.0

Source: https://developer.repebble.com/blog/2016/08/30/announcing-pebble-sdk4/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 30 August 2016
- [Jon Barlow](https://developer.repebble.com/blog/authors/jonb/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2016/08/30/announcing-pebble-sdk4.md#comments)

Today we have the pleasure of announcing the release of Pebble SDK 4.0. We have published an updated version of the Pebble Tool, the SDK itself, and we've deployed 4.0 onto [CloudPebble](https://cloudpebble.repebble.com/). It's time to get busy!

## What's New

Pebble OS 4.0 has been released and users with Pebble Time, Pebble Time Steel and Pebble Time Round will be receiving the update today.

We covered the new features in detail [very recently](https://developer.repebble.com/blog/2016/08/19/prime-time-is-approaching-for-os-4.0.md), but let's have a quick reminder of the new APIs and functionality that's included.

### Rocky.js

Javascript on the freakin' watch! Although still in beta, [Rocky.js](https://developer.repebble.com/docs/rockyjs/) lets you start developing watchfaces in JavaScript using standard Web APIs, which you can then run directly on your watch. It's an embedded JavaScript revolution!

Read the updated [Rocky.js blog post](https://developer.repebble.com/blog/2016/08/15/introducing-rockyjs-watchfaces.md) to get started.

### Timeline Quick View

Timeline Quick View displays upcoming information from your timeline on your watchface. We introduced the [`UnobstructedArea`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md "UnobstructedArea") API to allow developers to detect if the screen is being obstructed by a system modal, such as Timeline Quick View. Developers can use this new API to adapt their watchface layout according to the available screen real estate.

Read the [_UnobstructedArea guide_](https://developer.repebble.com/guides/user-interfaces/unobstructed-area.md) to get started.

### AppGlances

With the new `AppGlance` API, developers can dynamically change the icon and subtitle of their watchapp within the system launcher, at runtime. This allows developers to provide meaningful feedback to users without the need for their application to be launched.

Read the [_AppGlance C guide_](https://developer.repebble.com/guides/user-interfaces/appglance-c.md) and the [_AppGlance PebbleKit JS guide_](https://developer.repebble.com/guides/user-interfaces/appglance-pebblekit-js.md) to get started.

### Diorite Platform

The new Pebble 2 devices use apps built for the Diorite platform, so you'll need SDK 4.0 to develop applications which target those devices.

Take a look at the [_Hardware Information guide_](https://developer.repebble.com/guides/tools-and-resources/hardware-information.md) to find out about the capabilities of the Pebble 2.

### One Click Action application

The One Click Action application pattern promotes a type of watchapp which serves a single purpose. It launches, performs an action, and then terminates. This pattern utilizes the new `AppGlance` and [`AppExitReason`](https://developer.repebble.com/docs/c/Foundation/Exit_Reason.md#AppExitReason "AppExitReason") APIs.

Take a look at the [_One Click Actions guide_](https://developer.repebble.com/guides/design-and-interaction/one-click-actions.md) to get started.

## Dude, Where's my HRM API?

We had planned on shipping the Heart Rate API with 4.0, but it's been pushed back into 4.1 so that we can add even more awesomeness. Pebble 2 devices will begin to appear on wrists after firmware 4.1 ships, so you'll still have time to begin implementing HRM data into your watchapps and watchfaces. We will announce details of the HRM API as soon as it's available.

## What's Next

Please remember that we will promote watchfaces and watchapps that make use of these new 4.0 APIs if you submit them to the appstore **from August 31st onwards**.

Let us know on [Twitter](https://twitter.com/pebble/) if you build something cool using the new APIs! We'd love to hear about your experiences with the SDK.

Happy Hacking!

Team Pebble

* * *


---


---

# A Wild SDK Appears

Source: https://developer.repebble.com/blog/2016/06/15/sdk4-preview/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 15 June 2016
- [Cat Haines](https://developer.repebble.com/blog/authors/cat/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2016/06/15/sdk4-preview.md#comments)

Developers rejoice - we’ve released the first version of our [SDK 4](https://developer.repebble.com/sdk4) developer preview! This SDK enables you to start building applications for the new Diorite platform (Pebble 2), and includes a set of new APIs for interacting with the 4.0 user experience.

In this blog post we’ll dive into the [App Glance](https://developer.repebble.com/docs/c/Foundation/App_Glance.md), [`UnobstructedArea`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md), and [`AppExitReason`](https://developer.repebble.com/docs/c/Foundation/Exit_Reason.md) APIs, and explain how you can use them to create great experiences for your users!

## App Glance API

Let’s start with the App Glance API, which allows applications to present information for the launcher to display. The information an application displays in the launcher is called an app glance - and the information that is displayed at any particular point in time is referred to as an [`AppGlanceSlice`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md#AppGlanceSlice).

![Virtual Pet App](https://developer.repebble.com/assets/images/blog/2016-06-15-sdk4-preview/virtual-pet.png)

`AppGlanceSlice`s have expiration times, which means you can add multiple slices at once. Slices will be displayed in the order they are added and removed at their specified expiration times.

```
static void prv\_update\_app\_glance(AppGlanceReloadSession \*session, size\_t limit, void \*context) {// This shouldn't happen, but developers should always ensure they have// sufficient slices, or adding slices may fail.if (limit \< 1) return;// !! When layout.icon\_resource\_id is not set, the app's default icon is usedconst AppGlanceSlice entry = (AppGlanceSlice) {.layout = {.template\_string = "Hello from the app glance"},.expiration\_time = APP\_GLANCE\_SLICE\_NO\_EXPIRATION};// Add the slice, and store the result so we can check it laterAppGlanceResult result = app\_gpance\_add\_slice(session, entry);}
```

To dig into this feature, we recommend you start with our new [AppGlance C API guide](https://developer.repebble.com/guides/user-interfaces/appglance-c.md), and also give the [API docs](https://developer.repebble.com/docs/c/Foundation/App_Glance.md) a quick read.

> We are planning to extend the AppGlance API to include a PebbleKit JS API, as well as a HTTP web API, intended to allow developers to push `AppGlanceSlice`s from external web services to their users' smartwatches.

## UnobstructedArea API

The [`UnobstructedArea`](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md) API allows developers to create watchfaces capable of sensing, and responding to Timeline Quick View events. Timeline Quick View is a new feature in SDK 4.0, which displays upcoming and ongoing events on top of the user’s watchface. The functionality added through the `UnobstructedArea` API allows developers to get the unobstructed bounds of a layer, or subscribe to events related to the watchface’s unobstructed area changing.

```
static int s\_offset\_top\_percent = 33;static int s\_offset\_bottom\_percent = 20;static void prv\_unobstructed\_change(AnimationProgress progress, void \*context) {// Get the total available screen real-estateGRect bounds = layer\_get\_unobstructed\_bounds(window\_layer);// Shift the Y coordinate of the top text layerGRect top\_frame = layer\_get\_frame(text\_layer\_get\_layer(s\_top\_text\_layer));top\_frame.origin.y = bounds.size.h \* s\_offset\_top\_percent / 100;layer\_set\_frame(top\_frame, text\_layer\_get\_layer(s\_top\_text\_layer));// Shift the Y coordinate of our bottom text layerGRect bottom\_frame = layer\_get\_frame(text\_layer\_get\_layer(s\_bottom\_text\_layer));bottom\_frame.origin.y = bounds.size.h \* s\_offset\_bottom\_percent / 100;layer\_set\_frame(bottom\_frame, text\_layer\_get\_layer(s\_bottom\_text\_layer));}static void prv\_main\_window\_load(Window \*window) {unobstructed\_area\_service\_subscribe((UnobstructedAreaHandlers) {.change = prv\_unobstructed\_change}, NULL);}
```

> We encourage developers to begin exploring what their existing watchfaces will look like when the system is displaying the Timeline Quick View dialog, and adjust their designs to provide the best experience possible for users.

Take a look at our [UnobstructedArea API Guide](https://developer.repebble.com/guides/user-interfaces/unobstructed-area.md) and the [API documentation](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md) to get started!

## AppExitReason API

One of the APIs we haven’t talked about as much is the [`AppExitReason`](https://developer.repebble.com/docs/c/Foundation/Exit_Reason.md) API, which enables developers to specify why their app exited, and determines whether the system returns the user to the launcher, or the active watchface. Take a look at our [AppExitReason API Guide](https://developer.repebble.com/guides/user-interfaces/app-exit-reason.md), and read [the API docs](https://developer.repebble.com/docs/c/Foundation/Exit_Reason.md) to learn more.

This feature enables developers to create "One Click Action" watchapps, that perform an action, then immediately return the user to the watchface to create a simple, fluid experience.

![Uber App](https://developer.repebble.com/assets/images/blog/2016-06-15-sdk4-preview/uber.gif)

To help get you started thinking about and designing One Click Action apps, we’ve created a [One Click Action App Guide](https://developer.repebble.com/guides/design-and-interaction/one-click-actions.md) around the relatively minimal example of locking and unlocking your front door (with a [Lockitron lock](https://lockitron.com)).

## 4.0 Emulator

The SDK 4 preview also includes an update to the emulator, which not only adds support for Pebble 2, but includes the updated 4.0 user interface, and a few other goodies that we’re sure developers will love.

The new emulator includes a launcher capable of displaying watchapps’ glances, and can be accessed by pressing the `Select` button from the watchface.

CloudPebble and the Pebble Tool also include new functionality to enable developers to toggle Timeline Quick View, allowing you to make sure your watchface looks good in every context!

Finally, we’ve added the ability to install multiple watchfaces and watchapps into the emulator. Watchfaces and watchapps installed into the emulator will remain installed (even if the emulator is closed) until `pebble wipe` is called from the command line.

Due to limitations with CloudPebble, this feature is currently only available in the Pebble Tool.

## What’s Next

The SDK 4 developer preview is exactly that, a preview. You’ve probably noticed a few really important and exciting features we didn’t mention - the Heart Rate API has been designed, but is not yet fully implemented, and we have not yet added the ability to build applications for the Emery Platform (Pebble Time 2).

The official SDK 4 release is currently planned for the end of August - and it will include not only the Heart Rate API, and support for building Emery applications, but the first version of Pebble’s fantastic new embedded JavaScript SDK, [Rocky.js](http://pebble.github.io/rockyjs/).

## Show Us What You Make

While we’ve been conceptualizing and designing the new functionality in SDK 4 for quite a long time, the API itself is relatively new, even for those of us lucky enough to ‘be on the inside’ - so we’ve only really just begun to see what’s possible, and we’re more than excited to see what you’ll build with this new functionality.

Send us a link to something you’ve built on Twitter ( [@pebbledev](https://twitter.com/pebbledev)) and we’ll look at including it in an upcoming newsletter (and send some swag your way).

Happy Hacking!

Team Pebble

* * *


---


---

# Introducing Pebble Packages

Source: https://developer.repebble.com/blog/2016/06/07/pebble-packages/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 07 June 2016
- [Katharine Berry](https://developer.repebble.com/blog/authors/katharine/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2016/06/07/pebble-packages.md#comments)

I am thrilled to announce that, as part of SDK 3.13 and Pebble Tool 4.3, we have launched our own packaging system: Pebble Packages!

There are already a healthy selection of Pebble libraries to be had, such as Yuriy's excellent [EffectLayer](https://github.com/ygalanter/pebble-effect-layer), Reboot's Ramblings' [palette manipulator](https://github.com/rebootsramblings/GBitmap-Colour-Palette-Manipulator), or even our own [weather library](https://github.com/pebble-hacks/owm-weather). However, using them today is inelegant: you generally have to copy/paste all of the library code into your own project and follow some other setup instructions: assigning appmessage keys, editing resources into your appinfo.json, or similar.

Starting today, using a Pebble Package can be as simple as running `pebble package install pebble-owm-weather`. A Pebble Package can contain both C code for the watch and JavaScript code for the phone. Furthermore, it can also contain any resources, and define its own appmessage keys. All numeric identifiers will be resolved at app build time to ensure there are never any conflicts. This helps to enable zero-setup packages of all kinds.

To make the usage of appmessages in Pebble Packages possible, we have also substantially improved the functionality of the old `appKeys` section of appinfo.json. We will now automatically insert the keys into your C code with the prefix `MESSAGE_KEY_`. You can also access their numeric values from JavaScript by requiring the `message_keys` module: `var keys = require('message_keys')`.

Packages would be nothing without a package manager, so we have built our packaging system on top of the excellent [npm](https://npmjs.com) package manager. This gives us support for dependency management, versioning, package hosting, and more. Furthermore, some traditional JavaScript modules on npm will work out of the box, as long as they don't depend on running in node or on a browser. As part of this move we have **deprecated appinfo.json** : we now use `package.json` instead. The latest version of the Pebble Tool can convert your project when you run `pebble convert-project`. Old-style projects continue to be supported, but cannot use the package manager.

For your convenience, we have provided some wrappers around npm functionality:

- `pebble package install` to safely install a package.
- `pebble package uninstall` to uninstall a package.
- `pebble package login` to log in to or create your npm account.
- `pebble package publish` to publish your package to npm.

We also have UI in CloudPebble to enter your dependencies.

You can browse the available packages on npm under the [pebble-package](https://www.npmjs.com/browse/keyword/pebble-package) keyword, and read our guides on [using](https://developer.repebble.com/guides/pebble-packages/using-packages.md) and [creating](https://developer.repebble.com/guides/pebble-packages/creating-packages.md) Pebble Packages.

I'm looking forward to seeing what you make!

* * *


---


---

# Pebble.js Support for Chalk!

Source: https://developer.repebble.com/blog/2016/05/16/Pebble-JS-Round/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 16 May 2016
- [Meiguro](https://developer.repebble.com/blog/authors/meiguro/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2016/05/16/Pebble-JS-Round.md#comments)

After many morning coding sessions on the weekends, [Pebble.js](https://developer.repebble.com/docs/pebblejs/) has been updated to support the Chalk platform (Pebble Time Round). This update is available in [CloudPebble](https://cloudpebble.repebble.com/), and ready for you to work with right in your browser with no setup!

Supporting Chalk required a ton of bug crushing to become compatible with the new 3.0 style status bar, changes to accommodate reduced memory on the 3.x Aplite platform, adding new features such as text flow and paging, and making it easier to target multiple platforms by adding a feature detection API.

![Pebble.js Screenshots](https://developer.repebble.com/assets/images/blog/2016-05-13-pebble-js-round/pebblejs.png)

Pebble.js running on all available platforms.

Whether or not you’re targeting the Chalk platform, there are many new features for you to explore in this update - and simply recompiling your project with the latest version of Pebble.js will update the look and feel through refined spacing between text fields.

The background color of window's status bar can now be changed, allowing it to blend in with the app's background in a similar way to Pebble's Music app.

```
var defaultBackgroundColor = 'white';var defaultColor = 'black';var card = new UI.Card({backgroundColor: defaultBackgroundColor,status: {color: defaultColor,backgroundColor: defaultBackgroundColor}});card.show();
```

Two new elements were added, [Line](https://developer.repebble.com/docs/pebblejs/) and [Radial](https://developer.repebble.com/docs/pebblejs/), and all elements now include [borderWidth](https://developer.repebble.com/docs/pebblejs/), [borderColor](https://developer.repebble.com/docs/pebblejs/) and [backgroundColor](https://developer.repebble.com/docs/pebblejs/) properties (except `Line`, which uses [strokeWidth](https://developer.repebble.com/docs/pebblejs/) and [strokeColor](https://developer.repebble.com/docs/pebblejs/) instead).

There are many bugfixes as well. Scrolling is no longer jittery for cards and menus, the status bar will no longer disappear upon changing windows that both requested to have a status bar, and large bodies of text are truncated in cards instead of just not showing up.

There is one new known issue - which causes some applications with heavy memory usage to crash. If you're experiencing this issue, we would appreciate you adding more details to [#161](https://github.com/pebble/pebblejs/issues/161).

This update also comes with two new guides to help familiarize yourself with the exciting new world of round and colorful apps. [Using Color](https://developer.repebble.com/docs/pebblejs/) will help you understand all the different ways you can specify which color you want your text (and other elements) to be, and how you would go about styling your app with color. [Using Feature](https://developer.repebble.com/docs/pebblejs/) will help you understand the new Feature API, how it can be used to specify different behaviours and UIs depending on what platform you're running on, and what features it includes.

## CloudPebble

Enabling Chalk support in CloudPebble is simple. Open your project's "Settings" screen, check the "Build Chalk" box, then recompile your project.

![CloudPebble Settings Screen](https://developer.repebble.com/assets/images/blog/2016-05-13-pebble-js-round/settings.png)

Cloud Pebble Settings Screen.

To run your project on CloudPebble's Chalk emulator, compile your project, then open the "Compilation" sceen, and select "Emulator" then "Chalk."

## Pebble Tool + Local SDK

If you're using the Pebble Tool and local SDK, you'll need to merge the `master` branch of the Pebble.js repositoroy into your project, then edit the `appinfo.json` file to include `chalk` in the `targetPlatforms` array.

```
{
  "uuid": "8e02b5f5-c0fb-450c-a568-47fcaadf97eb",
  "shortName": "Test",
  "longName": "Test Application",
  "companyName": "#makeawesomehappen",
  "versionLabel": "0.1",
  "sdkVersion": "3",
  "enableMultiJS": true,
  "targetPlatforms": ["aplite", "basalt", "chalk"],
  "watchapp": {
    "watchface": false
  },
  "appKeys": { },
  "resources": { }
}
```

To run your project with command line emulator, compile your project, then install it to the Chalk emulator:

```
> pebble clean
> pebble build && pebble install --emulator=chalk --logs
```

Remember, we’re also working on supporting native JavaScript applications on Pebble smartwatches, and are calling it [Rocky.js](https://pebble.github.io/rockyjs/). Rest assured, I will continue to maintain Pebble.js, and you can continue to develop and ship apps with it! Keep an eye out on future developments by following the [GitHub repository](https://github.com/pebble/pebblejs) and checking out the latest commits.

Let us know abour Pebble.js project or anything else you feel like mentioning, by shouting on Twitter to [@PebbleDev](https://twitter.com/pebbledev), [@Pebble](https://twitter.com/pebble) or even myself [@Meiguro](https://twitter.com/meiguro).

Here’s to more exciting weekend coding sessions in the future for both of us!

* * *


---


---

# Guest Blog Post - Pebble Powered Instruments at GrizzHacks

Source: https://developer.repebble.com/blog/2016/04/27/jeremy-karbowski-grizzhacks/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 27 April 2016
- [Team Pebble](https://developer.repebble.com/blog/authors/pebble/)
- [At the Pub](https://developer.repebble.com/blog/tags/at-the-pub/)
- [Comments](https://developer.repebble.com/blog/2016/04/27/jeremy-karbowski-grizzhacks.md#comments)

_This is a guest blog post from [Jeremy Karbowski](https://github.com/jkarbows), who created a theremin-like gesture based instrument for the Pebble smartwatch at [GrizzHacks 2016](http://grizzhacks.com)._

Hackathons are wonderful. The three I've attended thus far have been amazing opportunities to learn new technologies and work with other hackers to bring an idea to life. Hackathons embody some of the pure magical joy of computing that make your eyes light up with new ideas, and they provide an opportunity for participants to work with hardware and resources that they may not have had access to otherwise.

[![Prototyping](https://developer.repebble.com/assets/images/blog/2016-04-26-pebble-theremin/working.png)](https://developer.repebble.com/assets/images/blog/2016-04-26-pebble-theremin/working_full.png)

Working on the prototype during GrizzHacks

When I showed up to GrizzHacks I had no idea what I wanted to make, but I knew I wanted to explore some of the new hardware that was provided by the organizers, and the Pebble smartwatch and [Myo armband](https://www.myo.com/) immediately stuck out as bursting with potential. I remembered a project from a past hackathon that used the Myo wristband to control a string of colored lights based on the user’s movement, and was impressed by the expressive potential that gesture-based input suggested. I wanted to explore that.

Our minds simultaneously inhabit physical and virtual spaces, switching between the two constantly throughout the day. Using movement and gesture-based technology for control draws these spaces closer together, providing a stronger connection between the two worlds and enabling expressive and emotional interactions with virtual spaces through technology.

One of the best ways to translate and express emotion is through music, and I realized that with the gesture recognition of the Myo and the accelerometer packed inside of the Pebble I could create an instrument that allowed for musical expression through the motion of the device in a way similar to the [theremin](https://en.wikipedia.org/wiki/Theremin).

Now that I had my idea, I just needed to build it. I created a system to stream hardware sensor data to a Node.js server and a web front-end that listeners can connect to from anywhere in the world. Here, streaming sensor data is converted to synthesizer modulations done in-browser by a web audio synth. Movements on different axes were meant to control different parameters of the synthesizer, such as frequency and amplitude. Pebble made this task a dream - the hardware worked beautifully, and I was able to transfer accelerometer data over a websocket connection with ease.

```
// Simplified Pebble JS codevar UI = require('ui');var Accel = require('ui/accel');var ws = new WebSocket('ws://boiling-fjord-40795.herokuapp.com/');Accel.on('data', function(e) {ws.send(JSON.stringify(e.accel));});ws.onclose = function() {Accel.on('data', function(e) { /\* do nothing \*/ });};
```

After ~20 hours of fiddling with server configurations and synth modules I had a working prototype. A few tweaks to the sensitivity/responsiveness (that feel much better in newer builds) and it was ready to present. Things weren’t perfect, but such is the nature of a hackathon. Larger and excited motions would cause synthesizer values to fluctuate wildly, creating an audio stream that sounded something like a dial-up connection. As a result, I believe I may have the honor of saying that I'm the first person to perform dial-up on stage. The positive response was amazing, the crowd loved it. So much so that I hurried off-stage in a rush of excitement and thanks, forgetting to speak to the very real future of the project.

[![Live Demo](https://developer.repebble.com/assets/images/blog/2016-04-26-pebble-theremin/demoing.png)](https://developer.repebble.com/assets/images/blog/2016-04-26-pebble-theremin/demoing_full.png)

Demoing the instrument to a live audience

Work has begun on expanding the project. The web app design makes it trivial to connect multiple users all playing separate instruments, enabling multi-user performances with each participant playing remotely from anywhere in the world. The viewer end of the interface is modeled as a visualization of a garden, with viewers represented as flowers in the garden and performers as bouncing balls of light. Viewers can chat through a common interface, help shape the current performance through their interaction, as well as record, play back, and share performances.

[![Test Interface](https://developer.repebble.com/assets/images/blog/2016-04-26-pebble-theremin/testing.png)](https://developer.repebble.com/assets/images/blog/2016-04-26-pebble-theremin/testing_full.png)

Garden's demo interface

Development has begun on a new instrument interface powered by an Android application. The app works similarly to the interface created for the Pebble - streaming sensor data from the phone to the web app, with additional concerns and design changes due to the weight of the phone and the addition of a touch screen. The differences in the two will make for two distinctly different instruments with similarly intuitive styles of control, enabling users to join together for collaborative, physically-based musical performances.

Huge thanks to the people at Pebble for their great piece of wearable tech and for being all-around awesome. This couldn’t have happened without their awesome documentation and support. I'm incredibly excited for the future of this project. It’s been a blast to work on so far, and I hope you'll join me later this summer when the new version of the site goes live for testing! If you’re interested, you can find more information about the project (including it’s source) on [hackaday.io](https://hackaday.io/project/10876-garden) and follow me on Twitter [@JeremyKarbowski](https://twitter.com/JeremyKarbowski) where I occasionally post about the projects I’m working on.

* * *


---


---

# Take the Pebble Health API in your Stride

Source: https://developer.repebble.com/blog/2016/03/07/Take-the-Pebble-Health-API-in-your-Stride/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 07 March 2016
- [Jon Barlow](https://developer.repebble.com/blog/authors/jonb/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2016/03/07/Take-the-Pebble-Health-API-in-your-Stride.md#comments)

I've been desperate to write a blog post about the Pebble [HealthService API](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md) since it's initial release last month, and now I can finally share its awesomeness with you. I'm also going to show you how you can use this exciting new API to build an ultra-cool clone of the [Stride watchface](https://apps.repebble.com/en_US/application/56b15c5c9c4b20ed5300006c) by Pebble.

## Background

Back in December 2015, Pebble Health was launched and had a massive uptake from the existing Pebble userbase. For some reason, I foolishly thought health was purely aimed at fitness fanatics and I completely underestimated its potential uses and benefits to non-athletes like me. To give you a bit of my background, I'm an overweight father of two, I don't get much sleep and probably spend an unhealthy amount time in front of a computer screen. I enabled Pebble Health, and as time progressed, I began to see how little exercise and how little sleep I actually get.

Once you have started visualising health information, you can begin to see patterns and get an understanding of what 'good' days and 'bad' days look like. You can then make incremental changes and see how that affects your mood and quality of life, though to be completely honest, I haven't changed my bad habits just yet. I haven't suddenly started running every day, nor have I magically started getting \>5 hours sleep each night, but I now have a wealth of data available to help shape my future lifestyle decisions.

## What health data is available?

The HealthService API exposes various [`HealthMetric`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) values which relate to the user being physically active, or sleeping.

- `HealthMetricStepCount` - The number of steps counted.
- `HealthMetricActiveSeconds` - The number of seconds spent active (i.e. not resting).
- `HealthMetricWalkedDistanceMeters` - The distance walked, in meters.
- `HealthMetricSleepSeconds` - The number of seconds spent sleeping.
- `HealthMetricSleepRestfulSeconds` - The number of sleep seconds in the 'restful' or deep sleep state.
- `HealthMetricActiveKCalories` - The number of kcal (Calories) burned while active.
- `HealthMetricRestingKCalories` - The number of kcal (Calories) burned while resting due to resting metabolism.

## Querying the health data

There are a few important things you need to do before you actually attempt to access the data from the HealthService.

1. Indicate that your watchapp will be accessing Health data by adding `health` to the `capabilities` section of the `appinfo.json`, or checking the ‘Uses Health’ option in your project settings in CloudPebble. This is used by the Pebble Time mobile app to inform users who are installing your watchapp that you're going to be accessing their health data. If you don’t do this and attempt to access a health api, your app will be terminated.
2. Check if the user has enabled Pebble Health in the Pebble Health app settings and that there is any health data available. This is done by checking the [`HealthServiceAccessibilityMask`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask) using [`health_service_metric_accessible()`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_metric_accessible).

Here is a basic example of the steps you should take before attempting to access health data:

```
// Between midnight (the start time) and now (the end time)time\_t start = time\_start\_of\_today();time\_t end = time(NULL);// Check step count data is actually availablebool any\_data\_available = HealthServiceAccessibilityMaskAvailable & health\_service\_metric\_accessible(HealthMetricStepCount, start, end);
```

## Building a Stride clone

![stride](https://developer.repebble.com/assets/images/blog/2016-03-07-image03.png)

Stride by Pebble

The Stride watchface displays the current time and your current step count for today. Around the edge of the screen it displays a bar which is your progress towards your average daily step count. The yellow line shows your daily average step count for the current time of day. So as the day progresses, the yellow line moves towards the end of your total step goal. If you manage to get ahead of the yellow line, you’re on track to beat your daily step count and to highlight this, all of the blue elements turn green.

We're going to break down this project into several steps, so you can easily see what's going on. I'm going to cheat slightly to keep the examples short. Specifically we'll use emojis instead of the shoe icon, we won't be displaying the am/pm indicator and we’ll only be drawing circular progress bars on all platforms.

## Step 1 - Building the basic watchface

![strider-step1](https://developer.repebble.com/assets/images/blog/2016-03-07-image00.png)

We'll start by creating a fairly typical structure of a watchface. We initialise a new `Window`, add a `TextLayer` to display the time, then set up a tick handler to update the time every minute.

[View the source code](https://github.com/pebble-examples/strider-watchface/tree/step1/src/Strider.c)

## Step 2 - Add the step count & icon

![strider-step2](https://developer.repebble.com/assets/images/blog/2016-03-07-image07.png)

Now we need to add a new `TextLayer` to display our step count and emoji. We're going to need to query the HealthService API to retrieve:

- The current step count for today.
- The target step goal amount.
- The average step count for the current time of day.

The step goal only needs to be updated once per day and we're going to use the [`HealthEventMovementUpdate`](https://developer.repebble.com/guides/pebble-apps/sensors/health/#subscribing-to-healthservice-events) event to trigger an update for the other data. This event will probably trigger multiple times per minute, so if you’re looking to conserve energy, you could manually update the data. Stride also changes the color of the text and icon if the user has exceeded their average step count, so we'll do that too.

[View the source code](https://github.com/pebble-examples/strider-watchface/tree/step2/src/Strider.c)

## Step 3 - Add the progress indicators and progress bar

![strider-step3](https://developer.repebble.com/assets/images/blog/2016-03-07-image04.png)

We’re going to create 2 new layers, one for the grey progress indicator dots and the other for the progress bar. To simplify the example, we’re just dealing with a circular indicator. If you want to see how Stride actually draws rectangularly, checkout the [health-watchface on Github](https://github.com/pebble-examples/health-watchface).

The dots layer update procedure calculates the coordinates for each point using [`gpoint_from_polar()`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#gpoint_from_polar) and then draws a circle at that point, for each dot. The progress layer update procedure uses [`graphics_fill_radial()`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_fill_radial) which can fill a circle from a start and end angle, we’re using a narrow inset thickness so that the circle is just drawn as a ring.

We also need to redraw the progress layer when the step count changes, but all we need to do is mark the layer dirty.

[View the source code](https://github.com/pebble-examples/strider-watchface/tree/step3/src/Strider.c)

## Step 4 - Add the average step indicator

![strider-step4](https://developer.repebble.com/assets/images/blog/2016-03-07-image01.png)

The final thing we’re going to add is an indicator to show your average daily steps for this time of day. We’ve already calculated the average, and we’re going to use [`graphics_fill_radial()`](https://developer.repebble.com/docs/c/Graphics/Drawing_Primitives.md#graphics_fill_radial) again but this time it’s just to draw a yellow line. We’ll need to add another new layer and update procedure to handle the drawing of the line.

We also need to redraw the new layer when the step average value changes, but again, all we need to do is mark the layer dirty.

[View the complete source code](https://github.com/pebble-examples/strider-watchface)

## The finished product

![strider-step2b](https://developer.repebble.com/assets/images/blog/2016-03-07-image05.jpg)

Strider watchface

## Final thoughts

I’ve really only scratched the surface of the HealthService API, but hopefully you’re now sufficiently excited to build something awesome! We’d really love to see how you use it, and If you create a health enabled watchapp or watchface, don’t forget to let us know on [Twitter](http://twitter.com/pebbledev) or on Discord!

* * *


---


---

# Hands-on with the RePhone smartstrap kit for Pebble Time

Source: https://developer.repebble.com/blog/2016/02/09/Hands-on-with-the-RePhone-smartstrap-kit-for-Pebble-Time/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 09 February 2016
- [Jon Barlow](https://developer.repebble.com/blog/authors/jonb/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2016/02/09/Hands-on-with-the-RePhone-smartstrap-kit-for-Pebble-Time.md#comments)

For those that don’t already know, the RePhone smartstrap kit was part of a highly successful [Kickstarter campaign](https://www.kickstarter.com/projects/seeed/rephone-kit-worlds-first-open-source-and-modular-p) by [Seeed Studio](http://www.seeed.cc/) to create the world’s first open source and modular smartphone. Part of their campaign was to create a smartstrap kit for Pebble Time that integrates with RePhone modules such as GPS, NFC, and external batteries. This is the first commercial smartstrap project I’ve managed to lay my hands on, and it’s awesome!

The box contains everything you need to get started:

- Xadow GPS v2 module 
- Xadow NFC v2 module 
- Xadow Battery 100mAh module 
- A Pebble Time adaptor 
- A 22mm watch strap with mounting holes 
- Ribbon cables, Mounting rivets and silicone casings 
- Instruction booklet 

![rephone-smartstrap-kit-diagram](https://developer.repebble.com/assets/images/blog/rephone-smartstrap-kit-diagram.png)

RePhone Strap Kit diagram courtesy of Seeed Studio

Assembling the components was a reasonably straightforward process, although my chunky fingers and poor eyesight didn’t always make it quite as easy as it should have been. First you need to fix the adaptor to the back of your Pebble, then attach the watchstrap, making sure to feed the ribbon cables that extend from the adaptor through on top of the watch strap. Each module needs to be interconnected as per the instructions above.

Seeed Studio provide an open source [Pebble watchapp](https://github.com/Seeed-Studio/Xadow_Strap/raw/master/build/pebbleapp_jack.pbw) which displays GPS coordinates, velocity, altitude, satellites and NFC (when in range). [This project](https://github.com/Seeed-Studio/Xadow_Strap/) can be compiled with the local [Pebble SDK](https://developer.repebble.com/sdk.md) or [CloudPebble](https://cloudpebble.repebble.com/).

After getting everything hooked up and the watchapp installed, I was disappointed when the GPS didn’t initially appear to be working. I headed outside with my watch and stood in the street for a while, and pretty soon the number of visible satellites started to increase and then the GPS position was established.

![rephone-smartstrap-kit](https://developer.repebble.com/assets/images/blog/rephone-smartstrap-kit.jpg)

It honestly felt like wearing some kind of futuristic time travel device with all of the wires and circuits exposed. I wouldn’t recommend walking into an airport like this, but I actually quite enjoyed the aesthetics.

The next thing to test was the NFC module, and thankfully this was really simple. I held my NFC enabled phone against the NFC antenna and sure enough, the tag ID appeared. I also used it to successfully scan another NFC chip, but this one was embedded directly inside someone's hand. Apparently there’s some seriously dedicated next-level biohackers at Pebble!

The battery module supplied with the kit is used to power the GPS and NFC modules, but you can also use it to charge the Pebble itself. I didn’t have time to perform any testing other than confirm that the Pebble was infact charging from the strap’s battery. The battery module is 100mAh, compared to the 150mAh battery in the Pebble Time, pretty impressive for something so small!

There are other modules available for the RePhone kit, like GSM+BLE, audio, touch screen and LEDs, but it doesn’t look like the smartstrap kit is able to take advantage of those. However, I did stumble across a page on the [Seeed Studio wiki](http://www.seeedstudio.com/wiki/Xadow_Pebble_Time_Adapter), which explains how to build your own firmware for the smartstrap adaptor itself. So if you’re interested in taking things further, it’s great to know there are more options are available for the hardcore hardware hacker.

The Pebble developer community have been eagerly hacking away with their kits, [ishotjr](https://twitter.com/ishjr) has published some unboxing photos on his [blog](http://ishotjr.com/seeed-rephone-smartstrap-for-pebble-time-unboxing/) and created a [useful wiki](https://github.com/ishotjr/rephone-smartstrap/wiki). If you want to get involved, you can find them in #smartstraps over on the Pebble Developer Discord.

We've only just scratched the surface of what's possible with this smartstrap kit and we can't wait to see what the community produce. If you build a custom app using the RePhone Smartstrap Kit, we'd love to [hear about it](https://twitter.com/pebbledev).

* * *


---


---

# Bringing the Family Back Together - 3.x on Aplite is Almost Here!

Source: https://developer.repebble.com/blog/2015/12/02/Bringing-the-Family-Back-Together/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 02 December 2015
- [Chris Lewis](https://developer.repebble.com/blog/authors/chrislewis/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2015/12/02/Bringing-the-Family-Back-Together.md#comments)

![](https://developer.repebble.com/assets/images/blog/3.x-on-tintin.png)

The time has almost come for Pebble Classic and Pebble Steel to get firmware 3.x!

This is great news for users who get access to all the improvements and fixes since 2.x, as well as new features such as timeline, Quiet Time, no more eight app limit, Standby Mode, and last but not least one new color (gray)!

But let us not forget about Basalt and Chalk app developers, who also have a lot to get excited about - a huge new user base of Aplite watch wearers!

This blog post aims to help developers using SDK 2.x features and APIs to migrate their apps to a single 3.x codebase. As well as bringing compatibility to all older watches when they upgrade to firmware 3.x, these changes will also serve to remove a lot of complex and ugly conditional code that has needed to exist in the meantime. Let's fix some apps!

## Get the Beta SDK

To try out the beta SDK, read the instructions on the [SDK Beta](https://developer.repebble.com/sdk/beta) page.

## Mandatory Changes

To be compatible with users who update their Pebble Classic or Pebble Steel to firmware 3.x the following important changes **MUST** be made:

- If you are adding support for Aplite, add `aplite` to your `targetPlatforms` array in `appinfo.json`, or tick the 'Build Aplite' box in 'Settings' on CloudPebble.

- Recompile your app with at least Pebble SDK 3.8 (coming soon!). The 3.x on Aplite files will reside in `/aplite/` instead of the `.pbw` root folder. Frankenpbws are **not** encouraged - a 2.x compatible release can be uploaded separately (see [_Appstore Changes_](#appstore-changes)).

- Update any old practices such as direct struct member access. An example is shown below:

- If your app uses either the [`Dictation`](https://developer.repebble.com/docs/c/Foundation/Dictation.md "Dictation") or `Smartstrap` APIs, you must check that any code dependent on these hardware features fails gracefully when they are not available. This should be done by checking for `NULL` or appropriate `enum` values returned from affected API calls. An example is shown below:

## Appstore Changes

To handle the transition as users update their Aplite to firmware 3.x (or choose not to), the appstore will include the following changes:

- You can now have multiple published releases. When you publish a new release, it doesn’t unpublish the previous one. You can still manually unpublish releases whenever they want.

- The appstore will provide the most recently compatible release of an app to users. This means that if you publish a new release that has 3.x Aplite support, the newest published release that supports 2.x Aplite will be provided to users on 2.x Aplite.

- There will be a fourth Asset Collection type that you can create: Legacy Aplite. Apps that have different UI designs between 2.x and 3.x on Aplite should use the Legacy Aplite asset collection for their 2.x assets.

## Suggested Changes

To fully migrate to SDK 3.x, we also suggest you make these non-essential changes:

- Remove any code conditionally compiled with `PBL_SDK_2` defines. It will no longer be compiled at all.

- Ensure that any use of [`app_message_inbox_size_maximum()`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_inbox_size_maximum "app\_message\_inbox\_size\_maximum") and [`app_message_outbox_size_maximum()`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_size_maximum "app\_message\_outbox\_size\_maximum") does not cause your app to run out of memory. These calls now create [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage") buffers of 8k size by default. Aplite apps limited to 24k of RAM will quickly run out if they use much more memory.

- Colors not available on the black and white Aplite display will be silently displayed as the closet match (black, gray, or white). We recommend checking every instance of a `GColor`to ensure each is the correct one.

- In addition to the point above, investigate how the contrast and readability of your app can be improved by making use of gray (either `GColorLightGray` or `GColorDarkGray`). Examples of this can be seen in the system UI in the banner at the top of this blog post.

- Apps using image resources should take advantage of the new `bitmap` resource type, which optimizes image files for you. Read the [_Unifying Bitmap Resources_](https://developer.repebble.com/blog/2015/12/02/Bitmap-Resources.md) blog post to learn more.

## Questions?

That's it! It will be quite straightforward to update most of your apps, but if you do have any problems or queries, feel free to [contact us](https://developer.repebble.com/contact.md) or find us on Discord.

* * *


---


---

# Introducing Pebble Tool 4.0

Source: https://developer.repebble.com/blog/2015/12/01/A-New-Pebble-Tool/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 01 December 2015
- [Katharine Berry](https://developer.repebble.com/blog/authors/katharine/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2015/12/01/A-New-Pebble-Tool.md#comments)

I am pleased to today announce that version 4.0-rc4 of the `pebble` tool is now available. The key new feature is a new paradigm for dealing with firmware and SDK versions. This makes it much easier to deal with differing SDK versions, or to test code on multiple (emulated) firmware versions.

_A note: while the tool is now at version 4.0, the SDK, firmware and mobile apps will not be following. Pebble tool versioning is now completely independent of the rest of the Pebble ecosystem._

## Managing SDKs

The pebble tool now manages SDKs for you, without you needing to download and install the entire SDK manually each time. The first time you need an SDK, the latest one will be automatically installed for you. After that, you can use the SDK operations that live under the `pebble sdk` subcommand.

To see a list of available SDKs, use `pebble sdk list`:

```
katharine@kbrmbp ~> pebble sdk list
Installed SDKs:
3.7 (active)

Available SDKs:
3.6.2
3.4
3.3
3.2.1
3.1
3.0
2.9
```

You can install any SDK using `pebble sdk install`, like so:

```
katharine@kbrmbp ~> pebble sdk install 3.6.2
Installing SDK...
Do you accept the Pebble Terms of Use and the Pebble Developer License? (y/n) y
Downloading...
100%[======================================================] 1.40 MB/s 0:00:01
Extracting...
Preparing virtualenv... (this may take a while)
Installing dependencies...
Done.
Installed.
```

You can switch between active SDKs using `pebble sdk activate <version>`, like `pebble sdk activate 3.7`. Once you activate an SDK, it will be used for all `build` and `install` commands.

## Switching on the fly

A number of commands now take an optional `--sdk` flag, which will override the current active SDK. This enables you to easily run one command with a different SDK version — for instance, compiling with 3.6.2 and then running on 3.7:

```
katharine@kbrmbp ~> pebble build --sdk 3.6.2

---

# Nuance Brings Pebble The Freedom Of Speech

Source: https://developer.repebble.com/blog/2015/11/10/Nuance-Brings-Pebble-The-Freedom-Of-Speech/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 10 November 2015
- [Jon Barlow](https://developer.repebble.com/blog/authors/jonb/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2015/11/10/Nuance-Brings-Pebble-The-Freedom-Of-Speech.md#comments)

In October, we gave developers access to the microphone in the Pebble Time via our new [Dictation API](https://developer.repebble.com/docs/c/Foundation/Dictation.md "Dictation"), and almost instantly we began seeing awesome projects utilising speech input. Voice recognition is an exciting new method of interaction for Pebble and it has created an opportunity for developers to enhance their existing applications, or create highly engaging new applications designed around the spoken word.

Speech-to-text has been integrated with Pebble by using the [Recognizer](http://www.nuance.com/for-business/automatic-speech-recognition/automated-ivr/index.htm) cloud service from Nuance, a leading provider of voice and language solutions.

## The Pebble Dictation Process

The Dictation API has been made incredibly easy for developers to integrate into their watchapps. It’s also intuitive and simple for users to interact with. Here’s an overview of the the dictation process:

1. The user begins by pressing a designated button or by triggering an event within the watchapp to indicate they want to start dictating. The watchapp’s UI should make this obvious.

2. The watchapp [initiates a dictation session](https://developer.repebble.com/docs/c/Foundation/Dictation.md#dictation_session_start), assigning a [callback function](https://developer.repebble.com/docs/c/Foundation/Dictation.md#DictationSessionStatusCallback) to handle the response from the system. This response will be either successful and return the dictated string, or fail with an error code.

3. The system Dictation UI appears and guides the user through recording their voice. The stages in the image below illustrate:

4. Once the process has completed, the registered callback method is fired and the watchapp can deal with the response.

![dictation-flow](https://developer.repebble.com/assets/images/blog/dictation-flow.png)

## But How Does It Actually Work?

Let’s take a closer look at what’s happening behind the scenes to see what’s really going on.

![dictation-recognizer](https://developer.repebble.com/assets/images/blog/dictation-recognizer.png)

1. To capture audio, Pebble Time (including Time Steel and Time Round) has a single [MEMS](https://en.wikipedia.org/wiki/Microelectromechanical_systems) microphone. This device produces output at 1 MHz in a [PDM](https://en.wikipedia.org/wiki/Pulse-density_modulation) format.

2. This 1 bit PDM signal needs to be converted into 16-bit [PCM](https://en.wikipedia.org/wiki/Pulse-code_modulation) data at 16 kHz before it can be compressed.

3. Compression is performed using the [Speex](http://www.speex.org/) encoder, which was specifically designed for speech compression. Compression needs to occur in order to reduce the overall size of the data before it’s transferred via bluetooth to the mobile application. Speex also has some additional advantages like tuneable quality/compression and recovery from dropped frames.

4. The mobile application sends the compressed data to Nuance Recognizer, along with some additional information like the user’s selected language.

5. Nuance performs its magic and returns the textual representation of the spoken phrase to the mobile application, which is then automatically passed back to the watchapp.

6. The Dictation UI presents the transcribed text back to the user where they can choose to accept or reject it.

## About the Dictation API

Behind the scenes there’s a lot going on, but let’s take a look at how minimal the code needs to be in order to use the API.

1. Create a static variable as a reference to the dictation session:

2. Create a callback function to receive the dictation response:

3. Within a button click or other event, create a [`DictationSession`](https://developer.repebble.com/docs/c/Foundation/Dictation.md#DictationSession "DictationSession") to begin the process:

4. Before your app exits, don’t forget to destroy the session:

## Voice-enabled Watchapps

Here’s a small sample of some of the watchapps which are already available in the Pebble appstore which utilise the Dictation API.

- [Voice2Timeline](http://apps.repebble.com/en_US/application/561f9188bcb7ac903a00005b) is a handy tool for quickly creating pins on your timeline by using your voice. It already works in 6 different languages. You can leave notes in the past, or even create reminders for the future (e.g. “Don’t forget the milk in 1 hour”).

- [Translate (Vox Populi)](http://apps.repebble.com/en_US/application/561ff3cbbcb7aca6250000a3) allows a user to translate short phrases and words into a different language. It uses the [Yandex](https://translate.yandex.com/) machine translator API which supports more than 60 different languages.

- [Checklist](http://apps.repebble.com/en_US/application/5620e876768e7ada4e00007a) is a really simple tool which generates a list of items using your voice. It even allows you to enter multiple items at once, by specifying a comma or period. You can easily mark them as completed by pressing the ‘select’ button on each item.

- [Smartwatch Pro](https://itunes.apple.com/gb/app/smartwatch-pro-for-pebble/id673907094?mt=8) (iOS) has been updated to give users voice controlled music playback, create reminders and even create tweets by using their voice.

## Final Thoughts

Why not also checkout this video of Andrew Stapleton (Embedded Developer) as he deep dives into the internals of the Pebble Dictation API during his presentation at the [Pebble Developer Retreat 2015](https://developer.repebble.com/community/events/developer-retreat-2015.md).

We hope you’ve seen how flexible and easy it is to use the new Dictation API, and perhaps it will inspire you to integrate voice into your own application or watchface - if you create a voice enabled watchapp, let us know by tweeting [@pebbledev](https://twitter.com/pebbledev).

If you’re looking to find out more about voice integration, checkout our [developer guide](https://developer.repebble.com/guides/events-and-services/dictation.md), [API documentation](https://developer.repebble.com/docs/c/Foundation/Dictation.md "Dictation") and our [simple example app](https://github.com/pebble-examples/simple-voice-demo). We also have a very friendly and helpful Pebble community on Discord; why not join us?

* * *


---


---

# Pebble Time Round SDK - Developer Preview 2

Source: https://developer.repebble.com/blog/2015/09/23/Pebble-Time-Round-SDK-Developer-Preview-2/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 23 September 2015
- [Team Pebble](https://developer.repebble.com/blog/authors/pebble/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2015/09/23/Pebble-Time-Round-SDK-Developer-Preview-2.md#comments)

![](https://developer.repebble.com/assets/images/blog/ptr-dp2-cover.jpg)

You may have heard about [Pebble Time Round](https://rePebble.com/timeround), our newest addition to the Pebble family which adds a whole bunch of new possibilities, challenges, and opportunities for our dedicated developers to get creative with.

With a new platform usually comes a new SDK to play with. Well, why wait? All developers can now get their hands on the new [SDK 3.6-dp2](https://developer.repebble.com/sdk.md) or use it on [CloudPebble](https://cloudpebble.repebble.com/). This is a preview of the first Pebble Time Round-compatible SDK, allowing developers to realize their ideas for new and improved watchapps and watchfaces. Have a favorite classic round watchface that looks cumbersome on a rectangular display? Try it out on this one!

## New Resources

To get you started, we have updated many sections of the Pebble Developer site with new content and information on designing and developing for the new Pebble hardware platform, code-named Chalk. Read more on the [_Getting Started with Pebble Time Round_](https://developer.repebble.com/sdk/round-getting-started) page.

## Virtual Lab

Want help getting started with the Pebble Time Round SDK? Join us on September 24th at 1pm PDT in our Slack channel for a virtual lab with the Pebble Dev team. Bring all your questions, and we'll do our best to answer them!

## Compatiblity Note

Bear in mind, this is a **developer preview** , meaning that apps created with this SDK should **not** be uploaded to the Pebble appstore, as it is subject to possible breaking changes in new APIs before the final release of SDK 3.6. Thanks for your cooperation!

* * *


---


---

# 5 Bits from Pebble Rocks Boulder

Source: https://developer.repebble.com/blog/2015/09/11/boulder-hackathon/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 11 September 2015
- [Alex Lin](https://developer.repebble.com/blog/authors/alex/)
- [At the Pub](https://developer.repebble.com/blog/tags/at-the-pub/)
- [Comments](https://developer.repebble.com/blog/2015/09/11/boulder-hackathon.md#comments)

![](https://developer.repebble.com/assets/images/blog/prb-cover.jpg)

Our first steps down the red brick paved Pearl St in downtown Boulder Colorado set the tone for the weekend. The streets were bustling with activity. Street musicians were setting up their stage. Students and locals alike were just getting started with their Friday evening, funneling into the many restaurants and bars that lined the street. We had a different target, [Galvanize-Boulder](http://www.galvanize.com/), the coworking space that was the venue of Pebble's first hardware hackathon, Pebble Rocks Boulder. This would prove to be one of the most successful and worthwhile events we've had the pleasure of attending. Here are 5 ideas on what made Pebble Rocks Boulder great.

## Eyes on the Prize

![](https://developer.repebble.com/assets/images/blog/prb-altitude.jpg)

Two of the broad goals of why we attend hackathons has always been to evangelize our platform and to interact with developers to improve our tools, documentation and APIs. In this case, our goal was more targeted, to unveil the smartstrap APIs to the public for the first time. A hackathon was the perfect opportunity to see first hand how developers interact with the APIs and what experiences they had in mind for smartstraps. All of this would go towards improving our platform to better empower developers to create new smartstraps.

## Keep It Simple

![](https://developer.repebble.com/assets/images/blog/prb-fitpay.jpg)

With this goal in mind, [Viget](https://viget.com/) helped us to plan out a schedule of events. We’ve sponsored dozens of hackathons in my time at Pebble; from smaller engagements of ~120 students to stadium filled events with over 2000 hackers. At Pebble Rocks Boulder, we made it more intimate; 25 teams of 3–4 members each and we kept it simple. Nerf gun fights didn't erupt at midnight, and we didn't have any rap battles. But we did have a group of developers with a diverse set of backgrounds that were condusive to a productive, creative environment.

## Diversify

![](https://developer.repebble.com/assets/images/blog/prb-intro.jpg)

Having a diverse group of hackers catalyzed great discussion and sharing of ideas. We invited iOS developers, networking engineers, electrical engineers, designers and more. They came from all across the US from places like Portland, New York and Texas.

![](https://developer.repebble.com/assets/images/blog/prb-hacks.jpg)

A team from [Fitpay](http://www.fit-pay.com/) brought their expertise in the world of secure, contactless payments. Over the course of the weekend, they integrated their APIs with Pebble, creating the first contactless [payment system on Pebble](https://www.hackster.io/team-fitpay/pebble-smartstrap-nfc-payments)! Another team of students and graduates from the [Turing School](http://turing.io/) brought the biking culture of Boulder to play by developing a dock for the Pebble. [This dock](https://www.hackster.io/teamturing/turnakit) provided turn-by-turn navigation and automatic turn signals to keep bikers safer. A team of survivalists created a [SurvivalStrap](https://www.hackster.io/team-universal-mind/survival-strap), with an integrated UHF transmitter for the stranded hiker. Two developers who had little hardware experience prior were able to integrate a GPS module and SD storage to create a untethered solution for a fitness/run tracker, complete with music playback. [Tackmobile](http://tackmobile.com/) paired the Pebble platform with [littleBits](http://littlebits.cc/) to create a convenient way to [prototype smartstrap ideas](https://www.hackster.io/team-tack/pebblits).

We couldn't possibly list all 23 hacks. You can see the complete, open-sourced projects on [Hackster.io](https://www.hackster.io/hackathons/pebble-rocks-boulder/a-pebble-hackathon/projects).

## Get Out There, and Stay Up

![](https://developer.repebble.com/assets/images/blog/prb-pebble1.jpg)

Often times, we see sponsors show up, give a talk and then retire for the evening. We take a different approach at Pebble. Some of the craziest ideas manifest themselves at 2AM. Even more, we make the rounds, see everyone's progress, and do what we can to push ahead and make progress. As activity dies down and you only hear a few solitary taps of the keyboard here and there, we find more one on one time with certain people, or we might find some inspiration for ourselves. After all, a hackathon is all about pushing ourselves to create something new in unfamiliar environments and circumstances. Why not join in ourselves?

## All Good Things Come to an End

![](https://developer.repebble.com/assets/images/blog/prb-closing.jpg)

The morning after the event, we 6 bleary eyed Pebblers made the drive to Denver International Airport. Our stomachs were full from the celebratory burgers and whiskey milkshakes from the night before. The stalwart peaks of the Colorado Rockies passing by contrasted with the landscape of flashing LEDs, 3D printed parts and hardware from the days before. We recounted all the great projects we saw and discussed ideas that were fresh in our minds. Finally we thought of the last minute rush to get things out the door and the last few hours of Pebble Rocks Boulder. It ended in a flurry of activity as judges and hackers made their rounds, eager to learn more about each project. As everything wound down, contacts were exchanged, new-found friends said their goodbyes, and we closed out our conversations; learning as much as we could about their experiences. In the end, it wasn't about winning the top prize or creating the most commercially viable hack. People found value in the shared experience of working together on a new platform.

All of this resulted in one of the most rewarding hackathons we've been a part of. By identifying the goals and working with the great team at Viget, we brought together a diverse group of people to build on our platform. Through this process, we learned a great deal about the smartstrap apis and generated brand new ideas of how to apply them. We are eager to attend more events like this in the future. This was just the beginning of what we wanted to achieve with smartstraps. If you've got an idea or want to try your hand at smartstraps, check out the [guides](https://developer.repebble.com/guides/smartstraps.md) and feel free to [reach out to us](https://developer.repebble.com/contact.md) for anything!

## Special Thanks

- [Viget](https://viget.com/) for coordinating this entire event.
- [Galvanize-Boulder](http://www.galvanize.com/) for hosting us in their Boulder office. 
- [23rd Studios](http://www.23rdstudios.com/) for their amazing video and photo coverage of the event.
- [Lulzbot](https://www.lulzbot.com/) for providing their 3D printers and personally helping teams to get their models printed. 

* * *


---


---

# Guest Post - A Reflection on a Pebble Hackathon

Source: https://developer.repebble.com/blog/2015/08/24/time-to-code-hackathon/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 24 August 2015
- [Niharika Bedekar](https://developer.repebble.com/blog/authors/niharika/)
- [At the Pub](https://developer.repebble.com/blog/tags/at-the-pub/)
- [Comments](https://developer.repebble.com/blog/2015/08/24/time-to-code-hackathon.md#comments)

![](https://developer.repebble.com/assets/images/blog/TTC-participants.png)

_This is a guest post by Matt Langlois, developer of the Pebble [Meetup](https://developer.repebble.com/blog/2015/06/12/timeline-challenge-week-six.md) app, contributor to pebble.js, and active Pebble developer._

The [Time to Code](http://www.meetup.com/PebbleOTT/events/222726467/) hackathon in Ottawa, Canada on July 11th and 12th was a huge success! We had developers from all over the city come and join us to create their first app. We even had a developer who had never touched code before join us to create his first app ever!

**Schedule**

Saturday started off with a wonderful presentation by Cherie from Pebble’s California HQ teaching people how to create their [first watchface](https://github.com/cjwilliams/watchface-demo). The presentation was spot on, and she even had a shout out to my Meetup app when she was discussing the timeline. The rest of the day was spent creating apps and turning coffee and snacks into code.

The second day we let the developers work on their projects all day. Jonathan, the creator of Music Boss and Ottawa’s Pebble Rockstar, also stopped by on Sunday to speak with the developers and check out some of the creations. In the afternoon developers had a chance to present their hacks and creations to the panel of judges.

**Winners**

![](https://developer.repebble.com/assets/images/blog/TTC-winners.png)

The winners, in order from right to left.

Some pretty amazing ideas became a reality at this event. Here's a rundown of our winners:

Kurt (MetaDark) created his first ever app for the Pebble platform this weekend. He designed a game called [circle attack](https://apps.getpebble.com/en_US/application/55a3377ec643f9989b00008d). His app makes use of plenty of API functionality such as: colors, animations, button events, and randomization. I had a chance to speak with the developer and it sounds like he really thought his app through by optimizing it in every way possible to use up as little resources as possible making it run just as well for Aplite. He was the winner of a Pebble Time.

Jaime took his first shot at Javascipt using PebbleJS to create his food truck app. Check out the source [here](https://github.com/jaimeyu/foodtruck-pebble). His app is more of a utilitarian app providing a list, sorted by distance, of the nearest food trucks. For his app, Jaime won a Pebble Steel.

Alex was the creator of a watchface known as SpringPebble. It was one of the few watchfaces created during the event and the judges really liked it. It made use of animations and colours in a harmonizing way. For his watchface Alex won an Original Pebble.

Finally, we decided to choose Joseph as a runner up - he made a 5 pin bowling app. This app had a very fluid user experience but was unfortunately not fully complete, hence the reason he was the runner up.

Other than the above listed winners we also had some other pretty creative ideas! A group of 3 friends created a way to input text using only gestures. Another developer created a way to setup a home location so you will never miss the bus at that stop! There were also some games and other watchfaces created which I haven’t seen on the Pebble before.

**Looking Forward**

Hopefully, the development doesn’t stop here for these Pebblers. I look forward to seeing further refined versions of their apps on the Pebble appstore.

What a great event - I hope I am able to run an event like this in the future!

* * *


---


---

# Pebble Timeline Challenge Week 12 Winner - TV Shows!

Source: https://developer.repebble.com/blog/2015/07/24/timeline-challenge-week-twelve/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 24 July 2015
- [Niharika Bedekar](https://developer.repebble.com/blog/authors/niharika/)
- [Timeline](https://developer.repebble.com/blog/tags/timeline/)
- [Comments](https://developer.repebble.com/blog/2015/07/24/timeline-challenge-week-twelve.md#comments)

Since we announced the Pebble timeline, getting timeline pins about your favorite TV shows has been a much requested use case. Now, with the 12th and final winner of the timeline challenge, you can! With [TV Shows](https://apps.getpebble.com/en_US/application/55a461f5c12bc1287100007c), get timeline pins and notifications from up to 25 shows.

[Edwin Finch](http://www.edwinfinch.com), one of our most devoted and active developers, created this app with the design help of [Philipp Weder](http://www.iphibse.ch), his partner in all things Pebble development. Together, they created the [Lignite collection](http://lignite.io/), a series of watchfaces designed and optimized for the Pebble Time. They have also collaborated on a number of other watchfaces and watchapps, which you can read more about [here](https://www.edwinfinch.com/pebble/).

To make this app, Edwin and Philipp used a number of Pebble features as well as created some of their own.

- [PebbleKit JS](https://developer.repebble.com/guides/communication/using-pebblekit-js.md) 
- Many APIs from the [Pebble C SDK](https://developer.repebble.com/sdk.md)
- A self designed server that includes JavaScript, PHP, Node.js, MongoDB, and HTML/CSS for the webpage. 

Below, Edwin and Philipp tell us about their experiences with Pebble and Pebble development!

### Q&A with Edwin and Philipp

**Tell us about your experiences as Pebble Developers.**

_Edwin_

I got a Pebble when the original Kickstarter classics started shipping, but never got around to SDK 1.x. A few months after SDK 2.0 came out(which was a game changer), in January 2014, I just started messing around with it. I found it really easy to get started: CloudPebble helped me through getting set up because it’s so easy to use, and I messed around with other peoples’ open source projects. In one weekend I’d created my first two watchfaces: [Clean & Simple](https://www.edwinfinch.com/pebble/watchfaces/cleanandsimple/) and [PebbleBoy](https://www.edwinfinch.com/pebble/watchfaces/pebbleboy/).

I eventually asked the community for ideas to create watchfaces and apps, and I’d do it for free, just because it was fun to do. This is when I met Philipp, who’d mocked up some concepts which I was really looking forward to writing and did end up writing. We ended up working together for weeks, which turned into months, and are now close friends.

We created Lignite - a successful Kickstarter campaign for a collection of watchfaces and apps for Pebble Time. Philipp created another amazing 20 designs for it, and I wrote the code. Lignite has companion apps for iOS and Android (because PebbleKit is multi platform, which is awesome) which are fully featured with settings and more. We’re still working on Lignite, and plan to add a lot more to it!

_Philipp_

I actually only bought my Pebble for this very reason: creating my own watchfaces! Since I did not want to charge my smartwatch each and every day, a Pebble was the only logical smartwatch to buy.

I was known for creating homescreens for the then-popular Windows Mobile smartphones many years ago. I ended up releasing over a hundred homescreens, which landed me some awesome freelance jobs for Microsoft, HTC, and the likes.

Initially wanting to code my own watchfaces, I soon found out what I already expected to happen: I am not a real coder but rather a designer. This is where Edwin came in.

I sent him my mockups, and that’s pretty much where it all took off.

We released about 6 different watchfaces before the Kickstarter campaign for the Pebble Time started and gave us many more possibilities for designing watchfaces! Before the campaign even ended, we decided to launch our own campaign with Lignite. We were blown away by the feedback, the total amount pledged, and number of backers!

We would have never expected such a need for custom watchfaces!

**What is the backstory behind TV Guide?**

_Edwin_

Philipp actually came up with the idea after brainstorming long and hard. We first discussed an app for managing your water consumption and reminding you to drink water throughout the day (another idea of Philipp’s). Luckily enough we had a more suitable idea for us and soon thereafter found out that [8-A-Day](https://apps.getpebble.com/en_US/application/5544c004946ce2b650000037) won with exactly the same idea (by the way - congrats to them on their win!).

**Could you give us a few details about the creation of TV Guide? (any hurdles you ran into, etc)**

_Edwin_

TV APIs are few and far between, especially APIs which you can use easily. After some research, we had found a scraper named Zap2XML which pulls data off of Zap2it and puts it into XML format. It was great because it provided key information like start and end times, 119 channels, etc. I took this and converted it into JSON format (which is easily readable for PebbleKit JS), and made a few optimization tweaks.

I then built the internal API for it, which I use to pull the data and put it on the Pebble (and the website). I slowly built up the platform, first adding a list of channels, then show list based on channel, show detail view, and finally subscriptions. My original server backend was very messy and actually had an accounts system, which wasn’t user friendly and was very buggy. I ended up taking accounts out to improve the user experience.

Philipp’s mockups featured many awesome features which we could not implement yet (since time was running out) but will later, such as images of the show right there on your wrist. We’re planning on expanding our feature set to match with his mockups eventually.

**What was your favorite part about making the app?**

_Edwin_

My favourite part about making TV Guide had to be just seeing all of that data pushed to my wrist. When I first saw all of the channels load into view, I had this rush of excitement and felt like I was in the future. Only a few years ago, smartwatches weren’t even a category (or to be more accurate, weren’t anything significant). Now, I am writing apps to display TV schedules on my watch, which is something else. With any project, I love seeing it grow, in files and features.

**Were there any significant challenges you faced? If so, would you like to expand upon them?**

_Edwin_

Yes, I faced a couple of significant challenges. Mainly having to do with creating the mobile web version of the platform, since I’m no web developer and a lot of the concepts I worked with were fairly new to me. I also hit a few scaling problems. Dealing with between 7000-9000 TV shows can prove slow and cumbersome. For example, it takes about 80-85 minutes total to run through each show and push the pin for that respective show (and that’s in best case scenario with a lower amount of shows). A small annoying problem: at early stages of development, I had to wait for all 119 channels to load each time I wanted to test the app once. While all of these challenges were frustrating, they sure were a blast to deal with. And seeing all of that data at my wrist made me feel awesome!

**Do you have any other app ideas that you’re planning on exploring in the future?**

There was another idea which we had to put on hold because it would have required more time than we had. But we have put it on our todo list and are sure that we will release it one day. Maybe on the next timeline contest? :-)

And of course loads more watchfaces and apps for the Lignite Collection. Philipp has designed many more faces/apps in the meantime and we are not running out of things to do in the future with Pebble!

**Anything else you’d like to tell us?**

_Edwin_

Thanks for making an awesome platform. I don’t know where I’d be if it weren’t for Pebble. I wouldn’t have met Philipp, went to Austin to teach people how to write Pebble apps (for Austin Spark League), or have written this. Writing apps for Pebble has completely changed my life and I’m thankful every day for it. Keep making awesome happen!

![](https://developer.repebble.com/assets/images/blog/edwin-and-philipp.png)

### A Great 12 Weeks

That's a wrap! We've had a great 12 weeks, and were amazed by the apps that our developers submitted. Keep an eye out over the next few weeks for some honorable mentions as well as special features!

To everyone that participated in the timeline challenge, thanks for showing us how you **#makeawesomehappen**.

### Past Winners

- Week 1: [Battery+](https://developer.repebble.com/blog/2015/05/08/timeline-challenge-week-1.md)
- Week 2: [FitCat](https://developer.repebble.com/blog/2015/05/17/timeline-challenge-week-two.md)
- Week 3: [Leaf](https://developer.repebble.com/blog/2015/05/22/timeline-challenge-week-three.md)
- Week 4: [Pushbutton](https://developer.repebble.com/blog/2015/05/29/timeline-challenge-week-four.md)
- Week 5: [Flights](https://developer.repebble.com/blog/2015/06/05/timeline-challenge-week-five.md)
- Week 6: [Meetup](https://developer.repebble.com/blog/2015/06/12/timeline-challenge-week-six.md)
- Week 7: [Greeney's Run](https://developer.repebble.com/blog/2015/06/18/timeline-challenge-week-seven.md)
- Week 8: [Pokedex Challenge](https://developer.repebble.com/blog/2015/06/25/timeline-challenge-week-eight.md)
- Week 9: [Tideline](https://developer.repebble.com/blog/2015/07/02/timeline-challenge-week-nine.md)
- Week 10: [8-A-Day](https://developer.repebble.com/blog/2015/07/09/timeline-challenge-week-ten.md)
- Week 11: [WatchPop](https://developer.repebble.com/blog/2015/07/17/timeline-challenge-week-eleven.md)

* * *


---


---

# Pebble Timeline Challenge Week 11 Winner - WatchPop!

Source: https://developer.repebble.com/blog/2015/07/17/timeline-challenge-week-eleven/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 17 July 2015
- [Niharika Bedekar](https://developer.repebble.com/blog/authors/niharika/)
- [Timeline](https://developer.repebble.com/blog/tags/timeline/)
- [Comments](https://developer.repebble.com/blog/2015/07/17/timeline-challenge-week-eleven.md#comments)

![](https://developer.repebble.com/assets/images/blog/watchpop-banner.png)

At its core, Pebble is personal and customizable: with thousands of apps and watchfaces to choose from, it's likely that no two Pebblers have the same experience. Now, with the 11th winner of the Pebble Timeline Challenge, you have the opportunity to personalize your Pebble even further: add your beloved pictures, and show off your customized, beautiful watchfaces!

WatchPop gives users the chance to make a watchface out of their personal pictures. The attention to detail is what has set this app apart and made it a favorite among Pebblers. With features like color matching, WatchPop's watchfaces are well designed and aesthetically pleasing.

![](https://developer.repebble.com/assets/images/blog/watchpop-color-matching.png)

A group of three developers (Adam Fourney, Mike Terry, and Kent Lyons) met through the computer science research community and worked in tandem on this app. Adam and Mike also work together in their professional lives: Mike is Adam's PhD advisor! Here are some of the features and frameworks they used to make WatchPop a reality:

- [PebbleKit JS](https://developer.repebble.com/guides/communication/using-pebblekit-js.md) 
- [PebbleKit Android](https://developer.repebble.com/guides/communication/using-pebblekit-android.md)
- [ImageMagick](http://www.imagemagick.org/script/index.php) to create, edit, compose, or convert bitmap images. 

Read on to hear more about WatchPop and its developers!

### Q&A with WatchPop

**Tell us about your experiences as Pebble developers.**

We've been developing for the Pebble for about 8 months now. We've found the Pebble development environment to be really easy to work with, especially given PebbleKit JS and [CloudPebble](https://cloudpebble.repebble.com/). With these tools, you can quickly prototype and test out new ideas, which is great.

We're also huge fans of the Pebble platform itself - it is a very open platform. This openness really encourages experimentation, letting you explore all the ways smart watches can fit into people's lives.

**What spurred the development of WatchPop?**

Our first watch face was Sunshine, which shows the latest solar flare images captured by NASA. Almost as soon as we released it, people started asking about how they could put other pictures on their watch.

In retrospect this was the obvious thing to do -- if we could deliver satellite imagery to your watch, we should be able to put pictures from your phone on your watch. So we created WatchPop.

**Tell us a bit about developing WatchPop.**

WatchPop really pushes the limits of the platform in a lot of ways — especially on Aplite. We move a lot of bytes around to make pictures appear on your wrist, and we have to do it without a lot of memory, bandwidth, or CPU to spare. This forces you to get creative, which can be fun in its own right. Working within those constraints was challenging at times, but the dev community really provided great advice to help us when we hit roadblocks.

**What was your favorite part about making the app?**

Our favorite part of making the app has been the feedback we've received from our users. People really seem to cherish the ability to have pictures of their loved ones on their Pebble. It seems to make the Pebble that much more personal for them.

We've also been surprised at some of the creative uses of WatchPop. We've had a user put his company logo on his wrist using WatchPop, and a tattoo artist put a mini portfolio of her work on her Pebble with WatchPop. We also attended a wedding where a common graphic appeared on the invitation and program. We took a picture of it, and it became our new watch face. People seemed to think that it was a nice way to celebrate the event. In all these cases the common element is that it's a relatively instant process -- you take a picture, and it shows up on your watch -- so it makes it easy to use it in creative ways.

**Do you have any other app ideas that you're planning on exploring in the future?**

One of the features we've been working on are picture feeds. We already have one feed, which spotlights cool pictures we come across.

A couple of weeks ago, we realized we had an opportunity to do something cool with the feed: we could rebroadcast images of the New Horizons Pluto fly-by to peoples' Pebbles, so we've been doing that for the past week.

This took off! (forgive the pun, but we are huge space nerds) We've received a lot of positive feedback, with requests for a permanent space-themed feed. There's just something about cool about images being captured billions of miles away, and showing up on your wrist.

Given this experience, we're really interested in other types of content or feeds that people would like to have on their Pebble. We think there is a huge space of content that people would like to see updated on a regular basis on their Pebble.

To support this, we've started exploring an API that lets developers send pictures or other content to people's watches using the WatchPop backend. We'd love to talk to people who'd be interested in using such a service.

**Anything else you’d like to tell us?**

We're really honored and excited to have received this award! We're big fans of Pebble and this platform!

![](https://developer.repebble.com/assets/images/blog/watchpop-guys.png)

### The Final Countdown

The timeline challenge has almost wrapped up, but there's still **ONE** chance left to win! Make sure you submit your apps by 11:59 pm PST this Sunday, July 19th, and show the world how you **#makeawesomehappen**.

### Past Winners

- Week 1: [Battery+](https://developer.repebble.com/blog/2015/05/08/timeline-challenge-week-1.md)
- Week 2: [FitCat](https://developer.repebble.com/blog/2015/05/17/timeline-challenge-week-two.md)
- Week 3: [Leaf](https://developer.repebble.com/blog/2015/05/22/timeline-challenge-week-three.md)
- Week 4: [Pushbutton](https://developer.repebble.com/blog/2015/05/29/timeline-challenge-week-four.md)
- Week 5: [Flights](https://developer.repebble.com/blog/2015/06/05/timeline-challenge-week-five.md)
- Week 6: [Meetup](https://developer.repebble.com/blog/2015/06/12/timeline-challenge-week-six.md)
- Week 7: [Greeney's Run](https://developer.repebble.com/blog/2015/06/18/timeline-challenge-week-seven.md)
- Week 8: [Pokedex Challenge](https://developer.repebble.com/blog/2015/06/25/timeline-challenge-week-eight.md)
- Week 9: [Tideline](https://developer.repebble.com/blog/2015/07/02/timeline-challenge-week-nine.md)
- Week 10: [8-A-Day](https://developer.repebble.com/blog/2015/07/09/timeline-challenge-week-ten.md)

* * *


---


---

# Pebble Timeline Challenge Week 10 Winner - 8-A-Day!

Source: https://developer.repebble.com/blog/2015/07/09/timeline-challenge-week-ten/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 09 July 2015
- [Niharika Bedekar](https://developer.repebble.com/blog/authors/niharika/)
- [Timeline](https://developer.repebble.com/blog/tags/timeline/)
- [Comments](https://developer.repebble.com/blog/2015/07/09/timeline-challenge-week-ten.md#comments)

![](https://developer.repebble.com/assets/images/blog/8-a-day-collage.png)

Doctors have been telling us this for years: drink 8 glasses of water a day, preferably more. Now, with the 10th winner of the Pebble Timeline Challenge, [8-A-Day](https://apps.getpebble.com/en_US/application/5544c004946ce2b650000037), you can have your Pebble remind you instead! Get pinged hourly, and use your timeline to stay healthy and hydrated.

At 9 AM in your local time zone, you'll receive a notification reminding you to drink your first glass of water. You can input whether or not you've finished a glass, or choose to stop the notifications. If you continue receiving notifications, a pin will appear in an hour reminding you to continue drinking water. This pattern will continue throughout the day, and at the end of the day you'll receive a summary of your daily water intake.

An Australian developer, Stephen Rees-Carter, developed this app after conversations with his wife about the idea. A web developer by training, he was excited to use his PHP skills to create an app for the timeline. Here are some of the features he used in his application.

- [Timeline](https://developer.repebble.com/guides/pebble-timeline.md) for reminders, notifications, and updates
- [PebbleKit JS](https://developer.repebble.com/docs/pebblekit-js.md) for external API calls
- [PHP API Wrapper](https://github.com/valorin/pinpusher) 
- An external PHP Application for logging and reminding the user 

Read on to hear more about Stephen and his app.

### Q&A with Stephen

**Tell us about your experience with Pebble development.**

It's been surprisingly easy to pick it up. A few months ago I hadn't even touched a Pebble, let alone done any Pebble development! I loved the idea of the timeline when the kickstarter campaign was launched, so I backed it, and when the timeline challenge was announced I thought to myself: I'm a web developer, why not give it a go, and so I did. The C proved to be the hard part, since as I'm a PHP developer, it proved to be frustratingly basic, but the Javascript was familiar territory. That said, getting my head around the split between C on the watch and JS on the phone took some effort, but once I got that sorted, it was good fun, and the SDK and CloudPebble made things easy.

After I completed 8-A-Day, I had an idea for a multi-player game built within the timeline, [Timeline Tag](https://apps.getpebble.com/en_US/application/5551e85defff0cc943000026). As I'd already built my infrastructure for 8-A-Day, it took very little effort to build the game and get it live - which I was pretty happy about, and it shows how easy it is to get an app going.

**What is the backstory behind 8-A-Day?**

My wife and I were learning Android development when I decided to go for the challenge, and she had a great idea for an Android app that reminds you to drink water throughout the day... so I shamelessly stole it, as I thought it'd be an awesome idea for a Pebble Timeline app. It turns out that it works really well in the timeline, and a number of the issues that we were having with that Android app were non-issues in the timeline. For example, it's easy to go back, or forward, in time to find a notification when you have another drink - something you can't with a traditional Android notification.

**Tell a bit about the creation of 8-A-Day.**

I figured that since the timeline API is a web based system, it would make sense for me to build a simple PHP API server (using Laravel's Lumen, for those that are interested) to power the app. This turned out to be a good decision, as I only had to do minimal work on the C and JS parts of the Pebble app - most of the logic is actually in my PHP app, which was easier for me to work with, and it meant I was able to spend more time optimising the look and feel of the timeline pins.

Once I had a working app and server, the next step was testing... If you've ever worked with an app that has to fire notifications at specific times of the day, and handle repeating notifications within a specific time window, you'll know it's really, really hard to test! You have to spend days just watching and remembering what you've done with the app to make sure it's doing what it's supposed to be doing. It's worse when you're stuck using an emulator, and you need to leave your computer frequently during the 11 hour window that the app is running.

**What were some challenges you faced?**

I faced two challenges with 8-A-Day. The first one was dealing with timezones. The timeline API accepts pins with UTC timestamps, however 8-A-Day creates pins at 9am and 8pm in the local time of the Pebble. After a bit of searching I found a way to get the minute offset amount, and now every request to my server contains the offset so the server can figure out what timestamp to use.

The second challenge was getting the watch to communicate with the phone (well, emulator, at the time) as it only seemed to work occasionally. After some searching, I found a suggestion to send a ping from the phone to the watch to let it know when it's ready. Once I implemented this, everything else fell into place.

**What was your favorite part about making the app?**

Since 8-A-Day relies on my server, I was able to tail the logs and watch what was happening. I was ridiculously excited when after publishing the app in the store, people actually started installing and using it! I went to bed the first night after publishing it, and woke to find a number of new users had installed it. I have since heard from a number of people who love 8-A-Day and find it useful. That's by far my favourite part of making the app.

**Any other applications or projects that you'd like to talk about?**

I'm planning on an advanced version of 8-A-Day that allows you to create multiple reminders for different things, and configure specific daily targets and start/end times. For example, if you have to take a specific medication 4 times a day, you could configure it to remind you to take your tablets AND drink water throughout the day. :-)

I'd also love to explore ideas around multi-player games/social apps within the timeline, expanding on the concept I've played with in my Timeline Tag game. So rather than simply interacting with a random number generator, your actions influence what other players receive on their Pebble.

**Anything else you’d like to tell us?**

I just wanted to finish up by saying that I love the concept of the timeline. It's the perfect companion to the watch form factor, and I'm always interested to hear about apps that are using it - especially some of the more creative and out-of-the-box ideas like the [Pokedex Challenge](https://apps.getpebble.com/en_US/application/5570838dddc5cc8060000012). It's really easy to build timeline apps, so if you have any creative, or crazy ideas, go for it! :-)

![](https://developer.repebble.com/assets/images/blog/stephen-rees-carter.png)

### 2 Weeks!

The Pebble Timeline Challenge is almost over! With only two weeks left, you don't want to delay your participation any more. [Publish](https://dev-portal.getpebble.com/) your apps, [submit](https://docs.google.com/forms/d/1chfXdxYy1vsu9s_qLzpvqveJ6UiVuiALLScCumIWHL0/viewform?c=0&w=1) your entries, and **#makeawesomehappen**.

### Past Winners

- Week 1: [Battery+](https://developer.repebble.com/blog/2015/05/08/timeline-challenge-week-1.md)
- Week 2: [FitCat](https://developer.repebble.com/blog/2015/05/17/timeline-challenge-week-two.md)
- Week 3: [Leaf](https://developer.repebble.com/blog/2015/05/22/timeline-challenge-week-three.md)
- Week 4: [Pushbutton](https://developer.repebble.com/blog/2015/05/29/timeline-challenge-week-four.md)
- Week 5: [Flights](https://developer.repebble.com/blog/2015/06/05/timeline-challenge-week-five.md)
- Week 6: [Meetup](https://developer.repebble.com/blog/2015/06/12/timeline-challenge-week-six.md)
- Week 7: [Greeney's Run](https://developer.repebble.com/blog/2015/06/18/timeline-challenge-week-seven.md)
- Week 8: [Pokedex Challenge](https://developer.repebble.com/blog/2015/06/25/timeline-challenge-week-eight.md)
- Week 9: [Tideline](https://developer.repebble.com/blog/2015/07/02/timeline-challenge-week-nine.md)

* * *


---


---

# Pebble Timeline Challenge Week 9 Winner - Tideline!

Source: https://developer.repebble.com/blog/2015/07/02/timeline-challenge-week-nine/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 02 July 2015
- [Niharika Bedekar](https://developer.repebble.com/blog/authors/niharika/)
- [Timeline](https://developer.repebble.com/blog/tags/timeline/)
- [Comments](https://developer.repebble.com/blog/2015/07/02/timeline-challenge-week-nine.md#comments)

With summer in full swing, we're all itching to get to the beach. Use the 9th winner of the Pebble Timeline Challenge to find the best waves to sail, surf, or ride! Keep track of the local tides with [Tideline](http://apps.getpebble.com/en_US/application/552e04460835235bf50000b7) and make sure your sandcastles are never swept away again.

Willem Olding, a Tasmanian developer and water sport lover, has avidly used his Pebble for years: check out this [video](https://player.vimeo.com/video/97312471) of him windsurfing with his Pebble. He created this app to help him plan when to windsurf, kitesurf, and fish. Below are some of the features he used to create his app.

- [Timeline](https://developer.repebble.com/guides/pebble-timeline.md) to push new pins to the user daily 
- [PebbleKit JS](https://developer.repebble.com/docs/pebblekit-js.md)
- [AppMessage](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage")
- [Persistent Storage](https://developer.repebble.com/docs/c/Foundation/Storage.md "Storage") to store the user's inputted information  
- [Geolocation API](https://developer.repebble.com/guides/communication/using-pebblekit-js.md) to access the geolocation provided by the phone
- [Animation](https://developer.repebble.com/guides/graphics-and-animations/animations.md) to create the rising and falling tide animations

Below, Willem tells us a bit about his background.

### Q&A with Willem

**Tell us about your experience with Pebble development.**

My interest in Pebble was all about developing right from the start. I have created quite a few watch faces and apps over the years but Tideline is the first one I have released in the app store. I find developing for wearables to be a fun and unique experience. In only a couple of hours you can create a piece of software that you can carry around with you everywhere and use at any time. I am really excited to see what directions wearable technology takes in the future.

**Why Tideline?**

I have been playing around with creating a Pebble app for tide predictions for a while now. I’m really in to windsurfing, kitesurfing and fishing. Knowing what the tide is going to do is really important for planning these activities. There are quite a few good tide apps for Pebble already out there but none of them worked exactly how I wanted so I made my own. When I learned about the timeline API I knew it was a perfect fit. With pins for tide heights on the timeline you can plan your water sport activities around the rest of your schedule.

**Could you give us a few details about the creation of Tideline?**

The first step in creating Tideline was finding a high quality source of tide data. TideSpy was able to provide this data and the guys there kindly let me use the service for free. Without their support I would not have been able to support so many locations straight out of the box. Something that was important to me when developing Tideline was maintaining backward compatibility with the original Pebble and Pebble Steel. Although they don’t have timeline support yet they can still view the tide data within the app. I’m really glad I decided to support the earlier watches as at the time of writing the majority of users of Tideline are on the Aplite platform.

**Did you face any significant challenges?**

For me the most challenging part was developing the web backend that keeps track of the users and pushes out the new pins. I had never developed a web application before so it was a very steep learning curve. Fortunately Python has tools like Flask and SQLAlchemy which ultimately made the whole thing pretty straight forward. Another part of the project that I found challenging was doing the graphic design stuff. I want to thank my mate Lachy for giving me his time for free and designing a killer logo and banner.

**What was your favorite part about making the app?**

I really enjoyed developing on the Basalt emulator. It was great creating the animations and almost instantly being able to see what they look like on the watch. I actually created the whole app without ever laying hands on a Pebble Time so the emulator was a crucial part of the development process.

**Do you have any other app ideas that you’re planning on exploring in the future?**

I really love cooking so I think my next project will explore how wearables can improve the experience in the kitchen. I have a few ideas but I don’t want to say too much in case it doesn’t work out. There is also still plenty of things I want to add to Tideline such as support for more locations and an improved user interface.

**Anything else you’d like to tell us?**

I just wanted to say to any other developers out there who have created apps but are not sure if they should release them to the public. Its a great feeling knowing that other people out there are using and enjoying something you created.

![](https://developer.repebble.com/assets/images/blog/willem_olding.png)

### 3 Chances Left!

We're nearing the finish line! It's been a great nine weeks, and we're so excited to see what these last three weeks bring. Make sure you [submit your apps](https://developer.repebble.com/blog/2015/04/14/the-timeline-challenge-is-live.md) and put yourself in the running for some cool prizes and awesome swag!

### Past Winners

- Week 1: [Battery+](https://developer.repebble.com/blog/2015/05/08/timeline-challenge-week-1.md)
- Week 2: [FitCat](https://developer.repebble.com/blog/2015/05/17/timeline-challenge-week-two.md)
- Week 3: [Leaf](https://developer.repebble.com/blog/2015/05/22/timeline-challenge-week-three.md)
- Week 4: [Pushbutton](https://developer.repebble.com/blog/2015/05/29/timeline-challenge-week-four.md)
- Week 5: [Flights](https://developer.repebble.com/blog/2015/06/05/timeline-challenge-week-five.md)
- Week 6: [Meetup](https://developer.repebble.com/blog/2015/06/12/timeline-challenge-week-six.md)
- Week 7: [Greeney's Run](https://developer.repebble.com/blog/2015/06/18/timeline-challenge-week-seven.md)
- Week 8: [Pokedex Challenge](https://developer.repebble.com/blog/2015/06/25/timeline-challenge-week-eight.md)

* * *


---


---

# Guest Post - My Life As a Pebble Developer and Rockstar

Source: https://developer.repebble.com/blog/2015/07/01/my-life-as-a-pebble-developer-and-rockstar/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 01 July 2015
- [Katherine McAuliffe](https://developer.repebble.com/blog/authors/katherine/)
- [At the Pub](https://developer.repebble.com/blog/tags/at-the-pub/)
- [Comments](https://developer.repebble.com/blog/2015/07/01/my-life-as-a-pebble-developer-and-rockstar.md#comments)

![](https://developer.repebble.com/assets/images/blog/PebbleOttawaMeetup.png)

_This is a guest post by Jonathan LaRocque, developer of [MusicBoss](https://play.google.com/store/apps/details?id=ca.rebootsramblings.musicboss), [MusicTime](https://play.google.com/store/apps/details?id=ca.rebootsramblings.musictime), [SimplyAlarm](https://play.google.com/store/apps/details?id=ca.rebootsramblings.simplyalarmholo) and Rockstar of the Pebble Developer Meetup Ottawa, [PebbleOTT](http://www.meetup.com/PebbleOTT/)._

April 2012 seems like such a long time ago. My first born is three years older, and now has a younger sibling. It also means that it has been three years since I contributed to the original Kickstarter campaign for Pebble. I was in the first batch of backers and received my Black Pebble early February 2013. This was the beginning of something special for me.

After being introduced to my first computer when I was about 10 years old in elementary school, I’ve had an interest in computers and technology that has continued past my graduation from Computer Systems Engineering (Carleton University) in June 2007. A watch that connected to my phone that could do ...anything... was something I could only dream about. The funny thing is when I received my Pebble, I wasn't even developing; I hadn't touched a line of code between graduation and receiving my Pebble. Having the Pebble on my wrist changed something: the flow of ideas began, I greased my mental cogs, and started up the development machine.

In the beginning, Pebble Development was an independent thing (for me anyways), it was still pretty new, and wasn't as well documented as it is now. But the community of developers for this platform grew quickly and superstars like Katharine Berry were pumping out open source examples for noobs like me to refer to. My first app, Simply Alarm, was my first crack at Android and Pebble development. The first version didn't even have a Pebble watch app, it just sent notifications to the Pebble when alarms rang. My second app, Music Boss, was born the way many great ideas are: while having a beer. I wanted to adjust the music volume on my phone while it was plugged into the sound system. I looked at my wife and swore: "When I get home, I am making an app that lets me adjust music volume with this thing [pointing at my Pebble]." This original idea for the application expanded greatly once I started developing.

When I got my invitation to attend the first Pebble Developer Retreat in August 2013, I couldn't believe that I had been chosen. It was surreal: I was just an indie developer with a couple of apps from Ottawa, Ontario. I'll never forget the first time I met Eric; he joined us at a bar near our hotel the night before the opening day of the retreat. He showed me his Pebble with Music Boss running on it and asked me "Does it really have to say 'music volume' above the volume bar?" My conversation with Eric about how my app could be improved, in addition to his offer to get other Pebble Developers to help, was one of my most memorable Pebble development moments. Finally meeting all the developers and Pebble employees I had been chatting with for months before the retreat really made me feel like I was part of a community.

![](https://developer.repebble.com/assets/images/blog/070115-2014retreat.png)

Jonathan (upper left) and his robot team at the 2014 Pebble Developer Retreat.

The year following the 2013 Retreat was a busy one full of Pebble Firmware updates during the Pebble 2.0 rollout and app updates from developers. The [2014 Developer Retreat](https://developer.repebble.com/community/events/developer-retreat-2014.md) was approaching and I was so excited to get the chance to attend. It was amazing to return to see Pebble friends I had made the previous year, make new ones, and catch up with community developers old and new. It was at this retreat that I met Kat, the Event Engineer on the Developer Experience team at Pebble. I approached her and expressed my desire to take a little bit of Pebble home with me to spread in Ottawa. I had a feeling of loss when leaving the developer retreat the previous year and wanted to prevent that when I left this time. Pebble Meetups were already taking place in London and a couple of other locations, and I wanted to do the same in Ottawa. It was following this Retreat that Kat put out the official [Pebble Developer Meetup Playbook](https://docs.google.com/document/d/1PeYXRqw3VJ9UdFNMsBBbI2WtSm0QDzOmhhODyVbNy1Q) for satellite Pebble Developer Meetups. With this came the birth of the Pebble Rockstar.

Pebble has become something very dear to me. I'm not just talking about the smartwatch I love to wear and develop apps for, I mean the community of developers and Pebble employees that add the human and emotional element to it all. I had been quite fortunate so far to meet these people and wanted to give back to the community. So, I decided to start up Pebble Developer Meetup Ottawa, [PebbleOTT](http://www.meetup.com/PebbleOTT/).

PebbleOTT started off as just a few people having drinks and food in a pub listening to me talk about Pebble development, and has now grown into a bunch of people having drinks and food in a pub getting into some serious conversations about potential apps. Now, we’re even planning our first [Pebble Ottawa Hackathon](http://www.meetup.com/PebbleOTT/events/222726467/), headed by Matt Langlois from Ottawa University. These Meetups are like bringing a little part of the Developer Retreats back home, and help tide me over until the next one. The fact that I was able to get others interested enough to want to take part in Pebble Community Events makes this whole experience worth it. Having a little bit of Pebble at home helps keep me actively involved in the Pebble Developer community.

![](https://developer.repebble.com/assets/images/blog/070115-ottmeetup.jpeg)

A few of PebbleOTT's April Meetup attendees sporting Music Boss beanies.

Pebble Developer Meetups are a way to really immerse yourself in the Pebble developer community. They’re a way to discuss interests, meet new people, and share ideas for apps. For me, it has been a way to share my experience so far as a Pebble Developer and get more people on board. We meet regularly, have a few drinks, share some food, and are always thinking of what we can do next to grow our community.

I wasn’t asked to organize Meetups, I volunteered to do it out of passion for what Pebble and Pebble development means to me. It’s more than compiling code and running it on a watch: it's a community of people who are passionate about improving people's lives by complementing the things they do throughout the day with small experiences. It's about friendship, sharing, a pat on the back when something works, and poking fun when the arm of your team’s Pebble controlled robot gets ripped off by another Pebble controlled robot. Being a Pebble Rockstar and organizing Meetups in my community is my way of staying in touch with the people and things that #MakeAwesomeHappen.

Jonathan, Pebble Developer and Rockstar [#MusicBoss](https://play.google.com/store/apps/details?id=ca.rebootsramblings.musicboss), [#MusicTime](https://play.google.com/store/apps/details?id=ca.rebootsramblings.musictime), [#SimplyAlarm](https://play.google.com/store/apps/details?id=ca.rebootsramblings.simplyalarmholo)[rebootsramblings.ca](http://www.rebootsramblings.ca/)

* * *


---


---

# Pebble Timeline Challenge Week 8 Winner - Pokedex Challenge!

Source: https://developer.repebble.com/blog/2015/06/25/timeline-challenge-week-eight/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 25 June 2015
- [Niharika Bedekar](https://developer.repebble.com/blog/authors/niharika/)
- [Timeline](https://developer.repebble.com/blog/tags/timeline/)
- [Comments](https://developer.repebble.com/blog/2015/06/25/timeline-challenge-week-eight.md#comments)

![](https://developer.repebble.com/assets/images/blog/pokedex_collage.png)

Pokemon fans are going to love the 8th winner of the Pebble Timeline Challenge, [Pokedex Challenge](https://apps.getpebble.com/en_US/application/5570838dddc5cc8060000012)! Have a blast catching the wild Pokemon as they appear in your timeline, and become a champion by completing the Pokedex.

Mathew Reiss, an active Pebble developer and fan, created this detailed application. Users have multiple options, such as seeing each Pokemon's height and weight, navigating to their Trainer Card, and seeing their Pokedex progress. Here are some of the features Mathew used to make his app a reality.

- [Timeline](https://developer.repebble.com/guides/pebble-timeline.md) to send pins to the user 
- [Persistent Storage](https://developer.repebble.com/docs/c/Foundation/Storage.md "Storage") to store game information and status
- [Paint.NET plugin](https://www.dropbox.com/s/qk9n3hrbiybh8k3/ConvertTo6Bit.dll?dl=0) to re-color Pokemon sprites.

Below, Mathew tells us a bit about his background.

### Q&A with Mathew

**What is your previous experience with Pebble development?**

I actually started tinkering with the Pebble SDK about a year and a half ago - right after I ordered my Pebble Steel, I fired up CloudPebble and started working my way through tutorials. I finished my first watchface before my Steel even arrived. It didn't work at first, of course, but I was able to fix things quickly once I had hardware to test on.

It's been a lot of fun developing for this platform. Every time a new feature comes out (which is often!), I try to build a simple watchface or app that utilizes it. That way, I have my own sample code to refer back to when I work on something bigger. It makes impulsive projects much easier, perhaps too easy! I also really like the simplicity of the screen resolution and color palette, since it makes development more accessible to those without years of experience in design or coding.

**What is the backstory behind the Pokedex Challenge?**

I've been a huge Pokemon fan since I played the original Blue version on a translucent purple Gameboy Color back in the day :P I actually worked on a game with my college roommate that turned our campus into its own Pokemon world, complete with Professors/Gym Leaders and pixelated school buildings. Pokemon-style games are such a simple but popular concept; it makes developing your own little indie game easier if you can re-use content and gameplay mechanics that have been proven time and again to work well.

I've wanted to make a Pokemon related game for Pebble for a while now, but had a hard time restricting what I wanted to do into a game appropriate for the platform. Even this timeline-based concept started out too over the top as something I could never realistically do (kudos to Yuriy Galanter for entertaining the idea of collaborating with me on it, as ludicrously difficult as it would have been). Eventually, I was able to whittle the idea down into what I felt was the core experience, and built that. Not only did that mean I actually finished the game, but I think it came out much better too.

I think things really clicked into place when I saw a notification based game for another platform called Lifeline. It was simple, it was passive, and it was really well done. It validated the idea of a passive but addicting gameplay experience. The idea of turning a standard Pokedex app into a passive game (waiting and responding to random events throughout the day rather than actively playing) appealed to me immediately.

**Could you talk about the creation of Pokedex Challenge?**

I was fortunate in that there were already several great Pokedex apps for SDK 2.0, so I didn't have to build everything from scratch. Once I forked the popular "Pokedex Kanto" app, the game development was really broken down into three phases. The first was building the basic JavaScript functionality to prove the game as a concept. This is where I had a lot of fun playing around with different ways of interacting with timeline pins (and which pin icons to use! I eventually settled on the Snapchat ghost as the closest one to a "monster" icon from the original games).

Next was content creation. I went through and downloaded each sprite from Bulbapedia, then converted them all to 64 color palettes using a nifty plugin I wrote for Paint.NET. I also pulled data on type and species info, which form the coloring and text of each pin, respectively. The last phase of development was adding some simple but cool UI features like animated transitions and the trainer card, and testing/debugging. LOTS of testing/debugging :) Passive gameplay is great, but it was a new concept to me and one that required more patience than usual to properly test. "Cheating" in the sense that I increased pin frequency to a Pokemon every few seconds rather than every few hours helped, but required more constant attention than testing a minor feature in active gameplay would have.

**Did you face any significant challenges? If so, would you like to expand upon them?**

The game concept wasn't that technically difficult, but the timeline API is still very new and so there aren't a ton of great example apps - it was a lot of "learn as you go" development for me. I'm actually hoping to make the timeline-related code open-source at some point, so others don't have to go through the same learning curve.

I also had some crucial help from the Pebble dev community - Gregoire Sage helped me with a persistent storage issue I couldn't have solved on my own (bitwise anything is above my pay grade), valorin caught a critical bug that was preventing some Android users from seeing pins (his experience from making timeline Tag was really valuable as a resource), and of course there's the many people who helped beta test and made it possible for me to catch simple mistakes in my code much faster.

**What was your favorite part about making the app?**

I really enjoyed pretty much all of the development process, barring a few frustrating moments here and there. If I had to pick a favorite moment, I'd say it was after my first successful run through of the full game. I caught the final Pokemon, received all the right end-of-game notifications, then kind of just sat back and was like, "woah, it's a real game now".

**Any other projects that you'd like to talk about?**

At this point, I'm actually taking a long overdue break from coding (even hobbies can be stressful if you overdo them!). I'll respond to bugs and make necessary updates still, and am definitely keeping an eye out to see who makes it onto the Pokedex Challenge Leaderboards, but for now I'm content to sit back and see what amazing games and apps other devs come up with.

**Anything else you’d like to tell us?**

Just how grateful I am to be part of this developer community! Pebble and the community do a great job making the platform feel accessible to those with little or no programming or design experience, and as a result you see a lot of great ideas come from people who might otherwise be too intimidated to dive in. It's been a blast.

![](https://developer.repebble.com/assets/images/blog/mathewreiss.png)

### 1 More Month!

Time is running out! Make sure you don't miss out on [awesome prizes and swag](https://developer.repebble.com/blog/2015/04/14/the-timeline-challenge-is-live.md#whats-in-it-for-you). Check out our past winners below to get inspired, and then get ready to **#makeawesomehappen**!

### Past Winners

- Week 1: [Battery+](https://developer.repebble.com/blog/2015/05/08/timeline-challenge-week-1.md)
- Week 2: [FitCat](https://developer.repebble.com/blog/2015/05/17/timeline-challenge-week-two.md)
- Week 3: [Leaf](https://developer.repebble.com/blog/2015/05/22/timeline-challenge-week-three.md)
- Week 4: [Pushbutton](https://developer.repebble.com/blog/2015/05/29/timeline-challenge-week-four.md)
- Week 5: [Flights](https://developer.repebble.com/blog/2015/06/05/timeline-challenge-week-five.md)
- Week 6: [Meetup](https://developer.repebble.com/blog/2015/06/12/timeline-challenge-week-six.md)
- Week 7: [Greeney's Run](https://developer.repebble.com/blog/2015/06/18/timeline-challenge-week-seven.md)

* * *


---


---

# Pebble Timeline Challenge Week 7 Winner - Greeney's Run!

Source: https://developer.repebble.com/blog/2015/06/18/timeline-challenge-week-seven/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 18 June 2015
- [Niharika Bedekar](https://developer.repebble.com/blog/authors/niharika/)
- [Timeline](https://developer.repebble.com/blog/tags/timeline/)
- [Comments](https://developer.repebble.com/blog/2015/06/18/timeline-challenge-week-seven.md#comments)

![](https://developer.repebble.com/assets/images/blog/greeneys_collage.png)

As the summer begins, we're all feeling the urge to relax a bit. With the 7th winner of the Pebble Timeline Challenge, [Greeney's Run](https://apps.getpebble.com/en_US/application/554f9adb4e604b9ed3000071), you can take a break by playing this colorful, exciting game! Rack up points while traveling through meadows, beaches, and more.

Greeney's Run was created by Thomas Neff, an Austrian developer. Thomas' attention to detail is plainly visible in the game's features: there are over 17 different segments used to generate new levels, 3 backgrounds (daytime, evening, and night), and the ability to resume the game after reopening the app. Here are some resources he used to make those features a reality.

- [Graphics API](https://developer.repebble.com/docs/c/Graphics.md "Graphics") to draw bitmaps
- [Timer API](https://developer.repebble.com/docs/c/Foundation/Timer.md "Timer") to configure the main game loop to run at 30 FPS 
- [Persistant Storage API](https://developer.repebble.com/docs/c/Foundation/Storage.md "Storage") to store the game state upon exiting as well as the all time high score
- [Resource API](https://developer.repebble.com/docs/c/Foundation/Resources.md "Resources") to store the game segments 

Below, Thomas tells us a bit about his background.

### Q&A with Thomas

**Tell us about your experience with Pebble development.**

My first experience with Pebble Development was actually Greeney’s Run! Being my first Pebble app, I first spent a lot of time doing small little demos and experimenting with the Pebble APIs. It was a huge help that every API was well documented and I managed to get prototypes running pretty quickly. I was also really surprised by how easy it is to actually publish an app to the Pebble store! Integration of both Pebble Time and the original Pebble was also very easy. A huge part of my Pebble Development experience was [CloudPebble](https://cloudpebble.repebble.com/). While I had a development environment running using Ubuntu/Linux on my Laptop, it was really nice to use CloudPebble as a platform independent development tool for both my Desktop PC and my Laptop.

**Why Greeney's Run?**

I’ve been developing platforms as a hobby for about 9 years now. The first game I ever made was a pretty bad and inefficiently programmed platformer using ActionScript and Flash. Since then, there have been multiple iterations of platform games I made, and every time it was a new experience for me, because I either tried to improve physics code, or just tried to tackle a new development platform. My character of choice, the main character of Greeney’s Run, has always been a simple green square. It started as a green square because I didn’t really know how to do animation or proper art for my earlier games, but it grew on me and became somewhat like a signature character for me. Regarding the gameplay of Greeney’s Run, I’ve never done procedural or random generation of any kind in any of my games before, and it was something I really wanted to try out. Since the new Pebble Time has a color display, I decided to give it a shot, and that’s how I started developing Greeney’s Run!

**Could you talk about the development of Greeney's Run a bit?**

As everyone who is new to a development platform would probably do, I started by checking out the tutorials on the Pebble website. Coming from a background in mainly C and C++, I didn’t have a lot of trouble following the tutorials, and I managed to create a simple game rendering loop pretty quickly. From there, I implemented the background scrolling and physics engine, which I basically just ported over from one of my previous projects. My first few days of coding Greeney’s Run went on without many issues, but after I added more graphics and level segments, errors started to occur.

I realized that I completely forgot I’m developing on a Pebble. I was using so much memory, as I was not used to developing on anything other than a PC for a long time. Always keeping this in mind has definitely helped the later process of development.

Developing Greeney’s Run also involved lots of testing. I really wanted the gameplay to feel good and responsive, while providing a fun experience for everyone. I was also investing a lot of time thinking about the random level generation. Since Greeney’s Run is an endless runner type of game, I wanted each run to feel unique and special. For that purpose, I used level segments. These are handcrafted “challenges” which are then presented to the player in a random order. This hit a good compromise for me, I was able to randomly generate the order of level segments, while still providing fun and self-designed level segments.

**What challenges did you face while developing?**

The biggest challenge was definitely to fit everything I needed into memory. The scrolling backgrounds especially need a lot of memory, as they are quite big. Also keeping Greeney, the platform Tiles he can jump off of, as well as level segments in memory all at the same time proved to be quite difficult. I was always at the edge of memory usage for the Pebble Time, and I remember just tinkering with my background images in an image manipulation program for a few hours to save a few hundred bytes of memory. Even some things as the removal of a color or usage of a different dithering algorithm helped a lot. I really wanted to fit everything I designed into the game, and I barely managed to in the end.

**Do you have a favorite moment from the development process?**

My favorite part was developing the feature which allows the game to read the level segments from the flash storage. Since my available memory was pretty much reserved for graphics, I wanted to be able to just keep two level segments in memory at a time. This required me to dynamically load new segments every time needed. Before that, I was simple using static arrays to represent the level segments in code. While still a bit cumbersome, they allowed for human-readable editing of levels. After I switched the system to use level segments from the flash storage, and therefore binary data, I also wrote a little level segment editor in C# in order to have a visual tool to create my level segments with. It was really fun to see the level editor working in conjunction with Greeney’s Run after it was finished!

I was also pretty exciting for me to work on some artwork again, as I have not done that for quite a while!

**Any other projects that you'd like to talk about?**

I don’t have any ideas at the moment and University is also keeping me pretty occupied currently. The Pebble development experience definitely had a positive influence on me though, and if I ever happen to stumble upon a cool idea, there is always the possibility for it to reach the Pebble!

**Any words of wisdom for the Pebble Dev Community?**

I’d like to encourage more hobby game developers to try out Pebble Development! I’d love to see awesome new games come out, especially for the Pebble Time.

![](https://developer.repebble.com/assets/images/blog/thomas_neff.png)

### Five Weeks to Go!

Now that the Pebble Timeline Challenge is more than half over, there's no time like the present to begin developing! Check out our [guides](https://developer.repebble.com/guides.md), [documentation](https://developer.repebble.com/docs.md), and [examples](https://developer.repebble.com/examples.md) to **#makeawesomehappen**!

### Past Winners

- Week 1: [Battery+](https://developer.repebble.com/blog/2015/05/08/timeline-challenge-week-1.md)
- Week 2: [FitCat](https://developer.repebble.com/blog/2015/05/17/timeline-challenge-week-two.md)
- Week 3: [Leaf](https://developer.repebble.com/blog/2015/05/22/timeline-challenge-week-three.md)
- Week 4: [Pushbutton](https://developer.repebble.com/blog/2015/05/29/timeline-challenge-week-four.md)
- Week 5: [Flights](https://developer.repebble.com/blog/2015/06/05/timeline-challenge-week-five.md)
- Week 6: [Meetup](https://developer.repebble.com/blog/2015/06/12/timeline-challenge-week-six.md)

* * *


---


---

# Pebble Timeline Challenge Week 6 Winner - Meetup!

Source: https://developer.repebble.com/blog/2015/06/12/timeline-challenge-week-six/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 12 June 2015
- [Niharika Bedekar](https://developer.repebble.com/blog/authors/niharika/)
- [Timeline](https://developer.repebble.com/blog/tags/timeline/)
- [Comments](https://developer.repebble.com/blog/2015/06/12/timeline-challenge-week-six.md#comments)

We've recently formed our 21st [Meetup group](http://pebble.meetup.com/), and are so excited that Pebblers around the world are meeting, sharing ideas, and making awesome happen! Now, with the 6th winner of the Pebble Timeline Challenge, you can keep track of the Pebble Meetup group as well as other local groups. View nearby Meetups and get event specific information such as the location and time: all in one informative timeline pin!

![](https://developer.repebble.com/assets/other/meetup.gif)

Meetup's creator, Matt Langlois, is one of our most active developers, and has definitely made his mark on the Pebble community! With his contributions to Pebble.js, active participation in the Pebble Slack room, and organization of [Pebble hackathons](http://www.meetup.com/PebbleOTT/events/222726467/), he has proved that is he an extremely loyal developer. Here are some of the many features he used to create Meetup.

- The [Pebble C SDK](https://developer.repebble.com/sdk.md)
- [PebbleKit JS](https://developer.repebble.com/docs/pebblekit-js.md) to communicate with timeline
- [Timeline API](https://developer.repebble.com/guides/pebble-timeline.md) to design the UI
- [PHPebbleTimeline](https://github.com/fletchto99/PHPebbleTimeline) to send events to the timeline from the server side 
- [Meetup API](http://www.meetup.com/meetup_api/) Node.js API to communicate with Meetup's open events stream
- A custom designed PHP backend to communicate with the watch

Read on to learn about Matt's story!

### Q&A with Matt

**Tell us a bit about your experience as a Pebble developer.**

Developing for the Pebble has been nothing less than an awesome experience! I got my red Pebble original as a Christmas present last year and as soon as I got it I wanted to start developing for the platform. Over the summer I started working on my first app, [uOttawa Card Manager](https://apps.getpebble.com/en_US/application/5468365c32e2d70d26000095), which would allow me to view my meal plan balance at the uOttawa. Unfortunately, at the time I did not know how to code in C so I went for their Pebble.js option instead and in a few hours I had myself a working app. I was quite pleased with the system to publish my app: I submitted it to the app store and within a few minutes I was able to share it with my friend who also had a Pebble. For a few months I was a lurker on the Pebble IRC channel but then the Pebble Slack community was introduced, allowing me to easily communicate with other developers and Pebble engineers.

**What motivated Meetup?**

A few months after the creation of my first Pebble app, an Ottawa Pebble Meetup group appeared. This gave me the idea to make Meetup. It started out quite simple, only listing the upcoming events for the group in Ottawa. I showed off this concept at our first Meetup and I received plenty of feedback and suggestions to improve it. After many late nights (one of which I accidentally committed my Meetup API key to github during, whoops!) the Meetup 1.0 was born. This first version contained the few core features that were required to make my app universal.

**Tell us about the creation of Meetup.**

Making Meetup as versatile as it is today was no easy task, but I wasn't about to let any challenges get in my way. I started off creating the second iteration, the one which was submitted to the Pebble Timeline Challenge, by writing a complex server backend in PHP to manage all of the various tasks. This API now runs all of the functionality the app offers today, from searching for a pebble event to looking for the nearest Photography group. All requests run through the API and get sent back to the watch in a clean format which can then be easily displayed.

Introducing timeline functionality had its own set of hurdles because I needed to implement a way to send the user timeline pins if they have subscribed to a group. I achieved this through the creation of a Node script which maintains constant communication with Meetup.com and my Pin API, so when a new event is pushed I check which users are subscribed to the specific group or have already pinned it to their timeline, and then send it to their watches.

During the creation of the timeline aspect I created PHPebbleTimeline which allows developers to easily access the timeline API through PHP. The final step, and hurdle, to meetup was to introduce colors. Unfortunately at the time of creation, Pebble.js didn't support colors and I didn't want to bug Meiguro with another feature requst for Pebble.js. So instead I forked it on GitHub and learned a bit of C to implement the color support in menus, which now exists in Pebble.js. It was a great learning experience, even though it didn't require too many changes.

**What were some of the challenges you faced while developing?**

The biggest hurdle in the creation of Meetup was finding time to improve upon the original app. I had so many ideas to add to the app, but it was the middle of exams so I had to put development on hold for a few weeks. As soon as exams finished I worked for about a week implementing timeline support so I could have it tested on real Pebble time instead of the emulator. It wasn't perfect when I had Cherie testing it at our Meetup, but basic event pins were working! I was quite pleased with the progress I made in the few months I had to work on the app. Now Meetup supports a wide range of features, including searching for non-pebble groups and events.

**Do you have a favorite moment from when you were developing?**

The best part about developing this app is that I have been able to explore multiple programming languages while still making something useful. Most of my life, and all of my school career I have been programming in Java. Through the creation of Meetup I have been able to use NodeJS, MySQL, PHP, Javascript and have them all interact with each other to create a simple yet functional app. Ultimately I hope to further expand my knowledge and write Meetup in Pebble's native language, C.

**Are you working on any other projects that you'd like to talk about?**

Other than improving my most recent app, [Devboard](https://apps.getpebble.com/en_US/application/556bbaf730850a5fab000089), I don't really have too many ideas for future apps. I'll be keeping an eye out on the Reddit page to see if anyone has any requests and probably just focus on improving the ones I've got out already. I'm also hoping to contribute more time to improving Pebble.js.

**Any advice for other Pebble developers?**

I'd like to encourage other developers not to give up. I was planning on stopping creation of Meetup but in the long run it's paid off. I'm glad so many people seem to enjoy the app! If you're ever looking for some development help you can find me along with many other developers in the Slack group!

![](https://developer.repebble.com/assets/images/blog/mattlanglois.png)

### Six Weeks to Go!

Itching to become a Pebble developer? It's easy! Fire up [CloudPebble](https://cloudpebble.net/), join our amazing online community, and #makeawesomehappen. Keep submitting your work to the Pebble Timeline Challenge: we have 6 more weeks of awesome prizes, swag, and opportunities!

### Past Winners

- Week 1: [Battery+](https://developer.repebble.com/blog/2015/05/08/timeline-challenge-week-1.md)
- Week 2: [FitCat](https://developer.repebble.com/blog/2015/05/17/timeline-challenge-week-two.md)
- Week 3: [Leaf](https://developer.repebble.com/blog/2015/05/22/timeline-challenge-week-three.md)
- Week 4: [Pushbutton](https://developer.repebble.com/blog/2015/05/29/timeline-challenge-week-four.md)
- Week 5: [Flights](https://developer.repebble.com/blog/2015/06/05/timeline-challenge-week-five.md)

* * *


---


---

# Pebble Timeline Challenge Week 5 Winner - Flights

Source: https://developer.repebble.com/blog/2015/06/05/timeline-challenge-week-five/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 05 June 2015
- [Niharika Bedekar](https://developer.repebble.com/blog/authors/niharika/)
- [Timeline](https://developer.repebble.com/blog/tags/timeline/)
- [Comments](https://developer.repebble.com/blog/2015/06/05/timeline-challenge-week-five.md#comments)

![](https://developer.repebble.com/assets/images/blog/flightsbanner.png)

We've all been there at some point: you've just sprinted through the airport, rushed through security, and ended up breathless at your gate just to find out that your flight has been delayed for two hours. Well, with [Flights](https://apps.getpebble.com/en_US/application/555a8efcae067d58f800004d) on your wrist, you'll never miss another flight notification again!

Get real time notifications about your flight status right on your wrist: just last week, one of us from Team Pebble enjoyed live updates about a delayed flight. Flights informs you of delays, terminal and gate numbers, baggage claim location, local arrival time, and much more! After you connect the app with [TripIt](https://www.tripit.com/) or add your individual flights manually, sit back and let the app figure out the details for you.

Ronny Carr devoted his last few weeks to this app, and was able to use a variety of Pebble features and external APIs in his application.

- The [Pebble C SDK](https://developer.repebble.com/sdk.md)
- [PebbleKit JS](https://developer.repebble.com/docs/pebblekit-js.md) for timeline integration
- [Animations](https://developer.repebble.com/guides/graphics-and-animations/animations.md) 
- [Persistent storage](https://developer.repebble.com/guides/events-and-services/persistent-storage.md) for instant launches
- [Timeline app Launch Reason](https://developer.repebble.com/docs/c/Foundation/Launch_Reason.md#APP_LAUNCH_TIMELINE_ACTION "APP\_LAUNCH\_TIMELINE\_ACTION") 
- The [Kayak](http://www.kayak.com/) API

Below, Ronny tells us a little bit about himself, and why he decided to join the Pebble developer community.

### Q&A with Ronny

**Why did you decide to become a Pebble developer?**

I bought my first Pebble just this past November, opted for the Steel. Immediately fell in love with every aspect of the experience. It’s hard to ignore the lively developer community that surrounds the Pebble. As a developer myself, the interest was pretty high in creating my own watch face. Selenia was my first go at programming in C, and to my delight, a success! After that, I had the confidence to start working on an app to keep tabs on the status of my SmartThings controlled apartment. Dwelling came to fruition within a couple of days and only fueled the development fire further. Flights was started the next day.

**Why Flights?**

I wanted to take full advantage of the timeline with my next app. Honestly, I had looked through the list of timeline icons about 100 times and the cute little airplane kept jumping out at me. I knew this was one of the most obvious uses of the timeline, and really wanted to bring it to life. I love traveling and I love data, win win.

**Could you tell us a little bit about the creation of Flights?**

Flights has been a focus for a couple of weeks now. A few all nighters, and maybe an hour or two at the office ;). At first the challenge was finding a data source, basically two exist and they are not free. A major focus from the beginning was to limit the API hits as much as possible by storing the flight data and updating it on a schedule. I worked on one small aspect at a time, nothing was connected and certainly didn’t work. Slowly connecting the pieces together and building out the data was the most involved portion. With only a limited idea of what I wanted out of the app, most decisions were made while coding. Every corner rounded pretty much led to another "oh yeah, that" kind of moment. The most rewarding point during development was the first time I sent a pin to my timeline with real flight data. I couldn’t stop smiling.

**What were some of the challenges you faced during the development process?**

Developing Flights was, a challenge to say the least. One of the biggest differences in personal projects and work projects, there’s no team of 10+ people working on all the different aspects of development. As a developer it’s sometimes hard to stand back and see the larger picture of a project, which is why we are handed PSDs and specs.

**Is there anything else you’d like to share?**

I’ve continued making improvements to Flights with no plans to stop. I’ve got a few great things in the works and am excited to get them out for everyone to enjoy. A full Flights app is also planned, and is in early development. With a great set of tools, an amazing community, and incredible support, I can only look forward to my next project for the Pebble.

### Seven Weeks Left!

With a little under 2 months left in the challenge, we encourage you to dive right in. Take a look at our previous winners below, fire up [CloudPebble](https://cloudpebble.repebble.com/), and show us what you've got! We've got a fabulous set of prizes waiting for you: don't miss out!

### Past Winners

- Week 1: [Battery+](https://developer.repebble.com/blog/2015/05/08/timeline-challenge-week-1.md)
- Week 2: [FitCat](https://developer.repebble.com/blog/2015/05/17/timeline-challenge-week-two.md)
- Week 3: [Leaf](https://developer.repebble.com/blog/2015/05/22/timeline-challenge-week-three.md)
- Week 4: [Pushbutton](https://developer.repebble.com/blog/2015/05/29/timeline-challenge-week-four.md)

* * *


---


---

# Pebble Timeline Challenge Week 4 Winner - Pushbutton

Source: https://developer.repebble.com/blog/2015/05/29/timeline-challenge-week-four/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 29 May 2015
- [Niharika Bedekar](https://developer.repebble.com/blog/authors/niharika/)
- [Timeline](https://developer.repebble.com/blog/tags/timeline/)
- [Comments](https://developer.repebble.com/blog/2015/05/29/timeline-challenge-week-four.md#comments)

![](https://developer.repebble.com/assets/images/blog/pushbuttonbanner.png)

The core goal of [IFTTT](https://ifttt.com/) (If This, Then That) is to use the Internet to simplify your life, and there is no better device to help with that goal than your Pebble! [Pushbutton](https://apps.getpebble.com/en_US/application/556111e92ff3b5887c000122), the 4th winner of the Pebble Timeline Challenge, works with any IFTTT Do Button action to help you create shortcuts for your daily life.

**Notice**  

_Update 9th June 2015_

The Pushbutton app is unfortunately no longer available in the Pebble appstore.

The options are truly endless: you can set up daily weather reports, create a way to find your lost phone, put a notification on your timeline everytime a stock increases, etc. One of our [developers](https://twitter.com/YGalanter/status/603339339658035200) already created a hack to use his Pebble and the IFTTT Gmail channel to make a personal voice note taker.

![](https://developer.repebble.com/assets/images/blog/dobutton_options.png)

Pushbutton was the brainchild of Collin Fair, a Canadian developer and current University of Waterloo student. Here are some of the Pebble features and external resources he used while developing the app.

- [PebbleKit JS](https://developer.repebble.com/docs/pebblekit-js.md) for IFTTT API magic, timeline setup, geolocation
- [Flask](http://flask.pocoo.org/) server for login page, timeline schedule management & pin pushing
- [Animations](https://developer.repebble.com/guides/graphics-and-animations/animations.md) 
- [Persistent storage](https://developer.repebble.com/guides/events-and-services/persistent-storage.md) for instant launches
- [Basalt Compatible PNG](https://developer.repebble.com/docs/c/Foundation/Resources/File_Formats/PNG8_File_Format.md) support for channel icons
- [Timeline app launch\_args](https://developer.repebble.com/docs/c/Foundation/Launch_Reason.md#APP_LAUNCH_TIMELINE_ACTION "APP\_LAUNCH\_TIMELINE\_ACTION") for one-click action triggering

Read on for a look into Collin's history as a Pebble Developer!

### Q&A with Collin

**Do you have a background as a Pebble developer?**

Strangely enough, my first experience developing for Pebble was during an internship on the firmware team - I was working behind the scenes on PebbleOS before I had written my first app! But, it wasn't long till I was drawn in. By far, my favourite part of developing for Pebble is pushing the limits of the platform, digging into the internals of the SDK and OS to create the perfect experience.

**What inspired you to develop Pushbutton?**

I'm a big fan of the idea of IFTTT - not to steal their marketing line, but it unlocks the true power of the Internet, no programming required. Having that power on your wrist just makes sense. Many actions are things that people do every day, like emailing someone that they're on their way home: a perfect use for the new timeline. And, as people might know, IFTTT support was promised in the original Kickstarter back in 2012 - so I thought it was about time that promise was fulfilled.

**Could you tell us a little bit about the creation of Pushbutton?**

The original design placed a much bigger emphasis on the icon of each action - after all, why waste that colour screen on boring text? But this ran into issues: downloading the large icons over AppMessage, even using the new Basalt PNG support, wasn't particularly fast. Furthermore, Pebble UX is all about "glanceability" (if that's a word), and if you had more than one SMS or GMail action you'd be stuck squinting at the tiny text below the uselessly large icon. So, I took advantage of the new colour screen to make the action name front and centre, still backed by the familiar Twitter blue or Evernote green, solving both problems at once.

Of course, since its release I've had many great suggestions to improve the app further, so I'm sure I'll keep tweaking things. It's great to see the clever ideas people have come up with using the app in the first five days alone!

**Any favorite moments while making the app?**

It's a small thing, but the first time I hit the button on my Pebble and saw something actually happen via IFTTT. It wasn't until quite late in development that I hooked up the real button-pushing magic, so seeing the final piece fall into place was very satisfying.

**Did you face any significant challenges during the development process?**

The Pebble C SDK does a good job of hiding the trickier parts of embedded development, but there are still rough edges to be found. For instance, complicated animations can slow down AppMessage transmission - so I had to be careful that I wasn't sacrificing an efficient user experience for superficial (if cool-looking) animations.

**Is there anything else you’d like to share?**

I'm looking forward to see how everyone else puts the timeline to work - it's completely changed how I think about my Pebble.

![](https://developer.repebble.com/assets/images/blog/collinfair-pushbutton.png)

### Two Months to Go!

Developers, you have 8 weeks left to secure your spot at the Developer Retreat! Don't give up this chance to win awesome prizes and meet the Pebble team.

If you're still stuck about what to make, check our some of our [examples](https://developer.repebble.com/examples.md) and explore our [timeline guides](https://developer.repebble.com/guides/pebble-timeline.md) to give you that first burst of inspiration.

We're so excited for you to #makeawesomehappen!

### Past Winners

- Week 1: [Battery+](https://developer.repebble.com/blog/2015/05/08/timeline-challenge-week-1.md)
- Week 2: [FitCat](https://developer.repebble.com/blog/2015/05/17/timeline-challenge-week-two.md)
- Week 3: [Leaf](https://developer.repebble.com/blog/2015/05/22/timeline-challenge-week-three.md)

* * *


---


---

# Pebble Timeline Challenge Week 3 Winner - Leaf

Source: https://developer.repebble.com/blog/2015/05/22/timeline-challenge-week-three/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 22 May 2015
- [Niharika Bedekar](https://developer.repebble.com/blog/authors/niharika/)
- [Timeline](https://developer.repebble.com/blog/tags/timeline/)
- [Comments](https://developer.repebble.com/blog/2015/05/22/timeline-challenge-week-three.md#comments)

![](https://developer.repebble.com/assets/images/blog/leafbanner.png)

With the rise of the Internet of Things (IoT), the number IoT products has increased almost exponentially. Slowly, connections between these devices are also being forged. [Leaf](https://apps.getpebble.com/en_US/application/52ccd42551a80d792600002c), the 3rd winner of the Pebble Timeline Challenge, falls into this latter category: the application allows your Pebble to act as a remote control for your [Nest](https://nest.com/thermostat/life-with-nest-thermostat/) thermostat from anywhere in the world!

Want to come back to a toasty house after a winter vacation? Just bump up the temperature a few degrees while on your drive back from the airport. Are your kids a little too hot at home during the summer? Surreptitiously lower the temperature from your wrist while in a meeting. The Leaf application on your Pebble integrates with the Nest thermostat to allow you to adjust the temperature and manage away, fan, and operating modes.

![](https://developer.repebble.com/assets/other/leafgif.gif)

Chris Nucci, a Florida based software engineer, was the mastermind behind this application, and his attention to detail made this app excel. Here are some of the features he used while developing the app.

- The [Pebble C SDK](https://developer.repebble.com/sdk.md)
- [PebbleKit JS](https://developer.repebble.com/docs/pebblekit-js.md)
- [Internationalization](https://developer.repebble.com/docs/c/Foundation/Internationalization.md "Internationalization")
- [Logging](https://developer.repebble.com/docs/c/Foundation/Logging.md "Logging"), [Clicks](https://developer.repebble.com/docs/c/User_Interface/Clicks.md "Clicks"), [Vibes](https://developer.repebble.com/docs/c/User_Interface/Vibes.md "Vibes"), [Timer](https://developer.repebble.com/docs/c/Foundation/Timer.md "Timer"), [Animations](https://developer.repebble.com/guides/graphics-and-animations/animations.md), [Graphics](https://developer.repebble.com/guides/graphics-and-animations.md) and many other APIs!

Chris shared his story with us: read on to learn about his experiences with Pebble development.

### Q&A with Chris

**Could you tell us a bit with your experience as a Pebble developer?**

I’m a total believer in the open platform model. I feel that it benefits both the platform and user base more than a closed platform ever could. Pebble has it nailed in all aspects: the SDK, documentation, CloudPebble, forums, community libraries and resources, beta programs, and last but not least, the close, personal support of their developers.

**What spurred you to create Leaf?**

I like to joke that I write software to enable me to be lazy. While that doesn’t exactly hold up since I probably only save a few milliseconds of my life for every hour I spend developing, the Leaf app is the ultimate example of this. In a nutshell, not only did I not want to have to get up from the couch to adjust the thermostat, I didn’t even want to sit up to reach for my phone on the coffee table. So, it seemed like the Pebble was the perfect place for it.

I wasn’t the first to come up with this idea though. There was an early version written with version 1 of the SDK, but it required an iOS companion app. When SDK 2 came out and included the JavaScript framework, I knew I could make a more universal version.

This is actually my first Pebble app. I skipped the obligatory “hello world” and went straight for it!

**Could you tell us a little bit about the development of Leaf?**

The initial versions of Leaf were available before the official Nest API was released, so it actually used an API that someone else reverse-engineered to access data and control the thermostats. It eventually worked alright, but it initially took a lot of trial and error to figure out the correct commands to send.

Things really went into high gear once the official API came out and Thomas Sarlandie contacted me to help foster a relationship directly with Nest. I switched to using OAuth2 and a Firebase JS client to handle communication with Nest and redesigned the UI for the third time to be compliant with Nest’s design guidelines.

**What was your favorite part about making the app?**

My favorite part was and still is finding new features to add. I love looking at APIs, imagining the possibilities, and bringing them to life. It’s all worth it when I get the random email from a user stating how much he or she likes the app.

**Were there any significant challenges you faced?**

Generally, the most difficult thing is managing memory and being efficient with data, but I enjoy that challenge. When the app closes and the log window says there are 12 bytes left allocated, you can be sure I’m diving back in to find them.

**Are you working on any other projects that you'd like to talk about?**

I’m currently working on adding Nest Protect support to Leaf and that should be ready by the time everyone starts getting their Pebble Times. Also, I’ve started working on another home automation app for the SmartThings platform.

Maybe I’ll save some more milliseconds!

**Anything else you’d like to tell us?**

Just thank you, Pebble! And thanks to the other developers out there doing amazing things that we get to take advantage of!

![](https://developer.repebble.com/assets/images/blog/chrisnucci-leaf.png)

### 9 More Weeks!

With over two months left in the challenge, there is still plenty of time to participate! If you already have an idea, open up [CloudPebble](https://cloudpebble.repebble.com/) and have some fun. If you don't know what to work on yet, don't worry! Browse our [timeline guide](https://developer.repebble.com/guides/pebble-timeline.md), check out the [examples](https://developer.repebble.com/examples.md), and have fun exploring.

As always, if you have any questions, use our [contact form](https://developer.repebble.com/contact.md) to get in touch with us.

### Past Winners

- Week 1: [Battery+](https://developer.repebble.com/blog/2015/05/08/timeline-challenge-week-1.md)
- Week 2: [FitCat](https://developer.repebble.com/blog/2015/05/17/timeline-challenge-week-two.md)

* * *


---


---

# Tips and Tricks - Platform-specific C File Set

Source: https://developer.repebble.com/blog/2015/05/19/tips-and-tricks-platform-specific-c-file-sets/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 19 May 2015
- [Chris Lewis](https://developer.repebble.com/blog/authors/chrislewis/)
- [Beautiful Code](https://developer.repebble.com/blog/tags/beautiful-code/)
- [Comments](https://developer.repebble.com/blog/2015/05/19/tips-and-tricks-platform-specific-c-file-sets.md#comments)

In [the last Tips and Tricks blog post](https://developer.repebble.com/blog/2015/05/13/tips-and-tricks-transparent-images.md) we looked at drawing transparent images on both the Aplite and Basalt platforms.

This time around, we will look at a `wscript` modification that can allow you to build a Pebble project when you have two completely separate sets of C source files; one set for Aplite, and another for Basalt.

Note: This technique can be applied only to local SDK projects, where access to `wscript` is available. This means that it cannot be used in CloudPebble projects.

> Update 05/20/15: There was an error in the JS code sample given at the end of this post, which has now been corrected.

## The Preprocessor Approach

In the 3.0 Migration Guide we recommend using preprocessor directives such as `PBL_PLATFORM_APLITE` and `PBL_PLATFORM_BASALT` to mark code to be compiled only on that particular platform. This helps avoid the need to maintain two separate projects for one app, which is especially convenient when migrating a 2.x app to the Basalt platform.

```
#ifdef PBL\_PLATFORM\_APLITE// Aligns under the status barlayer\_set\_frame(s\_layer, GRect(0, 0, 144, 68));#elif PBL\_PLATFORM\_BASALT// Preserve alignment to status bar on Aplitelayer\_set\_frame(s\_layer, GRect(0, STATUS\_BAR\_LAYER\_HEIGHT, 144, 68));#endif
```

This is a good solution for small blocks of conditional code, but some developers may find that complicated conditional code can soon become more `#ifdef...#elif...#endif` than actual code itself!

## The Modified Wscript Approach

In these situations you may find it preferable to use a different approach. Instead of modifying your app code to use preprocessor statements whenever a platform-specific value is needed, you can modify your project's `wscript` file to limit each compilation pass to a certain folder of source files.

By default, you will probably have a project with this file structure:

```
my_project
  resources
    images
      banner~bw.png
      banner~color.png
  src
    main.c
    util.h
    util.c
  appinfo.json
  wscript
```

In this scenario, the `wscript` dictates that _any_ `.c` files found in `src` will be compiled for both platforms.

To use a different set of source files for each platform during compilation, modify the lines with the `**` wildcard (within the `for` loop) to point to a folder within `src` where the platform- specific files are then located:

```
forpinctx.env.TARGET\_PLATFORMS:ctx.set\_env(ctx.all\_envs[p])ctx.set\_group(ctx.env.PLATFORM\_NAME)app\_elf='{}/pebble-app.elf'.format(ctx.env.BUILD\_DIR)# MODIFY THIS LINE!# E.g.: When 'p' == 'aplite', look in 'src/aplite/'ctx.pbl\_program(source=ctx.path.ant\_glob('src/{}/\*\*/\*.c'.format(p)),target=app\_elf)ifbuild\_worker:worker\_elf='{}/pebble-worker.elf'.format(ctx.env.BUILD\_DIR)binaries.append({'platform':p,'app\_elf':app\_elf,'worker\_elf':worker\_elf})# MODIFY THIS LINE!# Also modify this line to look for platform-specific C files in `worker_src`ctx.pbl\_worker(source=ctx.path.ant\_glob('worker\_src/{}/\*\*/\*.c'.format(p)),target=worker\_elf)else:binaries.append({'platform':p,'app\_elf':app\_elf})
```

With this newly modified `wscript`, we must re-organise our `src` folder to match the new search pattern. This allows us to maintain two separate sets of source files, each free of any excessive `#ifdef` pollution.

```
my_project
  resources
    images
      banner~bw.png
      banner~color.png
  src
    aplite
      main.c      
      util.h
      util.c
    basalt
      main.c      
      util.h
      util.c
  appinfo.json
  wscript
```

## Sharing Files Between Platforms

Using the modified wscript approach as shown above still requires any files that are used on both platforms to be included twice: in the respective folder. You may wish to reduce this clutter by moving any platform-agnostic files that both platforms use to a `common` folder inside `src`.

You project might now look like this:

```
my_project
  resources
    images
      banner~bw.png
      banner~color.png
  src
    aplite
      main.c
    basalt
      main.c
    common
      util.h
      util.c
  appinfo.json
  wscript
```

To tell the SDK to look in this extra folder during compilation of each platform, further modify the two lines calling `ctx.pbl_program()` to include the `common` folder in the array of paths passed to [`ant_glob()`](https://waf.io/book/#_general_usage). This is shown in the code snipped below, with unchanged lines ommitted for brevity:

```

---

# Pebble Timeline Challenge Week 2 Winner - FitCat

Source: https://developer.repebble.com/blog/2015/05/17/timeline-challenge-week-two/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 17 May 2015
- [Niharika Bedekar](https://developer.repebble.com/blog/authors/niharika/)
- [Timeline](https://developer.repebble.com/blog/tags/timeline/)
- [Comments](https://developer.repebble.com/blog/2015/05/17/timeline-challenge-week-two.md#comments)

![](https://developer.repebble.com/assets/images/blog/fitcatbanner.png)

Has anyone been missing their Tamagotchi pet lately? If so, your prayers have been answered! Meet [FitCat](https://apps.getpebble.com/applications/552f63b406bedce1700000bb): the “funniest way to live an active life.”

FitCat is a watchapp that combines fitness tracking and a virtual pet to spur you to lead an active lifestyle. Gnocchi, your pet cat, lives his life the way you do: when you're walking, he's walking, and when you're relaxing, he's relaxing. Being active is rewarded in Gnocchi's world: physical activity earns you money that can then be used to buy gifts and toys for Gnocchi. The healthier your lifestyle is, the happier your pet is!

This watchapp's range of features impressed us immensely, and set this app apart from the rest. For example, there are day and night environments for Gnocchi, a mini game inside the app itself, and different animations for Gnocchi's behavior. If you want to gamify your fitness tracking, you can! You can set a daily step goal, set timeline pins to notify you about your progress, and see your fitness acheivements.

![](https://developer.repebble.com/assets/images/blog/fitcatpicture.png)

FitCat was created by [Paul Bouillon](https://twitter.com/paulkubgames), a French software engineer. Paul utlized a number of Pebble features:

- The [Pebble C SDK](https://developer.repebble.com/sdk.md)
- [PebbleKit JS](https://developer.repebble.com/docs/pebblekit-js.md)
- [Timeline](https://developer.repebble.com/guides/pebble-timeline.md) pins to inform user about daily step acheivements.
- [Background Worker API](https://developer.repebble.com/guides/events-and-services/background-worker.md) for background step counting and opening FitCat when a step goal has been reached.
- The [Persistent Storage API](https://developer.repebble.com/guides/events-and-services/persistent-storage.md) to store the fitness data.
- [Launch Reason](https://developer.repebble.com/docs/c/Foundation/Launch_Reason.md "Launch Reason"), [Clicks](https://developer.repebble.com/docs/c/User_Interface/Clicks.md "Clicks"), [Vibes](https://developer.repebble.com/docs/c/User_Interface/Vibes.md "Vibes"), and many other APIs!

To learn about the creation of FitCat, we interviewed Paul. Read on to learn more!

### Q&A with Paul

**Was this your first experience as a Pebble Developer?**

FitCat is the second app I created as a Pebble Developer. I developed a first app called [Match’em](https://apps.getpebble.com/applications/5433de4b79b9e561ea00002b) when I received my Pebble Steel last year. It is a simple game that I made while learning how to use the Pebble SDK. Then, when the Pebble Time was announced, I got motivated to develop something more ambitious: FitCat.

**Could you tell us a little bit about the story behind FitCat?**

It started after two of my relatives got activity trackers. As I was looking at them I thought it was a really good idea to have a device that tracks your daily activity. I then remembered those small devices with virtual pets I used to love as a kid, and it made me want to create something that could combine both: an activity tracker that would be fun to use. Since everyone loves cats, this is how FitCat came up.

**Could you tell us a bit about the creation of FitCat?**

I wanted to do something that people would enjoy using as much as I would. So at first, there had to be a background activity tracker, and cool environments and things to do for Gnocchi, the cat. But the more I worked on it, the more I wanted to improve it, by adding features such as timeline notifications or day and night variations when the cat is outside… I still have a lot of ideas in mind, be prepared to see cool new features in the next updates!

**What was your favorite part of making the app?**

I really enjoyed developing FitCat. My favorite part about making the app would be when I was working on how to draw the environment and the different animations of the cat. I was really excited when I first saw the cat walking in front of the environment, even if it was on the emulator. When I am developing an app, I find it really cool to see how the thing I originally had in mind turns into on the screen.

**Do you have any other ideas that you're planning on exploring in the future?**

Yes, I do. The only thing I can say right now is that it will be a game that will take full advantage of the Pebble Time’s color screen. I have not begun its development but it should come soon. I also plan to update my first game, Match’em, with new features.

### 10 Weeks to Go

If you're feeling inspired, make your own Pebble project! Get started with our [guides](https://developer.repebble.com/guides.md) and [documentation](https://developer.repebble.com/docs.md) online, and make sure to submit your application to the [Pebble Timeline Challenge](https://developer.repebble.com/blog/2015/04/14/the-timeline-challenge-is-live.md).

We can't wait to see what you create!

### Past Winners

Week 1: [Battery+](https://developer.repebble.com/blog/2015/05/08/timeline-challenge-week-1.md)

* * *


---


---

# Pebble Timeline Challenge Week 1 Winner - Battery+

Source: https://developer.repebble.com/blog/2015/05/08/timeline-challenge-week-1/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 08 May 2015
- [Niharika Bedekar](https://developer.repebble.com/blog/authors/niharika/)
- [Timeline](https://developer.repebble.com/blog/tags/timeline/)
- [Comments](https://developer.repebble.com/blog/2015/05/08/timeline-challenge-week-1.md#comments)

![](https://developer.repebble.com/assets/images/blog/batteryplusbanner.png)

On Monday, we announced the first winner of the Timeline Challenge: [Battery+](https://apps.getpebble.com/applications/55197642d6fa6f2633000092). Battery+ was created by [Eric Phillips](https://twitter.com/ericphillips0), a Pebble developer who many may know for his watch timer, Timer+. Twitter has been abuzz with compliments for Eric, and needless to say, we agree! Battery+ is a useful, beautifully designed app that gathers data to generate intelligent battery life predictions.

When you first open the app, you are met with a detailed tutorial that describes how to use the app, as well as what it can do. Clicking through the lengthy animation can give you details about what the buttons are used for, what kind of data the app tracks, and the different ways you can view the data. If you click through the app, you can get more detailed information, such as the maximum life of your Pebble and how long it has lasted for.

![](https://developer.repebble.com/assets/other/batteryplustutorial.gif)

Once the app begins to track your information, it will begin sending you timeline pins about when the next charge needs to be.

![](https://developer.repebble.com/assets/images/blog/batteryplustimeline.png)

Eric made use of a variety of features to create his app, including the following:

1. The [Pebble C SDK](https://developer.repebble.com/sdk.md)
2. The [Background Worker API](https://developer.repebble.com/guides/events-and-services/background-worker.md) to collect battery data continuously
3. The [Persistent Storage API](https://developer.repebble.com/guides/events-and-services/persistent-storage.md) to store the collected data
4. [Timeline](https://developer.repebble.com/guides/pebble-timeline.md) pins to send "Charge by" data to the user
5. [PebbleKit JS](https://developer.repebble.com/blog/2013/11/21/Using-PebbleKit-JS-Configuration.md#what-now) to store the data on the phone or share on social media
6. [Launch Reason](https://developer.repebble.com/docs/c/Foundation/Launch_Reason.md "Launch Reason"), [Wakeup](https://developer.repebble.com/docs/c/Foundation/Wakeup.md "Wakeup"), [Clicks](https://developer.repebble.com/docs/c/User_Interface/Clicks.md "Clicks"), [Vibes](https://developer.repebble.com/docs/c/User_Interface/Vibes.md "Vibes"), and many other APIs!

The attention to detail that Eric shows in this app is amazing. For example, when you scroll to the end of the graph of your battery life, there is a small animation and vibration that prevents you from going further. Features like these impressed us, as it highlighted the thought Eric put in to ensure that users had a seamless experience with his app.

We talked to Eric to learn more about his journey as a Pebble Developer. Below, he details why he began Pebble development, the process of creating Battery+, and hints at some future projects.

### Q&A with Eric

**Could you tell about your experience as a Pebble developer?**

I love to program, and have always wanted to publish my programs for other people to use. However, most app stores required you to be over eighteen and pay a registration fee. Pebble's openness was very attractive, and I began programming for it soon after receiving my Pebble.

Since then, it has been awesome developing. It is really cool to work with such a small screen, trying to find unique ways to display information, and since Pebble's store is still relatively young, there is so much potential to be able to write a popular app!

**What is the story behind Battery+?**

Battery+ actually came from another app I had previously made, "Battery Leak". The idea behind Battery Leak was to create an app with true background battery tracking, and it worked fine. However, as time progressed and I learned more, I kept thinking of better ways to do things, and new features to add.

This is where Battery+ began. I wanted to remake Battery Leak, but in the process I wanted to have a larger data range (Battery Leak held one week) and I wanted to have intelligent battery life predictions. Rather than looking at your watch and seeing that you have 20% of your battery left, and then trying to figure out if that will make another day, I thought it would be so much better if your watch could just tell you how many days of battery it has left. This worked perfectly with the timeline concept, where I was able to insert a "Charge by" event, complete with a one day remaining alert and some details about the last charge.

**Could you give us a few more details about the creation of Battery+?**

I began Battery+ much like my other apps, just making something I would be happy using. However, after I completed the first version, I posted some screen-shots on social media to get other people's feedback. I was given many great ideas, and the "Stats" screen and ability to view the data on the phone came out of this. Later, I found a few beta testers (thanks!), and their feedback was a tremendous help in making Battery+ more useable.

**What was your favorite part about making the app?**

It's hard to say what my favorite part was... I like optimizing code, and it was a fun challenge to see how efficient I could make it, but I think my favorite part was designing the UI. I love making a nice interface, and then seeing what sorts of little things I can add to make it better. A couple examples of this would be if you zoom too far in or out in the graph, it gives a little "popping" animation and pulses the vibrator, kind of like gear teeth being stripped. Also, in the configuration page, the color theme changes based off what the current battery percentage is.

**Do you have any other app ideas that you're planning on exploring in the future?**

I have a few ideas, and I am always looking for suggestions! Right now, I am working on a sleep/activity tracking app. My goal is to create a simple but beautiful app, more similarto my Timer+ app than to Battery+ (and yes, it will have a "+" in its name).

**Anything else you'd like to tell us?**

I think the timeline challenge is a great idea, and I really look forward to seeing what other people come up with!

![](https://developer.repebble.com/assets/images/blog/eric-phillips.png)

### Future Steps

If you'd like to participate in the timeline challenge, you have 11 more weeks to do so! Check out our [blog](https://developer.repebble.com/blog/2015/04/14/the-timeline-challenge-is-live.md) about the Pebble Timeline Challenge, [FAQ](https://developer.repebble.com/blog/2015/05/07/timeline-challenge-faq.md) about the Timeline Challenge, as well as our [guides](https://developer.repebble.com/guides.md) and [documentation](https://developer.repebble.com/docs.md) to get started with programming for Pebble.

We're so excited for you to #makeawesomehappen!

* * *


---


---

# The Road to Pebble SDK 3.0 in Ten Questions

Source: https://developer.repebble.com/blog/2015/04/03/The-Road-To-Pebble-SDK-3.0-In-Ten-Questions/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 03 April 2015
- [Thomas Sarlandie](https://developer.repebble.com/blog/authors/thomas/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2015/04/03/The-Road-To-Pebble-SDK-3.0-In-Ten-Questions.md#comments)

![](https://developer.repebble.com/assets/images/blog/road30-banner.png)

We launched the first version of our new SDK with support for Pebble Time two days into our Kickstarter campaign. Since then, we have updated it every week, releasing six iterations of our developer preview. Some of these versions included major new features like support for color in the emulator and support for the timeline. Some other features were more subtle, like the new antialiased drawing mode and the updates to the animation system. All these changes together, and a bunch more that you have not seen yet, will form the SDK that you will use to build watchfaces, watchapps and timeline apps for all models of Pebble watches in the coming months.

These updates include lots of changes, and no matter how hard we try to document everything there are a lot of unanswered questions. Some subjects have just not been addressed by the developer previews yet, some need more explaining and as always there are things we just missed in our communication efforts.

In this update, I want to answer publicly the most frequent questions received from the community in the last few weeks. I will cover components that have been released but also those that are still to come so you have the information needed to plan ahead and prepare your apps for the Pebble Time launch.

## What is the “timeline” shown in the Kickstarter video and how can I plug into it?

The timeline is a system-provided app that allows the user to navigate through important events in their near future and their past.

![A glipse at the future (on the timeline)](https://developer.repebble.com/assets/images/blog/road30-timeline.gif)

Apps have a very important role to play in the timeline. All Pebble apps (but not companion apps that use our native PebbleSDK on Android and iOS) can push “pins” to the timeline. From a developer perspective, pins are just a block of JSON which describes the information to show to the user and what layout to use to display the information (generic, calendar, sports or weather). Pins can also include notifications that will be shown to the user when the pin is created or updated on the watch, and reminders that can trigger at a specific time. Finally pins can have actions attached to them. Actions can open a Pebble app with a `uint32` parameter.

You can experiment with pins in CloudPebble’s new “Timeline” tab or with the command line SDK and the `pebble insert-pin` command. For documentation, refer to our [“Understanding Timeline Pins”](https://developer.repebble.com/guides/pebble-timeline/pin-structure.md) guide. Once you have nailed down what you want your pins to look and feel like you can start pushing them via a public HTTP API. This API requires that your app is submitted on the Pebble appstore; that is also how you get your API key to use the timeline API. We have built a [Node.js library](https://github.com/pebble/pebble-api-node) to make this easier and David Moreau has already shared a [PHP library](https://github.com/dav-m85/pebble-api-php/).

We also have a number of examples to help you get started:

- A very simple [timeline hello world](https://github.com/pebble-examples/hello-timeline) that shows how to push a pin every time you press a button in your app 
- A [TV show tracker](https://github.com/pebble-examples/timeline-tv-tracker/) that announces your favorite tv show and lets users click on the pins to increase the number of viewers in realtime.

Get started now with our [Getting started with Timeline post](https://developer.repebble.com/blog/2015/03/20/Getting-Started-With-Timeline.md) or join us at the next [Pebble SF developer meetup](http://www.meetup.com/PebbleSF/) on April 24th where we will do a walkthrough of how to build a timeline app. If you are unable to make it, you can also find this session on our [YouTube channel](https://www.youtube.com/channel/UCFnawAsyEiux7oPWvGPJCJQ).

As a side note, many people have asked us what will happen if their app does not integrate with the timeline. The new Pebble system still includes a main menu in which all the apps will appear and they can be still be launched from there.

## How can I build apps with transitions and animations like the ones shown in the Kickstarter videos?

The user interface in the new OS is full of extremely rich animations, and of course we are not limiting them to the system applications. We want all apps to take advantage of them and to achieve that, we are investing a lot of effort.

An essential part of all the animations is the core graphics framework used to draw shapes, text and images. We have improved it a lot in recent weeks with [much better support for animations](https://developer.repebble.com/guides/graphics-and-animations/animations.md), [anti-aliasing and stroke width](https://developer.repebble.com/guides/graphics-and-animations/drawing-primitives-images-and-text.md), color bitmap handling and a lot of bugfixes and performance improvements.

Upcoming releases of the SDK will add the new UI components that you saw in the Kickstarter video:

- A new MenuLayer with support for color, infinite scrolling (i.e. looping back to the top), and new animations ![The new MenuLayer
>{pebble-screenshot,pebble-screenshot--time-red}](https://developer.repebble.com/assets/images/blog/road30-menulayer.gif)
- A new ActionBar (available this week in developer preview 6!) that is wider, takes the full height of the screen, and includes some new animations. ![The
updated ActionBar
>{pebble-screenshot,pebble-screenshot--time-red}](https://developer.repebble.com/assets/images/blog/road30-actionbar.png)
- An ActionMenuWindow which is a full screen component to select an action in a list. This is the same UI used to select an action on a pin or a notification, and it is available to all apps. ![The new ActionMenuWindow
>{pebble-screenshot,pebble-screenshot--time-red}](https://developer.repebble.com/assets/images/blog/road30-actionmenu.gif)
- A StatusBarLayer that gives you much more control over the status bar, including the ability to animate it and add goodies like a progress indicator and a card counter for the card pattern. ![The new StatusBar
>{pebble-screenshot,pebble-screenshot--time-red}](https://developer.repebble.com/assets/images/blog/road30-statusbar.png)
- Cards are not really a UI Component but more of a standard pattern, seen in the Weather app in the Kickstarter video and we expect that a lot more apps will want to re-use it because it is an extremely efficient way to represent information and looks very good! We will have a full example available to you very soon showing how to build this type of app. ![A preview of the Weather
app and its animations
>{pebble-screenshot,pebble-screenshot--time-red}](https://developer.repebble.com/assets/images/blog/road30-card.gif)

For more information on the design of apps in SDK 3.0, we are putting the finishing touches on a completely new design guide. Stay tuned!

## What is up with the icons on Pebble Time? Can I use these effects in my applications?

A lot of the new design aesthetic is provided by icons, and those icons are not your usual bitmap file. They animate during transitions to give a level of life and personality never seen in any User Interface framework before.

They are vector based animations and we came up with a complete new set of APIs called Pebble Drawing Commands, as well as a new file format (.pdc) to implement them. Compared to bitmap icons they can be automatically animated by the system depending on the context: the same icon can explode on the screen, regroup into a dot or fly through one of the screen edges; all of this in a fraction of the space it would normally take to do such effects with animated PNGs.

We will be providing a large set of icons that you can use in your timeline pins and in your apps. You will also be able to make your own animated icons to play in your app.

## What is really happening when I compile an app today to be compatible with all Pebbles?

With the current version of the Pebble SDK, we compile your apps once with SDK 2.9 for Aplite (Pebble and Pebble Steel) and once with SDK 3.0 for Basalt (Pebble Time and Pebble Time Steel). This means that your apps can have a different look on each platform. This is going to be even more true as we introduce the new UI components in the next few releases.

![Aplite differences](https://developer.repebble.com/assets/images/blog/road30-aplite-differences.png)

However, as soon as we provide official support for Aplite in SDK 3.0, we will start compiling against the same set of APIs and the UI components will have similar sizes, look and behavior.

All the new software features of Pebble Time will be available on the original Pebble, including the timeline, as well as the new UI components, PNG, Pebble Drawing Commands, unlimited apps, AppFaces, etc. Of course features that are hardware-dependent (such as the microphone) will not be supported on Aplite.

We encourage everyone to maintain support for both Aplite and Basalt in their source code. You can easily do it with `#ifdef` calls. If you just want to freeze your Aplite app as it is today and focus on your Basalt app this will be possible too with a new feature in the build process coming in the near future.

## What are AppFaces and when can we use them?

AppFaces are previews of your app that are displayed in the launcher before the user starts your app. To use them, your app will need to support being launched without a UI to update the AppFace.

![AppFaces](https://developer.repebble.com/assets/images/blog/road30-appfaces.png)

AppFaces will not be part of Pebble SDK when we launch Pebble Time. Your apps will just appear with their name until we add this API at a later stage. This also means that your app icons defined in the appinfo.json are not used with the new launcher (but they will still appear on Aplite until 3.0 ships for Aplite).

## When can we start interacting with smartstraps?

We have released a lot of [mechanical and electrical information about smartstraps](https://developer.repebble.com/smartstraps/) but no APIs yet. You will quickly find out that without software support, the smartstrap does not get any power.

We are working hard with our first smartstrap partners to finalize the specifications for this API. If you want to be a part of this discussion, [please make yourself known!](https://developer.repebble.com/contact.md)

## How can I get my hands on Pebble Time? When will users get them?

If you did not order one on Kickstarter you can register on [our website](https://rePebble.com/pebble_time/) to be notified as soon as they are available for normal orders. We will ship every Kickstarter pledge before we start selling them on the Pebble website. If you ordered one through the Kickstarter campaign, we are working hard to get it to you as soon as possible.

As you know if you are a Kickstarter backer, Pebble Time starts shipping in May.

As a developer, you already have access to the emulator. It includes everything you need to work on your app. If you are missing anything, [contact us](https://developer.repebble.com/contact.md). With only about a month left, there is no time to lose!

## What about PebbleKit for iOS and Android? Any improvements?

We decided to focus all our efforts on the new UI framework and the timeline. There are no functional changes to PebbleKit in SDK 3.0. However, all Android apps must be recompiled with the new PebbleKit Android library to be compatible with Pebble Time. If you do not recompile, your app will not work with Pebble Time.

We have lots of plans for PebbleKit in the future and hope to share them with you soon.

If you have suggestions for APIs you’d like to see, please [contact us](https://developer.repebble.com/contact.md)

## Will developers have access to the microphone? What can we do with it?

Absolutely. We will give developers access to our speech-to-text APIs. You will be able to show a UI to start a recording and your app will receive the text spoken by the user. This API is coming soon™ - not in 3.0.

We are considering other APIs such as direct microphone access. Stay tuned for more information on those.

## Can we submit apps for Pebble Time to the Pebble appstore now?

No, you should not. As long as you are using a developer preview SDK, the APIs are non-final and apps built with the developer preview SDK may not work with the final firmware and SDK shipped with Pebble Time.

Once the APIs are stable, we will announce a final SDK and encourage everyone to push applications built with the final SDK to the Pebble appstore.

## Want more answers?

For more questions and answers, such as the future of the `InverterLayer`, information on floating point support or whether Pebble is really powered by unicorns and rainbows, please take a look at this [/r/pebbledevelopers thread](http://www.reddit.com/r/pebbledevelopers/comments/314uvg/what_would_you_like_to_know_about_pebble_sdk_30/).

Much thanks to all the developers who contributed questions to prepare this blog post!

If there is anything else you would like to know, [this thread](http://www.reddit.com/r/pebbledevelopers/comments/314uvg/what_would_you_like_to_know_about_pebble_sdk_30/) is just [one](https://forum.repebble.com) [of the](https://twitter.com/pebbledev) [many ways](https://developer.repebble.com/contact.md) [to get in touch](http://www.meetup.com/pro/pebble/) with us and get answers!

* * *


---


---

# Pebble at Pearl Hacks

Source: https://developer.repebble.com/blog/2015/03/27/Pebble-at-PearlHacks/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 27 March 2015
- [Team Pebble](https://developer.repebble.com/blog/authors/pebble/)
- [#makeawesomehappen](https://developer.repebble.com/blog/tags/makeawesomehappen/)
- [Comments](https://developer.repebble.com/blog/2015/03/27/Pebble-at-PearlHacks.md#comments)

![](https://developer.repebble.com/assets/images/blog/032715-girls.jpg)

Last weekend, we were so excited to watch a new group of Pebble Developers blossom. Pearl Hacks, an all women’s hackathon hosted at the University of North Carolina at Chapel Hill, served as an incubator for a class of young women who are a testament to the diversity of backgrounds represented by the Pebble Developer community.

Were these women seasoned hackers? Nope, 60% of them had never been to a hackathon before, and the majority of the attendees had been programming for less than a year! Regardless of their previous technical experience, they created spectacular projects, and we were so impressed by their practical, useful hacks. When we started our workshop to help first time developers get started with Pebble, we had no idea just how many projects would be created over the course of the weekend! Only 4 people in the room of about 40 people had ever heard of Pebble before but in just 24 hours we had 15 teams create Pebble projects!

[![](https://developer.repebble.com/assets/images/blog/032715-pearlhacks-01_thumb.jpg)](https://developer.repebble.com/assets/images/blog/032715-pearlhacks-01.jpg)[![](https://developer.repebble.com/assets/images/blog/032715-pearlhacks-02_thumb.jpg)](https://developer.repebble.com/assets/images/blog/032715-pearlhacks-02.jpg)

The most outstanding Pebble hack was awarded to [Pebble Pane](http://pearlhacks.challengepost.com/submissions/34726-pebble-pane) a Pebble app that allows you to customize your computer screen for different activities. For example, if you want to be in “coding mode,” pressing the select button on your Pebble signals your computer to run an AppleScript that in turn opens applications (such as Sublime and Spotify) and fits them to predefined window size and locations. We all agreed that this was an app we would personally use, and were so impressed by the group’s ability to overcome multiple challenges during the hacking process.

Our second best Pebble hack is sure to excite our League of Legends fans: [League Streams Watchapp](http://pearlhacks.challengepost.com/submissions/34687-league-streams-watchapp) allows Pebblers to see the top 5 League streamers on Twitch in their vicinity. League Streams was ready for publishing by the Demo Fair, and we’re sure that it will be avidly used as soon as it hits the Pebble appstore.

From the high school students who used our SDK to learn C and wrote an app in under 24 hours, to the Chemical Engineering PhD student who learned JavaScript to integrate her website with her Pebble app, this weekend truly proved that anyone can be an exceptional Pebble Developer. No matter your prior experience, we encourage you to check out our [guides](https://developer.repebble.com/guides.md) and [documentation](https://developer.repebble.com/docs.md) online. Don’t be shy about [asking for help](https://developer.repebble.com/contact.md): we can’t wait to see what you create!

[![](https://developer.repebble.com/assets/images/blog/032715-pearlhacks-03_thumb.jpg)](https://developer.repebble.com/assets/images/blog/032715-pearlhacks-03.jpg)[![](https://developer.repebble.com/assets/images/blog/032715-pearlhacks-04_thumb.jpg)](https://developer.repebble.com/assets/images/blog/032715-pearlhacks-04.jpg)

Pebblers in Los Angeles or the College Park, Maryland area - we’re coming to you very soon! We’ll be at LA Hacks from April 3rd-5th and Bitcamp from April 10th-12th, and we’d love to see you. Stop by our table and come hang out! Check out our [events page](https://developer.repebble.com/community/events.md) for more information about where we’ll be in the upcoming months.

**Have you created an app at a hackathon but haven't submitted it to the appstore yet? We would love for you to show your app to the world! Head over to the [Developer Dashboard](https://dev-portal.getpebble.com/developer) to get started.**

Much love from our team and we'll see you at the [next event](https://developer.repebble.com/community/events.md)!

* * *


---


---

# Pebble Emulator 1/2 - QEMU for Pebble

Source: https://developer.repebble.com/blog/2015/01/30/Development-Of-The-Pebble-Emulator/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 30 January 2015
- Ron Marianetti
- [Down the Rabbit Hole](https://developer.repebble.com/blog/tags/down-the-rabbit-hole/)
- [Comments](https://developer.repebble.com/blog/2015/01/30/Development-Of-The-Pebble-Emulator.md#comments)

This is another in a series of technical articles provided by the members of the Pebble software engineering team. This article describes some recent work done at Pebble to develop a Pebble emulator based on the QEMU project (QEMU, short for Quick EMUlator, is a generic, open source machine emulator and virtualizer).

> This post is part 1 of 2, and covers the development of the Pebble QEMU emulator itself. Read [_Pebble Emulator 2/2 - JavaScript and CloudPebble_](https://developer.repebble.com/blog/2015/01/30/Pebble-Emulator-JavaScript-Simulation.md) for more information on PebbleKit JS emulation and embedding the emulator in CloudPebble.

An early implementation of this emulator was used internally at Pebble over a year ago and was mentioned in a previous article published in April, 2014, [_How Pebble Converted 135,070 Customized Watchfaces for Pebble OS v2.0._](http://appdevelopermagazine.com/1313/2014/4/14/How-Pebble-Converted-135,070-Customized-Watchfaces-For-Pebble-OS-v2.0/) However, it had languished due to lack of attention, and somewhere along the line changes made to the firmware had broke it altogether.

An emulator has many benefits, not only for outside developers but also for the internal team:

- New software can be loaded, executed, and tested much faster on the emulator than on actual hardware.
- It greatly facilitates automated testing, due to the faster speed of execution, convenience, and ease of scripting.
- For internal use, the emulator can be built to run firmware images that wouldn’t fit into the limited memory of the real hardware, enabling engineers to develop and test new features with extra debugging features included.
- Some tasks, like testing localization changes, can be easily performed in parallel by launching a different emulator instance for each language.

[The QEMU open source project](http://wiki.qemu.org/Main_Page) was written by Fabrice Bellard. QEMU is a very flexible and powerful code base capable of emulating a wide variety CPUs, one of which is the ARM Cortex M3 that is inside the STM32F2xx microcontroller used in the Pebble. Building upon the core QEMU project as a base, Andre Beckus created a [fork](http://beckus.github.io/qemu_stm32/) that adds in support for the hardware peripherals of the STM32F1xx series of microcontrollers. Pebble further built upon Andre Beckus’ fork for its emulator and added in support for the STM32F2xx series of microcontrollers as well as the specific hardware components in the Pebble that are outside the microcontroller, like the display and buttons. The result is a full-featured Pebble emulator capable of executing Pebble firmware images and native 3rd party applications.

## Interacting With the Emulator

When you launch the Pebble emulator on a host machine you are presented with a window displaying the contents of the Pebble display. You can interact with it using the arrow keys from the keyboard, which act as the 4 buttons on the Pebble (“back”, “up”, “down”, and “select”). You can also load in and run, unmodified, any third-party watchface or watchapp written for the Pebble.

A huge part of the value of the Emulator is in the additional features it provides for development and testing purposes, like being able to interact with the Pebble through a terminal and debug it using gdb. These capabilities are not even possible with a standard shipping Pebble. Before the emulator, the only way engineers at Pebble could accomplish this was to use custom “big boards”, which are specially built boards that include the standard Pebble components with the addition of a USB port and associated circuitry.

The emulator exposes three socket connections to the outside world. The first, the gdb socket, is built into the base QEMU framework itself and allows one to connect and debug the emulated CPU using gdb. The second, the console socket, is specific to Pebble emulation and is a simple terminal window into which you can see print output and issue commands to the Pebble OS. The third, the qemu channel, is also specific to Pebble emulation and is used for sending Bluetooth traffic and various other hardware sensor information such as the battery level, compass direction, and accelerometer readings.

## The GDB Socket

Built into QEMU is a gdb remote server that listens by default on port 1234 for connections from gdb. This remote server implements most of the basic debugging primitives required by gdb including inspecting memory, setting breakpoints, single-stepping, etc.

A critical aspect to debugging firmware running on the Pebble is the ability to see what each of the threads in the operating system is doing at any time. For this, gdb provides the “info threads” and related commands like “thread apply all backtrace”, etc. In order to gather the information about the threads though, the gdb remote server needs to understand where the thread information is stored in memory by the remote target, which of course is operating system specific.

The built-in gdb remote server implemented by QEMU does not have this knowledge because it is specific to the Pebble. Internally, Pebble uses FreeRTOS for managing threads, mutexes, semaphores, etc. Since the location of this information in memory could easily change in different versions of the Pebble firmware, it did not seem appropriate to incorporate it into QEMU. Instead, we took the approach of creating a proxy process that sits between gdb and the gdb remote server implemented by QEMU. This proxy forwards most generic requests from gdb unmodified to QEMU and returns the responses from QEMU back to gdb. If however it sees a request from gdb that is thread related, it does the handling in the proxy itself. Interpreting the thread command generally involves issuing a series of primitive memory read requests to QEMU to gather the information stored by FreeRTOS. This design ensures that the QEMU code base is isolated from the operating system dependencies of the Pebble firmware that could change from version to version.

## The Console Socket

Console input and output has always been built into the Pebble OS but was traditionally only accessible when using one of the engineering “big boards”. There are function calls in Pebble OS for sending output to the console and a simple interpreter and executor that parses input commands. This console output and the available commands are invaluable tools when developing and debugging the Pebble firmware.

Routing this console output to a TCP socket leverages a very powerful and flexible feature of QEMU, which is the ability to create up to four virtual serial devices. Each serial device can be associated with a file, pipe, communication port, TCP socket (identified by port number), etc. This capability is exposed through the `-serial` command line option of QEMU. When we launch QEMU to emulate a Pebble, we create one of these serial devices for console use and assign it to a socket. On the emulated Pebble side, the firmware is simply accessing a UART peripheral built into the STM32F2xx and has no knowledge of the external socket connection. In QEMU, the code that emulates that UART device is given a reference to that virtual serial device so that it can ferry data between the two.

## The QEMU Channel Socket

The third socket is the Pebble QEMU channel (PQ channel). This channel is used for a number of purposes that are specific to the Pebble running in the emulator. For example, we send data through this channel to give the Pebble custom sensor readings like accelerometer, compass, battery level, etc. We also use this channel to send and receive Bluetooth traffic.

We have decided to take the approach of creating custom builds of the firmware for use in the emulator, which frees us from having to make the emulator run the exact same firmware image that runs on an actual hardware. Of course it is advantageous to minimize the differences as much as possible. When it comes to each of the hardware features that needs to be emulated, a judgment call thus has to be made on where to draw the line – try to emulate the hardware exactly or replace some of the low level code in the firmware. Some of the areas in the firmware that we have decided to modify for the emulator are the areas that handle Bluetooth traffic, accelerometer readings, and compass readings, for example.

There is some custom code built into the firmware when it is built for QEMU to support the PQ channel. It consists of two components: a fairly generic STM32F2xx UART device driver (called “qemu\_serial”) coupled with some logic to parse out “Pebble QEMU Protocol” (PQP) packets that are sent over this channel and pass them onto the appropriate handler. Every PQP packet is framed with a PQP header containing a packet length and protocol identifier field, which is used to identify the type of data in the packet and the handler for it.

## Bluetooth Traffic

In the Pebble OS, there is a communication protocol used which is called, not surprisingly, “Pebble Protocol”. When running on a real Pebble, this protocol sits on top of Bluetooth serial and is used for communication between the phone and the Pebble. For example, this protocol is used to install apps onto the Pebble, get the list of installed apps, set the time and date on the watch, etc.

The pebble SDK comes with a command line tool called simply “pebble” which also allows you to leverage this protocol and install watch apps directly from a host computer. When using the pebble tool, the tool is actually sending Pebble protocol packets to your phone over a WebSocket and the Pebble app on the phone then forwards the packets to the Pebble over Bluetooth. On the Pebble side, the Bluetooth stack collects the packet data from the radio and passes it up to a layer of code in Pebble OS that interprets the Pebble Protocol formatted packet and processes it.

Rather than try and emulate the Bluetooth radio in the emulator, we have instead decided to replace the entire Bluetooth stack with custom code when building a firmware image for QEMU. As long as this code can pass Pebble protocol packets up, the rest of the firmware is none the wiser whether the data is coming from the Bluetooth radio or not. We chose this approach after noticing that most other emulators (for Android, iOS, etc.) have chosen not to try and emulate Bluetooth using the radio on the host machine. Apparently, this is very difficult to get right and fraught with problems.

To support the emulator, we have also modified the pebble tool in the SDK to have a command line option for talking to the emulator. When this mode is used, the pebble tool sends the Pebble Protocol packets to a TCP socket connected to the PQ channel socket of the emulator. Before sending the Pebble Protocol packet to this socket, it is framed with a PQP header with a protocol ID that identifies it as a Pebble protocol packet.

## Accelerometer Data

Data for the accelerometer on the Pebble is also sent through the PQ channel. A unique PQP protocol ID is used to identify it as accelerometer data. The pebble tool in the SDK includes a command for sending either a fixed reading or a series of accelerometer readings from a file to the emulator.

An accelerometer PQP packet includes a series of one or more accelerometer reading. Each reading consists of three 16-bit integers specifying the amount of force in each of the X, Y and Z-axes.

On actual hardware, the accelerometer is accessed over the i2c bus in the STM32F2XX. A series of i2c transactions are issued to set the accelerometer mode and settings and when enough samples are ready in its FIFO, it interrupts the CPU so that the CPU can issue more i2c transactions to read the samples out.

The current state of the emulator does not yet have the STM32F2XX i2c peripheral fully implemented and does not have any i2c devices, like the accelerometer, emulated either. This is one area that could definitely be revisited in future versions. For now, we have taken the approach of stubbing out device drivers that use i2c when building the firmware for QEMU and plugging in custom device drivers.

Control gets transferred to the custom accelerometer device driver for QEMU whenever a PQP packet arrives with accelerometer data in it. From there, the driver extracts the samples from the packet and saves them to its internal memory. Periodically, the driver sends an event to the system informing it that accelerometer data is available. When the system gets around to processing that event, it calls back into the driver to read the samples.

When an application subscribes to the accelerometer, it expects to be woken up periodically with the next set of accelerometer samples. For example, with the default sampling rate of 25Hz and a sample size of 25, it should be woken up once per second and sent 25 samples each time. The QEMU accelerometer driver still maintains this regular wakeup and feed of samples, but if no new data has been received from the PQ channel, it simply repeats the last sample - simulating that the accelerometer reading has not changed.

## Compass Data

Data for the compass on the Pebble is also sent through the PQ channel with a unique PQP protocol ID. The pebble tool in the SDK includes a command for sending compass orientation (in degrees) and calibration status.

On the Pebble side, we have a custom handler for PQP compass packets that simply extracts the heading and calibration status from the packet and sends an event to the system with this information – which is exactly how the real compass driver hooks into the system.

## Battery Level

Data for the battery level on the Pebble is also sent through the PQ channel with a unique PQP protocol ID. The pebble tool in the SDK includes a command for setting the battery percent and the plugged-in status.

On the Pebble side, we have a custom handler for PQP battery packets inside a dedicated QEMU battery driver. When a PQP battery packet arrives, the driver looks up the battery voltage corresponding to the requested percent and saves it. This driver provides calls for fetching the voltage, percent and plugged-in status.

On real hardware, the battery voltage is read using the analog to digital converter (ADC) peripheral in the STM32F2xx. For now, the emulator takes the approach of stubbing out the entire battery driver but in the future, it might be worth considering emulating the ADC peripheral better and then just feed the PQP packet data into the emulated ADC peripheral.

## Taps

On the real hardware, the accelerometer has built-in tap detection logic that runs even when the FIFO based sample-collecting mode is turned off. This tap detection logic is used to support features like the tap to turn on the backlight, etc.

Data for the tap detection on the Pebble is also sent through the PQ channel with a unique PQP protocol ID. The pebble tool in the SDK includes a command for sending taps and giving the direction (+/-) and axis (X, Y, or Z).

On the Pebble side, we have a custom handler for PQP tap packets that simply sends an event to the system with the tap direction and axis – which is exactly what the hardware tap detection driver normally does.

## Button Presses

Button presses can be sent to the emulated Pebble through two different mechanisms. QEMU itself monitors key presses on the host system and we hook into a QEMU keyboard callback method and assert the pins on the emulated STM32F2xx that would be asserted in real hardware depending on what key is pressed.

An alternate button pressing mechanism is exposed through the PQ channel and is provided primarily for test automation purposes. But here, in contrast to how we process things like accelerometer data, no special logic needs to be executed in the firmware to handle these button PQP packets. Instead, they are processed entirely on the QEMU side and it directly asserts the appropriate pin(s) on the emulated STM32F2xx.

A module in QEMU called “pebble\_control” handles this logic. This module essentially sits between the PQ channel serial device created by QEMU and the UART that we use to send PQP packets to the emulated Pebble. It is always monitoring the traffic on the PQ channel. For some incoming packets, like button packets, the pebble\_control module intercepts and handles them directly rather than passing them onto the UART of the emulated Pebble. To register a button state, it just needs to assert the correct pins on the STM32F2xx depending on which buttons are pressed. The button PQP packet includes the state of each button (pressed or not) so that the pebble\_control module can accurately reflect that state among all the button pins.

## Device Emulation

So far, we have mainly just talked about how one interacts with the emulator and sends sensor data to it from the outside world. What exactly is QEMU doing to emulate the hardware?

## QEMU Devices

QEMU is structured such that each emulated hardware device (CPU, UART, flash ROM, timer, ADC, RTC, etc.) is mirrored by a separate QEMU device. Typically, each QEMU device is compiled into its own module and the vast majority of these modules have no external entry points other than one that registers the device with a name and a pointer to an initialization method.

There are far too many intricacies of QEMU to describe here, but suffice it to say that the interface to each device in QEMU is standardized and generically defined. You can map an address range to a device and also assign a device one or more interrupt callbacks. Where a device would normally assert an interrupt in the real hardware, it simply calls an interrupt callback in QEMU. When the emulated CPU performs a memory access, QEMU looks up to see if that address maps to any of the registered devices and dispatches control to a handler method for that device with the intended address (and data if it is a write).

The basic mode of communication between devices in QEMU is through a method called `qemu_set_irq()`. Contrary to its name, this method is not only used for generating interrupts. Rather, it is a general-purpose method that calls a registered callback. One example of how this is used in the Pebble emulation is that we provide a callback to the pin on the emulated STM32F2xx that gets asserted when the vibration is turned on. The callback we provide is a pointer to a method in the display device. This enables the display device to change how it renders the Pebble window in QEMU based on the vibration control. The IRQ callback mechanism is a powerful abstraction because an emulated device does not need to know who or what it is connected to, it simply needs to call the registered callback using `qemu_set_irq()`.

## Pebble Structure

We create multiple devices to emulate a Pebble. First of course there is the CPU, which is an ARM v7m variant (already implemented in the base code of QEMU).

The STM32F2XX is a microcontroller containing an ARM v7m CPU and a rather extensive set of peripherals including an interrupt controller, memory protection unit (MPU), power control, clock control, real time clock, DMA controller, multiple UARTS and timers, I2C bus, SPI bus, etc. Each of these peripherals is emulated in a separate QEMU device. Many of these peripherals in the STM32F2xx behave similarly with those in the STM32F1xx series of microcontroller implemented in Andre Beckus’ fork of QEMU and so could be extended and enhanced where necessary from his implementations.

Outside of the STM32F2xx, we have the Pebble specific devices including the display, storage flash, and buttons and each of these is emulated as a separate QEMU device as well. For the storage flash used in the Pebble, which sits on the SPI bus, we could use a standard flash device already implemented in QEMU. The display and button handling logic however are custom to the Pebble.

## Device Specifics

Getting the Pebble emulation up and running required adding some new QEMU devices for peripherals in the STM32F2XX that are not in the STM32F1XX and extending and enhancing some of the existing devices to emulate features that were not yet fully implemented.

To give a flavor for the changes that were required, here is a sampling: the DMA device was more fully implemented to support 8 streams of DMA with their associated IRQs; a bug in the NOR flash device was addressed where it was allowing one to change 0’s to 1’s (an actual device can only change 1’s to 0’s when programming); many of the devices were raising an assert for registers that were not implemented yet and support for these registers needed to be added in; the PWR device for the STM32F2xx was added in; wake up timer support was not implemented in the RTC; many devices were not resetting all of their registers correctly in response to a hardware reset, etc.

## Real Time Clock

One of the more challenging devices to emulate correctly was the real time clock (RTC) on the STM32F2xx. Our first implementation, for example, suffered from the problem that the emulated Pebble did not keep accurate time, quite a glaring issue for a watch!

The first attempt at emulating the RTC device relied on registering a QEMU timer callback that would fire at a regular interval. The QEMU framework provides this timer support and will attempt call your register callback after the requested time elapses. In response to this callback, we would increment the seconds register in the RTC by one, see if any alarm interrupts should fire, etc.

The problem with this approach is that there is no guarantee that the QEMU timer callback method will be called at the exact requested time and, depending on the load on the host machine, we were falling behind sometimes multiple minutes in an hour.

To address this shortcoming, we modified the timer callback to instead fetch the current host time, convert it to target time, and then modify the registers in the RTC to match that newly computed target time. In case we are advancing the target time by more than one in any specific timer callback, we also need to check if any alarm interrupts were set to fire in that interval. We also update the RTC time based on the host time (and process alarms) whenever a read request comes in from the target for any of the time or calendar registers.

Although conceptually simple, there were a number of details that needed to be worked out for this approach. For one, we have to maintain an accurate mapping from host time to target time. Anytime the target modifies the RTC registers, we also have to update the mapping from host to target time. The other complication is that the Pebble does not use the RTC in the “classic” sense. Rather than incrementing the seconds register once per second, the Pebble OS actually runs that RTC at 1024 increments per second. It does this so that it can use the RTC to measure time to millisecond resolution. The emulation of the RTC thus needs to also honor the prescaler register settings of the RTC to get the correct ratio of host time to target time.

A further complication arose in the Pebble firmware itself. When the Pebble OS has nothing to do, it will put the CPU into stop mode to save power. Going into stop mode turns off the clock and an RTC alarm is set to wake up the CPU after the desired amount of time has elapsed. On real hardware, if we set the alarm to fire in _N_ milliseconds, we are guaranteed that when we wake up, the RTC will read that it is now _N_ milliseconds later. When running in emulation however, quite often the emulation will fall slightly behind and by the time the emulated target processes the alarm interrupt, the RTC registers will show that more than _N_ milliseconds have elapsed (especially since the RTC time on the target is tied to the host time). Addressing this required modifying some of the glue logic we have around FreeRTOS in order to fix up the tick count and wait time related variables for this possibility.

## UART Performance

We rely heavily on the PQ channel to communicate with the emulated pebble. We use it to send 3rd party apps to the emulated pebble from the host machine for example and even for sending firmware updates to the emulated Pebble.

The first implementation of the UART device though was giving us only about 1Kbyte/second throughput from the host machine to the emulated Pebble. It turns out that the emulated UART device was telling QEMU to send it only 1 character at a time from the TCP socket. Once it got that character, it would make it available to the emulated target, and once the target read it out, it would tell QEMU it had space for one more character from the socket, etc.

To address this, the QEMU UART device implementation was modified to tell QEMU to send it a batch of bytes from the socket at a time, then those bytes were dispatched to the target one at a time as it requested them. This simple change gave us about a 100x improvement in throughput.

## CPU Emulation Issues

Running the Pebble OS in QEMU ended up stressing some aspects of the ARM that were not exercised as completely before, and exposed a few holes in the CPU emulation logic that are interesting to note.

The ARM processor has two operating modes (handler mode and thread mode) and two different stack pointers it can use (MSP and PSP). In handler mode, it always uses the MSP and in thread mode, it can use either one, depending on the setting of a bit in one of the control registers. It turns out there was a bug in the ARM emulation such that the control bit was being used to determine which stack pointer to use even when in handler mode. The interesting thing about this is that because of the way the Pebble OS runs, this bug would only show up when we tried to launch a 3rd party app for the first time.

Another, more subtle bug had to do with interrupt masking. The ARM has a BASEPRI register, which can be used to mask all interrupts below a certain priority, where the priority can be between 1 and 255. This feature was not implemented in QEMU, so even when the Pebble OS was setting BASEPRI to mask off some of the interrupts, that setting was being ignored and any interrupt could still fire. This led to some intermittent and fairly hard to reproduce crashes in the emulated Pebble whose source remained a mystery for quite a while.

We discovered an issue that if the emulated CPU was executing a tight infinite loop, that we could not connect using gdb. It turns out that although QEMU creates multiple threads on the host machine, only one is allowed to effectively run at a time. This makes coding in QEMU easier because you don’t have to worry about thread concurrency issues, but it also resulted in the gdb thread not getting a chance to run at all if the thread emulating the CPU had no reason to exit (to read a register from a peripheral device for example). To address this, we modified the CPU emulation logic to break out at least once every few hundred instructions to see if any other thread had work to do.

As briefly mentioned earlier, the ARM has a stop mode that is used for power savings and the Pebble OS uses this mode extensively. Going into stop mode turns off the clock on the CPU and most peripherals until an alarm interrupt fires. There was a flaw in the initial implementation of stop mode in the emulator that resulted in any and all interrupts being able to wake up the CPU. The emulated Pebble ran just fine and the user would not notice any problems. However, QEMU ended up using 100% of a CPU on the host machine at all times. When this bug was addressed, the typical CPU load of QEMU went down to about 10%. Addressing this bug was critical for us in order to efficiently host enough QEMU instances on a server farm for use by CloudPebble.

Another challenge in the CPU emulation was figuring out how to correctly implement standby mode for the STM32F2xx. In standby mode, all peripherals are powered off and the Pebble sets up the CPU to only wake up when the WKUP pin on the STM32F2xx is asserted. This mode is entered when the user chooses “Shut Down” from the Pebble settings menu or automatically when the battery gets critically low. In most cases, wake up sources for the CPU (like the RTC peripheral, UARTs, timers, etc.) generate an interrupt which first goes to the interrupt controller (NVIC) which is outside the core CPU. The NVIC then figures out the priority of the interrupt and only wakes the CPU if that priority of interrupt is not masked off. The WKUP pin functionality is unique in that it is not a normal interrupt, cannot be masked, and instead of resulting in the execution of an interrupt service routine, it results in a reset of the CPU. Figuring out how to hook this up correctly into QEMU required quite a bit of learning and investigation into the core interrupt handling machinery in QEMU and understanding difference between that and the WKUP functionality.

## Window Dressing

A few of the many fun things about working on the emulator had to do with finding creative ways to represent things such as the brightness of the backlight and the status of the vibration output.

In the Pebble hardware, a timer peripheral is used to generate a PWM (Pulse Width Modulated) output signal whose duty cycle controls the brightness of the backlight. This allows the Pebble to gradually ramp up and down the brightness of the backlight. In QEMU, the STM32F2xx timer device was enhanced to support registering a QEMU IRQ handler that it would call whenever the PWM output value was changed. In QEMU, when you call an interrupt handler callback using `qemu_set_irq()`, you pass in an integer argument, allowing one to pass a scalar value if need be. A “brightness” interrupt handler callback was added to the Pebble display device and this callback was registered with the timer peripheral. Once hooked up, this enabled the display to be informed whenever the PWM output value changed. The display device implementation was then modified to adjust the brightness (via the RGB color) of the pixels rendered to the display based on the scalar value last sent to its brightness callback.

Whenever the Pebble firmware decides to turn on the vibration, it asserts one of the GPIO (General Purpose IO) pins on the STM32F2xx. To implement this feature, a “vibration” callback was added to the display device implementation and this callback was registered with the GPIO device pin that gets asserted by the firmware in order to vibrate. To implement the vibrate, the display device repeatedly re-renders the contents of the Pebble screen to the window offset plus or minus 2 pixels, giving the illusion of a vibrating window.

## Future Work

The Pebble emulator has already proven to be a great productivity enhancer in its current state, and has a lot of potential for future enhancements and improvements.

It would be interesting for example to investigate how well we can emulate I2C and some of the I2C devices used in the Pebble. Doing this could allow us to use more of the native device drivers in the firmware for things like the accelerometer rather than having to plug in special QEMU based ones.

Another area for investigation revolves around Bluetooth. Currently, we replace the entire Bluetooth stack, but another option worth investigating is to run the native Bluetooth stack as-is and just emulate the Bluetooth chip used on the Pebble. This chip communicates over a serial bus to the STM32F2xx and accepts low-level HCI (Host Controller Interface) commands.

There is a lot of potential to improve the UI on the QEMU side. Currently, we show only a bare window with the contents of the Pebble display. It would be a great improvement for example to show a status area around this window with clickable buttons. The status area could display helpful debugging information.

There is a lot of potential for enhanced debugging and profiling tools. Imagine a way to get a trace of the last _N_ instructions that were executed before a crash, or improved ways to profile execution and see where performance can be improved or power savings realized.

## More Information

Continue reading [_Pebble Emulator 2/2 - JavaScript and CloudPebble_](https://developer.repebble.com/blog/2015/01/30/Pebble-Emulator-JavaScript-Simulation.md) for more information on PebbleKit JS emulation and embedding the emulator in CloudPebble.

* * *


---


---

# Pebble and the Wolfram Cloud

Source: https://developer.repebble.com/blog/2015/01/16/Pebble-And-Wolfram/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 16 January 2015
- Arnoud Buzing, Wolfram Research
- [At the Pub](https://developer.repebble.com/blog/tags/at-the-pub/)
- [Comments](https://developer.repebble.com/blog/2015/01/16/Pebble-And-Wolfram.md#comments)

![](https://developer.repebble.com/assets/images/blog/pebble-and-wolfram/wolfram-photo.jpg)

> This is a guest blog post by Arnoud Buzing at Wolfram Research about how to use the power of the Wolfram Cloud in a Pebble watchapp. You can find out more information about the Wolfram Cloud in the links posted throughout the post. Enjoy!

Greetings!

In this post I will describe how to create an app for the [Pebble watch](https://rePebble.com/) that uses the [Wolfram Cloud](http://www.wolfram.com/cloud/).

The Wolfram Cloud offers an integrated solution for data storage and knowledge-based computing using the Wolfram Language, a high level programming language. Specifically in this post, I will use so-called 'instant APIs' which allows you to associate an arbitrary Wolfram Language computation with a uniquely generated URL (we call them 'Cloud Objects'). This means that you can use any function from the Wolfram Language [(over 5,000 high level functions)](http://reference.wolfram.com/language/) and any Wolfram|Alpha functionality (including all data from its underlying Wolfram Knowledgebase) and expose this in your Pebble app.

So let's get started by making a sample app!

First let's look at the user interface of this app and how to navigate to the various elements. The app opens with a splash screen listing its app title and which action to take to continue ('Press SELECT'):

![splash](https://developer.repebble.com/assets/images/blog/pebble-and-wolfram/pebble001.png)

Upon pressing SELECT (the middle button on the right-hand side of the Pebble watch), you are offered a menu list with seven choices. You can scroll to each choice by using the UP and DOWN buttons (also on the right-hand side of the Pebble watch). Here is a table of images of each menu item and the result window that is shown when a particular menu item is selected (with the SELECT button).

| Menu Selection | Result of Computation |
| --- | --- |
| ![date](https://developer.repebble.com/assets/images/blog/pebble-and-wolfram/pebble002.png) | ![date2](https://developer.repebble.com/assets/images/blog/pebble-and-wolfram/pebble009.png) |
| ![ip](https://developer.repebble.com/assets/images/blog/pebble-and-wolfram/pebble003.png) | ![ip2](https://developer.repebble.com/assets/images/blog/pebble-and-wolfram/pebble010.png) |
| ![location](https://developer.repebble.com/assets/images/blog/pebble-and-wolfram/pebble004.png) | ![location2](https://developer.repebble.com/assets/images/blog/pebble-and-wolfram/pebble011.png) |
| ![temperature](https://developer.repebble.com/assets/images/blog/pebble-and-wolfram/pebble005.png) | ![temperature2](https://developer.repebble.com/assets/images/blog/pebble-and-wolfram/pebble012.png) |
| ![version](https://developer.repebble.com/assets/images/blog/pebble-and-wolfram/pebble006.png) | ![version2](https://developer.repebble.com/assets/images/blog/pebble-and-wolfram/pebble013.png) |
| ![sunset](https://developer.repebble.com/assets/images/blog/pebble-and-wolfram/pebble007.png) | ![sunset2](https://developer.repebble.com/assets/images/blog/pebble-and-wolfram/pebble014.png) |
| ![stock](https://developer.repebble.com/assets/images/blog/pebble-and-wolfram/pebble008.png) | ![stock2](https://developer.repebble.com/assets/images/blog/pebble-and-wolfram/pebble015.png) |

So now we need to create Wolfram Cloud 'instant API' calls for each of the individual menu items. I will show one example here, the remaining six are similar and the full source code can be obtained from this URL (cloud object): [https://www.wolframcloud.com/objects/c68a118b-ad29-4ebf-b330-d1f4549d8ecb](https://www.wolframcloud.com/objects/c68a118b-ad29-4ebf-b330-d1f4549d8ecb).

This utility function creates a named cloud object (using `name`) and an expression you want it to execute, like `DateString[]`:

```
Attributes[CreateCloudObject]={HoldAllComplete};
CreateCloudObject[name_String,expr_]:=Module[{cloudObject,apiFunction},
  cloudObject=CloudObject["pebble/"<>name];
  apiFunction=APIFunction[{},ExportForm[{"result" ->ToString[expr]}, "JSON"] &];
  CloudDeploy[apiFunction, cloudObject, Permissions -> "Public"]
]
```

Then for each menu item you create one cloud 'instant API' function:

```
CreateCloudObject["date",DateString[]]
```

That's all the code that it required on the Wolfram Cloud side.

Next, we need to write the app for the Pebble. Pebble provides an online cloud IDE for this called [CloudPebble](https://cloudpebble.repebble.com/). One of the options is the use [Pebble.js](https://pebble.github.io/pebblejs/), a javascript environment which Pebble uses to control a binary application that is executed on the watch.

The full javascript source code is included at the bottom of this post. Here are a few key highlights of this implementation.

First import the required libraries and set the base URL for all the cloud calls:

```
var ui = require('ui');var ajax = require('ajax');var base = 'https://www.wolframcloud.com/objects/user-7053ce31-817f-4643-aec1-eda27051bba6/pebble/';
```

Define the splash card (window) and show it on the watch:

```
var main = new ui.Card({title: ' Wolfram',icon: 'images/wolfram.png',subtitle: 'Cloud App',body: 'Press SELECT' });main.show();
```

This code is part of the SELECT click handler and defines the menu that is shown to the user:

```
var menu = new ui.Menu({sections: [{items: [{ title: 'DateString[]', subtitle: 'get the date' }, { title: '$RequesterAddress', subtitle: 'get the ip' }, { title: '$GeoLocation', subtitle: 'get the location' }, { title: 'WeatherData[]', subtitle: 'get the temperature' }, { title: '$Version', subtitle: 'get the version' },{ title: 'Sunset[]', subtitle: 'get the sunset' }, { title: 'FinancialData', subtitle: 'get a stock' }]}]});menu.show();
```

This code is executed when the user selects a given menu item:

```
switch(e.itemIndex) {case 0: displayResults( base + 'date', 'DateString[]' ); break;case 1: displayResults( base + 'address', '$RequesterAddress' ); break;case 2: displayResults( base + 'location', '$GeoLocation' ); break;case 3: displayResults( base + 'weather', 'WeatherData[Here,"Temperature"]' ); break;case 4: displayResults( base + 'version', '$Version'); break;case 5: displayResults( base + 'sunset', 'Sunset[]'); break;case 6: displayResults( base + 'stock', 'FinancialData["GE"]'); break;default: console.log('e.itemIndex is out of bounds: ' + e.itemIndex);}
```

The `displayResults` function is a function which shows a temporary 'Loading' card and then retrieves the cloud 'instant API' result from the cloud and displays it:

```
function displayResults(url, title) {var wait = new ui.Card({title: 'Loading...', subtitle: 'Please wait'});wait.show();ajax( { url: url, type:'json' }, // successfunction(json) {var result = new ui.Card({ title: title, body: json.result });result.show();wait.hide();}, // errorfunction(error) {console.log('Error during displayResults');console.log(url);console.log(title);});}
```

And that's it! You can now upload the app to your watch from the Pebble cloud IDE and make calls to the Wolfram Cloud! And it's easy to completely customize it with any Wolfram Language function you find useful.

And finally, here is the complete Pebble.js [source code](https://developer.repebble.com/assets/other/wolfram-source.js) for this sample project:

```
var ui = require('ui');var ajax = require('ajax');var base = 'https://www.wolframcloud.com/objects/user-7053ce31-817f-4643-aec1-eda27051bba6/pebble/';var main = new ui.Card({title: ' Wolfram',icon: 'images/wolfram.png',subtitle: 'Cloud App',body: 'Press SELECT'});main.show();main.on('click', 'select', function(e) {var menu = new ui.Menu({sections: [{items: [{ title: 'DateString[]', subtitle: 'get the date' }, { title: '$RequesterAddress', subtitle: 'get the ip' }, { title: '$GeoLocation', subtitle: 'get the location' }, { title: 'WeatherData[]', subtitle: 'get the temperature' }, { title: '$Version', subtitle: 'get the version' },{ title: 'Sunset[]', subtitle: 'get the sunset' }, { title: 'FinancialData', subtitle: 'get a stock' }]}]});menu.show();menu.on('select', function(e) {switch(e.itemIndex) {case 0: displayResults( base + 'date', 'DateString[]' ); break;case 1: displayResults( base + 'address', '$RequesterAddress' ); break;case 2: displayResults( base + 'location', '$GeoLocation' ); break;case 3: displayResults( base + 'weather', 'WeatherData[Here,"Temperature"]' ); break;case 4: displayResults( base + 'version', '$Version'); break;case 5: displayResults( base + 'sunset', 'Sunset[]'); break;case 6: displayResults( base + 'stock', 'FinancialData["GE"]'); break;default: console.log('e.itemIndex is out of bounds: ' + e.itemIndex);} });});function displayResults(url, title) {var wait = new ui.Card({title: 'Loading...', subtitle: 'Please wait'});wait.show();ajax( { url: url, type:'json' }, // successfunction(json) {var result = new ui.Card({ title: title, body: json.result });result.show();wait.hide();}, // errorfunction(error) {console.log('Error during displayResults');console.log(url);console.log(title);});}
```

* * *


---


---

# Firmware 2.8, Android 2.1 and Pebble London Meetup!

Source: https://developer.repebble.com/blog/2014/11/28/Firmware-2-8-Android-2-1-Meetups/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 28 November 2014
- [Chris Lewis](https://developer.repebble.com/blog/authors/chrislewis/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2014/11/28/Firmware-2-8-Android-2-1-Meetups.md#comments)

![](https://developer.repebble.com/assets/images/blog/1128-noboxes.jpg)

Another newsletter detailing our new releases for the Pebble firmware, Android and iOS apps is reproduced here for your blog reading pleasure. In addition, we also have some exciting news about the Pebble appstore!

## Firmware 2.8 Released

We've released the latest version of the Pebble firmware, 2.8! This includes the following features:

- Support for receiving notifications in 80 more languages with 351 more characters added to the main system font. This means that the vast majority of users will no longer see boxes in notifications!

- Introduced a new [Internationalization API](https://developer.repebble.com/docs/c/Foundation/Internationalization.md "Internationalization") for developers to begin preparing their apps for localization.

- More bug fixes and improvements.

Full changes can be found on the [Pebble Developers](https://developer.repebble.com/sdk/changelogs/2.8.md) site.

## Pebble Appstore Updated

On Monday the Pebble appstore received an update that dramatically increases browsing speed, enabling users to find and try out new apps faster than ever before!

Existing users can get the new version by force-closing their Android or iOS apps and re-opening them.

## Android 2.1 Released

The new version of the Pebble Android app, 2.1, is now available to all on the [Google Play Store](https://play.google.com/store/apps/details?id=com.getpebble.android). This version is the full release of the beta we mentioned in the last newsletter. At the moment it is only available to users running Android 4.3 (Jelly Bean) and above, but support for earlier versions will be returning soon!

In case you missed it, here are the new features:

- Rewritten to be faster, more reliable and a better foundation for future new features.

- Ability to show all notifications on the watch. Simply pick from a list of your installed apps!

- Ability to end in-progress calls. 

- Lots of other bug fixes and improvements.

## iOS 2.5.2 Released

The Pebble iOS app has also received some love with a new version released that includes:

- The latest JavaScript Pebble apps available for iOS users in the Pebble appstore. 

- Bug fixes and stability improvements.

## Awesome Community Links

Here are some of the things we've seen in the Pebble community recently. If you see something you think should be included, let us know!

- The ["Velocity" watchface by Ycleptic Studios](https://apps.getpebble.com/applications/546b75b8bef790baf90000bb) has a sleek look as well as a cool accelerometer-based watchface configuration solution.

- SwimIO updated their ["The Kevin Pacey" swimming app](https://apps.getpebble.com/applications/536d0c4dbcec8f825000026e) to better help you keep track of your swimming progress.

- [JavaPay](https://apps.getpebble.com/applications/54527bf9d692a12cfa000081) (formerly PebbleBucks) by Alexsander Akers allows you to use your Starbucks card from your wrist!

## Meetup News

### Pebble Meetups in London!

In addition to the meetups in San Francisco, we'll also be organizing events in other countries closer to you, starting with London, UK! At Innovation Warehouse on November 27th you can meet up with other UK based developers and enthusiasts. Register to attend this event on the [Pebble London Meetup group](http://www.meetup.com/PebbleLDN/)!

### Other Upcoming Events

Want to #MakeAwesomeHappen locally? Here is a list of events happening soon that Pebble is sponsoring! If you want more details about these events check out our [events page](https://developer.repebble.com/community/events.md)!

**December 4th - Codementor Office Hours with Pebble** [https://www.codementor.io/officehours](https://www.codementor.io/officehours)

**December 6-7th - RobotsConf at the Omni Amelia Island Resort in Florida, USA** [http://2014.robotsconf.com/](http://2014.robotsconf.com/)

**Submit your own meetups on the new [Community Events page](https://developer.repebble.com/community/events.md). If you want to host a meetup in your area Pebble can sponsor you!**

* * *


---


---

# Pebble Developer Retreat 2014 Recap

Source: https://developer.repebble.com/blog/2014/11/08/Pebble-Developer-Retreat-2014-Recap/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 08 November 2014
- [Katherine McAuliffe](https://developer.repebble.com/blog/authors/katherine/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2014/11/08/Pebble-Developer-Retreat-2014-Recap.md#comments)

Can you believe it's already been a month since the developer retreat? This blog post is long overdue but it was waiting for some very important content so that I could share some highlights from the retreat! I asked the retreat attendees what their favorite presentations/parts of the retreat were and I think these represent some of the best. If you don't agree, then tell me in the comments!

Check out the [full developer retreat recap](https://developer.repebble.com/community/events/developer-retreat-2014.md) broken down day by day in the community section of our new developer website! We're still working on a video montage of the robotics competition so that should be on the website soon! For even more detail on what this awesome group of 100 developers from around the world got up to check out our [full schedule](https://developer.repebble.com/community/events/developer-retreat-2014/detailed-schedule.md).

## Retreat Highlights

### Advanced Techniques: Graphics

Heiko Behrens and Matthew Hungerford talk about advanced programming techniques for Pebble. This was a series of three presentations wrapped up into one but the videos are in three parts. This talk focused on graphics techniques including run-time dithering, offline dithering, pixel manipulations, and frame-buffer drawing.

This talk featured the amiga boing ball dithering demo.

[Presentation on SlideShare](http://www.slideshare.net/pebbledev/pebble-dev-retreat2014graphics)
### Battery Life

Stuart Harrell, software engineer at Pebble, gives a talk about battery life and how to preserve it. This talk explains the effect of different system functions on battery life and discusses solutions to common battery life problems with apps.

[Presentation on SlideShare](http://www.slideshare.net/pebbledev/pebble-devretreat2014-battery)

### Computer History Museum Photo Booth

[Photo Booth Photos on Google+](https://plus.google.com/photos/118265358803224468726/albums/6070990535833345361)

### Awards

###### Most \<3 watchapp in appstore

Robert Hesse for [Smartwatch+](https://apps.getpebble.com/applications/52f0573d1ac7949119001518)

###### Most \<3 watchface in appstore

Daniel Rodríguez Ríncon for [YWeather](https://apps.getpebble.com/applications/52cc44e045ffdd31dd000180)

###### Rocks the Pebble Forums

Jon Barlow ([orviwan](https://forums.getpebble.com/profile/7316/orviwan))

###### Robot Masterminds

Winning Team: The Keggers (KEG, FlutterBot, Footbot) ![](https://developer.repebble.com/assets/images/community/events/developer-retreat-2014/robotwinners.png)

##### Best Developer Retreat Hack

Eric Oesterle for PEBBLE PEBBLE DISCO for PEBBLE ![](https://developer.repebble.com/assets/images/community/events/developer-retreat-2014/erichat.png)

###### The Pebble Developer Experience team certainly had ourselves a great time and we hope to see you next year!

![](https://developer.repebble.com/assets/images/community/events/developer-retreat-2014/devexpteam.png)

* * *


---


---

# Displaying remote images in a Pebble app

Source: https://developer.repebble.com/blog/2014/10/29/Displaying-remote-images/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 29 October 2014
- [Thomas Sarlandie](https://developer.repebble.com/blog/authors/thomas/)
- [Beautiful Code](https://developer.repebble.com/blog/tags/beautiful-code/)
- [Comments](https://developer.repebble.com/blog/2014/10/29/Displaying-remote-images.md#comments)

> A picture is worth a thousand words.

The old adage applies just as well to your Pebble apps! One of the most common requests when [we attend hackathons](https://developer.repebble.com/community/events.md) is "How do I transfer an image from the Internet to my Pebble app?".

Today we introduce a new example that demonstrates downloading a PNG file from the Internet and loading it on Pebble. We will also cover how to prepare your images so that they take as little memory as possible and load quickly on Pebble.

The code is available in our [pebble-examples github account](https://github.com/pebble-examples/pebble-faces). Continue reading for more details!

## Downloading images to Pebble

The first step to display a remote image is to download it onto the phone. To do this we built a simple library that can be easily reused: NetDownload. It is based on [PebbleKit JavaScript](https://developer.repebble.com/guides/communication/using-pebblekit-js.md) and [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage"). The implementation is in [`pebble-js-app.js`](https://github.com/pebble-examples/pebble-faces/blob/master/src/js/pebble-js-app.js) for the JavaScript part and in [`netdownload.c`](https://github.com/pebble-examples/pebble-faces/blob/master/src/netdownload.c) for the C part.

Let's walk through the download process:

- The C application initializes the library with a call to `netdownload_initialize()`. The library in turns initializes the AppMessage framework.
- The [`show_next_image()` function](https://github.com/pebble-examples/pebble-faces/blob/master/src/pebble-faces.c#L25) calls `netdownload_request(char *url)` to initiate a download. This function sends an AppMessage to the JavaScript with two elements. One is the URL to be downloaded and the second one is the maximum transmission size supported by the watch (this is provided by [`app_message_inbox_size_maximum()`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_inbox_size_maximum "app\_message\_inbox\_size\_maximum")).
- The JavaScript receives this message, tries to download the resource from the Internet (via `downloadBinaryResource()`) and saves it as byte array.
- The image is then split into chunks (based on the maximum transmission size) and sent to the watch. The first message contains the total size of the image so the watchapp can allocate a buffer large enough to receive the entire image. We use the JavaScript success and error callbacks to resend chunks as necessary.
- After the last chunk of data, we send a special message to tell the app that we are done sending. The app can then check that the size matches what was announced and if everything is ok, it calls the download successful callback that was defined when initializing the library.

## Loading PNG images on Pebble

Instead of converting images to the native PBI format of Pebble, this example transmits the image in PNG format to the watch and uses a PNG library to decompress the image and to display it on the screen. The PNG library used is [uPNG by Sean Middleditch and Lode Vandevenne](https://github.com/elanthis/upng).

This approach is very convenient for multiple reasons:

- It is often easier to generate PNG images on your server instead of the native PBI format of Pebble.
- PNG images will be smaller and therefore faster to transfer on the network and over Bluetooth.

It does have one drawback though and that is that the PNG library uses approximately 5.5kB of code space.

In the NetDownload callback we receive a pointer to a byte-array and its length. We simply pass them to `gbitmap_create_with_png_data()` (provided by `png.h`) and in return we get a [`GBitmap`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmap "GBitmap") that we can display like any other [`GBitmap`](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GBitmap "GBitmap") structure.

## Preparing your images

Because your PNG file will be transferred to Pebble and loaded into the limited memory available on the watch, it is very important to make sure that the PNG is as small as possible and does not contain useless information.

Specifically:

- The image should be 144x168 pixels (fullscreen) or smaller
- It should be in black and white
- It should not contain any metadata (like the author name, gps location of the pictures, etc)

To prepare your image, we recommend using Image Magick (careful! Graphics Magick is a different library and does not support some of the options recommended below, it is important to use Image Magick!)

```
convert myimage.png \-adaptive-resize '144x168\>' \-fill '#FFFFFF00' -opaque none \-type Grayscale -colorspace Gray \-colors 2 -depth 1 \-define png:compression-level=9 -define png:compression-strategy=0 \-define png:exclude-chunk=all \myimage.pbl.png
```

Notes:

- `-fill #FFFFFF00 -opaque none` makes the transparent pixels white
- `-adaptive-resize` with `>` at end means resize only if larger, and maintains aspect ratio
- we exclude PNG chunks to reduce size (like when image was made, author)

If you want to use [dithering](http://en.wikipedia.org/wiki/Dither) to simulate Gray, you can use this command:

```
convert myimage.png \-adaptive-resize '144x168\>' \-fill '#FFFFFF00' -opaque none \-type Grayscale -colorspace Gray \-black-threshold 30% -white-threshold 70% \-ordered-dither 2x1 \-colors 2 -depth 1 \-define png:compression-level=9 -define png:compression-strategy=0 \-define png:exclude-chunk=all \myimage.pbl.png
```

For more information about PNG on Pebbles, how to optimize memory usage and tips on image processing, please refer to the [Advanced techniques videos](https://developer.repebble.com/community/events/developer-retreat-2014.md) from the Pebble Developer Retreat 2014.

## Connecting the pieces

The main C file (`pebble-faces.c`) contains a list of images to load and everytime you shake your wrist it will load the next one. Take a few minutes to test this out and maybe this technique will find its way into your next watchface!

* * *


---


---

# Build background apps with SDK 2.6.1

Source: https://developer.repebble.com/blog/2014/09/30/SDK-2.6-Meetup-More/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 30 September 2014
- [Katharine Berry](https://developer.repebble.com/blog/authors/katharine/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2014/09/30/SDK-2.6-Meetup-More.md#comments)

Today we released SDK 2.6.1, which includes support for background workers. This enables great activity tracking apps like Misfit and Jawbone's Up to keep counting in the background — and you can use them too! Head over to our [background worker guide](https://developer.repebble.com/guides/events-and-services/background-worker.md) and read through the [API documentation](https://developer.repebble.com/docs/c/Foundation/AppWorker.md "AppWorker") to find out how.

We have also added APIs for direct access to the framebuffer, and to retrieve information on the watch, including its color and firmware version.

Browse through [the release notes](https://developer.repebble.com/sdk/changelogs/2.6.md) for full details.

## More Developer News

### Automatic App Updates Coming Very Soon

Automatic app updates will be released to users very soon! If you haven't yet made sure your app is ready, especially if you're using persistent storage, take a look at our earlier [app updates blog post](https://developer.repebble.com/blog/2014/08/26/Getting-Ready-for-Automatic-App-Updates.md).

### First Pebble Developer Meetup in San Francisco on Thursday

If you're in the SF Bay Area, come to our first Pebble Developer meetup this Thursday! Meet other Pebble developers and enthusiasts over El Tonayense tacos and beer, and learn how to develop great apps for Pebble. Anyone interested in Pebble development — hardcore or just getting started — is welcome to attend. We'll be raffling off three Pebble Steels to attendees. Register to attend on our [shiny new Meetup group](http://www.meetup.com/PebbleSF/events/208002662/).

### Show Off Your App at Apps World in London

Pebble will have a booth at [Apps World](https://www.apps-world.net/europe/index.php) in London this November — and you could have a free booth too!

### Other Upcoming Events

Want to #MakeAwesomeHappen locally? Here is a list of events happening soon that Pebble is sponsoring! If you want more details about these events check out our [events page](https://developer.repebble.com/events/)!

- **October 11th-12th — HackRU in New Brunswick, NJ**  
[http://www.hackru.org/](http://www.hackru.org/)
- **October 17th-19th — BoilerMake in West Lafayette, IN**  
[http://www.boilermake.org/](http://www.boilermake.org/)
- **October 19th-21st — Modev Wearables + Things Hackathon in Washington, DC**  
[http://www.modevwear.com/](http://www.modevwear.com/)
- **October 20th-21st — Internet of Things Conference in San Francisco, CA**  
[http://iotaconf.com/](http://iotaconf.com/)

* * *


---


---

# XDA - Pebble Developer Challenge Winners!

Source: https://developer.repebble.com/blog/2014/09/16/Pebble-XDA-Challenge-Winners/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 16 September 2014
- [Katherine McAuliffe](https://developer.repebble.com/blog/authors/katherine/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2014/09/16/Pebble-XDA-Challenge-Winners.md#comments)

Almost two months ago the XDA Forums and Pebble set out on a mission to find three amazing apps/watchfaces and their developers. We called it the XDA - Pebble Developer Challenge and last Friday it all came to a close! These three developers have taken the Pebble and truly stretched its limits to create some amazing products and we want to show them to you!

The XDA - Pebble Developer Challenge was a 3-week competition - your opportunity to pitch your proposal for the best Pebble app and bring it to life with a Pebble of your own. Of the 20 proposals that we selected for the second phase, the developers of the best three Pebble apps have been invited to attend the 2014 Pebble Developer Retreat in October. We also gave each of them a Pebble Steel to flaunt!

There were a lot of really great entries to the second phase of the competition and all of them deserve a quick download! Check out the complete list of apps and watchfaces that were made during the competition on the [XDA forums](http://www.xda-developers.com/android/the-xda-pebble-developer-challenge-voting-has-begun/).

![](https://developer.repebble.com/assets/images/blog/xda-challenge.png)

##### Without further ado, here are the winners of the XDA - Pebble Developer Challenge (in no particular order)

| ![](https://developer.repebble.com/assets/images/blog/JanGrunclPhoto.png) | 
## Drag Racing

#### Author: Jan Gruncl

##### Location: Czech Republic
 | ![](https://developer.repebble.com/assets/images/blog/DragRacing.png) |

In just 4 years, Jan Gruncl has made dozens of Android apps in all categories - indie, contract jobs and corporate (ew!) - mostly for Czech audiences. He started with Pebble by porting the Silly Walk watchface the second day he got his smartwatch, followed by his reported personal favorite app - Notiwatch. Jan has recently switched to videogame development so his challenge entry, Drag Racing, was a great idea to bring those two together.

Drag Racing is a genre that one might not expect to be as entertaining as this game is for Pebble! Three buttons are just about right for this kind of game and it's almost as addicting as Cookie Clicker! There's no waiting for gas, no double currency, just a fair game designed to be fun and turbo to boot!

Drag Racing can be found on the [Pebble appstore](https://apps.getpebble.com/applications/54033c6886b01c8c15000138). Check out Drag Racing's [development thread](http://forum.xda-developers.com/pebble/pebble-development/competition-drag-racing-t2849592) and [Pebble app on Github](https://github.com/JohnyGQD/drag-racing-pebble) for the evolution of this awesome game!

| ![](https://developer.repebble.com/assets/images/blog/RichardGilbertPhoto.png) | 
## PebbleWear

#### Author: Richard Gilbert

##### Location: Australia
 | ![](https://developer.repebble.com/assets/images/blog/PebbleWear.png) |

Richard Gilbert is an IT student from Griffith University in Australia. He first took an interest in Pebble during its Kickstarter campaign where he created the "Pebble Concepts" website, which allowed people to share their watchface ideas. Since then, he's been active in the Pebble community sharing new ideas, concepts, and developing small apps. PebbleWear was his most ambitious Pebble project yet and we're excited for the possibilities it will bring!

Heard of Android Wear? With PebbleWear your notifications are always accessible right below the watch face in this very well done Android Wear clone. Notifications are mirrored exactly as they appear on your phone and are shown as a list of cards packed with glanceable information. The functionality doesn't end there: by pressing the back button you can dismiss a notification (also dismissing it from your phone) and by pressing the select button you can view additional pages and even trigger actions on the notification!

PebbleWear can be found on the [Pebble appstore](https://apps.getpebble.com/applications/540a0aeb7c799eb18d000127) and [Google Play store](https://play.google.com/store/apps/details?id=com.richardgg.androidpls). Check out PebbleWear's [development thread](http://forum.xda-developers.com/pebble/pebble-development/competition-pebble-wear-homescreen-t2848326), [Android app on Github](https://github.com/RichardGG/PebbleWearAndroid), and [Pebble app on Github](https://github.com/RichardGG/PebbleWearPebble) for the evolution of this really cool application.

| ![](https://developer.repebble.com/assets/images/blog/AlexisRicoPhoto.png) | 
### Geek The Time 
#### Author: Alexis Rico

##### Location: Spain

 | ![](https://developer.repebble.com/assets/images/blog/GeekTheTime.png) |

Alexis Rico, also known as SferaDev, is a tech student who works on the Paranoid Android team. He is a big fan of science fiction and the Star Wars expanded universe. The open source world is his native environment and he really likes improving on a daily basis. He has been working on several projects but really likes the Android experience which is shown in his masterful use of Android and Pebble for Geek The Time!

Geek The Time is the ultimate geek watchface for your Pebble! What started as a simple watchface that showed some movies and geek quotes now allows you to read news, check the weather and even receive the current bitcoin value in different currencies. You can read headlines from XDA, TechCrunch, Android Police or even keep updated on your carrier or current IP! This IS an Android only app though, so tough luck iOS users!

Geek The Time can be found on the [Pebble appstore](https://apps.getpebble.com/applications/53ff4974c20483149c000152) and [Google Play store](https://play.google.com/store/apps/details?id=com.sferadev.geekthetime.companion). Check out PebbleWear's [development thread](http://forum.xda-developers.com/pebble/pebble-development/xda-challenge-geek-time-t2846738), [Android app on Github](https://github.com/SferaDev/GeekDaTimeCompanion), and [Pebble app on Github](https://github.com/SferaDev/GeekDaTime) for the evolution of this intricate watchface.

* * *


---


---

# XDA Forums - Pebble Developer Challenge

Source: https://developer.repebble.com/blog/2014/07/21/Pebble-XDA-Challenge/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 21 July 2014
- [Katherine McAuliffe](https://developer.repebble.com/blog/authors/katherine/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2014/07/21/Pebble-XDA-Challenge.md#comments)

Can you #MakeAwesomeHappen? Your app idea could win a Pebble and a trip to our 2nd Annual Pebble Developer Retreat in Mountain View, CA!

The XDA - Pebble Developer Challenge is a 3-week competition - your opportunity to pitch your proposal for the best Pebble app and bring it to life with a Pebble of your own. We'll be awarding Pebbles to the 20 best app proposals to give even first time developers a chance to work on our platform. Of the 20 proposals that we select the best 3 Pebble apps created will be invited to attend the 2014 Pebble Developer Retreat in October and we'll give them each a Pebble Steel.

View the complete details on the [XDA forums](http://www.xda-developers.com/android/xda-pebble-developer-challenge/) !

![](https://developer.repebble.com/assets/images/blog/xda-challenge.png)

Here's how the competition is going to go:

#### Round 1 (July 21 - August 15, 2014):

1. Developers around the world are invited to submit a proposal for an app they want to build with Pebble's SDK 2 before August 1, 2014 (5:00pm Pacific Time).
2. A panel of judges from both XDA and Pebble will select 20 Finalists, based on the proposals innovation and originality.
3. The 20 Finalists will each receive one Pebble smartwatch to develop their apps on.

#### Round 2 (August 15 - September 12, 2014):

1. Finalists have 3 weeks to develop their apps and submit them before September 5, 2014 (5:00pm Pacific Time) for Grand Prize consideration.
2. A panel of judges from both XDA and Pebble will select 2 Grand Prize winners.
3. Via an open voting system, the public will vote for its favorite app among the 20 Finalists and select the Popular Choice Grand Prize winner.
4. All 3 Grand Prize winners will receive an exclusive, all-expenses-paid invitation to Pebble's 2014 Developer Retreat, one Pebble Steel, and promotional support for their winning apps.

Grand prize and Popular Choice award winners will be announced on September 12th, 2014.

#### Prizes

##### App Idea Finalists (20)

- Pebble Smartwatch

##### Grand Prize Winners (3)

- Pebble Steel Smartwatch
- Pebble Developer Retreat 2014 invitation with all expenses paid

#### Important Dates

- **Challenge Idea Submission Period:** July 21, 2014 (10:00am Pacific Time) – August 1, 2014 (5:00pm Pacific Time)
- **Idea Selection Period:** August 4, 2014 (10:00am Pacific Time) – August 7, 2014 (5:00pm Pacific Time) 
  - Idea Selection will be done by Pebble and XDA.
- **Pebble Shipment Date:** August 8, 2014
- **Challenge Development Period:** August 15, 2014 (10:00am Pacific Time) – September 5, 2014 (5:00pm Pacific Time)
- **App Submission Date:** on or before September 5, 2014 (5:00pm Pacific Time)
- **Finalist Voting Period:** September 8, 2014 (10:00am Pacific Time) – September 12, 2014 (1:00pm Pacific Time) 
  - Public Finalist Voting will take place on the XDA Website and will be open only to registered XDA users.
  - XDA will choose 1 grand finalist and Pebble will choose 1 grand finalist.
- **All Winners Announced:** On or around September 12, 2014 (2:00pm Pacific Time)

Please read the full [Official Rules](https://developer.repebble.com/xda-challenge/official-rules.html) for more details.

* * *


---


---

# Android for Pebble Beta Channel

Source: https://developer.repebble.com/blog/2014/06/12/Android-Beta-Channel/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 12 June 2014
- [Ryan Case](https://developer.repebble.com/blog/authors/ryan/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2014/06/12/Android-Beta-Channel.md#comments)

_And what rough beast, its hour come round at last, slouches towards the Play Store to be born?_

Sign up for the Pebble Android [Beta Channel](https://groups.google.com/group/pebble-android-beta) to find out!

New Pebble Android releases will be made available to beta testers on this channel. Once you have joined the Google Group, you will need to [opt-in](https://play.google.com/apps/testing/com.getpebble.android). Once signed up and opted-in, you will receive beta versions of the Pebble Android APK through the Play Store. There may be a delay before Google Play transitions you from the release channel to the beta channel.

* * *


---


---

# Pebble Updates, MakerFaire & MakingAwesomeHappen

Source: https://developer.repebble.com/blog/2014/05/15/Pebble-2.1-Released/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 15 May 2014
- [Cherie Williams](https://developer.repebble.com/blog/authors/cherie/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2014/05/15/Pebble-2.1-Released.md#comments)

Last week, we released both the 2.1 Pebble firmware, as well as the 2.1 Pebble SDK. Please make sure you have the latest version of the SDK (2.1.1) -- the latest update is available from the [developer site](https://developer.repebble.com/sdk.md).

Some of the highlights of the new 2.1.1 firmware/SDK are:

- Pebble dynamic memory allocation has been improved and will now detect when you try to [`free()`](https://developer.repebble.com/docs/c/Standard_C/Memory.md#free "free") memory twice. With Pebble 2.1, your application will be killed and a message displayed in the console so you can detect and fix this problem, instead of potentially causing a memory corruption issue.
- You will need to update your Pebble to run apps built with the 2.1 SDK. Applications compiled with the 2.1 SDK will not appear in the menu and will not run on Pebble firmware 2.0.
- Notifications can be cleared via the Notification section in the Settings menu
- The `pebble screenshot` tool has been fixed and correctly generates 144x168 screenshots

For a more comprehensive listing of changes included in 2.1.1, take a look at the official [release notes](https://developer.repebble.com/sdk/changelogs/2.1.1.md)

![](https://developer.repebble.com/assets/images/blog/pebble-211.png)

## CloudPebble Updated with New Look & Features

CloudPebble saw an update to its look last week and is now easier to use than ever! Some of the functional improvements to CloudPebble include:

- CloudPebble now lets you create applications using pure JavaScript with the [SimplyJS](http://simplyjs.io) library!
- You can now view the API documentation right in CloudPebble! Alt-click on any API function in your code for a pop-up explaining it. You can dismiss it by clicking or hitting esc. You can also view the pop-up for the name your editor cursor is in by pressing cmd-ctrl-shift-/ (Mac) or ctrl-alt-shift-/ (Windows). Short summaries now also appear at the bottom of the autocomplete popup.
- CloudPebble can now also import and open code created using GitHub’s handy [Gists](http://gist.github.com)
- iOS users can now more easily install apps on their phones by selecting it from a list! This requires iOS app 2.1.1. If you have 2.1.1 and your phone doesn't appear in the list, try killing and restarting the Pebble app
- A longstanding issue preventing iOS users from installing apps larger than 64k has been resolved in iOS app 2.1.1

![](https://developer.repebble.com/assets/images/blog/cloudpebble-update.png)

## Get a Free Ticket to Show off Your Pebble Projects at MakerFaire

In the Bay Area and want to demo a cool Pebble hardware hack you've built? Join us this weekend (May 17th-18th) at Maker Faire Bay Area! Tell us about your project with [this form](http://eepurl.com/ULifX) and your Maker Faire ticket will be paid by Team Pebble if we select your hack for demo.

NOTE: Ticket winners are responsible for their own transportation to Maker Faire at the San Mateo Event Center.

## Pebble Devs #makeawesomehappen

We’d like to take the time to also share some great developer contributions to the PebbleDev community:

- [Chris Lewis](https://twitter.com/Chris_DL) put together a terrific [blog post](http://ninedof.wordpress.com/2014/05/12/linking-pebble-and-spark-core/) on how to connect and integrate Pebble with the Spark core.
- The [HelloSwimIO](https://twitter.com/helloswimio) team wrote an informative [blog post](http://helloswimio.tumblr.com/post/82087337072/setting-up-sublime-text-3-for-pebble-development) on how to setup SublimeText for development of Pebble apps.
- [James Brooks](https://twitter.com/jbrooksuk/) has also developed a useful Sublime plugin for Pebble that is available on [GitHub](https://github.com/jbrooksuk/Sublime-Pebble). Pebblers like [Tyler Hoffman](http://tyhoffman.com) have already started to contribute to this open source project!

* * *


---


---

# Bundling Javascript for Pebble Apps

Source: https://developer.repebble.com/blog/2014/04/22/JS-Bundling/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 22 April 2014
- [Alex Lin](https://developer.repebble.com/blog/authors/alex/)
- [Beautiful Code](https://developer.repebble.com/blog/tags/beautiful-code/)
- [Comments](https://developer.repebble.com/blog/2014/04/22/JS-Bundling.md#comments)

> _Updated Apr 23rd_: "COMING SOON" bug is fixed.
> 
> _Updated May 14th_: We will now make most updates available right away. Your update will be available to both iOS and Android users at the same time if your JS app was previously approved. Newly submitted apps still have to wait for the next version of the iOS app to be made available and will be marked "coming soon".

We get a lot of questions about apps that use JavaScript and their availability in the store. We are improving the Pebble appstore documentation and the Developer Dashboard to address these questions, but until those changes are live, we thought we would summarize the key points in a blog post.

First, a little reminder: Pebble applications that use PebbleKit JavaScript need to have their JavaScript file bundled in the Pebble iOS application before iOS Pebblers can install those apps. Android users are not affected: all Pebble apps are always available right away to Android users.

When you submit a new app that uses JavaScript to the Pebble appstore, this app will not be available immediately to iOS users. Instead of the "ADD" button, they will see a "COMING SOON" button. Approximately once every 10 days, we grab the latest release of all published JavaScript apps and include them in a new release of our iOS app. This new release is then sent to Apple. When this new release is approved by Apple, iOS users will automatically upgrade to this version and will then have access to your app.

The same process is true for updates but if you have an older version of the app that is published and included in a previous iOS release, we will show this version to iOS users. Users will not see the "COMING SOON" button, but the newest version of your app will not be available until the new iOS app is published and users have updated their iOS apps. **If you need expedite process for a JavaScript update,** you can [contact us](https://developer.repebble.com/contact.md).

_Please note:_ We are aware of a bug that caused some apps to appear as "COMING SOON" although an older version was available. We have now fixed this bug.

In summary:

![](https://developer.repebble.com/assets/images/blog/FlowchartJS.png)

##### Here’s how the bundling process works:

1. Once we submit our Pebble iOS app to Apple, it takes about a week for Apple to approve it.
2. When we get the signal that the app is approved, we inform developers that we will soon be preparing a new release. Look for this [announcement on the developer forums](https://forums.getpebble.com/discussion/12451/pebble-js-bundling-updates#latest) and our [@pebbledev](https://twitter.com/pebbledev) Twitter account.
3. Updated JavaScript apps are collected and bundled in the iOS app and then submitted in a new version to Apple. The cycle restarts.

##### These are the best practices you should follow:

- Submit and publish new versions of your apps as soon as they are ready. They will be available to Android users right away and will be automatically included in the next version of the iOS app.
- Do not delete previous releases of your app. If you do so, users will see the "COMING SOON" message instead of having access to the version included in their iOS app.
- Do not change your JavaScript file if you do not need to. If the MD5 signature of your JavaScript file does not change, we will detect this and the new version of your app will be available right away to all users.
- Expect 7 to 20 days between when you submit a new version of your app and when this version will be available to all users.

##### Future improvements

Finally, this is what we are currently working on to improve the experience of developers publishing JavaScript applications:

- We've set up a [forum thread](https://forums.getpebble.com/discussion/12451/pebble-js-bundling-updates#latest) to announce when we are going to grab JavaScript from the appstore to submit a new build to Apple, and then when this version is available to iOS users;
- We are updating the appstore documentation to explain how the process works;
- We will be showing you in the developer dashboard what the current status of your app is and in what version of the iOS application it is or will be in.

We are continuously looking to improve the tools and services we provide to the developer community and will keep you updated as we do. As always feel free to [contact us](https://developer.repebble.com/contact.md) with comments, questions and suggestions!

* * *


---


---

# Finalists Of The Pebble App Challenge

Source: https://developer.repebble.com/blog/2014/03/28/Finalists-of-the-Pebble-App-Challenge/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 28 March 2014
- 
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2014/03/28/Finalists-of-the-Pebble-App-Challenge.md#comments)

**UPDATE:** The next round of Pebble App Challenge voting—narrowing down our 16 finalists—has been postponed for now. We will update the voting schedule after [a recent issue with the iOS Pebble app](https://forums.getpebble.com/discussion/12296/issue-pebble-ios-app-v2-1-updated-31-mar-crashing/p1) has been resolved.

The public has spoken! The Top16 finalists for the Pebble App Challenge have been selected!

Here is the list of apps that will compete next week in the Pebble appstore for the title of best app in the 2014 Pebble App Challenge!

- [MagikSlide](http://pebble.challengepost.com/submissions/22048-magikslide)
- [Smartwatch+](http://pebble.challengepost.com/submissions/22037-smartwatch)
- [Pebble Movies](http://pebble.challengepost.com/submissions/22028-pebble-movies)
- [Pebblin' - A Musical Smartwatch Experience](http://pebble.challengepost.com/submissions/21844-pebblin-a-musical-smartwatch-experience)
- [Pebble Communicator](http://pebble.challengepost.com/submissions/21872-pebble-communicator)
- [Rebble](http://pebble.challengepost.com/submissions/21824-rebble)
- [PebblePool](http://pebble.challengepost.com/submissions/22043-pebblepool)
- [PebbleBan](http://pebble.challengepost.com/submissions/21938-pebbleban)
- [Glance](http://pebble.challengepost.com/submissions/21671-glance)
- [AutoPebble - Automate your life from your wrist](http://pebble.challengepost.com/submissions/21617-autopebble-automate-your-life-from-your-wrist)
- [Futura Weather](http://pebble.challengepost.com/submissions/21590-futura-weather)
- [Pebble Bike](http://pebble.challengepost.com/submissions/21851-pebble-bike)
- [Music Boss](http://pebble.challengepost.com/submissions/21537-music-boss)
- [Mr.Handy](http://pebble.challengepost.com/submissions/22042-mr-handy)
- [Forecast Weather](http://pebble.challengepost.com/submissions/21813-forecast-weather)
- [Morpheuz Sleep Monitor](http://pebble.challengepost.com/submissions/21750-morpheuz-sleep-monitor)

Congratulations to our finalists! They will all receive a Pebble Steel.

We had a large number of entries in the Challenge and we would like to thank all of our developers who submitted apps. If you were not selected this time, rest assured that we will have more opportunities to showcase your apps. We hope the visibility brought by the Challenge helped you get more downloads!

* * *


---


---

# Introduction to Pebble development

Source: https://developer.repebble.com/blog/2014/03/27/Introduction-to-Pebble-development/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 27 March 2014
- [Thomas Sarlandie](https://developer.repebble.com/blog/authors/thomas/)
- [Beautiful Code](https://developer.repebble.com/blog/tags/beautiful-code/)
- [Comments](https://developer.repebble.com/blog/2014/03/27/Introduction-to-Pebble-development.md#comments)

If you are new to Pebble development you are probably wondering: What does Pebble source code look like? How do I compile an app? How do I install it on my Pebble? These are all excellent questions and the answer takes less than 5 minutes to demonstrate! And we hope you will be following along on your computer!

In this tutorial we use [CloudPebble.net](https://cloudpebble.repebble.com/). There is nothing to install on your computer, you can do this in any web browser.

The CloudPebble template used in the video is "Hello World", and this is the complete source code:

We hope you will enjoy this video. Please use the comments here or on YouTube to tell us what you think of this format and what other videos you would like to see!

Cheers!

* * *


---


---

# Use AppCode to Develop for the Pebble Smartwatch

Source: https://developer.repebble.com/blog/2014/03/27/Appcode-Webinar-With-Heiko/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 27 March 2014
- [Cherie Williams](https://developer.repebble.com/blog/authors/cherie/)
- [#makeawesomehappen](https://developer.repebble.com/blog/tags/makeawesomehappen/)
- [Comments](https://developer.repebble.com/blog/2014/03/27/Appcode-Webinar-With-Heiko.md#comments)

We'd like to share with you a great opportunity to learn more about Pebble development through a webinar that is taking place on Monday, March 31st from 14:00 – 15:00 GMT (10:00 AM – 11:00 AM EDT). The webinar is entitled "Use AppCode to Develop for the Pebble Smartwatch" and is being presented by [Heiko Behrens](http://twitter.com/hbehrens), one of the developers of [PebbleCam](http://pebblecam.com).

The webinar will cover how AppCode can help you integrate your existing mobile apps with Pebble, as well as introduce you to the PebbleKit JS library for standalone watchapps. Make sure to [register for the webinar](http://info.jetbrains.com/AppCode-Webinar-Registration-March2014.html), space is limited!

* * *


---


---

# Vote now for your favorite apps in the Pebble App Challenge

Source: https://developer.repebble.com/blog/2014/03/24/Pebble-App-Challenge-vote-now/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 24 March 2014
- 
- [#makeawesomehappen](https://developer.repebble.com/blog/tags/makeawesomehappen/)
- [Comments](https://developer.repebble.com/blog/2014/03/24/Pebble-App-Challenge-vote-now.md#comments)

![](https://developer.repebble.com/assets/images/blog/pebble-app-challenge-vote-now.jpg)

Dear Pebble Developers,

Submissions are now closed, and you can vote for your favorite apps in the Pebble App Challenge. Visit the [challenge page](http://pebble.challengepost.com/submissions) to review the submissions and cast your vote.

Now is a great time to encourage your friends, colleagues and peers to support your work and vote. The voting period this week is open to everyone, including non-Pebble users.

Voting will be open until Thursday 5 pm PDT. At the end of the week, the Top 16 apps will be selected to compete next week in the Pebble appstore for the grand prize.

May the best app win!

Team Pebble

## Appstore Launch Pebble Steel Winners

We're pleased to announce the winners of the Pebble Appstore launch prizes for the four categories described in [our January blog post](https://developer.repebble.com/blog/2014/01/06/Pebble-appstore.md).

### Prize #1: All Watch Apps & Faces

We randomly selected an app that was available at the time of the Pebble appstore launch on February 4th. This prize goes to [BITCOIN WATCHER](https://apps.getpebble.com/applications/52db0b8d889f5d8253000313), which was developed and submitted by Gh0st Development. [BITCOIN WATCHER](https://apps.getpebble.com/applications/52db0b8d889f5d8253000313) helps you keep track of the current Bitcoin price across several large trades.

### Prize #2: Apps using PebbleKit JS

We randomly selected an app that made use of the new PebbleKit JS API's. This prize goes to [Rapid T & W](https://apps.getpebble.com/applications/52b57d30b6d9ae1a76000016), which was developed and submitted by Luca Infante. Rapid T & W displays the time, date and battery with a quick flick of the wrist in the Y axis. With a quick movement on the Z axis, get the weather information. With a quick movement on the X axis, see the stats of accelerometer tap event.

### Prize #3: Apps Ported from 1.x to 2.0

We randomly selected an app that was ported from an app created using the Pebble 1.0 SDK to the new Pebble 2.0. This prize goes to [Interval Trainer](https://apps.getpebble.com/applications/52dccaa419ed61877c000074), which was developed and submitted by SetPebble. Interval Trainer tracks elapsed time and interval times. A vibration alerts you when an interval changes, and the numbers are big for easy reading while exercising.

### Prize #4: Best Bug Report on the Developer Forums

Our prize for the [best bug report on the developer forums](https://forums.getpebble.com/discussion/10343/ios-bugreport-beta6-try-turning-it-off-and-on-again) was chosen by one of our iOS engineers for its completeness, which helped in tracking down a major 2.0 bug. This bug report is a fantastic example of what we expect from developers that are reporting bugs, and we highly recommend all developers review this example to help improve the time it takes to resolve any bugs or issues. Martin Norland, the winner, found this bug while developing his watchface [Timely](https://apps.getpebble.com/applications/52978a53bbd0862701000002), which is also available on the Pebble appstore.

All the winners have been contacted and their Pebble Steel are on the way!

* * *


---


---

# Pebble goes to PennApps

Source: https://developer.repebble.com/blog/2014/03/20/pebble-goes-to-pennapps/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 20 March 2014
- [Alexey Komissarouk](https://developer.repebble.com/blog/authors/alexey/)
- [#makeawesomehappen](https://developer.repebble.com/blog/tags/makeawesomehappen/)
- [Comments](https://developer.repebble.com/blog/2014/03/20/pebble-goes-to-pennapps.md#comments)

This February, three Pebble developer evangelists headed out to Philadelphia for PennApps 2014.

It wasn't easy. First, our flights got cancelled due to Stormageddon 2014. Then, it was Valentine's Day.

![](https://developer.repebble.com/assets/images/blog/pennapps_2014_alien.jpg)

The point is, we made it - and PennApps this year was worth it. Easily.

#### Some quick stats:

- **Hackers** : Over 1,000

- **Hackers with Pebbles** : Now over 150

- **Hacks** : [Over 200](http://pennapps2014s.challengepost.com/submissions)

- **Pebble Hacks** : [Over 20](http://pennapps2014s.challengepost.com/submissions/search?utf8=%E2%9C%93&terms=pebble&sort=alpha)

- **Hackathon Hours** : 40

- **Hours Slept** : N/A.

![](https://developer.repebble.com/assets/images/blog/pennapps_2014_demohall.jpg)

A number of polished Pebble apps came out of PennApps, a feat made particularly impressive given that only one of the 30+ teams had ever used the brand new Pebble SDK 2.0 before. When the the time came to pick the winner of our Best Wearable Hack prize, we spent over fifteen minutes deliberating (for comparison, it took a lot longer to judge the Pebble prize than the Grand Prize).

## Best Wearable Hack: Sober Up

Built by Evan, [@matthalefi](http://twitter.com/matthalefi), [@jkiske](http://twitter.com/jkiske) and [@kevindcon](http://twitter.com/kevindcon)

[![](http://pblweb.com/badge/530db564ae03dcd9cf00024d/white/medium/)](https://apps.getpebble.com/applications/530db564ae03dcd9cf00024d)

[Sober Up](https://apps.getpebble.com/applications/530db564ae03dcd9cf00024d/) won the Best Wearable Hack by helping Pebble wearers keep track of their beverage consumption. Given your weight and gender, SoberUp estimates your BAC to help make drivers make responsible decisions when and whether to drive home.

![](https://developer.repebble.com/assets/images/blog/soberup.png)

## Pebble Selection: our Top 10.

SoberUp was an impressive (and useful) app, but it was far from the only app that deserves recognition. Here were some of our other favorite Pebble apps from PennApps:

#### [Gestice](http://gestice.org/)

Built by [@MarcoChiangTW](http://twitter.com/MarcoChiangTW), [@stanzheng](http://twitter.com/stanzheng), Shane and Victor.

Unlock your phone with a shake of your wrist with Gestice, an app that correlates the accelerometer of your Pebble and your Android phone as a sort of secret handshake. As a bonus, depending on the direction in which you shake your phone, a different app comes up when you open.

#### [Pebblin](https://apps.getpebble.com/applications/532b66bcda514ee90000001d/), the Pebble violin.

Built by [@rbtying](http://twitter.com/rbtying), [@aditya\_majumdar](http://twitter.com/aditya_majumdar), [@a2linx](http://twitter.com/a2linx) and Kevin.

Pebblin lets users simulate playing a violin, using their phone as the body and the Pebble as the bow.

[![Pebblin on the Appstore](http://pblweb.com/badge/532b66bcda514ee90000001d/white/medium/)](https://apps.getpebble.com/applications/532b66bcda514ee90000001d)[![Android app on Google Play](https://developer.android.com/images/brand/en_app_rgb_wo_60.png)](https://play.google.com/store/apps/details?id=com.lynbrook.pebblin)

#### [Pebble Messaging Service](http://pennapps2014s.challengepost.com/submissions/20853-pebble-messaging-service)

Built by [@DavidPatuwo](http://twitter.com/DavidPatuwo), [@danielgur](http://twitter.com/danielgur) and [@camdenfullmer](http://twitter.com/camdenfullmer)

 If you've got a Jailbroken iPhone, Pebble Messaging Service lets you see incoming SMS and respond with canned responses right from your Pebble.
#### [Rebble](http://pennapps2014s.challengepost.com/submissions/20939-rebble), the first Pebble Reddit Client

Built by Joseph, Gary, [@lDavixl](http://twitter.com/lDavixl) and Chaoren

![](https://developer.repebble.com/assets/images/blog/rebble-homescreen.png) ![](https://developer.repebble.com/assets/images/blog/rebble-subreddits.png) ![](https://developer.repebble.com/assets/images/blog/rebble-text.png)

Read Reddit right on your phone, including support for custom subreddits and text AMAs.

#### [BetsOn](http://betsonapp.com/)

Built by [@aviromanoff](http://twitter.com/aviromanoff), [@sawyeraltman](http://twitter.com/sawyeraltman) and [@imjaredz](http://twitter.com/imjaredz)

![](https://developer.repebble.com/assets/images/blog/betson-handshake.png)

Make a wager with a friend using your mobile phone, then confirm and "seal the deal" by shaking hands while wearing Pebbles. To authenticate the handshake, BetsOn uses accelerometer, timing and location.

#### [Pebblic Speaking](http://www.pebblicspeaking.com/)

Built by [@JiexiCao](http://twitter.com/JiexiCao), [@toptierphot](http://twitter.com/toptierphot), He and [@mplewis](http://twitter.com/mplewis)

Improve your public speaking with the Pebblic Speaking app, which lets you receive key notecard-like cues from your watch at preset times. The app could be a great way to practice your timing or know when to transition to the next topic during a public presentation.

#### [Conquistador](http://pennapps2014s.challengepost.com/submissions/20786-conquistador)

Built by [@Drunkingo](http://twitter.com/Drunkingo), [@schmitzoide](http://twitter.com/schmitzoide), Ricardo and Paulo.

![](https://developer.repebble.com/assets/images/blog/conquistador-iphone.png) ![](https://developer.repebble.com/assets/images/blog/conquistador-marking-point.png) ![]()

Play a real world conquest game with Conquistdor by claiming areas for your team (before the other team does the same). Quite a complicated application for just 40 hours!

#### [Pebmo](https://apps.getpebble.com/applications/530d45b3ae03dcd9cf000087/) and [VenMoMoney](http://www.venmomoneymoproblems.com/)

Pebmo built by [@andyveloper](http://twitter.com/andyveloper), VenMoMoney built by [@kt\_seagull](http://twitter.com/kt_seagull), [@\_ankushg](http://twitter.com/_ankushg), [@carolynz](http://twitter.com/carolynz) and Qui.

![](https://developer.repebble.com/assets/images/blog/pebmo-choose-friends.png) ![](https://developer.repebble.com/assets/images/blog/pebmo-choose-amount.png) ![](https://developer.repebble.com/assets/images/blog/pebmo-complete.png) ![](https://developer.repebble.com/assets/images/blog/venmomoney-balance.png)

There are now not one but two (count 'em) unofficial [Venmo](http://venmo/com) clients for Pebble, allowing users to easily send money to friends nearby, and (in VenMoMoney's case) approve requests for money right on the Pebble.

[![](http://pblweb.com/badge/530d45b3ae03dcd9cf000087/white/medium/)](https://apps.getpebble.com/applications/530d45b3ae03dcd9cf000087)

Thanks again for having us at PennApps! Hope to see many of you at our next events this season, [HackDuke](http://www.hackduke.com) and [Hack Illinois](http://www.hackillinois.org/).

* * *


---


---

# Pebble App Challenge

Source: https://developer.repebble.com/blog/2014/03/10/Pebble-App-Challenge/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 10 March 2014
- [Thomas Sarlandie](https://developer.repebble.com/blog/authors/thomas/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/), [#makeawesomehappen](https://developer.repebble.com/blog/tags/makeawesomehappen/)
- [Comments](https://developer.repebble.com/blog/2014/03/10/Pebble-App-Challenge.md#comments)

Dear Developers,

We are celebrating the [launch of the Pebble appstore on Android](https://blog.getpebble.com/2014/03/07/the-pebble-appstore-now-with-android-support-and-more-partners/) by announcing the **Pebble App Challenge** , featuring a $5000 grand prize for the first place app developer(s) and a Pebble Steel for each of the Top 16 finalists.

The Pebble App Challenge starts today. [Enter your Pebble application(s) in the challenge now!](http://pebble.challengepost.com/)

**Submission period ends on March 23rd, 5pm PST.**

Between March 24th and March 27th developers, Pebble users, and the public at large, will vote on their favorite submission on the [Pebble App Challenge site](http://pebble.challengepost.com). The Top 16 apps will be declared finalists and move on to the final rounds of the competition!

![Pebble App Challenge](https://developer.repebble.com/assets/images/blog/pebble-brackets.png)

The first week of April, the Top 16 finalists will be paired and compete for votes from Pebble users only. Each app will play one match per day, and only the app with the most votes moves on to compete the next day. Matches will take place on the homepage of the Pebble appstore.

[Enter the Pebble App Challenge today!](http://pebble.challengepost.com)

Answers to a few common questions:

- Can I enter the competition with an existing app?

Yes. The challenge is opened to all the apps available in the Pebble appstore.

- Can I submit multiple apps in the Challenge?

Yes you can.

- What type of apps are eligible?

The challenge is opened to watchapps, watchfaces and companion apps. Your app must use the Pebble SDK 2.0 and be submitted on the Pebble appstore.

- Can I enter the Challenge with a paid apps?

Yes you can. We would recommend making it free during the contest to increase your chance of success.

More details is available on the [Pebble App Challenge site](http://pebble.challengepost.com). As always feel free to ask more questions here in the comments, on [our forums](https://forums.getpebble.com/categories/developer-discussion) and to [@pebbledev](https://twitter.com/pebbledev)

Cheers!

* * *


---


---

# Installing the Pebble SDK just got simpler

Source: https://developer.repebble.com/blog/2014/02/21/oneline-sdkinstall/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 21 February 2014
- [Alexey Komissarouk](https://developer.repebble.com/blog/authors/alexey/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2014/02/21/oneline-sdkinstall.md#comments)

Until today, installing the Pebble SDK meant downloading and unzipping the SDK and arm tools, installing some python requirements and updating your bash\_profile.

### New and Improved

We've been working to make it easier to get started with the Pebble SDK. Starting today for OS X users, installing the SDK is as simple as running

> Since the release of SDK 3.0 we have removed the SDK installation script. Sorry for the inconvenience.

in your terminal. Of course, the [manual install guide](https://developer.repebble.com/sdk/install/mac/) for OS X is still available if you run into any issues or are more comfortable installing the requirements manually.

### Caveats

The Pebble SDK requires Python 2.7, as well as OS X 10.6 or later (10.8 or later is recommended). Support for automatic installation on linux distributions is on our roadmap as well.

Try out the one-line SDK install and let us know if you run into any issues by posting on the [SDK Installation Forum](https://forums.getpebble.com/categories/sdk-install) or [contacting us](https://developer.repebble.com/contact.md).

#### Note

> As part of the change, we now install our python dependencies through virtualenv rather than globally on your system, which should reduce the number of issues during installation.

* * *


---


---

# Pebble appstore is live!

Source: https://developer.repebble.com/blog/2014/02/03/Pebble-appstore-is-live/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 03 February 2014
- [Thomas Sarlandie](https://developer.repebble.com/blog/authors/thomas/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2014/02/03/Pebble-appstore-is-live.md#comments)

![](https://developer.repebble.com/assets/images/blog/available-on-ios.png)

This is a big day for Pebble developers and the wearable ecosystem in general! Almost one year after the first version of Pebble SDK, this morning we have released a new version of the Pebble iOS app including the Pebble appstore. For the first time in the history of wearable computing, users can browse and download third party apps: **your apps**.

This is an important milestone. First and foremost we want to thank you for your journey with us. In just 3 months since the first beta of SDK 2 you have blown us away with your talent and creativity!

Here are some answers to the most pressing questions:

- When will Android users get the Pebble appstore?

- Can I see how many people have downloaded my application?

Not yet, but we are collecting analytics and we'll make them available in the [developer dashboard](http://dev-portal.getpebble.com) very soon.

- When is the next update of JavaScript apps coming?

Tonight (that is Feb 3rd 2014 at 8pm PST) we will do another sweep of JavaScript apps and include them in version 2.0.1 of the iOS app. Please make sure you push to the appstore and publish your updated PBWs if you need to fix any bugs. You should not remove your previous releases.

The next update will come 24 hours after the publication of the 2.0.1 iOS app.

- What version of the iOS app should I use for development?

You should now delete any BETA version of the Pebble iOS app and use the app available in the Apple App Store for development. It includes the developer connection to deploy your apps to your Pebble. Remember to enable it in the iOS Settings.

- Known bug in DataLogging

There is one known issue in the 2.0.0 Pebble iOS app with datalogging. To make sure this bug is not triggered, we have disabled the datalogging APIs in the 2.0.0 firmware. Launching apps using these APIs will exit the app and show a message "\<AppName\> is not supported".

We will re-enable datalogging when the 2.0.1 iOS app is available on the App Store.

- PebbleKit iOS applications

We have released a [new version of PebbleKit iOS in SDK 2.0.0](https://developer.repebble.com/sdk/changelogs/2.0.0.md). You can use this version for development, it now supports armv7s, arm64 and x86\_64 architectures.

**Please do not use this version of PebbleKit to submit an application to Apple.** There is a known bug that can cause your application to crash when it's in the background. It will be fixed in an upcoming SDK release.

Join us on the [developer forums](https://forums.getpebble.com/categories/developer-discussion) to discuss any problems or share questions. If your question must remain private, you can [contact us](https://developer.repebble.com/contact.md). We are also listening on [@pebbledev](https://twitter.com/pebbledev).

Cheers! Cherie & Thomas - On behalf of Team Pebble

* * *


---


---

# Pebble SDK 2.0 BETA7

Source: https://developer.repebble.com/blog/2014/01/23/Pebble-SDK-BETA7/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 23 January 2014
- [Thomas Sarlandie](https://developer.repebble.com/blog/authors/thomas/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2014/01/23/Pebble-SDK-BETA7.md#comments)

Attention developers! Pebble SDK 2.0 BETA7 [just landed on the developer site](https://developer.repebble.com/sdk/download)! Go get it now and [do read the release notice](https://developer.repebble.com/sdk/changelogs/2.0-BETA7.md). iOS users will need to delete any existing Pebble app before they can upgrade.

Highlights of this new version:

- More random crashes fixed in the firmware
- Seriously improved datalogging on iOS (and some bugfixes on Android)
- Fixed the URL scheme to install Pebble applications. It did not work in Beta6.
- Added support for `getAccountToken()` in PebbleKit JS (iOS only at the moment)
- iOS application and PebbleKit iOS are now 64-bit compatible
- iOS application does not crash on iPhone 4 anymore
- Some breaking changes in PebbleKit iOS: We cannot use NSNumber categories in 64 bit because their size is unknown. We added a new PBNumber class. This class is returned if you use the NSNumber Pebble category.

The activity on the forums is at its peak and we have been killing bugs like crazy! Please keep them coming! We have never been so close to a release!

We will have another Pebble [virtual lab](https://pebbledev-virtuallab-0120.eventbrite.com) tomorrow morning from 9 to 12 PST (17 to 20 UTC). Join us! IRC Channel: #pebble on freenode.net.

[Download Pebble SDK 2.0 BETA7](https://developer.repebble.com/sdk/download)

## Pebble appstore checklist

Have you already submitted your app? Or are you about to submit? Here is a quick checklist for you:

- Is your application in the 'Published' state? Publishing a release is not enough. You need to click the 'Publish' button in the top right corner to make sure your app is visible. Please double-check this!

- If you had a 1.x version of your app, and did you provide the name and UUID of your 1.x app in the developer dashboard? This will allow us to automatically migrate your users to the 2.0 version of your app.

- Did you upload a header image for your app (not required for watchfaces)? If not, we provide the [Pebble appstore marketing materials](https://developer.repebble.com/guides/appstore-publishing/appstore-assets/) to help you.

- Did you upload at least one screenshot of your app? You can easily create a screenshot of your app by running 'pebble screenshot --phone \<ipaddress\>' or by selecting "Screenshot" from the compilation screen of [CloudPebble](https://cloudpebble.repebble.com/)

## In other news

- We will have a [Pebble Virtual Lab](http://pebbledev-virtuallab-20140131.eventbrite.com) session next Friday from 2PM to 5PM PST. This is a great opportunity for you to ask all of your burning questions!

- The [developer forums](https://forums.getpebble.com/categories/developer-discussion) are the best place to get assistance. You can also [contact us](https://developer.repebble.com/contact.md) if you can't find an answer on the forums.

* * *


---


---

# Pebble SDK 2.0 BETA6 - Season Finale?

Source: https://developer.repebble.com/blog/2014/01/17/Pebble-SDK-BETA6/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 17 January 2014
- [Thomas Sarlandie](https://developer.repebble.com/blog/authors/thomas/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2014/01/17/Pebble-SDK-BETA6.md#comments)

Another week and another release of Pebble SDK 2.0. In this version you will find that the iOS application now includes the Pebble appstore and will give you a chance to see how your application looks and feels with the new store. If you had a 1.x application, you should also make sure that the automatic upgrade works properly for your app.

Beta6 also brings more bugfixes to the Pebble firmware and you will find that it is more stable than previous releases. [Read the full Changelog](https://developer.repebble.com/sdk/changelogs/2.0-BETA6.md).

> **Attention iOS Users:**
> 
> - Before you install this version, you need to remove the Pebble app from your phone. You will need to reinstall all your JavaScript apps afterwards.
> - iPhone5S, iPad Air and Retina iPad Mini users will need to manually pair in the Settings of the phone.

[Download Pebble SDK 2.0 BETA6](https://developer.repebble.com/sdk/download/)

## JavaScript application deadline updated

We have postponed the JavaScript application deadline to Sunday January 19th at 11:59 pm PST. You have a bit more time to get your app in the store!

We got a lot of questions on the JavaScript/iOS deadline. We are glad to see so much interest! Here are the most common questions and answers:

- What do you mean by "the new iOS application will embed the source of all JavaScript apps available in the appstore"?

- If I upload a new version of my application with a new binary and a new JavaScript file, will my users get the new binary right away?

- If I miss the first deadline, how long will I have to wait for another update?

- Will the Pebble application allow users to download JavaScript apps from the web?

- As a developer, how will I be able to test and debug my application?

## Pebble appstore checklist

Have you already submitted your app? Or are you about to submit? Here is a quick checklist for you:

- Is your application in the 'Published' state? Publishing a release is not enough. You need to click the 'Publish' button in the top right corner to make sure your app is visible. Please double-check this!

- If you had a 1.x version of your app, did you provide the name and UUID of your 1.x app in the developer dashboard? This will allow us to automatically migrate your users to the 2.0 version.

- Did you upload a header image for your app (not required for watchfaces)? If not, we provide the [Pebble appstore marketing materials](https://developer.repebble.com/guides/appstore-publishing/appstore-assets/) to help you.

## Deep links to Pebble applications

You can link directly to a Pebble app or watchface in the Pebble appstore. Simply grab your Pebble application identifier in the URL of the developer dashboard and append it to: `pebble://appstore/`.

For example, if your application in the portal has the URL `https://dev-portal.getpebble.com/applications/52d396683e2e256b6c00001e`, then a deep-link for your app is `pebble://appstore/52d396683e2e256b6c00001e`.

This will work on iOS and Android, as long as the user has the 2.0 Pebble application installed. Installing applications through the Pebble appstore has many benefits:

- A better user experience, and one that is consistent with searching and installing from the store.
- Your application will be added to the Locker (The Pebble locker is a list of applications a user can easily swap in and out.)
- You, as a developer, will get detailed stats on downloads and usage of your application.
- We will automatically upgrade your app on Pebble when you publish an upgrade.

We strongly recommend you switch to this new model instead of directly installing PBWs.

## In other news

- We updated the [Design guide](https://developer.repebble.com/guides/appstore-publishing/appstore-assets/) with a section on designer resources that you can use to promote your Pebble applications.

- If you are not using JSHint now, you need to read our blog article on [Setting up JSHint for Pebble Development](https://developer.repebble.com/blog/2014/01/12/Using-JSHint-For-Pebble-Development.md)

- We will have a [Pebble Virtual Lab](http://pebbledev-virtuallab-0120.eventbrite.com) session next friday from 9 am to 12 PST, that is 16 to 20 UTC. Hopefully this timeframe will be more practical for those of you in Europe.

- The [developer forums](https://forums.getpebble.com/categories/developer-discussion) are the best place to get assistance. You can also [contact us](https://developer.repebble.com/contact.md).

- We’re still hiring like crazy right now and we’d love to have you come join us! Pebble is a fantastic place to work and there are countless opportunities for you to grow within the organization. Check out our [jobs page](https://www.getpebble.com/pages/jobs) for more details.

* * *


---


---

# Using JSHint for Pebble Development

Source: https://developer.repebble.com/blog/2014/01/12/Using-JSHint-For-Pebble-Development/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 12 January 2014
- [Thomas Sarlandie](https://developer.repebble.com/blog/authors/thomas/)
- [Beautiful Code](https://developer.repebble.com/blog/tags/beautiful-code/)
- [Comments](https://developer.repebble.com/blog/2014/01/12/Using-JSHint-For-Pebble-Development.md#comments)

In our post on [JavaScript Tips and Tricks](https://developer.repebble.com/blog/2013/12/20/Pebble-Javascript-Tips-and-Tricks.md) we strongly recommended the use of JSLint or [JSHint](http://www.jshint.com/) to help you detect JavaScript problems at compile time.

We believe JSHint can really increase the quality of your code and we will probably enforce JSHint correct-ness for all the apps on the appstore very soon. In this post we show you how to setup jshint and integrate it in your Pebble development process.

## Installing JSHint

JSHint is a modern alternative to JSLint. It is more customizable and you can install it and run it on your machine. This allows you to run JSHint every time you build your Pebble application and fix errors right away. This will save you a lot of install/crash/fix cycles!

JSHint is a [npm package](https://npmjs.org/package/jshint). NPM is included in all recent NodeJS installations. On Mac and Windows you can [download an installer package](http://nodejs.org/download/). On most Linux distribution, you will install nodejs with the standard package manage (`apt-get install nodejs`).

To install the JSHint package, run this command:

```
sudo npm install -g jshint
```

The `-g` flag tells npm to install this package globally, so that the `jshint` command line tool is always available.

## Configuring jshint

JSHint offers a large selection of options to customize its output and disable some rules if you absolutely have to. We have prepared a default configuration file that we recommend for Pebble development. The first half should not be changed as they are the rules that we may enforce on the appstore in the future. The second half is our recommended best practices but you can change them to suit your coding habits.

Save this configuration in a `pebble-jshintrc` file in your Pebble project.

```
/\* \* Example jshint configuration file for Pebble development. \* \* Check out the full documentation at http://www.jshint.com/docs/options/ \*/{// Declares the existence of a global 'Pebble' object"globals": { "Pebble" : true },// And standard objects (XMLHttpRequest and console)"browser": true,"devel": true,// Do not mess with standard JavaScript objects (Array, Date, etc)"freeze": true,// Do not use eval! Keep this warning turned on (ie: false)"evil": false,/\*\* The options below are more style/developer dependent.\* Customize to your liking.\*/// All variables should be in camelcase"camelcase": true,// Do not allow blocks without { }"curly": true,// Prohibits the use of immediate function invocations without wrapping them in parentheses"immed": true,// Enforce indentation"indent": true,// Do not use a variable before it's defined"latedef": "nofunc",// Spot undefined variables"undef": "true",// Spot unused variables"unused": "true"}
```

## Automatically running jshint

To automatically run jshint every time you compile your application, you will need to edit your `wscript` build file. This is the modified `wscript` file:

```

---

# Use the python sh module to run the jshint commandfrom sh importjshinttop='.'out='build'def options(ctx):ctx.load('pebble\_sdk')def configure(ctx):ctx.load('pebble\_sdk')# Always pass the '--config pebble-jshintrc' option to jshintjshint.bake(['--config','pebble-jshintrc'])def build(ctx):ctx.load('pebble\_sdk')# Run jshint before compiling the app.jshint("src/js/pebble-js-app.js")ctx.pbl\_program(source=ctx.path.ant\_glob('src/\*\*/\*.c'),target='pebble-app.elf')ctx.pbl\_bundle(elf='pebble-app.elf',js=ctx.path.ant\_glob('src/js/\*\*/\*.js'))
```

Now simply run `pebble build` and if there is anything wrong in your JS file, the build will stop and the errors will be displayed on the console. You won't believe how much time you will save!

## CloudPebble users

CloudPebble users are encouraged to download and install JSHint on their machine. You can use the [web interface](http://www.jshint.com/) and set most of the recommended options but you will never get 100% correctness because there is no way to declare an extra global variable (the `Pebble` object).

Good news is [CloudPebble is opensource](https://github.com/CloudPebble/CloudPebble/)! We would be happy to offer a brand new [Pebble Steel](http://www.getpebble.com/steel) to the developer who will submit and get through Katherine's approval a pull request to add jshint support in CloudPebble ;)

* * *


---


---

# Pebble SDK 2.0 BETA5 is now available!

Source: https://developer.repebble.com/blog/2014/01/10/Pebble-SDK-BETA5/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 10 January 2014
- [Cherie Williams](https://developer.repebble.com/blog/authors/cherie/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2014/01/10/Pebble-SDK-BETA5.md#comments)

We've had a pretty awesome start to 2014 and we couldn't have done it without you! First, we kicked off the year by sponsoring the wildly successful [AT&T Developer Summit hackathon](https://devsummit.att.com/), which was followed shortly after by our announcement of the new [Pebble Steel](https://rePebble.com/steel) during [CES](https://www.cesweb.org/). In addition, we announced that 2.0 will be publicly released along with the Pebble appstore at the end of January.

Have you [submitted your Pebble app](https://dev-portal.getpebble.com/) yet?

To prepare for the 2.0/appstore launch, we're releasing BETA5, an update that will make your apps run better than ever and will fix a lot of bugs that you've reported to us!

This version brings us critical fixes and improvements to the SDK and mobile apps:

- Fixed Android data logging bugs where data would get duplicated
- Merged data logging fixes for iOS that were supposed to be in BETA4 (sorry!)
- Added an end of session message on Android data logging
- Fixed accelerometer bugs where the accelerometer would stop sending data
- Changed the animation when switching from one watchface to the next
- ...and more! [Read the Full Changelog / Release Notes](https://developer.repebble.com/sdk/changelogs/2.0-BETA5.md)

Pebble 1.x apps are not compatible with Pebble SDK 2.0, but if you upload a 2.0 build of your application, we will automatically upgrade your users to the new version. To take advantage of this, you just need to submit your app to the [Pebble appstore](https://dev-portal.getpebble.com/) and add the Name and UUID of your 1.x apps.

Still having some issues and need some attention from the Pebble Developer Support team? Make sure to sign up for next week's [Open Lab](http://pebbledev-openlab-0117.eventbrite.com)! Not in the SF Bay Area? Sign up for our [Virtual Lab](http://pebbledev-virtuallab-0120.eventbrite.com) the following week!

Please don’t hesitate to [contact us](https://developer.repebble.com/contact.md) if you have any questions on the SDK.

> We’re also hiring like crazy right now and we’d love to have you come join us! Pebble is a fantastic place to work and there are countless opportunities for you to grow within the organization. Check out our [jobs page](https://www.getpebble.com/pages/jobs) for more details.

We hope the new year is off to a great start for you, and we can't wait to see where you take Pebble in 2014!

* * *


---


---

# Writing Pebble Apps On The Plane

Source: https://developer.repebble.com/blog/2014/01/08/Writing-Pebble-apps-on-the-plane/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 08 January 2014
- [Thomas Sarlandie](https://developer.repebble.com/blog/authors/thomas/)
- [Beautiful Code](https://developer.repebble.com/blog/tags/beautiful-code/)
- [Comments](https://developer.repebble.com/blog/2014/01/08/Writing-Pebble-apps-on-the-plane.md#comments)

![](https://developer.repebble.com/assets/images/blog/pebble-on-plane.jpg)

I love working on the plane. It is one of those rare place where I can spend 8 hours coding without being disturbed by emails, phone, etc. Here are a few tips to write Pebble apps in the air.

## 1. Download and Install the SDK

[CloudPebble](https://cloudpebble.repebble.com/) is awesome but unfortunately it will not work when you are not connected (and if you are using in-flight wifi, you will likely be disturbed by the usual suspects mentioned above).

Installing the Pebble SDK on a Mac or a Linux computer is very easy and should only take you a few minutes [following our instructions](https://developer.repebble.com/sdk.md). Make sure you do this before you get on the plane as some commands require Internet access.

## 2. Use the documentation packaged in the SDK

You may not know this but your local SDK install contains a full copy of the [API Reference](https://developer.repebble.com/docs/c.md). You can open it directly from the filesystem in your browser: `file:///Users/thomas/pebble-dev//Documentation/pebble-api-reference/modules.html`.

Another great way to read the documentation is to use [Dash](http://kapeli.com/dash) and the [Pebble doc bundle](http://partlyhuman.github.io/PebbleSdkDocset/Pebble.xml) provided by [Roger Braunstein](https://github.com/partlyhuman/PebbleSdkDocset).

You also get a full copy of the examples in `/Examples`.

## 3. Create your own local network

You really should use the `pebble` tool to push apps on your Pebble and debug them. To do that you need a wifi connection and the ability for different devices to communicate. I have tried a few options.

- Using an hotspot on the plane

If your plane is equipped with GoGo InFlight, just connect to the Wifi network. You do not need to pay. Your laptop and your mobile phone will get a local IP address and in my experience they can communicate perfectly with each other.

- Create a hotspot from your phone

On iOS this only works if you have the option enabled in your plan. Turn-on the "Personal Hotspot" and use Bluetooth, USB, or Wifi, to connect your laptop to your phone. Even in airplane mode, this works.

On Android use the "Tethering & Portable HotSpot" menu in the Settings to create a new hotspot. This is very reliable and will also allow you to connect an iOS device. Some Android devices only allow this if the airplane mode is off which of course is not an option.

- Create your own hotspot from your laptop

If there is no hotspot on the plane, you can create your own. On a Mac, just click on the Wifi icon, then _Create Network..._ and choose a name and password. Connect your mobile to that network.

Because you do not have a DHCP server, both the computer and the phone will wait for a bit before they automaticall assign IP address (in the form 169.254.xxx.xxx). To speed things up, you can use static addresses (192.168.0.1 and 192.168.0.2 for example).

This seems to only work with iOS. Unfortunately Android devices cannot connect to an Ad-Hoc wifi network.

Once the Wifi is up, you should be able to turn on the developer connection and use the `pebble` tool with the `--phone 192.168.x.x` option to ping your Pebble:

```
$ pebble ping --phone 192.168.43.1
```

&nbsp;

Enjoy!

* * *


---


---

# A once in a lifetime opportunity&#58; Pebble appstore launch

Source: https://developer.repebble.com/blog/2014/01/06/Pebble-appstore/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 06 January 2014
- 
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2014/01/06/Pebble-appstore.md#comments)

Dear Developers,

Have you submitted your apps to the Pebble appstore?

[Eric announced this morning at CES](https://blog.getpebble.com/?p=187) that the appstore will be officially released in late January. The 2.0 BETA period is coming to an end; users will soon get their hands on the amazing apps you have created.

Eric also announced a brand new Pebble: [Pebble Steel](https://rePebble.com/steel). We have a few to give away to the developer community. Keep reading for more information!

![Pebble Steel](https://developer.repebble.com/assets/images/blog/pebble-steel-1trio.png)

Appstore launches do not happen often and we all know this is a big opportunity; the first apps on the appstore will receive more downloads and attention than apps submitted at a later date. To prepare for this big day, we would like to share some tips and information:

## Submitting an application to the Pebble appstore

Submitting an application is a free and very easy process that only takes a few minutes. Just head to our [developer dashboard](https://dev-portal.getpebble.com) and upload your application and a few images.

We have prepared some resources to help you:

- [Publishing to the Pebble appstore guide](https://developer.repebble.com/guides/appstore-publishing.md)
- [Photoshop template for Pebble appstore assets](https://developer.repebble.com/guides/appstore-publishing/appstore-assets/)
- [Answer to some common questions](https://developer.repebble.com/blog/2013/12/18/All-Aboard-the-Pebble-app-store.md)
- [How to take screenshots with the `pebble` tool](https://developer.repebble.com/guides/tools-and-resources/pebble-tool.md)

If you are new to Pebble SDK 2.0 or need to upgrade (the latest release is BETA4), you will need:

- [Pebble 2.0 SDK bundle](https://developer.repebble.com/sdk.md)
- [Pebble 2.0 Firmware images](https://developer.repebble.com/sdk.md)
- [Pebble 2.0 iOS app](https://docs.google.com/a/pulse-dev.net/forms/d/14r3MHPsdH5ha-BCkfuquQuAKuQSEJLmxm--XXpBA8mg/viewform) (some info required, you will receive a download link shortly)
- [Pebble 2.0 Android app](https://developer.repebble.com/sdk.md)

## Automatic migrations

When users install the new Pebble mobile app, the list of apps installed on their Pebble will be downloaded and saved on the phone. The firmware will be automatically upgraded to 2.0 and the Pebble app will look for and install the 2.0 version of those apps from the Pebble appstore.

Matching of applications for the automatic upgrade is done on two criteria: Name and UUID. If you have written and published a Pebble 1.x application, make sure that you publish the 2.0 version of your app on the Pebble appstore and register the old name and old uuid of your 1.x app. If you are replacing several 1.x apps by one 2.0 app (this is often the case for watchfaces that had several variants and are now [configurable](https://developer.repebble.com/blog/2013/11/21/Using-PebbleKit-JS-Configuration.md)) you can provide several pairs of UUIDs and names.

> Please note that the UUID you need to provide in the store is a standardized UUID in the form: `550e8400-e29b-41d4-a716-446655440000`. UUID of 1.x apps were defined as an array of bytes, for example: `0x42, 0x33, 0x22, ...`. In both cases they are a 16 byte identifier and conversion from one format to the other is trivial; simply remove the `0x` prefixes and commas, and add the dashes.
> 
> For example the httpPebble UUID was: `{ 0x91, 0x41, 0xB6, 0x28, 0xBC, 0x89, 0x49, 0x8E, 0xB1, 0x47, 0x04, 0x9F, 0x49, 0xC0, 0x99, 0xAD }`
> 
> In the appstore format, it should be written `9141B628-BC89-498E-B147-049F49C099AD`.

## Deadline for JavaScript applications

As previously mentioned in [the appstore announcement](https://developer.repebble.com/blog/2013/12/18/All-Aboard-the-Pebble-app-store.md), the new iOS application will embed the source of all JavaScript apps available in the appstore. When iOS users browse the Pebble appstore, only the apps that have been bundled in the Pebble mobile app will appear (non-Javascript apps will appear normally).

**We will extract the JavaScript of all the appstore apps on January 9th at 23:59 PST.** If you are using PebbleKit JavaScript in your app, make sure your app is published on the store by this time.

## Beta versions and reporting bugs

We will continue releasing BETA versions of the 2.0 firmware and mobile apps as we have in the past. Your help finding and fixing bugs is extremely appreciated.

The forums are a great way to work together with other Pebble developers, so please consider posting there first. We review every post in the [Developer Discussions](https://forums.getpebble.com/categories/developer-discussion).

Two tips that go a long way towards helping us fix bugs faster:

1. If you encounter a bug or a crash, use the "Contact Support" button in the mobile apps to extract logs from your Pebble.

2. Make sure you provide very clear reproduction steps, along with the simplest code sample that can reproduce the issue.

## CloudPebble update

[@KatharineBerry](https://twitter.com/KatharineBerry) just pushed a [major update to CloudPebble](http://blog.cloudpebble.net/2013/12/sdk-2-0-developer-mode/) for SDK 2.0, so if you haven't used CloudPebble in awhile, definitely take some time to check out the new changes!

![CloudPebble installing app](http://blog.cloudpebble.net/wp-content/uploads/2013/12/Screen-Shot-2013-12-25-at-12.05.27.png)

CloudPebble now allows you to input your phone IP address and install an application over the air from your browser. You can also view a console with realtime logs from your app.

![CloudPebble logs](http://blog.cloudpebble.net/wp-content/uploads/2013/12/Screen-Shot-2013-12-25-at-12.09.05.png)

This is an excellent way to get started, and by far the best option for Windows developers. [Give it a try!](https://cloudpebble.net/)

## Check out Pebble Steel!

This update would not be complete without a word about [the new Pebble](https://rePebble.com/steel).

In terms of development, it is completely compatible with existing apps (same screen, same CPU, same memory, same bluetooth chip, etc). The only extra hardware is the RGB LED.

This new hardware is a beautiful piece of engineering and we want to share it with you our developers. We have reserved 4 Pebble Steels that we will send to the developer of:

- One working JavaScript app selected at random from apps published on the appstore before January 9th
- One working app selected randomly from published appstore apps that is a 1.x migration
- One working app selected at random from all published apps on the appstore, including watchfaces
- And the Pebble developer that sends the most useful bug report(s) prior to appstore launch (These bug reports must be posted to the forums under "Developer Discussion", with clear reproduction steps)

_This giveaway is limited to one Pebble per developer, and we reserve the right to disqualify apps that are fraudulent or that do not work._

Thanks for making Pebble so #awesome in 2013 - We are very excited to start 2014 with all of you and wish you a very Happy New Year!

Cherie and Thomas (for Team Pebble)

* * *


---


---

# Pebble Sdk Beta4

Source: https://developer.repebble.com/blog/2013/12/23/Pebble-SDK-BETA4/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 23 December 2013
- [Thomas Sarlandie](https://developer.repebble.com/blog/authors/thomas/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2013/12/23/Pebble-SDK-BETA4.md#comments)

Busy times for the Pebble elves! Beta3 last week, [the app store announcement](https://developer.repebble.com/blog/2013/12/18/All-Aboard-the-Pebble-app-store.md) on wednesday and now a new BETA! [Pebble SDK BETA4 is available on our website now](https://developer.repebble.com/sdk/download). Existing iOS developers will receive an email with a link to install it; if you are not on that list yet, please [fill the form](https://docs.google.com/a/pulse-dev.net/forms/d/14r3MHPsdH5ha-BCkfuquQuAKuQSEJLmxm--XXpBA8mg/viewform) to request it.

This version gets us even closer to an official 2.0 release with more fixes and improvements on the SDK and the mobile apps:

- Fixed a problem where the iOS app would get killed after a few minutes in the background
- Lots of DataLogging fix on the firmware and on Android
- Added timestamps on accelerometer samples
- Improved errors handling for PebbleKit JS apps on iOS and Android
- [Read the full Changelog / Release Notes](https://developer.repebble.com/sdk/changelogs/2.0-BETA4.md)

Pebble 1.x apps are not compatible with Pebble SDK 2.0 - but **if you upload a 2.0 build of your application, we will automatically upgrade your users to the new version**. To take advantage of this, you just need to submit your application in the [Pebble appstore](https://dev-portal.getpebble.com/) and add the Name and UUID of your 1.x apps.

We've also got a special treat for our designer friends! Today we're adding a new document to the Pebble library, the [Pebble UX Design Guide](https://developer.repebble.com/guides/design-and-interaction.md). This guide is written for designers and soon-to-be-designers of Pebble apps who want to create a cohesive user experience that works with the latest Pebble SDK functionality.

As always, please don't hesitate to [contact us](https://developer.repebble.com/contact.md) if you have any questions.

We wish you a very pleasant time with family and friends - And please, please, please, **upload your apps to the Pebble appstore!**.

#### Pebble JavaScript tips and tricks

We posted a new blog post on our website yesterday with tips and tricks to make the most out of PebbleKit JavaScript. Make sure you [read it!](https://developer.repebble.com/blog/2013/12/20/Pebble-Javascript-Tips-and-Tricks.md)

#### Last call! #ifihadpebble

We're running the [#ifihadpebble challenge](https://developer.repebble.com/blog/2013/11/20/Win-A-Pebble.md) until December 25th, so submit your app ideas for a chance to earn a free Pebble! We will also be announcing a number of developer challenges in the near future -- stay tuned to the [developer blog](https://developer.repebble.com/blog) for the latest news!

#### Open/Virtual Labs for Pebble Developers

We've started hosting our [open (in-person) labs](https://developer.repebble.com/blog/2013/11/03/Developer-News-and-Reddit-and-Open-Lab.md) and [virtual (online) labs](https://developer.repebble.com/blog/2013/12/03/Virtual-Lab-For-Pebble-Developers.md) and are really excited about the feedback we've been receiving. Our plan is to continue to host these weekly -- check the [developer blog](https://developer.repebble.com/blog) for announcements of dates and other details.

#### CES & AT&T Developer Summit Hackathon

If you're going to [CES](https://www.cesweb.org/) in January 2014, please do get in touch! We'd love to say hi and get you some Pebble goodies. We'll also be working hard the weekend before CES at the [AT&T Developer Summit Hackathon](https://devsummit.att.com/); stop by for a chance to hack on the Pebble and to win some amazing wearables prizes!

#### Come work with us at Pebble!

We're hiring like crazy right now and we'd love to have you come join us! Pebble is a fantastic place to work and there are countless opportunities for you to grow within the organization. Check out our [jobs page](https://www.getpebble.com/pages/jobs) for more details.

* * *


---


---

# Pebble Javascript Tips And Tricks

Source: https://developer.repebble.com/blog/2013/12/20/Pebble-Javascript-Tips-and-Tricks/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 20 December 2013
- team pebble
- [Beautiful Code](https://developer.repebble.com/blog/tags/beautiful-code/)
- [Comments](https://developer.repebble.com/blog/2013/12/20/Pebble-Javascript-Tips-and-Tricks.md#comments)

PebbleKit JavaScript is one of the most popular additions in Pebble SDK 2.0. We are already seeing lots of amazing apps being built that take advantage of http requests, configuration UI, GPS and local storage on the phone.

Here are some Tips & Tricks to get the most out of JavaScript in your Pebble apps.

### Lint it!

Use [JSLint](http://jslint.com/) ([GitHub](https://github.com/douglascrockford/JSLint)) to check that your Javascript is valid. JSLint with default settings has been successful in catching most of the JS errors that have been reported to us.

If you lint it, there's a much better chance that your app will run smoothly on both the Android and iOS platforms.

### Make the best use of your data storage

There are two types of storage that are used with the Pebble, persistent storage and local storage. [Persistent storage](https://developer.repebble.com/docs/c/Foundation/Storage.md "Storage") is available through a C API and saves data on Pebble. [Local storage](https://developer.repebble.com/guides/communication/using-pebblekit-js.md) is a JavaScript API and saves data on the phone. These two long-term storage systems are not automatically connected and you will need to use the [AppMessage](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage") or [AppSync](https://developer.repebble.com/docs/c/Foundation/AppSync.md "AppSync") API's to transfer data from one to the other.

Persistent storage is a key-value storage where the values are limited to 256 bytes and the total space used cannot exceed 4 kb. Persistent storage is not erased when you upgrade the app - but it is erased if you uninstall the app. (Please not that this will be true in Pebble SDK 2.0-BETA4 but was not before).

Local storage exists on your mobile phone and will persist between app upgrades. It is important that you periodically review the data that your app is storing locally and remove any data that is unneeded or no longer relevant. This can be especially important when your internal app data structures change in an update to your app, as your new code will be expecting data formatted in a deprecated form.

We strongly recommend that you version your data (adding a key `version` for example) so that a new version of your app can upgrade the format of your data and erase obsolete data..

### Check for ACK/NACK responses

It is imperative that you check for ACK/NACK responses to your last message between your Pebble and phone before initiating another message. Only one message can be sent at any one time reliably and if you try to send additional messages before ACK/NACK responses are received, you will start seeing failed messages and will have to resend them.

[Pebble-faces](https://github.com/pebble-examples/pebble-faces/blob/master/src/js/pebble-js-app.js) is a good example that includes a `transferImageBytes()` function that sends an image to Pebble, waiting for an ACK after each packet.

### Familiarize yourself with the Geolocation API

The W3C has [extensive documentation](http://www.w3.org/TR/geolocation-API/) on how to use the API, as well as best practices.

Please be aware that support of this API is dependent on the underlying OS and results may vary wildly depending on the type of phone, OS version and environment of the user. There are situations where you may not get a response right away, you may get cached data, or you may never get a callback from your phone.

We recommend that you:

- Always pass an error handler to `getCurrentPosition()` and `watchPosition()` - and test the error scenarios!
- Set up a timeout (with `setTimeout()`) when you make a geolocation request. Set it to 5 or 10 seconds and let the user know that something is wrong if the timeout fires before any of the callbacks.
- Take advantage of the different options you can pass to customize the precision and freshness of data.
- Test what happens if you disable location services on Pebble (on iOS, remove or refuse the authorization to get location, or turn off the iPhone's radio and Wifi ; on Android disable all the location services).
- On your watch app, communicate to the user when the system is looking for geolocation information, and gracefully handle the situation when Geolocation information is not available.

### Double check your strings for malformed data

Not all valid strings are valid in the context in which they're used. For instance, spaces in an URL are a bad idea and will throw exceptions. (It may also crash the iOS app in some earlier version of the SDK - Dont do it!) JSLint will not catch errors in quoted strings.

### Use the `ready` event

The `ready` event is fired when the JS VM is loaded and ready to run. Do not start network request, try to read localstorage, communication with Pebble or perform similar operations before the `ready` event is fired!

In practice this means that instead of writing:

```
console.log("My app has started - Doing stuff...");Pebble.showSimpleNotificationOnPebble("BadApp", "I am running!");
```

You should do:

```
Pebble.addEventListener("ready", function() {console.log("My app has started - Doing stuff...");Pebble.showSimpleNotificationOnPebble("BadApp", "I am running!");});
```

### Do not use recurring timers such as setInterval()

Your Pebble JavaScript can be killed at any time and you should not rely on it to provide long running services. In the future we may also limit the running time of your app and/or limit the use of intervals.

Follow these guidelines to get the most out of long running apps:

- Design your app so that it can be killed at any time. Save any important configuration or state in local storage when you get it - and reload it in the `ready` event.
- If you need some function to run at regular intervals, set a timer on Pebble and send a message to the JavaScript. If the JavaScript is dead, the mobile app will re-initialize it and run the message handler.
- Do not use `setInterval()`. And of course, do not use `setTimeout()` to simulate intervals.

### Identify Users using the PebbleKit JS account token

PebbleKit JavaScript provides a unique account token that is associated with the Pebble account of the current user. The account token is a string that is guaranteed to be identical across devices that belong to the user, but is unique to your app and cannot be used to track users across applications.

If the user is not logged in, the function will return an empty string (""). The account token can be accessed via the `Pebble.getAccountToken()` function call.

Please note that PebbleKit JavaScript does not have access to the serial number of the Pebble connected.

### Determine a User's timezone using a simple JS script

Pebble does not support timezones yet so when Pebble syncs the current time with your phone, it retrieves your local time and stores the local time as a GMT time (ex. 9AM PST -\> 9AM GMT), regardless of where you are located in the world.

If you need to get the current timezone in your app, you can use this simple JavaScript code snippet:

```
function sendTimezoneToWatch() {// Get the number of seconds to add to convert localtime to utcvar offsetMinutes = new Date().getTimezoneOffset() \* 60;// Send it to the watchPebble.sendAppMessage({ timezoneOffset: offsetMinutes })}
```

You will need to assign a value to the `timezoneOffset` appKey in your `appinfo.json`:

```
{
  ...
  "appKeys": {
    "timezoneOffset": 42,
  },
  ...
}
```

And this is how you would use it on Pebble:

```
#define KEY_TIMEZONE_OFFSET 42

static void appmsg_in_received(DictionaryIterator *received, void *context) {

  Tuple *timezone_offset_tuple = dict_find(received, KEY_TIMEZONE_OFFSET);

  if (timezone_offset_tuple) {
    int32_t timezone_offset = timezone_offset_tuple->value->int32;

    // Calculate UTC time
    time_t local, utc;
    time(&local);
    utc = local + timezone_offset;
  }
}
```

### Use the source!

We have a growing number of JS examples in the SDK and in our [`pebble-hacks`](https://github.com/pebble-hacks) GitHub account. Check them out!

You can also [search for `Pebble.addEventListener` on GitHub](https://github.com/search?l=&q=Pebble.addEventListener+in%3Afile&ref=advsearch&type=Code) to find more open-source examples.

## Best Practices for the JS Configuration UI

The new configuration UI allows you to display a webview on the phone to configure your Pebble watchface or app. Here are some specific recommendations to development of that UI.

If you have not read it yet, you might want to take a look at our [Using PebbleKit JS for Configuration](https://developer.repebble.com/blog/2013/11/21/Using-PebbleKit-JS-Configuration.md) blog post.

### Immediately start loading your Web UI

To avoid confusion, make sure UI elements are displayed immediately after the user clicks on settings. This means you should not do any http request or complex processing before calling `Pebble.openURL()` when you get the `showConfiguration` event:

```
Pebble.addEventListener("showConfiguration", function() {Pebble.openURL('http://www.example.com/mypebbleurl');});
```

If the UI rendering is delayed, the user will get no feedbacks for their action (a press on the configure icon) and this would result in a poor user experience.

### Apply mobile & web best practices

There is a lot of information on the web on how to build webpages that display nicely on mobile devices. iOS and Android both use WebKit based browsers which makes things easier, but it is safe to assume that you will never get the exact same look - and you will always need to test on both platforms. Even if you do not own both devices, you can use the built-in browser in the iOS or Android emulators to test your configuration webpage.

Also consider using framework such as [JQuery Mobile](http://jquerymobile.com/) or [Sencha Touch](http://www.sencha.com/products/touch/) to make your life easier. They provide easy to use components and page templates. If you do not want to write any html, [setpebble.com](http://www.setpebble.com) is another great option that we have [discussed on the blog](https://developer.repebble.com/blog/2013/12/02/SetPebble-By-Matt-Clark.md) previously.

### Be prepared for the network to be unreachable during a UI configuration attempt

UI configuration HTML is not stored locally on the phone and must be accessed from a hosted server. This introduces situations where a user's phone may not be connected to the network successfully, or your server may be unreachable, in which case the UI configuration screen will not load.

In this scenario, a user will likely cancel the configuration load, which means a blank string is returned to your application `webviewclosed` event. Your watchapp should be designed to handle this such that the watchapp does not erase all settings or crash.

### Display existing settings

When displaying your configuration UI, remember to pass existing settings to the webview and use them to pre-populate the UI!

### Name your configuration submission button "Save"

If you want to ensure that the settings a user has entered are saved correctly, make sure you call your button _Save_ so users understand that it is required to save data. If your configuration page is long, consider putting the _Save_ button at both the top and bottom of the page.

If the user clicks the Exit button (X), a blank string will be passed back to your application. You should be prepared to handle a blank string should a user decide to cancel the configuration process.

### Prompt users to complete app configuration in your Pebble app

Users may not be aware that they need to complete a configuration for your watchapp. It is best to advise users in the watchface or watchapp to go to their phone and configure your app before proceeding.

Use persistent storage or local storage to save a token indicating the user has completed configuration, and consider putting a version string in, to allow you to track which version of your configuration webpage the user has accessed (to assist future upgrades of your app).

## Questions? More tips?

Have more questions? Or want to share more tips? Please post them in the comments below!

* * *


---


---

# All Aboard the Pebble appstore

Source: https://developer.repebble.com/blog/2013/12/18/All-Aboard-the-Pebble-app-store/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 18 December 2013
- [Thomas Sarlandie](https://developer.repebble.com/blog/authors/thomas/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2013/12/18/All-Aboard-the-Pebble-app-store.md#comments)

We are extremely excited to announce the Pebble appstore! Many of you, as developers, have asked for it and we are happy to announce that it will go live with Pebble SDK 2.0 early next year.

Pebble appstore will be included in the official Pebble smartphone application and will be the first place where Pebble users look for Pebble apps. For developers, the Pebble appstore is the best way to promote and distribute your Pebble applications to users.

![Pebble appstore devices](https://developer.repebble.com/assets/images/blog/pebble-appstore-devices.png)

The Pebble appstore includes watchfaces and 6 app categories for Daily, Remotes, Sports & Fitness, Notifications, Tools & Utilities and Games. In each category, we will feature a selection of the best as well as new apps.

![Pebble appstore categories](https://developer.repebble.com/assets/images/blog/pebble_appstore_categories.png)

If your Pebble app requires a companion iOS or Android app, you can also include links to Google Play or the Apple App Store to help users find your app. If you have built an iOS or Android app that leverages the Pebble Sports API and does not require a specific Pebble app to be installed on Pebble, you can also add an entry in the Pebble appstore that links to your native app.

[As you know](https://developer.repebble.com/blog/2013/11/06/A-New-Era-of-Apps.md), Pebble 1.x apps will not run on the 2.0 firmware. To facilitate the migration for users, we will automatically upgrade existing Pebble apps on a user’s Pebble when upgrading the new firmware. In order to take advantage of this, you will need to have your new app be ported to the 2.0 SDK, submit your 2.0 app to the appstore and register your 1.x UUID in your 2.0 appstore profile.

Submitting an application on the Pebble appstore is free and open to everyone. To get started:

1. Read the [_Appstore Publishing_](https://developer.repebble.com/guides/appstore-publishing.md) guides.
2. Join the [developer dashboard](http://dev-portal.getpebble.com/).

![An application on the Pebble Developer Dashboard](https://developer.repebble.com/assets/images/blog/pebble_appstore_webportal.png)

More information and answers to common questions after the break!

### What is the developer dashboard?

The developer dashboard is the web application that developers use to publish an iOS or an Android application to the Pebble appstore. The URL for the developer dashboard is [https://dev-portal.getpebble.com](https://dev-portal.getpebble.com). Access to the developer dashboard is free.

### Will you validate / approve applications?

All applications need to conform to the Pebble appstore [Developer Agreement](https://dev-portal.getpebble.com/developer/agreement). We will not pre-validate apps but reserve the right to take down any app that does not conform.

### Does the appstore support paid applications?

No, not at this time. You can however submit applications that work with an iOS or Android companion app and charge for the mobile apps in the Apple App Store or Google Play! Pebble appstore allows you to add convenient links to your Companion mobile app.

### How do I get my application in one of the featured collections?

Submit your application on the store and make sure it is “published”. You can then [contact the devsupport team](https://developer.repebble.com/contact.md) to discuss featuring your app.

### How will JavaScript apps be distributed to iOS users?

The Pebble iOS application cannot execute code downloaded from the Internet so we will package the JavaScript code of all Pebble appstore apps and include them in the official Pebble iOS app.

### What about mypebblefaces.com?

We are immensely grateful for the awesome work done by Jason Smyth of MyPebbleFaces.com. His contribution to the community is invaluable, as well as other individuals that have contributed significantly on the app discovery and installation front. We want to continue to encourage these efforts.

Third party app stores will still work for 2.0 users and we will not prevent or block installation of applications by 3rd party websites. We hope to serve the needs of the majority of our users and look forward to new ideas being implemented by the community in third party services.

To show our support for the particular effort put into MyPebbleFaces.com, Pebble made a donation to The Neuromuscular Center, the association that supported the cost and energy of running MyPebbleFaces.com.

* * *


---


---

# Open Lab For Pebble Developers

Source: https://developer.repebble.com/blog/2013/12/17/Open-Lab-For-Pebble-Developers/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 17 December 2013
- [Cherie Williams](https://developer.repebble.com/blog/authors/cherie/)
- [#makeawesomehappen](https://developer.repebble.com/blog/tags/makeawesomehappen/)
- [Comments](https://developer.repebble.com/blog/2013/12/17/Open-Lab-For-Pebble-Developers.md#comments)

Hi Pebblers!

We're really looking forward to our next open lab that we're hosting at Pebble HQ this Friday. If you haven't had a chance yet to join an open lab (in-person) or a virtual lab (online), this is your chance! This is a great opportunity for you to hack on your latest projects and receive help from our developer evangelists, Thomas and Cherie.

##### DATE

Friday, December 20, 2013

##### TIME

3PM-6PM PST

##### PLACE

Pebble HQ

Please RSVP for this event here:

[![Eventbrite - Open Lab for Pebble Developers](http://www.eventbrite.com/custombutton?eid=9635216191)](http://www.eventbrite.com/e/open-lab-for-pebble-developers-registration-9869644372?aff=BlogPost20131217)

Still haven't had a chance to try out the SDK?  
[Download](https://developer.repebble.com/sdk.md) the SDK, check out the [documentation](https://developer.repebble.com/guides.md), and [get hacking](https://developer.repebble.com/getting-started/)!

* * *


---


---

# Sdk Beta3 Now Available

Source: https://developer.repebble.com/blog/2013/12/12/SDK-BETA3-Now-Available/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 12 December 2013
- cherie & thomas
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2013/12/12/SDK-BETA3-Now-Available.md#comments)

This holiday season is off to a great start and the Pebble community is getting larger every day! We wanted to take the time today to thank you all for your ongoing support and feedback on the Pebble SDK, and more importantly, for sticking with us through all of the bugs and issues. You are the most amazing people we could have to work with -- thanks!!!

Just a quick reminder: Pebble 2.0 will be released to all Pebble users soon. We announced the 2.0 SDK back in November, but you can still view the original [presentation](http://www.youtube.com/watch?v=uoVX2ibCFXw&feature=youtu.be) ([or just the slides](http://www.slideshare.net/pebbledev/announcing-pebble-sdk-20)). Pebble 1.x applications are not compatible with this new major release. You will need to upgrade your apps to prepare for the 2.0 launch. However, as you go through the process of porting your apps, we're here to help you! Please don't hesitate to [contact us](https://developer.repebble.com/contact.md) if you have any questions and we'd love to hear about when you complete your 2.0 apps. Please send us an email when you're done so we can help you share your Pebble app with Pebblers everywhere!

Today we are releasing an update to the 2.0 beta that fixes a lot of bugs and introduces a few new features. The full [release notes](https://developer.repebble.com/sdk/changelogs/2.0-BETA3.md) are available on our website, but the key changes in this version are:  
 \* The iOS app fixes a number of data logging issues, along with the developer connection bug.  
 \* The Android app fixes a large number of JS-related bugs.  
 \* The Android app fixes a bug where all messages sent to Android would be automatically acknowledged. Your application should acknowledge its own app messages.  
 \* Some new user features in the firmware, such as notification settings (do not disturb), and better alarms  
 \* Lots of small UI and stability fixes in Pebble

#### [Download & Install the Latest SDK](https://developer.repebble.com/sdk/download/)

If you are an iOS developer and you haven't already downloaded the beta iOS mobile app, please complete [this form](https://docs.google.com/a/pulse-dev.net/forms/d/14r3MHPsdH5ha-BCkfuquQuAKuQSEJLmxm--XXpBA8mg/viewform) to get access. If you already completed the form, you will be receiving an update automatically, within the next 24 hours.

#### Help us continue to improve Pebble 2.0!

We opened several threads on the forums in November to help you report bugs or issues. Please continue to report anything suspicious in these specific threads to guarantee that we see them quickly.  
 \* [Feedback on Pebble 2.0 User Experience](https://forums.getpebble.com/discussion/8533/pebble-2-0-beta-feedback-on-user-experience)  
 \* [Feedback on Pebble 2.0 JavaScript APIs](https://forums.getpebble.com/discussion/8531/pebble-2-0-beta-feedbacks-on-pebblekit-javascript)  
 \* [Feedback on Pebble 2.0 DataLogging API](https://forums.getpebble.com/discussion/8532/pebble-2-0-beta-feedback-on-datalogging)  
 \* [Feedback on Pebble 2.0 AppMessage](https://forums.getpebble.com/discussion/8534/pebble-2-0-beta-feedback-on-appmessage)

#### Still need a Pebble for development?

We're running the [#ifihadpebble challenge](https://developer.repebble.com/blog/2013/11/20/Win-A-Pebble.md) until December 25th, so submit your app ideas for a chance to earn a free Pebble! We will also be announcing a number of developer challenges in the near future -- stay tuned to the [developer blog](https://developer.repebble.com/blog) for the latest news!

#### Open/Virtual Labs for Pebble Developers

We've started hosting our [open (in-person) labs](https://developer.repebble.com/blog/2013/11/03/Developer-News-and-Reddit-and-Open-Lab.md) and [virtual (online) labs](https://developer.repebble.com/blog/2013/12/03/Virtual-Lab-For-Pebble-Developers.md) and are really excited about the feedback we've been receiving. Our plan is to continue to host these weekly -- check the [developer blog](https://developer.repebble.com/blog) for announcements of dates and other details.

#### CES & AT&T Developer Summit Hackathon

If you're going to [CES](http://www.cesweb.org/) in January 2014, please do get in touch! We'd love to say hi and get you some Pebble goodies. We'll also be working hard the weekend before CES at the [AT&T Developer Summit Hackathon](https://devsummit.att.com/); stop by for a chance to hack on the Pebble and to win some amazing wearables prizes!

#### Come work with us at Pebble!

We're hiring like crazy right now and we'd love to have you come join us! Pebble is a fantastic place to work and there are countless opportunities for you to grow within the organization. Check out our [jobs page](https://www.getpebble.com/pages/jobs) for more details.

* * *


---


---

# Virtual Lab For Pebble Developers

Source: https://developer.repebble.com/blog/2013/12/03/Virtual-Lab-For-Pebble-Developers/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 03 December 2013
- [Cherie Williams](https://developer.repebble.com/blog/authors/cherie/)
- [#makeawesomehappen](https://developer.repebble.com/blog/tags/makeawesomehappen/)
- [Comments](https://developer.repebble.com/blog/2013/12/03/Virtual-Lab-For-Pebble-Developers.md#comments)

Hi Pebblers!

We had a blast at the first open lab that we hosting at Pebble HQ last Friday. We know many of you were interested in joining, but perhaps you don't live in the area, or you just weren't able to make it; to help with this, we're now announcing our first Virtual Lab for Pebble Developers! This is a great opportunity for you to hack on your latest projects and receive help from our developer evangelists, Thomas and Cherie, in an online setting.

##### DATE

Friday, December 13, 2013

##### TIME

3PM-6PM PST

##### PLACE

irc.freenode.net #pebble (we'll move into a Hangout if we find we need to)

We would greatly appreciate an RSVP, just so we know how many developers we'll be working with. To RSVP:

[![Eventbrite - Virtual Lab for Pebble Developers](http://www.eventbrite.com/custombutton?eid=9635216191)](http://www.eventbrite.com/event/9635216191?ref=ebtnebregn)

Still haven't had a chance to try out the SDK?  
[Download](https://developer.repebble.com/sdk.md) the SDK, check out the [documentation](https://developer.repebble.com/guides.md), and [get hacking](https://developer.repebble.com/getting-started/)!

* * *


---


---

# Setpebble By Matt Clark

Source: https://developer.repebble.com/blog/2013/12/02/SetPebble-By-Matt-Clark/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 02 December 2013
- Matt Clark (SetPebble)
- [At the Pub](https://developer.repebble.com/blog/tags/at-the-pub/)
- [Comments](https://developer.repebble.com/blog/2013/12/02/SetPebble-By-Matt-Clark.md#comments)

The last Developer Blog post introduced the JS configuration utility, and included some screenshots from [SetPebble.com](http://setpebble.com). Thomas and Cherie of Pebble asked me to guest blog about SetPebble and JS configuration, so here goes.

When I started creating Pebble apps, developers were publishing 2, 4, even 8 versions of their apps to cover different flavors such as screen inversion, text size, etc. Soon after publishing my Fair Weather app, I received requests to switch the units to Celsius, wind speed to meters, etc. Not wanting to create umpteen versions, I learned how to uniquely identify Pebbles when they accessed the Internet. Therefore when my server transmits weather information to the Pebble watch, it also delivers customizable settings such as the temperature units.

The website I created ([SetPebble.com](http://setpebble.com)) is designed to store customizable settings for Pebble users. Users can enter their serial number, and then they can choose their customized settings.

For Pebble SDK 2.0, Pebble apps can now store settings in persistent storage within the Pebble smart phone app. On the Pebble smart phone app, configurable apps now display a gear (Android) or round button (iOS) in the app list. Clicking on this button launches a web view which can be used to select custom settings.

So why is [SetPebble.com](http://setpebble.com) needed for SDK 2.0 if settings can be stored locally? There are many reasons, and the first of all is that the settings are safe in the cloud and survive the installing and deinstalling and app crashes. Users can control their settings from any web browser, and even password-protect their settings. Developers get a fast and convenient method for adding custom settings to their Pebble apps and watchfaces, plus have summary reports regarding usage.

I can add custom settings to an app in a matter of minutes using the setup screens at [SetPebble.com](http://setpebble.com). One cool feature is being able to communicate with your Pebble users: a setting may be classified as “hidden” and I use this for setting a version number. If one of my SetPebble-enabled apps receives a setting with a version number higher than the current version, then an “update available” message is displayed on the screen.

I have opened up [SetPebble.com](http://setpebble.com) to any developer wishing to easily add custom settings for their app or watch face. For developers, the benefit is convenience and usage tracking, since SetPebble has a dashboard per app showing usage. For users they receive a consistent and quality experience for configuring their Pebble, and they also have the option of configuring their options through any web browser if they choose to enter their serial number.

One caveat to developers is that the JS configuration utility is still in beta. All my SDK 2.0 apps are working great in iOS, but the web views are not always launching in Android. A future SDK 2.0 beta release should solve this issue.

Why did I create [SetPebble.com](http://setpebble.com) and open up this service to other developers? The short answer is passion. Developing for the Pebble is fun and challenging, and the positive user feedback is satisfying. And Pebble development is turning into a family affair - my 11-year-old son thought of the idea for [Bot Buddy](http://setpebble.com/info?app=24) and helped with the design.

Please refer to these resources for examples of using the JS configuration with [SetPebble.com](http://setpebble.com):  
 SetPebble Developer page: [http://setpebble.com/developers](http://setpebble.com/developers)  
 Sample SetPebble-enabled Simplicity Watchface: [http://github.com/SetPebble/Simplicity2](http://github.com/SetPebble/Simplicity2)  
 Readme file with Screenshots: [https://github.com/SetPebble/Simplicity2/blob/master/README.md](https://github.com/SetPebble/Simplicity2/blob/master/README.md)

Happy Pebbling!  
 Matt Clark

* * *


---


---

# Top Pebble Sdk 2.0 Apps

Source: https://developer.repebble.com/blog/2013/11/07/Top-Pebble-SDK-2.0-Apps/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 07 November 2013
- [Cherie Williams](https://developer.repebble.com/blog/authors/cherie/)
- [#makeawesomehappen](https://developer.repebble.com/blog/tags/makeawesomehappen/)
- [Comments](https://developer.repebble.com/blog/2013/11/07/Top-Pebble-SDK-2.0-Apps.md#comments)

Yesterday, we announced the beta release of our 2.0 SDK and got overwhelmingly helpful feedback from all of you. Today, we are equally excited to announce that your favorite apps are now also available on v2.0, ready to download! We contacted some of the developers to get their feedback on the new SDK, along with some tips and tricks for those of you that are just starting out with the new Pebble SDK.

Apps: [7-Minute Workout](#seven-minute-workout) | [WatchNote](#watchnote)  
 Apps (iOS Only): [Smartwatch+](#smartwatch+-and-smartstatus) | [Smartwatch Pro for iOS](#smartwatch-pro-for-ios) | [SmartStatus](#smartwatch+-and-smartstatus) | [PebbleCam](#pebblecam)  
 Apps (Android Only): [Canvas for Pebble](#canvas-for-pebble) | [Glance for Pebble](#glance-for-pebble) | [Music Boss for Pebble](#music-boss-for-pebble) | [Pebble Notifier](#pebble-notifier) | [Pebble Tasker](#pebble-tasker)  
 Watchfaces: [Dotz](#dotz-watchface-fancy-watchface-maurice-watchface-modern-watchface) | [Fancy](#dotz-watchface-fancy-watchface-maurice-watchface-modern-watchface) | [Maurice](#dotz-watchface-fancy-watchface-maurice-watchface-modern-watchface) | [Modern](#dotz-watchface-fancy-watchface-maurice-watchface-modern-watchface) | [Noms](#noms) | [Revolution](#revolution)

* * *

#### Smartwatch Pro for iOS

[Max Bäumle](http://appstore.com/smartwatchproforpebble)  
 A companion application for your phone that provides useful additional functionality with your Pebble watch including displaying upcoming calendar events, your Twitter timeline, volume control and more.  
[![](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/smartwatchpro.jpeg)](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/smartwatchpro.pbw)  
[Download](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/smartwatchpro.pbw)

###### Current/Future 2.0 Features:

I am planning to implement Event Services and persistent storage for various parts of the application.

###### Time to Port:

2 days for migrating from 1.x to 2.0 without adding new features.

###### Thoughts on SDK:

Overall, the new SDK feels much more mature than the 1.x preview. Feature-wise, dynamic memory allocation is definitely among my personal favorites since it opens up the possibility to implement more innovative features in the future. Improved SDK installation process, rewritten quick start guides and sample code will make it a lot easier for starters to get familiar with development for the Pebble watch platform.

###### Tips:

Refer to the 2.0 migration guide if you are converting an existing project. The `pebble` command line tool will come in handy for that as well. Do not hesitate to [contact Pebble developer support](https://developer.repebble.com/contact.md) or Twitter (@PebbleDev) if you are getting stuck. I can assure you they will do their best to help you out with any request

* * *

#### Seven-Minute Workout

[Alex Kennberg](http://kennberg.com/7min)  
 Personal guide through the high-intensity 7 minute workout as was featured in the New York Times.  
[![](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/7-minscreen.png)](http://kennberg.com/7min/)  
[Download](http://kennberg.com/7min/)

###### Time to Port:

1 hour

###### Thoughts on SDK:

Great documentation, polished APIs, and solid foundation for more features.

* * *

#### Music Boss for Pebble

[Reboot's Ramblings](http://musicboss.ca)  
 Adjust volume while listening to music, change music apps and even launch your current music app right from your Pebble.  
[![](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/musicbossscreen.png)](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/musicboss.pbw)  
[Download](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/musicboss.pbw)

###### Current/Future 2.0 Features:

I am planning on using tap events for some new features, but wanted to make sure users were able to transition to the new OS without issues and still be able to use the Music Boss they know and love

###### Thoughts on SDK:

The Pebble team is really trying to make coding for the Pebble Smart watch easier for developers. They are cleaning up certain design architectures and streamlining the app build and install tools. It's never been better to start coding for the Pebble.

###### Tips:

If you are stuck, check the forums, if you are still stuck, reach out to other Pebble developers. My experience has been that we (and they) are very willing to help fellow devs.

* * *

#### Pebble Tasker

[Hernan Cosi - KodeK Apps](https://play.google.com/store/apps/details?id=com.kodek.pebbletasker&hl=en)  
 Allows you to control your Android phone through Tasker directly from your watch.  
[![](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/taskerscreen.png)](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/tasker.pbw)  
[Download](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/tasker.pbw)

###### Current/Future 2.0 Features:

None yet, but there are a few new features planned.

###### Time to Port:

Less than a weekend. Could be done in just a few hours now that I'm familiar with the new API.

###### Thoughts on SDK:

By far my favorite feature is the new 'pebble' tool and all its new functionality. Run 'pebble build && pebble install' to quickly deploy your app's latest changes.

###### Tips:

'pebble --debug logs' will be incredibly useful if you're working with AppMessage packets.

* * *

#### Smartwatch+ and SmartStatus

[Robert Hesse](http://smartwatchplusios.appspot.com)  
 Companion app that enhances the Pebble experience for iOS users | Watch face for Smartwatch+  
[![](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/smartwatchplus.gif)](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/smartwatchplus.pbw)  
[Download](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/smartwatchplus.pbw)  
[![](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/smartstatus.gif)](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/smartstatus.pbw)  
[Download](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/smartstatus.pbw)

###### Current/Future 2.0 Features:

BluetoothConnectionService, malloc, Persistent Storage

###### Time to Port:

~8h

###### Thoughts on SDK:

malloc allows to pack much more capable apps into the app size limit

###### Tips:

Use malloc!

* * *

#### WatchNote

[Leistner Apps](http://www.facebook.com/Watchnote)  
 Create, edit and send multiple notes from your smartphone to your wrist.  
[![](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/watchnotescreen.png)](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/watchnote.pbw)  
[Download](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/watchnote.pbw)

###### Current/Future 2.0 Features:

At the moment we don't use 2.0 features

###### Time to Port:

about 8 to 10 hours

###### Thoughts on SDK:

I like the massive amount of new possibilities.

* * *

#### Glance for Pebble

[Finebyte](http://www.finebyte.co.uk)  
 Glance gives fast access to the information you need and enables quick responses to messages right from your Pebble.  
[![](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/glance.gif)](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/glance.pbw)  
[Download](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/glance.pbw)

###### Current/Future 2.0 Features:

Bluetooth connection monitoring and Battery status. Tap gestures are coming!

###### Time to Port:

Just over a week

###### Thoughts on SDK:

Getting more access to the Pebble hardware - both the basics like BT and battery, and some new fun toys like the accelerometer.

###### Tips:

Be careful with your memory allocation - remember you need to check your \_creates and allocations were successful!

* * *

#### Canvas for Pebble

[Steve Penna](http://pebblecanvas.blogspot.co.uk/)  
 Design and share dynamic Pebble watch-faces on your Android phone  
Coming Soon

###### Current/Future 2.0 Features:

Persistent storage, dynamic memory allocation, watch state (bluetooth connection / battery), utility functions (e.g. atoi), proper debugging via websockets

###### Time to Port:

A few days to do a basic port, many weeks to add cool new features based on the new capabilities (including updates to the Android app)

###### Thoughts on SDK:

Dynamic memory allocation and persistent storage - I can't decide between the two but they are the most liberating features in the 2.0 SDK! The new debugging features are incredibly useful (e.g. pebble install, pebble logs), in combination with the app\_log functionality.

###### Tips:

Use debug liberally and #IFDEF it for when you get everything working ;)

* * *

#### Pebble Notifier

[Dattas Moonchaser](https://github.com/dattas/pebble-notifier)  
 Sends any notification from your Android phone to your Pebble.  
 ![](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/notifierscreen.png)

###### Thoughts on SDK:

I am quite excited to see persistent storage!

* * *

#### PebbleCam

[Heiko Behrens & Marcel Jackwerth](http://PebbleCam.com)  
 Stream your iPhone's camera to your Pebble and take high quality pictures remotely.  
[![](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/pebblecamscreen.png)](http://pebblecam.com/pebble-2-0-firmware)  
[Download](http://pebblecam.com/pebble-2-0-firmware)

###### Current/Future 2.0 Featues:

Better tool chain to automatically build the Pebble app whenever the iOS app is being compiled.

###### Time to Port:

Less than three hours.

###### Thoughts on SDK:

The Pebble SDK 2.x is far more convenient and faster to develop with - simpler setup, hassle-free deployment and more comfortable testing.

###### Tips:

Have a look at the JavaScript Framework, that's a huge opportunity - no need for an additional mobile app, always-running app that can retrieve and crunch data from the web, a simplified installation and configuration for Pebble's end users.

* * *

#### Dotz Watchface | Fancy Watchface | Maurice Watchface | Modern Watchface

Łukasz Zalewski  
 Animated watchface which wont eat your battery | Fancy look analogue watchface | Pointy look analogue watchface | Modern look analogue watchface  
[![](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/dotz.gif)](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/dotz.pbw)  
[Download](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/dotz.pbw)  
[![](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/fancy.png)](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/fancy.pbw)  
[Download](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/fancy.pbw)  
[![](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/maurice.png)](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/maurice.pbw)  
[Download](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/maurice.pbw)  
[![](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/modern.png)](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/modern.pbw)  
[Download](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/modern.pbw)

###### Current/Future 2.0 Features:

Will be coming in the future

###### Time to Port:

4 hours | 1 hour | 1 hour | 1 hour

###### Thoughts on SDK:

Cleaning up workspace for pebble projects, my pebble projects now have much nicer structure and code is easier to read.

###### Tips:

Remember to initialize the accelerometer service handler properly even if you're using only the accel\_service\_peek, or your application will keep on crashing.

* * *

#### Revolution

[Douwe Maan](http://www.douwemaan.com)  
 Beautiful watchface with big, clear digits and smooth animations.  
[![](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/revolution.png)](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/revolution.pbw)  
[Download](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/revolution.pbw)

###### Time to Port:

2 hours

###### Thoughts on SDK:

The new JavaScript and persistence frameworks open a world of possibilities for new Pebble apps

* * *

#### Noms

[Fazli Sapuan](https://github.com/fuzzie360/pebble-noms)  
 Watch face "noms" the time every minute.  
[![](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/noms.gif)](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/noms.pbw)  
[Download](http://pebble-static.s3.amazonaws.com/watchfaces/beta20/apps/noms.pbw)

###### Time to Port:

15 mins

###### Thoughts on SDK;

The workflow is more streamlined and API is saner than ever before.

* * *

Stay up-to-date with the latest Pebble developer news with [RSS](https://developer.repebble.com/atom.xml)!

* * *


---


---

# Meet The Pebble Developer Evangelists

Source: https://developer.repebble.com/blog/2013/10/29/Meet-the-Pebble-Developer-Evangelists/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 29 October 2013
- [Cherie Williams](https://developer.repebble.com/blog/authors/cherie/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2013/10/29/Meet-the-Pebble-Developer-Evangelists.md#comments)

Hi Pebblers!

It’s been awhile since our last update to the developer’s blog, but we have some exciting news to share!

As many of you have probably noticed, the developer evangelism team here at Pebble has been growing over the last few months and we’re excited to introduce our newest additions!

![](https://developer.repebble.com/assets/images/blog/cherie_and_thomas.jpg)

[Thomas Sarlandie](http://www.sarfata.org/) joined Pebble in early July, traveling all the way from Senegal to be with us. Thomas grew up in France with a passion for computers and the Internet and prior to joining Pebble, co-founded and was CTO of Backelite, a leading french mobile development agency. He enjoys [writing books](http://www.amazon.fr/Programmation-Conception-publication-dapplications-iPhone/dp/2212136390), building robots, long distance amateur radio, hacking kernel drivers and doing security testing. When not in front of a computer, he sails, takes pictures and tries to understand Yoga. Some of you already met him at the August Pebble Developer Retreat, but if you didn’t, say hello to [@sarfata](https://twitter.com/sarfata)!

Cherie Williams joined Pebble in mid October. Her first exposure to programming happened at an early age when her dad handed her [Basic Computer Adventures](http://www.atariarchives.org/bca/). She went on to study Electrical Engineering in college, where she founded and led the UC Davis team that participated in the [DARPA Grand Challenge](http://en.wikipedia.org/wiki/DARPA_Grand_Challenge). Her recent professional life has included lots of Ruby on Rails, working at HP Autonomy, and co-founding a startup. Cherie enjoys flying (PPL/IR), sailing, rock climbing, skiing, cycling and otherwise getting into as much trouble as possible. Say hello to [@cherie\_williams](https://twitter.com/cherie_williams)!

The next few months promise to be exciting for both Pebblers and Pebble Developers alike and we hope you stay tuned to our developer blog (which we will be updating much more frequently) for the latest news.

We’d love to hear from you and help you out with all of your amazing projects, ideas, questions, issues, suggestions, and funny stories. [Contact us](https://developer.repebble.com/contact.md)!

#makeawesomehappen

* * *


---


---

# Pebble Developer Retreat

Source: https://developer.repebble.com/blog/2013/09/26/pebble-developer-Retreat/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 26 September 2013
- tom@getpebble.com
- [#makeawesomehappen](https://developer.repebble.com/blog/tags/makeawesomehappen/)
- [Comments](https://developer.repebble.com/blog/2013/09/26/pebble-developer-Retreat.md#comments)

If you were there, you’re probably still talking about it, right? If not, you missed a great opportunity, which you’ll want to take advantage of next time. Create a great Pebble app and be there!

I’m talking about the recent Pebble Developer Retreat, which took place at Pebble HQ in Palo Alto, California, during the waning days of summer on the eve of Labor Day weekend, August 29th to September 2nd. What an amazing event! Way cool, truly awesome -- all that and more!

More than one hundred Pebble software developers, many of whom had already created really cool Pebble watchface and watchapps, converged in a series of presentations, hands-on coding workshops, discussions, and lots of fun, food and fellowship at the Retreat.

![alt text](https://developer.repebble.com/assets/images/blog/pebble-dev-retreat-02.png)

The event was hardly a “retreat” by any stretch of the imagination or in the conventional sense of the word, but rather, a giant leap forward for Pebble developers moving their code in preparation for the next release of the Pebble SDK.

Ultimately, of course, Pebble users will get to enjoy the benefits and rewards of this event, as Pebble developers from all over the world create and build the next generation of great Pebble software.

Eric Migicovsky, Pebble CEO and Founder, kicked off the event on Thursday morning, welcoming developers who crossed oceans to come for the event. Eric emphasized how important developers were to building and expanding the Pebble ecosystem with the next generation of Pebble apps and how dedicated Pebble is to supporting this community in every way possible.

![alt text](https://developer.repebble.com/assets/images/blog/pebble-dev-retreat-05.png)

Some of Eric's key points:

- Pebble sees value in being a platform
- We're laser-focused on wearables, without legacy products to support
- That means we can create great products, like hardware, firmware, apps and SDKs, that are extremely useful in a wearable context
- While other devices will most likely be closed, Pebble is focused on creating an open, cross-platform ecosystem of watchapps

In other sessions, between hacking on apps and getting code reviewed by Team Pebble, developers got to hear about the new tools, frameworks, and APIs that Team Pebble is currently working on and to which Pebble, as a leading software company in the wearable space, is devoting valuable engineering and developer resources, by Thomas Sarlandie, Pebble’s software evangelist who masterfully organized and set up the event.

![alt text](https://developer.repebble.com/assets/images/blog/pebble-dev-retreat-08.png)

Later, developers were treated to a session on “Tips on Designing Apps” from Pebble's UX lead by Omar Younis, and “How to Optimize Energy Consumption on your Pebble App”, as well as an eye-opening guided tour inside the Pebble watch hardware by Andrew Witte, Pebble’s Chief Technology Officer.

![alt text](https://developer.repebble.com/assets/images/blog/pebble-dev-retreat-09.png)

Meanwhile, Pebble developers had a chance to work hands-on with members of Team Pebble, side by side, at Pebble HQ in conference rooms, workshops, and even outside while enjoying great food, camaraderie and delicious BBQ’s in the California sun.

The beauty of the event, IMHO, was that it worked both ways.

![alt text](https://developer.repebble.com/assets/images/blog/pebble-dev-retreat-12.png)

Team Pebble got to listen, up close and personal, to the needs and concerns of this most important class of Pebble developers, software architects and designers -- the great folks who make up the Pebble developer community around the world. We got to learn from their coding experiences, collect feedback, log bugs, and post feature requests on a dozen different whiteboards at Pebble HQ.

Hacking away over the weekend, I can tell you that these folks inspired Team Pebble to meet the programming gods head on and produce a next generation Pebble SDK that truly rocks the wearable software world out there. Onward and upward!

![alt text](https://developer.repebble.com/assets/images/blog/pebble-dev-retreat-11.png)

Photos tell the story. Check them out, and if you’ve got any that you want to share, [contact us](https://developer.repebble.com/contact.md). I’ll do another posting and add your quotes and comments.

![alt text](https://developer.repebble.com/assets/images/blog/pebble-dev-retreat-15.png)

As Luke Korth wrote in his blog: [http://lukekorth.com/blog/pebble-developer-retreat/](http://lukekorth.com/blog/pebble-developer-retreat/)

> I've spent 5 days hanging out and hacking with the guys at Pebble and many of the active community members and it's been nothing short of spectacular. Everyone at Pebble is extremely dedicated to what they're building and more than happy to help developers and integrate requests into the Pebble SDK. It was also an awesome opportunity to meet a bunch of developers in the Pebble community and hear some of their ideas and thoughts about Pebble.... I really enjoyed spending time with the Pebble devs and I can't wait to see where they take things in the future.

Paul Rode, the author of Watchface Generator app, said:

> The Pebble Developer Retreat was a lot of fun and I'm happy with what's coming up in the near future. Also while being on my way back home, the generator exceeded 50.000 generated watchfaces. That rocks!

[https://www.facebook.com/WatchfaceGenerator](https://www.facebook.com/WatchfaceGenerator)

* * *


---


---

# Using Pebble System Fonts

Source: https://developer.repebble.com/blog/2013/07/24/Using-Pebble-System-Fonts/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 24 July 2013
- [Thomas Sarlandie](https://developer.repebble.com/blog/authors/thomas/)
- [Beautiful Code](https://developer.repebble.com/blog/tags/beautiful-code/)
- [Comments](https://developer.repebble.com/blog/2013/07/24/Using-Pebble-System-Fonts.md#comments)

_(2014 09: This article was updated to add links for SDK 2.0 users and add the resource identifier of the fonts as suggested by Timothy Gray in the comments.)_

Just like any modern platform, typography is a very important element of Pebble user interface. As Designers and Developers, you have the choice to use one of Pebble system fonts or to embed your own.

Pebble system fonts were chosen for their readability and excellent quality on Pebble black & white display, it's a good idea to know them well before choosing to embed your own.

## Using Pebble system fonts

To use one of the system font, you need to call `fonts_get_system_font()` and pass it the name of a system font. Those are defined in `pebble_fonts.h` in the `include` directory of your project.

This function returns a `GFont` object that you can use with `text_layer_set_text()` and `graphics_text_draw()`.

For example, in our Hello World example we used the _Roboto Condensed 21_ font:

```
void handle\_init(AppContextRef ctx) {window\_init(&window, "Window Name");window\_stack\_push(&window, true /\* Animated \*/);text\_layer\_init(&hello\_layer, GRect(0, 65, 144, 30));text\_layer\_set\_text\_alignment(&hello\_layer, GTextAlignmentCenter);text\_layer\_set\_text(&hello\_layer, "Hello World!");text\_layer\_set\_font(&hello\_layer, fonts\_get\_system\_font(FONT\_KEY\_ROBOTO\_CONDENSED\_21));layer\_add\_child(&window.layer, &hello\_layer.layer);}
```

> **Update for SDK 2 users** :
> 
> Refer to the [second part of the watchface tutorial](https://developer.repebble.com/getting-started/watchface-tutorial/part2/) for updated sample code.

## An illustrated list of Pebble system fonts

**Notice**  

A more up-to-date list of fonts can be found by reading [_System Fonts_](https://developer.repebble.com/guides/app-resources/system-fonts.md) in the developer guides.

To facilitate your choice, here is a series of screenshot of Pebble system fonts used to display digits and some text.

| Gothic 14 | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/gothic_14_digits.png) | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/gothic_14_abc.png) |
| Gothic 14 Bold | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/gothic_14_bold_digits.png) | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/gothic_14_bold_abc.png) |
| Gothic 18 | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/gothic_18_digits.png) | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/gothic_18_abc.png) |
| Gothic 18 Bold | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/gothic_18_bold_digits.png) | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/gothic_18_bold_abc.png) |
| Gothic 24 | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/gothic_24_digits.png) | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/gothic_24_abc.png) |
| Gothic 24 Bold | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/gothic_24_bold_digits.png) | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/gothic_24_bold_abc.png) |
| Gothic 28 | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/gothic_28_digits.png) | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/gothic_28_abc.png) |
| Gothic 28 Bold | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/gothic_28_bold_digits.png) | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/gothic_28_bold_abc.png) |
| Bitham 30 Black | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/bitham_30_black_digits.png) | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/bitham_30_black_abc.png) |
| Bitham 42 Bold | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/bitham_42_bold_digits.png) | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/bitham_42_bold_abc.png) |
| Bitham 42 Light | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/bitham_42_light_digits.png) | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/bitham_42_light_abc.png) |
| Bitham 34 Medium Numbers | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/bitham_34_medium_numbers_digits.png) | |
| Bitham 42 Medium Numbers | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/bitham_42_medium_numbers_digits.png) | |
| Roboto 21 Condensed | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/roboto_21_condensed_digits.png) | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/roboto_21_condensed_abc.png) |
| Roboto 49 Bold Subset | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/roboto_49_bold_subset_digits.png) | |
| Droid 28 Bold | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/droid_28_bold_digits.png) | ![](https://developer.repebble.com/assets/images/blog/pebble-fonts/droid_28_bold_abc.png) |

## A word of caution

To save space on Pebble's memory, some of the system fonts only contain a subset of the default character set:

- _Roboto 49 Bold Subset_ only contains digits and a colon;
- _Bitham 34/42 Medium Numbers_ only contain digits and a colon;
- _Bitham 18/34 Light Subset_ only contains a few characters and you should not use them (this why they are not included in the screenshots).

## Browse the fonts on your watch

To help you decide which font is best, you will probably want to test those fonts directly on a watch.

We have added a new demo application called [`app_font_browser`](https://github.com/pebble-examples/app-font-browser) to the SDK to help you do that. This application uses a [`MenuLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md "MenuLayer") to navigate through the different options and when you have chosen a font, you can use the _Select_ button to cycle through different messages.

![app_font_browser](https://developer.repebble.com/assets/images/blog/app_font_browser.png)

You can very easily customize the list of messages for your needs and as an exercise for the reader, you can adapt the app to show custom fonts as well!

This example is available in the `Examples/watchapps/app_font_browser` of the SDK and on [Github](https://github.com/pebble-examples/app-font-browser).

* * *


---


---

# Lots Of Goodies In Pebble Sdk 1.12

Source: https://developer.repebble.com/blog/2013/07/03/Lots-of-goodies-In-Pebble-SDK-1.12/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 03 July 2013
- [Thomas Sarlandie](https://developer.repebble.com/blog/authors/thomas/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/), [Beautiful Code](https://developer.repebble.com/blog/tags/beautiful-code/)
- [Comments](https://developer.repebble.com/blog/2013/07/03/Lots-of-goodies-In-Pebble-SDK-1.12.md#comments)

[Pebble firmware 1.12](https://forums.getpebble.com/discussion/6222/announcing-pebbleos-v1-12-firmware-release-notes/1) was released earlier this week. The changelog announced "lots of goodies for watchapp developers" and many of you are curious to see what they are!

We are releasing today the new updated SDK for this firmware version. The first change you will notice is that the SDK version now follows the version numbering of the firmware. The other change is that we are clarifying the naming scheme for the different components:

- Pebble SDK is the development kit to write watchapps and watchfaces; 
- PebbleKit is the mobile-phone side of the SDK - It's available for iOS and Android and follows the same version number as the firmware.

PebbleKit is distributed inside the Pebble SDK. And as always, you can grab it from [your Pebble account](https://developer.repebble.com/sdk/download).

This new release of the SDK introduces one major new feature and a lot of improvements:

- [AppLogging](https://developer.repebble.com/docs/c/Foundation/Logging.md "Logging"): A framework to send log messages from the watch to your laptop over Bluetooth;
- Several standard C functions are now available to developers: `snprintf`, `time`, `memcpy`, `memmove`, etc.
- A new compositing mode for bitmaps
- Examples for MenuLayer, SimpleMenuLayer and ScrollLayer
- Several bugfixes (listed in the [changelog](https://developer.repebble.com/sdk/changelogs/))

## Install or update the new SDK

[Instructions to install the SDK](https://developer.repebble.com/sdk.md) have not changed.

Once installed, you can upgrade existing projects with:

```
$ cd watchapp
$ ~/pebble-dev/PebbleSDK-v1.1.2/Pebble/tools/create_pebble_project.py --update-symlink ~/pebble-dev/PebbleSDK-v1.1.2/Pebble/sdk .
$ ./waf configure
$ ./waf build
```

## AppLogging

The first thing you will need to do to use AppLogging is to enable it in your watch. There is a new option for it in the 'About' menu:

![Enable AppLogging in the 'About' menu](https://developer.repebble.com/assets/images/blog/applogging-enabled.jpg)

In your application, use `APP_LOG(level, fmt, args...)` to send new log messages through Bluetooth.

```
APP_LOG(APP_LOG_LEVEL_INFO, "Hello World!");
```

AppLogging provides five log levels (error, warning, info, debug and debug\_verbose) which 'ought to be enough for everyone'.

On your computer, you will need the latest version of [libpebble from our repository](https://github.com/coredevices/libpebble3). Pair your computer to your watch and run:

```
$ ~/pebble-dev/libpebble/p.py --lightblue --pebble_id 00:18:33:XX:XX:XX logcat
```

We have a complete example ready to go in `Pebble/demos/feature_app_logging/`.

## Standard C functions

By popular requests, we have added:

- `srand()` and `rand()` to generate random numbers;
- Some very useful string functions: `snprintf()`, `strcmp()`/`strncmp()`, `strcpy()`/`strncpy()`, `strcat()`/`strncat()`, `strlen()`
- Standard UNIX time functions: `time()` (number of seconds since epoch) and `time_ms()` (number of millisecond since beginning of second)

You will find documentation for those functions in the [reference documentation](https://developer.repebble.com/docs/c.md).

## A new compositing mode

We added a new compositing mode `GCompOpSet` for completeness sake (we had all the other options but this one) and we reworked [the documentation](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GCompOp "GCompOp") to be accurate.

![Compositing modes](https://developer.repebble.com/assets/images/blog/compops.png)

There is also a new example (`feature_draw_bitmap_composite`) to demonstrate the different compositing modes.

## New examples

Finally we added examples for `MenuLayer`, `SimpleMenuLayer` and `ScrollLayer`. We hope you will find them useful!

## @pebbledev

We are also happy to announce that we will start tweeting developer news on [@pebbledev](https://twitter.com/pebbledev) - Please follow us and don't hesitate to mention us when you have great watch apps to share!

Feel free to discuss this update here or in the forums!

* * *
