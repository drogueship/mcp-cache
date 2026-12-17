# Foundation, AppMessage, Storage & Timeline

_Sections: 61_

---

# AppGlance in PebbleKit JS

Source: https://developer.repebble.com/guides/user-interfaces/appglance-pebblekit-js/

> Note: `Pebble.appGlanceReload()` is not supported in the Pebble mobile app and its callbacks never fire. Use the [_C AppGlance API_](https://developer.repebble.com/guides/user-interfaces/appglance-c.md) from the watchapp instead.

The [_AppGlance C API_](https://developer.repebble.com/guides/user-interfaces/appglance-c.md) guide describes how to set the icon and subtitle shown alongside an app in the launcher with [`app_glance_reload()`](https://developer.repebble.com/docs/c/Foundation/App_Glance.md#app_glance_reload "app\_glance\_reload"), including the slice format, system and published media icons, and the subtitle template string language.


---


---

# Wakeups

Source: https://developer.repebble.com/guides/alloy/wakeups/

Wakeups let your Alloy app schedule itself to launch at a future time, even if it isn't running. When the wakeup fires, the system launches your app and you can read the wakeup details to know why it was started.

> **Platform Support** : Wakeups are available on Emery (Pebble Time 2) and Gabbro (Pebble Round 2).

## Scheduling a Wakeup

Import the `WakeUp` class and call `schedule()` with a timestamp (in milliseconds, as returned by `Date.now()`), a numeric `cookie` of your choice, and whether the user should be notified if the wakeup is missed:

```
import WakeUp from "pebble/wakeup";// Fire 3 seconds from nowconst id = WakeUp.schedule(Date.now() + 3000, 12345678, false);console.log(`Scheduled WakeUp id ${id}`);
```

`schedule()` returns an `id` you can later use to query or cancel the wakeup. Persist the `id` (for example with `localStorage`) if you need it across launches.

## Methods

| Method | Description |
| --- | --- |
| `WakeUp.schedule(time, cookie, notifyIfMissed)` | Schedule a wakeup at `time` (ms). `cookie` is a number passed back to your app. `notifyIfMissed` shows a missed-event notification if the wakeup couldn't fire. Returns an `id`. |
| `WakeUp.cancel(id)` | Cancel a previously scheduled wakeup. |
| `WakeUp.query(id)` | Return a `{ time, scheduled }` object describing the wakeup - `time` is the scheduled time in ms and `scheduled` is `true` if it is still pending - or a falsy value if it no longer exists. |

## Detecting a Wakeup Launch

When your app is launched by a wakeup, `watch.wake` is set and contains the wakeup's `id` and `cookie`:

```
console.log(`Launch reason ${watch.launch.reason}, arguments ${watch.launch.arguments}`);if (watch.wake) {console.log(`Launched by wakeup id ${watch.wake.id}, cookie ${watch.wake.cookie}`);}
```

## Receiving a Wakeup While Running

If a wakeup fires while your app is already running, it is delivered as a `"wakeup"` event on `watch`:

```
watch.addEventListener("wakeup", wake =\> {console.log(`wakeup id ${wake.id} occurred while running`);WakeUp.cancel(wake.id);});
```

## Managing Stored Wakeups

Because a wakeup `id` outlives a single launch, it's good practice to validate a stored `id` on startup and discard it if the wakeup is gone or stale:

```
const id = localStorage.getItem("wakeid");if (id) {const wakeup = WakeUp.query(id);if (!wakeup) {// The wakeup no longer existslocalStorage.removeItem("wakeid");} else if (wakeup.time \< Date.now()) {// The wakeup is in the past; cancel itWakeUp.cancel(id);localStorage.removeItem("wakeid");}}
```

See the [`hellowakeup` example](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/hellowakeup) for a complete project.


---


---

# Storage

Source: https://developer.repebble.com/guides/alloy/storage/

Alloy provides several ways to persist data on the watch: the Web standard `localStorage` API, the ECMA-419 Key-Value Storage API, and a file system API.

> **Note** : All code in this guide runs on the watch in `src/embeddedjs/main.js`.

## localStorage (Recommended)

The `localStorage` API provides a simple, familiar way to store string data:

**⌚ Watch** :

```
// Store a valuelocalStorage.setItem("username", "Alice");// Retrieve a valueconst username = localStorage.getItem("username");console.log("username: " + username);// "Alice"// Remove a valuelocalStorage.removeItem("username");
```

### localStorage Methods

| Method | Description |
| --- | --- |
| `setItem(key, value)` | Store a value |
| `getItem(key)` | Retrieve a value (returns `null` if not found) |
| `removeItem(key)` | Delete a value |
| `clear()` | Remove all stored values |

### Example: Persistent Counter

```
// Get current count or start at 0let counter = localStorage.getItem("counter");if (counter === null) {console.log("initializing counter");counter = 1;} else {counter = Number(counter) + 1;}if (counter \< 5) {console.log("save counter value " + counter);localStorage.setItem("counter", counter);} else {console.log("reset counter");localStorage.removeItem("counter");}
```

### Storing Objects

Since `localStorage` only stores strings, serialize objects with JSON:

```
// Store an objectconst settings = {theme: "dark",notifications: true,fontSize: 14};localStorage.setItem("settings", JSON.stringify(settings));// Retrieve the objectconst stored = localStorage.getItem("settings");if (stored) {const settings = JSON.parse(stored);console.log("theme: " + settings.theme);// "dark"}
```

## Key-Value Storage (ECMA-419)

For more control, and to be able to store binary data as well as strings, use the ECMA-419 Key-Value Storage API:

```
// Open a storage fileconst store = device.keyValue.open({path: "mysettings",format: "string"});// Write a valuestore.write("counter", "42");// Read a valueconst value = store.read("counter");console.log("value: " + value);// "42"// Delete a valuestore.delete("counter");// Close when donestore.close();
```

### device.keyValue.open() Options

| Option | Description |
| --- | --- |
| `path` | Name of the storage file (required) |
| `format` | Data format: `"string"` or `"buffer"` |

### Store Methods

| Method | Description |
| --- | --- |
| `write(key, value)` | Store a value |
| `read(key)` | Retrieve a value (returns `undefined` if not found) |
| `delete(key)` | Remove a value |
| `close()` | Close the storage file |

### Example: Settings with Key-Value Storage

```
const store = device.keyValue.open({ path: "appsettings", format: "string" });// Save settingsfunction saveSettings(settings) {store.write("settings", JSON.stringify(settings));}// Load settings with defaultsfunction loadSettings() {const stored = store.read("settings");if (stored) {return JSON.parse(stored);}return {vibrate: true,brightness: 50};}const settings = loadSettings();console.log("Vibrate: " + settings.vibrate);// Modify and savesettings.brightness = 75;saveSettings(settings);store.close();
```

## Files (ECMA-419)

For storing larger data, use the file system API via `device.files`:

```
const path = "example.json";// Write a fileconst jsonData = { name: "Alice", score: 1500 };const data = ArrayBuffer.fromString(JSON.stringify(jsonData));const save = device.files.openFile({ path, mode: "r+", size: data.byteLength });save.write(data, 0);save.close();// Read a fileconst load = device.files.openFile({ path });const loaded = load.read(load.status().size, 0);load.close();const parsed = JSON.parse(String.fromArrayBuffer(loaded));console.log(parsed.name);// "Alice"// Delete a filedevice.files.delete(path);
```

### openFile() Options

| Option | Description |
| --- | --- |
| `path` | File name (required) |
| `mode` | `"r"` for read-only (default), `"r+"` for read-write |
| `size` | File size in bytes (required when creating with `"r+"`) |

### File Methods

| Method | Description |
| --- | --- |
| `write(buffer, offset)` | Write an ArrayBuffer at the given byte offset |
| `read(count, offset)` | Read `count` bytes from the given byte offset |
| `status()` | Returns an object with `size` property |
| `close()` | Close the file |
| `device.files.delete(path)` | Delete a file |

Files are disposable, so instead of calling `close()` manually you can open them with a `using` declaration (SDK 4.33 and later) and they close automatically at the end of the scope:

```
using file = device.files.openFile({ path });const loaded = file.read(file.status().size, 0);
```

## Choosing Between APIs

| Feature | localStorage | Key-Value Storage | Files |
| --- | --- | --- | --- |
| API Style | Web standard | ECMA-419 | ECMA-419 |
| Simplicity | Simpler | Moderate | More verbose |
| Global access | Yes | Yes (`device.keyValue`) | Yes (`device.files`) |
| Multiple stores | No | Yes (different paths) | Yes (different paths) |
| Binary data | No (strings only) | Yes (buffer format) | Yes (ArrayBuffer) |
| Random access | No | No | Yes (read/write at offset) |

**Recommendation** : Use `localStorage` for most cases. Use Key-Value Storage when you need multiple isolated stores or binary key-value pairs. Use Files when you need random access or large binary data.

## Storage Limits

Pebble has limited storage space. Keep stored data minimal:

- Store only essential data
- Clean up old or unused data
- Avoid storing large objects
- Consider compressing data if storing significant amounts

## Data Persistence

Data stored with all three APIs persists across:

- App restarts
- Watch reboots
- App updates (unless the app is uninstalled)

Data is deleted when:

- The app is uninstalled
- The user performs a factory reset
- You explicitly delete it with `removeItem()` or `delete()`

## Error Handling

The storage APIs can fail if storage is full or corrupted:

```
try {localStorage.setItem("key", "value");} catch (e) {console.log("Failed to save data");}
```

For Key-Value Storage:

```
try {const store = device.keyValue.open({ path: "settings", format: "string" });store.write("key", "value");store.close();} catch (e) {console.log("Storage error: " + e.message);}
```

## Complete Example: High Score Tracker

```
console.log("High Score Tracker");// Load existing high scoresfunction loadHighScores() {const stored = localStorage.getItem("highscores");if (stored) {return JSON.parse(stored);}return [];}// Save high scoresfunction saveHighScores(scores) {localStorage.setItem("highscores", JSON.stringify(scores));}// Add a new scorefunction addScore(name, score) {const scores = loadHighScores();scores.push({ name, score, date: Date.now() });// Keep only top 10scores.sort((a, b) =\> b.score - a.score);scores.splice(10);saveHighScores(scores);console.log("Added score: " + name + " - " + score);}// Display high scoresfunction showHighScores() {const scores = loadHighScores();console.log("=== HIGH SCORES ===");scores.forEach((entry, i) =\> {console.log((i + 1) + ". " + entry.name + ": " + entry.score);});}// Example usageaddScore("Alice", 1500);addScore("Bob", 2000);addScore("Charlie", 1750);showHighScores();
```

## Examples

The [Pebble Examples](https://github.com/Moddable-OpenSource/pebble-examples) repository includes storage examples:

- [`hellolocalstorage`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/hellolocalstorage) - persisting strings with the `localStorage` API
- [`hellokeyvalue`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/hellokeyvalue) - key-value storage with string and binary data
- [`hellofiles`](https://github.com/Moddable-OpenSource/pebble-examples/tree/main/hellofiles) - reading and writing JSON data using `device.files`


---


---

# PebbleKit Android

Source: https://developer.repebble.com/guides/communication/using-pebblekit-android/


---

# PebbleKit Android 2

Currently recommended way of communicating with the watch is to use PebbleKit Android 2. See [its documentation](https://github.com/pebble-dev/PebbleKitAndroid2) for more information.


---

# Legacy PebbleKit Android 1

[PebbleKit Android](https://github.com/pebble/pebble-android-sdk/) is a Java library that works with the Pebble SDK and can be embedded in any Android application. Using the classes and methods in this library, an Android companion app can find and exchange data with a Pebble watch.

This section assumes that the reader is familiar with basic Android development and Android Studio as an integrated development environment. Refer to the [Android Documentation](http://developer.android.com/sdk/index.html) for more information on installing the Android SDK.

Most PebbleKit Android methods require a `Context` parameter. An app can use `getApplicationContext()`, which is available from any `Activity` implementation.

### Setting Up PebbleKit Android

Add PebbleKit Android to an Android Studio project in the `app/build.gradle` file:

```
dependencies {
  compile 'com.getpebble:pebblekit:4.0.1'
}
```

### Sending Messages from Android

Since Android apps are built separately from their companion Pebble apps, there is no way for the build system to automatically create matching appmessage keys. You must therefore manually specify them in `package.json`, like so:

```
{"ContactName": 0,"Age": 1}
```

These numeric values can then be used as appmessage keys in your Android app.

Messages are constructed with the `PebbleDictionary` class and sent to a C watchapp or watchface using the `PebbleKit` class. The first step is to create a `PebbleDictionary` object:

```
// Create a new dictionaryPebbleDictionary dict = new PebbleDictionary();
```

Data items are added to the [`PebbleDictionary`](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/util/PebbleDictionary.md) using key-value pairs with the methods made available by the object, such as `addString()` and `addInt32()`. An example is shown below:

```
// The key representing a contact name is being transmittedfinal int AppKeyContactName = 0;final int AppKeyAge = 1;// Get data from the appfinal String contactName = getContact();final int age = getAge();// Add data to the dictionarydict.addString(AppKeyContactName, contactName);dict.addInt32(AppKeyAge, age);
```

Finally, the dictionary is sent to the C app by calling `sendDataToPebble()` with a UUID matching that of the C app that will receive the data:

```
final UUID appUuid = UUID.fromString("EC7EE5C6-8DDF-4089-AA84-C3396A11CC95");// Send the dictionaryPebbleKit.sendDataToPebble(getApplicationContext(), appUuid, dict);
```

Once delivered, this dictionary will be available in the C app via the [`AppMessageInboxReceived`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#AppMessageInboxReceived "AppMessageInboxReceived") callback, as detailed in [_Sending and Receiving Data_](https://developer.repebble.com/guides/communication/sending-and-receiving-data.md#inbox-received).

### Receiving Messages on Android

Receiving messages from Pebble in a PebbleKit Android app requires a listener to be registered in the form of a `PebbleDataReceiver` object, which extends `BroadcastReceiver`:

```
// Create a new receiver to get AppMessages from the C appPebbleDataReceiver dataReceiver = new PebbleDataReceiver(appUuid) {@Overridepublic void receiveData(Context context, int transaction\_id,PebbleDictionary dict) {// A new AppMessage was received, tell PebblePebbleKit.sendAckToPebble(context, transaction\_id);}};
```

**Important**

PebbleKit apps **must** manually send an acknowledgement (Ack) to Pebble to inform it that the message was received successfully. Failure to do this will cause timeouts.

Once created, this receiver should be registered in `onResume()`, overridden from `Activity`:

```
@Overridepublic void onResume() {super.onResume();// Register the receiverPebbleKit.registerReceivedDataHandler(getApplicationContext(), dataReceiver);}
```

> Note: To avoid getting callbacks after the `Activity` or `Service` has exited, apps should attempt to unregister the receiver in `onPause()` with `unregisterReceiver()`.

With a receiver in place, data can be read from the provided [`PebbleDictionary`](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/util/PebbleDictionary.md) using analogous methods such as `getString()` and `getInteger()`. Before reading the value of a key, the app should first check that it exists using a `!= null` check.

The example shown below shows how to read an integer from the message, in the scenario that the watch is sending an age value to the Android companion app:

```
@Overridepublic void receiveData(Context context, int transaction\_id,PebbleDictionary dict) {// If the tuple is present...Long ageValue = dict.getInteger(AppKeyAge);if(ageValue != null) {// Read the integer valueint age = ageValue.intValue();}}
```

### Other Capabilities

In addition to sending and receiving messages, PebbleKit Android also allows more intricate interactions with Pebble. See the [PebbleKit Android Documentation](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/PebbleKit.md) for a complete list of available methods. Some examples are shown below of what is possible:

- Checking if the watch is connected:

- Registering for connection events with `registerPebbleConnectedReceiver()` and `registerPebbleDisconnectedReceiver()`, and a suitable `BroadcastReceiver`.

- Registering for Ack/Nack events with `registerReceivedAckHandler()` and `registerReceivedNackHandler()`.

- Launching and killing the watchapp with `startAppOnPebble()` and `closeAppOnPebble()`.


---


---

# PebbleKit JS

Source: https://developer.repebble.com/guides/communication/using-pebblekit-js/

PebbleKit JS allows a JavaScript component (run in a sandbox inside the official Pebble mobile app) to be added to any watchapp or watchface in order to extend the functionality of the app beyond what can be accomplished on the watch itself.

Extra features available to an app using PebbleKit JS include:

- Access to extended storage with [`localStorage`](#using-localstorage).

- Internet access using [`XMLHttpRequest`](#using-xmlhttprequest).

- Location data using [`geolocation`](#using-geolocation).

- The ability to show a configuration page to allow users to customize how the app behaves. This is discussed in detail in [_App Configuration_](https://developer.repebble.com/guides/user-interfaces/app-configuration.md).

## Setting Up

PebbleKit JS can be set up by creating the `index.js` file in the project's `src/pkjs/` directory. Code in this file will be executed when the associated watchapp is launched, and will stop once that app exits.

The basic JS code required to begin using PebbleKit JS is shown below. An event listener is created to listen for the `ready` event - fired when the watchapp has been launched and the JS environment is ready to receive messages. This callback must return within a short space of time (a few seconds) or else it will timeout and be killed by the phone.

```
Pebble.addEventListener('ready', function() {// PebbleKit JS is ready!console.log('PebbleKit JS ready!');});
```

**Important**

A watchapp or watchface **must** wait for the `ready` event before attempting to send messages to the connected phone. See [_Advanced Communication_](https://developer.repebble.com/guides/communication/advanced-communication.md#waiting-for-pebblekit-js) to learn how to do this.

## Defining Keys

Before any messages can be sent or received, the keys to be used to store the data items in the dictionary must be declared. The watchapp side uses exclusively integer keys, whereas the JavaScript side may use the same integers or named string keys declared in `package.json`. Any string key not declared beforehand will not be transmitted to/from Pebble.

> Note: This requirement is true of PebbleKit JS **only** , and not PebbleKit Android or iOS.

Keys are declared in the project's `package.json` file in the `messageKeys` object, which is inside the `pebble` object. Example keys are shown as equivalents to the ones used in the hypothetical weather app example in [_Sending and Receiving Data_](https://developer.repebble.com/guides/communication/sending-and-receiving-data.md#choosing-keys).

```
"messageKeys": ["Temperature","WindSpeed","WindDirection","RequestData","LocationName"]
```

The names chosen here will be injected into your C code prefixed with `MESSAGE_KEY_`, like `MESSAGE_KEY_Temperature`. As such, they must be legal C identifiers.

If you want to emulate an array by attaching multiple "keys" to a name, you can specify the size of the array by adding it in square brackets: for instance, `"LapTimes[10]`" would create a key called `LapTimes` and leave nine empty keys after it which can be accessed by arithmetic, e.g. `MESSAGE_KEY_LapTimes + 3`.

## Sending Messages from JS

Messages are sent to the C watchapp or watchface using `Pebble.sendAppMessage()`, which accepts a standard JavaScript object containing the keys and values to be transmitted. The keys used **must** be identical to the ones declared earlier.

An example is shown below:

```
// Assemble data objectvar dict = {'Temperature': 29,'LocationName': 'London, UK'};// Send the objectPebble.sendAppMessage(dict, function() {console.log('Message sent successfully: ' + JSON.stringify(dict));}, function(e) {console.log('Message failed: ' + JSON.stringify(e));});
```

It is also possible to read the numeric values of the keys by `require`ing `message_keys`, which is necessary to use the array feature. For instance:

```
// Require the keys' numeric values.var keys = require('message\_keys');// Build a dictionary.var dict = {}dict[keys.LapTimes] = 42dict[keys.LapTimes+1] = 51// Send the objectPebble.sendAppMessage(dict, function() {console.log('Message sent successfully: ' + JSON.stringify(dict));}, function(e) {console.log('Message failed: ' + JSON.stringify(e));});
```

### Type Conversion

Depending on the type of the item in the object to be sent, the C app will be able to read the value (from the [`Tuple.value` union](https://developer.repebble.com/guides/communication/sending-and-receiving-data.md#data-types)) according to the table below:

| JS Type | Union member |
| --- | --- |
| String | cstring |
| Number | int32 |
| Array | data |
| Boolean | int16 |

## Receiving Messages in JS

When a message is received from the C watchapp or watchface, the `appmessage` event is fired in the PebbleKit JS app. To receive these messages, register the appropriate event listener:

```
// Get AppMessage eventsPebble.addEventListener('appmessage', function(e) {// Get the dictionary from the messagevar dict = e.payload;console.log('Got message: ' + JSON.stringify(dict));});
```

Data can be read from the dictionary by reading the value if it is present. A suggested best practice involves first checking for the presence of each key within the callback using an `if()` statement.

```
if(dict['RequestData']) {// The RequestData key is present, read the valuevar value = dict['RequestData'];}
```

## Using LocalStorage

In addition to the storage available on the watch itself through the [`Storage`](https://developer.repebble.com/docs/c/Foundation/Storage.md "Storage") API, apps can take advantage of the larger storage on the connected phone through the use of the HTML 5 [`localStorage`](http://www.w3.org/TR/webstorage/) API. Data stored here will persist across app launches, and so can be used to persist latest data, app settings, and other data.

PebbleKit JS `localStorage` is:

- Associated with the application UUID and cannot be shared between apps.

- Persisted when the user uninstalls and then reinstalls an app.

- Persisted when the user upgrades an app.

To store a value:

```
var color = '#FF0066';// Store some datalocalStorage.setItem('backgroundColor', color);
```

To read the data back:

```
var color = localStorage.getItem('backgroundColor');
```

> Note: Keys used with `localStorage` should be Strings.

## Using XMLHttpRequest

A PebbleKit JS-equipped app can access the internet and communicate with web services or download data using the standard [`XMLHttpRequest`](https://developer.mozilla.org/en-US/docs/Web/API/XMLHttpRequest) object.

To communicate with the web, create an `XMLHttpRequest` object and send it, specifying the HTTP method and URL to be used, as well as a callback for when it is successfully completed:

```
var method = 'GET';var url = 'http://example.com';// Create the requestvar request = new XMLHttpRequest();// Specify the callback for when the request is completedrequest.onload = function() {// The request was successfully completed!console.log('Got response: ' + this.responseText);};// Send the requestrequest.open(method, url);request.send();
```

If the response is expected to be in the JSON format, data items can be easily read after the `responseText` is converted into a JSON object:

```
request.onload = function() {try {// Transform in to JSONvar json = JSON.parse(this.responseText);// Read datavar temperature = json.main.temp;} catch(err) {console.log('Error parsing JSON response!');}};
```

## Using Geolocation

PebbleKit JS provides access to the location services provided by the phone through the [`navigator.geolocation`](http://dev.w3.org/geo/api/spec-source.html) object.

Declare that the app will be using the `geolocation` API by adding the string `location` in the `capabilities` array in `package.json`:

```
"capabilities": ["location"]
```

Below is an example showing how to get a single position value from the `geolocation` API using the [`getCurrentPosition()`](https://developer.mozilla.org/en-US/docs/Web/API/Geolocation/getCurrentPosition) method:

```
function success(pos) {console.log('lat= ' + pos.coords.latitude + ' lon= ' + pos.coords.longitude);}function error(err) {console.log('location error (' + err.code + '): ' + err.message);}/\* ... \*/// Choose options about the data returnedvar options = {enableHighAccuracy: true,maximumAge: 10000,timeout: 10000};// Request current positionnavigator.geolocation.getCurrentPosition(success, error, options);
```

Location permission is given by the user to the Pebble application for all Pebble apps. The app should gracefully handle the `PERMISSION DENIED` error and fallback to a default value or manual configuration when the user has denied location access to Pebble apps.

```
function error(err) {if(err.code == err.PERMISSION\_DENIED) {console.log('Location access was denied by the user.');} else {console.log('location error (' + err.code + '): ' + err.message);}}
```

The `geolocation` API also provides a mechanism to receive callbacks when the user's position changes to avoid the need to manually poll at regular intervals. This is achieved by using [`watchPosition()`](https://developer.mozilla.org/en-US/docs/Web/API/Geolocation/watchPosition) in a manner similar to the example below:

```
// An ID to store to later clear the watchvar watchId;function success(pos) {console.log('Location changed!');console.log('lat= ' + pos.coords.latitude + ' lon= ' + pos.coords.longitude);}function error(err) {console.log('location error (' + err.code + '): ' + err.message);}/\* ... \*/var options = {enableHighAccuracy: true,maximumAge: 0,timeout: 5000};// Get location updateswatchId = navigator.geolocation.watchPosition(success, error, options);
```

To cancel the update callbacks, use the `watchId` variable received when the watch was registered with the [`clearWatch()`](https://developer.mozilla.org/en-US/docs/Web/API/Geolocation/clearWatch) method:

```
// Clear the watch and stop receiving updatesnavigator.geolocation.clearWatch(watchId);
```

## Account Token

PebbleKit JS provides a unique account token that is associated with the Pebble account of the current user, accessible using `Pebble.getAccountToken()`:

```
// Get the account tokenconsole.log('Pebble Account Token: ' + Pebble.getAccountToken());
```

The token is a string with the following properties:

- From the developer's perspective, the account token of a user is identical across platforms and across all the developer's watchapps.

- If the user is not logged in, the token will be an empty string ('').

## Watch Token

PebbleKit JS also provides a unique token that can be used to identify a Pebble device. It works in a similar way to `Pebble.getAccountToken()`:

```
// Get the watch tokenconsole.log('Pebble Watch Token: ' + Pebble.getWatchToken());
```

The token is a string derived from the watch and the developer ID of an appstore app, or the UUID of a sideloaded app, so apps from the same developer see the same watch token and apps from different developers do not.

**Important**

The watch token is dependent on the watch's serial number, and therefore **should not** be used to store sensitive user information in case the watch changes ownership. If the app wishes to track a specific user _and_ watch, use a combination of the watch and account token.

## Showing a Notification

A PebbleKit JS app can send a notification to the watch. This uses the standard system notification layout with customizable `title` and `body` fields:

```
var title = 'Update Available';var body = 'Version 1.5 of this app is now available from the appstore!';// Show the notificationPebble.showSimpleNotificationOnPebble(title, body);
```

> Note: PebbleKit Android/iOS applications cannot directly invoke a notification, and should instead leverage the respective platform notification APIs. These will be passed on to Pebble unless the user has turned them off in the mobile app.

## Getting Watch Information

Use `Pebble.getActiveWatchInfo()` to return an object of data about the connected Pebble.

This API is currently only available for SDK 3.0 and above. Do not assume that this function exists, so test that it is available before attempting to use it using the code shown below.

```
var watch = Pebble.getActiveWatchInfo ? Pebble.getActiveWatchInfo() : null;if(watch) {// Information is available!} else {// Not available, handle gracefully}
```

> Note: If there is no active watch available, `null` will be returned.

The table below details the fields of the returned object and the information available.

| Field | Type | Description | Values |
| --- | --- | --- | --- |
| `platform` | String | Hardware platform name. | `aplite`, `basalt`, `chalk`. |
| `model` | String | Watch model name including color. | `pebble_black`, `pebble_grey`, `pebble_white`, `pebble_red`, `pebble_orange`, `pebble_blue`, `pebble_green`, `pebble_pink`, `pebble_steel_silver`, `pebble_steel_black`, `pebble_time_red`, `pebble_time_white`, `pebble_time_black`, `pebble_time_steel_black`, `pebble_time_steel_silver`, `pebble_time_steel_gold`, `pebble_time_round_silver_14mm`, `pebble_time_round_black_14mm`, `pebble_time_round_rose_gold_14mm`, `pebble_time_round_silver_20mm`, `pebble_time_round_black_20mm`, `qemu_platform_aplite`, `qemu_platform_basalt`, `qemu_platform_chalk`. |
| `language` | String | Language currently selected on the watch. | E.g.: `en_GB`. See the [_Internationalization_](https://developer.repebble.com/guides/tools-and-resources/internationalization.md#locales-supported-by-pebble) for more information. |
| `firmware` | Object | The firmware version running on the watch. | See below for sub-fields. |
| `firmware.major` | Number | Major firmware version. | E.g.: `2` |
| `firmware.minor` | Number | Minor firmware version. | E.g.: `8` |
| `firmware.patch` | Number | Patch firmware version. | E.g.: `1` |
| `firmware.suffix` | String | Any additional firmware versioning. | E.g.: `beta3` |

## Differences in the Pebble Mobile App

The Pebble mobile app runs PebbleKit JS differently on each phone platform. On Android the JavaScript runs in a hidden WebView, so the full set of browser APIs is available. On iOS it runs in JavaScriptCore with a small set of APIs added by the app: `XMLHttpRequest`, `WebSocket`, `setTimeout` and `setInterval`, `localStorage`, `atob` and `btoa`, `navigator.geolocation`, and `console`. Anything else that a browser provides, such as `fetch`, `Blob` or the DOM, does not exist on iOS.

Code that follows the sections above works on both. The sections below list the behaviour that differs from the original Pebble apps, or between Android and iOS, so that existing apps can be checked against it. The source is at [github.com/coredevices/mobileapp](https://github.com/coredevices/mobileapp).

### Lifecycle

The JavaScript for an app starts when the app starts running on the watch and stops when the app exits. Launching the app again, or reconnecting the watch, starts a fresh JavaScript context, so state that must survive belongs in `localStorage`. Only one app's JavaScript runs at a time.

On iOS the `ready` event fires as soon as the app's script has been evaluated. On Android it fires once the script has loaded in the WebView. Messages from the watch that arrive before `ready` are held for up to six seconds.

On iOS the phone suspends the Pebble mobile app when it is in the background and no Bluetooth activity is pending. Timers do not fire while the app is suspended and run late when it resumes, so do not rely on `setInterval` for work that must happen while the user is not looking at the phone.

### Network Requests

Use `XMLHttpRequest`. It is the WebView's own implementation on Android and the app's implementation on iOS, where these limits apply:

- Event handlers receive an event with only a `type` property. Read the result from the request object, not from `event.target`.

- `responseType` can be `""`, `"text"`, `"json"` or `"arraybuffer"`. `"blob"` and `"document"` throw. An `arraybuffer` response is delivered as a `Uint8Array`.

- There is no `timeout` property and there are no progress events.

- Synchronous requests (`async` set to `false` in `open()`) still deliver their response asynchronously, so the response is not available when `send()` returns. Always use asynchronous requests.

`fetch()` is only available on Android. Apps that use it fail on iOS with `fetch is not defined`.

`WebSocket` is available on both platforms. On iOS `binaryType` is always `"arraybuffer"`.

### Storage

`localStorage` is separate for each app, keyed by the app's UUID, and keeps its contents across app launches and phone app restarts. Values are stored as strings, as in a browser.

On Android, values written through the `localStorage` object are saved when the app's JavaScript stops. Use `localStorage.setItem()` rather than assigning properties so that writes are not lost if the phone app is killed.

### Geolocation

`navigator.geolocation.getCurrentPosition()` and `watchPosition()` work on both platforms with these differences from a browser:

- `maximumAge` (default 0) and `timeout` (default 15 seconds) are honoured. When the timeout passes and a previous position is known, that position is returned instead of an error.

- `enableHighAccuracy` only affects `watchPosition()`.

- The position object has `coords` with `latitude`, `longitude`, `accuracy`, `altitude`, `heading` and `speed`, and no `timestamp`.

- Errors always have `code` set to `1` and a `message` string.

### Tokens

`Pebble.getAccountToken()` and `Pebble.getWatchToken()` are derived from the signed-in Pebble account (or, for the watch token, the watch serial) together with the developer ID of an appstore app or the UUID of a sideloaded app. Both tokens therefore change when an app that was tested by sideloading is installed from the appstore. Treat data stored against a token from a sideloaded build as test data.

`Pebble.getTimelineToken()` returns the token the appstore issued for the app. A sideloaded app gets a placeholder token while the _Emulate Timeline Webservice_ setting is on, which it is by default, and the failure callback when it is off. Neither token can be used with a server: the Pebble mobile app does not sync pins, so use [_local pins_](https://developer.repebble.com/guides/pebble-timeline/timeline-local-pins.md) instead.

### Watch Information

`Pebble.getActiveWatchInfo()` returns `platform`, `model`, `language` and `firmware` (`major`, `minor`, `patch`, `suffix`). The `platform` value is the connected watch's platform only when that platform is in the app's `targetPlatforms`. When the watch is running a build for an older platform, `platform` reports the platform of the build that is installed:

| Connected watch | Reported when not a target |
| --- | --- |
| flint (Pebble 2 Duo) | diorite if targeted, otherwise aplite |
| emery (Pebble Time 2) | basalt |
| gabbro (Pebble Round 2) | chalk |

Add the new platforms to `targetPlatforms` and rebuild to receive their real names.

### AppMessage

`Pebble.sendAppMessage()` follows these rules:

- Keys must be names declared in `messageKeys` in `package.json`, or numeric strings. Keys that are not declared are dropped without an error.

- Values can be strings, integers, booleans (sent as 0 or 1) and arrays of numbers (sent as a byte array). Fractional numbers are truncated to integers. Nested objects are not supported and stop the message from being sent.

- The call fails with `"Failed to connect to Pebble"` if the watch does not accept the message within five seconds. If the watch does not acknowledge the message within ten seconds, the failure callback receives an error of `"nack"`.

### Configuration Pages

`Pebble.openURL()` is only honoured in response to the `showConfiguration` event, and must be called within ten seconds of it. The page opens in a WebView inside the Pebble mobile app, not in the system browser. `data:` URLs are accepted, so a configuration page can be embedded in the app's JavaScript.

The page returns its result by navigating to `pebblejs://close#<data>`. `pebblejs://close/?<data>` and `pebblejs://close/<data>` are also accepted; `pebblejs://close?data=...` is not. The data is percent-decoded once and passed to the `webviewclosed` handler as `e.response`. It is not parsed, so call `JSON.parse(e.response)` as before. If the page is closed without data, or the user leaves it with the back button, `webviewclosed` does not fire. Read [_App Configuration_](https://developer.repebble.com/guides/user-interfaces/app-configuration.md) for the full flow.

### Plugins

The `Pebble` object has four functions for plugins (Pebble mobile app 2.0.0 or later); read [_Plugins_](https://developer.repebble.com/guides/plugins.md) before using them.

- `Pebble.enumeratePlugins()` returns an array of the installed plugins with their sources and actions.

- `Pebble.subscribeToSource(config)` subscribes to a category and item and delivers updates to `config.onData`.

- `Pebble.invokeAction(config)` runs one action on one plugin and returns a Promise that resolves with the result.

- `Pebble.sendConfigMessage(message)` pushes a message to the app's own settings page while it is open.

### Other Differences

- `Pebble.showToast()` shows a toast on Android and does nothing on iOS.

- `Pebble.getVersionCode()` is not available. Calling it throws.

- `Pebble.timelineSubscribe()`, `timelineUnsubscribe()`, `timelineSubscriptions()` and `appGlanceReload()` do nothing and never call back. Server-pushed pins and glances are not supported.

- `console.log()` output appears in `pebble logs` prefixed with the app's name and the line number. The Pebble mobile app's own log, the one included in bug reports, replaces lines containing words such as "token" or "location" with `<REDACTED>` when the setting that obfuscates log content is on; the Developer Connection log is not redacted.


---


---

# PebbleKit iOS

Source: https://developer.repebble.com/guides/communication/using-pebblekit-ios/

> **Important: PebbleKit iOS has been discontinued.** Apple has made it increasingly difficult for third-party smartwatches to provide a competitive experience on iOS. Over the years, Apple has systematically restricted capabilities that were essential to Pebble's functionality, including the ability to reply to notifications, send messages, enable inter-app communication, and properly function when the companion app is in the background. These restrictions have made it nearly impossible to build a smartwatch experience on iOS that matches the capabilities available on Android. We encourage developers to focus on Android development where Pebble can deliver its full potential without artificial platform limitations. Learn more about Apple's restrictions and their impact on third-party wearables in [this blog post](https://ericmigi.com/blog/apple-restricts-pebble-from-being-awesome-with-iphones).

This section assumes that the reader has a basic knowledge of Objective-C, Xcode as an IDE, and the delegate and block patterns.

> PebbleKit iOS should be compatible if your app uses Swift. The framework itself is written in Objective-C to avoid the requirement of the Swift runtime in pure Objective-C apps, and to improve the backwards and forwards compatibility.

### Setting Up PebbleKit iOS

If the project is using [CocoaPods](http://cocoapods.org/) (which is the recommended approach), just add `pod 'PebbleKit'` to the `Podfile` and execute `pod install`.

After installing PebbleKit iOS in the project, perform these final steps:

- If the iOS app needs to run in the background, you should update your target’s “Capabilities” in Xcode. Enable “Background Modes” and select both “Uses Bluetooth LE accessories” and “Acts as a Bluetooth LE accessory”. This should add the keys `bluetooth-peripheral` (“App shares data using CoreBluetooth”) and `bluetooth-central` (“App communicates using CoreBluetooth”) to your target’s `Info.plist` file.
- If you are using Xcode 8 or greater (and recommended for previous versions), you must also add the key `NSBluetoothPeripheralUsageDescription` (“Privacy - Bluetooth Peripheral Usage Description”) to your `Info.plist`.

> To add PebbleKit iOS manually, or some other alternatives follow the steps in the [repository](https://github.com/pebble/pebble-ios-sdk/). The documentation might also include more information that might be useful. Read it carefully.

### Targeting a Companion App

Before an iOS companion app can start communicating or exchange messages with a watchapp on Pebble, it needs to give PebbleKit a way to identify the watchapp. The UUID of your watchapp is used for this purpose.

Set the app UUID associated with the PBPebbleCentral instance. A simple way to create a UUID in standard representation to `NSUUID` is shown here:

```
// Set UUID of watchappNSUUID \*myAppUUID = [[NSUUID alloc] initWithUUIDString:@"226834ae-786e-4302-a52f-6e7efc9f990b"];[PBPebbleCentral defaultCentral].appUUID = myAppUUID;
```

If you are trying to communicate with the built-in Sports or Golf apps, their UUID are available as part of PebbleKit with `PBSportsUUID` and `PBGolfUUID`. You must register those UUID if you intend to communicate with those apps.

### Becoming a Delegate

To communicate with a Pebble watch, the class must implement `PBPebbleCentralDelegate`:

```
@interfaceViewController () \<PBPebbleCentralDelegate\>
```

The `PBPebbleCentral` class should not be instantiated directly. Instead, always use the singleton provided by `[PBPebbleCentral defaultCentral]`. An example is shown below, with the Golf app UUID:

```
central = [PBPebbleCentral defaultCentral];central.appUUID = myAppUUID;[central run];
```

Once this is done, set the class to be the delegate:

```
[PBPebbleCentral defaultCentral].delegate = self;
```

This delegate will get two callbacks: `pebbleCentral:watchDidConnect:isNew:` and `pebbleCentral:watchDidDisconnect:` every time a Pebble connects or disconnects. The app won't get connection callbacks if the Pebble is already connected when the delegate is set.

Implement these to receive the associated connection/disconnection events:

```
-(void)pebbleCentral:(PBPebbleCentral \*)central watchDidConnect:(PBWatch \*)watch isNew:(BOOL)isNew {NSLog(@"Pebble connected: %@", watch.name);// Keep a reference to this watchself.connectedWatch = watch;}-(void)pebbleCentral:(PBPebbleCentral \*)central watchDidDisconnect:(PBWatch \*)watch {NSLog(@"Pebble disconnected: %@", watch.name);// If this was the recently connected watch, forget itif ([watch isEqual:self.connectedWatch]) {self.connectedWatch = nil;}}
```

### Initiating Bluetooth Communication

Once the iOS app is correctly set up to communicate with Pebble, the final step is to actually begin communication. No communication can take place until the following is called:

```
[[PBPebbleCentral defaultCentral] run];
```

> Once this occurs, the user _may_ be shown a dialog asking for confirmation that they want the app to communicate. This means the app should not call `run:` until the appropriate moment in the UI.

### Sending Messages from iOS

Since iOS apps are built separately from their companion Pebble apps, there is no way for the build system to automatically create matching app message keys. You must therefore manually specify them in `package.json`, like so:

```
{"Temperature": 0,"WindSpeed": 1,"WindDirection": 2,"RequestData": 3,"LocationName": 4}
```

These numeric values can then be used as app message keys in your iOS app.

Messages are constructed with the `NSDictionary` class and sent to the C watchapp or watchface by the `PBPebbleCentralDelegate` when the `appMessagesPushUpdate:` function is invoked.

To send a message, prepare an `NSDictionary` object with the data to be sent to the C watchapp. Data items are added to the [`NSDictionary`](https://developer.apple.com/library/mac/documentation/Cocoa/Reference/Foundation/Classes/NSDictionary_Class/) using key-value pairs of standard data types. An example containing a string and an integer is shown below:

```
NSDictionary \*update = @{ @(0):[NSNumber pb\_numberWithUint8:42],@(1):@"a string" };
```

Send this dictionary to the watchapp using `appMessagesPushUpdate:`. The first argument is the update dictionary to send and the second argument is a callback block that will be invoked when the data has been acknowledged by the watch (or if an error occurs).

```
[self.connectedWatch appMessagesPushUpdate:update onSent:^(PBWatch \*watch, NSDictionary \*update, NSError \*error) {if (!error) {NSLog(@"Successfully sent message.");} else {NSLog(@"Error sending message: %@", error);}}];
```

Once delivered, this dictionary will be available in the C app via the [`AppMessageInboxReceived`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#AppMessageInboxReceived "AppMessageInboxReceived") callback, as detailed in [_Sending and Receiving Data_](https://developer.repebble.com/guides/communication/sending-and-receiving-data.md#inbox-received).

### Receiving Messages on iOS

To receive messages from a watchapp, register a receive handler (a block) with `appMessagesAddReceiveUpdateHandler:`. This block will be invoked with two parameters - a pointer to a `PBWatch` object describing the Pebble that sent the message and an `NSDictionary` with the message received.

```
[self.connectedWatch appMessagesAddReceiveUpdateHandler:^BOOL(PBWatch \*watch, NSDictionary \*update) {NSLog(@"Received message: %@", update);// Send Ack to Pebblereturn YES;}];
```

> Always return `YES` in the handler. This instructs PebbleKit to automatically send an ACK to Pebble, to avoid the message timing out.

Data can be read from the `NSDictionary` by first testing for each key's presence using a `!= nil` check, and reading the value if it is present:

```
NSNumber \*key = @1;// If the key is present in the received dictionaryif (update[key]) {// Read the integer valueint value = [update[key] intValue];}
```

### Other Capabilities

In addition to sending and receiving messages, PebbleKit iOS also allows more intricate interactions with Pebble. See the [PebbleKit iOS Documentation](https://developer.repebble.com/docs/pebblekit-ios.md) for more information. Some examples are shown below of what is possible:

- Checking if the watch is connected using the `connected` property of a `PBWatch`.

```
BOOL isConnected = self.watch.connected;
```

- Receiving `watchDidConnect` and `watchDidDisconnect` events through being a `PBDataloggingServiceDelegate`.

### Limitations of PebbleKit on iOS

The iOS platform imposes some restrictions on what apps can do with accessories. It also limits the capabilities of apps that are in the background. It is critical to understand these limitations when developing an app that relies on PebbleKit iOS.

On iOS, all communication between a mobile app and Pebble is managed through a communication session. This communication session is a protocol specific to iOS, with notable limitations that the reader should know and understand when developing an iOS companion app for Pebble.

#### Bluetooth Low Energy (BLE) Connections

For Pebble apps that communicate with Pebble in BLE mode, a session can be created for each app that requires one. This removes the 'one session only' restriction, but only for these BLE apps. Currently, there are several BLE only devices, such as Pebble Time Round, and Pebble 2, but all the devices using a firmware 3.8 or greater can use BLE to communicate with PebbleKit.

For BLE apps, the 'phone must launch' restriction is removed. The iOS companion app can be restarted by the watchapp if it stops working if user force-quits iOS app, or it crashes. Note that the app will not work after rebooting iOS device, which requires it be launched by the iPhone user once after boot.

#### Communication with firmware older than 3.0

PebbleKit iOS 3.1.1 is the last PebbleKit that supports communication with firmwares older than 3.0. PebbleKit iOS 4.0.0 can only communicate with Pebble devices with firmware newer than 3.0.

For newer devices like Pebble Time, Pebble Time Steel, Pebble Time Round, and Pebble 2 there should be no problem. For previous generation devices like Pebble and Pebble Steel it means that their users should upgrade their firmware to the latest firmware available for their devices using the new apps.

This change allows better compatibility and new features to be developed by 3rd parties.


---


---

# Persistent Storage

Source: https://developer.repebble.com/guides/events-and-services/persistent-storage/

Developers can use the [`Storage`](https://developer.repebble.com/docs/c/Foundation/Storage.md "Storage") API to persist multiple types of data between app launches, enabling apps to remember information previously entered by the user. A common use-case of this API is to enable the app to remember configuration data chosen in an app's configuration page, removing the tedious need to enter the information on the phone every time the watchapp is launched. Other use cases include to-to lists, stat trackers, game highscores etc.

Read [_App Configuration_](https://developer.repebble.com/guides/user-interfaces/app-configuration.md) for more information on implementing an app configuration page.

## Persistent Storage Model

Every app is allocated a fixed amount of persistent storage space and can write values to storage using a key, similar to [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage") dictionaries or the web `localStorage` API. To recall values, the app simply queries the API using the associated key. Keys are specified in the `uint32_t` type, and each value can have a size up to [`PERSIST_DATA_MAX_LENGTH`](https://developer.repebble.com/docs/c/Foundation/Storage.md#PERSIST_DATA_MAX_LENGTH "PERSIST\_DATA\_MAX\_LENGTH") (currently 256 bytes).

The total space depends on the firmware. Call [`persist_get_max_size()`](https://developer.repebble.com/docs/c/Foundation/Storage.md#persist_get_max_size "persist\_get\_max\_size") to read the limit in bytes at runtime rather than assuming a value:

```
size\_t max\_bytes = persist\_get\_max\_size();
```

On Pebble 2 Duo, Pebble Time 2 and Pebble Round 2 the limit is 1 MB per app. The storage file starts at 4 kB and grows as values are written. On aplite, basalt, chalk and diorite the SDK compiles [`persist_get_max_size()`](https://developer.repebble.com/docs/c/Foundation/Storage.md#persist_get_max_size "persist\_get\_max\_size") to the constant 4096, the 4 kB limit documented for those platforms. [`persist_get_max_size()`](https://developer.repebble.com/docs/c/Foundation/Storage.md#persist_get_max_size "persist\_get\_max\_size") was added in SDK 4.9.172; with an older SDK, assume 4 kB.

When an app is updated the values saved using the [`Storage`](https://developer.repebble.com/docs/c/Foundation/Storage.md "Storage") API will be persisted, but if it is uninstalled they will be removed.

Apps that make large use of the [`Storage`](https://developer.repebble.com/docs/c/Foundation/Storage.md "Storage") API may experience small pauses due to underlying housekeeping operations. Therefore it is recommended to read and write values when an app is launching or exiting, or during a time the user is waiting for some other action to complete.

## Types of Data

Values can be stored as boolean, integer, string, or arbitrary data structure types. Before retrieving a value, the app should check that it has been previously persisted. If it has not, a default value should be chosen as appropriate.

```
uint32\_t key = 0;int num\_items = 0;if (persist\_exists(key)) {// Read persisted valuenum\_items = persist\_read\_int(key);} else {// Choose a default valuenum\_items = 10;// Remember the default value until the user chooses their own valuepersist\_write\_int(key, num\_items);}
```

The API provides a 'read' and 'write' function for each of these types, with builtin data types retrieved through assignment, and complex ones into a buffer provided by the app. Examples of each are shown below.

### Booleans

```
uint32\_t key = 0;bool large\_font\_size = true;
```

```
// Write a boolean valuepersist\_write\_bool(key, large\_font\_size);
```

```
// Read the boolean valuebool large\_font\_size = persist\_read\_bool(key);
```

### Integers

```
uint32\_t key = 1;int highscore = 432;
```

```
// Write an integerpersist\_write\_int(key, highscore);
```

```
// Read the integer valueint highscore = persist\_read\_int(key);
```

### Strings

```
uint32\_t key = 2;char \*string = "Remember this!";
```

```
// Write the stringpersist\_write\_string(key, string);
```

```
// Read the stringchar buffer[32];persist\_read\_string(key, buffer, sizeof(buffer));
```

### Data Structures

```
typedef struct {int a;int b;} Data;uint32\_t key = 3;Data data = (Data) {.a = 32,.b = 45};
```

```
// Write the data structurepersist\_write\_data(key, &data, sizeof(Data));
```

```
// Read the data structurepersist\_read\_data(key, &data, sizeof(Data));
```

> Note: If a persisted data structure's field layout changes between app versions, the data read may no longer be compatible (see below).

## Versioning Persisted Data

As already mentioned, automatic app updates will persist data between app versions. However, if the format of persisted data changes in a new app version (or keys change), developers should version their storage scheme and correctly handle version changes appropriately.

One way to do this is to use an extra persisted integer as the storage scheme's version number. If the scheme changes, simply update the version number and migrate existing data as required. If old data cannot be migrated it should be deleted and replaced with fresh data in the correct scheme from the user. An example is shown below:

```
const uint32\_t storage\_version\_key = 786;const int current\_storage\_version = 2;
```

```
// Store the current storage scheme version numberpersist\_write\_int(storage\_version\_key, current\_storage\_version);
```

In this example, data stored in a key of `12` is now stored in a key of `13` due to a new key being inserted higher up the list of key values.

```
// The scheme has changed, increment the version numberconst int current\_storage\_version = 3;
```

```
static void migrate\_storage\_data() {// Check the last storage scheme version the app usedint last\_storage\_version = persist\_read\_int(storage\_version\_key);if (last\_storage\_version == current\_storage\_version) {// No migration necessaryreturn;}// Migrate dataswitch(last\_storage\_version) {case 0:// ...break;case 1:// ...break;case 2: {uint32\_t old\_highscore\_key = 12;uint32\_t new\_highscore\_key = 13;// Migrate to scheme version 3int highscore = persist\_read\_int(old\_highscore\_key);persist\_write\_int(new\_highscore\_key, highscore);// Delete old datapersist\_delete(old\_highscore\_key);break;}// Migration is complete, store the current storage scheme version numberpersist\_write\_int(storage\_version\_key, current\_storage\_version);}
```

## Alternative Method

In addition to the [`Storage`](https://developer.repebble.com/docs/c/Foundation/Storage.md "Storage") API, data can also be persisted using the `localStorage` API in PebbleKit JS, and communicated with the watch over [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage") when the app is lanched. However, this method uses more power and fails if the watch is not connected to the phone.


---


---

# Wakeups

Source: https://developer.repebble.com/guides/events-and-services/wakeups/

The [`Wakeup`](https://developer.repebble.com/docs/c/Foundation/Wakeup.md "Wakeup") API allows developers to schedule an app launch in the future, even if the app itself is closed in the meantime. A wakeup event is scheduled in a similar manner to a [`Timer`](https://developer.repebble.com/docs/c/Foundation/Timer.md "Timer") with a future timestamp calculated beforehand.

## Calculating Timestamps

To schedule a wakeup event, first determine the timestamp of the desired wakeup time as a `time_t` variable. Most uses of the [`Wakeup`](https://developer.repebble.com/docs/c/Foundation/Wakeup.md "Wakeup") API will fall into three distinct scenarios discussed below.

### A Future Time

Call [`time()`](https://developer.repebble.com/docs/c/Standard_C/Time.md "Time") and add the offset, measured in seconds. For example, for 30 minutes in the future:

```
// 30 minutes from nowtime\_t timestamp = time(NULL) + (30 \* SECONDS\_PER\_MINUTE);
```

### A Specific Time

Use [`clock_to_timestamp()`](https://developer.repebble.com/docs/c/Foundation/Wall_Time.md#clock_to_timestamp "clock\_to\_timestamp") to obtain a `time_t` timestamp by specifying a day of the week and hours and minutes (in 24 hour format). For example, for the next occuring Monday at 5 PM:

```
// Next occuring monday at 17:00 time\_t timestamp = clock\_to\_timestamp(MONDAY, 17, 0);
```

### Using a Timestamp Provided by a Web Service

The timestamp will need to be translated using the [`getTimezoneOffset()`](http://www.w3schools.com/jsref/jsref_gettimezoneoffset.asp) method available in PebbleKit JS or with any timezone information given by the web service.

## Scheduling a Wakeup

Once a `time_t` timestamp has been calculated, the wakeup event can be scheduled:

```
// Let the timestamp be 30 minutes from nowconst time\_t future\_timestamp = time() + (30 \* SECONDS\_PER\_MINUTE);// Choose a 'cookie' value representing the reason for the wakeupconst int cookie = 0;// If true, the user will be notified if they missed the wakeup // (i.e. their watch was off)const bool notify\_if\_missed = true;// Schedule wakeup eventWakeupId id = wakeup\_schedule(future\_timestamp, cookie, notify\_if\_missed);// Check the scheduling was successfulif(id \>= 0) {// Persist the ID so that a future launch can query itconst wakeup\_id\_key = 43;persist\_write\_int(wakeup\_id\_key, id);}
```

After scheduling a wakeup event it is possible to perform some interaction with it. For example, reading the timestamp for when the event will occur using the [`WakeupId`](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#WakeupId "WakeupId") with [`wakeup_query()`](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#wakeup_query "wakeup\_query"), and then perform simple arithmetic to get the time remaining:

```
// This will be set by wakeup\_query()time\_t wakeup\_timestamp = 0;// Is the wakeup still scheduled?if(wakeup\_query(id, &wakeup\_timestamp)) {// Get the time remainingint seconds\_remaining = wakeup\_timestamp - time(NULL);APP\_LOG(APP\_LOG\_LEVEL\_INFO, "%d seconds until wakeup", seconds\_remaining);}
```

To cancel a scheduled event, use the [`WakeupId`](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#WakeupId "WakeupId") obtained when it was scheduled:

```
// Cancel a wakeupwakeup\_cancel(id);
```

To cancel all scheduled wakeup events:

```
// Cancel all wakeupswakeup\_cancel\_all();
```

## Limitations

There are three limitations that should be taken into account when using the Wakeup API:

- There can be no more than 8 scheduled wakeup events per app at any one time.

- Wakeup events cannot be scheduled within 30 seconds of the current time.

- Wakeup events are given a one minute window either side of the wakeup time. In this time no app may schedule an event. The return [`StatusCode`](https://developer.repebble.com/docs/c/Foundation/Storage.md#StatusCode "StatusCode") of [`wakeup_schedule()`](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#wakeup_schedule "wakeup\_schedule") should be checked to determine whether the scheduling of the new event should be reattempted. A negative value indicates that the wakeup could not be scheduled successfully.

The possible [`StatusCode`](https://developer.repebble.com/docs/c/Foundation/Storage.md#StatusCode "StatusCode") values are detailed below:

| StatusCode | Value | Description |
| --- | --- | --- |
| `E_RANGE` | `-8` | The wakeup event cannot be scheduled due to another event in that period. |
| `E_INVALID_ARGUMENT` | `-4` | The time requested is in the past. |
| `E_OUT_OF_RESOURCES` | `-7` | The application has already scheduled all 8 wakeup events. |
| `E_INTERNAL` | `-3` | A system error occurred during scheduling. |

## Handling Wakeup Events

A wakeup event can occur at two different times - when the app is closed, and when it is already launched and in the foreground.

If the app is launched due to a previously scheduled wakeup event, check the [`AppLaunchReason`](https://developer.repebble.com/docs/c/Foundation/Launch_Reason.md#AppLaunchReason "AppLaunchReason") and load the app accordingly:

```
static void init() {if(launch\_reason() == APP\_LAUNCH\_WAKEUP) {// The app was started by a wakeup event.WakeupId id = 0;int32\_t reason = 0;// Get details and handle the event appropriatelywakeup\_get\_launch\_event(&id, &reason);}/\* other init code \*/}
```

If the app is expecting a wakeup to occur while it is open, use a subscription to the wakeup service to be notified of such events:

```
static void wakeup\_handler(WakeupId id, int32\_t reason) {// A wakeup event has occurred while the app was already open}
```

```
// Subscribe to wakeup servicewakeup\_service\_subscribe(wakeup\_handler);
```

The two approaches can also be combined for a unified response to being woken up, not depenent on the state of the app:

```
// Get details of the wakeupwakeup\_get\_launch\_event(&id, &reason);// Manually handle using the handlerwakeup\_handler(id, reason);
```


---


---

# Creating Pins

Source: https://developer.repebble.com/guides/pebble-timeline/pin-structure/

A timeline pin contains all the information required to be displayed on the watch, and is written in the JSON object format. It can contain basic information such as title and times, or more advanced data such as notifications, reminders, or actions that can be used out from the pin view.

## Pin Overview

The table below details the pin object fields and their function within the object. Those marked in **bold** are required.

| Field | Type | Function |
| --- | --- | --- |
| **`id`** | String (max. 64 chars) | Developer-implemented identifier for this pin event, which cannot be re-used. This means that any pin that was previously deleted cannot then be re-created with the same `id`. |
| **`time`** | String ([ISO date-time](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Date/toISOString)) | The start time of the event the pin represents, such as the beginning of a meeting. |
| `duration` | Integer number | The duration of the event the pin represents, in minutes. |
| `createNotification` | [Notification object](#notification-object) | The notification shown when the event is first created. |
| `updateNotification` | [Notification object](#notification-object) | The notification shown when the event is updated but already exists. |
| **`layout`** | [Layout object](#layout-object) | Description of the values to populate the layout when the user views the pin. |
| `reminders` | [Reminder object](#reminder-object) array (Max. 3) | Collection of event reminders to display before an event starts. |
| `actions` | [Action object](#action-object) array | Collection of event actions that can be executed by the user. |

### Notification Object

The notification objects used for `createNotification` and `updateNotification` contain only one common field: a Layout object describing the visual properties of the notification.

The other field (`time`) is used only in an `updateNotification` object. The `createNotification` type does **not** require a `time` attribute.

| Field | Type | Function |
| --- | --- | --- |
| `layout` | [Layout object](#layout-object) | The layout that will be used to display this notification. |
| `time` | String (ISO date-time) | The new time of the pin update. |

The `createNotification` is shown when the pin is first delivered to the watch.

The `updateNotification` is shown when the pin already existed and is being updated on the watch. It will only be shown if the `updateNotification.time` is newer than the last `updateNotification.time` received by the watch.

Using these fields, developers can build a great experience for their users when live updating pins. For example, when sending updates about a sports game the app could use the `createNotification` to tell the user that "The game has just been added to your timeline" and the `updateNotification` to tell them that "The game starting time has just been updated in your timeline.".

### Layout Object

The Layout object is used to describe any message shown in a customizable layout. This includes a pin in the timeline, a notification, and also reminders. Developers can choose between different layout types and customize them with attributes.

Required fields are shown in **bold**. Some layout types have additional required fields not shown below, but listed in their dedicated sections. Values for icon URIs can be found below under [Pin Icons](#pin-icons), although not all icons are available at all sizes.

| Field | Type | Function |
| --- | --- | --- |
| **`type`** | String | The type of layout the pin will use. See [_Pin Layouts_](#pin-layouts) for a list of available types. |
| `title` | String | The title of the pin when viewed. |
| `subtitle` | String | Shorter subtitle for details. |
| `body` | String | The body text of the pin. Maximum of 512 characters. |
| `tinyIcon` | String | URI of the pin's tiny icon. |
| `smallIcon` | String | URI of the pin's small icon. |
| `largeIcon` | String | URI of the pin's large icon. |

The following attributes are also available for all pin layout types **(excluding notifications and reminders)**.

| Field | Type | Function |
| --- | --- | --- |
| `primaryColor` | String | Six-digit color hexadecimal string or case-insensitive SDK constant (e.g.: "665566" or "mintgreen"), describing the primary text color. |
| `secondaryColor` | String | Similar to `primaryColor`, except applies to the layout's secondary-colored elements. |
| `backgroundColor` | String | Similar to `primaryColor`, except applies to the layout's background color. |
| `headings` | Array of Strings | List of section headings in this layout. The list must be less than 128 characters in length, including the underlying delimiters (one byte) between each item. Longer items will be truncated with an ellipsis ('...'). |
| `paragraphs` | Array of Strings | List of paragraphs in this layout. **Must equal the number of `headings`**. The list must be less than 1024 characters in length, including the underlying delimiters (one byte) between each item. Longer items will be truncated with an ellipsis ('...'). |
| `lastUpdated` | ISO date-time | Timestamp of when the pin’s data (e.g: weather forecast or sports score) was last updated. |

### Reminder Object

Reminders are synchronized to the watch and will be shown at the precise time set in the reminder. They work even when Pebble is disconnected from the user's mobile phone.

| Field | Type | Function |
| --- | --- | --- |
| `time` | String (ISO date-time) | The time the reminder is scheduled to be shown. |
| `layout` | [Layout object](#layout-object) | The layout of the reminder. |

### Action Object

| Field | Type | Function |
| --- | --- | --- |
| `title` | String | The name of the action that appears on the watch. |
| `type` | String | The type of action this will execute. See [_Pin Actions_](#pin-actions) for a list of available actions. |

## Minimal Pin Example

The example pin object shown below includes only the required fields for a generic pin.

```
{"id": "example-pin-generic-1","time": "2015-03-19T18:00:00Z","layout": {"type": "genericPin","title": "News at 6 o'clock","tinyIcon": "system://images/NOTIFICATION\_FLAG"}}
```

## Complete Pin Example

Below is a more advanced example pin object:

```
{"id": "meeting-453923","time": "2015-03-19T15:00:00Z","duration": 60,"createNotification": {"layout": {"type": "genericNotification","title": "New Item","tinyIcon": "system://images/NOTIFICATION\_FLAG","body": "A new appointment has been added to your calendar at 4pm."}},"updateNotification": {"time": "2015-03-19T16:00:00Z","layout": {"type": "genericNotification","tinyIcon": "system://images/NOTIFICATION\_FLAG","title": "Reminder","body": "The meeting has been rescheduled to 4pm."}},"layout": {"title": "Client Meeting","type": "genericPin","tinyIcon": "system://images/TIMELINE\_CALENDAR","body": "Meeting in Kepler at 4:00pm. Topic: discuss pizza toppings for party."},"reminders": [{"time": "2015-03-19T14:45:00Z","layout": {"type": "genericReminder","tinyIcon": "system://images/TIMELINE\_CALENDAR","title": "Meeting in 15 minutes"}},{"time": "2015-03-19T14:55:00Z","layout": {"type": "genericReminder","tinyIcon": "system://images/TIMELINE\_CALENDAR","title": "Meeting in 5 minutes"}}],"actions": [{"title": "View Schedule","type": "openWatchApp","launchCode": 15},{"title": "Show Directions","type": "openWatchApp","launchCode": 22}]}
```

## View Modes

When viewing pins in the timeline, they can be displayed in two different ways.

| State | Preview | Details |
| --- | --- | --- |
| Selected | ![](https://developer.repebble.com/assets/images/guides/timeline/timeline-selected.png) | Three lines of text shown from the title, location and sender. |
| Not selected | ![](https://developer.repebble.com/assets/images/guides/timeline/timeline-one-line.png) | Time, short title, and icon are shown. |

## Pin Icons

The tables below detail the available icons provided by the system. Each icon can be used when pushing a pin in the following manner:

```
"layout": {"type": "genericNotification","title": "Example Pin","tinyIcon": "system://images/NOTIFICATION\_FLAG"}
```

### Notifications

| Preview | Name | Description |
| --- | --- | --- |
| ![](https://developer.repebble.com/assets/images/guides/timeline/NOTIFICATION_GENERIC.svg) | `NOTIFICATION_GENERIC` | Generic notification |
| ![](https://developer.repebble.com/assets/images/guides/timeline/NOTIFICATION_REMINDER.svg) | `NOTIFICATION_REMINDER` | Reminder notification |
| ![](https://developer.repebble.com/assets/images/guides/timeline/NOTIFICATION_FLAG.svg) | `NOTIFICATION_FLAG` | Generic notification flag |
| ![](https://developer.repebble.com/assets/images/guides/timeline/NOTIFICATION_LIGHTHOUSE.svg) | `NOTIFICATION_LIGHTHOUSE` | Generic lighthouse |

### Generic

| Preview | Name | Description |
| --- | --- | --- |
| ![](https://developer.repebble.com/assets/images/guides/timeline/GENERIC_EMAIL.svg) | `GENERIC_EMAIL` | Generic email |
| ![](https://developer.repebble.com/assets/images/guides/timeline/GENERIC_SMS.svg) | `GENERIC_SMS` | Generic SMS icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/GENERIC_WARNING.svg) | `GENERIC_WARNING` | Generic warning icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/GENERIC_CONFIRMATION.svg) | `GENERIC_CONFIRMATION` | Generic confirmation icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/GENERIC_QUESTION.svg) | `GENERIC_QUESTION` | Generic question icon |

### Weather

| Preview | Name | Description |
| --- | --- | --- |
| ![](https://developer.repebble.com/assets/images/guides/timeline/PARTLY_CLOUDY.svg) | `PARTLY_CLOUDY` | Partly cloudy weather |
| ![](https://developer.repebble.com/assets/images/guides/timeline/CLOUDY_DAY.svg) | `CLOUDY_DAY` | Cloudy weather |
| ![](https://developer.repebble.com/assets/images/guides/timeline/LIGHT_SNOW.svg) | `LIGHT_SNOW` | Light snow weather |
| ![](https://developer.repebble.com/assets/images/guides/timeline/LIGHT_RAIN.svg) | `LIGHT_RAIN` | Light rain weather |
| ![](https://developer.repebble.com/assets/images/guides/timeline/HEAVY_RAIN.svg) | `HEAVY_RAIN` | Heavy rain weather icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/HEAVY_SNOW.svg) | `HEAVY_SNOW` | Heavy snow weather icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/TIMELINE_WEATHER.svg) | `TIMELINE_WEATHER` | Generic weather icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/TIMELINE_SUN.svg) | `TIMELINE_SUN` | Sunny weather icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/RAINING_AND_SNOWING.svg) | `RAINING_AND_SNOWING` | Raining and snowing weather icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/SUNRISE.svg) | `SUNRISE` | Sunrise weather icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/SUNSET.svg) | `SUNSET` | Sunset weather icon |

### Timeline

| Preview | Name | Description |
| --- | --- | --- |
| ![](https://developer.repebble.com/assets/images/guides/timeline/TIMELINE_MISSED_CALL.svg) | `TIMELINE_MISSED_CALL` | Generic missed call icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/TIMELINE_CALENDAR.svg) | `TIMELINE_CALENDAR` | Generic calendar event icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/TIMELINE_SPORTS.svg) | `TIMELINE_SPORTS` | Generic sports icon |

### Sports

| Preview | Name | Description |
| --- | --- | --- |
| ![](https://developer.repebble.com/assets/images/guides/timeline/TIMELINE_BASEBALL.svg) | `TIMELINE_BASEBALL` | Baseball sports icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/AMERICAN_FOOTBALL.svg) | `AMERICAN_FOOTBALL` | American football sports icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/BASKETBALL.svg) | `BASKETBALL` | Basketball sports icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/CRICKET_GAME.svg) | `CRICKET_GAME` | Cricket sports icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/SOCCER_GAME.svg) | `SOCCER_GAME` | Soccer sports icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/HOCKEY_GAME.svg) | `HOCKEY_GAME` | Hockey sports icon |

### Action Results

| Preview | Name | Description |
| --- | --- | --- |
| ![](https://developer.repebble.com/assets/images/guides/timeline/RESULT_DISMISSED.svg) | `RESULT_DISMISSED` | Dismissed event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/RESULT_DELETED.svg) | `RESULT_DELETED` | Deleted event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/RESULT_MUTE.svg) | `RESULT_MUTE` | Mute event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/RESULT_SENT.svg) | `RESULT_SENT` | Generic message sent event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/RESULT_FAILED.svg) | `RESULT_FAILED` | Generic failure event |

### Events

| Preview | Name | Description |
| --- | --- | --- |
| ![](https://developer.repebble.com/assets/images/guides/timeline/STOCKS_EVENT.svg) | `STOCKS_EVENT` | Stocks icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/MUSIC_EVENT.svg) | `MUSIC_EVENT` | Music event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/BIRTHDAY_EVENT.svg) | `BIRTHDAY_EVENT` | Birthday event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/NEWS_EVENT.svg) | `NEWS_EVENT` | Generic news story event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/SCHEDULED_EVENT.svg) | `SCHEDULED_EVENT` | Generic scheduled event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/MOVIE_EVENT.svg) | `MOVIE_EVENT` | Generic movie icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/NO_EVENTS.svg) | `NO_EVENTS` | No events icon |

### Miscellaneous

| Preview | Name | Description |
| --- | --- | --- |
| ![](https://developer.repebble.com/assets/images/guides/timeline/PAY_BILL.svg) | `PAY_BILL` | Pay bill event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/HOTEL_RESERVATION.svg) | `HOTEL_RESERVATION` | Hotel event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/TIDE_IS_HIGH.svg) | `TIDE_IS_HIGH` | High tide event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/INCOMING_PHONE_CALL.svg) | `INCOMING_PHONE_CALL` | Incoming phone call event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/DURING_PHONE_CALL.svg) | `DURING_PHONE_CALL` | Phone call event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/DURING_PHONE_CALL_CENTERED.svg) | `DURING_PHONE_CALL_CENTERED` | Phone call event centered |
| ![](https://developer.repebble.com/assets/images/guides/timeline/DISMISSED_PHONE_CALL.svg) | `DISMISSED_PHONE_CALL` | Phone call dismissed event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/CHECK_INTERNET_CONNECTION.svg) | `CHECK_INTERNET_CONNECTION` | Check Internet connection event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/GLUCOSE_MONITOR.svg) | `GLUCOSE_MONITOR` | Sensor monitor event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/ALARM_CLOCK.svg) | `ALARM_CLOCK` | Alarm clock event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/CAR_RENTAL.svg) | `CAR_RENTAL` | Generic car rental event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/DINNER_RESERVATION.svg) | `DINNER_RESERVATION` | Dinner reservation event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/RADIO_SHOW.svg) | `RADIO_SHOW` | Radio show event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/AUDIO_CASSETTE.svg) | `AUDIO_CASSETTE` | Audio cassette icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/SCHEDULED_FLIGHT.svg) | `SCHEDULED_FLIGHT` | Scheduled flight event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/REACHED_FITNESS_GOAL.svg) | `REACHED_FITNESS_GOAL` | Reached fitness goal event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/DAY_SEPARATOR.svg) | `DAY_SEPARATOR` | Day separator icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/WATCH_DISCONNECTED.svg) | `WATCH_DISCONNECTED` | Watch disconnected event |
| ![](https://developer.repebble.com/assets/images/guides/timeline/TV_SHOW.svg) | `TV_SHOW` | Generic TV show icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/LOCATION.svg) | `LOCATION` | Generic location icon |
| ![](https://developer.repebble.com/assets/images/guides/timeline/SETTINGS.svg) | `SETTINGS` | Generic settings icon |

### Custom Icons

Custom icons were introduced in SDK 4.0. They allow you to use custom images for timeline pins, by utilizing the [_Published Media_](https://developer.repebble.com/guides/tools-and-resources/app-metadata.md#published-media)`name`. E.g. `app://images/*name*`

## Pin Layouts

Developers can customize how pins, reminders and notifications are shown to the user using different layouts. The Pebble SDK includes layouts appropriate for a broad set of apps. Each layout has different customization options, called the layout attributes. Most layouts also offer the option of showing an icon, which must be one of the standard system provided icons, listed under [_Pin Icons_](#pin-icons) above.

The sub-sections below detail the available layouts and the fields they will display. Required attributes are shown in **bold**.

### Generic Layout

Generic layout for generic pins of no particular type.

**Timeline view**

#### aplite

#### basalt

#### chalk

 ![](https://developer.repebble.com/assets/images/guides/timeline/generic-pin~aplite.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/generic-pin~basalt.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/generic-pin~chalk.png)

**Detail view**

#### aplite

#### basalt

#### chalk

 ![](https://developer.repebble.com/assets/images/guides/timeline/generic-layout~aplite.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/generic-layout~basalt.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/generic-layout~chalk.png)

**Standard Attributes**

**`title`** , **`tinyIcon`** , `subtitle`, `body`.

**Color Elements**

| Layout Property | Applies To |
| --- | --- |
| `primaryColor` | Time, body |
| `secondaryColor` | Title |
| `backgroundColor` | Background |

**Example JSON**

```
{"id": "pin-generic-1","time": "2015-09-22T16:30:00Z","layout": {"type": "genericPin","title": "This is a genericPin!","tinyIcon": "system://images/NOTIFICATION\_FLAG","primaryColor": "#FFFFFF","secondaryColor": "#666666","backgroundColor": "#5556FF"}}
```

### Calendar Layout

Standard layout for pins displaying calendar events.

**Timeline view**

#### aplite

#### basalt

#### chalk

 ![](https://developer.repebble.com/assets/images/guides/timeline/calendar-pin~aplite.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/calendar-pin~basalt.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/calendar-pin~chalk.png)

**Detail view**

#### aplite

#### basalt

#### chalk

 ![](https://developer.repebble.com/assets/images/guides/timeline/calendar-layout~aplite.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/calendar-layout~basalt.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/calendar-layout~chalk.png)

**Standard Attributes**

**`title`** , `body`.

**Special Attributes**

| Field | Type | Function |
| --- | --- | --- |
| `locationName` | String | Name of the location of this pin event. Used if `shortSubtitle` is not present on the list view, and always in the detail view. |

**Color Elements**

| Layout Property | Applies To |
| --- | --- |
| `primaryColor` | Times, body |
| `secondaryColor` | Title |
| `backgroundColor` | Background |

**Example JSON**

```
{"id": "pin-calendar-1","time": "2015-03-18T15:45:00Z","duration": 60,"layout": {"type": "calendarPin","title": "Pin Layout Meeting","locationName": "Conf Room 1","body": "Discuss layout types with Design Team."}}
```

### Sports Layout

Generic layout for displaying sports game pins including team ranks, scores and records.

**Timeline view**

#### aplite

#### basalt

#### chalk

 ![](https://developer.repebble.com/assets/images/guides/timeline/sport-pin~aplite.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/sport-pin~basalt.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/sport-pin~chalk.png)

**Detail view**

#### aplite

#### basalt

#### chalk

 ![](https://developer.repebble.com/assets/images/guides/timeline/sport-layout~aplite.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/sport-layout~basalt.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/sport-layout~chalk.png)

**Standard Attributes**

**`title`** (name of the game), `subtitle` (friendly name of the period), `body` (game description), **`tinyIcon`** , `largeIcon`, `lastUpdated`.

**Special Attributes**

> Note: The `rankAway` and `rankHome` fields will be shown before the event begins, otherwise `scoreAway` and `scoreHome` will be shown.

| Field | Type | Function |
| --- | --- | --- |
| `rankAway` | String (~2 characters) | The rank of the away team. |
| `rankHome` | String (~2 characters) | The rank of the home team. |
| `nameAway` | String (Max 4 characters) | Short name of the away team. |
| `nameHome` | String (Max 4 characters) | Short name of the home team. |
| `recordAway` | String (~5 characters) | Record of the away team (wins-losses). |
| `recordHome` | String (~5 characters) | Record of the home team (wins-losses). |
| `scoreAway` | String (~2 characters) | Score of the away team. |
| `scoreHome` | String (~2 characters) | Score of the home team. |
| `sportsGameState` | String | `in-game` for in game or post game, `pre-game` for pre game. |

**Color Elements**

| Layout Property | Applies To |
| --- | --- |
| `primaryColor` | Text body |
| `secondaryColor` | Team names and scores |
| `backgroundColor` | Background |

**Example JSON**

```
{"id": "pin-sports-1","time": "2015-03-18T19:00:00Z","layout": {"type": "sportsPin","title": "Bulls at Bears","subtitle": "Halftime","body": "Game of the Century","tinyIcon": "system://images/AMERICAN\_FOOTBALL","largeIcon": "system://images/AMERICAN\_FOOTBALL","lastUpdated": "2015-03-18T18:45:00Z","rankAway": "03","rankHome": "08","nameAway": "POR","nameHome": "LAC","recordAway": "39-19","recordHome": "39-21","scoreAway": "54","scoreHome": "49","sportsGameState": "in-game"}}
```

### Weather Layout

Standard layout for pins displaying the weather.

**Timeline view**

#### aplite

#### basalt

#### chalk

 ![](https://developer.repebble.com/assets/images/guides/timeline/weather-pin~aplite.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/weather-pin~basalt.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/weather-pin~chalk.png)

**Detail view**

#### aplite

#### basalt

#### chalk

 ![](https://developer.repebble.com/assets/images/guides/timeline/weather-layout~aplite.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/weather-layout~basalt.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/weather-layout~chalk.png)

**Standard Attributes**

**`title`** (part of the day), **`tinyIcon`** , `largeIcon`, `body` (shortcast), `lastUpdated`.

**Special Attributes**

| Field | Type | Function |
| --- | --- | --- |
| `shortTitle` | String | Used instead of `title` in the main timeline view unless it is not specified. |
| `subtitle` | String | Show high/low temperatures. Note: currently only numbers and the degree symbol (°) are supported. |
| `shortSubtitle` | String | Used instead of `subtitle` in the main timeline view unless it is not specified. |
| **`locationName`** | String | Name of the location of this pin event. |
| `displayTime` | String | Use a value of 'pin' to display the pin's time in title of the detail view and description, or 'none' to not show the time. Defaults to 'pin' if not specified. |

**Color Elements**

| Layout Property | Applies To |
| --- | --- |
| `primaryColor` | All text |
| `backgroundColor` | Background |

**Example JSON**

```
{"id": "pin-weather-1","time": "2015-03-18T19:00:00Z","layout": {"type": "weatherPin","title": "Nice day","subtitle": "40/65","tinyIcon": "system://images/TIMELINE\_SUN","largeIcon": "system://images/TIMELINE\_SUN","locationName": "Palo Alto","body": "Sunny with a chance of rain.","lastUpdated": "2015-03-18T18:00:00Z"}}
```

### Generic Reminder

Generic layout for pin reminders, which can be set at various times before an event is due to occur to remind the user ahead of time.

#### aplite

#### basalt

#### chalk

 ![](https://developer.repebble.com/assets/images/guides/timeline/generic-reminder~aplite.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/generic-reminder~basalt.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/generic-reminder~chalk.png)

**Standard Attributes**

**`title`** , **`tinyIcon`**.

**Special Attributes**

| Field | Type | Function |
| --- | --- | --- |
| `locationName` | String | Name of the location of this pin event. |

**Example JSON**

```
{"id": "pin-generic-reminder-1","time": "2015-03-18T23:00:00Z","layout": {"type": "genericPin","title": "This is a genericPin!","subtitle": "With a reminder!.","tinyIcon": "system://images/NOTIFICATION\_FLAG"},"reminders": [{"time": "2015-03-18T22:55:00Z","layout": {"type": "genericReminder","title": "Reminder!","locationName": "Conf Rm 1","tinyIcon": "system://images/ALARM\_CLOCK"}}]}
```

### Generic Notification

Generic notification layout which can be used with `createNotification` and `updateNotification` to alert the user to a new pin being created on their timeline.

#### aplite

#### basalt

#### chalk

 ![](https://developer.repebble.com/assets/images/guides/timeline/generic-notification-layout~aplite.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/generic-notification-layout~basalt.png)

 ![](https://developer.repebble.com/assets/images/guides/timeline/generic-notification-layout~chalk.png)

**Standard Attributes**

**`title`** , **`tinyIcon`** , `body`.

**Color Elements**

| Layout Property | Applies To |
| --- | --- |
| `primaryColor` | Title |
| `backgroundColor` | Banner background |

**Example JSON**

```
{"id": "pin-generic-createmessage-1","time": "2015-04-30T23:45:00Z","layout": {"type": "genericPin","title": "This is a genericPin!","subtitle": "With a notification","tinyIcon": "system://images/NOTIFICATION\_FLAG"},"createNotification": {"layout": {"type": "genericNotification","title": "Notification!","tinyIcon": "system://images/NOTIFICATION\_FLAG","body": "A new genericPin has appeared!"}}}
```

## Pin Actions

Pins can be further customized by adding actions to them. This allows bi- directional interactivity for pin-based apps. These apps can have multiple actions associated with them, allowing different launch behavior depending on how the user interacts with the pin.

The table below shows the available actions that can be added to a pin. Required attributes are shown in **bold**.

| Action `type` | Description | Attributes |
| --- | --- | --- |
| `openWatchApp` | Launch the watchapp associated with this pin. The `launchCode` field of this action object will be passed to the watchapp and can be obtained with [`launch_get_args()`](https://developer.repebble.com/docs/c/Foundation/Launch_Reason.md#launch_get_args "launch\_get\_args"). | **`title`** , **`launchCode`**. |
| `http` | Execute an HTTP request that invokes this action on the remote service. | See [_HTTP Actions_](#http-actions) for full attribute details. |

### Using a Launch Code

Launch codes can be used to pass a single integer value from a specific timeline pin to the app associated with it when it is lauched from that pin. This mechanism allows the context to be given to the app to allow it to change behavior based on the action chosen.

For example, a pin could have two actions associated with an app for making restaurant table reservations that allowed the user to cancel the reservation or review the restaurant. To set up these actions, add them to the pin when it is pushed to the timeline API.

```
"actions": [{"title": "Cancel Table","type": "openWatchApp","launchCode": 15},{"title": "Leave Rating","type": "openWatchApp","launchCode": 22}]
```

### Reading the Launch Code

When the user sees the pin and opens the action menu, they can select one of these actions which will launch the watchapp (as dictated by the `openWatchApp` pin action `type`). When the app launches, use [`launch_get_args()`](https://developer.repebble.com/docs/c/Foundation/Launch_Reason.md#launch_get_args "launch\_get\_args") to read the value of the `launchCode` associated with the chosen action, and react accordingly. An example is shown below;

```
if(launch\_reason() == APP\_LAUNCH\_TIMELINE\_ACTION) {uint32\_t arg = launch\_get\_args();switch(arg) {case LAUNCH\_ARG\_CANCEL:// Cancel table UI...break;case LAUNCH\_ARG\_REVIEW:// Leave a review UI...break;}}
```

### HTTP Actions

With the `http` pin action `type`, pins can include actions that carry out an arbitrary HTTP request. This makes it possible for a web service to be used purely by pushed pins with actions that respond to those events.

The table below details the attributes of this type of pin action object. Items shown in **bold** are required.

| Attribute | Type | Default | Description |
| --- | --- | --- | --- |
| **`title`** | String | _mandatory_ | The title of the action. |
| **`url`** | String | _mandatory_ | The URL of the remote service to send the request to. |
| `method` | String | `POST` | The request method, such as `GET`, `POST`, `PUT` or `DELETE`. |
| `headers` | Object | `{}` | Dictionary of key-value pairs of headers (`Content-Type` is implied by using `bodyJSON`) as required by the remote service. |
| `bodyText` | String | `''` | The data body of the request in String format. |
| `bodyJSON` | Object | _unspecified_ | The data body of the request in JSON object format. |
| `successText` | String | "Done!" | The string to display if the action is successful. |
| `successIcon` | Pin Icon URL | `system://images/GENERIC_CONFIRMATION` | The icon to display if the action is successful. |
| `failureText` | String | "Failed!" | The string to display if the action is unsuccessful. |
| `failureIcon` | Pin Icon URL | `system://images/RESULT_FAILED` | The icon to display if the action is unsuccessful. |

> Note: `bodyText` and `bodyJSON` are mutually exclusive fields (they cannot be used together in the same request). You should choose that which is most convenient for your implementation.
> 
> Note: Do not include a body with HTTP methods that do not support one. This means that `bodyText` and `bodyJSON` cannot be used with `GET` or `DELETE` requests.

The following is an example action, using the `http` action `type` to confirm attendance at a meeting managed by a fictitious meeting scheduling service.

```
"actions": [{"type": "http","title": "Confirm Meeting","url": "http://some-meeting-service.com/api/v1/meetings/46146717","method": "PUT","headers": {"X-Request-Source": "pebble-timeline","Content-Type": "application/x-www-form-urlencoded"},"bodyText": "type=confirm&value=1","successIcon": "system://images/GENERIC\_CONFIRMATION","successText": "Confirmed!"}]
```

Alternatively, pins can use the `bodyJSON` field to encode a JSON object. Include this data using the `bodyJSON` field.

```
"actions": [{"type": "http","title": "Confirm Meeting","url": "http://some-meeting-service.com/api/v1/meetings/46146717","method": "PUT","headers": {"X-Request-Source": "pebble-timeline"},"bodyJSON": {"type": "confirm","value": true},"successIcon": "system://images/GENERIC\_CONFIRMATION","successText": "Confirmed!"}]
```

### Included Headers

When using the `http` action, the request will also include the following additional headers. Developers can use these to personalize the timeline experience to each individual user.

| Header Key | Value |
| --- | --- |
| `X-Pebble-Account-Token` | Same as [`Pebble.getAccountToken()`](https://developer.repebble.com/guides/communication/using-pebblekit-js.md) |
| `X-Pebble-Watch-Token` | Same as [`Pebble.getWatchToken()`](https://developer.repebble.com/guides/communication/using-pebblekit-js.md) |

## Testing Pins

It is also possible to push new timeline pins using the `pebble`[_Command Line Tool_](https://developer.repebble.com/guides/tools-and-resources/pebble-tool.md). Prepare your pin in a JSON file, such as `example-pin.json` shown below:

```
{"id": "pin-generic-1","time": "2015-03-18T15:45:00Z","layout": {"type": "genericPin","title": "This is a genericPin!","tinyIcon": "system://images/NOTIFICATION\_FLAG"}}
```

Push this pin to your emulator to preview how it will appear for users.

```
$ pebble insert-pin example-pin.json
```

The pin will appear as shown below:

![pin-preview](https://developer.repebble.com/assets/images/guides/timeline/generic-pin~basalt.png)

It is possible to delete the pin in a similar manner, making sure the `id` is the same as the pin to be removed:

```
$ pebble delete-pin --id pin-generic-1
```


---


---

# Local Pins

Source: https://developer.repebble.com/guides/pebble-timeline/timeline-local-pins/

PebbleKit JS can insert pins into the timeline directly from the phone. Local pins are created by the Pebble mobile app and synced to the watch, which means:

- No timeline token, API key, or appstore listing is needed, so sideloaded apps can use them.
- Pins only exist on the phone that created them - they are not shared with the user's other phones, and cannot be created while your app's JS is not running.

> The Pebble mobile app does not support the timeline web API, so pins can no longer be pushed to users from a web server. Local pins are the only way to add pins to the timeline from an app.

## Inserting a Pin

Pass a pin object (or a JSON string) in the format described in [_Creating Pins_](https://developer.repebble.com/guides/pebble-timeline/pin-structure.md):

```
Pebble.insertTimelinePin({id: 'local-pin-1',time: new Date().toISOString(),layout: {type: 'genericPin',title: 'Local pin',tinyIcon: 'system://images/NOTIFICATION\_FLAG'}});
```

The `id` is chosen by you and only needs to be unique within your app. Inserting a pin with an `id` that already exists updates that pin, rather than creating a second one.

## Deleting a Pin

Pins are removed using the same `id` they were inserted with:

```
Pebble.deleteTimelinePin('local-pin-1');
```

## Existing Timeline Web API Code

Apps written against the timeline web API do not need to be rewritten to keep working. Requests made from PebbleKit JS to `timeline-api.rebble.io` or `timeline-api.getpebble.com` under `/v1/user/pins` are intercepted by the phone and turned into local pins instead of being sent to a server - a `PUT` or `POST` inserts the pin in the request body, and a `DELETE` removes the pin named in the URL. The request completes with a `200` response and an empty body.

Only requests made by your app's JS are intercepted. Pins your backend pushes to the timeline web API will never reach the watch.

> Interception can be turned off by the user with the 'Emulate Timeline Webservice' setting in the Pebble mobile app, so new apps should call `Pebble.insertTimelinePin()` directly.

## Unsupported Fields

Local pins use the pin format described in [_Creating Pins_](https://developer.repebble.com/guides/pebble-timeline/pin-structure.md), with the following exceptions:

| Field | Behavior |
| --- | --- |
| `createNotification` | Ignored - no notification is shown when the pin is created. |
| `updateNotification` | Ignored - no notification is shown when the pin is updated. |
| `actions` | Ignored. Every local pin gets a 'Remove' action. |
| `primaryColor`, `secondaryColor`, `backgroundColor` | Ignored. |

All other fields, including `duration` and `reminders`, are supported.


---


---

# Plugins

Source: https://developer.repebble.com/guides/plugins/

A plugin is JavaScript in a `.pbw` that runs on the phone, inside the Pebble mobile app, and offers two things to other apps: _sources_, data that any watchface or watchapp can read, and _actions_, operations such as turning a light off or adding a task that any watchapp can trigger. A watchface that shows the weather no longer needs its own weather API and key; it subscribes to `weather/location` and whichever weather plugin the user has installed answers. The Pebble mobile app exposes some of its own data as built-in plugins, and the [Index 01](https://developer.repebble.com/index-01.md) assistant will call plugin actions as tools.

Plugins need the Pebble mobile app 2.0.0 or later.

The example plugins and apps are in [coredevices/pebble-apps](https://github.com/coredevices/pebble-apps). Browse published plugins on the appstore at [apps.repebble.com/plugins](https://apps.repebble.com/plugins).

## Contents

- [**Publishing Plugins**](https://developer.repebble.com/guides/plugins/publishing-plugins.md) - How to publish a plugin to the appstore with `pebble publish`, and how to let it sign users in to a service with OAuth.

- [**Using and Writing Plugins**](https://developer.repebble.com/guides/plugins/preview.md) - What plugins are, how to try them in the Pebble mobile app, how a watchapp reads plugin data from PebbleKit JS, and how to write a plugin.


---


---

# Publishing Plugins

Source: https://developer.repebble.com/guides/plugins/publishing-plugins/

## Publish a plugin

Run `pebble publish` in the plugin's project, the same way as for an app (see [_Publishing an App_](https://developer.repebble.com/guides/appstore-publishing/publishing-an-app.md)):

```
$ pebble login$ pebble publish
```

The first time, the command creates the plugin's listing: it asks for a name, a description and a plugin category. Plugins have no screenshots. Pass `--icon-small` and `--icon-large`, or let the appstore generate a line icon from the description. Later runs upload a new release to the same listing.

### From the Developer Dashboard

Plugins can also be submitted from the web, the same way as apps (see [_Publishing an App_](https://developer.repebble.com/guides/appstore-publishing/publishing-an-app.md)):

- Open the [Developer Dashboard](https://developer.repebble.com/dashboard) and click _New Plugin_.

- Upload the plugin's `.pbw`. It must have a `plugin` block and no watch binary. The dashboard shows the plugin's category, read from its manifest, and the permissions and OAuth connectors it declares.

- Enter the _App Name_ and _Description_, and upload the _Small Icon_ and _Large Icon_ or leave them empty to have a line icon generated.

- Click _Submit App_. A plugin that declares OAuth connectors goes on to connector setup (see [Sign users in with OAuth](#sign-users-in-with-oauth)).

To release a new version, open the plugin in the dashboard and click _New Release_.

## Sign users in with OAuth

A plugin that calls an API on the user's behalf can sign them in to it without shipping your client secret in the `.pbw`. The appstore keeps the secret and runs the token exchange; the plugin only receives the user's tokens.

1. Declare a connector in `package.json`, under `pebble.plugin`, with a slug of your choice:

2. Register an OAuth app with the service and set its redirect URI to:

3. Give the appstore the service's settings. `pebble publish` offers to do this after uploading; to do it later, or to change them:

4. In the plugin, start the sign-in and keep the tokens in secure storage:

`authorize` also works on the emulator: it opens the service's sign-in page in your browser, signed in as your `pebble login` account. The connector must be set up first.


---


---

# Using and Writing Plugins

Source: https://developer.repebble.com/guides/plugins/preview/

**Version:** this guide describes mobile app version 2.0.0. Anything marked **Next release** is in the next release after it. See the [changelog](#changelog) for what changed in each version.

A plugin is a small piece of JavaScript that runs on the phone and:

- **provides data** : (_sources_) that any Pebble watchface/app (and Index) can read
- **takes actions** : turn a light off, add a task, that a watchface/app (and Index) can trigger

It has a generic API, designed to allow any type of data to be exposed, in multiple formats.

Plugins ship in the Pebble mobile app 2.0.0 and later.

### Why?

- A watchface that shows the weather shouldn't need its own weather API and key. The Pebble app already fetches weather for the user's saved locations; as a plugin, any app can display that.
- If you have an interesting data source (say, a blood sugar monitor, or next-bus data), users can show it on whichever watchface they like instead of the one design you made.
- Plugins let us expose data the Pebble app has but developers couldn't get at before very easily: music, notifications, phone state, and more.
- Actions let a watch (and Index) control things like lights or tasks through a plugin, without every app integrating with every service.
- Index uses plugins too, so adding a to-do list service (like the Todoist, TickTick and Notion demos) is just a plugin, with no change to the Pebble app.

## What can I try now?

- Try the example plugins, watchface and app.
- Build a watchface or app that uses plugin data.
- Build a plugin.

Plugins and permissions are on for everyone from mobile app 2.0.0 (in 1.16 to 1.18, turn them on in **Settings → Plugins → Plugins / permissions preview** ). A **Plugins** tab appears in the Apps screen listing plugins and their settings pages. The demo apps below are on the app store.

Note: apps/plugins built for versions before 1.16 may not work, as there have been many changes to both in 1.16.

### Try the demo apps and plugins

Source for each is in [coredevices/pebble-apps](https://github.com/coredevices/pebble-apps):

- **[`weather-face`](https://github.com/coredevices/pebble-apps/tree/main/weather-face)** ("Weather Face (Plugin Demo)"): a watchface built entirely from a weather plugin: any installed one (the built-in one, `met-weather`, or yours), picked on its settings page.
- **[`complication-face`](https://github.com/coredevices/pebble-apps/tree/main/complication-face)** ("Complication Face (Plugin Demo)"): the time and date with two slots, a number and a bitmap, filled from the user's preferred readings (`preferences/complications`): each takes the first entry offering its shape that the other hasn't taken.
- **[`met-weather`](https://github.com/coredevices/pebble-apps/tree/main/met-weather)**: weather for your weather locations from MET Norway (api.met.no), in your units, an alternative to the built-in weather plugin. It can also be the watch's weather provider (Settings → Weather → Weather provider). Shows `Pebble.subscribeSource`, `navigator.geolocation` and drawing condition images in JS.
- **[`plugin-test`](https://github.com/coredevices/pebble-apps/tree/main/plugin-test)** ("Dashboard (Plugin Demo)"): a watchapp with eight tiles, each set from its settings page to any reading from any installed plugin, which shows what data the example and built-in plugins offer. Taps can take actions, and a tile can be a button for any action that takes no arguments (e.g. "Back", the default, goes to the previous app). A tile can also show the date, from the watch's own clock.
- **[`stocks`](https://github.com/coredevices/pebble-apps/tree/main/stocks)**: share prices for tickers you pick on its settings page.
- **[`hue`](https://github.com/coredevices/pebble-apps/tree/main/hue)**: Control Philips Hue lights on your local bridge (pair from its settings page).
- **[`notion`](https://github.com/coredevices/pebble-apps/tree/main/notion)**, **[`ticktick`](https://github.com/coredevices/pebble-apps/tree/main/ticktick)**, **[`todoist`](https://github.com/coredevices/pebble-apps/tree/main/todoist)**: examples of plugins that sign in with OAuth.

## Concepts

### Sources and actions

A **source** is something an app can read from a plugin, addressed in layers:

```
category home
  item room_lights the kind of thing
    instance "3" one particular room (its name property: "Kitchen")
      property brightness one reading of it
        shape numericValue -> { value: 64, unit: "%", min: 0, max: 100 }
```

You can subscribe to an _item_ and get every property of every instance of it, and updates when they change. Instances have a stable `instanceId`; `name` is the property to display for one.

An **action** is something a plugin can do (`set_on`, `add_task`). It takes JSON arguments described by a JSON Schema in the manifest, and can say which sources it affects (`targets`), so a tile showing a light knows which actions apply to it.

### Multiple instances

Updates carry `instances: [...]`, one per thing (a room, a saved location), in an order that means something: `instances[0]` is the first ([example](#three-ways-to-use-plugins)). `supportsMultiple` in a manifest just tells a settings page to offer a picker. Many readings of one thing are a [series](#series) instead.

### Categories

Apps ask for a category and item, not a plugin (`weather/location`, not "AcmeWeather"). The host serves it from whichever installed plugin provides it.

Category, item and property names are free-form, so a plugin can offer any kind of source or action. But swapping one plugin for another only works if plugins serving the same category use the same names. So if an existing category fits, like weather, match its item and property names rather than inventing your own. We'll publish the names/shapes for common categories.

Examples now:

| Category | Items | From |
| --- | --- | --- |
| `weather` | `location` | built-in |
| `calendar` | `event` | built-in |
| `phone` | `phone_state`, `find_my_phone` | built-in |
| `music` | `track` | built-in (Android) |
| `notifications` | `notification` | built-in (Android) |
| `watch` | `switch_setting`, `number_setting`, `text_setting`, `app_setting`, `app` | built-in |
| `home` | `home_lights`, `room_lights`, `light` | Hue demo |
| `finance` | `stock` | Stocks demo |
| `notes` | `destination`, `configured` | Notion demo |
| `reminders` | `list`, `configured` | Todoist, TickTick demos |
| `agent` | `chats`, `configured` | |
| `preferences` | `units`, `complications`, `weather_location` | built-in |

**Phone.** On iOS, `phone/phone_state`'s `battery_level` only changes in steps of 5%, because iOS doesn't report it any more finely.

**Weather.** `weather/location` serves one instance per place, with the user's weather locations (`preferences/weather_location`) under the same `instanceId`s. Temperatures are `numericValue`s in `°C` or `°F` (say which in `unit`), with `shortText`/`longText` in the user's units. Series start at the place's local midnight: `stepSec` 3600 for `hourly_*`, 86400 for `daily_*`.

| Property | Shapes | |
| --- | --- | --- |
| `name`, `temperature`, `feels_like`, `high`, `low` | `shortText`, `longText`, `numericValue` | `high`/`low` for the local day |
| `condition`, `condition_code` | `shortText`, `longText` (+ `icon`, `image`) | codes: `sun`, `partly_cloudy`, `cloudy`, `light_rain`, `heavy_rain`, `light_snow`, `heavy_snow`, `rain_and_snow`, `unknown` |
| `uv_index`, `precipitation` (chance, %), `humidity` (%) | `numericValue`, `shortText` | **Next release:** `uv_index` is the hour's, not today's peak |
| `wind_speed` (`m/s`, `km/h`, `mph` or `knots`), `wind_direction` (degrees it's from) | `numericValue` | |
| `utc_offset` (minutes east of UTC) | `numericValue` | |
| `sunrise`, `sunset` | `timestamp` | today's |
| `hourly_temperature`, `hourly_condition`, `hourly_condition_code` | `series` | |
| `hourly_precipitation` (chance, %), `hourly_precipitation_amount` (mm) | `series` | **Next release** |
| `daily_high`, `daily_low`, `daily_condition`, `daily_condition_code`, `daily_precipitation`, `daily_sunrise`, `daily_sunset` | `series` (`timestamp` for the sun) | |

The built-in weather plugin serves all of these, from whichever provider the user chose.

A weather plugin the user picks as their weather provider (Settings → Weather) feeds the watch's weather app and timeline pins, as well as apps. For that it needs at least `temperature`, `condition_code`, `utc_offset`, and today's and tomorrow's `daily_high`, `daily_low`, `daily_condition_code`, `daily_sunrise` and `daily_sunset`; the rest fills in what the watch shows if it's there. A place it doesn't serve, or a read that fails, falls back to Pebble's own.

A plugin is a notes / reminders / agent destination for Index when it declares a `create_note` / `create_reminder` / `send_to_agent` action _and_ serves `notes/configured` / `reminders/configured` / `agent/configured`: one instance whose `configured` `boolean` is true once the user has set everything the action needs. While it's false, the destination shows a Connect button that opens the plugin's settings page.

`send_to_agent` takes `{ message, chat_id? }` and forwards the message to an external agent. To offer a choice of chats, serve `agent/chats` (one instance per chat: its id as `instanceId`, its nickname as `name`); the chosen one is passed as `chat_id`. The Index agent can also call `send_to_agent` as a tool, so the user can ask for something to be sent to the agent by name.

The built-in Watch State plugin has two actions, both needing `LaunchApps`: `launch_app` (`{ uuid }`) opens an app or watchface in the user's locker, and `launch_previous_app` goes back to whatever ran before the current app. It also has a `watch/app` source, needing `ReadApps`: one instance per app or watchface in the locker that can be opened on the watch (plugin-only apps are left out), with the app's uuid as its id, its `name`, and its `type` (`watchapp` or `watchface`). `launch_app` targets it, taking the app's uuid as `instanceId` as well as `uuid`, so a tile showing an app can open it.

### Shapes

A property isn't typed as "a number" or "a string". It offers one or more **shapes** : fixed types that a consuming app can be confident of being able to render. The plugin sends every shape it can, and you pick one.

| Shape | For | Payload |
| --- | --- | --- |
| `shortText` | up to ~7 characters | `{ text: "72°F" }` |
| `longText` | a line of text | `{ text: "Partly cloudy" }` |
| `numericValue` | a number, with a range if it has one | `{ value: 84, unit: "%", min: 0, max: 100 }` |
| `timestamp` | a moment, in epoch seconds UTC | `{ value: 1716940800 }` |
| `boolean` | on/off state | `{ value: true }` |
| `icon` | a monochrome glyph | `{ pixels, palette, width, height }` |
| `image` | a colour bitmap | `{ pixels, palette, width, height }` |

- **Every shape of a property is the same reading,** so an app can fill a slot from whichever shape fits. A `temperature` property is `{ shortText: { text: "72°F" }, longText: { text: "72°F" }, numericValue: { value: 72, unit: "°F" } }`. Its `longText` is never "Partly cloudy, 72°F": the condition is its own property.
- Some shapes carry optional metadata (unit, min, max) so an app can render the data in context.
- `icon` and `image` are 4-bpp palettised bitmaps (base64), only produced if you ask for them with `iconPixelSize`.

A missing property or shape means the plugin can't serve it right now. Check before drawing.

#### Series

A property can also be a **series** : many readings of one thing along an axis, like the temperature for each hour ahead. Its value is a `series` wrapping the shapes it can be drawn as, each with `values` in place of its single reading:

```
hourly\_temperature: {series: {start: 1729468800,// epoch seconds UTC of values[0] (optional, with stepSec)stepSec: 3600,numericValue: { values: [14, 15, null, 16], unit: "°C" },// unit, min, max are sharedshortText:{ values: ["14°C", "15°C", null, "16°C"] },},},
```

- Every `values` array is the same length, and `null` is a missing point. `icon` and `image` series carry one bitmap per point.
- Use `start` and `stepSec` to find _now_ in the series, rather than assuming `values[0]` is.
- A series is declared as `series.<shape>`, e.g. `"hourly_temperature": ["series.numericValue", "series.shortText"]`. Any shape can be one, timestamps included: `"daily_sunrise": ["series.timestamp"]` is `{ "series": { "start": …, "stepSec": 86400, "timestamp": { "values": [1798354800, …] } } }`.
- The built-in weather plugin offers `hourly_*` and `daily_*` series on `weather/location`.

Shapes are designed so you can build for a _slot in your design_ rather than for specific data. A face with a gauge widget can offer the user anything that has a `numericValue` with a range: battery, UV index, a light's brightness. A small text slot can take any `shortText`, whatever it came from. An `icon` suits a small monochrome mark beside a reading, and an `image` suits a full-colour one.

### Permissions

Plugins introduce a fine-grained permission system, covering your plugin and your app's PKJS.

#### Declaring

Declare what your app and its plugin need once, in the `pebble` block of `package.json`:

```
"pebble": {"usesPermissions": [{"name": "Location","reason": "To show the weather where you are","required": true},{"name": "LocalNetwork","reason": "To find your lights on your home network","required": false},{"name": "Internet","parameters": { "domains": ["api.example.com"] },"reason": "To get the forecast","required": true},{"name": "Internet","parameters": { "domains": ["radar.example.com"] },"reason": "To show the rain radar","required": false}]}
```

**1.18.0.1:** give every permission a `reason` and say whether it's `required`:

- `reason`: what your app does with it, in a short sentence: "To show the weather where you are", not "Accesses your location" (the permission's name already says that). Users see it wherever they decide; past two lines it's cut off.
- `required`: whether your app works without it. Installing waits for an answer on required ones; optional ones can wait until your app first uses them.

If no entry says `required`, installing asks about all of them. Older app versions ignore both.

Each entry's `reason` and `required` cover all its parameters, so give a domain (or a `Notifications` package) used for something different its own entry, as with the radar above.

The built-in permissions are `Internet`, `LocalNetwork`, `Location`, `WatchMicrophone`, `Notifications`, `Calendar`, `Contacts`, `Timeline`, `ReadWatchSettings`/`WriteWatchSettings`, `ReadMusic`/`ControlMusic`, `LaunchApps`, `ReadApps`, `FindMyPhone`, `ReadFiles`/`WriteFiles`, `LegacyPebbleKit`, `Health` and `ShowNotifications` (showing notifications on the watch, including `Pebble.showSimpleNotificationOnPebble` and a pin's notifications).

- Each `Internet` domain is its own permission and covers its subdomains. `LocalNetwork` covers devices on the LAN.
- `Notifications` is always asked about. It can be narrowed to some apps (Android): `{ "name": "Notifications", "parameters": { "packages": ["com.google.android.apps.maps"] } }`. Each package is its own permission, and you only see those apps' notifications (by their `package` property). Users are far more likely to allow one app's notifications than all of them. A notification holding a one-time code reaches you as "Sensitive content".
- `ReadFiles` and `WriteFiles` let your settings page ask the user for a file or folder. They take no parameters: you can't name paths in the manifest. Each entry the user picks is its own permission (`ReadFiles/<path>`, or `WriteFiles/<path>` for read-write), listed on the app's page like any other, and nothing is granted without a pick. `WriteFiles` includes reading: declare both to let the user allow reading but not writing, and allowing `WriteFiles` allows `ReadFiles` with it. See [File access](#file-access).
- `LegacyPebbleKit` lets your watchapp talk to a companion app over PebbleKit Classic. A PebbleKit 2 companion doesn't need declaring: each package your appinfo lists is asked about on its own.
- `WatchMicrophone` allows watch microphone streaming to PebbleKit JS and local `mic_capture_*` capture (SDK revision 111). See {% guide\_link events-and-services/microphone %}.
- `Health` covers the `health_service_*` APIs. Declare it if you use health data. The Pebble app sends the user's choice to the watch, which enforces it once its firmware supports that; until then, and on watches that can't update, your app keeps health access whatever the user chooses. The SDK fails the build if your app or worker uses health (in JavaScript, `pebble/health` or the `health` event) without declaring it, or with `manifestVersion: 1` (coming in SDK revision 114, version 5.113). Apps built with an SDK from before health use was checked keep health access like legacy apps, even if they declare it, unless the user turns on **Ask before older apps use permissions** ; then they're asked if they declare `Health` or their appinfo lists the `health` capability.

The SDK [marks the pbw](#packaging-and-sideloading) as using permissions (`manifestVersion: 2` in its appinfo). Without that it's a legacy app, which keeps what apps had before permissions: internet access, location and timeline pins if it has PebbleKit JS, and `LegacyPebbleKit` if it has an Android companion app. Users can have legacy apps ask too, with **Ask before older apps use permissions** in settings.

Sources and actions guard themselves with **caller permissions** : what an app must hold to use them (`calendar/event` needs `Calendar`, `weather/*` needs `Location`). They take the same parameters as `usesPermissions`. A caller holding only some apps' `Notifications` is refused by a source that needs all of them, unless its instances have a `package` property to filter by.

A plugin can also define its own permissions, to guard its sources and actions:

```
"plugin": {"definesPermissions": [{ "name": "HomeControl", "label": "Control your lights", "kind": "write" }],"actions": [{ "name": "set\_on", "callerPermissions": ["HomeControl"], ... }]}
```

`kind` is `read`, `write`, `exfiltrating` or `dangerous`, and decides when users are asked, as for a built-in permission. Users are always asked about a `dangerous` one, whatever their settings. The name is scoped to your plugin, and users see your label with where it came from ("Control your lights (via Hue)").

Actions get one more check: if your plugin can send data off the phone, an app invoking its actions needs the user's permission for that too (`InvokeAction`), since the arguments go wherever your plugin can send them.

To use another plugin, declare its permissions in your `usesPermissions` with its uuid, so users can approve them when installing your app (if that plugin is already installed):

```
"usesPermissions": [{ "name": "HomeControl", "plugin": "\<Hue's uuid\>", "reason": "To turn your lights on at sunset", "required": true },{ "name": "InvokeAction", "plugin": "\<Hue's uuid\>", "reason": "To turn your lights on at sunset", "required": true }]
```

#### Approval

Network access and companion apps let data leave the phone, so they're what make reading someone's data risky. Those, and permissions that change things (`Timeline`, `ShowNotifications`, `WriteWatchSettings`, `ControlMusic`, `LaunchApps`), need the user's approval unless they've set apps to never ask. `Notifications` always needs it. Reading is up to a setting; by default:

- **An app that can send data off the phone** has the user approve each permission: the ones it declares when it's installed, and anything else (an undeclared permission, or a new domain) when it first uses it.
- **Any other app** can read without asking, since the data can't go anywhere.

While your app is running (or, for a plugin, while something reads from it), a request shows the user a notification and a card in the Pebble app ( **1.18.0.1:** an optional permission only once your app uses it). Until they answer, it fails with `PERMISSION_DENIED` (a blocked `fetch` rejects with a `NotAllowedError`), possibly after a few seconds. Try again later rather than treating it as permanent.

Users can change any permission on the app's page (or its settings page's title bar), and choose in settings when apps have to ask. Their answers follow their account to other phones, and apps added from the web store are reviewed there.

Declare everything you need up front, with a `reason`, and keep `Internet` to the domains you use: fewer prompts, and users can see what you'll do. An app holding `Location` whose only network access is `api.openweathermap.org` can't send the location anywhere else. An undeclared permission is still asked about when used, but with nothing but its name to explain it.

#### Checking a permission

Your plugin or PKJS can check one of its own permissions with `Pebble.permissions.query`, which resolves to:

- `"granted"`: using it will work, because the user allowed it or their settings allow it.
- `"prompt"`: the user has to allow it first, so tell them to, in the Pebble app.
- `"denied"`: the user turned it off for your app.

```
const state = await Pebble.permissions.query("Internet/api.example.com");
```

It takes a permission as you'd declare it (`Location`, `Internet/<domain>`, `Notifications/<package>`, ...) and doesn't count as using it. The answer is only true right now: it can change without the user doing anything, e.g. when they change their settings.

## Writing a watchface or app that uses plugins

Your app uses plugins from its PKJS (`pebble-js-app.js`), and must use [permissions](#declaring) (`manifestVersion: 2`). For a legacy app, `Pebble.enumeratePlugins()` returns nothing and every request fails with `PERMISSION_DENIED`.

### Three ways to use plugins

1. **You know exactly what you want.** Hard-code the category, item and properties, as the `weather-face` demo does with `weather/location`. Whichever weather plugin the user has, the face works. It uses the condition `image` the plugin provides - but a face that wants its own artwork could read the `condition_code` property instead (`sun`, `partly_cloudy`, `heavy_rain`, ...) and draw its own.
2. **Let the user choose.** Use `Pebble.enumeratePlugins()` to see everything available, and a settings page for the user to pick what goes where, as the `plugin-test` dashboard does. Filter by the shapes your design can draw (see [Shapes](#shapes)).
3. **Use what the user already prefers.** Users pick their favourite readings in the Pebble app (Settings → Plugins → Complications, up to five), e.g. phone battery first, then the temperature for their first weather location, then their next calendar event. `preferences/complications` lists them in order, so a face with N slots can show the first N with no configuration (see [User preferences](#user-preferences)).

**Reading a source:**

```
const subscription = Pebble.subscribeToSource({category: "weather",item: "location",properties: ["name", "temperature", "condition"],// optional hint; omit for everythingiconPixelSize: { w: 48, h: 48 },// optional; ask only if you want bitmapslimit: 50,// optional; at most this many instances// names the source doesn't declare are dropped, and the size is capped at 260×260.onData: ({ instances }) =\> {// the location picked on your settings page, else the user's firstconst here = instances.find((i) =\> i.instanceId === savedId) ?? instances[0];if (!here) return;const p = here.properties;send(p.name?.shortText?.text, p.temperature?.shortText?.text ?? "--");// any property can be missing},onError: (err) =\> console.log(err.code, err.message),});subscription.unsubscribe();// or let it end with the app
```

Every update is an envelope:

```
{pluginUuid: "...",validUntilMs: 1716940000000,instances: [// one per room{instanceId: "3",// stable: store this to remember a choiceproperties: {name:{ shortText: { text: "Kitchen" } },on:{ boolean: { value: true }, shortText: { text: "On" } },brightness: { numericValue: { value: 64, unit: "%", min: 0, max: 100 },shortText:{ text: "64%" } },},},{instanceId: "5",properties: {name:{ shortText: { text: "Living room" } },on:{ boolean: { value: false }, shortText: { text: "Off" } },},// off, so no brightness: draw what is there},],}
```

**Which plugin answers:** pass `plugin: "<uuid>"` only if you depend on that plugin, for example your own pbw's plugin: you always get it while it's installed and serves the item, whatever the user prefers. Otherwise (or if it isn't installed) you get the plugin the user chose for that item in the Pebble app (Settings → Plugins → Preferred sources), else a built-in, else the first by name. Check `pluginUuid` on the envelope if you need to know which one answered.

**Invoking an action** : `plugin` is required here, and never falls back to another plugin:

```
const result = await Pebble.invokeAction({plugin: "\<plugin's app uuid\>",action: "set\_on",args: { item: "light", instanceId: "3", on: false },});// { ok: true, text: "Kitchen off.", refreshed: ["home/light"] }// { ok: false, code: "AUTH\_REQUIRED", message: "..." }
```

**Discovering what's installed:** `Pebble.enumeratePlugins()` returns every installed plugin with its sources (items, properties and shapes) and actions.

Error codes: `PLUGIN_UNAVAILABLE`, `PERMISSION_DENIED`, `RATE_LIMITED`, `TIMEOUT`, `INVALID_REQUEST`, `UNKNOWN`, plus `AUTH_REQUIRED` and `INVALID_ARGS` for actions. An error doesn't end a subscription: it carries on, and the next update may succeed.

### User preferences

The built-in Preferences plugin tells apps how the user wants things shown and what they want to see. Each source updates when the user changes the setting.

**`preferences/units`** (no permission): one instance, every property a `shortText`.

| Property | Values |
| --- | --- |
| `locale` | e.g. `en-GB`, `de-DE`: the watch's language, else the phone's. Use it with `Intl` for decimal separators, dates and so on. |
| `temperature` | `°C`, `°F` |
| `distance` | `km`, `mi` |
| `wind_speed` | `km/h`, `mph`, `m/s`, `knots` |
| `pressure` | `hPa`, `inHg` |
| `precipitation` | `mm`, `in` |
| `clock` | `12h`, `24h` |

**`preferences/complications`** (no permission): the user's readings, one instance per filled slot, in order (`instanceId` is the slot number). Each has `category`, `item`, `property` (`shortText`) and `index` (`numericValue`): read `category/item` as usual and use instance `index`'s `property`. Reading it may need a permission like any other read; skip to the next entry when one can't be read.

```
Pebble.subscribeToSource({category: "preferences",item: "complications",onData: ({ instances }) =\> {const slot = instances[0]?.properties;if (!slot) return;const property = slot.property.shortText.text;Pebble.subscribeToSource({category: slot.category.shortText.text,item: slot.item.shortText.text,properties: [property],onData: ({ instances }) =\> show(instances[slot.index.numericValue.value]?.properties[property]),onError: () =\> show(null),});},});
```

Because slots refer to instances by position, list your instances in a meaningful, stable order, most important first.

**`preferences/weather_location`** (needs `Location`): the weather locations the user set up in the Pebble app, in their order. `instanceId` is the location's key; properties are `name`, `latitude` and `longitude` (absent for the current-location entry) and `current` (`boolean`). A weather plugin that serves one instance per location under the same `instanceId`s means the same place as the built-in one.

## Writing a plugin

A plugin ships in a `.pbw`: either alongside a watchapp/watchface, or on its own as a **plugin-only** pbw (no watch binary). It uses the pbw's uuid and name. The simplest example to copy is [`stocks`](https://github.com/coredevices/pebble-apps/tree/main/stocks).

**If your app fetches data from a service and displays it, consider splitting it into a plugin plus the app, in one pbw.** The app reads from its own plugin (pass your pbw's uuid as `plugin`), and behaves the same as it does now. But the data is also available to every other watchface and app, and to Index - and users can show it in a design other than yours.

### The manifest

Add a `plugin` block to the `pebble` section of `package.json`:

```
"pebble": {"displayName": "Stocks","uuid": "2c4b7f10-9a3d-4e6b-8f21-5d0c7e9a1b34","sdkVersion": "3","configPage": "config.html",// optional settings page (a file in the pbw, or a URL)"usesPermissions": [{"name": "Internet","parameters": { "domains": ["query1.finance.yahoo.com"] },"reason": "To get share prices",// 1.18.0.1"required": true// 1.18.0.1}],"plugin": {"description": "Share prices for the tickers the user picked.",// also read by index MCP"script": "plugin.js","sources": [{"category": "finance","items": ["stock"],"properties": {"name":["shortText"],"price": ["shortText", "longText", "numericValue"]},"supportsMultiple": true,"suggestedRefreshIntervalSec": 60}],"actions": [{"name": "add\_stock",// illustrative; the real Stocks plugin has no actions"description": "Start tracking a ticker symbol.","parameters": {// JSON Schema"type": "object","properties": { "symbol": { "type": "string" } },"required": ["symbol"]},"targets": ["finance/stock"]}]}}
```

### The script

A plugin only runs when it's needed: for a subscription, an action, or while its settings page is open. It doesn't stay running in the background. While an app is subscribed, the plugin is called regularly for fresh data (currently every `suggestedRefreshIntervalSec`, but this may change). **Next release:** `request.first` is `true` on a subscription's first request, and missing on refreshes, so you can answer quickly when an app opens (with a cached location, say) and do the slower work on the next one.

```
// plugin.jsPebble.registerSourceHandler(async (request, respond) =\> {// request: { category, item, properties?, iconPixelSize?, limit?, first? }if (request.category === "finance" && request.item === "stock") {const quotes = await loadQuotes();respond.data({validUntilMs: Date.now() + 60\_000,instances: quotes.map((q) =\> ({instanceId: q.symbol,properties: {name:{ shortText: { text: q.name } },price: { shortText: { text: `$${q.price}` }, numericValue: { value: q.price, unit: "$" } },},})),});return;}respond.error("PLUGIN\_UNAVAILABLE");});Pebble.registerActionHandler(async (request, respond) =\> {// request: { action, args }if (request.action !== "add\_stock") return respond.error("INVALID\_REQUEST");try {await addStock(request.args.symbol);// Sources this changed: subscriptions to them (the caller's included) are re-read now, so// they get the new data without waiting for the next refresh.respond.ok({ text: "Added.", refreshed: ["finance/stock"] });} catch (e) {respond.error("UNKNOWN", e.message);}});
```

What a plugin has to work with:

- **`fetch`** for HTTP, to hosts the user has allowed (see [Approval](#approval)). A blocked host rejects with an error named `NotAllowedError`. Plain-HTTP LAN devices are reachable with `LocalNetwork`. Each redirect is checked like the first request, so a redirect to a host you may not reach fails the same way.
- **`WebSocket`** under the same rules: a blocked host fires `error` then `close`. Binary frames arrive as `ArrayBuffer`. Sockets are closed when the session ends, so one only lives for the request that opened it. These aren't intended for long-running connections.
- **`navigator.geolocation`** (`getCurrentPosition`, `watchPosition`, `clearWatch`), as in PKJS. Needs `Location`; refused, it calls your error callback. Watches end with the session.
- **`localStorage`** for state, shared with your app's PKJS. A plugin is started fresh for each request, so don't keep state in variables.
- **`Pebble.secureStorage`** for credentials (tokens, API keys): `await getItem(key)`, `setItem(key, value)` and `removeItem(key)`, encrypted by the phone's keystore. Private to your plugin (PKJS can't read it) and deleted when the app is removed.
- **`await Pebble.readSource({ category, item, plugin?, properties?, iconPixelSize?, limit? })`** to read another plugin's source (built-in or not), e.g. `preferences/units` (see [User preferences](#user-preferences)). It rejects with `PLUGIN_UNAVAILABLE`, `PERMISSION_DENIED`, `INVALID_REQUEST` or `TIMEOUT`.
- **`Pebble.subscribeSource(sameRequest)`** in your source handler, so the handler runs again whenever that source changes (`request.trigger` says which), while anything is subscribed to yours. Call it on every run: whatever a run doesn't subscribe to is dropped. While subscribed, `readSource` answers from the subscription. At most 8; changes are debounced by a second.

```
Pebble.registerSourceHandler(async function (request, respond) {var units = { category: 'preferences', item: 'units' };Pebble.subscribeSource(units);var unit = (await Pebble.readSource(units)).instances[0].properties.temperature.shortText.text;// ...});
```

Either way you read with your plugin's permissions. What you read can reach your callers, so each of your sources and actions must require of its callers at least what you declared to read it (declared Maps' `Notifications`? Require Maps' notifications of your callers). A plugin can't read itself, or one that already reads it.

- **`Pebble.refreshSources(["finance/stock"])`** when data changes outside a request (for example, the user added a ticker on the settings page).
- **`Pebble.oauth`** for sign-in with OAuth providers, without the plugin ever holding a client secret. Declare the connector in the manifest (`"oauth": { "todoist": {} }`), then `await Pebble.oauth.authorize("todoist")` for a token and `Pebble.oauth.refresh("todoist", broker_refresh)` to renew it; keep both in `Pebble.secureStorage`. The connector has to be registered with the Pebble app store (see the [`todoist`](https://github.com/coredevices/pebble-apps/tree/main/todoist) example).
- **`Pebble.fileSystem`** for files and folders on the phone the user has handed your plugin from its settings page (see [File access](#file-access)); needs `ReadFiles` / `WriteFiles`. `await Pebble.fileSystem.getHandle(id)` gives a `FileSystemFileHandle` / `FileSystemDirectoryHandle` with the browser [File System Access API](https://developer.mozilla.org/en-US/docs/Web/API/File_System_API) surface: `getFile()`, `createWritable()`, `getFileHandle()`, `getDirectoryHandle()`, `removeEntry()`, `entries()`, `queryPermission()`.
- **`Pebble.insertTimelinePin(pin)`** and **`Pebble.deleteTimelinePin(id)`**, as in PKJS, with the [pin JSON](https://developer.repebble.com/guides/pebble-timeline/pin-structure.md). A pin's `createNotification` is shown when it's first inserted, and its `updateNotification` when a later insert changes it. Pins need `Timeline`; their notifications need `ShowNotifications` too.
- **`Pebble.showNotification({ layout, actions? })`** to show a notification on the watch, with the same `layout` as a pin's (`type` is `genericNotification` or `commNotification`). Needs `ShowNotifications`.
- **`pluginAction` actions** on a pin or notification (including a pin's `createNotification`/`updateNotification`): `{ title: "Done", type: "pluginAction", action: "complete", args: { id: "42" } }`. Picking it on the watch calls your action handler with that `action` and `args`; the watch shows your `respond.ok` `text` (or "Done"), or "Failed" on an error. Add `inputArg: "text"` (and optionally `replies: ["Yes", "No"]`) to ask the user for a reply by voice, emoji or a canned reply; it arrives in `args.text`.
- **`console.log`** shows up in `pebble logs`, beside your app's PKJS logs.
- Nothing else: unlike PKJS, a plugin has no WebView APIs.

Return every property and shape you can; text shapes cost nothing once you have the data, and the app picks. Only produce `icon`/`image` when the request has `iconPixelSize`. If your source caps how many instances it returns, let `limit` (1 to 200) override the cap; the app drops any instances past it, or past 200 without one.

The Pebble app checks every update before an app sees it: a shape your manifest doesn't declare, or one that doesn't match its format (above), is dropped. Why shows up in `pebble logs`.

### Settings pages

Until now, a PKJS settings page had to be hosted somewhere (or generated with Clay), and could only pass data through its URL + when it closed. Settings pages can now be bundled in the pbw, and can message your plugin/PKJS code in real-time while it's open.

Set `configPage` in `package.json` to an HTML file in the project (bundled into the pbw) or a URL. If it's set, it's used instead of the legacy `showConfiguration` flow.

A settings page has the same network access as your app: everything it loads or connects to (scripts, styles, fonts, images, `fetch`, WebSockets) must be on a domain you declared in `Internet` and the user allowed. Bundle what the page needs rather than loading it from a CDN.

`LocalNetwork` doesn't apply to a settings page; reach LAN devices through your plugin or PKJS. See [Restrictions](#restrictions) for the web APIs settings pages lose on Android.

```
// in the pagePebble.addEventListener("ready", (e) =\> { /\* e.target ('plugin' or 'pkjs') is up \*/ });const reply = await Pebble.sendMessage("plugin", { type: "listTickers" });// in plugin.jsPebble.registerConfigHandler((message, respond) =\> respond({ tickers: tickers() }));// in pebble-js-app.jsPebble.addEventListener("configmessage", (e) =\> e.respond({ theme: theme() }));
```

Wait for `ready` before sending: the plugin is started when the page opens.

Because a page can only reach your declared domains, links to anywhere else (your source code, a help page) won't open in it. Use `Pebble.openUrl` instead: the user sees the address and can open it in their browser. It takes an http(s) url and resolves to whether they opened it.

```
const opened = await Pebble.openUrl("https://github.com/you/your-plugin");
```

A link to an app on the app store, followed or passed to `Pebble.openUrl`, opens that app's page in the Pebble app straight away, without asking. That's an app's store page (`https://apps.repebble.com/91-dub-v4-0_52b231c2b70e1c159500009b`, or just the id after the `/`) or `pebble://appstore/<id>`. Use it to point users at a companion watchface or plugin.

For an example, see the `plugin-test` dashboard: its settings page fills its dropdowns from PKJS (built from `enumeratePlugins`) and sends each change straight back, so the watch updates as the user edits, with no save button.

#### Restrictions

These apply to every app, plugin or not:

- **Domains.** PKJS, plugins and settings pages (and any page a settings page navigates to, such as a sign-in page) can only reach declared, allowed `Internet` domains ([legacy apps](#declaring) keep their old access unless the user changes it). In a settings page a blocked load just fails, with no prompt, so a page that comes up blank is often missing a domain.
- **Android web APIs.** PKJS and settings pages have no WebRTC, `WebTransport`, `WebSocketStream`, workers or service workers. PKJS also has no frames or `customElements`; settings pages have no `<object>`/`<embed>`, and lose `srcdoc` and `javascript:` frames; each iframe a settings page adds is reloaded once straight away. Settings pages had no `customElements` in 1.18; they do again from 2.0.0.

### File access

A plugin can read and write files and folders the user hands it. Declare `ReadFiles` (and/or `WriteFiles` to change files; allowing it allows reading too) in `usesPermissions`.

With that permission, your settings page can open a file or folder picker in the matching mode, and each pick grants access to that entry. Keep its id: your plugin can use the entry outside the settings page too, e.g. to write a file in response to an action, or to read data for a source.

```
// in the settings pageconst folder = await Pebble.showDirectoryPicker({ mode: "readwrite" });// orconst [file] = await Pebble.showOpenFilePicker({ types: [{ accept: { "text/markdown": [".md"] } }] });await Pebble.sendMessage("plugin", { type: "setFolder", id: folder.id });const held = await Pebble.fileSystem.grants();// [{ id, kind, name, mode }]await Pebble.fileSystem.revoke(held[0].id);// in plugin.jsPebble.registerConfigHandler((message, respond) =\> {if (message.type === "setFolder") localStorage.setItem("folder", message.id);respond({ ok: true });});Pebble.registerActionHandler(async (request, respond) =\> {const dir = await Pebble.fileSystem.getHandle(localStorage.getItem("folder"));const file = await dir.getFileHandle("inbox.md", { create: true });const existing = await (await file.getFile()).text();const writable = await file.createWritable();await writable.write(existing + "\n- " + request.args.text);await writable.close();for await (const [name, entry] of dir.entries()) console.log(name, entry.kind);respond.ok({ text: "Added." });});
```

Cancelling the picker rejects with an `AbortError`; a plugin the user hasn't allowed `ReadFiles` (or `WriteFiles`, for a read-write pick) gets `NotAllowedError`, as does writing through a read-only pick, or any use of an entry the user has since withdrawn.

Give up access you no longer need (e.g. when the user picks a different folder) with `Pebble.fileSystem.revoke(id)`.

### Packaging and sideloading

Build with `pebble build`, using SDK 4.44 or later and `pebble-tool` 5.1.0 or later. The build bundles the plugin script and a local `configPage` into the pbw, and checks the `plugin` block when the project is configured.

A plugin-only project (no `src/c`) sets `"projectType": "plugin"` in `package.json`. The pbw is marked as using [permissions](#declaring) (`manifestVersion` 2). The plugins in [coredevices/pebble-apps](https://github.com/coredevices/pebble-apps) are worked examples.

## Future

We're planning:

- Likely: passing parameters in subscription requests (e.g. to ask for the weather at an arbitrary location)
- Likely: A watch-side (C / Alloy) API, so apps can use plugins without any phone-side JS.
- Likely: an API to receive push messages to a plugin, to trigger some work
- A way to cache images on the watch (the Weather and Complication demo faces need a phone connection to display images after restarting, right now)
- PebbleKit-Android 2.0 plugin support.
- More built-in plugins exposing more things.
- Support `Pebble.oauth` callbacks without using the app store broker service.

## Changelog

Changes to plugins, permissions and settings pages in each version of the mobile app.

**Next release**

- `weather/location` `uv_index` is the UV index for the hour the forecast was fetched, not today's peak.
- `weather/location` has `hourly_precipitation` (each hour's chance of rain, %) and `hourly_precipitation_amount` (mm). A weather provider plugin's are sent to the watch.
- A source request has `first: true` on a subscription's first request ([Writing a plugin](#writing-a-plugin)).

**2.0.0**

- Plugins and permissions are on for everyone: the **Plugins / permissions preview** setting is gone.
- Subscriptions and reads take `limit`, the most instances you get back, up to 200 (also the most you get without one). `calendar/event` returns the next 10 events unless you ask for more.
- `calendar/event` has a `description` (`longText`, up to 300 characters, as on timeline pins).
- `Health` can be allowed or denied for each app that declares it, and is sent to the watch, which enforces it once its firmware supports that. Apps built with an older SDK are only asked about it under **Ask before older apps use permissions** , including for the appinfo `health` capability.
- Settings pages on Android have `customElements` again, so pages using web components load ([Restrictions](#restrictions)).

**1.18.0.1**

- `reason` and `required` on each entry in `usesPermissions` ([Declaring](#declaring)). Installing and store listings split permissions into Required and Optional, installing waits only for the required ones, and an optional one is asked about when the app first uses it.

**1.18.0**

- `Pebble.insertTimelinePin`, `Pebble.deleteTimelinePin` and `Pebble.showNotification` for plugins, and `pluginAction` actions on pins and notifications, which call your action handler.
- New permissions: `ShowNotifications` and `ReadApps`.
- The Watch State plugin's `watch/app` source, targeted by `launch_app`.
- A settings page can link to an app on the app store, opening its page in the Pebble app.
- A settings page's title bar has the app's permissions, and a request made while the page is open shows there instead of as a notification.
- Settings pages can only reach declared, allowed `Internet` domains, for everything they load or connect to, and other ways around network permissions were closed.
- Fixed `image` series being rejected.
- Fixed a bundled `configPage` not opening for an app from the store that has no plugin.
- An app from a store that doesn't send its manifest (permissions, settings page) gets them from its pbw.

**1.17.0.1**

- A notification holding a one-time code reaches plugins with its text replaced by "Sensitive content".

**1.17.0**

- `Pebble.permissions.query` ([Checking a permission](#checking-a-permission)).
- A `fetch` blocked by permissions rejects with a `NotAllowedError`, distinct from a network error.
- Each permission on an app's page shows when it was last used.

**1.16.0.5**

- `Pebble.openUrl` for settings pages, to open links in the browser.

**1.16.0.4**

- The `dangerous` permission kind: always asked about, whatever the user's settings.
- Legacy apps (without `manifestVersion` 2) can't use plugins.
- Permission decisions follow the user's account to other phones, and apps added from the web store are reviewed there.

**1.16.0.3**

- `Notifications` can be narrowed to some apps' packages, each its own permission.
- Plugins can read other plugins' sources: `Pebble.readSource` and `Pebble.subscribeSource`.
- The built-in Preferences plugin ([User preferences](#user-preferences)).
- A weather plugin can be the user's weather provider, feeding the watch's weather app and timeline.
- An app updating to `manifestVersion` 2 loses the permissions it had as a legacy app.
- XHR permission checks use the URL and headers actually sent.
- Fixed sideloading plugin-only pbws.

**1.16.0.1**

- [Series](#series).
- Shapes are checked against the manifest, and anything undeclared or malformed is dropped (and logged).
- Plugin logs in `pebble logs`.
- File access: `ReadFiles`/`WriteFiles`, the pickers and `Pebble.fileSystem` ([File access](#file-access)).
- `WatchMicrophone`.
- `agent` destinations (`send_to_agent`) for Index.
- WebSockets can send handshake headers; network permission checks also look at the `Host` header.
- Settings pages are limited by network permissions.

**1.16.0**

- Installing from the store asks about every declared permission.
- Legacy apps' permissions are collapsed on the app's page unless the user has them ask.

**1.15.0.1**

- `Pebble.secureStorage`.
- Permissions can be left undecided.

**1.15.0**

- The permission system: `usesPermissions`, `definesPermissions`, `InvokeAction` and `LegacyPebbleKit`, with permissions on each app's page.
- Plugins on the app store.
- The Watch State plugin (`launch_app`, `launch_previous_app`).
- `navigator.geolocation` and `WebSocket` for plugins.

Earlier versions (1.11 to 1.14) had an early version of plugins, including `Pebble.oauth`. Much changed in 1.16, so apps and plugins built for them may not work.


---


---

# PebbleKit JavaScript Documentation

Source: https://developer.repebble.com/docs/pebblekit-js/

PebbleKit JS is a JavaScript component of the Pebble SDK which runs within the Pebble mobile application. It provides access to GPS, storage and Internet connectivity to applications running on Pebble smartwatches.

 Want to create apps or faces for Pebble written entirely in JS? For that, use [Alloy](https://developer.repebble.com/guides/alloy.md). 

The PebbleKit JS API is provided via the `Pebble` namespace:

* * *

#### [Pebble](https://developer.repebble.com/docs/pebblekit-js/Pebble.md)

* * *

PebbleKit JS also provides access to the following standard JS functionality:

- [WebSockets](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API)
- [XMLHttpRequest](https://developer.mozilla.org/en-US/docs/Web/API/XMLHttpRequest)
- [Geolocation](https://developer.mozilla.org/en-US/docs/Web/API/Geolocation)
- [LocalStorage](https://developer.mozilla.org/en-US/docs/Web/API/LocalStorage)


---


---

# AppMessage

Source: https://developer.repebble.com/docs/c/Foundation/AppMessage/

Bi-directional communication between phone apps and Pebble watchapps

AppMessage is a bi-directional messaging subsystem that enables communication between phone apps and Pebble watchapps. This is accomplished by allowing phone and watchapps to exchange arbitrary sets of key/value pairs. The key/value pairs are stored in the form of a Dictionary, the layout of which is left for the application developer to define.

AppMessage implements a push-oriented messaging protocol, enabling your app to call functions and methods to push messages from Pebble to phone and vice versa. The protocol is symmetric: both Pebble and the phone can send messages. All messages are acknowledged. In this context, there is no client-server model, as such.

During the sending phase, one side initiates the communication by transferring a dictionary over the air. The other side then receives this message and is given an opportunity to perform actions on that data. As soon as possible, the other side is expected to reply to the message with a simple acknowledgment that the message was received successfully.

PebbleKit JavaScript provides you with a set of standard JavaScript APIs that let your app receive messages from the watch, make HTTP requests, and send new messages to the watch. AppMessage APIs are used to send and receive data. A Pebble watchapp can use the resources of the connected phone to fetch information from web services, send information to web APIs, or store login credentials. On the JavaScript side, you communicate with Pebble via a Pebble object exposed in the namespace.

Messages always need to get either ACKnowledged or "NACK'ed," that is, not acknowledged. If not, messages will result in a time-out failure. The AppMessage subsystem takes care of this implicitly. In the phone libraries, this step is a bit more explicit.

The Pebble watch interfaces make a distinction between the Inbox and the Outbox calls. The Inbox receives messages from the phone on the watch; the Outbox sends messages from the watch to the phone. These two buffers can be managed separately.

#### Warning

A critical constraint of AppMessage is that messages are limited in size. An ingoing (outgoing) message larger than the inbox (outbox) will not be transmitted and will generate an error. You can choose your inbox and outbox size when you call [app\_message\_open()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_open).

Pebble SDK provides a static minimum guaranteed size (APP\_MESSAGE\_INBOX\_SIZE\_MINIMUM and APP\_MESSAGE\_OUTBOX\_SIZE\_MINIMUM). Requesting a buffer of the minimum guaranteed size (or smaller) is always guaranteed to succeed on all Pebbles in this SDK version or higher, and with every phone.

In some context, Pebble might be able to provide your application with larger inbox/outbox. You can call [app\_message\_inbox\_size\_maximum()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_inbox_size_maximum) and [app\_message\_outbox\_size\_maximum()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_size_maximum) in your code to get the largest possible value you can use.

To always get the largest buffer available, follow this best practice:

app\_message\_open([app\_message\_inbox\_size\_maximum()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_inbox_size_maximum), [app\_message\_outbox\_size\_maximum()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_size_maximum))

AppMessage uses your application heap space. That means that the sizes you pick for the AppMessage inbox and outbox buffers are important in optimizing your app’s performance. The more you use for AppMessage, the less space you’ll have for the rest of your app.

To register callbacks, you should call [app\_message\_register\_inbox\_received()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_register_inbox_received), [app\_message\_register\_inbox\_dropped()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_register_inbox_dropped), [app\_message\_register\_outbox\_sent()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_register_outbox_sent), [app\_message\_register\_outbox\_failed()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_register_outbox_failed).

Pebble recommends that you call them before [app\_message\_open()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_open) to ensure you do not miss a message arriving between starting AppMessage and registering the callback. You can set a context that will be passed to all the callbacks with [app\_message\_set\_context()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_set_context).

In circumstances that may not be ideal, when using AppMessage several types of errors may occur. For example:

- The send can’t start because the system state won't allow for a success. Several reasons you're unable to perform a send: A send() is already occurring (only one is possible at a time) or Bluetooth is not enabled or connected.

- The send and receive occur, but the receiver can’t accept the message. For instance, there is no app that receives such a message.

- The send occurs, but the receiver either does not actually receive the message or can’t handle it in a timely fashion.

- In the case of a dropped message, the phone sends a message to the watchapp, while there is still an unprocessed message in the Inbox.

Other errors are possible and described by [AppMessageResult](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#AppMessageResult). A client of the AppMessage interface should use the result codes to be more robust in the face of communication problems either in the field or while debugging.

Refer to the

[App Communication in the Pebble Developer Guides](https://developer.repebble.com/guides/pebble-apps/communications/)
 for a conceptual overview and code usage. 

For code examples, refer to the SDK Examples that directly use App Message. These include:

- [pebblekit-js-weather](https://github.com/pebble-examples/pebblekit-js-weather)

- [pebblekit-js-quotes](https://github.com/pebble-examples/pebblekit-js-quotes) 

## Function Documentation

[AppMessageResult](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#AppMessageResult) app\_message\_open(const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) size\_inbound, const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) size\_outbound)

Open AppMessage to transfers.

Use [dict\_calc\_buffer\_size\_from\_tuplets()](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_calc_buffer_size_from_tuplets) or dict\_calc\_buffer\_size() to estimate the size you need.

##### Note

It is recommended that if the Inbox will be used, that at least the Inbox callbacks should be registered before this call. Otherwise it is possible for an Inbox message to be NACK'ed without being seen by the application.

#### Parameters
 size\_inbound (in)

The required size for the Inbox buffer

 size\_outbound (in)

The required size for the Outbox buffer

#### Returns

A result code such as APP\_MSG\_OK or APP\_MSG\_OUT\_OF\_MEMORY.

void app\_message\_deregister\_callbacks(void)

Deregisters all callbacks and their context.

void \* app\_message\_get\_context(void)

Gets the context that will be passed to all AppMessage callbacks.

#### Returns

The current context on record.

void \* app\_message\_set\_context(void \* context)

Sets the context that will be passed to all AppMessage callbacks.

#### Parameters
 context (in)

The context that will be passed to all AppMessage callbacks.

#### Returns

The previous context that was on record.

[AppMessageInboxReceived](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#AppMessageInboxReceived) app\_message\_register\_inbox\_received([AppMessageInboxReceived](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#AppMessageInboxReceived) received\_callback)

Registers a function that will be called after any Inbox message is received successfully.

Only one callback may be registered at a time. Each subsequent call to this function will replace the previous callback. The callback is optional; setting it to NULL will deregister the current callback and no function will be called anymore.

#### Parameters
 received\_callback (in)

The callback that will be called going forward; NULL to not have a callback.

#### Returns

The previous callback (or NULL) that was on record.

[AppMessageInboxDropped](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#AppMessageInboxDropped) app\_message\_register\_inbox\_dropped([AppMessageInboxDropped](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#AppMessageInboxDropped) dropped\_callback)

Registers a function that will be called after any Inbox message is received but dropped by the system.

Only one callback may be registered at a time. Each subsequent call to this function will replace the previous callback. The callback is optional; setting it to NULL will deregister the current callback and no function will be called anymore.

#### Parameters
 dropped\_callback (in)

The callback that will be called going forward; NULL to not have a callback.

#### Returns

The previous callback (or NULL) that was on record.

[AppMessageOutboxSent](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#AppMessageOutboxSent) app\_message\_register\_outbox\_sent([AppMessageOutboxSent](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#AppMessageOutboxSent) sent\_callback)

Registers a function that will be called after any Outbox message is sent and an ACK reply occurs in a timely fashion.

Only one callback may be registered at a time. Each subsequent call to this function will replace the previous callback. The callback is optional; setting it to NULL will deregister the current callback and no function will be called anymore.

#### Parameters
 sent\_callback (in)

The callback that will be called going forward; NULL to not have a callback.

#### Returns

The previous callback (or NULL) that was on record.

[AppMessageOutboxFailed](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#AppMessageOutboxFailed) app\_message\_register\_outbox\_failed([AppMessageOutboxFailed](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#AppMessageOutboxFailed) failed\_callback)

Registers a function that will be called after any Outbox message is not sent with a timely ACK reply. The call to [app\_message\_outbox\_send()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_send) must have succeeded.

Only one callback may be registered at a time. Each subsequent call to this function will replace the previous callback. The callback is optional; setting it to NULL will deregister the current callback and no function will be called anymore.

#### Parameters
 failed\_callback (in)

The callback that will be called going forward; NULL to not have a callback.

#### Returns

The previous callback (or NULL) that was on record.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) app\_message\_inbox\_size\_maximum(void)

Programatically determine the inbox size maximum in the current configuration.

#### Returns

The inbox size maximum on this firmware.

#### See Also
[APP\_MESSAGE\_INBOX\_SIZE\_MINIMUM](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#APP_MESSAGE_INBOX_SIZE_MINIMUM)  
[app\_message\_outbox\_size\_maximum()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_size_maximum)

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) app\_message\_inbox\_size\_maximum(void)

Programatically determine the inbox size maximum in the current configuration.

#### Returns

The inbox size maximum on this firmware.

#### See Also
[APP\_MESSAGE\_INBOX\_SIZE\_MINIMUM](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#APP_MESSAGE_INBOX_SIZE_MINIMUM)  
[app\_message\_outbox\_size\_maximum()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_size_maximum)

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) app\_message\_inbox\_size\_maximum(void)

Programmatically determine the inbox size maximum in the current configuration.

#### Returns

The inbox size maximum on this firmware.

#### See Also
[APP\_MESSAGE\_INBOX\_SIZE\_MINIMUM](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#APP_MESSAGE_INBOX_SIZE_MINIMUM)  
[app\_message\_outbox\_size\_maximum()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_size_maximum)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) app\_message\_outbox\_size\_maximum(void)

Programatically determine the outbox size maximum in the current configuration.

#### Returns

The outbox size maximum on this firmware.

#### See Also
[APP\_MESSAGE\_OUTBOX\_SIZE\_MINIMUM](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#APP_MESSAGE_OUTBOX_SIZE_MINIMUM)  
[app\_message\_inbox\_size\_maximum()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_inbox_size_maximum)

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) app\_message\_outbox\_size\_maximum(void)

Programatically determine the outbox size maximum in the current configuration.

#### Returns

The outbox size maximum on this firmware.

#### See Also
[APP\_MESSAGE\_OUTBOX\_SIZE\_MINIMUM](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#APP_MESSAGE_OUTBOX_SIZE_MINIMUM)  
[app\_message\_inbox\_size\_maximum()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_inbox_size_maximum)

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) app\_message\_outbox\_size\_maximum(void)

Programmatically determine the outbox size maximum in the current configuration.

#### Returns

The outbox size maximum on this firmware.

#### See Also
[APP\_MESSAGE\_OUTBOX\_SIZE\_MINIMUM](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#APP_MESSAGE_OUTBOX_SIZE_MINIMUM)  
[app\_message\_inbox\_size\_maximum()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_inbox_size_maximum)

[AppMessageResult](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#AppMessageResult) app\_message\_outbox\_begin([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \*\* iterator)

Begin writing to the Outbox's Dictionary buffer.

##### Note

After a successful call, one can add values to the dictionary using functions like [dict\_write\_data()](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_write_data) and friends.

#### Parameters
 iterator (out)

Location to write the [DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) pointer. This will be NULL on failure.

#### Returns

A result code, including but not limited to APP\_MSG\_OK, APP\_MSG\_INVALID\_ARGS or APP\_MSG\_BUSY.

#### See Also
[Dictionary](https://developer.repebble.com/docs/c/Foundation/Dictionary.md)

[AppMessageResult](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#AppMessageResult) app\_message\_outbox\_send(void)

Sends the outbound dictionary.

#### Returns

A result code, including but not limited to APP\_MSG\_OK or APP\_MSG\_BUSY. The APP\_MSG\_OK code does not mean that the message was sent successfully, but only that the start of processing was successful. Since this call is asynchronous, callbacks provide the final result instead.

#### See Also
[AppMessageOutboxSent](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#AppMessageOutboxSent)  
[AppMessageOutboxFailed](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#AppMessageOutboxFailed)

## Enum Documentation

enum AppMessageResult

AppMessage result codes.

#### Enumerators
APP\_MSG\_OK

(0) All good, operation was successful.

APP\_MSG\_SEND\_TIMEOUT

(2) The other end did not confirm receiving the sent data with an (n)ack in time.

APP\_MSG\_SEND\_REJECTED

(4) The other end rejected the sent data, with a "nack" reply.

APP\_MSG\_NOT\_CONNECTED

(8) The other end was not connected.

APP\_MSG\_APP\_NOT\_RUNNING

(16) The local application was not running.

APP\_MSG\_INVALID\_ARGS

(32) The function was called with invalid arguments.

APP\_MSG\_BUSY

(64) There are pending (in or outbound) messages that need to be processed first before new ones can be received or sent.

APP\_MSG\_BUFFER\_OVERFLOW

(128) The buffer was too small to contain the incoming message.

APP\_MSG\_ALREADY\_RELEASED

(512) The resource had already been released.

APP\_MSG\_CALLBACK\_ALREADY\_REGISTERED

(1024) The callback was already registered.

APP\_MSG\_CALLBACK\_NOT\_REGISTERED

(2048) The callback could not be deregistered, because it had not been registered before.

APP\_MSG\_OUT\_OF\_MEMORY

(4096) The system did not have sufficient application memory to perform the requested operation.

APP\_MSG\_CLOSED

(8192) App message was closed.

APP\_MSG\_INTERNAL\_ERROR

(16384) An internal OS error prevented AppMessage from completing an operation.

APP\_MSG\_INVALID\_STATE

(32768) The function was called while App Message was not in the appropriate state.

## Typedef Documentation

 typedef void(\* AppMessageInboxReceived)(DictionaryIterator \*iterator, void \*context) 

Called after an incoming message is received.

#### Parameters
 iterator (in)

The dictionary iterator to the received message. Never NULL. Note that the iterator cannot be modified or saved off. The library may need to re-use the buffered space where this message is supplied. Returning from the callback indicates to the library that the received message contents are no longer needed or have already been externalized outside its buffering space and iterator.

 context (in)

Pointer to application data as specified when registering the callback.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

 typedef void(\* AppMessageInboxDropped)(AppMessageResult reason, void \*context) 

Called after an incoming message is dropped.

Note that you can call [app\_message\_outbox\_begin()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_begin) from this handler to prepare a new message. This will invalidate the previous dictionary iterator; do not use it after calling [app\_message\_outbox\_begin()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_begin).

#### Parameters
 result (in)

The reason why the message was dropped. Some possibilities include APP\_MSG\_BUSY and APP\_MSG\_BUFFER\_OVERFLOW.

 context (in)

Pointer to application data as specified when registering the callback.

 typedef void(\* AppMessageInboxDropped)(AppMessageResult reason, void \*context) 

Called after an incoming message is dropped.

Note that you can call [app\_message\_outbox\_begin()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_begin) from this handler to prepare a new message. This will invalidate the previous dictionary iterator; do not use it after calling [app\_message\_outbox\_begin()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_begin).

#### Parameters
 result (in)

The reason why the message was dropped. Some possibilities include APP\_MSG\_BUSY and APP\_MSG\_BUFFER\_OVERFLOW.

 context (in)

Pointer to application data as specified when registering the callback.

 typedef void(\* AppMessageInboxDropped)(AppMessageResult reason, void \*context) 

Called after an incoming message is dropped.

Note that you can call [app\_message\_outbox\_begin()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_begin) from this handler to prepare a new message. This will invalidate the previous dictionary iterator; do not use it after calling [app\_message\_outbox\_begin()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_begin).

#### Parameters
 reason (in)

The reason why the message was dropped. Some possibilities include APP\_MSG\_BUSY and APP\_MSG\_BUFFER\_OVERFLOW.

 context (in)

Pointer to application data as specified when registering the callback.

 typedef void(\* AppMessageOutboxSent)(DictionaryIterator \*iterator, void \*context) 

Called after an outbound message has been sent and the reply has been received.

#### Parameters
 iterator (in)

The dictionary iterator to the sent message. The iterator will be in the final state that was sent. Note that the iterator cannot be modified or saved off as the library will re-open the dictionary with dict\_begin() after this callback returns.

 context (in)

Pointer to application data as specified when registering the callback.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

 typedef void(\* AppMessageOutboxFailed)(DictionaryIterator \*iterator, AppMessageResult reason, void \*context) 

Called after an outbound message has not been sent successfully.

Note that you can call [app\_message\_outbox\_begin()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_begin) from this handler to prepare a new message. This will invalidate the previous dictionary iterator; do not use it after calling [app\_message\_outbox\_begin()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_begin).

#### Parameters
 iterator (in)

The dictionary iterator to the sent message. The iterator will be in the final state that was sent. Note that the iterator cannot be modified or saved off as the library will re-open the dictionary with dict\_begin() after this callback returns.

 result (in)

The result of the operation. Some possibilities for the value include APP\_MSG\_SEND\_TIMEOUT, APP\_MSG\_SEND\_REJECTED, APP\_MSG\_NOT\_CONNECTED, APP\_MSG\_APP\_NOT\_RUNNING, and the combination `(APP_MSG_NOT_CONNECTED | APP_MSG_APP_NOT_RUNNING)`.

 context

Pointer to application data as specified when registering the callback.

 typedef void(\* AppMessageOutboxFailed)(DictionaryIterator \*iterator, AppMessageResult reason, void \*context) 

Called after an outbound message has not been sent successfully.

Note that you can call [app\_message\_outbox\_begin()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_begin) from this handler to prepare a new message. This will invalidate the previous dictionary iterator; do not use it after calling [app\_message\_outbox\_begin()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_begin).

#### Parameters
 iterator (in)

The dictionary iterator to the sent message. The iterator will be in the final state that was sent. Note that the iterator cannot be modified or saved off as the library will re-open the dictionary with dict\_begin() after this callback returns.

 result (in)

The result of the operation. Some possibilities for the value include APP\_MSG\_SEND\_TIMEOUT, APP\_MSG\_SEND\_REJECTED, APP\_MSG\_NOT\_CONNECTED, APP\_MSG\_APP\_NOT\_RUNNING, and the combination `(APP_MSG_NOT_CONNECTED | APP_MSG_APP_NOT_RUNNING)`.

 context

Pointer to application data as specified when registering the callback.

 typedef void(\* AppMessageOutboxFailed)(DictionaryIterator \*iterator, AppMessageResult reason, void \*context) 

Called after an outbound message has not been sent successfully.

Note that you can call [app\_message\_outbox\_begin()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_begin) from this handler to prepare a new message. This will invalidate the previous dictionary iterator; do not use it after calling [app\_message\_outbox\_begin()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_begin).

#### Parameters
 iterator (in)

The dictionary iterator to the sent message. The iterator will be in the final state that was sent. Note that the iterator cannot be modified or saved off as the library will re-open the dictionary with dict\_begin() after this callback returns.

 reason (in)

The result of the operation. Some possibilities for the value include APP\_MSG\_SEND\_TIMEOUT, APP\_MSG\_SEND\_REJECTED, APP\_MSG\_NOT\_CONNECTED, APP\_MSG\_APP\_NOT\_RUNNING, and the combination `(APP_MSG_NOT_CONNECTED | APP_MSG_APP_NOT_RUNNING)`.

 context

Pointer to application data as specified when registering the callback.

## Macro Definition Documentation

#define APP\_MESSAGE\_INBOX\_SIZE\_MINIMUM 124

As long as the firmware maintains its current major version, inboxes of this size or smaller will be allowed.

#### See Also
[app\_message\_inbox\_size\_maximum()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_inbox_size_maximum)  
[APP\_MESSAGE\_OUTBOX\_SIZE\_MINIMUM](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#APP_MESSAGE_OUTBOX_SIZE_MINIMUM)

#define APP\_MESSAGE\_OUTBOX\_SIZE\_MINIMUM 636

As long as the firmware maintains its current major version, outboxes of this size or smaller will be allowed.

#### See Also
[app\_message\_outbox\_size\_maximum()](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#app_message_outbox_size_maximum)  
[APP\_MESSAGE\_INBOX\_SIZE\_MINIMUM](https://developer.repebble.com/docs/c/Foundation/AppMessage.md#APP_MESSAGE_INBOX_SIZE_MINIMUM)


---


---

# Dictionary

Source: https://developer.repebble.com/docs/c/Foundation/Dictionary/

Data serialization utilities

Data residing in different parts of Pebble memory (RAM) may need to be gathered and assembled into a single continuous block for transport over the network via Bluetooth. The process of gathering and assembling this continuous block of data is called serialization.

You use data serialization utilities, like Dictionary, [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) and [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) data structures and accompanying functions, to accomplish this task. No transformations are performed on the actual data, however. These Pebble utilities simply help assemble the data into one continuous buffer according to a specific format.

[AppMessage](https://developer.repebble.com/docs/c/Foundation/AppMessage.md) uses these utilities-in particular, Dictionary-to send information between mobile and Pebble watchapps.

### Writing key/value pairs

To write two key/value pairs, without using Tuplets, you would do this:

```
// Byte array + key:static const uint32\_t SOME\_DATA\_KEY = 0xb00bf00b;static const uint8\_t data[] = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9};// CString + key:static const uint32\_t SOME\_STRING\_KEY = 0xabbababe;static const char \*string = "Hello World";// Calculate the buffer size that is needed for the final Dictionary:const uint8\_t key\_count = 2;const uint32\_t size = dict\_calc\_buffer\_size(key\_count, sizeof(data),strlen(string) + 1);// Stack-allocated buffer in which to create the Dictionary:uint8\_t buffer[size];// Iterator variable, keeps the state of the creation serialization process:DictionaryIterator iter;// Begin:dict\_write\_begin(&iter, buffer, sizeof(buffer));// Write the Data:dict\_write\_data(&iter, SOME\_DATA\_KEY, data, sizeof(data));// Write the CString:dict\_write\_cstring(&iter, SOME\_STRING\_KEY, string);// End:const uint32\_t final\_size = dict\_write\_end(&iter);// buffer now contains the serialized information
```

### Reading key/value pairs

To iterate over the key/value pairs in the dictionary that was created in the previous example code, you would do this:

```
Tuple \*tuple = dict\_read\_begin\_from\_buffer(&iter, buffer, final\_size);while (tuple) {switch (tuple-\>key) {case SOME\_DATA\_KEY:foo(tuple-\>value-\>data, tuple-\>length);break;case SOME\_STRING\_KEY:bar(tuple-\>value-\>cstring);break;}tuple = dict\_read\_next(&iter);}
```

### Tuple and Tuplet data structures

To understand the difference between [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) and [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) data structures: [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) is the header for a serialized key/value pair, while [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) is a helper data structure that references the value you want to serialize. This data structure exists to make the creation of a Dictionary easier to write. Use this mnemonic to remember the difference: TupleT(emplate), the [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) being a template to create a Dictionary with [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) structures.

For example:

```
Tuplet pairs[] = {TupletInteger(WEATHER\_ICON\_KEY, (uint8\_t) 1),TupletCString(WEATHER\_TEMPERATURE\_KEY, "1234 Fahrenheit"),};uint8\_t buffer[256];uint32\_t size = sizeof(buffer);dict\_serialize\_tuplets\_to\_buffer(pairs, ARRAY\_LENGTH(pairs), buffer, &size);// buffer now contains the serialized information
```

## Function Documentation

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) dict\_calc\_buffer\_size(const uint8\_t tuple\_count, ...)

Calculates the number of bytes that a dictionary will occupy, given one or more value lengths that need to be stored in the dictionary.

##### Note

The formula to calculate the size of a Dictionary in bytes is:

```
1 + (n * 7) + D1 + ... + Dn
```
 Where `n` is the number of Tuples in the Dictionary and `Dx` are the sizes of the values in the Tuples. The size of the Dictionary header is 1 byte. The size of the header for each [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) is 7 bytes. 

#### Parameters
 tuple\_count

The total number of key/value pairs in the dictionary.

 ...

The sizes of each of the values that need to be stored in the dictionary.

#### Returns

The total number of bytes of storage needed.

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) dict\_calc\_buffer\_size(const uint8\_t tuple\_count, ...)

Calculates the number of bytes that a dictionary will occupy, given one or more value lengths that need to be stored in the dictionary.

##### Note

The formula to calculate the size of a Dictionary in bytes is:

```
1 + (n * 7) + D1 + ... + Dn
```
 Where `n` is the number of Tuples in the Dictionary and `Dx` are the sizes of the values in the Tuples. The size of the Dictionary header is 1 byte. The size of the header for each [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) is 7 bytes. 

#### Parameters
 tuple\_count

The total number of key/value pairs in the dictionary.

 ...

The sizes of each of the values that need to be stored in the dictionary.

#### Returns

The total number of bytes of storage needed.

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) dict\_calc\_buffer\_size([uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) tuple\_count, ...)

Calculates the number of bytes that a dictionary will occupy, given one or more value lengths that need to be stored in the dictionary.

##### Note

The formula to calculate the size of a Dictionary in bytes is:

```
1 + (n * 7) + D1 + ... + Dn
```
 Where `n` is the number of Tuples in the Dictionary and `Dx` are the sizes of the values in the Tuples. The size of the Dictionary header is 1 byte. The size of the header for each [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) is 7 bytes. 

#### Parameters
 tuple\_count

The total number of key/value pairs in the dictionary.

 ...

The sizes of each of the values that need to be stored in the dictionary, as [size\_t](https://developer.repebble.com/docs/c/Standard_C/Memory.md#size_t) (e.g. sizeof expressions).

#### Returns

The total number of bytes of storage needed.

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) dict\_size([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter)

Calculates the size of data that has been written to the dictionary. AKA, the "dictionary size". Note that this is most likely different than the size of the backing storage/backing buffer.

#### Parameters
 iter

The dictionary iterator

#### Returns

The total number of bytes which have been written to the dictionary.

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_write\_begin([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter, uint8\_t \*const buffer, const [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) size)

Initializes the dictionary iterator with a given buffer and size, resets and empties it, in preparation of writing key/value tuples.

#### Parameters
 iter

The dictionary iterator

 buffer

The storage of the dictionary

 size

The storage size of the dictionary

#### Returns

DICT\_OK, DICT\_NOT\_ENOUGH\_STORAGE or DICT\_INVALID\_ARGS

#### See Also
dict\_calc\_buffer\_size  
[dict\_write\_end](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_write_end)

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_write\_data([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter, const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key, const uint8\_t \*const data, const [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) size)

Adds a key with a byte array value pair to the dictionary.

##### Notes

The data will be copied into the backing storage of the dictionary.

There is _no_ checking for duplicate keys.

#### Parameters
 iter

The dictionary iterator

 key

The key

 data

Pointer to the byte array

 size

Length of the byte array

#### Returns

DICT\_OK, DICT\_NOT\_ENOUGH\_STORAGE or DICT\_INVALID\_ARGS

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_write\_cstring([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter, const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key, const char \*const cstring)

Adds a key with a C string value pair to the dictionary.

##### Notes

The string will be copied into the backing storage of the dictionary.

There is _no_ checking for duplicate keys.

#### Parameters
 iter

The dictionary iterator

 key

The key

 cstring

Pointer to the zero-terminated C string

#### Returns

DICT\_OK, DICT\_NOT\_ENOUGH\_STORAGE or DICT\_INVALID\_ARGS

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_write\_int([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter, const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key, const void \* integer, const uint8\_t width\_bytes, const bool is\_signed)

Adds a key with an integer value pair to the dictionary.

##### Note

There is _no_ checking for duplicate keys. [dict\_write\_int()](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_write_int) is only for serializing a single integer. width\_bytes can only be 1, 2, or 4.

#### Parameters
 iter

The dictionary iterator

 key

The key

 integer

Pointer to the integer value

 width\_bytes

The width of the integer value

 is\_signed

Whether the integer's type is signed or not

#### Returns

DICT\_OK, DICT\_NOT\_ENOUGH\_STORAGE or DICT\_INVALID\_ARGS

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_write\_uint8([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter, const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key, const uint8\_t value)

Adds a key with an unsigned, 8-bit integer value pair to the dictionary.

##### Notes

There is _no_ checking for duplicate keys.

There are counterpart functions for different signedness and widths, `dict_write_uint16()`, `dict_write_uint32()`, `dict_write_int8()`, `dict_write_int16()` and `dict_write_int32()`. The documentation is not repeated for brevity's sake.

#### Parameters
 iter

The dictionary iterator

 key

The key

 value

The unsigned, 8-bit integer value

#### Returns

DICT\_OK, DICT\_NOT\_ENOUGH\_STORAGE or DICT\_INVALID\_ARGS

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_write\_uint16([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter, const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key, const [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) value)

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_write\_uint32([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter, const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key, const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) value)

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_write\_int8([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter, const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key, const int8\_t value)

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_write\_int16([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter, const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key, const int16\_t value)

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_write\_int32([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter, const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key, const int32\_t value)

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) dict\_write\_end([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter)

End a series of writing operations to a dictionary. This must be called before reading back from the dictionary.

#### Parameters
 iter

The dictionary iterator

#### Returns

The size in bytes of the finalized dictionary, or 0 if the parameters were invalid.

[Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) \* dict\_read\_begin\_from\_buffer([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter, const uint8\_t \*const buffer, const [uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) size)

Initializes the dictionary iterator with a given buffer and size, in preparation of reading key/value tuples.

#### Parameters
 iter

The dictionary iterator

 buffer

The storage of the dictionary

 size

The storage size of the dictionary

#### Returns

The first tuple in the dictionary, or NULL in case the dictionary was empty or if there was a parsing error.

[Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) \* dict\_read\_next([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter)

Progresses the iterator to the next key/value pair.

#### Parameters
 iter

The dictionary iterator

#### Returns

The next tuple in the dictionary, or NULL in case the end has been reached or if there was a parsing error.

[Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) \* dict\_read\_first([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter)

Resets the iterator back to the same state as a call to [dict\_read\_begin\_from\_buffer()](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_read_begin_from_buffer) would do.

#### Parameters
 iter

The dictionary iterator

#### Returns

The first tuple in the dictionary, or NULL in case the dictionary was empty or if there was a parsing error.

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_serialize\_tuplets([DictionarySerializeCallback](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionarySerializeCallback) callback, void \* context, const [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) \*const tuplets, const uint8\_t tuplets\_count)

Utility function that takes a list of Tuplets from which a dictionary will be serialized, ready to transmit or store.

##### Note

The callback will be called before the function returns, so the data that that `context` points to, can be stack allocated.

#### Parameters
 callback

The callback that will be called with the serialized data of the generated dictionary.

 context

Pointer to any application specific data that gets passed into the callback.

 tuplets

An array of Tuplets that need to be serialized into the dictionary.

 tuplets\_count

The number of tuplets that follow.

#### Returns

DICT\_OK, DICT\_NOT\_ENOUGH\_STORAGE or DICT\_INVALID\_ARGS

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_serialize\_tuplets\_to\_buffer(const [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) \*const tuplets, const uint8\_t tuplets\_count, uint8\_t \* buffer, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) \* size\_in\_out)

Utility function that takes an array of Tuplets and serializes them into a dictionary with a given buffer and size.

#### Parameters
 tuplets

The array of tuplets

 tuplets\_count

The number of tuplets in the array

 buffer

The buffer in which to write the serialized dictionary

 size\_in\_out (in)

The available buffer size in bytes

 size\_in\_out (out)

The number of bytes written

#### Returns

DICT\_OK, DICT\_NOT\_ENOUGH\_STORAGE or DICT\_INVALID\_ARGS

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_serialize\_tuplets\_to\_buffer(const [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) \*const tuplets, const uint8\_t tuplets\_count, uint8\_t \* buffer, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) \* size\_in\_out)

Utility function that takes an array of Tuplets and serializes them into a dictionary with a given buffer and size.

#### Parameters
 tuplets

The array of tuplets

 tuplets\_count

The number of tuplets in the array

 buffer

The buffer in which to write the serialized dictionary

 size\_in\_out (in)

The available buffer size in bytes

 size\_in\_out (out)

The number of bytes written

#### Returns

DICT\_OK, DICT\_NOT\_ENOUGH\_STORAGE or DICT\_INVALID\_ARGS

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_serialize\_tuplets\_to\_buffer(const [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) \*const tuplets, const uint8\_t tuplets\_count, uint8\_t \* buffer, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) \* size\_in\_out)

Utility function that takes an array of Tuplets and serializes them into a dictionary with a given buffer and size.

#### Parameters
 tuplets

The array of tuplets

 tuplets\_count

The number of tuplets in the array

 buffer

The buffer in which to write the serialized dictionary

 size\_in\_out (inout)

In: the available buffer size in bytes. Out: the number of bytes written.

#### Returns

DICT\_OK, DICT\_NOT\_ENOUGH\_STORAGE or DICT\_INVALID\_ARGS

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_serialize\_tuplets\_to\_buffer\_with\_iter([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter, const [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) \*const tuplets, const uint8\_t tuplets\_count, uint8\_t \* buffer, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) \* size\_in\_out)

Serializes an array of Tuplets into a dictionary with a given buffer and size.

#### Parameters
 iter

The dictionary iterator

 tuplets

The array of tuplets

 tuplets\_count

The number of tuplets in the array

 buffer

The buffer in which to write the serialized dictionary

 size\_in\_out (in)

The available buffer size in bytes

 size\_in\_out (out)

The number of bytes written

#### Returns

DICT\_OK, DICT\_NOT\_ENOUGH\_STORAGE or DICT\_INVALID\_ARGS

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_serialize\_tuplets\_to\_buffer\_with\_iter([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter, const [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) \*const tuplets, const uint8\_t tuplets\_count, uint8\_t \* buffer, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) \* size\_in\_out)

Serializes an array of Tuplets into a dictionary with a given buffer and size.

#### Parameters
 iter

The dictionary iterator

 tuplets

The array of tuplets

 tuplets\_count

The number of tuplets in the array

 buffer

The buffer in which to write the serialized dictionary

 size\_in\_out (in)

The available buffer size in bytes

 size\_in\_out (out)

The number of bytes written

#### Returns

DICT\_OK, DICT\_NOT\_ENOUGH\_STORAGE or DICT\_INVALID\_ARGS

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_serialize\_tuplets\_to\_buffer\_with\_iter([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter, const [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) \*const tuplets, const uint8\_t tuplets\_count, uint8\_t \* buffer, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) \* size\_in\_out)

Serializes an array of Tuplets into a dictionary with a given buffer and size.

#### Parameters
 iter

The dictionary iterator

 tuplets

The array of tuplets

 tuplets\_count

The number of tuplets in the array

 buffer

The buffer in which to write the serialized dictionary

 size\_in\_out (inout)

In: the available buffer size in bytes. Out: the number of bytes written.

#### Returns

DICT\_OK, DICT\_NOT\_ENOUGH\_STORAGE or DICT\_INVALID\_ARGS

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_write\_tuplet([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter, const [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) \*const tuplet)

Serializes a [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) and writes the resulting [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) into a dictionary.

#### Parameters
 iter

The dictionary iterator

 tuplet

The [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) describing the key/value pair to write

#### Returns

DICT\_OK, DICT\_NOT\_ENOUGH\_STORAGE or DICT\_INVALID\_ARGS

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) dict\_calc\_buffer\_size\_from\_tuplets(const [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) \*const tuplets, const uint8\_t tuplets\_count)

Calculates the number of bytes that a dictionary will occupy, given one or more Tuplets that need to be stored in the dictionary.

##### Note

See dict\_calc\_buffer\_size() for the formula for the calculation.

#### Parameters
 tuplets

An array of Tuplets that need to be stored in the dictionary.

 tuplets\_count

The total number of Tuplets that follow.

#### Returns

The total number of bytes of storage needed.

#### See Also
[Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_merge([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* dest, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) \* dest\_max\_size\_in\_out, [DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* source, const bool update\_existing\_keys\_only, const [DictionaryKeyUpdatedCallback](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryKeyUpdatedCallback) key\_callback, void \* context)

Merges entries from another "source" dictionary into a "destination" dictionary. All Tuples from the source are written into the destination dictionary, while updating the exsting Tuples with matching keys.

#### Parameters
 dest

The destination dictionary to update

 dest\_max\_size\_in\_out (inout)

In: the maximum size of buffer backing `dest`. Out: the final size of the updated dictionary.

 source

The source dictionary of which its Tuples will be used to update dest.

 update\_existing\_keys\_only

Specify True if only the existing keys in `dest` should be updated.

 key\_callback

The callback that will be called for each [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) in the merged destination dictionary.

 context

Pointer to app specific data that will get passed in when `update_key_callback` is called.

#### Returns

DICT\_OK, DICT\_INVALID\_ARGS, DICT\_NOT\_ENOUGH\_STORAGE

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_merge([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* dest, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) \* dest\_max\_size\_in\_out, [DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* source, const bool update\_existing\_keys\_only, const [DictionaryKeyUpdatedCallback](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryKeyUpdatedCallback) key\_callback, void \* context)

Merges entries from another "source" dictionary into a "destination" dictionary. All Tuples from the source are written into the destination dictionary, while updating the exsting Tuples with matching keys.

#### Parameters
 dest

The destination dictionary to update

 dest\_max\_size\_in\_out (inout)

In: the maximum size of buffer backing `dest`. Out: the final size of the updated dictionary.

 source

The source dictionary of which its Tuples will be used to update dest.

 update\_existing\_keys\_only

Specify True if only the existing keys in `dest` should be updated.

 key\_callback

The callback that will be called for each [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) in the merged destination dictionary.

 context

Pointer to app specific data that will get passed in when `update_key_callback` is called.

#### Returns

DICT\_OK, DICT\_INVALID\_ARGS, DICT\_NOT\_ENOUGH\_STORAGE

[DictionaryResult](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryResult) dict\_merge([DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* dest, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) \* dest\_max\_size\_in\_out, [DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* source, const bool update\_existing\_keys\_only, const [DictionaryKeyUpdatedCallback](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryKeyUpdatedCallback) key\_callback, void \* context)

Merges entries from another "source" dictionary into a "destination" dictionary. All Tuples from the source are written into the destination dictionary, while updating the existing Tuples with matching keys.

#### Parameters
 dest

The destination dictionary to update

 dest\_max\_size\_in\_out (inout)

In: the maximum size of buffer backing `dest`. Out: the final size of the updated dictionary.

 source

The source dictionary of which its Tuples will be used to update dest.

 update\_existing\_keys\_only

Specify True if only the existing keys in `dest` should be updated.

 key\_callback

The callback that will be called for each [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) in the merged destination dictionary.

 context

Pointer to app specific data that will get passed in when `update_key_callback` is called.

#### Returns

DICT\_OK, DICT\_INVALID\_ARGS, DICT\_NOT\_ENOUGH\_STORAGE

[Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) \* dict\_find(const [DictionaryIterator](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#DictionaryIterator) \* iter, const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key)

Tries to find a [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) with specified key in a dictionary.

#### Parameters
 iter

Iterator to the dictionary to search in.

 key

The key for which to find a [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple)

#### Returns

Pointer to a found [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple), or NULL if there was no [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) with the specified key.

## Data Structure Documentation

struct DictionaryIterator

An iterator can be used to iterate over the key/value tuples in an existing dictionary, using [dict\_read\_begin\_from\_buffer()](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_read_begin_from_buffer), [dict\_read\_first()](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_read_first) and [dict\_read\_next()](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_read_next). An iterator can also be used to append key/value tuples to a dictionary, for example using [dict\_write\_data()](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_write_data) or [dict\_write\_cstring()](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_write_cstring).

#### Data Fields
Dictionary \* dictionary

The dictionary being iterated.

const void \* end

Points to the first memory address after the last byte of the dictionary Points to the next [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) in the dictionary. Given the end of the Dictionary has not yet been reached: when writing, the next key/value pair will be written at the cursor. When reading, the next call to [dict\_read\_next()](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_read_next) will return the cursor.

[Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) \* cursor

struct Tuple

Data structure for one serialized key/value tuple.

##### Note

The structure is variable length! The length depends on the value data that the tuple contains.

#### Data Fields
[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key

The key.

[TupleType](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#TupleType) type

The type of data that the `.value` fields contains.

[uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) length

The length of `.value` in bytes.

union [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) value

The value itself.

The different union fields are provided for convenience, avoiding the need for manual casts.

##### Notes

The array length is of incomplete length on purpose, to facilitate variable length data and because a data length of zero is valid.

**Important: The integers are little endian!**

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

struct Tuplet

Non-serialized, template data structure for a key/value pair. For strings and byte arrays, it only has a pointer to the actual data. For integers, it provides storage for integers up to 32-bits wide. The [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) data structure is useful when creating dictionaries from values that are already stored in arbitrary buffers. See also [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple), with is the header of a serialized key/value pair.

#### Data Fields
[TupleType](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#TupleType) type

The type of the [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet). This determines which of the struct fields in the anonymomous union are valid.

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key

The key.

union [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) 

Anonymous union containing the reference to the [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet)'s value, being either a byte array, c-string or integer. See documentation of `.bytes`, `.cstring` and `.integer` fields.

See documentation of `.bytes`, `.cstring` and `.integer` fields.

struct Tuplet

Non-serialized, template data structure for a key/value pair. For strings and byte arrays, it only has a pointer to the actual data. For integers, it provides storage for integers up to 32-bits wide. The [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) data structure is useful when creating dictionaries from values that are already stored in arbitrary buffers. See also [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple), with is the header of a serialized key/value pair.

#### Data Fields
[TupleType](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#TupleType) type

The type of the [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet). This determines which of the struct fields in the anonymomous union are valid.

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key

The key.

union [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) 

Anonymous union containing the reference to the [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet)'s value, being either a byte array, c-string or integer. See documentation of `.bytes`, `.cstring` and `.integer` fields.

See documentation of `.bytes`, `.cstring` and `.integer` fields.

struct Tuplet

Non-serialized, template data structure for a key/value pair. For strings and byte arrays, it only has a pointer to the actual data. For integers, it provides storage for integers up to 32-bits wide. The [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) data structure is useful when creating dictionaries from values that are already stored in arbitrary buffers. See also [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple), with is the header of a serialized key/value pair.

#### Data Fields
[TupleType](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#TupleType) type

The type of the [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet). This determines which of the struct fields in the anonymous union are valid.

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key

The key.

union [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) 

Anonymous union containing the reference to the [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet)'s value, being either a byte array, c-string or integer. See documentation of `.bytes`, `.cstring` and `.integer` fields.

See documentation of `.bytes`, `.cstring` and `.integer` fields.

## Enum Documentation

enum DictionaryResult

Return values for dictionary write/conversion functions.

#### Enumerators
DICT\_OK

The operation returned successfully.

DICT\_NOT\_ENOUGH\_STORAGE

There was not enough backing storage to complete the operation.

DICT\_INVALID\_ARGS

One or more arguments were invalid or uninitialized.

DICT\_INTERNAL\_INCONSISTENCY

The lengths and/or count of the dictionary its tuples are inconsistent.

DICT\_MALLOC\_FAILED

A requested operation required additional memory to be allocated, but the allocation failed, likely due to insufficient remaining heap memory.

enum TupleType

Values representing the type of data that the `value` field of a [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) contains.

#### Enumerators
TUPLE\_BYTE\_ARRAY

The value is an array of bytes.

TUPLE\_CSTRING

The value is a zero-terminated, UTF-8 C-string.

TUPLE\_UINT

The value is an unsigned integer. The tuple's `.length` field is used to determine the size of the integer (1, 2, or 4 bytes).

TUPLE\_INT

The value is a signed integer. The tuple's `.length` field is used to determine the size of the integer (1, 2, or 4 bytes).

## Typedef Documentation

 typedef struct Dictionary Dictionary

 typedef void(\* DictionarySerializeCallback)(const uint8\_t \*const data, const uint16\_t size, void \*context) 

Callback for [dict\_serialize\_tuplets()](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_serialize_tuplets) utility.

#### Parameters
 data

The data of the serialized dictionary

 size

The size of data

 context

The context pointer as passed in to [dict\_serialize\_tuplets()](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_serialize_tuplets)

#### See Also
[dict\_serialize\_tuplets](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_serialize_tuplets)

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

 typedef void(\* DictionaryKeyUpdatedCallback)(const uint32\_t key, const Tuple \*new\_tuple, const Tuple \*old\_tuple, void \*context) 

Type of the callback used in [dict\_merge()](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_merge)

#### Parameters
 key

The key that is being updated.

 new\_tuple

The new tuple. The tuple points to the actual, updated destination dictionary or NULL\_TUPLE in case there was an error (e.g. backing buffer was too small). Therefore the [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) can be used after the callback returns, until the destination dictionary storage is free'd (by the application itself).

 old\_tuple

The values that will be replaced with `new_tuple`. The key, value and type will be equal to the previous tuple in the old destination dictionary, however the `old_tuple points to a stack-allocated copy of the old data. @param context Pointer to application specific data The storage backing `old\_tuple` can only be used during the callback and will no longer be valid after the callback returns.

#### See Also
[dict\_merge](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_merge)

 typedef void(\* DictionaryKeyUpdatedCallback)(const uint32\_t key, const Tuple \*new\_tuple, const Tuple \*old\_tuple, void \*context) 

Type of the callback used in [dict\_merge()](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_merge)

#### Parameters
 key

The key that is being updated.

 new\_tuple

The new tuple. The tuple points to the actual, updated destination dictionary or NULL\_TUPLE in case there was an error (e.g. backing buffer was too small). Therefore the [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) can be used after the callback returns, until the destination dictionary storage is free'd (by the application itself).

 old\_tuple

The values that will be replaced with `new_tuple`. The key, value and type will be equal to the previous tuple in the old destination dictionary, however the `old_tuple points to a stack-allocated copy of the old data. @param context Pointer to application specific data The storage backing `old\_tuple` can only be used during the callback and will no longer be valid after the callback returns.

#### See Also
[dict\_merge](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_merge)

 typedef void(\* DictionaryKeyUpdatedCallback)(const uint32\_t key, const Tuple \*new\_tuple, const Tuple \*old\_tuple, void \*context) 

Type of the callback used in [dict\_merge()](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_merge)

#### Parameters
 key

The key that is being updated.

 new\_tuple

The new tuple. The tuple points to the actual, updated destination dictionary or NULL\_TUPLE in case there was an error (e.g. backing buffer was too small). Therefore the [Tuple](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuple) can be used after the callback returns, until the destination dictionary storage is free'd (by the application itself).

 old\_tuple

The values that will be replaced with `new_tuple`. The key, value and type will be equal to the previous tuple in the old destination dictionary, however the `old_tuple` points to a stack-allocated copy of the old data.

 context

Pointer to application specific data The storage backing `old_tuple` can only be used during the callback and will no longer be valid after the callback returns.

#### See Also
[dict\_merge](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#dict_merge)

## Macro Definition Documentation

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define TupletBytes ( \_key, \_data, \_length)

Macro to create a [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) with a byte array value.

#### Parameters
 \_key

The key

 \_data

Pointer to the bytes

 \_length

Length of the buffer

#define TupletBytes ( \_key, \_data, \_length)

Macro to create a [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) with a byte array value.

#### Parameters
 \_key

The key

 \_data

Pointer to the bytes

 \_length

Length of the buffer

#define TupletBytes ( \_key, \_data, \_length)

Macro to create a [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) with a byte array value.

#### Parameters
 \_key

The key

 \_data

Pointer to the bytes

 \_length

Length of the buffer

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define TupletCString ( \_key, \_cstring)

Macro to create a [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) with a c-string value.

#### Parameters
 \_key

The key

 \_cstring

The c-string value

#define TupletCString ( \_key, \_cstring)

Macro to create a [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) with a c-string value.

#### Parameters
 \_key

The key

 \_cstring

The c-string value

#define TupletCString ( \_key, \_cstring)

Macro to create a [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) with a c-string value.

#### Parameters
 \_key

The key

 \_cstring

The c-string value

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define TupletInteger ( \_key, \_integer)

Macro to create a [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) with an integer value.

#### Parameters
 \_key

The key

 \_integer

The integer value

#define TupletInteger ( \_key, \_integer)

Macro to create a [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) with an integer value.

#### Parameters
 \_key

The key

 \_integer

The integer value

#define TupletInteger ( \_key, \_integer)

Macro to create a [Tuplet](https://developer.repebble.com/docs/c/Foundation/Dictionary.md#Tuplet) with an integer value.

#### Parameters
 \_key

The key

 \_integer

The integer value


---


---

# Launch Reason

Source: https://developer.repebble.com/docs/c/Foundation/Launch_Reason/

API for checking what caused the application to launch.

This includes the system, launch by user interaction (User selects the application from the launcher menu), launch by the mobile or a mobile companion application, or launch by a scheduled wakeup event for the specified application.

## Function Documentation

[AppLaunchReason](https://developer.repebble.com/docs/c/Foundation/Launch_Reason.md#AppLaunchReason) launch\_reason(void)

Provides the method used to launch the current application.

#### Returns

The method or reason the current application was launched

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) launch\_get\_args(void)

Get the argument passed to the app when it was launched.

##### Note

Currently the only way to pass arguments to apps is by using an openWatchApp action on a pin.

#### Returns

The argument passed to the app, or 0 if the app wasn't launched from a Launch App action

[ButtonId](https://developer.repebble.com/docs/c/User_Interface/Clicks.md#ButtonId) launch\_button(void)

Get the button id used to launch the app. Only valid if the launch reason is APP\_LAUNCH\_USER or APP\_LAUNCH\_QUICK\_LAUNCH.

[AppQuickLaunchAction](https://developer.repebble.com/docs/c/Foundation/Launch_Reason.md#AppQuickLaunchAction) launch\_get\_quick\_launch\_action(void)

Get the action that was used to quick launch the app.

#### Returns

The [AppQuickLaunchAction](https://developer.repebble.com/docs/c/Foundation/Launch_Reason.md#AppQuickLaunchAction) used to launch the app, or APP\_QUICK\_LAUNCH\_ACTION\_NONE if the app was not launched via Quick Launch.

## Enum Documentation

enum AppLaunchReason

[AppLaunchReason](https://developer.repebble.com/docs/c/Foundation/Launch_Reason.md#AppLaunchReason) is used to inform the application about how it was launched.

New launch reasons may be added in the future. As a best practice, it is recommended to only handle the cases that the app needs to know about, rather than trying to handle all possible launch reasons.

#### Enumerators
APP\_LAUNCH\_SYSTEM

App launched by the system.

APP\_LAUNCH\_USER

App launched by user selection in launcher menu.

APP\_LAUNCH\_PHONE

App launched by mobile or companion app.

APP\_LAUNCH\_WAKEUP

App launched by wakeup event.

APP\_LAUNCH\_WORKER

App launched by worker calling [worker\_launch\_app()](https://developer.repebble.com/docs/c/Worker.md#worker_launch_app)

APP\_LAUNCH\_QUICK\_LAUNCH

App launched by user using quick launch.

APP\_LAUNCH\_TIMELINE\_ACTION

App launched by user opening it from a pin.

APP\_LAUNCH\_SMARTSTRAP

App launched by a smartstrap.

enum AppQuickLaunchAction

Details about how an app was quick launched. Returned by app\_launch\_get\_quick\_launch\_action.

#### Enumerators
APP\_QUICK\_LAUNCH\_ACTION\_NONE

App was not launched via Quick Launch.

APP\_QUICK\_LAUNCH\_ACTION\_HOLD

User held a single button.

APP\_QUICK\_LAUNCH\_ACTION\_TAP

User tapped a button (single click)

APP\_QUICK\_LAUNCH\_ACTION\_COMBO

User held a button combination.


---


---

# Storage

Source: https://developer.repebble.com/docs/c/Foundation/Storage/

A mechanism to store persistent application data and state

The Persistent Storage API provides you with a mechanism for performing a variety of tasks, like saving user settings, caching data from the phone app, or counting high scores for Pebble watchapp games.

In Pebble OS, storage is defined by a collection of fields that you can create, modify or delete. In the API, a field is specified as a key with a corresponding value.

Using the Storage API, every app is able to get its own persistent storage space. Each value in that space is associated with a [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key.

Storage supports saving integers, strings and byte arrays. The maximum size of byte arrays and strings is defined by PERSIST\_DATA\_MAX\_LENGTH (currently set to 256 bytes). You call the function persist\_exists(key), which returns a boolean indicating if the key exists or not. The Storage API enables your app to save its state, and when compared to using [AppMessage](https://developer.repebble.com/docs/c/Foundation/AppMessage.md) to retrieve values from the phone, it provides you with a much faster way to restore state. In addition, it draws less power from the battery.

The total size of an app's persisted values is capped; call [persist\_get\_max\_size](https://developer.repebble.com/docs/c/Foundation/Storage.md#persist_get_max_size) to query the limit at runtime.

## Function Documentation

bool persist\_exists(const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key)

Checks whether a value has been set for a given key in persistent storage.

#### Parameters
 key

The key of the field to check.

#### Returns

true if a value exists, otherwise false.

int persist\_get\_size(const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key)

Gets the size of a value for a given key in persistent storage.

#### Parameters
 key

The key of the field to lookup the data size.

#### Returns

The size of the value in bytes or E\_DOES\_NOT\_EXIST if there is no field matching the given key.

bool persist\_read\_bool(const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key)

Reads a bool value for a given key from persistent storage. If the value has not yet been set, this will return false.

#### Parameters
 key

The key of the field to read from.

#### Returns

The bool value of the key to read from.

int32\_t persist\_read\_int(const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key)

Reads an int value for a given key from persistent storage.

##### Note

The int is a signed 32-bit integer. If the value has not yet been set, this will return 0.

#### Parameters
 key

The key of the field to read from.

#### Returns

The int value of the key to read from.

int persist\_read\_data(const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key, void \* buffer, const [size\_t](https://developer.repebble.com/docs/c/Standard_C/Memory.md#size_t) buffer\_size)

Reads a blob of data for a given key from persistent storage into a given buffer. If the value has not yet been set, the given buffer is left unchanged.

#### Parameters
 key

The key of the field to read from.

 buffer

The pointer to a buffer to be written to.

 buffer\_size

The maximum size of the given buffer.

#### Returns

The number of bytes written into the buffer or E\_DOES\_NOT\_EXIST if there is no field matching the given key.

int persist\_read\_string(const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key, char \* buffer, const [size\_t](https://developer.repebble.com/docs/c/Standard_C/Memory.md#size_t) buffer\_size)

Reads a string for a given key from persistent storage into a given buffer. The string will be null terminated. If the value has not yet been set, the given buffer is left unchanged.

#### Parameters
 key

The key of the field to read from.

 buffer

The pointer to a buffer to be written to.

 buffer\_size

The maximum size of the given buffer. This includes the null character.

#### Returns

The number of bytes written into the buffer or E\_DOES\_NOT\_EXIST if there is no field matching the given key.

[status\_t](https://developer.repebble.com/docs/c/Foundation/Storage.md#status_t) persist\_write\_bool(const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key, const bool value)

Writes a bool value flag for a given key into persistent storage.

#### Parameters
 key

The key of the field to write to.

 value

The boolean value to write.

#### Returns

The number of bytes written if successful, a value from [StatusCode](https://developer.repebble.com/docs/c/Foundation/Storage.md#StatusCode) otherwise.

[status\_t](https://developer.repebble.com/docs/c/Foundation/Storage.md#status_t) persist\_write\_int(const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key, const int32\_t value)

Writes an int value for a given key into persistent storage.

##### Note

The int is a signed 32-bit integer.

#### Parameters
 key

The key of the field to write to.

 value

The int value to write.

#### Returns

The number of bytes written if successful, a value from [StatusCode](https://developer.repebble.com/docs/c/Foundation/Storage.md#StatusCode) otherwise.

int persist\_write\_data(const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key, const void \* data, const [size\_t](https://developer.repebble.com/docs/c/Standard_C/Memory.md#size_t) size)

Writes a blob of data of a specified size in bytes for a given key into persistent storage. The maximum size is [PERSIST\_DATA\_MAX\_LENGTH](https://developer.repebble.com/docs/c/Foundation/Storage.md#PERSIST_DATA_MAX_LENGTH).

#### Parameters
 key

The key of the field to write to.

 data

The pointer to the blob of data.

 size

The size in bytes.

#### Returns

The number of bytes written if successful, a value from [StatusCode](https://developer.repebble.com/docs/c/Foundation/Storage.md#StatusCode) otherwise.

int persist\_write\_string(const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key, const char \* cstring)

Writes a string a given key into persistent storage. The maximum size is [PERSIST\_STRING\_MAX\_LENGTH](https://developer.repebble.com/docs/c/Foundation/Storage.md#PERSIST_STRING_MAX_LENGTH) including the null terminator.

#### Parameters
 key

The key of the field to write to.

 cstring

The pointer to null terminated string.

#### Returns

The number of bytes written if successful, a value from [StatusCode](https://developer.repebble.com/docs/c/Foundation/Storage.md#StatusCode) otherwise.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

[status\_t](https://developer.repebble.com/docs/c/Foundation/Storage.md#status_t) persist\_delete(const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key)

Deletes the value of a key from persistent storage.

#### Parameters
 key

The key of the field to delete from.

[status\_t](https://developer.repebble.com/docs/c/Foundation/Storage.md#status_t) persist\_delete(const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key)

Deletes the value of a key from persistent storage.

#### Parameters
 key

The key of the field to delete from.

[status\_t](https://developer.repebble.com/docs/c/Foundation/Storage.md#status_t) persist\_delete(const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) key)

Deletes the value of a key from persistent storage.

#### Parameters
 key

The key of the field to delete from.

#### Returns

S\_TRUE if successful, E\_DOES\_NOT\_EXIST if a value was not set, or another error value from [StatusCode](https://developer.repebble.com/docs/c/Foundation/Storage.md#StatusCode).

[size\_t](https://developer.repebble.com/docs/c/Standard_C/Memory.md#size_t) persist\_get\_max\_size(void)

Gets the maximum total size in bytes of all persisted values for the current app on this firmware. Apps targeting older SDKs that don't have this function should assume a 4 KB limit.

#### Returns

The per-app persistent storage capacity in bytes.

## Enum Documentation

enum StatusCode

Status codes. See [status\_t](https://developer.repebble.com/docs/c/Foundation/Storage.md#status_t).

#### Enumerators
S\_SUCCESS

Operation completed successfully.

E\_ERROR

An error occurred (no description).

E\_UNKNOWN

No idea what went wrong.

E\_INTERNAL

There was a generic internal logic error.

E\_INVALID\_ARGUMENT

The function was not called correctly.

E\_OUT\_OF\_MEMORY

Insufficient allocatable memory available.

E\_OUT\_OF\_STORAGE

Insufficient long-term storage available.

E\_OUT\_OF\_RESOURCES

Insufficient resources available.

E\_RANGE

Argument out of range (may be dynamic).

E\_DOES\_NOT\_EXIST

Target of operation does not exist.

E\_INVALID\_OPERATION

Operation not allowed (may depend on state).

E\_BUSY

Another operation prevented this one.

E\_AGAIN

Operation not completed; try again.

S\_TRUE

Equivalent of boolean true.

S\_FALSE

Equivalent of boolean false.

S\_NO\_MORE\_ITEMS

For list-style requests. At end of list.

S\_NO\_ACTION\_REQUIRED

No action was taken as none was required.

## Typedef Documentation

 typedef int32\_t status\_t

Return value for system operations. See [StatusCode](https://developer.repebble.com/docs/c/Foundation/Storage.md#StatusCode) for possible values.

## Macro Definition Documentation

#define PERSIST\_DATA\_MAX\_LENGTH 256

The maximum size of a persist value in bytes.

#define PERSIST\_STRING\_MAX\_LENGTH [PERSIST\_DATA\_MAX\_LENGTH](https://developer.repebble.com/docs/c/Foundation/Storage.md#PERSIST_DATA_MAX_LENGTH)

The maximum size of a persist string in bytes including the NULL terminator.


---


---

# TickTimerService

Source: https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService/

Handling time components

The TickTimerService allows your app to be called every time one Time component has changed. This is extremely important for watchfaces. Your app can choose on which time component change a tick should occur. Time components are defined by a [TimeUnits](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md#TimeUnits) enum bitmask.

## Function Documentation

void tick\_timer\_service\_subscribe([TimeUnits](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md#TimeUnits) tick\_units, [TickHandler](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md#TickHandler) handler)

Subscribe to the tick timer event service. Once subscribed, the handler gets called on every requested unit change. Calling this function multiple times will override the units and handler (i.e., only&nbsp; the&nbsp;last&nbsp;tick\_units and&nbsp;handler passed&nbsp;will&nbsp;be&nbsp;used).

#### Parameters
 handler

The callback to be executed on tick events

 tick\_units

a bitmask of all the units that have changed

void tick\_timer\_service\_unsubscribe(void)

Unsubscribe from the tick timer event service. Once unsubscribed, the previously registered handler will no longer be called.

## Enum Documentation

enum TimeUnits

Time unit flags that can be used to create a bitmask for use in [tick\_timer\_service\_subscribe()](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md#tick_timer_service_subscribe). This will also be passed to [TickHandler](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md#TickHandler).

#### Enumerators
SECOND\_UNIT

Flag to represent the "seconds" time unit.

MINUTE\_UNIT

Flag to represent the "minutes" time unit.

HOUR\_UNIT

Flag to represent the "hours" time unit.

DAY\_UNIT

Flag to represent the "days" time unit.

MONTH\_UNIT

Flag to represent the "months" time unit.

YEAR\_UNIT

Flag to represent the "years" time unit.

## Typedef Documentation

 typedef void(\* TickHandler)(struct tm \*tick\_time, TimeUnits units\_changed) 

Callback type for tick timer events.

#### Parameters
 tick\_time

the time at which the tick event was triggered

 units\_changed

which unit change triggered this tick event


---


---

# Timer

Source: https://developer.repebble.com/docs/c/Foundation/Timer/

Can be used to execute some code at some point in the future.

## Function Documentation

void psleep(int millis)

Waits for a certain amount of milliseconds.

#### Parameters
 millis

The number of milliseconds to wait for

AppTimer \* app\_timer\_register([uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) timeout\_ms, [AppTimerCallback](https://developer.repebble.com/docs/c/Foundation/Timer.md#AppTimerCallback) callback, void \* callback\_data)

Registers a timer that ends up in callback being called some specified time in the future.

#### Parameters
 timeout\_ms

The expiry time in milliseconds from the current time

 callback

The callback that gets called at expiry time

 callback\_data

The data that will be passed to callback

#### Returns

A pointer to an `AppTimer` that can be used to later reschedule or cancel this timer

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

bool app\_timer\_reschedule(AppTimer \* timer\_handle, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) new\_timeout\_ms)

Reschedules an already running timer for some point in the future.

#### Parameters
 timer\_handle

The timer to reschedule

 new\_timeout\_ms

The new expiry time in milliseconds from the current time

#### Returns

true if the timer was rescheduled, false if the timer has already elapsed

bool app\_timer\_reschedule(AppTimer \* timer\_handle, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) new\_timeout\_ms)

Reschedules an already running timer for some point in the future.

#### Parameters
 timer\_handle

The timer to reschedule

 new\_timeout\_ms

The new expiry time in milliseconds from the current time

#### Returns

true if the timer was rescheduled, false if the timer has already elapsed

bool app\_timer\_reschedule(AppTimer \* timer\_handle, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) new\_timeout\_ms)

Reschedules an already running timer for some point in the future. Elapsed timers cannot be rescheduled.

#### Parameters
 timer\_handle

The timer to reschedule

 new\_timeout\_ms

The new expiry time in milliseconds from the current time

#### Returns

true if the timer was rescheduled, false if the timer has already elapsed

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

void app\_timer\_cancel(AppTimer \* timer\_handle)

Cancels an already registered timer. Once cancelled the handle may no longer be used for any purpose.

void app\_timer\_cancel(AppTimer \* timer\_handle)

Cancels an already registered timer. Once cancelled the handle may no longer be used for any purpose.

void app\_timer\_cancel(AppTimer \* timer\_handle)

Cancels an already registered timer. Once cancelled the handle may no longer be used for any purpose. Elapsed timers do not need to be cancelled.

## Typedef Documentation

 typedef struct AppTimer AppTimer

 typedef void(\* AppTimerCallback)(void \*data) 

The type of function which can be called when a timer fires. The argument will be the `callback_data` passed to [app\_timer\_register()](https://developer.repebble.com/docs/c/Foundation/Timer.md#app_timer_register).


---


---

# Wakeup

Source: https://developer.repebble.com/docs/c/Foundation/Wakeup/

Allows applications to schedule to be launched even if they are not running.

## Function Documentation

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

void wakeup\_service\_subscribe([WakeupHandler](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#WakeupHandler) handler)

Registers a [WakeupHandler](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#WakeupHandler) to be called when wakeup events occur.

#### Parameters
 handler

The callback that gets called when the wakeup event occurs

void wakeup\_service\_subscribe([WakeupHandler](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#WakeupHandler) handler)

Registers a [WakeupHandler](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#WakeupHandler) to be called when wakeup events occur.

#### Parameters
 handler

The callback that gets called when the wakeup event occurs

void wakeup\_service\_subscribe([WakeupHandler](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#WakeupHandler) handler)

Registers a [WakeupHandler](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#WakeupHandler) to be called when wakeup events occur.

##### Note

The handler is only called for wakeup events which occur while the app is already running; use `launch_reason()` === APP\_LAUNCH\_WAKEUP to detect when the app was launched by a wakeup event.

#### Parameters
 handler

The callback that gets called when the wakeup event occurs

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

[WakeupId](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#WakeupId) wakeup\_schedule([time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) timestamp, int32\_t cookie, bool notify\_if\_missed)

Registers a wakeup event that triggers a callback at the specified time. Applications may only schedule up to 8 wakeup events. Wakeup events are given a 1 minute duration window, in that no application may schedule a wakeup event with 1 minute of a currently scheduled wakeup event.

#### Parameters
 timestamp

The requested time (UTC) for the wakeup event to occur

 cookie

The application specific reason for the wakeup event

 notify\_if\_missed

On powering on Pebble, will alert user when notifications were missed due to Pebble being off.

#### Returns

negative values indicate errors ([StatusCode](https://developer.repebble.com/docs/c/Foundation/Storage.md#StatusCode)) E\_RANGE if the event cannot be scheduled due to another event in that period. E\_INVALID\_ARGUMENT if the time requested is in the past. E\_OUT\_OF\_RESOURCES if the application has already scheduled all 8 wakeup events. E\_INTERNAL if a system error occurred during scheduling.

[WakeupId](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#WakeupId) wakeup\_schedule([time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) timestamp, int32\_t cookie, bool notify\_if\_missed)

Registers a wakeup event that triggers a callback at the specified time. Applications may only schedule up to 8 wakeup events. Wakeup events are given a 1 minute duration window, in that no application may schedule a wakeup event with 1 minute of a currently scheduled wakeup event.

#### Parameters
 timestamp

The requested time (UTC) for the wakeup event to occur

 cookie

The application specific reason for the wakeup event

 notify\_if\_missed

On powering on Pebble, will alert user when notifications were missed due to Pebble being off.

#### Returns

negative values indicate errors ([StatusCode](https://developer.repebble.com/docs/c/Foundation/Storage.md#StatusCode)) E\_RANGE if the event cannot be scheduled due to another event in that period. E\_INVALID\_ARGUMENT if the time requested is in the past. E\_OUT\_OF\_RESOURCES if the application has already scheduled all 8 wakeup events. E\_INTERNAL if a system error occurred during scheduling.

[WakeupId](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#WakeupId) wakeup\_schedule([time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) timestamp, int32\_t cookie, bool notify\_if\_missed)

Registers a wakeup event that triggers a callback at the specified time. Applications may only schedule up to 8 wakeup events. Wakeup events are given a 1 minute duration window, in that an application may not schedule a wakeup event within 1 minute of another of its own scheduled wakeup events. Wakeup events of different applications that are close together are delivered in turn, so a wakeup event may occur slightly later than requested.

#### Parameters
 timestamp

The requested time (UTC) for the wakeup event to occur

 cookie

The application specific reason for the wakeup event

 notify\_if\_missed

On powering on Pebble, will alert user when notifications were missed due to Pebble being off.

#### Returns

negative values indicate errors ([StatusCode](https://developer.repebble.com/docs/c/Foundation/Storage.md#StatusCode)) E\_RANGE if the event cannot be scheduled due to another event of the app in that period. E\_INVALID\_ARGUMENT if the time requested is in the past. E\_OUT\_OF\_RESOURCES if the application has already scheduled all 8 wakeup events. E\_INTERNAL if a system error occurred during scheduling.

void wakeup\_cancel([WakeupId](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#WakeupId) wakeup\_id)

Cancels a wakeup event.

#### Parameters
 wakeup\_id

Wakeup event to cancel

void wakeup\_cancel\_all(void)

Cancels all wakeup event for the app.

bool wakeup\_get\_launch\_event([WakeupId](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#WakeupId) \* wakeup\_id, int32\_t \* cookie)

Retrieves the wakeup event info for an app that was launched by a wakeup\_event (ie. `launch_reason()` === APP\_LAUNCH\_WAKEUP) so that an app may display information regarding the wakeup event.

#### Parameters
 wakeup\_id

[WakeupId](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#WakeupId) for the wakeup event that caused the app to wakeup

 cookie

App provided reason for the wakeup event

#### Returns

True if app was launched due to a wakeup event, false otherwise

bool wakeup\_query([WakeupId](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#WakeupId) wakeup\_id, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) \* timestamp)

Checks if the current [WakeupId](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#WakeupId) is still scheduled and therefore valid.

#### Parameters
 wakeup\_id

Wakeup event to query for validity and scheduled time

 timestamp

Optionally points to an address of a [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) variable to store the time that the wakeup event is scheduled to occur. (The time is in UTC, but local time when [clock\_is\_timezone\_set](https://developer.repebble.com/docs/c/Foundation/Wall_Time.md#clock_is_timezone_set) returns false). You may pass NULL instead if you do not need it.

#### Returns

True if [WakeupId](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#WakeupId) is still scheduled, false if it doesn't exist or has already occurred

## Typedef Documentation

 typedef int32\_t WakeupId

[WakeupId](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#WakeupId) is an identifier for a wakeup event.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

 typedef void(\* WakeupHandler)(WakeupId wakeup\_id, int32\_t cookie) 

The type of function which can be called when a wakeup event occurs.   
 The arguments will be the id of the wakeup event that occurred, as well as the scheduled cookie provided to [wakeup\_schedule](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#wakeup_schedule).

 typedef void(\* WakeupHandler)(WakeupId wakeup\_id, int32\_t cookie) 

The type of function which can be called when a wakeup event occurs.   
 The arguments will be the id of the wakeup event that occurred, as well as the scheduled cookie provided to [wakeup\_schedule](https://developer.repebble.com/docs/c/Foundation/Wakeup.md#wakeup_schedule).

 typedef void(\* WakeupHandler)(WakeupId wakeup\_id, int32\_t cookie) 

The type of function which can be called when a wakeup event occurs. The arguments will be the id of the wakeup event that occurred, as well as the scheduled cookie provided to `wakeup_schedule`.


---


---

# PebbleDictionary

Source: https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/util/PebbleDictionary/

[java.lang.Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")
com.getpebble.android.kit.util.PebbleDictionary

All Implemented Interfaces:`Iterable<PebbleTuple>`
* * *

public class PebbleDictionaryextends [Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang") implements [Iterable](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Iterable.html "class or interface in java.lang")\<[PebbleTuple](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/util/PebbleTuple.md "class in com.getpebble.android.kit.util")\>

A collection of key-value pairs of heterogeneous types. PebbleDictionaries are the primary structure used to exchange data between the phone and watch. To accommodate the mixed-types contained within a PebbleDictionary, an internal JSON representation is used when exchanging the dictionary between Android processes.

- 
## Nested Class Summary

Nested Classes

Modifier and Type

Class

Description

`static class `

`PebbleDictionary.PebbleDictTypeException`

&nbsp;

`static class `

`PebbleDictionary.TupleOverflowException`

&nbsp;

- 
## Field Summary

Fields

Modifier and Type

Field

Description

`protected final Map<Integer,PebbleTuple>`

`tuples`

&nbsp;

- 
## Constructor Summary

Constructors

Constructor

Description

`PebbleDictionary()`

&nbsp;

- 
## Method Summary

All MethodsStatic MethodsInstance MethodsConcrete Methods

Modifier and Type

Method

Description

`void`

`addBytes(int key, byte[] bytes)`

Associate the specified byte array with the provided key in the dictionary.

`void`

`addInt16(int key, short s)`

Associate the specified signed short with the provided key in the dictionary.

`void`

`addInt32(int key, int i)`

Associate the specified signed int with the provided key in the dictionary.

`void`

`addInt8(int key, byte b)`

Associate the specified signed byte with the provided key in the dictionary.

`void`

`addString(int key, String value)`

Associate the specified String with the provided key in the dictionary.

`protected void`

`addTuple(PebbleTuple tuple)`

&nbsp;

`void`

`addUint16(int key, short s)`

Associate the specified unsigned short with the provided key in the dictionary.

`void`

`addUint32(int key, int i)`

Associate the specified unsigned int with the provided key in the dictionary.

`void`

`addUint8(int key, byte b)`

Associate the specified unsigned byte with the provided key in the dictionary.

`boolean`

`contains(int key)`

Returns true if this dictionary contains a mapping for the specified key.

`static PebbleDictionary`

`fromJson(String jsonString)`

Deserializes a JSON representation of a PebbleDictionary.

`byte[]`

`getBytes(int key)`

Returns the byte array to which the specified key is mapped, or null if the key does not exist in this dictionary.

`Long`

`getInteger(int key)`

Returns the signed integer to which the specified key is mapped, or null if the key does not exist in this dictionary.

`String`

`getString(int key)`

Returns the string to which the specified key is mapped, or null if the key does not exist in this dictionary.

`Long`

`getUnsignedIntegerAsLong(int key)`

Returns the unsigned integer as a long to which the specified key is mapped, or null if the key does not exist in this dictionary.

`Iterator<PebbleTuple>`

`iterator()`

`void`

`remove(int key)`

Removes the mapping for a key from this map if it is present.

`int`

`size()`

Returns the number of key-value pairs in this dictionary.

`String`

`toJsonString()`

Returns a JSON representation of this dictionary.

### Methods inherited from class&nbsp;java.lang.[Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")
`clone, equals, finalize, getClass, hashCode, notify, notifyAll, toString, wait, wait, wait`

### Methods inherited from interface&nbsp;java.lang.[Iterable](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Iterable.html "class or interface in java.lang")
`forEach, spliterator`

- 
## Field Details

  - 
### tuples

protected final&nbsp;[Map](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/Map.html "class or interface in java.util")\<[Integer](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Integer.html "class or interface in java.lang"),[PebbleTuple](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/util/PebbleTuple.md "class in com.getpebble.android.kit.util")\>&nbsp;tuples
- 
## Constructor Details

  - 
### PebbleDictionary

public&nbsp;PebbleDictionary()
- 
## Method Details

  - 
### iterator

public&nbsp;[Iterator](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/Iterator.html "class or interface in java.util")\<[PebbleTuple](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/util/PebbleTuple.md "class in com.getpebble.android.kit.util")\>&nbsp;iterator()
Specified by:`iterator`&nbsp;in interface&nbsp;`Iterable<PebbleTuple>`
  - 
### size

public&nbsp;int&nbsp;size()

Returns the number of key-value pairs in this dictionary.
Returns:the number of key-value pairs in this dictionary
  - 
### contains

public&nbsp;boolean&nbsp;contains(int&nbsp;key)

Returns true if this dictionary contains a mapping for the specified key.
Parameters:`key` - key whose presence in this dictionary is to be testedReturns:true if this dictionary contains a mapping for the specified key
  - 
### remove

public&nbsp;void&nbsp;remove(int&nbsp;key)

Removes the mapping for a key from this map if it is present.
Parameters:`key` - key to be removed from the dictionary
  - 
### addBytes

public&nbsp;void&nbsp;addBytes(int&nbsp;key, byte[]&nbsp;bytes)

Associate the specified byte array with the provided key in the dictionary. If another key-value pair with the same key is already present in the dictionary, it will be replaced.
Parameters:`key` - key with which the specified value is associated`bytes` - value to be associated with the specified key
  - 
### addString

public&nbsp;void&nbsp;addString(int&nbsp;key, [String](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/String.html "class or interface in java.lang")&nbsp;value)

Associate the specified String with the provided key in the dictionary. If another key-value pair with the same key is already present in the dictionary, it will be replaced.
Parameters:`key` - key with which the specified value is associated`value` - value to be associated with the specified key
  - 
### addInt8

public&nbsp;void&nbsp;addInt8(int&nbsp;key, byte&nbsp;b)

Associate the specified signed byte with the provided key in the dictionary. If another key-value pair with the same key is already present in the dictionary, it will be replaced.
Parameters:`key` - key with which the specified value is associated`b` - value to be associated with the specified key
  - 
### addUint8

public&nbsp;void&nbsp;addUint8(int&nbsp;key, byte&nbsp;b)

Associate the specified unsigned byte with the provided key in the dictionary. If another key-value pair with the same key is already present in the dictionary, it will be replaced.
Parameters:`key` - key with which the specified value is associated`b` - value to be associated with the specified key
  - 
### addInt16

public&nbsp;void&nbsp;addInt16(int&nbsp;key, short&nbsp;s)

Associate the specified signed short with the provided key in the dictionary. If another key-value pair with the same key is already present in the dictionary, it will be replaced.
Parameters:`key` - key with which the specified value is associated`s` - value to be associated with the specified key
  - 
### addUint16

public&nbsp;void&nbsp;addUint16(int&nbsp;key, short&nbsp;s)

Associate the specified unsigned short with the provided key in the dictionary. If another key-value pair with the same key is already present in the dictionary, it will be replaced.
Parameters:`key` - key with which the specified value is associated`s` - value to be associated with the specified key
  - 
### addInt32

public&nbsp;void&nbsp;addInt32(int&nbsp;key, int&nbsp;i)

Associate the specified signed int with the provided key in the dictionary. If another key-value pair with the same key is already present in the dictionary, it will be replaced.
Parameters:`key` - key with which the specified value is associated`i` - value to be associated with the specified key
  - 
### addUint32

public&nbsp;void&nbsp;addUint32(int&nbsp;key, int&nbsp;i)

Associate the specified unsigned int with the provided key in the dictionary. If another key-value pair with the same key is already present in the dictionary, it will be replaced.
Parameters:`key` - key with which the specified value is associated`i` - value to be associated with the specified key
  - 
### getInteger

public&nbsp;[Long](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Long.html "class or interface in java.lang")&nbsp;getInteger(int&nbsp;key)

Returns the signed integer to which the specified key is mapped, or null if the key does not exist in this dictionary.
Parameters:`key` - key whose associated value is to be returnedReturns:value to which the specified key is mapped
  - 
### getUnsignedIntegerAsLong

public&nbsp;[Long](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Long.html "class or interface in java.lang")&nbsp;getUnsignedIntegerAsLong(int&nbsp;key)

Returns the unsigned integer as a long to which the specified key is mapped, or null if the key does not exist in this dictionary. We are using the Long type here so that we can remove the guava dependency. This is done so that we dont have incompatibility issues with the UnsignedInteger class from the Holo application, which uses a newer version of Guava.
Parameters:`key` - key whose associated value is to be returnedReturns:value to which the specified key is mapped
  - 
### getBytes

public&nbsp;byte[]&nbsp;getBytes(int&nbsp;key)

Returns the byte array to which the specified key is mapped, or null if the key does not exist in this dictionary.
Parameters:`key` - key whose associated value is to be returnedReturns:value to which the specified key is mapped
  - 
### getString

public&nbsp;[String](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/String.html "class or interface in java.lang")&nbsp;getString(int&nbsp;key)

Returns the string to which the specified key is mapped, or null if the key does not exist in this dictionary.
Parameters:`key` - key whose associated value is to be returnedReturns:value to which the specified key is mapped
  - 
### addTuple

protected&nbsp;void&nbsp;addTuple([PebbleTuple](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/util/PebbleTuple.md "class in com.getpebble.android.kit.util")&nbsp;tuple)
  - 
### toJsonString

public&nbsp;[String](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/String.html "class or interface in java.lang")&nbsp;toJsonString()

Returns a JSON representation of this dictionary.
Returns:a JSON representation of this dictionary
  - 
### fromJson

public static&nbsp;[PebbleDictionary](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/util/PebbleDictionary.md "class in com.getpebble.android.kit.util")&nbsp;fromJson([String](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/String.html "class or interface in java.lang")&nbsp;jsonString) throws org.json.JSONException

Deserializes a JSON representation of a PebbleDictionary.
Parameters:`jsonString` - the JSON representation to be deserializedThrows:`org.json.JSONException` - thrown if the specified JSON representation cannot be parsed


---


---

# PebbleDictionary.PebbleDictTypeException

Source: https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/util/PebbleDictionary.PebbleDictTypeException/

[java.lang.Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")
[java.lang.Throwable](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Throwable.html "class or interface in java.lang")
[java.lang.Exception](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Exception.html "class or interface in java.lang")
[java.lang.RuntimeException](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/RuntimeException.html "class or interface in java.lang")
com.getpebble.android.kit.util.PebbleDictionary.PebbleDictTypeException

All Implemented Interfaces:`Serializable`Enclosing class:[PebbleDictionary](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/util/PebbleDictionary.md "class in com.getpebble.android.kit.util")
* * *

public static class PebbleDictionary.PebbleDictTypeExceptionextends [RuntimeException](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/RuntimeException.html "class or interface in java.lang")
See Also:
- [Serialized Form](https://developer.repebble.com/docs/pebblekit-android/serialized-form/#com.getpebble.android.kit.util.PebbleDictionary.PebbleDictTypeException)

- 
## Constructor Summary

Constructors

Constructor

Description

`PebbleDictTypeException(long key, com.getpebble.android.kit.util.PebbleTuple.TupleType expected, com.getpebble.android.kit.util.PebbleTuple.TupleType actual)`

&nbsp;

- 
## Method Summary

### Methods inherited from class&nbsp;java.lang.[Throwable](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Throwable.html "class or interface in java.lang")
`addSuppressed, fillInStackTrace, getCause, getLocalizedMessage, getMessage, getStackTrace, getSuppressed, initCause, printStackTrace, printStackTrace, printStackTrace, setStackTrace, toString`

### Methods inherited from class&nbsp;java.lang.[Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")
`clone, equals, finalize, getClass, hashCode, notify, notifyAll, wait, wait, wait`

- 
## Constructor Details

  - 
### PebbleDictTypeException

public&nbsp;PebbleDictTypeException(long&nbsp;key, com.getpebble.android.kit.util.PebbleTuple.TupleType&nbsp;expected, com.getpebble.android.kit.util.PebbleTuple.TupleType&nbsp;actual)


---


---

# PebbleDictionary.TupleOverflowException

Source: https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/util/PebbleDictionary.TupleOverflowException/

[java.lang.Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")
[java.lang.Throwable](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Throwable.html "class or interface in java.lang")
[java.lang.Exception](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Exception.html "class or interface in java.lang")
[java.lang.RuntimeException](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/RuntimeException.html "class or interface in java.lang")
com.getpebble.android.kit.util.PebbleDictionary.TupleOverflowException

All Implemented Interfaces:`Serializable`Enclosing class:[PebbleDictionary](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/util/PebbleDictionary.md "class in com.getpebble.android.kit.util")
* * *

public static class PebbleDictionary.TupleOverflowExceptionextends [RuntimeException](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/RuntimeException.html "class or interface in java.lang")
See Also:
- [Serialized Form](https://developer.repebble.com/docs/pebblekit-android/serialized-form/#com.getpebble.android.kit.util.PebbleDictionary.TupleOverflowException)

- 
## Constructor Summary

Constructors

Constructor

Description

`TupleOverflowException()`

&nbsp;

- 
## Method Summary

### Methods inherited from class&nbsp;java.lang.[Throwable](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Throwable.html "class or interface in java.lang")
`addSuppressed, fillInStackTrace, getCause, getLocalizedMessage, getMessage, getStackTrace, getSuppressed, initCause, printStackTrace, printStackTrace, printStackTrace, setStackTrace, toString`

### Methods inherited from class&nbsp;java.lang.[Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")
`clone, equals, finalize, getClass, hashCode, notify, notifyAll, wait, wait, wait`

- 
## Constructor Details

  - 
### TupleOverflowException

public&nbsp;TupleOverflowException()


---


---

# PebbleKit

Source: https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/PebbleKit/

[java.lang.Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")
com.getpebble.android.kit.PebbleKit

* * *

public final class PebbleKitextends [Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")

A helper class providing methods for interacting with third-party Pebble Smartwatch applications. Pebble-enabled Android applications may use this class to assist in sending/receiving data between the watch and the phone.

- 
## Nested Class Summary

Nested Classes

Modifier and Type

Class

Description

`static class `

`PebbleKit.FirmwareVersionInfo`

&nbsp;

`static class `

`PebbleKit.PebbleAckReceiver`

A special-purpose BroadcastReceiver that makes it easy to handle 'RECEIVE\_ACK' intents broadcast from pebble .apk.

`static class `

`PebbleKit.PebbleDataLogReceiver`

A special-purpose BroadcastReceiver that makes it easy to handle 'DATA\_AVAILABLE' data logging intents broadcast from pebble.apk.

`static class `

`PebbleKit.PebbleDataReceiver`

A special-purpose BroadcastReceiver that makes it easy to handle 'RECEIVE' intents broadcast from pebble.apk.

`static class `

`PebbleKit.PebbleNackReceiver`

A special-purpose BroadcastReceiver that makes it easy to handle 'RECEIVE\_NACK' intents broadcast from pebble .apk.

- 
## Method Summary

All MethodsStatic MethodsConcrete Methods

Modifier and Type

Method

Description

`static boolean`

`areAppMessagesSupported(android.content.Context context)`

Synchronously query the Pebble application to see if the connected watch is running a firmware version that supports PebbleKit messages.

`static void`

`closeAppOnPebble(android.content.Context context, UUID watchappUuid)`

Send a message to the connected Pebble to close an application identified by a UUID.

`static void`

`customizeWatchApp(android.content.Context context, Constants.PebbleAppType appType, String name, android.graphics.Bitmap icon)`

Send a message to the connected Pebble to "customize" a built-in PebbleKit watch-app.

`static PebbleKit.FirmwareVersionInfo`

`getWatchFWVersion(android.content.Context context)`

Get the version information of the firmware running on a connected watch.

`static boolean`

`isDataLoggingSupported(android.content.Context context)`

Synchronously query the Pebble application to see if the connected watch is running a firmware version that supports PebbleKit data logging.

`static boolean`

`isWatchConnected(android.content.Context context)`

Synchronously query the Pebble application to see if an active Bluetooth connection to a watch currently exists.

`static android.content.BroadcastReceiver`

`registerDataLogReceiver(android.content.Context context, PebbleKit.PebbleDataLogReceiver receiver)`

A convenience function to assist in programatically registering a broadcast receiver for the 'DATA\_AVAILABLE' intent.

`static android.content.BroadcastReceiver`

`registerPebbleConnectedReceiver(android.content.Context context, android.content.BroadcastReceiver receiver)`

A convenience function to assist in programatically registering a broadcast receiver for the 'CONNECTED' intent.

`static android.content.BroadcastReceiver`

`registerPebbleDisconnectedReceiver(android.content.Context context, android.content.BroadcastReceiver receiver)`

A convenience function to assist in programatically registering a broadcast receiver for the 'DISCONNECTED' intent.

`static android.content.BroadcastReceiver`

`registerReceivedAckHandler(android.content.Context context, PebbleKit.PebbleAckReceiver receiver)`

A convenience function to assist in programatically registering a broadcast receiver for the 'RECEIVE\_ACK' intent.

`static android.content.BroadcastReceiver`

`registerReceivedDataHandler(android.content.Context context, PebbleKit.PebbleDataReceiver receiver)`

A convenience function to assist in programatically registering a broadcast receiver for the 'RECEIVE' intent.

`static android.content.BroadcastReceiver`

`registerReceivedNackHandler(android.content.Context context, PebbleKit.PebbleNackReceiver receiver)`

A convenience function to assist in programatically registering a broadcast receiver for the 'RECEIVE\_NACK' intent.

`static void`

`requestDataLogsForApp(android.content.Context context, UUID appUuid)`

A convenience function to emit an intent to pebble.apk to request the data logs for a particular app.

`static void`

`sendAckToPebble(android.content.Context context, int transactionId)`

Send a message to the connected watch acknowledging the receipt of a PebbleDictionary.

`static void`

`sendDataToPebble(android.content.Context context, UUID watchappUuid, PebbleDictionary data)`

Send one-or-more key-value pairs to the watch-app identified by the provided UUID.

`static void`

`sendDataToPebbleWithTransactionId(android.content.Context context, UUID watchappUuid, PebbleDictionary data, int transactionId)`

Send one-or-more key-value pairs to the watch-app identified by the provided UUID.

`static void`

`sendNackToPebble(android.content.Context context, int transactionId)`

Send a message to the connected watch that the previously sent PebbleDictionary was not received successfully.

`static void`

`startAppOnPebble(android.content.Context context, UUID watchappUuid)`

Send a message to the connected Pebble to launch an application identified by a UUID.

### Methods inherited from class&nbsp;java.lang.[Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")
`clone, equals, finalize, getClass, hashCode, notify, notifyAll, toString, wait, wait, wait`

- 
## Method Details

  - 
### customizeWatchApp

public static&nbsp;void&nbsp;customizeWatchApp(android.content.Context&nbsp;context, [Constants.PebbleAppType](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/Constants.PebbleAppType.md "enum class in com.getpebble.android.kit")&nbsp;appType, [String](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/String.html "class or interface in java.lang")&nbsp;name, android.graphics.Bitmap&nbsp;icon) throws [IllegalArgumentException](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/IllegalArgumentException.html "class or interface in java.lang")

Send a message to the connected Pebble to "customize" a built-in PebbleKit watch-app. This is intended to allow third-party Android applications to apply custom branding (both name and icon) on the watch without needing to distribute a complete watch-app.
Parameters:`context` - The context used to send the broadcast. (Protip: pass in the ApplicationContext here.)`appType` - The watch-app to be configured. Options are either`name` - The custom name to be applied to the watch-app. Names must be less than 32 characters in length.`icon` - The custom icon to be applied to the watch-app. Icons must be black-and-white bitmaps no larger than 32px in either dimension.Throws:`IllegalArgumentException` - Thrown if the specified name or icon are invalid. [`Constants.PebbleAppType.SPORTS`](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/Constants.PebbleAppType.md#SPORTS) or [`Constants.PebbleAppType.GOLF`](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/Constants.PebbleAppType.md#GOLF).
  - 
### isWatchConnected

public static&nbsp;boolean&nbsp;isWatchConnected(android.content.Context&nbsp;context)

Synchronously query the Pebble application to see if an active Bluetooth connection to a watch currently exists.
Parameters:`context` - The Android context used to perform the query. _Protip:_ You probably want to use your ApplicationContext here.Returns:true if an active connection to the watch currently exists, otherwise false. This method will also return false if the Pebble application is not installed on the user's handset.
  - 
### areAppMessagesSupported

public static&nbsp;boolean&nbsp;areAppMessagesSupported(android.content.Context&nbsp;context)

Synchronously query the Pebble application to see if the connected watch is running a firmware version that supports PebbleKit messages.
Parameters:`context` - The Android context used to perform the query. _Protip:_ You probably want to use your ApplicationContext here.Returns:true if the watch supports PebbleKit messages, otherwise false. This method will always return false if no Pebble is currently connected to the handset.
  - 
### getWatchFWVersion

public static&nbsp;[PebbleKit.FirmwareVersionInfo](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/PebbleKit.FirmwareVersionInfo.md "class in com.getpebble.android.kit")&nbsp;getWatchFWVersion(android.content.Context&nbsp;context)

Get the version information of the firmware running on a connected watch.
Parameters:`context` - The Android context used to perform the query. _Protip:_ You probably want to use your ApplicationContext here.Returns:null if the watch is disconnected or we can't get the version. Otherwise, a FirmwareVersionObject containing info on the watch FW version
  - 
### isDataLoggingSupported

public static&nbsp;boolean&nbsp;isDataLoggingSupported(android.content.Context&nbsp;context)

Synchronously query the Pebble application to see if the connected watch is running a firmware version that supports PebbleKit data logging.
Parameters:`context` - The Android context used to perform the query. _Protip:_ You probably want to use your ApplicationContext here.Returns:true if the watch supports PebbleKit messages, otherwise false. This method will always return false if no Pebble is currently connected to the handset.
  - 
### startAppOnPebble

public static&nbsp;void&nbsp;startAppOnPebble(android.content.Context&nbsp;context, [UUID](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/UUID.html "class or interface in java.util")&nbsp;watchappUuid) throws [IllegalArgumentException](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/IllegalArgumentException.html "class or interface in java.lang")

Send a message to the connected Pebble to launch an application identified by a UUID. If another application is currently running it will be terminated and the new application will be brought to the foreground.
Parameters:`context` - The context used to send the broadcast.`watchappUuid` - A UUID uniquely identifying the target application. UUIDs for the stock PebbleKit applications are available in [`Constants`](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/Constants.md "class in com.getpebble.android.kit").Throws:`IllegalArgumentException` - Thrown if the specified UUID is invalid.
  - 
### closeAppOnPebble

public static&nbsp;void&nbsp;closeAppOnPebble(android.content.Context&nbsp;context, [UUID](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/UUID.html "class or interface in java.util")&nbsp;watchappUuid) throws [IllegalArgumentException](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/IllegalArgumentException.html "class or interface in java.lang")

Send a message to the connected Pebble to close an application identified by a UUID. If this application is not currently running, the message is ignored.
Parameters:`context` - The context used to send the broadcast.`watchappUuid` - A UUID uniquely identifying the target application. UUIDs for the stock kit applications are available in [`Constants`](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/Constants.md "class in com.getpebble.android.kit").Throws:`IllegalArgumentException` - Thrown if the specified UUID is invalid.
  - 
### sendDataToPebble

public static&nbsp;void&nbsp;sendDataToPebble(android.content.Context&nbsp;context, [UUID](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/UUID.html "class or interface in java.util")&nbsp;watchappUuid, [PebbleDictionary](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/util/PebbleDictionary.md "class in com.getpebble.android.kit.util")&nbsp;data) throws [IllegalArgumentException](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/IllegalArgumentException.html "class or interface in java.lang")

Send one-or-more key-value pairs to the watch-app identified by the provided UUID. This is the primary method for sending data from the phone to a connected Pebble. The watch-app and phone-app must agree of the set and type of key-value pairs being exchanged. Type mismatches or missing keys will cause errors on the receiver's end.
Parameters:`context` - The context used to send the broadcast.`watchappUuid` - A UUID uniquely identifying the target application. UUIDs for the stock kit applications are available in [`Constants`](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/Constants.md "class in com.getpebble.android.kit").`data` - A dictionary containing one-or-more key-value pairs. For more information about the types of data that can be stored, see [`PebbleDictionary`](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/util/PebbleDictionary.md "class in com.getpebble.android.kit.util").Throws:`IllegalArgumentException` - Thrown in the specified PebbleDictionary or UUID is invalid.
  - 
### sendDataToPebbleWithTransactionId

public static&nbsp;void&nbsp;sendDataToPebbleWithTransactionId(android.content.Context&nbsp;context, [UUID](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/UUID.html "class or interface in java.util")&nbsp;watchappUuid, [PebbleDictionary](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/util/PebbleDictionary.md "class in com.getpebble.android.kit.util")&nbsp;data, int&nbsp;transactionId) throws [IllegalArgumentException](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/IllegalArgumentException.html "class or interface in java.lang")

Send one-or-more key-value pairs to the watch-app identified by the provided UUID. The watch-app and phone-app must agree of the set and type of key-value pairs being exchanged. Type mismatches or missing keys will cause errors on the receiver's end.
Parameters:`context` - The context used to send the broadcast.`watchappUuid` - A UUID uniquely identifying the target application. UUIDs for the stock kit applications are available in [`Constants`](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/Constants.md "class in com.getpebble.android.kit").`data` - A dictionary containing one-or-more key-value pairs. For more information about the types of data that can be stored, see [`PebbleDictionary`](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/util/PebbleDictionary.md "class in com.getpebble.android.kit.util").`transactionId` - An integer uniquely identifying the transaction. This can be used to correlate messages sent to the Pebble and ACK/NACKs received from the Pebble.Throws:`IllegalArgumentException` - Thrown in the specified PebbleDictionary or UUID is invalid.
  - 
### sendAckToPebble

public static&nbsp;void&nbsp;sendAckToPebble(android.content.Context&nbsp;context, int&nbsp;transactionId) throws [IllegalArgumentException](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/IllegalArgumentException.html "class or interface in java.lang")

Send a message to the connected watch acknowledging the receipt of a PebbleDictionary. To avoid protocol timeouts on the watch, applications _must_ ACK or NACK all received messages.
Parameters:`context` - The context used to send the broadcast.`transactionId` - The transaction id of the message in which the data was received. Valid transaction IDs are between (0, 255).Throws:`IllegalArgumentException` - Thrown if an invalid transaction id is specified.
  - 
### sendNackToPebble

public static&nbsp;void&nbsp;sendNackToPebble(android.content.Context&nbsp;context, int&nbsp;transactionId) throws [IllegalArgumentException](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/IllegalArgumentException.html "class or interface in java.lang")

Send a message to the connected watch that the previously sent PebbleDictionary was not received successfully. To avoid protocol timeouts on the watch, applications _must_ ACK or NACK all received messages.
Parameters:`context` - The context used to send the broadcast.`transactionId` - The transaction id of the message in which the data was received. Valid transaction IDs are between (0, 255).Throws:`IllegalArgumentException` - Thrown if an invalid transaction id is specified.
  - 
### registerPebbleConnectedReceiver

public static&nbsp;android.content.BroadcastReceiver&nbsp;registerPebbleConnectedReceiver(android.content.Context&nbsp;context, android.content.BroadcastReceiver&nbsp;receiver)

A convenience function to assist in programatically registering a broadcast receiver for the 'CONNECTED' intent. To avoid leaking memory, activities registering BroadcastReceivers _must_ unregister them in the Activity's `Activity.onPause()` method.
Parameters:`context` - The context in which to register the BroadcastReceiver.`receiver` - The receiver to be registered.Returns:The registered receiver.See Also:
    - [`Constants.INTENT_PEBBLE_CONNECTED`](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/Constants.md#INTENT_PEBBLE_CONNECTED)
  - 
### registerPebbleDisconnectedReceiver

public static&nbsp;android.content.BroadcastReceiver&nbsp;registerPebbleDisconnectedReceiver(android.content.Context&nbsp;context, android.content.BroadcastReceiver&nbsp;receiver)

A convenience function to assist in programatically registering a broadcast receiver for the 'DISCONNECTED' intent. Go avoid leaking memory, activities registering BroadcastReceivers _must_ unregister them in the Activity's `Activity.onPause()` method.
Parameters:`context` - The context in which to register the BroadcastReceiver.`receiver` - The receiver to be registered.Returns:The registered receiver.See Also:
    - [`Constants.INTENT_PEBBLE_DISCONNECTED`](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/Constants.md#INTENT_PEBBLE_DISCONNECTED)
  - 
### registerReceivedDataHandler

public static&nbsp;android.content.BroadcastReceiver&nbsp;registerReceivedDataHandler(android.content.Context&nbsp;context, [PebbleKit.PebbleDataReceiver](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/PebbleKit.PebbleDataReceiver.md "class in com.getpebble.android.kit")&nbsp;receiver)

A convenience function to assist in programatically registering a broadcast receiver for the 'RECEIVE' intent. To avoid leaking memory, activities registering BroadcastReceivers _must_ unregister them in the Activity's `Activity.onPause()` method.
Parameters:`context` - The context in which to register the BroadcastReceiver.`receiver` - The receiver to be registered.Returns:The registered receiver.See Also:
    - [`Constants.INTENT_APP_RECEIVE`](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/Constants.md#INTENT_APP_RECEIVE)
  - 
### registerReceivedAckHandler

public static&nbsp;android.content.BroadcastReceiver&nbsp;registerReceivedAckHandler(android.content.Context&nbsp;context, [PebbleKit.PebbleAckReceiver](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/PebbleKit.PebbleAckReceiver.md "class in com.getpebble.android.kit")&nbsp;receiver)

A convenience function to assist in programatically registering a broadcast receiver for the 'RECEIVE\_ACK' intent. To avoid leaking memory, activities registering BroadcastReceivers _must_ unregister them in the Activity's `Activity.onPause()` method.
Parameters:`context` - The context in which to register the BroadcastReceiver.`receiver` - The receiver to be registered.Returns:The registered receiver.See Also:
    - [`Constants.INTENT_APP_RECEIVE_ACK`](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/Constants.md#INTENT_APP_RECEIVE_ACK)
  - 
### registerReceivedNackHandler

public static&nbsp;android.content.BroadcastReceiver&nbsp;registerReceivedNackHandler(android.content.Context&nbsp;context, [PebbleKit.PebbleNackReceiver](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/PebbleKit.PebbleNackReceiver.md "class in com.getpebble.android.kit")&nbsp;receiver)

A convenience function to assist in programatically registering a broadcast receiver for the 'RECEIVE\_NACK' intent. To avoid leaking memory, activities registering BroadcastReceivers _must_ unregister them in the Activity's `Activity.onPause()` method.
Parameters:`context` - The context in which to register the BroadcastReceiver.`receiver` - The receiver to be registered.Returns:The registered receiver.See Also:
    - [`Constants.INTENT_APP_RECEIVE_NACK`](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/Constants.md#INTENT_APP_RECEIVE_NACK)
  - 
### registerDataLogReceiver

public static&nbsp;android.content.BroadcastReceiver&nbsp;registerDataLogReceiver(android.content.Context&nbsp;context, [PebbleKit.PebbleDataLogReceiver](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/PebbleKit.PebbleDataLogReceiver.md "class in com.getpebble.android.kit")&nbsp;receiver)

A convenience function to assist in programatically registering a broadcast receiver for the 'DATA\_AVAILABLE' intent. To avoid leaking memory, activities registering BroadcastReceivers _must_ unregister them in the Activity's `Activity.onPause()` method.
Parameters:`context` - The context in which to register the BroadcastReceiver.`receiver` - The receiver to be registered.Returns:The registered receiver.See Also:
    - [`Constants.INTENT_DL_RECEIVE_DATA`](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/Constants.md#INTENT_DL_RECEIVE_DATA)
  - 
### requestDataLogsForApp

public static&nbsp;void&nbsp;requestDataLogsForApp(android.content.Context&nbsp;context, [UUID](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/UUID.html "class or interface in java.util")&nbsp;appUuid)

A convenience function to emit an intent to pebble.apk to request the data logs for a particular app. If data is available, pebble.apk will advertise the data via 'INTENT\_DL\_RECEIVE\_DATA' intents. To avoid leaking memory, activities registering BroadcastReceivers _must_ unregister them in the Activity's `Activity.onPause()` method.
Parameters:`context` - The context in which to register the BroadcastReceiver.`appUuid` - The app for which to request data logs.See Also:
    - [`Constants.INTENT_DL_RECEIVE_DATA`](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/Constants.md#INTENT_DL_RECEIVE_DATA)
    - [`Constants.INTENT_DL_REQUEST_DATA`](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/Constants.md#INTENT_DL_REQUEST_DATA)


---


---

# PebbleKit Android Documentation

Source: https://developer.repebble.com/docs/pebblekit-android/

This is the contents page for the PebbleKit Android SDK documentation, which includes all information on the two main packages below:

### [com.getpebble.android.kit](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit.md)

### [com.getpebble.android.kit.util](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/util.md)

This part of the SDK can be used to build companion apps for Android to enhance the features of the watchapp or to integrate Pebble into an existing mobile app experience.

Get started using PebbleKit Android by working through the [_Android Tutorial_](https://developer.repebble.com/tutorials/android-tutorial/part1). Check out [_PebbleKit Android_](https://developer.repebble.com/guides/communication/using-pebblekit-android.md) to learn more about using this SDK.

You can also find the source code for PebbleKit Android [on GitHub](https://github.com/pebble/pebble-android-sdk).


---


---

# PebbleKit.FirmwareVersionInfo

Source: https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/PebbleKit.FirmwareVersionInfo/

[java.lang.Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")
com.getpebble.android.kit.PebbleKit.FirmwareVersionInfo

Enclosing class:[PebbleKit](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/PebbleKit.md "class in com.getpebble.android.kit")
* * *

public static class PebbleKit.FirmwareVersionInfoextends [Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")

- 
## Method Summary

All MethodsInstance MethodsConcrete Methods

Modifier and Type

Method

Description

`final int`

`getMajor()`

&nbsp;

`final int`

`getMinor()`

&nbsp;

`final int`

`getPoint()`

&nbsp;

`final String`

`getTag()`

&nbsp;

### Methods inherited from class&nbsp;java.lang.[Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")
`clone, equals, finalize, getClass, hashCode, notify, notifyAll, toString, wait, wait, wait`

- 
## Method Details

  - 
### getMajor

public final&nbsp;int&nbsp;getMajor()
  - 
### getMinor

public final&nbsp;int&nbsp;getMinor()
  - 
### getPoint

public final&nbsp;int&nbsp;getPoint()
  - 
### getTag

public final&nbsp;[String](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/String.html "class or interface in java.lang")&nbsp;getTag()


---


---

# PebbleKit.PebbleAckReceiver

Source: https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/PebbleKit.PebbleAckReceiver/

[java.lang.Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")
android.content.BroadcastReceiver 
com.getpebble.android.kit.PebbleKit.PebbleAckReceiver

Enclosing class:[PebbleKit](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/PebbleKit.md "class in com.getpebble.android.kit")
* * *

public abstract static class PebbleKit.PebbleAckReceiverextends android.content.BroadcastReceiver

A special-purpose BroadcastReceiver that makes it easy to handle 'RECEIVE\_ACK' intents broadcast from pebble .apk.

- 
## Nested Class Summary

## Nested classes/interfaces inherited from class&nbsp;android.content.BroadcastReceiver
`android.content.BroadcastReceiver.PendingResult`
- 
## Constructor Summary

Constructors

Modifier

Constructor

Description

`protected `

`PebbleAckReceiver(UUID subscribedUuid)`

Instantiates a new pebble ack receiver.

- 
## Method Summary

All MethodsInstance MethodsAbstract MethodsConcrete Methods

Modifier and Type

Method

Description

`void`

`onReceive(android.content.Context context, android.content.Intent intent)`

`abstract void`

`receiveAck(android.content.Context context, int transactionId)`

Handle the ACK received from the connected watch.

### Methods inherited from class&nbsp;android.content.BroadcastReceiver
`abortBroadcast, clearAbortBroadcast, getAbortBroadcast, getDebugUnregister, getResultCode, getResultData, getResultExtras, getSentFromPackage, getSentFromUid, goAsync, isInitialStickyBroadcast, isOrderedBroadcast, peekService, setDebugUnregister, setOrderedHint, setResult, setResultCode, setResultData, setResultExtras`

### Methods inherited from class&nbsp;java.lang.[Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")
`clone, equals, finalize, getClass, hashCode, notify, notifyAll, toString, wait, wait, wait`

- 
## Constructor Details

  - 
### PebbleAckReceiver

protected&nbsp;PebbleAckReceiver([UUID](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/UUID.html "class or interface in java.util")&nbsp;subscribedUuid)

Instantiates a new pebble ack receiver.
Parameters:`subscribedUuid` - the subscribed uuid
- 
## Method Details

  - 
### receiveAck

public abstract&nbsp;void&nbsp;receiveAck(android.content.Context&nbsp;context, int&nbsp;transactionId)

Handle the ACK received from the connected watch.
Parameters:`context` - The BroadcastReceiver's context.`transactionId` - The transaction ID of the message for which the ACK was received. This indicates which message was successfully received.
  - 
### onReceive

public&nbsp;void&nbsp;onReceive(android.content.Context&nbsp;context, android.content.Intent&nbsp;intent)
Specified by:`onReceive`&nbsp;in class&nbsp;`android.content.BroadcastReceiver`


---


---

# PebbleKit.PebbleDataLogReceiver

Source: https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/PebbleKit.PebbleDataLogReceiver/

[java.lang.Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")
android.content.BroadcastReceiver 
com.getpebble.android.kit.PebbleKit.PebbleDataLogReceiver

Enclosing class:[PebbleKit](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/PebbleKit.md "class in com.getpebble.android.kit")
* * *

public abstract static class PebbleKit.PebbleDataLogReceiverextends android.content.BroadcastReceiver

A special-purpose BroadcastReceiver that makes it easy to handle 'DATA\_AVAILABLE' data logging intents broadcast from pebble.apk.

- 
## Nested Class Summary

## Nested classes/interfaces inherited from class&nbsp;android.content.BroadcastReceiver
`android.content.BroadcastReceiver.PendingResult`
- 
## Constructor Summary

Constructors

Modifier

Constructor

Description

`protected `

`PebbleDataLogReceiver(UUID subscribedUuid)`

Instantiates a new pebble nack receiver.

- 
## Method Summary

All MethodsInstance MethodsConcrete Methods

Modifier and Type

Method

Description

`void`

`onFinishSession(android.content.Context context, UUID logUuid, Long timestamp, Long tag)`

Called when a session has been finished on the watch and all data has been transmitted by pebble.apk

`void`

`onReceive(android.content.Context context, android.content.Intent intent)`

`void`

`receiveData(android.content.Context context, UUID logUuid, Long timestamp, Long tag, byte[] data)`

Handle a byte array data unit that was logged the watch and broadcast by pebble.apk.

`void`

`receiveData(android.content.Context context, UUID logUuid, Long timestamp, Long tag, int data)`

Handle an int data unit that was logged the watch and broadcast by pebble.apk.

`void`

`receiveData(android.content.Context context, UUID logUuid, Long timestamp, Long tag, Long data)`

Handle an UnsignedInteger data unit that was logged the watch and broadcast by pebble.apk.

### Methods inherited from class&nbsp;android.content.BroadcastReceiver
`abortBroadcast, clearAbortBroadcast, getAbortBroadcast, getDebugUnregister, getResultCode, getResultData, getResultExtras, getSentFromPackage, getSentFromUid, goAsync, isInitialStickyBroadcast, isOrderedBroadcast, peekService, setDebugUnregister, setOrderedHint, setResult, setResultCode, setResultData, setResultExtras`

### Methods inherited from class&nbsp;java.lang.[Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")
`clone, equals, finalize, getClass, hashCode, notify, notifyAll, toString, wait, wait, wait`

- 
## Constructor Details

  - 
### PebbleDataLogReceiver

protected&nbsp;PebbleDataLogReceiver([UUID](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/UUID.html "class or interface in java.util")&nbsp;subscribedUuid)

Instantiates a new pebble nack receiver.
Parameters:`subscribedUuid` - the subscribed uuid
- 
## Method Details

  - 
### receiveData

public&nbsp;void&nbsp;receiveData(android.content.Context&nbsp;context, [UUID](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/UUID.html "class or interface in java.util")&nbsp;logUuid, [Long](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Long.html "class or interface in java.lang")&nbsp;timestamp, [Long](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Long.html "class or interface in java.lang")&nbsp;tag, [Long](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Long.html "class or interface in java.lang")&nbsp;data)

Handle an UnsignedInteger data unit that was logged the watch and broadcast by pebble.apk.
Parameters:`context` - The BroadcastReceiver's context.`logUuid` - The UUID that uniquely identifies a data log.`timestamp` - The timestamp when a data log was first created.`tag` - The user-defined tag for the corresponding data log.`data` - The unit of data that was logged on the watch.Throws:`UnsupportedOperationException` - Thrown if data is received and this handler is not implemented.
  - 
### receiveData

public&nbsp;void&nbsp;receiveData(android.content.Context&nbsp;context, [UUID](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/UUID.html "class or interface in java.util")&nbsp;logUuid, [Long](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Long.html "class or interface in java.lang")&nbsp;timestamp, [Long](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Long.html "class or interface in java.lang")&nbsp;tag, byte[]&nbsp;data)

Handle a byte array data unit that was logged the watch and broadcast by pebble.apk.
Parameters:`context` - The BroadcastReceiver's context.`logUuid` - The UUID that uniquely identifies a data log.`timestamp` - The timestamp when a data log was first created.`tag` - The user-defined tag for the corresponding data log.`data` - The unit of data that was logged on the watch.Throws:`UnsupportedOperationException` - Thrown if data is received and this handler is not implemented.
  - 
### receiveData

public&nbsp;void&nbsp;receiveData(android.content.Context&nbsp;context, [UUID](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/UUID.html "class or interface in java.util")&nbsp;logUuid, [Long](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Long.html "class or interface in java.lang")&nbsp;timestamp, [Long](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Long.html "class or interface in java.lang")&nbsp;tag, int&nbsp;data)

Handle an int data unit that was logged the watch and broadcast by pebble.apk.
Parameters:`context` - The BroadcastReceiver's context.`logUuid` - The UUID that uniquely identifies a data log.`timestamp` - The timestamp when a data log was first created.`tag` - The user-defined tag for the corresponding data log.`data` - The unit of data that was logged on the watch.Throws:`UnsupportedOperationException` - Thrown if data is received and this handler is not implemented.
  - 
### onFinishSession

public&nbsp;void&nbsp;onFinishSession(android.content.Context&nbsp;context, [UUID](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/UUID.html "class or interface in java.util")&nbsp;logUuid, [Long](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Long.html "class or interface in java.lang")&nbsp;timestamp, [Long](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Long.html "class or interface in java.lang")&nbsp;tag)

Called when a session has been finished on the watch and all data has been transmitted by pebble.apk
Parameters:`context` - The BroadcastReceiver's context.`logUuid` - The UUID that uniquely identifies a data log.`timestamp` - The timestamp when a data log was first created.`tag` - The user-defined tag for the corresponding data log.
  - 
### onReceive

public&nbsp;void&nbsp;onReceive(android.content.Context&nbsp;context, android.content.Intent&nbsp;intent)
Specified by:`onReceive`&nbsp;in class&nbsp;`android.content.BroadcastReceiver`


---


---

# PebbleKit.PebbleDataReceiver

Source: https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/PebbleKit.PebbleDataReceiver/

[java.lang.Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")
android.content.BroadcastReceiver 
com.getpebble.android.kit.PebbleKit.PebbleDataReceiver

Enclosing class:[PebbleKit](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/PebbleKit.md "class in com.getpebble.android.kit")
* * *

public abstract static class PebbleKit.PebbleDataReceiverextends android.content.BroadcastReceiver

A special-purpose BroadcastReceiver that makes it easy to handle 'RECEIVE' intents broadcast from pebble.apk.

- 
## Nested Class Summary

## Nested classes/interfaces inherited from class&nbsp;android.content.BroadcastReceiver
`android.content.BroadcastReceiver.PendingResult`
- 
## Constructor Summary

Constructors

Modifier

Constructor

Description

`protected `

`PebbleDataReceiver(UUID subscribedUuid)`

Instantiates a new pebble data receiver.

- 
## Method Summary

All MethodsInstance MethodsAbstract MethodsConcrete Methods

Modifier and Type

Method

Description

`void`

`onReceive(android.content.Context context, android.content.Intent intent)`

`abstract void`

`receiveData(android.content.Context context, int transactionId, PebbleDictionary data)`

Perform some work on the data received from the connected watch.

### Methods inherited from class&nbsp;android.content.BroadcastReceiver
`abortBroadcast, clearAbortBroadcast, getAbortBroadcast, getDebugUnregister, getResultCode, getResultData, getResultExtras, getSentFromPackage, getSentFromUid, goAsync, isInitialStickyBroadcast, isOrderedBroadcast, peekService, setDebugUnregister, setOrderedHint, setResult, setResultCode, setResultData, setResultExtras`

### Methods inherited from class&nbsp;java.lang.[Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")
`clone, equals, finalize, getClass, hashCode, notify, notifyAll, toString, wait, wait, wait`

- 
## Constructor Details

  - 
### PebbleDataReceiver

protected&nbsp;PebbleDataReceiver([UUID](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/UUID.html "class or interface in java.util")&nbsp;subscribedUuid)

Instantiates a new pebble data receiver.
Parameters:`subscribedUuid` - the subscribed uuid
- 
## Method Details

  - 
### receiveData

public abstract&nbsp;void&nbsp;receiveData(android.content.Context&nbsp;context, int&nbsp;transactionId, [PebbleDictionary](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/util/PebbleDictionary.md "class in com.getpebble.android.kit.util")&nbsp;data)

Perform some work on the data received from the connected watch.
Parameters:`context` - The BroadcastReceiver's context.`transactionId` - The transaction ID of the message in which the data was received. This is required when ACK/NACKing the received message.`data` - A dictionary of one-or-more key-value pairs received from the connected watch.
  - 
### onReceive

public&nbsp;void&nbsp;onReceive(android.content.Context&nbsp;context, android.content.Intent&nbsp;intent)
Specified by:`onReceive`&nbsp;in class&nbsp;`android.content.BroadcastReceiver`


---


---

# PebbleKit.PebbleNackReceiver

Source: https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/PebbleKit.PebbleNackReceiver/

[java.lang.Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")
android.content.BroadcastReceiver 
com.getpebble.android.kit.PebbleKit.PebbleNackReceiver

Enclosing class:[PebbleKit](https://developer.repebble.com/docs/pebblekit-android/com/getpebble/android/kit/PebbleKit.md "class in com.getpebble.android.kit")
* * *

public abstract static class PebbleKit.PebbleNackReceiverextends android.content.BroadcastReceiver

A special-purpose BroadcastReceiver that makes it easy to handle 'RECEIVE\_NACK' intents broadcast from pebble .apk.

- 
## Nested Class Summary

## Nested classes/interfaces inherited from class&nbsp;android.content.BroadcastReceiver
`android.content.BroadcastReceiver.PendingResult`
- 
## Constructor Summary

Constructors

Modifier

Constructor

Description

`protected `

`PebbleNackReceiver(UUID subscribedUuid)`

Instantiates a new pebble nack receiver.

- 
## Method Summary

All MethodsInstance MethodsAbstract MethodsConcrete Methods

Modifier and Type

Method

Description

`void`

`onReceive(android.content.Context context, android.content.Intent intent)`

`abstract void`

`receiveNack(android.content.Context context, int transactionId)`

Handle the NACK received from the connected watch.

### Methods inherited from class&nbsp;android.content.BroadcastReceiver
`abortBroadcast, clearAbortBroadcast, getAbortBroadcast, getDebugUnregister, getResultCode, getResultData, getResultExtras, getSentFromPackage, getSentFromUid, goAsync, isInitialStickyBroadcast, isOrderedBroadcast, peekService, setDebugUnregister, setOrderedHint, setResult, setResultCode, setResultData, setResultExtras`

### Methods inherited from class&nbsp;java.lang.[Object](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Object.html "class or interface in java.lang")
`clone, equals, finalize, getClass, hashCode, notify, notifyAll, toString, wait, wait, wait`

- 
## Constructor Details

  - 
### PebbleNackReceiver

protected&nbsp;PebbleNackReceiver([UUID](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/UUID.html "class or interface in java.util")&nbsp;subscribedUuid)

Instantiates a new pebble nack receiver.
Parameters:`subscribedUuid` - the subscribed uuid
- 
## Method Details

  - 
### receiveNack

public abstract&nbsp;void&nbsp;receiveNack(android.content.Context&nbsp;context, int&nbsp;transactionId)

Handle the NACK received from the connected watch.
Parameters:`context` - The BroadcastReceiver's context.`transactionId` - The transaction ID of the message for which the NACK was received. This indicates which message was not received.
  - 
### onReceive

public&nbsp;void&nbsp;onReceive(android.content.Context&nbsp;context, android.content.Intent&nbsp;intent)
Specified by:`onReceive`&nbsp;in class&nbsp;`android.content.BroadcastReceiver`


---


---

# NSDictionary(Pebble) Category Reference

Source: https://developer.repebble.com/docs/pebblekit-ios/Categories/NSDictionary+Pebble/

| Declared in | NSDictionary+Pebble.h |

### –&nbsp;pb\_pebbleDictionaryData:

Serializes the receiver into a Pebble dict.

`- (nullable NSData *)pb_pebbleDictionaryData:(NSError *__autoreleasing *)error`

#### Parameters
_error_Pointer to an NSError \* that will be set in case there was an error creating the dictionary. Possible error codes: PBErrorCodeDictionaryUnsupportedKeyClass PBErrorCodeDictionaryUnsupportedValueClass PBErrorCodeDictionaryUnsupportedValueClass 

#### Discussion

The receiver dictionary must comply to the following constraints:

- The keys must be instances of `NSNumber`. Their `-unsignedLongValue` return value will be used as final key.
- The values must be instances of either `NSString`, `NSData` or `NSNumber`. Use the `NSNumber (stdint)` category to specify the signedness and width of `NSNumber`.

#### See Also

- `[NSData(Pebble) pb_dictionaryFromPebbleDictionaryDataWithError:]`

#### Declared In

`NSDictionary+Pebble.h`


---


---

# PBPebbleKitLogFlag Constants Reference

Source: https://developer.repebble.com/docs/pebblekit-ios/Constants/PBPebbleKitLogFlag/

| Declared in | PBLog+Public.h |

### PBPebbleKitLogFlag

#### Definition
`typedef NS_OPTIONS(NSUInteger, PBPebbleKitLogFlag ) {    PBPebbleKitLogFlagError = ( 1 < < 0 ),    PBPebbleKitLogFlagWarning = ( 1 < < 1 ),    PBPebbleKitLogFlagInfo = ( 1 < < 2 ),    PBPebbleKitLogFlagDebug = ( 1 < < 3 ),    PBPebbleKitLogFlagVerbose = ( 1 < < 4 ), };`

#### Constants
`PBPebbleKitLogFlagError`

Declared In `PBLog+Public.h`.

`PBPebbleKitLogFlagWarning`

Declared In `PBLog+Public.h`.

`PBPebbleKitLogFlagInfo`

Declared In `PBLog+Public.h`.

`PBPebbleKitLogFlagDebug`

Declared In `PBLog+Public.h`.

`PBPebbleKitLogFlagVerbose`

Declared In `PBLog+Public.h`.


---


---

# PBPebbleKitLogLevel Constants Reference

Source: https://developer.repebble.com/docs/pebblekit-ios/Constants/PBPebbleKitLogLevel/

| Declared in | PBLog+Public.h |

### PBPebbleKitLogLevel

#### Definition
`typedef NS_ENUM(NSUInteger, PBPebbleKitLogLevel ) {    PBPebbleKitLogLevelOff = 0,    PBPebbleKitLogLevelError = ( PBPebbleKitLogFlagError ),    PBPebbleKitLogLevelWarning = ( PBPebbleKitLogLevelError | PBPebbleKitLogFlagWarning ),    PBPebbleKitLogLevelInfo = ( PBPebbleKitLogLevelWarning | PBPebbleKitLogFlagInfo ),    PBPebbleKitLogLevelDebug = ( PBPebbleKitLogLevelInfo | PBPebbleKitLogFlagDebug ),    PBPebbleKitLogLevelVerbose = ( PBPebbleKitLogLevelDebug | PBPebbleKitLogFlagVerbose ),    PBPebbleKitLogLevelAll = 0 xffffffff, };`

#### Constants
`PBPebbleKitLogLevelOff`

Declared In `PBLog+Public.h`.

`PBPebbleKitLogLevelError`

Declared In `PBLog+Public.h`.

`PBPebbleKitLogLevelWarning`

Declared In `PBLog+Public.h`.

`PBPebbleKitLogLevelInfo`

Declared In `PBLog+Public.h`.

`PBPebbleKitLogLevelDebug`

Declared In `PBLog+Public.h`.

`PBPebbleKitLogLevelVerbose`

Declared In `PBLog+Public.h`.

`PBPebbleKitLogLevelAll`

Declared In `PBLog+Public.h`.


---


---

# PebbleKit iOS Documentation

Source: https://developer.repebble.com/docs/pebblekit-ios/

> **Important: PebbleKit iOS has been discontinued.** Apple has made it increasingly difficult for third-party smartwatches to provide a competitive experience on iOS. Over the years, Apple has systematically restricted capabilities that were essential to Pebble's functionality, including the ability to reply to notifications, send messages, enable inter-app communication, and properly function when the companion app is in the background. These restrictions have made it nearly impossible to build a smartwatch experience on iOS that matches the capabilities available on Android. We encourage developers to focus on Android development where Pebble can deliver its full potential without artificial platform limitations. Learn more about Apple's restrictions and their impact on third-party wearables in [this blog post](https://ericmigi.com/blog/apple-restricts-pebble-from-being-awesome-with-iphones).

### Class References

##### [PBBitmap](https://developer.repebble.com/docs/pebblekit-ios/Classes/PBBitmap.md)

##### [PBDataLoggingService](https://developer.repebble.com/docs/pebblekit-ios/Classes/PBDataLoggingService.md)

##### [PBDataLoggingSessionMetadata](https://developer.repebble.com/docs/pebblekit-ios/Classes/PBDataLoggingSessionMetadata.md)

##### [PBFirmwareMetadata](https://developer.repebble.com/docs/pebblekit-ios/Classes/PBFirmwareMetadata.md)

##### [PBFirmwareVersion](https://developer.repebble.com/docs/pebblekit-ios/Classes/PBFirmwareVersion.md)

##### [PBPebbleCentral](https://developer.repebble.com/docs/pebblekit-ios/Classes/PBPebbleCentral.md)

##### [PBPebbleKitLogging](https://developer.repebble.com/docs/pebblekit-ios/Classes/PBPebbleKitLogging.md)

##### [PBResourceMetadata](https://developer.repebble.com/docs/pebblekit-ios/Classes/PBResourceMetadata.md)

##### [PBSemanticVersion](https://developer.repebble.com/docs/pebblekit-ios/Classes/PBSemanticVersion.md)

##### [PBSportsUpdate](https://developer.repebble.com/docs/pebblekit-ios/Classes/PBSportsUpdate.md)

##### [PBVersionInfo](https://developer.repebble.com/docs/pebblekit-ios/Classes/PBVersionInfo.md)

##### [PBWatch](https://developer.repebble.com/docs/pebblekit-ios/Classes/PBWatch.md)

### Protocol References

##### [PBDataLoggingServiceDelegate](https://developer.repebble.com/docs/pebblekit-ios/Protocols/PBDataLoggingServiceDelegate.md)

##### [PBPebbleCentralDelegate](https://developer.repebble.com/docs/pebblekit-ios/Protocols/PBPebbleCentralDelegate.md)

##### [PBWatchDelegate](https://developer.repebble.com/docs/pebblekit-ios/Protocols/PBWatchDelegate.md)

### Constant References

##### [FirmwareMetadataPlatform](https://developer.repebble.com/docs/pebblekit-ios/Constants/FirmwareMetadataPlatform.md)

##### [GolfAppCommand](https://developer.repebble.com/docs/pebblekit-ios/Constants/GolfAppCommand.md)

##### [PBDataLoggingType](https://developer.repebble.com/docs/pebblekit-ios/Constants/PBDataLoggingType.md)

##### [PBErrorCode](https://developer.repebble.com/docs/pebblekit-ios/Constants/PBErrorCode.md)

##### [PBPebbleKitLogFlag](https://developer.repebble.com/docs/pebblekit-ios/Constants/PBPebbleKitLogFlag.md)

##### [PBPebbleKitLogLevel](https://developer.repebble.com/docs/pebblekit-ios/Constants/PBPebbleKitLogLevel.md)

##### [PBRemoteProtocolCapabilitiesFlags](https://developer.repebble.com/docs/pebblekit-ios/Constants/PBRemoteProtocolCapabilitiesFlags.md)

##### [PBUnitSystem](https://developer.repebble.com/docs/pebblekit-ios/Constants/PBUnitSystem.md)

##### [SportsAppActivityState](https://developer.repebble.com/docs/pebblekit-ios/Constants/SportsAppActivityState.md)

### Category References

##### [NSData(Pebble)](https://developer.repebble.com/docs/pebblekit-ios/Categories/NSData%2BPebble/)

##### [NSDictionary(Pebble)](https://developer.repebble.com/docs/pebblekit-ios/Categories/NSDictionary%2BPebble/)

##### [NSError(Pebble)](https://developer.repebble.com/docs/pebblekit-ios/Categories/NSError%2BPebble/)

##### [NSNumber(PBStandardIntegerExtensions)](https://developer.repebble.com/docs/pebblekit-ios/Categories/NSNumber%2BPBStandardIntegerExtensions/)


---


---

# PebbleKit iOS Hierarchy

Source: https://developer.repebble.com/docs/pebblekit-ios/hierarchy/

## Class Hierarchy

- NSObject 
  - [PBBitmap](Classes/PBBitmap/)
  - [PBDataLoggingService](Classes/PBDataLoggingService/)
  - [PBDataLoggingSessionMetadata](Classes/PBDataLoggingSessionMetadata/)
  - [PBFirmwareMetadata](Classes/PBFirmwareMetadata/)
  - [PBPebbleCentral](Classes/PBPebbleCentral/)
  - [PBPebbleKitLogging](Classes/PBPebbleKitLogging/)
  - [PBResourceMetadata](Classes/PBResourceMetadata/)
  - [PBSemanticVersion](Classes/PBSemanticVersion/)
    - [PBFirmwareVersion](Classes/PBFirmwareVersion/)
  - [PBSportsUpdate](Classes/PBSportsUpdate/)
  - [PBVersionInfo](Classes/PBVersionInfo/)
  - [PBWatch](Classes/PBWatch/)

## Protocol References

- [PBDataLoggingServiceDelegate](Protocols/PBDataLoggingServiceDelegate/)
- [PBPebbleCentralDelegate](Protocols/PBPebbleCentralDelegate/)
- [PBWatchDelegate](Protocols/PBWatchDelegate/)

## Constant References

- [FirmwareMetadataPlatform](Constants/FirmwareMetadataPlatform/)
- [GolfAppCommand](Constants/GolfAppCommand/)
- [PBDataLoggingType](Constants/PBDataLoggingType/)
- [PBErrorCode](Constants/PBErrorCode/)
- [PBPebbleKitLogFlag](Constants/PBPebbleKitLogFlag/)
- [PBPebbleKitLogLevel](Constants/PBPebbleKitLogLevel/)
- [PBRemoteProtocolCapabilitiesFlags](Constants/PBRemoteProtocolCapabilitiesFlags/)
- [PBUnitSystem](Constants/PBUnitSystem/)
- [SportsAppActivityState](Constants/SportsAppActivityState/)

## Category References

- [NSData(Pebble)](Categories/NSData%2BPebble/)
- [NSDictionary(Pebble)](Categories/NSDictionary%2BPebble/)
- [NSError(Pebble)](Categories/NSError%2BPebble/)
- [NSNumber(PBStandardIntegerExtensions)](Categories/NSNumber%2BPBStandardIntegerExtensions/)


---


---

# PebbleKit iOS Reference

Source: https://developer.repebble.com/docs/pebblekit-ios/index/

## Class References

- [PBBitmap](Classes/PBBitmap/)
- [PBDataLoggingService](Classes/PBDataLoggingService/)
- [PBDataLoggingSessionMetadata](Classes/PBDataLoggingSessionMetadata/)
- [PBFirmwareMetadata](Classes/PBFirmwareMetadata/)
- [PBFirmwareVersion](Classes/PBFirmwareVersion/)
- [PBPebbleCentral](Classes/PBPebbleCentral/)
- [PBPebbleKitLogging](Classes/PBPebbleKitLogging/)
- [PBResourceMetadata](Classes/PBResourceMetadata/)
- [PBSemanticVersion](Classes/PBSemanticVersion/)
- [PBSportsUpdate](Classes/PBSportsUpdate/)
- [PBVersionInfo](Classes/PBVersionInfo/)
- [PBWatch](Classes/PBWatch/)

## Protocol References

- [PBDataLoggingServiceDelegate](Protocols/PBDataLoggingServiceDelegate/)
- [PBPebbleCentralDelegate](Protocols/PBPebbleCentralDelegate/)
- [PBWatchDelegate](Protocols/PBWatchDelegate/)

## Constant References

- [FirmwareMetadataPlatform](Constants/FirmwareMetadataPlatform/)
- [GolfAppCommand](Constants/GolfAppCommand/)
- [PBDataLoggingType](Constants/PBDataLoggingType/)
- [PBErrorCode](Constants/PBErrorCode/)
- [PBPebbleKitLogFlag](Constants/PBPebbleKitLogFlag/)
- [PBPebbleKitLogLevel](Constants/PBPebbleKitLogLevel/)
- [PBRemoteProtocolCapabilitiesFlags](Constants/PBRemoteProtocolCapabilitiesFlags/)
- [PBUnitSystem](Constants/PBUnitSystem/)
- [SportsAppActivityState](Constants/SportsAppActivityState/)

## Category References

- [NSData(Pebble)](Categories/NSData%2BPebble/)
- [NSDictionary(Pebble)](Categories/NSDictionary%2BPebble/)
- [NSError(Pebble)](Categories/NSError%2BPebble/)
- [NSNumber(PBStandardIntegerExtensions)](Categories/NSNumber%2BPBStandardIntegerExtensions/)


---


---

# Hardware spinlock

Source: https://developer.repebble.com/pebbleos/docs/drivers/hwspinlock/

A hardware spinlock serializes processors that share registers or memory, where an interrupt lock only serializes the code of one. A consumer takes its lock from a devicetree `hwlocks` entry and holds it, with interrupts locked, around the accesses it shares. Without an entry, taking it only locks interrupts. Locks work before their controller is initialized, as for the pins of an early console.

| 

 | 

 |
| --- | --- |
| 

Directory

 | 

`drivers/hwspinlock`

 |
| 

Header

 | 

`pbl/drivers/hwspinlock.h`

 |
| 

Kconfig

 | 

`CONFIG_HWSPINLOCK`, selected by the drivers and code that use it

 |
| 

API

 | 

[API reference](https://developer.repebble.com/pebbleos/apidoc/d7/d31/group __drivers__ hwspinlock.html)

 |

A holder keeps a lock for a few register accesses. A processor waiting for longer than `CONFIG_HWSPINLOCK_TIMEOUT_US` gives up with `-ETIMEDOUT`: the holder stopped with it.

## Drivers

| 

Driver

 | 

Compatible

 | 

Kconfig

 |
| --- | --- | --- |
| 

STM32H7 hardware semaphores

 | 

`st,stm32-hwspinlock`

 | 

`CONFIG_HWSPINLOCK_STM32_HSEM`

 |

## Users

| 

Driver

 | 

Shares

 |
| --- | --- |
| 

STM32 pin controller and GPIO

 | 

Port registers, between the cores of an STM32H747

 |
| 

STM32 GPIO and RTC

 | 

EXTI triggers and their routing in the SYSCFG, between the cores of an STM32H747

 |

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/drivers/hwspinlock.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/drivers/hwspinlock.md).


---


---

# Memory and storage

Source: https://developer.repebble.com/pebbleos/docs/drivers/memory/

Flash, RAM outside the SoC and small non-volatile memories.

- [Flash](https://developer.repebble.com/pebbleos/docs/drivers/flash.md)
- [RAM](https://developer.repebble.com/pebbleos/docs/drivers/ram.md)
- [Non-volatile memory](https://developer.repebble.com/pebbleos/docs/drivers/nvmem.md)
- [OTP](https://developer.repebble.com/pebbleos/docs/drivers/otp.md)

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/drivers/memory.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/drivers/memory.md).


---


---

# Pin control

Source: https://developer.repebble.com/pebbleos/docs/drivers/pinctrl/

A pin controller routes peripheral signals to pins and sets their pad options. A consumer selects its default state, from the board, before using its peripheral, and its sleep state, if any, after powering it down.

| 

 | 

 |
| --- | --- |
| 

Directory

 | 

`drivers/pinctrl`

 |
| 

Header

 | 

`pbl/drivers/pinctrl.h`

 |
| 

Kconfig

 | 

`CONFIG_PINCTRL`, selected by the drivers and code that use it

 |
| 

API

 | 

[API reference](https://developer.repebble.com/pebbleos/apidoc/d9/dc2/group __drivers__ pinctrl.html)

 |

## Drivers

| 

Driver

 | 

Compatible

 | 

Kconfig

 |
| --- | --- | --- |
| 

SiFli SF32LB52 pin controller

 | 

`sifli,sf32lb52-pinctrl`

 | 

`CONFIG_PINCTRL_SF32LB52`

 |
| 

SiFli SF32LB57 pin controller

 | 

`sifli,sf32lb57-pinctrl`

 | 

`CONFIG_PINCTRL_SF32LB57`

 |
| 

ST STM32 pin controller

 | 

`st,stm32h743-pinctrl`

 | 

`CONFIG_PINCTRL_STM32`

 |

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/drivers/pinctrl.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/drivers/pinctrl.md).


---


---

# System timer

Source: https://developer.repebble.com/pebbleos/docs/drivers/timer/

The system timer drives the kernel’s notion of time: a clock source, a free-running counter the kernel reads, and a clock event device, which interrupts after a given number of cycles for the next tick or timeout. One device may provide both, and both keep running in every idle state. The SoC selects the drivers of its timers.

| 

 | 

 |
| --- | --- |
| 

Directory

 | 

`drivers/timer`

 |
| 

Header

 | 

`pbl/drivers/timer.h`

 |
| 

API

 | 

[API reference](https://developer.repebble.com/pebbleos/apidoc/d3/de3/group __drivers__ timer.html)

 |

## Drivers

| 

Driver

 | 

Compatible

 | 

Kconfig

 |
| --- | --- | --- |
| 

Arm SysTick

 | 

—

 | 

`CONFIG_TIMER_ARM_SYSTICK`

 |
| 

QEMU

 | 

—

 | 

`CONFIG_TIMER_QEMU`

 |
| 

Nordic nRF5 RTC

 | 

—

 | 

`CONFIG_TIMER_NRF5_RTC`

 |
| 

SiFli SF32LB LPTIM

 | 

—

 | 

`CONFIG_TIMER_SF32LB_LPTIM`

 |
| 

ST STM32 LPTIM

 | 

—

 | 

`CONFIG_TIMER_STM32_LPTIM`

 |
| 

POSIX

 | 

—

 | 

`CONFIG_TIMER_POSIX`

 |

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/drivers/timer.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/drivers/timer.md).


---


---

# CAN: Echoed pings

Source: https://developer.repebble.com/pebbleos/docs/samples/drivers/can/

This sample joins the board’s CAN bus at 500 kbit/s and sends ten pings, 0x100 frames carrying a counter, each waiting for another node to acknowledge it. Received frames are queued by the receive callback, which runs in the controller’s interrupt, and an acceptance filter only lets in 0x101 frames: the main thread waits for each ping to come back as one, and prints how long it took. At the end it prints the error counters and stops the controller.

The board needs a transceiver on its CAN pins and another node on the bus, terminated at both ends. `echo.py` makes a host with a CAN adapter that node: it sends each ping back as 0x101. It needs [python-can](https://python-can.readthedocs.io), with the interface and channel of the adapter:

```
pip install python-can
samples/drivers/can/echo.py --interface socketcan --channel can0
```

Without another node, the first ping is never acknowledged, and the sample says so.

Warning

Some boards may suffer from this problem: while the board resets or powers up, its CAN TX pin is low or floating, and the transceiver drives the bus dominant. The other node then stays in error warning, and some host drivers drop the frames it receives, so `echo.py` sees no pings. A pull-up on TX fixes it.

Run:

`pbl samples samples/drivers/can`

Boards:

every board

## Sources

src/main.c

```
#include \<errno.h\>#include \<stdint.h\>#include \<stdio.h\>#include \<pbl/drivers/can.h\>#include \<pbl/kernel/delay.h\>#include \<pbl/kernel/msgq.h\>#include \<pbl/kernel/time.h\>#define BITRATE 500000U#define PING\_ID 0x100U#define ECHO\_ID 0x101U#define PINGS 10U#define ECHO\_MS 100U#define PERIOD\_MS 100Ustatic PBL\_MSGQ\_DEFINE(s\_rx\_q, sizeof(struct pbl\_can\_frame), 4);/\* Called from the controller interrupt: only queue the frame. \*/static void prv\_rx(const struct pbl\_can \*can, const struct pbl\_can\_frame \*frame, void \*arg) {(void)pbl\_msgq\_put(&s\_rx\_q, frame, PBL\_NO\_WAIT);}/\* Wait for the echo of ping @p seq, skipping other frames. \*/static int prv\_wait\_echo(uint32\_t seq) {uint64\_t end = pbl\_uptime\_ms() + ECHO\_MS;struct pbl\_can\_frame frame;for (uint64\_t now = pbl\_uptime\_ms(); now \< end; now = pbl\_uptime\_ms()) {if (pbl\_msgq\_get(&s\_rx\_q, &frame, PBL\_MSEC((uint32\_t)(end - now))) != 0) {break;}if (frame.id == ECHO\_ID && frame.len == 4U && frame.data32[0] == seq) {return 0;}}return -ETIMEDOUT;}int main(void) {const struct pbl\_can\_config cfg = {.bitrate = BITRATE};const struct pbl\_can\_filter filter = {.id = ECHO\_ID, .mask = PBL\_CAN\_STD\_ID\_MASK};struct pbl\_can\_frame ping = {.id = PING\_ID, .len = 4U};struct pbl\_can\_err\_cnt cnt;enum pbl\_can\_bus\_state state;unsigned int echoed = 0U;int ret;ret = pbl\_can\_configure(CAN\_BUS, &cfg);if (ret \>= 0) {ret = pbl\_can\_add\_filter(CAN\_BUS, &filter);}if (ret \< 0) {fprintf(stderr, "can: configuration failed (%d)\n", ret);return ret;}pbl\_can\_set\_rx\_callback(CAN\_BUS, prv\_rx, nullptr);ret = pbl\_can\_start(CAN\_BUS);if (ret != 0) {fprintf(stderr, "can: start failed (%d)\n", ret);return ret;}printf("can: %u bit/s\n", BITRATE);for (uint32\_t seq = 0U; seq \< PINGS; seq++) {uint64\_t start = pbl\_uptime\_ms();/\* Without a callback, wait for the frame to go: another node has to acknowledge it. \*/ping.data32[0] = seq;ret = pbl\_can\_send(CAN\_BUS, &ping, PBL\_MSEC(ECHO\_MS), nullptr, nullptr);if (ret != 0) {fprintf(stderr, "can: ping %u not sent (%d), no other node on the bus?\n", (unsigned int)seq,ret);break;}if (prv\_wait\_echo(seq) == 0) {printf("can: echo %u in %u ms\n", (unsigned int)seq, (unsigned int)(pbl\_uptime\_ms() - start));echoed++;} else {printf("can: no echo %u\n", (unsigned int)seq);}pbl\_sleep\_ms(PERIOD\_MS);}(void)pbl\_can\_get\_state(CAN\_BUS, &state, &cnt);printf("can: %u of %u echoed, tx errors %u, rx errors %u\n", echoed, PINGS, cnt.tx, cnt.rx);(void)pbl\_can\_stop(CAN\_BUS);printf("Sample done\n");return 0;}
```

echo.py

```
#!/usr/bin/env python3# SPDX-FileCopyrightText: 2026 Core Devices LLC# SPDX-License-Identifier: Apache-2.0"""Echo the pings of the CAN sample: each 0x100 frame back as 0x101.Needs python-can and a CAN adapter it supports, e.g.: pip install python-can ./echo.py --interface socketcan --channel can0 ./echo.py --interface pcan --channel PCAN\_USBBUS1"""import argparseimport canPING\_ID=0x100ECHO\_ID=0x101def main():parser=argparse.ArgumentParser(description=\_\_doc\_\_.splitlines()[0])parser.add\_argument("--interface",required=True,help="python-can interface")parser.add\_argument("--channel",required=True,help="adapter channel")parser.add\_argument("--bitrate",type=int,default=500000,help="bit rate (default: 500000)")args=parser.parse\_args()withcan.Bus(interface=args.interface,channel=args.channel,bitrate=args.bitrate)asbus:print(f"echoing 0x{PING\_ID:03x} as 0x{ECHO\_ID:03x}, Ctrl-C to stop",flush=True)try:formsginbus:if(msg.arbitration\_id!=PING\_IDormsg.is\_extended\_idormsg.is\_remote\_frame):continuebus.send(can.Message(arbitration\_id=ECHO\_ID,data=msg.data,is\_extended\_id=False))print(f"echoed {msg.data.hex()}",flush=True)exceptKeyboardInterrupt:passif\_\_name\_\_=="\_\_main\_\_":main()
```

## Output

```
can: 500000 bit/s
can: echo 0 in \d+ ms
can: echo 1 in \d+ ms
can: echo 2 in \d+ ms
can: echo 3 in \d+ ms
can: echo 4 in \d+ ms
can: echo 5 in \d+ ms
can: echo 6 in \d+ ms
can: echo 7 in \d+ ms
can: echo 8 in \d+ ms
can: echo 9 in \d+ ms
can: 10 of 10 echoed, tx errors \d+, rx errors \d+
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/drivers/can.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/drivers/can.md).


---


---

# Kernel: Timers

Source: https://developer.repebble.com/pebbleos/docs/samples/kernel/timer/

This sample starts a timer that repeats five times by starting itself again from its callback, which wakes `main()` with a semaphore when done. It then starts one, reads how long it has left, and stops it.

The callback runs in the tick interrupt, so it only counts and signals. Work that has to block belongs in [delayed work](https://developer.repebble.com/pebbleos/docs/samples/kernel/delayed_work.md), which runs on a thread.

Run:

`pbl samples samples/kernel/timer`

Boards:

every board

## Sources

src/main.c

```
#include \<inttypes.h\>#include \<stdio.h\>#include \<pbl/kernel/delay.h\>#include \<pbl/kernel/sem.h\>#include \<pbl/kernel/time.h\>#include \<pbl/kernel/timer.h\>#include \<pbl/util/misc.h\>#define BLINKS 5#define BLINK\_PERIOD\_MS 20/\* A timer lives in the object it acts on, which its callback gets back. \*/struct blinker {struct pbl\_timer timer;struct pbl\_sem done;unsigned int blinks;uint64\_t last\_ms;};/\* Callbacks run in the tick interrupt: keep them short, and never block. \*/static void prv\_blink(struct pbl\_timer \*timer) {struct blinker \*blinker = PBL\_CONTAINER\_OF(timer, struct blinker, timer);blinker-\>blinks++;blinker-\>last\_ms = pbl\_uptime\_ms();/\* Timers are one-shot: one that repeats starts itself again. \*/if (blinker-\>blinks \< BLINKS) {pbl\_timer\_start(timer, PBL\_MSEC(BLINK\_PERIOD\_MS));} else {pbl\_sem\_give(&blinker-\>done);}}static struct blinker s\_blinker = {.timer = PBL\_TIMER\_INITIALIZER(prv\_blink),.done = PBL\_SEM\_INITIALIZER(0, 1),};int main(void) {uint64\_t start\_ms = pbl\_uptime\_ms();int ret;pbl\_timer\_start(&s\_blinker.timer, PBL\_MSEC(BLINK\_PERIOD\_MS));ret = pbl\_sem\_take(&s\_blinker.done, PBL\_SEC(1));if (ret != 0) {fprintf(stderr, "main: timer did not expire (%d)\n", ret);return ret;}printf("main: %u blinks, the last one %s %u ms after the start\n", s\_blinker.blinks,s\_blinker.last\_ms - start\_ms \>= BLINKS \* BLINK\_PERIOD\_MS ? "at least" : "less than",BLINKS \* BLINK\_PERIOD\_MS);s\_blinker.blinks = 0;pbl\_timer\_start(&s\_blinker.timer, PBL\_SEC(10));pbl\_sleep\_ms(10);printf("main: started for 10 s, active: %s, more than 5 s left: %s\n",pbl\_timer\_is\_active(&s\_blinker.timer) ? "yes" : "no",pbl\_ticks\_to\_ms(pbl\_timer\_remaining(&s\_blinker.timer)) \> 5000 ? "yes" : "no");pbl\_timer\_stop(&s\_blinker.timer);printf("main: stopped, active: %s\n", pbl\_timer\_is\_active(&s\_blinker.timer) ? "yes" : "no");pbl\_sleep\_ms(20);printf("main: stopped before it expired, %u blinks since\n", s\_blinker.blinks);printf("Sample done\n");return 0;}
```

## Output

```
main: 5 blinks, the last one at least 100 ms after the start
main: started for 10 s, active: yes, more than 5 s left: yes
main: stopped, active: no
main: stopped before it expired, 0 blinks since
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/kernel/timer.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/kernel/timer.md).


---


---

# Rust: Sleeping barber

Source: https://developer.repebble.com/pebbleos/docs/samples/rust/kernel/classic/sleeping_barber/

The [sleeping barber sample](https://developer.repebble.com/pebbleos/docs/samples/kernel/classic/sleeping_barber.md) written in [Rust](https://developer.repebble.com/pebbleos/docs/development/build_system/rust.md), on the `pebbleos` crate.

The shop’s counts are in one `Mutex`; `Thread::state()` tells the barber is asleep.

Run:

`pbl samples samples/rust/kernel/classic/sleeping_barber`

Boards:

every board

## Sources

src/lib.rs

```
#![no\_std]use core::time::Duration;use pebbleos::sync::{Mutex, Semaphore};use pebbleos::thread::{self, Priority, State, Thread};use pebbleos::time::{self, Timeout};use pebbleos::{Result, println};const NUM\_CHAIRS: u32 = 3;const NUM\_CUSTOMERS: usize = 5;// Customers run above the barber, so all of them arrive before the first// haircut starts.const CUSTOMER\_PRIO: Priority = Priority::MAIN.lower(1);const BARBER\_PRIO: Priority = Priority::MAIN.lower(2);struct Shop {waiting: u32,haircuts: u32,turned\_away: u32,}// Counts the customers waiting, which is what the barber sleeps on.static CUSTOMERS\_WAITING: Semaphore = Semaphore::new(0, NUM\_CHAIRS);// Given by the barber when they are ready for the next one.static BARBER\_CHAIR: Semaphore = Semaphore::new(0, 1);static SHOP: Mutex\<Shop\> = Mutex::new(Shop {waiting: 0,haircuts: 0,turned\_away: 0,});static BARBER: Thread = Thread::new();static CUSTOMERS: [Thread; NUM\_CUSTOMERS] = [const { Thread::new() }; NUM\_CUSTOMERS];fn barber() {loop {// Asleep until a customer sits down in the waiting room.let \_ = CUSTOMERS\_WAITING.take(Timeout::FOREVER);SHOP.lock().waiting -= 1;BARBER\_CHAIR.give();thread::sleep(Duration::from\_millis(20));SHOP.lock().haircuts += 1;}}fn customer(id: usize) {// Looking for a chair and taking it is one step, or two customers could// take the last one.let seated = {let mut shop = SHOP.lock();let seated = shop.waiting \< NUM\_CHAIRS;if seated {shop.waiting += 1;} else {shop.turned\_away += 1;}seated};if !seated {println!("customer {id}: no free chair, leaves");return;}CUSTOMERS\_WAITING.give();let \_ = BARBER\_CHAIR.take(Timeout::FOREVER);println!("customer {id}: in the barber chair");}#[pebbleos::main]fn main() -\> Result\<()\> {BARBER.spawn(c"barber", BARBER\_PRIO, barber)?;thread::sleep(Duration::from\_millis(10));println!("shop: empty, barber asleep: {}",yes\_no(BARBER.state() == State::Blocked));println!("shop: {NUM\_CUSTOMERS} customers arrive at once, for {NUM\_CHAIRS} chairs");for (id, t) in CUSTOMERS.iter().enumerate() {t.spawn(c"customer", CUSTOMER\_PRIO, move || customer(id))?;}time::poll(Duration::from\_millis(5), Duration::from\_secs(1), || {let shop = SHOP.lock();shop.haircuts + shop.turned\_away == NUM\_CUSTOMERS as u32})?;thread::sleep(Duration::from\_millis(10));let shop = SHOP.lock();println!("shop: {} haircuts, {} customers turned away",shop.haircuts, shop.turned\_away);drop(shop);println!("shop: empty, barber asleep: {}",yes\_no(BARBER.state() == State::Blocked));println!("Sample done");Ok(())}fn yes\_no(b: bool) -\> &'static str {if b { "yes" } else { "no" }}
```

## Output

```
shop: empty, barber asleep: yes
shop: 5 customers arrive at once, for 3 chairs
customer \d: no free chair, leaves
customer \d: no free chair, leaves
customer \d: in the barber chair
customer \d: in the barber chair
customer \d: in the barber chair
shop: 3 haircuts, 2 customers turned away
shop: empty, barber asleep: yes
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/rust/kernel/classic/sleeping\_barber.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/rust/kernel/classic/sleeping_barber.md).


---


---

# Rust: Timers

Source: https://developer.repebble.com/pebbleos/docs/samples/rust/kernel/timer/

The [timer sample](https://developer.repebble.com/pebbleos/docs/samples/kernel/timer.md) written in [Rust](https://developer.repebble.com/pebbleos/docs/development/build_system/rust.md), on the `pebbleos` crate.

`Timer<T>` holds the data its function gets, in place of the C structure that embeds the timer; what the interrupt and `main()` share is atomic.

Run:

`pbl samples samples/rust/kernel/timer`

Boards:

every board

## Sources

src/lib.rs

```
#![no\_std]use core::sync::atomic::{AtomicU32, Ordering};use core::time::Duration;use pebbleos::sync::Semaphore;use pebbleos::thread;use pebbleos::time::Instant;use pebbleos::timer::Timer;use pebbleos::{Result, println};const BLINKS: u32 = 5;const BLINK\_PERIOD: Duration = Duration::from\_millis(20);// What the timer acts on, which its function gets through it.struct Blinker {done: Semaphore,blinks: AtomicU32,last\_ms: AtomicU32,}static BLINKER: Timer\<Blinker\> = Timer::new(blink,Blinker {done: Semaphore::new(0, 1),blinks: AtomicU32::new(0),last\_ms: AtomicU32::new(0),},);// Runs in the tick interrupt: keep it short, and never block.fn blink(timer: &'static Timer\<Blinker\>) {let blinks = timer.blinks.fetch\_add(1, Ordering::Relaxed) + 1;timer.last\_ms.store(Instant::now().as\_millis() as u32, Ordering::Relaxed);// Timers are one-shot: one that repeats starts itself again.if blinks \< BLINKS {timer.start(BLINK\_PERIOD);} else {timer.done.give();}}#[pebbleos::main]fn main() -\> Result\<()\> {let start\_ms = Instant::now().as\_millis() as u32;BLINKER.start(BLINK\_PERIOD);BLINKER.done.take(Duration::from\_secs(1))?;let elapsed = BLINKER.last\_ms.load(Ordering::Relaxed) - start\_ms;println!("main: {} blinks, the last one {} {} ms after the start",BLINKER.blinks.load(Ordering::Relaxed),if elapsed \>= BLINKS \* 20 {"at least"} else {"less than"},BLINKS \* 20);BLINKER.blinks.store(0, Ordering::Relaxed);BLINKER.start(Duration::from\_secs(10));thread::sleep(Duration::from\_millis(10));println!("main: started for 10 s, active: {}, more than 5 s left: {}",yes\_no(BLINKER.is\_active()),yes\_no(BLINKER.remaining() \> Duration::from\_secs(5)));BLINKER.stop();println!("main: stopped, active: {}", yes\_no(BLINKER.is\_active()));thread::sleep(Duration::from\_millis(20));println!("main: stopped before it expired, {} blinks since",BLINKER.blinks.load(Ordering::Relaxed));println!("Sample done");Ok(())}fn yes\_no(b: bool) -\> &'static str {if b { "yes" } else { "no" }}
```

## Output

```
main: 5 blinks, the last one at least 100 ms after the start
main: started for 10 s, active: yes, more than 5 s left: yes
main: stopped, active: no
main: stopped before it expired, 0 blinks since
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/rust/kernel/timer.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/rust/kernel/timer.md).


---


---

# Synchronization: Sleeping barber

Source: https://developer.repebble.com/pebbleos/docs/samples/kernel/classic/sleeping_barber/

This sample has a barber who sleeps on a semaphore until a customer arrives, and a waiting room of three chairs. Five customers arrive at once: three sit down, two find no chair and leave.

It is the shape of a server with a bounded backlog: looking for a free chair and taking it happen under one lock, and a caller that finds none is turned away instead of waiting. Which two leave depends on the order the kernel runs the customers in, which have the same priority.

Run:

`pbl samples samples/kernel/classic/sleeping_barber`

Boards:

every board

## Sources

src/main.c

```
#include \<stdio.h\>#include \<pbl/kernel/delay.h\>#include \<pbl/kernel/mutex.h\>#include \<pbl/kernel/sem.h\>#include \<pbl/kernel/thread.h\>#define NUM\_CHAIRS 3#define NUM\_CUSTOMERS 5/\* Customers run above the barber, so all of them arrive before the first haircut starts. \*/#define CUSTOMER\_PRIO (CONFIG\_KERNEL\_MAIN\_THREAD\_PRIO - 1)#define BARBER\_PRIO (CONFIG\_KERNEL\_MAIN\_THREAD\_PRIO - 2)struct customer {unsigned int id;struct pbl\_thread thread;};/\* Counts the customers waiting, which is what the barber sleeps on. \*/static PBL\_SEM\_DEFINE(s\_customers, 0, NUM\_CHAIRS);/\* Given by the barber when he is ready for the next one. \*/static PBL\_SEM\_DEFINE(s\_barber\_chair, 0, 1);static PBL\_MUTEX\_DEFINE(s\_shop\_lock);static unsigned int s\_waiting;static unsigned int s\_haircuts;static unsigned int s\_turned\_away;static struct customer s\_customers\_list[NUM\_CUSTOMERS];static struct pbl\_thread s\_barber;PBL\_THREAD\_STACK\_DEFINE(s\_barber\_stack, 1024);PBL\_THREAD\_STACK\_DEFINE(s\_stack\_0, 1024);PBL\_THREAD\_STACK\_DEFINE(s\_stack\_1, 1024);PBL\_THREAD\_STACK\_DEFINE(s\_stack\_2, 1024);PBL\_THREAD\_STACK\_DEFINE(s\_stack\_3, 1024);PBL\_THREAD\_STACK\_DEFINE(s\_stack\_4, 1024);static void prv\_barber(void \*arg) {for (;;) {/\* Asleep until a customer sits down in the waiting room. \*/pbl\_sem\_take(&s\_customers, PBL\_FOREVER);pbl\_mutex\_lock(&s\_shop\_lock, PBL\_FOREVER);s\_waiting--;pbl\_mutex\_unlock(&s\_shop\_lock);pbl\_sem\_give(&s\_barber\_chair);pbl\_sleep\_ms(20);pbl\_mutex\_lock(&s\_shop\_lock, PBL\_FOREVER);s\_haircuts++;pbl\_mutex\_unlock(&s\_shop\_lock);}}static void prv\_customer(void \*arg) {const struct customer \*customer = arg;bool seated;/\* Looking for a chair and taking it is one step, or two customers could take the last one. \*/pbl\_mutex\_lock(&s\_shop\_lock, PBL\_FOREVER);seated = s\_waiting \< NUM\_CHAIRS;if (seated) {s\_waiting++;} else {s\_turned\_away++;}pbl\_mutex\_unlock(&s\_shop\_lock);if (!seated) {printf("customer %u: no free chair, leaves\n", customer-\>id);return;}pbl\_sem\_give(&s\_customers);pbl\_sem\_take(&s\_barber\_chair, PBL\_FOREVER);printf("customer %u: in the barber chair\n", customer-\>id);}static void prv\_start(struct pbl\_thread \*t, const char \*name, pbl\_thread\_entry\_t entry, void \*arg,pbl\_prio\_t prio, void \*stack) {const struct pbl\_thread\_attr attr = {.name = name,.entry = entry,.arg = arg,.prio = prio,.privileged = true,.stack = stack,.stack\_size = sizeof(s\_barber\_stack),};pbl\_thread\_create(t, &attr);}int main(void) {void \*const stacks[NUM\_CUSTOMERS] = {s\_stack\_0, s\_stack\_1, s\_stack\_2, s\_stack\_3, s\_stack\_4};int ret;prv\_start(&s\_barber, "barber", prv\_barber, NULL, BARBER\_PRIO, s\_barber\_stack);pbl\_sleep\_ms(10);printf("shop: empty, barber asleep: %s\n",pbl\_thread\_state(&s\_barber) == PBL\_THREAD\_BLOCKED ? "yes" : "no");printf("shop: %u customers arrive at once, for %u chairs\n", NUM\_CUSTOMERS, NUM\_CHAIRS);for (unsigned int i = 0; i \< NUM\_CUSTOMERS; i++) {s\_customers\_list[i].id = i;prv\_start(&s\_customers\_list[i].thread, "customer", prv\_customer, &s\_customers\_list[i],CUSTOMER\_PRIO, stacks[i]);}ret = PBL\_POLL\_SLEEP\_MS(s\_haircuts + s\_turned\_away == NUM\_CUSTOMERS, 5, 1000);if (ret != 0) {fprintf(stderr, "shop: customers still waiting (%d)\n", ret);return ret;}pbl\_sleep\_ms(10);printf("shop: %u haircuts, %u customers turned away\n", s\_haircuts, s\_turned\_away);printf("shop: empty, barber asleep: %s\n",pbl\_thread\_state(&s\_barber) == PBL\_THREAD\_BLOCKED ? "yes" : "no");printf("Sample done\n");return 0;}
```

## Output

```
shop: empty, barber asleep: yes
shop: 5 customers arrive at once, for 3 chairs
customer \d: no free chair, leaves
customer \d: no free chair, leaves
customer \d: in the barber chair
customer \d: in the barber chair
customer \d: in the barber chair
shop: 3 haircuts, 2 customers turned away
shop: empty, barber asleep: yes
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/kernel/classic/sleeping\_barber.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/kernel/classic/sleeping_barber.md).


---


---

# USB: Remote wakeup

Source: https://developer.repebble.com/pebbleos/docs/samples/subsys/usb/remote_wakeup/

This sample follows the state of the USB bus for a minute, printing each change: connected, reset, suspended, resumed. When the host has kept the bus suspended for 5 s, it wakes the host up with `pbl_usbd_wakeup()`. The device advertises remote wakeup with `CONFIG_USB_DEVICE_REMOTE_WAKEUP`, and has a serial port for the host to drive, as [USB: Serial port echo](https://developer.repebble.com/pebbleos/docs/samples/subsys/usb/cdc_acm.md).

Connect the board’s USB device port to a computer, then let the computer suspend the bus, as it does when it goes to sleep. A host only allows remote wakeup on the bus it suspends: without that, `pbl_usbd_wakeup()` returns `-EACCES`.

Run:

`pbl samples samples/subsys/usb/remote_wakeup`

Boards:

every board

## Sources

src/main.c

```
#include \<stdbool.h\>#include \<stdint.h\>#include \<stdio.h\>#include \<pbl/kernel/msgq.h\>#include \<pbl/kernel/time.h\>#include \<pbl/usb/usbd.h\>#define RUN\_S 60#define WAKE\_AFTER\_MS 5000Ustatic const char \*const s\_names[] = {[PBL\_USBD\_EVENT\_CONNECTED] = "connected", [PBL\_USBD\_EVENT\_DISCONNECTED] = "disconnected",[PBL\_USBD\_EVENT\_RESET] = "reset",[PBL\_USBD\_EVENT\_SUSPENDED] = "suspended",[PBL\_USBD\_EVENT\_RESUMED] = "resumed",};/\* The listener runs in the controller's interrupt: it queues, the main thread reports. \*/static PBL\_MSGQ\_DEFINE(s\_events, sizeof(uint8\_t), 16);static void prv\_event(enum pbl\_usbd\_event evt) {uint8\_t e = (uint8\_t)evt;(void)pbl\_msgq\_put(&s\_events, &e, PBL\_NO\_WAIT);}PBL\_USBD\_LISTENER\_DEFINE(sample) = {.event = prv\_event,};int main(void) {uint64\_t end = pbl\_uptime\_ms() + RUN\_S \* 1000U;uint64\_t suspended\_at = 0U;bool suspended = false;uint8\_t e;int ret;/\* The serial port, the device's function, enabled it at boot: the events since are queued. \*/ret = pbl\_usbd\_enable();if (ret != 0) {fprintf(stderr, "usb: enable failed (%d)\n", ret);return ret;}while (pbl\_uptime\_ms() \< end) {if (pbl\_msgq\_get(&s\_events, &e, PBL\_MSEC(100)) == 0) {printf("usb: %s\n", s\_names[e]);suspended = e == PBL\_USBD\_EVENT\_SUSPENDED;suspended\_at = pbl\_uptime\_ms();continue;}if (suspended && pbl\_uptime\_ms() - suspended\_at \>= WAKE\_AFTER\_MS) {ret = pbl\_usbd\_wakeup();printf("usb: remote wakeup (%d)\n", ret);suspended = false;}}printf("Sample done\n");return 0;}
```

## Output

```
usb: connected
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/subsys/usb/remote\_wakeup.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/subsys/usb/remote_wakeup.md).


---


---

# Multi Timer

Source: https://developer.repebble.com/community/apps/multi-timer/

Multi Timer is a Pebble watchapp that allows you to run several timers and stopwatches simultaneously.

It uses [`Persistent Storage`](https://developer.repebble.com/docs/c/Foundation/Storage.md "Storage") on the watch to remember your timers, and even fakes the timers running in the background by calculating how much time has elapsed since the app was last run and adding / removing this amount of time from any running timers.

Some parts of the C and JS code are tested, and are run automatically using [Travis CI](https://travis-ci.org/).

The current build status of the app is: [![Build Status](https://travis-ci.org/smallstoneapps/multi-timer.png?branch=master)](https://travis-ci.org/smallstoneapps/multi-timer/)

Here is what the app looks like:

![Multi Timer Screenshot #1](https://raw.githubusercontent.com/smallstoneapps/multi-timer/master/marketing/screenshots/2.7/multi-timer_2-7_01.png)


---


---

# Php Timeline Pinpusher

Source: https://developer.repebble.com/community/libraries/php-timeline-pinpusher/

PinPusher is a simple Pebble Timeline Pin API wrapper for PHP, with full support for all of the Pebble Timeline API options. It is designed to be easy to use, and allow you to completely construct Timeline pins using PHP classes. This is beneficial to those with bad memories and/or IDEs that autocomplete. It also covers each individual layout case with the different requirements, so you don't need to guess what works where.

PinPusher is easily installable via Composer (or manually) and is framework independent. It also supports a PSR-3 compatible logger, if you need logging support. (Which is very helpful for debugging responses from the timeline API.)

## Installation

PinPusher can be installed with [composer](https://getcomposer.org/):

```
composer require valorin/pinpusher
```

## Examples

Here are a couple of usage examples, based on the examples in the [Pebble timeline documentation](https://developer.repebble.com/guides/pebble-timeline/pin-structure.md). More usage examples can be found at: [https://github.com/valorin/pinpusher](https://github.com/valorin/pinpusher).

**Minimal Pin Example**

```
{"id": "example-pin-generic-1","time": "2015-03-19T18:00:00Z","layout": {"type": "genericPin","title": "News at 6 o'clock","tinyIcon": "system://images/NOTIFICATION\_FLAG"}}
```

With PinPusher:

```
use Valorin\PinPusher\Pusher;use Valorin\PinPusher\Pin;$pin = new Pin( 'example-pin-generic-1', new DateTime('2015-03-19T18:00:00Z'), new Pin\Layout\Generic( "News at 6 o'clock", Pin\Icon::NOTIFICATION\_FLAG ));$pusher = new Pusher()$pusher-\>pushToUser($userToken, $pin);
```

**Complete Pin Example**

```
{"id": "meeting-453923","time": "2015-03-19T15:00:00Z","duration": 60,"createNotification": {"layout": {"type": "genericNotification","title": "New Item","tinyIcon": "system://images/NOTIFICATION\_FLAG","body": "A new appointment has been added to your calendar at 4pm."}},"updateNotification": {"time": "2015-03-19T16:00:00Z","layout": {"type": "genericNotification","tinyIcon": "system://images/NOTIFICATION\_FLAG","title": "Reminder","body": "The meeting has been rescheduled to 4pm."}},"layout": {"title": "Client Meeting","type": "genericPin","tinyIcon": "system://images/TIMELINE\_CALENDAR","body": "Meeting in Kepler at 4:00pm. Topic: discuss pizza toppings for party."},"reminders": [{"time": "2015-03-19T14:45:00Z","layout": {"type": "genericReminder","tinyIcon": "system://images/TIMELINE\_CALENDAR","title": "Meeting in 15 minutes"}},{"time": "2015-03-19T14:55:00Z","layout": {"type": "genericReminder","tinyIcon": "system://images/TIMELINE\_CALENDAR","title": "Meeting in 5 minutes"}}],"actions": [{"title": "View Schedule","type": "openWatchApp","launchCode": 15},{"title": "Show Directions","type": "openWatchApp","launchCode": 22}]}
```

With PinPusher:

```
use Valorin\PinPusher\Pusher;use Valorin\PinPusher\Pin;// Generic Layout$layout = new Pin\Layout\Generic('Client Meeting', Pin\Icon::TIMELINE\_CALENDAR);$layout-\>setBody('Meeting in Kepler at 4:00pm. Topic: discuss pizza toppings for party.');// Create Notification$createNotification = new Pin\Notification\Generic('New Item', Pin\Icon::NOTIFICATION\_FLAG);$createNotification-\>setBody('A new appointment has been added to your calendar at 4pm.');// Update Notification$updateNotification = new Pin\Notification\Generic('Reminder', Pin\Icon::NOTIFICATION\_FLAG);$updateNotification-\>setTime(new DateTime('2015-03-19T16:00:00Z')) -\>setBody('The meeting has been rescheduled to 4pm.');// Reminders$reminders = [new Pin\Reminder\Generic(new DateTime('2015-03-19T14:45:00Z'), 'Meeting in 15 minutes', Pin\Icon::TIMELINE\_CALENDAR), new Pin\Reminder\Generic(new DateTime('2015-03-19T14:55:00Z'), 'Meeting in 5 minutes', Pin\Icon::TIMELINE\_CALENDAR),];// Actions$actions = [new Pin\Action\OpenWatchApp('View Schedule', 15), new Pin\Action\OpenWatchApp('Show Directions', 22),];// Put it all together$pin = new Pin('meeting-453923', new DateTime('2015-03-19T15:00:00Z'), $layout);$pin-\>setDuration(60) -\>setCreateNotification($createNotification) -\>setUpdateNotification($updateNotification) -\>setReminders($reminders) -\>setActions($actions);$pusher = new Pusher()$pusher-\>pushToUser($userToken, $pin);
```


---


---

# Timeline - The Future of the Past!

Source: https://developer.repebble.com/blog/2016/09/06/timeline-the-future-of-the-past/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 06 September 2016
- [Jon Barlow](https://developer.repebble.com/blog/authors/jonb/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2016/09/06/timeline-the-future-of-the-past.md#comments)

If you’ve been living under a rock, or have just been sunning yourself on the beach for the past week, you might have missed the [launch of Pebble OS 4.0](https://developer.repebble.com/blog/2016/08/30/announcing-pebble-sdk4.md). This new version introduced some fantastic new features, such as the [updated health app](https://blog.getpebble.com/2016/08/30/fw4-0/), [_timeline quick view_](https://developer.repebble.com/guides/user-interfaces/unobstructed-area.md), [_app glances_](https://developer.repebble.com/guides/user-interfaces/appglance-c.md), [Rocky.js](https://developer.repebble.com/blog/2016/08/15/introducing-rockyjs-watchfaces.md) and a new [system launcher](https://developer.repebble.com/blog/2016/08/19/prime-time-is-approaching-for-os-4.0.md#menu-icon-in-the-launcher).

### The Past and the Furious

However, there was one change which was met with mixed feedback from both users and developers alike, the removal of timeline past. Previously accessible via the UP button, timeline past was removed as part of the new 4.0 user experience (UX). In 4.0 we introduced new APIs to give developers more options to improve their application’s UX and potentially shift away from using the past for interactions

Unfortunately, this change prevented users from accessing any timeline pin which wasn’t in the present or future, negatively affecting a number of apps and their use cases for the timeline.

We carefully listened to feedback and suggestions from our developer community via the [forums](https://forums.pebble.com), [Reddit](https://www.reddit.com/r/pebble), [Twitter](https://twitter.com/pebbledev) and Discord, and we are happy to announce that timeline past has returned in the v4.0.1 update. Users who need to access the timeline past can now assign it to one of their quick launch buttons.

![Quick Launch](https://developer.repebble.com/assets/images/blog/2016-09-06-quick-launch.gif)

And so, with the reintroduction of timeline past, balanced was restored, and that was the end of the story. Or was it?

### Back to the Future!

If you’re the developer of an application which relies upon timeline past, you will probably want to inform your users about how they can access timeline past, as it will not be enabled by default. Fortunately, there are multiple ways in which you can do this easily.

#### 1. App Store Description

Use the app store description of your app to explain that your application utilizes timeline past and that users will need to assign it to quick launch. For example:

> This application utilizes pins in the timeline past. On your Pebble, go to ‘Settings’, ‘Quick Launch’, ‘Up Button’, then select ‘Timeline Past’. You can then access timeline past by long pressing UP.

#### 2. Display a Splash Screen

Add a splash screen to your application which only runs once, and display a message informing users how to enable timeline past. You could use the ‘[about-window](https://www.npmjs.com/package/@smallstoneapps/about-window)’ Pebble package for a really quick and easy solution.

![About Window](https://developer.repebble.com/assets/images/blog/2016-09-06-about-window.png)

#### 3. Display a One-Time Notification

Display a [system notification](https://developer.repebble.com/guides/communication/using-pebblekit-js.md#showing-a-notification) which only fires once, and display a message informing users how to enable timeline past.

![System Notification](https://developer.repebble.com/assets/images/blog/2016-09-06-system-notification.png)

#### 4. Display a Timeline Notification

Display a [timeline notification](https://developer.repebble.com/guides/pebble-timeline.md), and display a message informing users how to enable timeline past.

![Timeline Notification](https://developer.repebble.com/assets/images/blog/2016-09-06-timeline-notification.png)

### The Future of the Past

For now, developers can continue to utilize timeline past, but over time we would like to provide a more diverse set of functionality that allows developers to surface information to their users. For example, some use cases of timeline past may be more appropriate as using an app glance, or timeline quick view instead.

### We’re Listening!

Your feedback is incredibly important to us, it’s how we keep making awesome things. We love to receive your product and feature [suggestions](http://pbl.io/ideas) too.

We’re particularly interested to hear about your use cases and ideas for timeline as we travel further into the future! Let us know via [the forums](https://forums.pebble.com), [Twitter](https://twitter.com/pebbledev) and Discord!

* * *


---


---

# Migrating to Pebblekit iOS 3.0

Source: https://developer.repebble.com/blog/2015/10/29/ios-migration/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 29 October 2015
- [Alex Lin](https://developer.repebble.com/blog/authors/alex/)
- [Freshly Baked](https://developer.repebble.com/blog/tags/freshly-baked/)
- [Comments](https://developer.repebble.com/blog/2015/10/29/ios-migration.md#comments)

![](https://developer.repebble.com/assets/images/blog/ios-migration-banner.png)

Starting with Pebble Time Round, we are moving towards communicating with Bluetooth Low-Energy only. This means there are some updates to PebbleKit iOS to support this. Here are the major changes and steps to take to support the new BLE connection.

**What's New**

- Companion apps have dedicated, persistent communication channels
- Start mobile apps from Pebble
- 8K AppMessage buffers
- Swift support

## What do you need to do?

Import the new PebbleKit iOS 3.0 library into your project.

### API Changes

#### NSUUIDs

You can now use `NSUUID` objects directly rather than passing [`appUUID`](https://developer.repebble.com/docs/pebblekit-ios/Classes/PBPebbleCentral.md#//api/name/appUUID "appUUID") as a `NSData` object.

**PebbleKit 2.x**

```
uuid\_t myAppUUIDbytes;NSUUID \*myAppUUID = [[NSUUID alloc] initWithUUIDString:@"226834ae-786e-4302-a52f-6e7efc9f990b"];[myAppUUID getUUIDBytes:myAppUUIDbytes];[PBPebbleCentral defaultCentral].appUUID = [NSData dataWithBytes:myAppUUIDbytes length:16];
```

**PebbleKit 3.0**

```
NSUUID \*myAppUUID = [[NSUUID alloc] initWithUUIDString:@"226834ae-786e-4302-a52f-6e7efc9f990b"];[PBPebbleCentral defaultCentral].appUUID = myAppUUID;
```

#### Cold start PBPebbleCentral

You'll want to start [`PBPebbleCentral`](https://developer.repebble.com/docs/pebblekit-ios/Classes/PBPebbleCentral.md "PBPebbleCentral") in a cold state now so users don't get a pop-up asking for Bluetooth permissions as soon as the app initializes. Call `[central run]` when it makes sense for the pop-up to show up. Add some custom text to the dialog with `NSBluetoothPeripheralUsageDescription` to your `Info.plist` file.

**PebbleKit 2.x**

```
// MyAppDelegate.m - Set up PBPebbleCentral and run if the user has already// performed onboarding- (BOOL)application:(UIApplication \*)application didFinishLaunchingWithOptions:(NSDictionary \*)launchOptions {[PBPebbleCentral defaultCentral].delegate = self;[PBPebbleCentral defaultCentral].appUUID = myAppUUID;if ([MySettings sharedSettings].userDidPerformOnboarding) {[[PBPebbleCentral defaultCentral] run];}}
```

**PebbleKit 3.0**

```
// MyOnboarding.m - Once the pop-up has been accepted, begin PBPebbleCentral- (IBAction)didTapGrantBluetoothPermissionButton:(id)sender {[MySettings sharedSettings].userDidPerformOnboarding = YES;[[PBPebbleCentral defaultCentral] run]; // will trigger pop-up}
```

### Specify that your app is built with PebbleKit 3.0 in the Developer Dashboard

Go to edit the companion app listing in your [developer dashboard](https://developer.repebble.com/dashboard) page and check the box for "Was this iOS app compiled with PebbleKit iOS 3.0 or newer?" This way, users on Pebble Time Round will be able to see your app in the appstore.

![](https://developer.repebble.com/assets/images/blog/checkbox.png)

### Final thoughts

With a few quick steps, you can bring compatability for the BLE connection to your app. In the coming months, we'll be rolling out updates for users of Pebble and Pebble Time to take advantage of BLE-only connection as well. In the short term, if you intend to support Pebble Time Round, these steps are mandatory. For the complete details on migrating to PebbleKit 3.0, take a look at our migration guide. If you have any issues in migrating or have any questions concerning PebbleKit 3.0, feel free to [contact](https://developer.repebble.com/contact.md) us anytime!

* * *


---


---

# Timeline Challenge - FAQ

Source: https://developer.repebble.com/blog/2015/05/07/timeline-challenge-faq/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 07 May 2015
- [Niharika Bedekar](https://developer.repebble.com/blog/authors/niharika/)
- [Timeline](https://developer.repebble.com/blog/tags/timeline/)
- [Comments](https://developer.repebble.com/blog/2015/05/07/timeline-challenge-faq.md#comments)

![](https://developer.repebble.com/assets/images/blog/timelinechallengefaq.png)

We hope everyone is as excited about the [Timeline Challenge](https://developer.repebble.com/blog/2015/04/14/the-timeline-challenge-is-live.md) as we are! Look out for details on our first winner, [Battery+](https://apps.getpebble.com/applications/55197642d6fa6f2633000092), in this week’s [developer newsletter](http://pbl.io/devnewsletter).

Below, we’ve answered some of the questions that have been popping up about the challenge. If we’ve missed anything, fill out our [contact form](https://developer.repebble.com/contact.md) or tweet at [@PebbleDev](https://twitter.com/PebbleDev) to get in touch with us!

## Questions

**Oh no, I didn’t win this week. Do I have to make a new app to be considered in the future?**

Nope! As we pick each week’s winner, we’re going to be looking through **ALL** the apps that have been submitted. So, even if you submitted your app before the first winner was chosen, you’ll still be in the running as we pick our last winner!

**Can I win multiple times?**

No, you can’t win twice. Although you won't be able to win again, we encourage winners to keep hacking! We would love to see more exceptional apps, and there could be suprises for you in the future!

**Do I have to use timeline?**

No, it's not a requirement. However, we would like for your apps to integrate timeline. The timeline is such an exciting, unique way to interact with your users, and we love seeing developers take advantage of it!

That being said, if you do make an awesome watchface or app, you'll definitely still be in the running! We're excited to see what you make.

**Can I submit multiple apps?**

Yes, you can submit as many apps as you want. However, as mentioned above, you will only be able to win the challenge once.

**I’ve been improving my app for the last three weeks. Can I resubmit it?**

Of course! We would love to see the improvements you’ve made.

## Looking to the Future

If you’ve just heard about the Timeline Challenge, don’t worry! There’s plenty of time to get involved. Make sure you check out our [guides](https://developer.repebble.com/guides.md) and [documentation](https://developer.repebble.com/docs.md) online, boot up [CloudPebble](https://cloudpebble.net/), and get started!

We can’t wait to see what the next 11 weeks hold!

* * *


---


---

# Timeline Spotlight - Hackawatch

Source: https://developer.repebble.com/blog/2015/04/17/timeline-feature-hackawatch/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 17 April 2015
- [Niharika Bedekar](https://developer.repebble.com/blog/authors/niharika/)
- [Timeline](https://developer.repebble.com/blog/tags/timeline/)
- [Comments](https://developer.repebble.com/blog/2015/04/17/timeline-feature-hackawatch.md#comments)

![](https://developer.repebble.com/assets/images/blog/hackawatch.png)

Hackathons are packed with tutorials, tech talks, and demos, and it’s simple for important activities to sometimes slip through the cracks. However, thanks to [Hackawatch](http://challengepost.com/software/hackawatch), Pebblers will never miss an event at a hackathon again! Hackawatch is a Pebble application created at LA Hacks that allows hackathon organizers to push pins to hackers’ timelines to notify them about important events.

1. **Who** : 3 Arizona State University students: Jack Ketcham, Tim Kaing, and Tim Horng.
2. **What** : Hackawatch, a Pebble application that allows hackathon attendees to see important events during the hackathon on their timeline.
3. **Where** : LA Hacks 
4. **When** : April 3rd- 5th
5. **Why** : The team is going to be organizing their own hackathon during the fall of 2015, Desert Hacks, and thought it would be a useful application to have in place during their event.
6. **How** : Using the [guides](https://developer.repebble.com/guides.md), [documentation](https://developer.repebble.com/docs.md), and [blog posts](https://developer.repebble.com/blog/2015/03/20/Getting-Started-With-Timeline.md) online!

## Q&A with the Hackawatch Team

We recently talked to these first time Pebble hackers, and got their story.

**How did you get started with your project?**

When we started setting up the project and needed to learn more about developing on the Pebble, the first place we went to was Pebble's developer site, and we looked through the relevant documentation for Pebble C and PebbleKit JS, as well as the guide for the timeline. In addition, we found the Pebble examples on GitHub to be very helpful, both the regular Pebble C examples and the new timeline examples.

**Why did you decide to use the timeline interface?**

We decided we wanted to use the timeline interface because we felt it was exactly what we needed to solve our hackathon event feed problem for attendees, and also because we found out about it through all of us pre-ordering the Pebble Time. We thought it would be great to build something we would be using ourselves in just a couple months. Not to mention, we also thought it would be the best thing to hack on since it's one of the newest API features and something that all Pebble watches would have eventually anyway.

**Which frameworks did you use for your project?**

I used the native SDK emulator on my MacBook Pro to test out the app as we were developing it, and we used PebbleKit JS running on the user's phone to retrieve the user's timeline token as well as our own NodeJS API. Further, we would send HTTP requests to our API, sending along the user's timeline token and their preferences for what they wanted to subscribe to so we could use the [pebble-api-node module](https://www.npmjs.com/package/pebble-api) on our end.

Also, when I was working on implementing the [pebble-api-node module](https://www.npmjs.com/package/pebble-api) in our backend, I also found some missing API functionality. At the hackathon, I was able to add the functionality (deleting user pins) with appropriate tests and submitted a pull request, which got merged in shortly after the event!

**What was the hardest part about making the app?**

I'd say the hardest part about developing the app was ramping up on the Pebble C library for creating the user interface on the Pebble, because it was a new API for us and none of us had any prior experience writing C. Again, to combat that, we looked at the available documentation and examples, and also got help from the Pebble Engineers that were on site throughout the hackathon (they were awesome!).

**What was your favorite part about making the app?**

I’d say the best part about developing this app would be gaining experience developing on Pebble's newest API. This is the next big move for the company and for the people that own these watches, and being able to be a part of that and show what we can make with the new functionality is really amazing.

## Future Steps

Hackathon organizers, take note! The story hasn’t ended here for Hackawatch. The team is going to continue adding functionality to their app: soon, they want to have an RSVP action for certain activities or tech talks. Their ultimate goal is to make it as easy as possible for any other hackathon organizers to fork the project into their own repo and adapt it for their event.

## Inspired to Start Hacking on Pebble?

Follow the Hackawatch team’s lead and hack your heart out! We have tons of [guides](https://developer.repebble.com/guides.md) and [documentation](https://developer.repebble.com/docs.md) online that are perfect for first time hackers. If you want to share your project, enter it into the [Timeline Challenge](https://developer.repebble.com/blog/2015/04/14/the-timeline-challenge-is-live.md)! For the next twelve weeks, we’re going to be giving out free Pebble Times, swag, and prizes, so fire up [CloudPebble](https://cloudpebble.repebble.com/) and hack away!

## Want to Hang Out with Pebble?

If you’re going to be in San Francisco next week, come to our [Meetup](http://www.meetup.com/PebbleSF/events/221717043/)! We’ll be talking specifically about timeline and all the cool features that come with it. Otherwise, keep an eye on our [Events](https://developer.repebble.com/community/events.md) page to figure out where we’ll be soon. We have a busy few months coming up, and want to see as many Pebblers as possible. We can’t wait to meet you!

* * *


---


---

# Deploying A Server For Your Timeline Enabled App With Heroku

Source: https://developer.repebble.com/blog/2015/04/16/Deploying-A-Server-For-Your-Timeline-Enabled-App-With-Heroku/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 16 April 2015
- [Kirby Kohlmorgen](https://developer.repebble.com/blog/authors/kirby/)
- [Timeline](https://developer.repebble.com/blog/tags/timeline/)
- [Comments](https://developer.repebble.com/blog/2015/04/16/Deploying-A-Server-For-Your-Timeline-Enabled-App-With-Heroku.md#comments)

![](https://developer.repebble.com/assets/images/blog/deploying-server-header.png)

Pins are a new and intuitive way for your users to interact with your app via the Pebble timeline. In a previous [blog post](https://developer.repebble.com/blog/2015/03/20/Getting-Started-With-Timeline.md) I went through a complete walkthrough on how to get started with timeline. This post will focus on one single part of that process; how to deploy a server with [Heroku](https://www.heroku.com/), run jobs with [Scheduler](https://addons.heroku.com/scheduler), and how to build APIs that push pins with the [Express](https://www.npmjs.com/package/express) and [pebble-api](https://www.npmjs.com/package/pebble-api) node modules.

## Prerequisites

There are few things we’ll need to set up before we can deploy our server

- An account with [Heroku](https://signup.heroku.com/)
- The [Heroku Toolbelt](https://toolbelt.heroku.com/)
- [Node and npm](https://nodejs.org/download/) installed

## The Project

This time around we'll discuss how to deploy a server to push pins as part of your app experience. We'll utilize [Heroku](https://www.heroku.com/) for this tutorial, because they make it super simple to deploy a server up to the cloud. Our server will run Node.js with the `Express` npm module to serve our HTTP endpoints. This allows us to utilize the [pebble-api](https://www.npmjs.com/package/pebble-api) npm module which makes it super easy to create pins and push them to our users.

## Why Do I Need My Own Server?

With the addition of timeline to the Pebble SDK developers are now encouraged to enhance their applications by running their own servers that bridge communication between their users' Pebble and the timeline web API.

![timeline architecture](https://developer.repebble.com/assets/images/guides/3.0/timeline-architecture.png)

This type of architecture allows you to do more for your users. Some of the things you can now do include:

- Push pins to users without your app running
- Push pins to all users
- Store user data (like preferences) in the cloud

> Of course you aren't required to use a server to talk to the timeline web API, you can make requests directly via PebbleKit JS. A great example of this is the [timeline-push-pin](https://github.com/pebble-examples/timeline-push-pin) app. This approach allows an app to push pins to just the specific user. You can also use it to push shared pins to topics, but this will require storing the app's production API key in the JS, which we advise against.

## Setup A Simple Webserver

The following commands will create a folder, create a file called `server.js`, create a file called `package.json`, install the Express and pebble-api modules and add them to list of dependencies in `package.json`.

```
$ mkdir node
$ cd node
$ touch server.js
$ npm init# all of the default options are fine$ npm install express pebble-api --save
```

In order to talk to the timeline web API, you need to obtain an API key from the [Developer Dashboard](https://dev-portal.getpebble.com/). Once you've obtained the API key you need to set it as an environment variable, so the `pebble-api` npm module can use it.

```
$ export PEBBLE\_TIMELINE\_API\_KEY=XXXXXXXXXXXXXXX # make sure to use your actual API key
```

Open `server.js` in your favorite editor and paste the following:

```
var express = require('express');// import the express modulevar Timeline = require('pebble-api');// create a new Timeline object with our API key passed as an environment variablevar timeline = new Timeline();var app = express(); // create an express instanceapp.set('port', (process.env.PORT || 5000)); // set the port on the instance// push a pin to :userToken from our webserviceapp.get('/senduserpin/:userToken', function(req, res) {var userToken = req.params.userToken;var pin = new Timeline.Pin({id: parseInt(Math.random() \* (999999 - 100000) + 100000).toString(), // random pin idtime: new Date(new Date().getTime() + 60\*60\*1000), // current date and time plus 1 hourlayout: new Timeline.Pin.Layout({type: Timeline.Pin.LayoutType.GENERIC\_PIN,tinyIcon: Timeline.Pin.Icon.PIN,title: 'Pin from Heroku!'})});timeline.sendUserPin(userToken, pin, function (err, body, resp) {if(err) {res.status(400);res.send(err);} else {res.send('Pin successfully pushed!');}});});// start the webservervar server = app.listen(app.get('port'), function () {console.log('Package Tracker server listening on port %s', app.get('port'));});
```

When you run `node server.js` this creates a super simple webserver. When a request is made to `https://localhost:5000/senduserpin/<pebble_user_token>` that will send a pin to that user's Pebble saying "Pin from Heroku!" You can test this locally by visiting [http://localhost:5000/senduserpin/yourtoken](http://localhost:5000/senduserpin/yourtoken) in your browser.

> Make sure to replace "yourtoken" with your actual token in the above link!

## Commit, Push, Deploy

From here we can initialize a `git` repository, and commit our code so that we push our code to Heroku.

```
$ git init
$ git add .
$ git commit -m 'First commit'
```

> I would suggest adding a `.gitignore` file that ignores the `node_modules` folder. [Here](https://www.gitignore.io/api/node) is a good one.

Let's create a Heroku app and connect it to our repo.

```
$ heroku create
```

> Since we initalize our repo before we created our Heroku app, the Heroku Toolbelt will automatically add a git remote to Heroku's servers.

Now we just need to push our app to Heroku!

```
$ git push heroku master
```

This will push our repo to Heroku, where they'll take care of configuring the server, running our Node.js application, etc.

Before our server will work we need to set the timeline web API key environment variable on Heroku.

```
$ heroku config:set PEBBLE\_TIMELINE\_API\_KEY=XXXXXXXXXXXXXXX # make sure to use your actual API key
```

You can check out your server by running:

```
$ heroku open
```

This will take you somewhere like `https://<your_app>.herokuapp.com`. Like in the local example, you can append `/senduserpin/yourtoken` to push a pin your Pebble.

## Pushing Nested Folders to Heroku

Often you'll want to keep both your server and your Pebble app in the same folder. The best way to do this is to have two separate folders, one for the server and one for the Pebble app, with in another folder. A great example is the [Timeline TV Tracker](https://github.com/pebble-examples/timeline-tv-tracker).

This poses a problem, because Heroku expects our application to be in the root of our git repo. To resolve this problem instead of running `git push heroku master` run

```
$ git subtree push --prefix <server folder> heroku master
```

> You can read more about git-subtree by reading the official [documentation](https://github.com/git/git/blob/master/contrib/subtree/git-subtree.txt).

## Heroku Scheduler

Sometimes your server will need to run some periodic task. For example the [Timeline Package Tracker](https://github.com/pebble-examples/timeline-package-tracker) checks to see if users have any new packages every 5 minutes. The Timeline Package Tracker accomplishes this by using [`setInterval`](https://github.com/pebble-examples/timeline-package-tracker/blob/master/server/server.js#L24). Unfortunately this will not work on Heroku, because Heroku goes to sleep after 60 minutes of inactivity.

We can fix this by utilizing [Heroku Scheduler](https://devcenter.heroku.com/articles/scheduler) which lets us run abritrary jobs on a scheduled basis. We can create a small JavaScript file that we can run periodically. We'll need to put this in a local `bin` directory so that Heroku knows where to find it.

```
$ mkdir bin
$ touch bin/pushTopicPins
```

In your favorite text editor put the following in `pushTopicPins`.

```
#!/usr/bin/env nodevar Timeline = require('pebble-api');function pushTopicPins() {// create a new Timeline object with our API key passed as an environment variablevar timeline = new Timeline();var pin = new Timeline.Pin({id: parseInt(Math.random() \* (999999 - 100000) + 100000).toString(), // random pin idtime: new Date(), // current date and timelayout: new Timeline.Pin.Layout({type: Timeline.Pin.LayoutType.GENERIC\_PIN,tinyIcon: Timeline.Pin.Icon.PIN,title: 'Another pin about a topic from Heroku!'})});timeline.sendSharedPin(['some\_topic'], pin, function (err, body, resp) {if(err) {console.error(err);}});}pushTopicPins();
```

> In order to leverage the `pebble-api` npm module you need to set `PEBBLE_TIMELINE_API_KEY` with your timeline API key.

Everytime this script is run it will push a pin to every user

Add it to your git remote, push, and test it:

```
$ git add bin
$ git commit -m 'Add pushTopicPins job'$ git push heroku master
$ heroku run pushTopicPins
```

To schedule the job we first need to add the Scheduler addon:

```
$ heroku addons:add scheduler:standard
```

Then we can schedule the job to run through the dashboard:

```
$ heroku addons:open scheduler
```

Heroku makes it easy to see all of the logs for your app in one place. This includes information about each time a job is run.

```
$ heroku logs
```

> Note, Heroku is free until you exceed 750 dyno-hours per month. If you're running jobs that take a very long time you could potentially exceed that limit. For more information check out their [Usage & Billing](https://devcenter.heroku.com/articles/usage-and-billing) article.

## Conclusion

This tutorial should help you hit the ground running when deploying your first server for timeline. I highly encourage you to try and deploy the [Timeline TV Tracker](https://github.com/pebble-examples/timeline-tv-tracker) and see how it all works together.

Have questions or want to share something awesome you've made for Pebble? Contact at us on twitter [@pebbledev](https://twitter.com/pebbledev/) or [share your project](https://developer.repebble.com/contact.md).

* * *


---


---

# The Timeline Challenge is Live!

Source: https://developer.repebble.com/blog/2015/04/14/the-timeline-challenge-is-live/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 14 April 2015
- [Team Pebble](https://developer.repebble.com/blog/authors/pebble/)
- [#makeawesomehappen](https://developer.repebble.com/blog/tags/makeawesomehappen/), [Timeline](https://developer.repebble.com/blog/tags/timeline/)
- [Comments](https://developer.repebble.com/blog/2015/04/14/the-timeline-challenge-is-live.md#comments)

![](https://developer.repebble.com/assets/images/blog/timeline-challenge.png)

In last week’s [timeline blog post](https://developer.repebble.com/blog/2015/04/10/it-is-time-to-put-your-ideas-on-our-timeline.md), we teased a new competition we’re running. This will be a challenge to see who can create the coolest Pebble applications that are optimized for the Pebble Time: we’re interested in seeing apps that use the timeline interface as well as other awesome watchfaces and Pebble apps in color. Winners can look forward to a Pebble Time, swag, and publicity in the Pebble developer community.

The Timeline Challenge will feature 12 winners, one per week for 12 weeks. We’ll start announcing winners on May 4th, so you have plenty of time to develop and submit your apps before the first deadline! Don’t worry though, you can continue to work on your apps throughout the challenge and submit them after the first round of the challenge, but the early bird gets the first Pebble Times!

## What We're Looking For

We will only consider apps that were created with the Pebble Time in mind, and would prefer to see seamless timeline integration that will add important functionality to Pebblers' lives. However, if you have an idea for an amazing color watchface or a unique watchapp, we're all eyes!

In the coming weeks, we'll be releasing guidelines for UI components and UX best practices. The best apps will show that you have given thought to how your apps relate to the overall Pebble Time experience and will follow these guidelines. Stay tuned for updates on these guides via our [developer newsletter](http://pbl.io/devnewsletter) and make sure to [sign up](http://pbl.io/devnewsletter) if you aren't on our list!

## How to Enter the Challenge

To be considered for the challenge, make sure you have [published your app](https://dev-portal.getpebble.com/) to the Pebble appstore and then fill out our [Google Form](http://goo.gl/forms/1pOhTRoxJq). Share your app with the world using #timelinechallenge to get beta testers and new Pebble Time users to download your app!

We'll announce the winner every Monday for 12 weeks (May 4th for week 1), and contact the winner via email!

If you don't win one week, don't lose hope! Your submission will roll over, and will be evaluated again with the next round of apps. However, you can only win once. If you do win, don't stop developing! We have some surprises in store for outstanding applications made by previous winners.

## What’s in It for You?

Well, we have some fantastic prizes lined up:

- An invitation to the 2015 Pebble Developer Retreat (including airfare and accommodation if needed)
- A Pebble Time watch 
- A $500 Amazon gift card
- A Pebble Swag Bag including PJs, Pebble Time shirt, and other goodies

In addition, we’ll feature your app on the Pebble appstore and cover it on the Pebble Developer Blog.

## Getting Help with Timeline

Need some help getting your app off the ground? If you haven’t already, make sure you check out [our recent blog post on getting started with timeline](https://developer.repebble.com/blog/2015/03/20/Getting-Started-With-Timeline.md), [our timeline guides](https://developer.repebble.com/guides/pebble-timeline.md), and example applications such as [Hello Timeline](https://github.com/pebble-examples/hello-timeline) and [Timeline TV Tracker](https://github.com/pebble-examples/timeline-tv-tracker).

We’ll also be showcasing timeline at our next [Meetup](http://www.meetup.com/PebbleSF/events/221717043/), on April 23rd in San Francisco. At the event, we’ll be walking through how to create timeline apps as well as detailing many of the other awesome features of timeline. If you can’t make it to SF, join us virtually! We’ll be livestreaming the event: make sure you follow [PebbleDev](http://twitter.com/PebbleDev) or keep an eye on the [Meetup](http://www.meetup.com/PebbleSF/events/221717043/) page for the link when it goes live.

We can’t wait to see all of your #timelinechallenge submissions! Please use our [contact form](https://developer.repebble.com/contact.md) if you have additional questions about the challenge!

Love,

Team Pebble

* * *


---


---

# It's Time to Put Your Ideas On Our Timeline!

Source: https://developer.repebble.com/blog/2015/04/10/it-is-time-to-put-your-ideas-on-our-timeline/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 10 April 2015
- [Team Pebble](https://developer.repebble.com/blog/authors/pebble/)
- [#makeawesomehappen](https://developer.repebble.com/blog/tags/makeawesomehappen/), [Timeline](https://developer.repebble.com/blog/tags/timeline/)
- [Comments](https://developer.repebble.com/blog/2015/04/10/it-is-time-to-put-your-ideas-on-our-timeline.md#comments)

![](https://developer.repebble.com/assets/images/blog/calling-header.png)

For the past few weeks, we’ve been releasing updated elements of our new SDK. As many of you know, one of the most important facets of the Pebble Time is the **Pebble timeline**.

The timeline is a core feature of the Pebble Time that allows users to see important events in their past, present, and future. The timeline creates a unique opportunity for both Pebblers and developers. Not only can users simplify their lives by tracking the important events in their days, but developers can also create applications that push pins directly to their users’ Pebbles.

## Great Uses of Timeline

Timeline was envisioned to be a truly personal experience for users: they have the power to determine exactly what content goes on their timeline. Here are some potential ways Pebblers can use their timeline:

- A mom can track her child’s flight itinerary.
- A swimmer can check the times of all his races for the day.
- A doctor can see which meetings she missed during her last surgery.
- A student can check when he next has to take his medicine.
- A tailgator can keep track of their favourite sports teams.

The possibilities are endless, which is why we now want to turn to our amazing, creative community to see what you all can create. There are so many applications that we would love to see materialize, and the ideas below are barely the tip of the iceberg.

- Sports tracking: upcoming matches, live scores, notifications on goals, etc
- Transit (Bus/Train/Subway/other) times for your city
- Reminder services and integration with to-do list applications
- TV reminders: being able to select your favorites so that you’ll be notified when the program will air. 
- Flight status trackers
- Weather alerts: snow alert/ice alert/pollen alerts/extreme weather notifications 
- Payment reminders 
- Coupon/discount notifications 
- Software/website performance notifications 

## How to Get Started With Timeline

These apps and others like them would be widely used, and we encourage you to start developing. For a detailed tutorial on how to write your first timeline application, check out this [blog post](https://developer.repebble.com/blog/2015/03/20/Getting-Started-With-Timeline.md). You can also peruse our [timeline guides](https://developer.repebble.com/guides/pebble-timeline.md), as well as a few open source examples such as [Hello Timeline](https://github.com/pebble-examples/hello-timeline) and [Timeline TV Tracker](https://github.com/pebble-examples/timeline-tv-tracker).

If you’d like some extra guidance before jumping in and developing your own app, you’re in luck! Our next [meetup](http://pebble.meetup.com/), which is on April 23rd in San Francisco, will be focused exclusively on timeline. We’ll be giving live demos on how to create timeline apps, how to utilize timeline pin actions, and more. If you can’t join us in person, watch the livestream of the event virtually! Follow [@PebbleDev](http://twitter.com/PebbleDev) on Twitter or watch the [Meetup page](http://www.meetup.com/PebbleSF/events/221717043/) for the link when it goes live.

If all the exciting features and possibilities mentioned above weren’t enough to inspire you to write timeline apps for the rest of your life, today we are also teasing our **Timeline Challenge**. The Timeline Challenge will be a competition to see who can create the most innovative, exciting Pebble applications that use the timeline: winners will receive Pebble Times, awesome swag and exclusive opportunities. Look out for more details coming next Tuesday, April 14th!

## Need more Pebble in your life?

Check out our [guides](https://developer.repebble.com/guides.md) and [documentation](https://developer.repebble.com/docs.md) online, fire up [CloudPebble](https://cloudpebble.repebble.com/), and have a ball! As always, don't hesitate to [get in touch](https://developer.repebble.com/contact.md).

Love,

Team Pebble

* * *


---


---

# Getting Started With Timeline

Source: https://developer.repebble.com/blog/2015/03/20/Getting-Started-With-Timeline/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 20 March 2015
- [Kirby Kohlmorgen](https://developer.repebble.com/blog/authors/kirby/)
- [Timeline](https://developer.repebble.com/blog/tags/timeline/)
- [Comments](https://developer.repebble.com/blog/2015/03/20/Getting-Started-With-Timeline.md#comments)

![](https://developer.repebble.com/assets/images/blog/getting-started-timeline.png)

The new timeline interface is a completely new way to have users interact with your app. The Pebble SDK along with timeline web APIs allows you to push pins to your users' Pebbles. Adding pins to timeline is a straightforward process. This guide will walk you through the steps from start to finish.

## The Project

We're going to build an app that lets users track their packages. We'll place pins on the timeline for each package. For simplicity, we'll use the [Slice API](https://developer.slice.com/) to get information about our packages. We'll go over the specifics of how to:

- Use the [PebbleKit JS timeline APIs](https://developer.repebble.com/guides/pebble-timeline/timeline-js.md)
- Setup a server that utilizes the [pebble-api](https://www.npmjs.com/package/pebble-api) npm module
- Enable timeline for the app through the [Developer Dashboard](https://developer.repebble.com/dashboard)

## Setup

Before we dive into the timeline specifics of this app we'll first need to build a typical Pebble app. I won't spend much time on how to build a basic Pebble app; there are plenty of [guides](https://developer.repebble.com/guides.md) for that.

In order to get setup with Slice follow their [Hello World example](https://developer.slice.com/docs/hello). After you have your OAuth token it is easy to make a request to their [shipments endpoint](https://developer.slice.com/docs/resources#res_shipments) and get a JSON array of all your shipments. For example:

```
$ curl -X GET --header 'Authorization: XXXXXXXXXXXXXXXXXXXXXXXXXX' \https://api.slice.com/api/v1/shipments# response{"result": [{"status": {"code": 3,"description": "DELIVERED"},"updateTime": 1426785379000,"shipper": {...},"description": "Dockers Pants, Tapered Fit Alpha Khaki Flat Front Dark Pebble 34x32","receivedDate": "2015-03-20","receivedShare": null,"trackingUrl": "https://tools.usps.com/go/TrackConfirmAction.action?tLabels=9261299998829554536102","shares": [...],"merchantTrackingUrl": null,"emails": [...],"href": "https://api.slice.com/api/v1/shipments/2689846985907082329","shippingDate": "2015-03-17","items": [...],"shippingEstimate": {...},"trackingNumber": "9261299998829554536102","deliveryEstimate": {"maxDate": "2015-03-20","minDate": "2015-03-20"},"destinationAddress": {...},"history": [...]}, ...]}
```

Our app will be pretty simple. We'll use [`AppSync`](https://developer.repebble.com/docs/c/Foundation/AppSync.md "AppSync") to load a [`MenuLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md "MenuLayer") with a list of packages that we get from Slice.

![package tracker app](https://developer.repebble.com/assets/images/blog/package-tracker.png)

Here is the source code to [timeline-package-tracker](https://github.com/pebble-examples/timeline-package-tracker/tree/7edde5caa0f6439d2a0ae9d30be183ace630a147) without any timeline support.

> Note that this is just an example. In a real app, you'd never hard code an OAuth token into javascript, and you probably wouldn't arbitrarily limit your app to have a 3 package limit.

## PebbleKit JS Timeline APIs

For our app we simply want to push each package as a pin to the timeline. Before we can do this we need to get our user's timeline token. After we get the token we'll need to send it to our own server. We'll also send our user's Slice oauth token so that the server can keep up to date on all of their packages. From there we can format a timeline pin with our package information and send it to the user via their timeline token.

```
var API\_ROOT = 'YOUR\_TIMELINE\_SERVER';var oauth= 'XXXXXXXXXXXXXXXXXXXX'; // in a real app we'd use a configuration windowPebble.addEventListener('ready', function() {doTimeline();});var doTimeline = function(packages) {Pebble.getTimelineToken(function (token) {sendToken(token, oauth);}, function (error) {console.log('Error getting timeline token: ' + error);});};var sendToken = function(token, oauth) {var request = new XMLHttpRequest();request.open('GET', API\_ROOT + '/senduserpin/' + token + '/' + oauth, true); // send the user's timeline token and Slice oauth token to our serverrequest.onload = function() {console.log('senduserpin server response: ' + request.responseText);};request.send();}
```

> Note that we're currently talking to a server that doesn't exist yet! We'll cover how to set that up next.

## Pebble Timeline Web APIs

We'll need a server of our own to talk to the Pebble timeline web APIs. [Express](https://github.com/strongloop/express/) is a convenient and easy way to get a server up and running quickly. It also allows us to utilize the [pebble-api](https://www.npmjs.com/package/pebble-api) npm module.

A basic Express server look like this:

```
var express = require('express');var request = require('request');var Timeline = require('pebble-api');var app = express();app.set('port', (process.env.PORT || 5000));var timeline = new Timeline();app.get('/', function(req, res) {res.send('Hello, world!');});// start the webservervar server = app.listen(app.get('port'), function () {console.log('Package Tracker server listening on port %s', app.get('port'));});
```

We'll go ahead and include `request`, so that we can easily make requests to Slice to get each user's package information. We'll also include the `pebble-api` module too.

Now that we have a basic server up all we need to do is handle each request to our server, fetch packages, and send pins. The `pebble-api` module will make it super easy to create our pins according to [spec](https://developer.repebble.com/guides/pebble-timeline/pin-structure.md).

```
var users = {}; // This is a cheap "in-memory" database ;) Use mongo db in real life!app.get('/senduserpin/:userToken/:oauth', function(req, res) {var userToken = req.params.userToken;var oauth= req.params.oauth;users[userToken] = {};users[userToken]['oauth'] = oauth; // store userusers[userToken]['packages'] = [];res.send('Success');});// every 5 minutes check for new packages for all userssetInterval(function() {Object.keys(users).forEach(function(user) {var userToken = user;var oauth= users[user]['oauth'];getPackages(oauth, userToken);});}, 300000);var getPackages = function(oauth, userToken) {var options = {url: 'https://api.slice.com/api/v1/shipments',headers: { 'Authorization': oauth }};request(options, function(error, response, body) {var response = JSON.parse(body);var pkgs = getCurrentPackages(response.result);pkgs.forEach(function(pkg) {var found = false;users[userToken]['packages'].forEach(function(oldPkg) { // check if pkg is new or notif(oldPkg.id === pkg.id) {found = true;}});if(!found) {users[userToken]['packages'].push(pkg) // we have a new package, save itsendPin(pkg, userToken); // and send it as a pin}});});};// slice returns every package we've ever ordered. Let's just get the ones from the past week.var getCurrentPackages = function(pkgs) {current = [];var oneWeekAgo = (new Date).getTime() - 604800000;pkgs.forEach(function(pkg) {if(pkg.updateTime \> oneWeekAgo) {current.push({'name': pkg.description, 'date': pkg.shippingEstimate.minDate, 'id': pkg.trackingNumber});}});return current.slice(0, 3);};var sendPin = function(pkg, userToken) {var pin = new Timeline.Pin({id: pkg.id,time: new Date(Date.parse(pkg.date) + 43200000), // will always be noon the day of deliverylayout: new Timeline.Pin.Layout({type: Timeline.Pin.LayoutType.GENERIC\_PIN,tinyIcon: Timeline.Pin.Icon.MAIL,title: pkg.name})});timeline.sendUserPin(userToken, pin, function (err, body, resp) {if(err) {return console.error(err);}});};
```

This will accept GET requests from our Pebble app, and will then store each user in memory. From there it checks every 5 minutes for new packages, and if they exist creates a pin for them. Since the carrier only tells us the date the package will be delivered, we arbitrarily set the time of the pin to noon.

> Note in this current implementation users are stored in memory. A better implementation would store packages in a database.

## Enable Timeline in the Developer Dashboard

We have almost everything setup, but our app won't work correctly with the timeline web APIs until we upload the app's pbw to the Pebble Developer Dashboard and enable timeline.

In order to enable timeline, perform the following steps:

1. Make sure you have a new and unique uuid. If you used the example from GitHub you will have to change it in your `appinfo.json`. To generate a new UUID, [you can use this tool](https://www.uuidgenerator.net/version4)
2. Login to the [Developer Dashboard](https://developer.repebble.com/dashboard)
3. Click the Add Watchapp button on the portal (you don't need to upload any image assets)
4. Upload your pbw by adding a release (located in the build folder of your project)
5. Click the Enable Timeline button

And then you're done!

![package tracker pin](https://developer.repebble.com/assets/images/blog/package-tracker-pin.png)

Checkout the full source code on [Github](https://github.com/pebble-examples/timeline-package-tracker/).

> **Further Reading on Pebble Timeline**
> 
> For more information, we suggest you take a look at the [timeline guides](https://developer.repebble.com/guides/pebble-timeline.md) as well as the [hello-timeline](https://github.com/pebble-examples/hello-timeline) and the [timeline-tv-tracker](https://github.com/pebble-examples/timeline-tv-tracker) examples. They are all great resources to make the most of timeline!

* * *


---


---

# Using Pebblekit Js Configuration

Source: https://developer.repebble.com/blog/2013/11/21/Using-PebbleKit-JS-Configuration/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 21 November 2013
- [Cherie Williams](https://developer.repebble.com/blog/authors/cherie/)
- [#makeawesomehappen](https://developer.repebble.com/blog/tags/makeawesomehappen/), [Beautiful Code](https://developer.repebble.com/blog/tags/beautiful-code/)
- [Comments](https://developer.repebble.com/blog/2013/11/21/Using-PebbleKit-JS-Configuration.md#comments)

One of the most useful additions to the Pebble SDK in the [2.0 beta release](https://developer.repebble.com/sdk.md) is the introduction of PebbleKit JS and the ability to use a webview on your phone to configure your watch app. Since we've been seeing a good number of questions on this new feature, we figured we'd talk about it a little more.

### What is PebbleKit JS?

PebbleKit JS is a new library in the Pebble SDK that allows your watch to communicate with the rest of the world/internet from within the Pebble mobile app itself. This means you don't have to have Android or iOS-specific knowledge in order to interact with web services or to create configuration interfaces on your mobile phone.

### What is the JS configuration utility?

The JS configuration utility allows you to create a configuration interface for your users to access on their mobile phones. You can use this to collect user information and credentials, or to create a place where users can adjust settings in your app. For example, in 1.x, a lot of duplicate apps were created to handle variations in languages, different watchface appearances, and time formatting. With the new JS config utility, you can setup a webview for your users to configure their preferred language, their preferred date format, and any variations you want to allow in the actual appearance of your watchface.

### How do I use it?

Using the JS config utility is very easy! To get started, read [_App Configuration_](https://developer.repebble.com/guides/user-interfaces/app-configuration.md).

![](https://developer.repebble.com/assets/images/blog/jsconfigure.png)

Thomas also created a cool demo of the configuration utility on [GitHub](https://github.com/pebble-hacks/js-configure-demo).

### What now?

Not sure how to implement a JS configuration view? You can also try out the nifty [SetPebble](http://setpebble.com) site, which auto-generates your JS webview for you based off of values you enter on the SetPebble site.

The instructions on how to do this can be found [here](http://setpebble.com/developers)

Questions? Have an app that uses the JS configuration utility? [Contact us!](https://developer.repebble.com/contact.md)

* * *


---


---

# Two Way Communication With Appmessage

Source: https://developer.repebble.com/blog/2013/09/27/Two-Way-Communication-With-AppMessage/

This is the Pebble Developer Blog. For general Pebble news and announcements, visit the main blog at [repebble.com/blog](https://repebble.com/blog).

- 27 September 2013
- [Thomas Sarlandie](https://developer.repebble.com/blog/authors/thomas/)
- [#makeawesomehappen](https://developer.repebble.com/blog/tags/makeawesomehappen/)
- [Comments](https://developer.repebble.com/blog/2013/09/27/Two-Way-Communication-With-AppMessage.md#comments)

On september 25th, the Pebble User Group met at the Hacker Dojo in Mountain View to discuss two-way communication with Pebble SDK.

The slides are now available for everyone to enjoy - just after the break!

[EMBED]([http://www.slideshare.net/slideshow/embed\_code/26625888](http://www.slideshare.net/slideshow/embed_code/26625888))

Please do share your questions and feedbacks in the comments below.

* * *


---

