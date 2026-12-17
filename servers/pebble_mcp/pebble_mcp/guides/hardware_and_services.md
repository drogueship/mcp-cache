# Hardware, Sensors, Health & Bluetooth

_Sections: 30_

---

# Health

Source: https://developer.repebble.com/guides/alloy/health/

The `Health` class gives Alloy apps access to Pebble Health: current and historical step counts, sleep, calories, distance, detected activities, and heart rate. It was added in SDK 4.33 and requires firmware 4.32 or later.

> **Note** : Health data is only available while the user has Pebble Health enabled in the mobile app, and heart rate metrics additionally require a watch with a heart rate monitor (Pebble Time 2). Well-behaved apps check [availability](#checking-availability) before reading.

All times passed to and returned by the Health API are JavaScript milliseconds — pass `Date` objects or millisecond timestamps.

## Reading Current Values

`Health.metric.get()` returns the current (today's) value of a metric:

```
import Health from "pebble/health";console.log(`Steps today: ${Health.metric.get("step count")}`);console.log(`Heart rate: ${Health.metric.get("heart rate")} BPM`);
```

| Metric | Description |
| --- | --- |
| `"step count"` | Steps taken today |
| `"active seconds"` | Seconds spent active today |
| `"walked distance"` | Distance walked today, in meters |
| `"sleep seconds"` | Seconds slept |
| `"sleep restful seconds"` | Seconds of restful (deep) sleep |
| `"resting calories"` | Resting kilocalories burned today |
| `"active calories"` | Active kilocalories burned today |
| `"heart rate"` | Filtered heart rate, in BPM |
| `"heart rate raw"` | Raw, unfiltered heart rate, in BPM |

## Checking Availability

Not every metric is available on every watch, for every time range, or with the user's current permissions. `Health.metric.accessible()` returns a bitmask of the flags in `Health.access`:

```
import Health from "pebble/health";const now = Date.now();const access = Health.metric.accessible({metric: "heart rate",start: now,end: now});if (access & Health.access.available) {console.log(`Heart rate: ${Health.metric.get("heart rate")} BPM`);}
```

| Flag | Meaning |
| --- | --- |
| `Health.access.available` | Values can be read for the requested range |
| `Health.access.permission` | The user has granted this app access to health data |
| `Health.access.supported` | The watch supports this metric |
| `Health.access.data` | Samples exist in the requested range |

## Querying History

`Health.metric.query()` reads sums and averages over a time range. With no `start` and `end`, it returns today's total:

```
import Health from "pebble/health";// Today's total (same as Health.metric.get for cumulative metrics)const today = Health.metric.query({ metric: "step count" });// Average daily steps over the past weekconst WEEK = 7 \* 24 \* 60 \* 60 \* 1000;const weeklyAverage = Health.metric.query({metric: "step count",start: Date.now() - WEEK,end: Date.now(),aggregation: "average",scope: "daily"});console.log(`Today: ${today}, daily average: ${weeklyAverage}`);
```

| Option | Values | Description |
| --- | --- | --- |
| `metric` | See [metric table](#reading-current-values) | The metric to query. Required. |
| `start`, `end` | `Date` or milliseconds | Time range. Provide both or neither — with neither, the query covers today. |
| `aggregation` | `"sum"` (default), `"average"`, `"min"`, `"max"` | How samples in the range are combined. `min`/`max` are only stored for recent history. |
| `scope` | `"once"` (default), `"daily"`, `"weekly"`, `"weekday or weekend"` | Which days contribute: every day in the range at once, or averaged per-day, per-week, or by weekday/weekend. |

## Health Events

Subscribe to the `"health"` event on the `watch` global to be told when new data arrives. The listener receives a string describing what changed:

```
watch.addEventListener("health", what =\> {if (what === "movement")console.log(`Steps now: ${Health.metric.get("step count")}`);});
```

| Subtype | Meaning |
| --- | --- |
| `"significant"` | All data should be considered outdated (e.g. day rollover) — re-read everything |
| `"movement"` | Step, distance or active-time values changed |
| `"sleep"` | Sleep values changed |
| `"metric"` | A [metric alert](#metric-alerts) threshold was crossed |
| `"heart rate"` | A new heart rate reading is available |
| `"heart rate variability"` | A new heart rate variability reading is available |

## Metric Alerts

Instead of polling, register a threshold with `Health.metric.Alert`. When the metric crosses the threshold, a `"metric"` health event fires:

```
import Health from "pebble/health";const alert = new Health.metric.Alert({metric: "heart rate",threshold: 120});watch.addEventListener("health", what =\> {if (what === "metric")console.log("Heart rate above 120!");});
```

Call `alert.close()` to cancel the alert. Alerts are also disposable, so a `using` declaration closes them automatically at the end of the scope:

```
using alert = new Health.metric.Alert({ metric: "step count", threshold: 10000 });
```

## Activities

Pebble Health detects activities like sleeping, walking and running. `Health.activity.get()` returns a bitmask of what the user is doing right now, and `Health.activity.iterate()` walks through past (or upcoming scheduled) activity sessions:

```
import Health from "pebble/health";// What is the user doing right now?if (Health.activity.get() & Health.activity.run)console.log("Running!");// List today's walks and runsconst DAY = 24 \* 60 \* 60 \* 1000;Health.activity.iterate({activities: Health.activity.walk | Health.activity.run,start: Date.now() - DAY,end: Date.now(),callback(activity, start, end) {const minutes = Math.round((end - start) / 60000);const name = (activity === Health.activity.run) ? "Run" : "Walk";console.log(`${name}: ${minutes} minutes`);return true;// keep iterating; return false to stop}});
```

The available activity constants are `Health.activity.sleep`, `restfulSleep`, `walk`, `run` and `openWorkout`. Use `Health.activity.accessible({activities, start, end})` to check access the same way as for metrics.

## Heart Rate Sampling

By default the system samples heart rate automatically, more often during intense activity and less often at rest. An app that needs more frequent readings can request a shorter sample period (in milliseconds):

```
import Health from "pebble/health";// Request a heart rate sample every secondHealth.heartRate.samplePeriod = 1000;// ...and restore automatic sampling when doneHealth.heartRate.samplePeriod = 0;
```

The system treats the request as a suggestion, and shared use by other apps may result in a different effective rate. Always set the period back to `0` when your app no longer needs fast sampling. If the app exits without doing so, the request lingers for a while — `Health.heartRate.samplePeriodExpiration` reports how long (in milliseconds) it remains in effect.

## Minute-by-Minute History

`Health.history.byMinute()` returns detailed per-minute records:

```
import Health from "pebble/health";const HOUR = 60 \* 60 \* 1000;const minutes = Health.history.byMinute({length: 60,start: Date.now() - HOUR,end: Date.now()});for (const record of minutes) {if (!record)continue;// minutes with no valid data are left undefinedconsole.log(`Steps: ${record.steps}, HR: ${record.heartRate}`);}
```

Each record has `steps`, `orientation`, `vmc` (vector magnitude counts, a measure of movement intensity), `light` (ambient light level) and `heartRate`. The returned array also carries `start` and `end` properties with the actual time range covered.

## Measurement System

To display distances in the user's preferred units, ask which measurement system they chose for a metric in the mobile app:

```
const system = Health.displayMeasurementSystem("walked distance");// "metric", "imperial", or undefined if the user hasn't chosen
```

## See Also

- [_Device Info & App Lifecycle_](https://developer.repebble.com/guides/alloy/device-info.md) — the other `watch` events
- [_Sensors and Input_](https://developer.repebble.com/guides/alloy/sensors-and-input.md) — live accelerometer and battery data


---


---

# Accelerometer

Source: https://developer.repebble.com/guides/events-and-services/accelerometer/

The acceleromter sensor is included in every Pebble watch, and allows collection of acceleration and orientation data in watchapps and watchfaces. Data is available in two ways, each suitable to different types of watchapp:

- Taps events - Fires an event whenever a significant tap or shake of the watch occurs. Useful to 'shake to view' features.

- Data batches - Allows collection of data in batches at specific intervals. Useful for general accelerometer data colleciton.

As a significant source of regular callbacks, the accelerometer should be used as sparingly as possible to allow the watch to sleep and conserve power. For example, receiving data in batches once per second is more power efficient than receiving a single sample 25 times per second.

## About the Pebble Accelerometer

The Pebble accelerometer is oriented according to the diagram below, showing the direction of each of the x, y, and z axes.

![accel-axes](https://developer.repebble.com/assets/images/guides/pebble-apps/sensors/accel.png)

In the API, each axis value contained in an [`AccelData`](https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService.md#AccelData "AccelData") sample is measured in milli-Gs. The accelerometer is calibrated to measure a maximum acceleration of ±4G. Therefore, the range of possible values for each axis is -4000 to +4000.

The [`AccelData`](https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService.md#AccelData "AccelData") sample object also contains a `did_vibrate` field, set to `true` if the vibration motor was active during the sample collection. This could possibly contaminate those samples due to onboard vibration, so they should be discarded. Lastly, the `timestamp` field allows tracking of obtained accelerometer data over time.

## Using Taps

Adding a subscription to tap events allows a developer to react to any time the watch is tapped or experiences a shake along one of three axes. Tap events are received by registering an [`AccelTapHandler`](https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService.md#AccelTapHandler "AccelTapHandler") function, such as the one below:

```
static void accel\_tap\_handler(AccelAxisType axis, int32\_t direction) {// A tap event occured}
```

The `axis` parameter describes which axis the tap was detected along. The `direction` parameter is set to `1` for the positive direction, and `-1` for the negative direction.

A subscription can be added or removed at any time. While subscribed, `accel_tap_handler` will be called whenever a tap event is fired by the accelerometer. Adding a subscription is simple:

```
// Subscribe to tap eventsaccel\_tap\_service\_subscribe(accel\_tap\_handler);
```

```
// Unsubscribe from tap eventsaccel\_tap\_service\_unsubscribe();
```

## Using Data Batches

Accelerometer data can be received in batches at a chosen sampling rate by subscribing to the Accelerometer Data Service at any time:

```
uint32\_t num\_samples = 3;// Number of samples per batch/callback// Subscribe to batched data eventsaccel\_data\_service\_subscribe(num\_samples, accel\_data\_handler);
```

The [`AccelDataHandler`](https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService.md#AccelDataHandler "AccelDataHandler") function (called `accel_data_handler` in the example above) is called when a new batch of data is ready for consumption by the watchapp. The rate at which these occur is dictated by two things:

- The sampling rate - The number of samples the accelerometer device measures per second. One value chosen from the [`AccelSamplingRate`](https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService.md#AccelSamplingRate "AccelSamplingRate") `enum`.

- The number of samples per batch.

Some simple math will determine how often the callback will occur. For example, at the [`ACCEL_SAMPLING_50HZ`](https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService.md#ACCEL_SAMPLING_50HZ "ACCEL\_SAMPLING\_50HZ") sampling rate, and specifying 10 samples per batch will result in five calls per second.

When an event occurs, the acceleromater data can be read from the [`AccelData`](https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService.md#AccelData "AccelData") pointer provided in the callback. An example reading the first set of values is shown below:

```
static void accel\_data\_handler(AccelData \*data, uint32\_t num\_samples) {// Read sample 0's x, y, and z valuesint16\_t x = data[0].x;int16\_t y = data[0].y;int16\_t z = data[0].z;// Determine if the sample occured during vibration, and when it occuredbool did\_vibrate = data[0].did\_vibrate;uint64\_t timestamp = data[0].timestamp;if(!did\_vibrate) {// Print it outAPP\_LOG(APP\_LOG\_LEVEL\_INFO, "t: %llu, x: %d, y: %d, z: %d",timestamp, x, y, z);} else {// Discard with a warningAPP\_LOG(APP\_LOG\_LEVEL\_WARNING, "Vibration occured during collection");}}
```

The code above will output the first sample in each batch to app logs, which will look similar to the following:

```
[15:33:18] -data-service.c:21> t: 1449012797098, x: -111, y: -280, z: -1153
[15:33:18] -data-service.c:21> t: 1449012797305, x: -77, y: 40, z: -1014
[15:33:18] -data-service.c:21> t: 1449012797507, x: -60, y: 4, z: -1080
[15:33:19] -data-service.c:21> t: 1449012797710, x: -119, y: -55, z: -921
[15:33:19] -data-service.c:21> t: 1449012797914, x: 628, y: 64, z: -506
```


---


---

# Compass

Source: https://developer.repebble.com/guides/events-and-services/compass/

The [`CompassService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md "CompassService") combines data from Pebble's accelerometer and magnetometer to automatically calibrate the compass and produce a [`CompassHeading`](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassHeading "CompassHeading"), containing an angle measured relative to magnetic north.

The compass service provides magnetic north and information about its status and accuracy through the [`CompassHeadingData`](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassHeadingData "CompassHeadingData") structure.

## Calibration

The compass service requires an initial calibration before it can return accurate results. Calibration is performed automatically by the system when first required. The [`compass_status`](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassHeadingData "CompassHeadingData") field indicates whether the compass service is calibrating. To help the calibration process, the app should show a message to the user asking them to move their wrists in different directions.

Refer to the [compass example](https://github.com/pebble-examples/feature-compass) for an example of how to implement this screen.

Calibration only runs while at least one app is subscribed to the compass service. If all apps unsubscribe before calibration is complete, the calibration is discarded and will start again from scratch the next time an app subscribes. Once calibration succeeds, it is saved for future reuse by all apps without recalibration. Putting the pebble on charge deletes any saved calibration.

## Magnetic North and True North

Depending on the user's location on Earth, the measured heading towards magnetic north and true north can significantly differ. This is due to magnetic variation, also known as 'declination'.

Pebble does not automatically correct the magnetic heading to return a true heading, but the API is designed so that this feature can be added in the future and the app will be able to automatically take advantage of it.

For a more precise heading, use the `magnetic_heading` field of [`CompassHeadingData`](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassHeadingData "CompassHeadingData") and use a webservice to retrieve the declination at the user's current location. Otherwise, use the `true_heading` field. This field will contain the `magnetic_heading` if declination is not available, or the true heading if declination is available. The field `is_declination_valid` will be true when declination is available. Use this information to tell the user whether the app is showing magnetic north or true north.

![Declination illustrated](https://developer.repebble.com/assets/images/guides/pebble-apps/sensors/declination.gif)

> To see the true extent of declination, see how declination has [changed over time](http://maps.ngdc.noaa.gov/viewers/historical_declination/).

## Battery Considerations

Using the compass will turn on both Pebble's magnetometer and accelerometer. Those two devices will have a slight impact on battery life. A much more significant battery impact will be caused by redrawing the screen too often or performing CPU-intensive work every time the compass heading is updated.

Use [`compass_service_subscribe()`](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#compass_service_subscribe "compass\_service\_subscribe") if the app only needs to update its UI when new compass data is available, or else use [`compass_service_peek()`](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#compass_service_peek "compass\_service\_peek") if this happens much less frequently.

## Defining "Up" on Pebble

Compass readings are always relative to the current orientation of Pebble. Using the accelerometer, the compass service figures out which direction the user is facing.

![Compass Orientation](https://developer.repebble.com/assets/images/guides/pebble-apps/sensors/compass-orientation.png)

The best orientation to encourage users to adopt while using a compass-enabled watchapp is with the top of the watch parallel to the ground. If the watch is raised so that the screen is facing the user, the plane will now be perpedicular to the screen, but still parallel to the ground.

## Angles and Degrees

The magnetic heading value is presented as a number between 0 and TRIG\_MAX\_ANGLE (65536). This range is used to give a higher level of precision for drawing commands, which is preferable to using only 360 degrees.

If you imagine an analogue clock face on your Pebble, the magnetic heading is the position of magnetic North on that face, measured clockwise from the 12 o'clock position. For example, if North is at 3 o'clock the value is 90 degrees, and if North is at 9 o'clock it is 270 degrees. This makes it easy to draw a needle pointing North: rotate it clockwise by `magnetic_heading`.

As a result, the value increases as you turn the watch counter clockwise, which is the opposite of a compass bearing. To get the direction the top of the watch is facing, measured clockwise from North as on a compass, subtract the value from [`TRIG_MAX_ANGLE`](https://developer.repebble.com/docs/c/Foundation/Math.md#TRIG_MAX_ANGLE "TRIG\_MAX\_ANGLE"):

```
int bearing = TRIG\_MAX\_ANGLE - heading\_data.magnetic\_heading;
```

For example, with the top of the watch facing East, North is at 9 o'clock, so `magnetic_heading` is 270 degrees and `bearing` is 90 degrees.

You can convert either value to degrees using the helper function [`TRIGANGLE_TO_DEG()`](https://developer.repebble.com/docs/c/Foundation/Math.md#TRIGANGLE_TO_DEG "TRIGANGLE\_TO\_DEG"):

```
int degrees = TRIGANGLE\_TO\_DEG(TRIG\_MAX\_ANGLE - heading\_data.magnetic\_heading);
```

## Subscribing to Compass Data

Compass heading events can be received in a watchapp by subscribing to the [`CompassService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md "CompassService"):

```
// Subscribe to compass heading updatescompass\_service\_subscribe(compass\_heading\_handler);
```

The provided [`CompassHeadingHandler`](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassHeadingHandler "CompassHeadingHandler") function (called `compass_heading_handler` above) can be used to read the state of the compass, and the current heading if it is available. This value is given in the range of `0` to [`TRIG_MAX_ANGLE`](https://developer.repebble.com/docs/c/Foundation/Math.md#TRIG_MAX_ANGLE "TRIG\_MAX\_ANGLE") to preserve precision, and so it can be converted using the [`TRIGANGLE_TO_DEG()`](https://developer.repebble.com/docs/c/Foundation/Math.md#TRIGANGLE_TO_DEG "TRIGANGLE\_TO\_DEG") macro:

```
static void compass\_heading\_handler(CompassHeadingData heading\_data) {// Is the compass calibrated?switch(heading\_data.compass\_status) {case CompassStatusDataInvalid:APP\_LOG(APP\_LOG\_LEVEL\_INFO, "Not yet calibrated.");break;case CompassStatusCalibrating:APP\_LOG(APP\_LOG\_LEVEL\_INFO, "Calibration in progress. Heading is %ld",TRIGANGLE\_TO\_DEG(TRIG\_MAX\_ANGLE - heading\_data.magnetic\_heading));break;case CompassStatusCalibrated:APP\_LOG(APP\_LOG\_LEVEL\_INFO, "Calibrated! Heading is %ld",TRIGANGLE\_TO\_DEG(TRIG\_MAX\_ANGLE - heading\_data.magnetic\_heading));break;}}
```

By default, the callback will be triggered whenever the heading changes by one degree. To reduce the frequency of updates, change the threshold for heading changes by setting a heading filter:

```
// Only notify me when the heading has changed by more than 5 degrees.compass\_service\_set\_heading\_filter(DEG\_TO\_TRIGANGLE(5));
```

## Unsubscribing From Compass Data

When the app is done using the compass, stop receiving callbacks by unsubscribing:

```
compass\_service\_unsubscribe();
```

## Peeking at Compass Data

To fetch a compass heading, simply peek to get a single sample:

```
// Peek to get dataCompassHeadingData data;compass\_service\_peek(&data);
```

If not already subscribed, this temporarily subscribes the app to the compass service without a handler.

WARNING: Regardless of if you were already subscribed with a handler or not, calling `compass_service_peek()` sets a timer to unsubscribe after 11 seconds (refreshed on each call).

> Similar to the subscription-provided data, the app should examine the peeked [`CompassHeadingData`](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassHeadingData "CompassHeadingData") to determine if it is valid (i.e. the compass is calibrated). Note that as calibration requires an active subscription, and calibration can take longer than 11 seconds, to calibrate while only using peek you must keep calling `compass_service_peek()` over time to refresh its unsubscribe timer until calibration is successful.


---


---

# Heart Rate Monitor

Source: https://developer.repebble.com/guides/events-and-services/hrm/

The Pebble Time 2 and Pebble 2 (excluding SE model) [_devices_](https://developer.repebble.com/guides/tools-and-resources/hardware-information.md) include a heart rate monitor. This guide will demonstrate how to use the [`HealthService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md "HealthService") API to retrieve information about the user's current, and historical heart rates. See the platform support table in [_Hardware Information_](https://developer.repebble.com/guides/tools-and-resources/hardware-information.md#platform-support) for which watches have a heart rate monitor.

If you aren't already familiar with the [`HealthService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md "HealthService"), we recommended that you read the [_Health guide_](https://developer.repebble.com/guides/events-and-services/health.md) before proceeding.

## Enable Health Data

Before your application is able to access the heart rate information, you will need to add `heath` to the `capabilities` array in your applications `package.json` file.

```
{..."pebble": {..."capabilities": ["health"],...}}
```

## Data Quality

Heart rate sensors aren't perfect, and their readings can be affected by improper positioning, environmental factors and excessive movement. The raw data from the HRM sensor contains a metric to indicate the quality of the readings it receives.

The HRM API provides a raw BPM reading ([`HealthMetricHeartRateRawBPM`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricHeartRateRawBPM "HealthMetricHeartRateRawBPM")) and a filtered reading ([`HealthMetricHeartRateBPM`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricHeartRateBPM "HealthMetricHeartRateBPM")). This filtered value minimizes the effect of hand movement and improper sensor placement, by removing the bad quality readings. This filtered data makes it easy for developers to integrate in their applications, without needing to filter the data themselves.

## Obtaining the Current Heart Rate

To obtain the current heart rate, you should first check whether the [`HealthMetricHeartRateBPM`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricHeartRateBPM "HealthMetricHeartRateBPM") is available by using the [`health_service_metric_accessible`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_metric_accessible "health\_service\_metric\_accessible") method.

Then you can obtain the current heart rate using the [`health_service_peek_current_value`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_peek_current_value "health\_service\_peek\_current\_value") method:

```
HealthServiceAccessibilityMask hr = health\_service\_metric\_accessible(HealthMetricHeartRateBPM, time(NULL), time(NULL));if (hr & HealthServiceAccessibilityMaskAvailable) {HealthValue val = health\_service\_peek\_current\_value(HealthMetricHeartRateBPM);if(val \> 0) {// Display HRM valuestatic char s\_hrm\_buffer[8];snprintf(s\_hrm\_buffer, sizeof(s\_hrm\_buffer), "%lu BPM", (uint32\_t)val);text\_layer\_set\_text(s\_hrm\_layer, s\_hrm\_buffer);}}
```

> **Note** this value is averaged from readings taken over the past minute, but due to the [sampling rate](#heart-rate-sample-periods) and our data filters, this value could be several minutes old. Use `HealthMetricHeartRateRawBPM` for the raw, unfiltered value.

## Subscribing to Heart Rate Updates

The user's heart rate can also be monitored via an event subscription, in a similar way to the other health metrics. If you wanted your watchface to update the displayed heart rate every time the HRM takes a new reading, you could use the [`health_service_events_subscribe`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_events_subscribe "health\_service\_events\_subscribe") method.

```
static void prv\_on\_health\_data(HealthEventType type, void \*context) {// If the update was from the Heart Rate Monitor, query itif (type == HealthEventHeartRateUpdate) {HealthValue value = health\_service\_peek\_current\_value(HealthMetricHeartRateBPM);// Display the heart rate}}static void prv\_init(void) {// Subscribe to health event handlerhealth\_service\_events\_subscribe(prv\_on\_health\_data, NULL);// ...}
```

> **Note** The frequency of these updates does not directly correlate to the sensor sampling rate.

## Heart Rate Sample Periods

The default sample period is 10 minutes, but the system automatically controls the HRM sample rate based on the level of user activity. It increases the sampling rate during intense activity and reduces it again during inactivity. This aims to provide the optimal battery usage.

### Battery Considerations

Like all active sensors, accelerometer, backlight etc, the HRM sensor will have a negative affect on battery life. It's important to consider this when using the APIs within your application.

By default the system will automatically control the heart rate sampling period for the optimal balance between update frequency and battery usage. In addition, the APIs have been designed to allow developers to retrieve values for the most common use cases with minimal impact on battery life.

### Altering the Sampling Period

Developers can request a specific sampling rate using the [`health_service_set_heart_rate_sample_period`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_set_heart_rate_sample_period "health\_service\_set\_heart\_rate\_sample\_period") method. The system will use this value as a suggestion, but does not guarantee that value will be used. The actual sampling period may be greater or less due to other apps that require input from the sensor, or data quality issues.

The shortest period you can currently specify is `1` second, and the longest period you can specify is `600` seconds (10 minutes).

In this example, we will sample the heart rate monitor every second:

```
// Set the heart rate monitor to sample every secondbool success = health\_service\_set\_heart\_rate\_sample\_period(1);
```

> **Note** This does not mean that you can peek the current value every second, only that the sensor will capture more samples.

### Resetting the Sampling Period

Developers **must** reset the heart rate sampling period when their application exits. Failing to do so may result in the heart rate monitor continuing at the increased rate for a period of time, even after your application closes. This is fundamentally different to other Pebble sensors and was designed so that applications which a reliant upon high sampling rates can be temporarily interupted for notifications, or music, without affecting the sensor data.

```
// Reset the heart rate sampling period to automatichealth\_service\_set\_heart\_rate\_sample\_period(0);
```

## Heart Rate Variability

Since firmware 4.32, watches whose heart rate sensor supports it (currently the Pebble Time 2) can also report heart rate variability (HRV) as peak-to-peak intervals (PPI). Unlike the BPM metrics, HRV data is only collected while an app explicitly requests it.

To start collecting HRV readings, request an HRV sample period with [`health_service_set_hrv_sample_period`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_set_hrv_sample_period "health\_service\_set\_hrv\_sample\_period"). While any app holds an HRV sample period, the sensor collects HRV alongside heart rate, and a [`HealthEventHRVUpdate`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthEventHRVUpdate "HealthEventHRVUpdate") event is delivered to health service subscribers each time a new reading is available. Read the most recent interval with [`health_service_peek_hrv_ppi_ms`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_peek_hrv_ppi_ms "health\_service\_peek\_hrv\_ppi\_ms"), which returns the PPI in milliseconds, or `0` if no reading is available yet:

```
static void prv\_on\_health\_data(HealthEventType type, void \*context) {if (type == HealthEventHRVUpdate) {uint16\_t ppi = health\_service\_peek\_hrv\_ppi\_ms();if (ppi \> 0) {// Display the peak-to-peak interval}}}static void prv\_init(void) {// Subscribe to health event handlerhealth\_service\_events\_subscribe(prv\_on\_health\_data, NULL);// Collect an HRV reading every 10 secondshealth\_service\_set\_hrv\_sample\_period(10);}
```

The HRV and heart rate sample periods are independent requests that share the app's single sensor subscription: both may be active at once, the sensor is driven at the shorter of the two periods, and setting one period to `0` clears only that request. As with the heart rate sample period, reset the HRV sample period when your application no longer needs it:

```
// Stop requesting HRV samplinghealth\_service\_set\_hrv\_sample\_period(0);
```

## Obtaining Historical Data

If your application is using heart rate information, it may also want to obtain historical data to compare it against. In this section we'll look at how you can use the `health_service_aggregate` functions to obtain relevant historic data.

Before requesting historic/aggregate data for a specific time period, you should ensure that it is available using the [`health_service_metric_accessible`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_metric_accessible "health\_service\_metric\_accessible") method.

Then we'll use the [`health_service_aggregate_averaged`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_aggregate_averaged "health\_service\_aggregate\_averaged") method to obtain the average daily heart rate over the last 7 days.

```
// Obtain history for last 7 daystime\_t end\_time = time(NULL);time\_t start\_time = end\_time - (7 \* SECONDS\_PER\_DAY);HealthServiceAccessibilityMask hr = health\_service\_metric\_accessible(HealthMetricHeartRateBPM, start\_time, end\_time);if (hr & HealthServiceAccessibilityMaskAvailable) {uint32\_t weekly\_avg\_hr = health\_service\_aggregate\_averaged(HealthMetricHeartRateBPM,start\_time, end\_time,HealthAggregationAvg, HealthServiceTimeScopeDaily);}
```

You can also query the average `min` and `max` heart rates, but only within the past two hours (maximum). This limitation is due to very limited storage capacity on the device, but the implementation may change in the future.

```
// Obtain history for last 1 hourtime\_t end\_time = time(NULL);time\_t start\_time = end\_time - SECONDS\_PER\_HOUR;HealthServiceAccessibilityMask hr = health\_service\_metric\_accessible(HealthMetricHeartRateBPM, start\_time, end\_time);if (hr & HealthServiceAccessibilityMaskAvailable) {uint32\_t min\_hr = health\_service\_aggregate\_averaged(HealthMetricHeartRateBPM,start\_time, end\_time,HealthAggregationMin, HealthServiceTimeScopeOnce);uint32\_t max\_hr = health\_service\_aggregate\_averaged(HealthMetricHeartRateBPM,start\_time, end\_time,HealthAggregationMax, HealthServiceTimeScopeOnce);}
```

## Read Per-Minute History

The [`HealthMinuteData`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMinuteData "HealthMinuteData") structure contains multiple types of activity-related data that are recorded in a minute-by-minute fashion. Although this structure now contains HRM readings, it does not contain information about the quality of those readings.

> **Note** Please refer to the [_Health Guide_](https://developer.repebble.com/guides/events-and-services/health.md#read-per-minute-history) for futher information.

## Next Steps

This guide covered the basics of how to interact with realtime and historic heart information. We encourage you to further explore the [`HealthService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md "HealthService") documentation, and integrate it into your next project.


---


---

# Microphone

Source: https://developer.repebble.com/guides/events-and-services/microphone/

On the `emery`, `flint` and `gabbro` platforms, the Microphone API gives watchapps the raw audio, not just a transcription like [_Dictation_](https://developer.repebble.com/guides/events-and-services/dictation.md) does. There are two ways to use it:

- **Streaming to the phone** with [`mic_stream_to_phone_start()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_stream_to_phone_start "mic\_stream\_to\_phone\_start"). The watch compresses the audio and sends it to the app's PebbleKit JS, which receives 16 kHz, 16-bit mono PCM. Use this when the processing happens on the phone or in the cloud, for example speech recognition, recording or audio analysis.
- **Capturing on the watch** with [`mic_capture_start()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_capture_start "mic\_capture\_start"). The app receives 16 kHz, 16-bit mono PCM samples in a callback on the watch. Use this for processing that happens on the watch, for example level meters, tuners or clap detection.

The Microphone API needs SDK 4.44 and firmware 4.44.3 or later. It isn't available on the older `basalt`, `chalk` and `diorite` platforms, even though those watches have a microphone for dictation, or on `aplite`, which has no microphone.

## Requirements

Both parts of the API have the same rules:

- **Only foreground watchapps** can use the microphone. Watchfaces get [`MicStreamStartErrWatchface`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicStreamStartErrWatchface "MicStreamStartErrWatchface") or [`MicCaptureStartErrWatchface`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicCaptureStartErrWatchface "MicCaptureStartErrWatchface"), and background workers can't use the API.
- **Only one user at a time.** An app can stream or capture, but not both at once. While the system uses the microphone, for example for dictation, a start returns a `Busy` error.
- **The app must declare the `WatchMicrophone` permission** , and the user must allow it in the Pebble mobile app.
- **The system shows a "Listening" indicator** at the bottom of the screen while the microphone is on. This shrinks the unobstructed area, so lay out the app with [`layer_get_unobstructed_bounds()`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_get_unobstructed_bounds "layer\_get\_unobstructed\_bounds"). See [The Listening Indicator](#the-listening-indicator).
- **The microphone stops when the app loses focus** , for example when a notification appears. The app is told why through its `stopped` handler. Starting again is up to the app.

## Declaring the Permission

Add `WatchMicrophone` to `usesPermissions` in the `pebble` block of `package.json`:

```
"pebble": {"usesPermissions": ["WatchMicrophone"]}
```

Permissions need `manifestVersion` 2, which is the default since SDK 4.44. Don't set `"manifestVersion": 1`: the phone never allows the microphone for a version 1 app. The build warns when an app calls [`mic_capture_start()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_capture_start "mic\_capture\_start") or [`mic_stream_to_phone_start()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_stream_to_phone_start "mic\_stream\_to\_phone\_start") without declaring the permission.

See [_Using and Writing Plugins_](https://developer.repebble.com/guides/plugins/preview.md) for how permissions work in the Pebble mobile app. Depending on the user's permission settings, the microphone is allowed straight away or needs the user's approval. A start doesn't wait for an answer: while the permission still needs approval, the start is refused, and the user can allow it on the app's page in the Pebble app. The user can take the permission away at any time, which also stops a running stream or capture.

For capture, the phone syncs the grant to the watch, where it stays until the phone updates it, so capture works without a phone connection once the grant has been synced.

## Streaming to PebbleKit JS

### Starting a Stream on the Watch

Call [`mic_stream_to_phone_start()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_stream_to_phone_start "mic\_stream\_to\_phone\_start") with a [`MicStreamHandlers`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicStreamHandlers "MicStreamHandlers"). The `stopped` handler is required. The `started` handler is optional and is called once the phone accepts the stream:

```
static void stream\_started(void \*context) {text\_layer\_set\_text(s\_status\_layer, "Listening...");}static void stream\_stopped(MicStreamStopReason reason, void \*context) {switch (reason) {case MicStreamStopReasonFocusLost:text\_layer\_set\_text(s\_status\_layer, "Paused");break;case MicStreamStopReasonPhone:text\_layer\_set\_text(s\_status\_layer, "Phone ended the stream");break;default:text\_layer\_set\_text(s\_status\_layer, "Stopped");break;}}static void start\_streaming(void) {const MicStreamStartResult result = mic\_stream\_to\_phone\_start((MicStreamHandlers){.started = stream\_started,.stopped = stream\_stopped,},NULL);if (result != MicStreamStartOk) {APP\_LOG(APP\_LOG\_LEVEL\_WARNING, "Couldn't stream: %d", (int)result);}}
```

[`MicStreamStartOk`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicStreamStartOk "MicStreamStartOk") only means the request was sent. The phone can still refuse it: when the user hasn't allowed the microphone, when the app has no PebbleKit JS, or when its PebbleKit JS hasn't fired `ready` within about 6 seconds. In that case `stopped` is called with [`MicStreamStopReasonPhone`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicStreamStopReasonPhone "MicStreamStopReasonPhone").

Call [`mic_stream_to_phone_stop()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_stream_to_phone_stop "mic\_stream\_to\_phone\_stop") to end the stream. Stopping it yourself doesn't call `stopped`. [`mic_stream_to_phone_is_active()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_stream_to_phone_is_active "mic\_stream\_to\_phone\_is\_active") returns `true` from a successful start until the stream ends.

The `stopped` handler tells the app why the stream ended:

| Reason | Meaning |
| --- | --- |
| [`MicStreamStopReasonStopped`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicStreamStopReasonStopped "MicStreamStopReasonStopped") | The app stopped the stream. |
| [`MicStreamStopReasonFocusLost`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicStreamStopReasonFocusLost "MicStreamStopReasonFocusLost") | The app lost focus, for example to a notification. |
| [`MicStreamStopReasonInterrupted`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicStreamStopReasonInterrupted "MicStreamStopReasonInterrupted") | The system took the microphone, for example for dictation. |
| [`MicStreamStopReasonPhone`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicStreamStopReasonPhone "MicStreamStopReasonPhone") | The phone refused, stopped or lost the stream. |
| [`MicStreamStopReasonError`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicStreamStopReasonError "MicStreamStopReasonError") | An unexpected error. |

### Receiving the Audio in PebbleKit JS

The phone only accepts a stream for the running app's PebbleKit JS, once it has fired `ready`. The audio arrives as three events:

| Event | Properties | Meaning |
| --- | --- | --- |
| `audiostreamstart` | `sampleRate` (`16000`), `format` (`'pcm16le'`) | The stream has started. |
| `audiostream` | `data` (`ArrayBuffer`) | About 100 ms of audio. |
| `audiostreamstop` | | The stream has ended. Any remaining audio was delivered first. |

`data` holds signed 16-bit little-endian mono samples, so read it with an `Int16Array`:

```
var chunks = [];Pebble.addEventListener('audiostreamstart', function(e) {console.log('Streaming at ' + e.sampleRate + ' Hz');chunks = [];});Pebble.addEventListener('audiostream', function(e) {var samples = new Int16Array(e.data);chunks.push(samples);});Pebble.addEventListener('audiostreamstop', function(e) {console.log('Received ' + chunks.length + ' chunks');// Send the recording to a server, run speech recognition, etc.});
```

To reach a server with the audio, the app also needs to declare `Internet` for that domain in `usesPermissions`.

The watch compresses the audio with Speex at about 10 kbps before sending it to the phone, which is tuned for speech.

## Capturing on the Watch

### Starting Capture

Call [`mic_capture_start()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_capture_start "mic\_capture\_start") with a [`MicCaptureHandlers`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicCaptureHandlers "MicCaptureHandlers"). Both handlers are required. Capture starts right away when the call succeeds:

```
static void capture\_data(const int16\_t \*samples, size\_t sample\_count,void \*context) {// Find the peak level of this 20 ms frameint32\_t peak = 0;for (size\_t i = 0; i \< sample\_count; i++) {const int32\_t level = abs(samples[i]);if (level \> peak) {peak = level;}}s\_peak = peak;layer\_mark\_dirty(s\_meter\_layer);}static void capture\_stopped(MicCaptureStopReason reason, void \*context) {if (reason == MicCaptureStopReasonPermissionRevoked) {text\_layer\_set\_text(s\_status\_layer, "Microphone not allowed");}}static void start\_capture(void) {const MicCaptureStartResult result = mic\_capture\_start((MicCaptureHandlers){.data = capture\_data,.stopped = capture\_stopped,},NULL);if (result == MicCaptureStartErrPermissionDenied) {text\_layer\_set\_text(s\_status\_layer,"Allow the microphone in the Pebble app");} else if (result != MicCaptureStartOk) {APP\_LOG(APP\_LOG\_LEVEL\_WARNING, "Couldn't capture: %d", (int)result);}}
```

The `data` handler runs on the app task and receives 320 samples (20 ms at [`MIC_CAPTURE_SAMPLE_RATE`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MIC_CAPTURE_SAMPLE_RATE "MIC\_CAPTURE\_SAMPLE\_RATE"), 16 kHz) each time. The samples are only valid during the callback, so copy them if they're needed later. If the app takes too long to handle a frame, later frames are dropped, so keep the handler short.

Call [`mic_capture_stop()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_capture_stop "mic\_capture\_stop") to end capture. Stopping it yourself doesn't call `stopped`, and it's safe to call when nothing is being captured. [`mic_capture_is_active()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_capture_is_active "mic\_capture\_is\_active") returns whether capture is running.

### Start Errors and Stop Reasons

[`mic_capture_start()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_capture_start "mic\_capture\_start") returns one of:

| Result | Meaning |
| --- | --- |
| [`MicCaptureStartOk`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicCaptureStartOk "MicCaptureStartOk") | Capture has started. |
| [`MicCaptureStartErrBusy`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicCaptureStartErrBusy "MicCaptureStartErrBusy") | The microphone is already in use, by this app or the system. |
| [`MicCaptureStartErrNotForeground`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicCaptureStartErrNotForeground "MicCaptureStartErrNotForeground") | The app isn't in the foreground. |
| [`MicCaptureStartErrInvalidArgs`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicCaptureStartErrInvalidArgs "MicCaptureStartErrInvalidArgs") | A handler is missing. |
| [`MicCaptureStartErrWatchface`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicCaptureStartErrWatchface "MicCaptureStartErrWatchface") | Watchfaces can't capture. |
| [`MicCaptureStartErrUnavailable`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicCaptureStartErrUnavailable "MicCaptureStartErrUnavailable") | The platform doesn't support the Microphone API. |
| [`MicCaptureStartErrPermissionDenied`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicCaptureStartErrPermissionDenied "MicCaptureStartErrPermissionDenied") | The user hasn't allowed the microphone, or the grant hasn't been synced yet. |
| [`MicCaptureStartErrNoMemory`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicCaptureStartErrNoMemory "MicCaptureStartErrNoMemory") | Not enough memory to start capture. |

The `stopped` handler is only called when capture ends without the app asking:

| Reason | Meaning |
| --- | --- |
| [`MicCaptureStopReasonFocusLost`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicCaptureStopReasonFocusLost "MicCaptureStopReasonFocusLost") | The app lost focus, for example to a notification. |
| [`MicCaptureStopReasonInterrupted`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicCaptureStopReasonInterrupted "MicCaptureStopReasonInterrupted") | The system took the microphone, for example for dictation. |
| [`MicCaptureStopReasonPermissionRevoked`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicCaptureStopReasonPermissionRevoked "MicCaptureStopReasonPermissionRevoked") | The user took away the microphone permission. |

## The Listening Indicator

While the microphone is on, the system shows an indicator at the bottom of the screen, so the user always knows that the app is listening. The app can't cover or dismiss it.

#### emery

#### flint

#### gabbro

 ![](https://developer.repebble.com/assets/images/guides/sensors-and-input/microphone/memo~emery.gif)

 ![](https://developer.repebble.com/assets/images/guides/sensors-and-input/microphone/memo~flint.gif)

 ![](https://developer.repebble.com/assets/images/guides/sensors-and-input/microphone/memo~gabbro.gif)

- On `emery` and `flint`, a "Listening..." bar slides up from the bottom of the screen. After 3 seconds it shrinks into a square in the bottom-left corner, which stays until the microphone stops.
- On `gabbro`, a red dome with a microphone icon rises from the bottom edge and stays as it is.

The indicator reserves the bottom of the screen through the unobstructed area, the same way Timeline Quick View does on watchfaces. The reserved height doesn't change when the bar shrinks, so an app laid out with [`layer_get_unobstructed_bounds()`](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_get_unobstructed_bounds "layer\_get\_unobstructed\_bounds") moves once when the microphone starts and once when it stops. The app redraws automatically whenever the unobstructed area changes. See [_Unobstructed Area_](https://developer.repebble.com/guides/user-interfaces/unobstructed-area.md).

### Showing a Status Next to the Indicator

Once the bar has shrunk into the corner, the rest of the reserved strip shows the app again. [`layer_get_mic_accessory_bounds()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#layer_get_mic_accessory_bounds "layer\_get\_mic\_accessory\_bounds") returns that area, to the right of the square, in a layer's coordinates. It's the place for a short status, such as the elapsed time and level meter in the memo app above:

```
static void canvas\_update\_proc(Layer \*layer, GContext \*ctx) {// The main layout goes in the unobstructed areaconst GRect bounds = layer\_get\_unobstructed\_bounds(layer);draw\_title(ctx, bounds);GRect accessory;if (layer\_get\_mic\_accessory\_bounds(layer, &accessory)) {// Next to the indicator, with some padding from the squaredraw\_status(ctx, grect\_inset(accessory, GEdgeInsets(0, 8)));} else if (mic\_capture\_is\_active()) {// No room next to the indicator, as on gabbro: use the main layoutdraw\_status(ctx, GRect(bounds.origin.x, bounds.origin.y + bounds.size.h - 40,bounds.size.w, 30));}}
```

- Draw in the area whenever the function returns `true`. The full bar covers it at first and uncovers it as it shrinks, so there's nothing to time.
- The area keeps the bar's height while the indicator slides in and out, so what's drawn in it moves with the indicator. The app redraws on every step, as it does for any unobstructed area change.
- It returns `true` from the moment the microphone starts until the indicator has slid away, so an app that falls back to its main layout when it returns `false` never shows the status in both places.
- The area is clipped to the layer's sides, but not to its top or bottom. A layer next to an [`ActionBarLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md "ActionBarLayer") gets the part up to the action bar.
- On `gabbro` it always returns `false`, because the dome leaves no room beside it. Show the status in the main layout instead, as in the `else` branch above.
- The area is small, about 160 by 38 pixels on `emery` and 114 by 30 pixels on `flint`, so keep the content short.

## Detecting Microphone Support

The Microphone API only works on `emery`, `flint` and `gabbro`. Checking `PBL_MICROPHONE` isn't enough on its own, because it's also defined on `basalt`, `chalk` and `diorite`, which only support dictation. Those platforms also define `PBL_SDK_FROZEN`, so check both at compile time:

```
#if defined(PBL\_MICROPHONE) && !defined(PBL\_SDK\_FROZEN)start\_capture();#elsetext\_layer\_set\_text(s\_status\_layer, "No microphone");#endif
```

On the other platforms the functions still compile, but [`mic_stream_to_phone_start()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_stream_to_phone_start "mic\_stream\_to\_phone\_start") and [`mic_capture_start()`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_capture_start "mic\_capture\_start") always return [`MicStreamStartErrUnavailable`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicStreamStartErrUnavailable "MicStreamStartErrUnavailable") and [`MicCaptureStartErrUnavailable`](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicCaptureStartErrUnavailable "MicCaptureStartErrUnavailable"), so apps that call the API on every platform can check the return value instead.

## Testing in the Emulator

The emulator supports both streaming and capture with pebble-tool 5.1.0 or later. Use `pebble emu-mic` to feed audio into the emulated microphone while the app listens:

```
$ pebble emu-mic # a 440 Hz tone$ pebble emu-mic --tone 1000 # a 1 kHz tone$ pebble emu-mic --noise # white noise$ pebble emu-mic --file speech.wav # a WAV file; add --loop to repeat it$ pebble emu-mic --live # your computer's microphone
```

The emulator allows `WatchMicrophone` for every app that declares it. Use `pebble emu-permission` to try out a refusal, or the user taking away the permission while the app is listening:

```
$ pebble emu-permission WatchMicrophone --deny$ pebble emu-permission WatchMicrophone --grant$ pebble emu-permission WatchMicrophone --reset
```

`--live` needs pebble-tool's optional `mic` extra, and on Linux also `libportaudio2`.

## Battery Considerations

Keeping the microphone on uses a lot of power. Streaming also keeps the Bluetooth connection busy. Only listen while the user is actively using the feature, and stop the microphone as soon as it's no longer needed.


---


---

# Speaker

Source: https://developer.repebble.com/guides/events-and-services/speaker/

On hardware platforms with a built-in speaker, the Speaker API gives apps four different ways to make sound (see the platform support table in [_Hardware Information_](https://developer.repebble.com/guides/tools-and-resources/hardware-information.md#platform-support) for which watches have a speaker):

- A **one-shot tone** , for short beeps and confirmation sounds.
- A **note sequence** , for monophonic melodies that the system synthesizes from a chosen waveform.
- **Polyphonic tracks** , where up to four voices are mixed together, each optionally backed by a pitch-shifted PCM sample.
- **PCM streaming** , for arbitrary audio that the app generates or decodes on the fly.

All four paths share the same volume control, status reporting, and finished-callback mechanism, so an app can mix and match them as it needs to.

## Volume

Every speaker call takes a volume argument in the range `0`–`100`. The global volume can also be changed at any time, including while audio is playing:

```
speaker\_set\_volume(60);
```

For note sequences, individual notes can override the global volume by setting their `velocity` field (`1`–`127`); a velocity of `0` means "use the global volume."

## Playing a One-Shot Tone

The simplest path is `speaker_play_tone()`, which plays a single frequency with a chosen waveform for up to ten seconds. It's well suited to UI beeps, alarms, and confirmation sounds:

```
// Play a 440 Hz sine wave for 250 ms at 80% volumespeaker\_play\_tone(440, 250, 80, SpeakerWaveformSine);
```

The available waveforms are:

| Waveform | Description |
| --- | --- |
| [`SpeakerWaveformSine`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerWaveformSine "SpeakerWaveformSine") | Smooth sine wave; the gentlest option. |
| [`SpeakerWaveformSquare`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerWaveformSquare "SpeakerWaveformSquare") | Hollow, retro square wave. |
| [`SpeakerWaveformTriangle`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerWaveformTriangle "SpeakerWaveformTriangle") | Brighter than a sine, softer than a square. |
| [`SpeakerWaveformSawtooth`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerWaveformSawtooth "SpeakerWaveformSawtooth") | Buzzy, harmonically rich sawtooth. |

`speaker_play_tone()` returns `true` if playback started, or `false` if the duration is out of range or the speaker is busy with a different request.

## Playing a Note Sequence

For monophonic melodies, build an array of [`SpeakerNote`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerNote "SpeakerNote") values and hand it to `speaker_play_notes()`. Each note carries a MIDI note number, a waveform, a duration in milliseconds (capped at 10000), and an optional per-note velocity:

```
// A short C-major arpeggiostatic const SpeakerNote s\_arpeggio[] = {{ .midi\_note = 60, .waveform = SpeakerWaveformSine,.duration\_ms = 200 }, // C4{ .midi\_note = 64, .waveform = SpeakerWaveformSine,.duration\_ms = 200 }, // E4{ .midi\_note = 67, .waveform = SpeakerWaveformSine,.duration\_ms = 200 }, // G4{ .midi\_note = 72, .waveform = SpeakerWaveformTriangle, .duration\_ms = 400 }, // C5};speaker\_play\_notes(s\_arpeggio, ARRAY\_LENGTH(s\_arpeggio), 80);
```

A `midi_note` of `0` is treated as a rest of the given duration. MIDI note `60` is middle C (C4), and the standard MIDI note numbering applies.

## Playing Polyphonic Tracks

`speaker_play_tracks()` mixes up to four [`SpeakerTrack`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerTrack "SpeakerTrack") voices together. Each track is its own monophonic note sequence, so four tracks together can play a four-voice harmony. Each track may also point at a [`SpeakerSample`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerSample "SpeakerSample"), which causes the synthesizer to pitch-shift that PCM sample to the requested note instead of generating a waveform:

```
static const SpeakerNote s\_melody[] = {{ .midi\_note = 72, .waveform = SpeakerWaveformSine, .duration\_ms = 250 },{ .midi\_note = 74, .waveform = SpeakerWaveformSine, .duration\_ms = 250 },{ .midi\_note = 76, .waveform = SpeakerWaveformSine, .duration\_ms = 500 },};static const SpeakerNote s\_bass[] = {{ .midi\_note = 48, .waveform = SpeakerWaveformTriangle, .duration\_ms = 500 },{ .midi\_note = 50, .waveform = SpeakerWaveformTriangle, .duration\_ms = 500 },};static const SpeakerTrack s\_tracks[] = {{ .notes = s\_melody, .num\_notes = ARRAY\_LENGTH(s\_melody) },{ .notes = s\_bass,.num\_notes = ARRAY\_LENGTH(s\_bass)},};speaker\_play\_tracks(s\_tracks, ARRAY\_LENGTH(s\_tracks), 80);
```

To use a sample instead of a synthesized waveform, fill in a [`SpeakerSample`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerSample "SpeakerSample") and point the track at it. The sample's `base_midi_note` specifies which note plays the sample at its original pitch; other notes in the track are produced by pitch-shifting the same sample. Setting `loop` to `true` lets a short sample sustain through longer notes:

```
static const SpeakerSample s\_kick = {.data= kick\_pcm\_data,.num\_bytes= sizeof(kick\_pcm\_data),.format= SpeakerPcmFormat\_16kHz\_16bit,.base\_midi\_note = 36,// C2.loop= false,};static const SpeakerTrack s\_drum\_track = {.notes= s\_drum\_notes,.num\_notes = ARRAY\_LENGTH(s\_drum\_notes),.sample= &s\_kick,};
```

Pass between 1 and 4 tracks to `speaker_play_tracks()`. Tracks beyond the fourth are not supported.

## Streaming PCM

For arbitrary audio - synthesised on the fly, decoded from a downloaded file, or generated procedurally - open a PCM stream, push bytes into it, and close it when done.

Open a stream by choosing one of the supported PCM formats and a starting volume:

```
if (!speaker\_stream\_open(SpeakerPcmFormat\_16kHz\_16bit, 80)) {// Speaker was busy or unavailablereturn;}
```

The supported formats are all mono, signed PCM:

| Format | Bytes / sample | Sample rate |
| --- | --- | --- |
| [`SpeakerPcmFormat_8kHz_8bit`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerPcmFormat_8kHz_8bit "SpeakerPcmFormat\_8kHz\_8bit") | 1 | 8 kHz |
| [`SpeakerPcmFormat_16kHz_8bit`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerPcmFormat_16kHz_8bit "SpeakerPcmFormat\_16kHz\_8bit") | 1 | 16 kHz |
| [`SpeakerPcmFormat_8kHz_16bit`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerPcmFormat_8kHz_16bit "SpeakerPcmFormat\_8kHz\_16bit") | 2 (little-endian) | 8 kHz |
| [`SpeakerPcmFormat_16kHz_16bit`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerPcmFormat_16kHz_16bit "SpeakerPcmFormat\_16kHz\_16bit") | 2 (little-endian) | 16 kHz |

Then push samples into the stream. `speaker_stream_write()` returns the number of bytes it actually accepted, which may be less than the amount requested if the internal buffer is full. Loop and retry the remainder:

```
const uint8\_t \*cursor = buffer;uint32\_t remaining = buffer\_size;while (remaining \> 0) {uint32\_t written = speaker\_stream\_write(cursor, remaining);cursor+= written;remaining -= written;if (written == 0) {// Buffer is full - yield briefly and try againpsleep(5);}}
```

When all of the audio has been written, close the stream. `speaker_stream_close()` drains anything still buffered before it stops the speaker, so it's safe to call as soon as the last byte has been written:

```
speaker\_stream\_close();
```

## Stopping Playback Early

Any playback path can be stopped immediately with:

```
speaker\_stop();
```

This applies equally to tones, note sequences, polyphonic tracks, and PCM streams. If a finish callback is registered, it will fire with the [`SpeakerFinishReasonStopped`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerFinishReasonStopped "SpeakerFinishReasonStopped") reason.

## Knowing When Playback Ends

To find out when playback finishes - naturally or otherwise - register a finish callback before starting playback:

```
static void speaker\_finished(SpeakerFinishReason reason, void \*ctx) {switch (reason) {case SpeakerFinishReasonDone:APP\_LOG(APP\_LOG\_LEVEL\_INFO, "Playback completed");break;case SpeakerFinishReasonStopped:APP\_LOG(APP\_LOG\_LEVEL\_INFO, "Stopped by the app");break;case SpeakerFinishReasonPreempted:APP\_LOG(APP\_LOG\_LEVEL\_INFO, "Preempted by the system");break;case SpeakerFinishReasonError:APP\_LOG(APP\_LOG\_LEVEL\_ERROR, "Playback error");break;}}speaker\_set\_finish\_callback(speaker\_finished, NULL);speaker\_play\_notes(s\_arpeggio, ARRAY\_LENGTH(s\_arpeggio), 80);
```

The callback runs on the app task, so it's safe to update UI or kick off follow-up playback from inside it.

The current state can also be polled at any time with `speaker_get_status()`, which returns one of:

| Status | Meaning |
| --- | --- |
| [`SpeakerStatusIdle`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerStatusIdle "SpeakerStatusIdle") | Nothing is playing. |
| [`SpeakerStatusPlaying`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerStatusPlaying "SpeakerStatusPlaying") | A tone, sequence, track set, or stream is actively playing. |
| [`SpeakerStatusDraining`](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerStatusDraining "SpeakerStatusDraining") | Playback has stopped accepting new input and is finishing the buffered audio. |

## Detecting Speaker Support

Not every platform has a built-in speaker. There are two ways to handle this:

At compile time, the `PBL_SPEAKER` preprocessor define is present on platforms that have a speaker, so speaker-specific code can be excluded entirely from builds for platforms that don't:

```
#if defined(PBL\_SPEAKER)speaker\_play\_tone(440, 250, 80, SpeakerWaveformSine);#elsevibes\_short\_pulse();#endif
```

At runtime, `speaker_play_tone()`, `speaker_play_notes()`, `speaker_play_tracks()`, and `speaker_stream_open()` all return `false` on platforms without a speaker (or when the speaker is busy with another request), so apps that always call through the API can just check the return value and fall back to vibration or a visual cue.

## Battery Considerations

Driving the speaker is one of the most power-hungry things an app can do. Long PCM streams in particular keep the audio hardware powered and the CPU busy moving samples into the buffer. Use the speaker for short, intentional sounds - confirmations, alarms, brief melodies - and prefer `speaker_play_tone()` or `speaker_play_notes()` over PCM streaming whenever a synthesized sound would do the job.


---


---

# Conserving Battery Life

Source: https://developer.repebble.com/guides/best-practices/conserving-battery-life/

One of Pebble's strengths is its long battery life. This is due in part to using a low-power display technology, conservative use of the backlight, and allowing the processor to sleep whenever possible. It therefore follows that apps which misuse high-power APIs or prevent power-saving mechanisms from working will detract from the user's battery life. Several common causes of battery drain in apps are discussed in this guide, alongside suggestions to help avoid them.

## Time Awake

Because the watch tries to sleep as much as possible to conserve power, any app that keeps the watch awake will incur significant a battery penalty. Examples of such apps include those that frequently use animations, sensors, Bluetooth communications, and vibrations.

### Animations and Display Updates

A common cause of such a drain are long-running animations that cause frequent display updates. For example, a watchface that plays a half-second [`Animation`](https://developer.repebble.com/docs/c/User_Interface/Animation.md "Animation") for every second that ticks by will drain the battery faster than one that does so only once per minute. The latter approach will allow a lot more time for the watch to sleep.

```
static void tick\_handler(struct tm \*tick\_time, TimeUnits changed) {// Update timeset\_time\_digits(tick\_time);// Only update once a minuteif(tick\_time-\>tm\_sec == 0) {play\_animation();}}
```

This also applies to apps that make use of short-interval [`Timer`](https://developer.repebble.com/docs/c/Foundation/Timer.md "Timer")s, which is another method of creating animations. Consider giving users the option to reduce or disable animations to further conserve power, as well as removing or shortening animations that are not essential to the app's function or aesthetic.

However, not all animations are bad. Efficient use of the battery can be maintained if the animations are played at more intelligent times. For example, when the user is holding their arm to view the screen (see [`pebble_glancing_demo`](https://github.com/pebble-hacks/pebble_glancing_demo)) or only when a tap or wrist shake is detected:

```
static void accel\_tap\_handler(AccelAxisType axis, int32\_t direction) {// Animate when the user flicks their wristplay\_animation();}
```

```
accel\_tap\_service\_subscribe(tap\_handler);
```

### Tick Updates

Many watchfaces unecessarily tick once a second by using the [`SECOND_UNIT`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md#SECOND_UNIT "SECOND\_UNIT") constant value with the [`TickTimerService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md "TickTimerService"), when they only update the display once a minute. By using the [`MINUTE_UNIT`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md#MINUTE_UNIT "MINUTE\_UNIT") instead, the amount of times the watch is woken up per minute is reduced.

```
// Only tick once a minute, much more time asleeptick\_timer\_service\_subscribe(MINUTE\_UNIT, tick\_handler);
```

If possible, give users the choice to disable the second hand tick and/or animation to further save power. Extremely minimal watchfaces may also use the [`HOUR_UNIT`](https://developer.repebble.com/docs/c/Foundation/Event_Service/TickTimerService.md#HOUR_UNIT "HOUR\_UNIT") value to only be updated once per hour.

This factor is especially important for Pebble Time Round users. On this platform the reduced battery capacity means that a watchface with animations that play every second could reduce this to one day or less. Consider offering configuration options to reducing tick updates on this platform to save power where it at a premium.

### Sensor Usage

Apps that make frequent usage of Pebble's onboard accelerometer and compass sensors will also prevent the watch from going to sleep and consume more battery power. The [`AccelerometerService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService.md "AccelerometerService") API features the ability to configure the sampling rate and number of samples received per update, allowing batching of data into less frequent updates. By receiving updates less frequently, the battery will last longer.

```
// Batch samples into sets of 10 per callbackconst uint32\_t num\_samples = 10;// Sample at 10 Hzaccel\_service\_set\_sampling\_rate(ACCEL\_SAMPLING\_10HZ);// With this combination, only wake up the app once per second!accel\_data\_service\_subscribe(num\_samples, accel\_data\_handler);
```

Similarly, the [`CompassService`](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md "CompassService") API allows a filter to be set on the heading updates, allowing an app to only be notified per every 45 degree angle change, for example.

```
// Only update if the heading changes significantlycompass\_service\_set\_heading\_filter(TRIG\_MAX\_ANGLE / 36);
```

In addition, making frequent use of the [`Dictation`](https://developer.repebble.com/docs/c/Foundation/Dictation.md "Dictation") API will also keep the watch awake, and also incur a penalty for keeping the Bluetooth connection alive. Consider using the [`Storage`](https://developer.repebble.com/docs/c/Foundation/Storage.md "Storage") API to remember previous user input and instead present a list of previous inputs if appropriate to reduce usage of this API.

```
static void dictation\_session\_callback(DictationSession \*session, DictationSessionStatus status,char \*transcription, void \*context) {if(status == DictationSessionStatusSuccess) {// Display the dictated textsnprintf(s\_last\_text, sizeof(s\_last\_text), "Transcription:\n\n%s",transcription);text\_layer\_set\_text(s\_output\_layer, s\_last\_text);// Save for later!const int last\_text\_key = 0;persist\_write\_string(last\_text\_key, s\_last\_text);}}
```

### Bluetooth Usage

Hinted at above, frequent use of the [`AppMessage`](https://developer.repebble.com/docs/c/Foundation/AppMessage.md "AppMessage") API to send and recieve data will cause the Bluetooth connection to enter a more responsive state, which consumes much more power. A small time after a message is sent, the connection will return back to a low-power state.

The 'sniff interval' determines how often the API checks for new messages from the phone, and should be let in the default [`SNIFF_INTERVAL_NORMAL`](https://developer.repebble.com/docs/c/Foundation/App_Communication.md#SNIFF_INTERVAL_NORMAL "SNIFF\_INTERVAL\_NORMAL") state as much as possible. Consider how infrequent communication activities can be to save power and maintain functionality, and how data obtained over the Bluetooth connection can be cached using the [`Storage`](https://developer.repebble.com/docs/c/Foundation/Storage.md "Storage") API to reduce the frequency of updates (for example, weather information in watchface).

If the reduced sniff state must be used to transfer large amounts of data quickly, be sure to return to the low-power state as soon as the transfer is complete:

```
// Return to low power Bluetooth stateapp\_comm\_set\_sniff\_interval(SNIFF\_INTERVAL\_NORMAL);
```

## Backlight Usage

The backlight LED is another large consumer of battery power. System-level backlight settings may see the backlight turn on for a few seconds every time a button is pressed. While this setting is out of the hands of developers, apps can work to reduce the backlight on-time by minimizing the number of button presses required to operate them. For example, use an [`ActionBarLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/ActionBarLayer.md "ActionBarLayer") to execute common actions with one button press instead of a long scrolling [`MenuLayer`](https://developer.repebble.com/docs/c/User_Interface/Layers/MenuLayer.md "MenuLayer").

While the [`Light`](https://developer.repebble.com/docs/c/User_Interface/Light.md "Light") API is available to manually turn the backlight on, it should not be used for more than very short periods, if at all. Apps that keep the backlight on all the time will not last more than a few hours. If the backlight must be kept on for an extended period, make sure to return to the automatic mode as soon as possible:

```
// Return to automatic backlight controllight\_enable(false);
```

## Vibration Motor Usage

As a physical converter of electrical to mechanical energy, the vibration motor also consumes a lot of power. Users can elect to use Quiet Time or turn off vibration for notifications to save power, but apps can also contribute to this effort. Try and keep the use of the [`Vibes`](https://developer.repebble.com/docs/c/User_Interface/Vibes.md "Vibes") API to a minimum and giving user the option to disable any vibrations the app emits. Another method to reduce vibrator power consumtion is to shorten the length of any custom sequences used.

## Learn More

To learn more about power consumtion on Pebble and how battery life can be extended through app design choices, watch the presentation below given at the 2014 Developer Retreat.


---


---

# AccelerometerService

Source: https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService/

Using the Pebble accelerometer

The AccelerometerService enables the Pebble accelerometer to detect taps, perform measures at a given frequency, and transmit samples in batches to save CPU time and processing.

For available code samples, see the [feature-accel-discs](https://github.com/pebble-examples/feature-accel-discs/) example app.

## Function Documentation

int accel\_service\_peek([AccelData](https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService.md#AccelData) \* data)

Peek at the last recorded reading.

##### Note

Cannot be used when subscribed to accelerometer data events.

#### Parameters
 data (out)

a pointer to a pre-allocated [AccelData](https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService.md#AccelData) item

#### Returns

-1 if the accel is not running

-2 if subscribed to accelerometer events.

int accel\_service\_set\_sampling\_rate([AccelSamplingRate](https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService.md#AccelSamplingRate) rate)

Change the accelerometer sampling rate.

#### Parameters
 rate

The sampling rate in Hz (10Hz, 25Hz, 50Hz, and 100Hz possible)

int accel\_service\_set\_samples\_per\_update([uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) num\_samples)

Change the number of samples buffered between each accelerometer data event.

#### Parameters
 num\_samples

the number of samples to buffer, between 0 and 25.

void accel\_data\_service\_subscribe([uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) samples\_per\_update, [AccelDataHandler](https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService.md#AccelDataHandler) handler)

Subscribe to the accelerometer data event service. Once subscribed, the handler gets called every time there are new accelerometer samples available.

##### Note

Cannot use [accel\_service\_peek()](https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService.md#accel_service_peek) when subscribed to accelerometer data events.

#### Parameters
 handler

A callback to be executed on accelerometer data events

 samples\_per\_update

the number of samples to buffer, between 0 and 25.

void accel\_data\_service\_unsubscribe(void)

Unsubscribe from the accelerometer data event service. Once unsubscribed, the previously registered handler will no longer be called.

void accel\_tap\_service\_subscribe([AccelTapHandler](https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService.md#AccelTapHandler) handler)

Subscribe to the accelerometer tap event service. Once subscribed, the handler gets called on every tap event emitted by the accelerometer.

#### Parameters
 handler

A callback to be executed on tap event

void accel\_tap\_service\_unsubscribe(void)

Unsubscribe from the accelerometer tap event service. Once unsubscribed, the previously registered handler will no longer be called.

void accel\_raw\_data\_service\_subscribe([uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) samples\_per\_update, [AccelRawDataHandler](https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService.md#AccelRawDataHandler) handler)

Subscribe to the accelerometer raw data event service. Once subscribed, the handler gets called every time there are new accelerometer samples available.

##### Note

Cannot use [accel\_service\_peek()](https://developer.repebble.com/docs/c/Foundation/Event_Service/AccelerometerService.md#accel_service_peek) when subscribed to accelerometer data events.

#### Parameters
 handler

A callback to be executed on accelerometer data events

 samples\_per\_update

the number of samples to buffer, between 0 and 25.

## Data Structure Documentation

struct AccelData

A single accelerometer sample for all three axes including timestamp and vibration rumble status.

#### Data Fields
int16\_t x

acceleration along the x axis

int16\_t y

acceleration along the y axis

int16\_t z

acceleration along the z axis

bool did\_vibrate

true if the watch vibrated when this sample was collected

uint64\_t timestamp

timestamp, in milliseconds

struct AccelRawData

A single accelerometer sample for all three axes.

#### Data Fields
int16\_t x

acceleration along the x axis

int16\_t y

acceleration along the y axis

int16\_t z

acceleration along the z axis

## Enum Documentation

enum AccelAxisType

Enumerated values defining the three accelerometer axes.

#### Enumerators
ACCEL\_AXIS\_X

Accelerometer's X axis. The positive direction along the X axis goes toward the right of the watch.

ACCEL\_AXIS\_Y

Accelerometer's Y axis. The positive direction along the Y axis goes toward the top of the watch.

ACCEL\_AXIS\_Z

Accelerometer's Z axis. The positive direction along the Z axis goes vertically out of the watchface.

enum AccelSamplingRate

Valid accelerometer sampling rates, in Hz.

#### Enumerators
ACCEL\_SAMPLING\_10HZ

10 HZ sampling rate

ACCEL\_SAMPLING\_25HZ

25 HZ sampling rate [Default]

ACCEL\_SAMPLING\_50HZ

50 HZ sampling rate

ACCEL\_SAMPLING\_100HZ

100 HZ sampling rate

## Typedef Documentation

 typedef void(\* AccelDataHandler)(AccelData \*data, uint32\_t num\_samples) 

Callback type for accelerometer data events.

#### Parameters
 data

Pointer to the collected accelerometer samples.

 num\_samples

the number of samples stored in data.

 typedef void(\* AccelRawDataHandler)(AccelRawData \*data, uint32\_t num\_samples, uint64\_t timestamp) 

Callback type for accelerometer raw data events.

#### Parameters
 data

Pointer to the collected accelerometer samples.

 num\_samples

the number of samples stored in data.

 timestamp

the timestamp, in ms, of the first sample.

 typedef void(\* AccelTapHandler)(AccelAxisType axis, int32\_t direction) 

Callback type for accelerometer tap events.

#### Parameters
 axis

the axis on which a tap was registered (x, y, or z)

 direction

the direction (-1 or +1) of the tap


---


---

# BatteryStateService

Source: https://developer.repebble.com/docs/c/Foundation/Event_Service/BatteryStateService/

Determines when the battery state changes

The BatteryStateService API lets you know when the battery state changes, that is, its current charge level, whether it is plugged and charging. It uses the [BatteryChargeState](https://developer.repebble.com/docs/c/Foundation/Event_Service/BatteryStateService.md#BatteryChargeState) structure to describe the current power state of Pebble.

Refer to the [classio-battery-connection](https://github.com/pebble-examples/classio-battery-connection) example, which demonstrates using the battery state service in a watchface.

## Function Documentation

void battery\_state\_service\_subscribe([BatteryStateHandler](https://developer.repebble.com/docs/c/Foundation/Event_Service/BatteryStateService.md#BatteryStateHandler) handler)

Subscribe to the battery state event service. Once subscribed, the handler gets called on every battery state change.

#### Parameters
 handler

A callback to be executed on battery state change event

void battery\_state\_service\_unsubscribe(void)

Unsubscribe from the battery state event service. Once unsubscribed, the previously registered handler will no longer be called.

[BatteryChargeState](https://developer.repebble.com/docs/c/Foundation/Event_Service/BatteryStateService.md#BatteryChargeState) battery\_state\_service\_peek(void)

Peek at the last known battery state.

#### Returns

a [BatteryChargeState](https://developer.repebble.com/docs/c/Foundation/Event_Service/BatteryStateService.md#BatteryChargeState) containing the last known data

## Data Structure Documentation

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

struct BatteryChargeState

Structure for retrieval of the battery charge state.

#### Data Fields
uint8\_t charge\_percent

A percentage (0-100) of how full the battery is.

bool is\_charging

True if the battery is currently being charged. False if not.

bool is\_plugged

True if the charger cable is connected. False if not.

struct BatteryChargeState

Structure for retrieval of the battery charge state.

#### Data Fields
uint8\_t charge\_percent

A percentage (0-100) of how full the battery is.

bool is\_charging

True if the battery is currently being charged. False if not.

bool is\_plugged

True if the charger cable is connected. False if not.

struct BatteryChargeState

Structure for retrieval of the battery charge state.

#### Data Fields
uint8\_t charge\_percent

A percentage (0-100) of how full the battery is.

bool is\_charging

True if the battery is currently being charged.

False if not.

bool is\_plugged

True if the charger cable is connected.

False if not.

## Typedef Documentation

 typedef void(\* BatteryStateHandler)(BatteryChargeState charge) 

Callback type for battery state change events.

#### Parameters
 charge

the state of the battery [BatteryChargeState](https://developer.repebble.com/docs/c/Foundation/Event_Service/BatteryStateService.md#BatteryChargeState)


---


---

# CompassService

Source: https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService/

The Compass Service combines information from Pebble's accelerometer and magnetometer to automatically calibrate the compass and transform the raw magnetic field information into a [CompassHeading](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassHeading), that is an angle to north. It also provides magnetic north and information about its status and accuracy through the [CompassHeadingData](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassHeadingData) structure. The API is designed to also provide true north in a future release.

Note that not all platforms have compasses. To check for the presence of a compass at compile time for the current platform use the `PBL_COMPASS` define.

To learn more about the Compass Service and how to use it, read the [Determining Direction](https://developer.repebble.com/guides/pebble-apps/sensors/magnetometer/) guide.

For available code samples, see the [feature-compass](https://github.com/pebble-examples/feature-compass) example.

## Function Documentation

int compass\_service\_set\_heading\_filter([CompassHeading](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassHeading) filter)

Set the minimum angular change required to generate new compass heading events. The angular distance is measured relative to the last delivered heading event. Use 0 to be notified of all movements. Negative values and values \> TRIG\_MAX\_ANGLE / 2 are not valid. The default value of this property is TRIG\_MAX\_ANGLE / 360.

#### Returns

0, success.

Non-Zero, if filter is invalid.

#### See Also
[compass\_service\_subscribe](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#compass_service_subscribe)

void compass\_service\_subscribe([CompassHeadingHandler](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassHeadingHandler) handler)

Subscribe to the compass heading event service. Once subscribed, the handler gets called every time the angular distance relative to the previous value exceeds the configured filter.

#### Parameters
 handler

A callback to be executed on heading events

#### See Also
[compass\_service\_set\_heading\_filter](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#compass_service_set_heading_filter)  
[compass\_service\_unsubscribe](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#compass_service_unsubscribe)

void compass\_service\_unsubscribe(void)

Unsubscribe from the compass heading event service. Once unsubscribed, the previously registered handler will no longer be called.

#### See Also
[compass\_service\_subscribe](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#compass_service_subscribe)

int compass\_service\_peek([CompassHeadingData](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassHeadingData) \* data)

Peek at the last recorded reading.

#### Parameters
 data (out)

a pointer to a pre-allocated [CompassHeadingData](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassHeadingData)

#### Returns

Always returns 0 to indicate success.

## Data Structure Documentation

struct CompassHeadingData

Structure containing a single heading towards magnetic and true north.

#### Data Fields
[CompassHeading](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassHeading) magnetic\_heading

Measured angle that increases counter-clockwise from magnetic north (use `int clockwise_heading = TRIG_MAX_ANGLE - heading_data.magnetic_heading;` for example to find your heading clockwise from magnetic north).

[CompassHeading](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassHeading) true\_heading

Currently same value as magnetic\_heading (reserved for future implementation).

[CompassStatus](https://developer.repebble.com/docs/c/Foundation/Event_Service/CompassService.md#CompassStatus) compass\_status

Indicates the current state of the Compass Service calibration.

bool is\_declination\_valid

Currently always false (reserved for future implementation).

## Enum Documentation

enum CompassStatus

Enum describing the current state of the Compass Service.

#### Enumerators
CompassStatusUnavailable

The Compass Service is unavailable.

CompassStatusDataInvalid

Compass is calibrating: data is invalid and should not be used Data will become valid once calibration is complete.

CompassStatusCalibrating

Compass is calibrating: the data is valid but the calibration is still being refined.

CompassStatusCalibrated

Compass data is valid and the calibration has completed.

## Typedef Documentation

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

 typedef int32\_t CompassHeading

Represents an angle relative to get to a reference direction, e.g. (magnetic) north. The angle value is scaled linearly, such that a value of TRIG\_MAX\_ANGLE corresponds to 360 degrees or 2 PI radians. Thus, if heading towards north, north is 0, west is TRIG\_MAX\_ANGLE/4, south is TRIG\_MAX\_ANGLE/2, and so on.

 typedef int32\_t CompassHeading

Represents an angle relative to get to a reference direction, e.g. (magnetic) north. The angle value is scaled linearly, such that a value of TRIG\_MAX\_ANGLE corresponds to 360 degrees or 2 PI radians. Thus, if heading towards north, north is 0, west is TRIG\_MAX\_ANGLE/4, south is TRIG\_MAX\_ANGLE/2, and so on.

 typedef int32\_t CompassHeading

Represents an angle relative to get to a reference direction, e.g.

(magnetic) north.

The angle value is scaled linearly, such that a value of TRIG\_MAX\_ANGLE corresponds to 360 degrees or 2 PI radians. Thus, if heading towards north, north is 0, west is TRIG\_MAX\_ANGLE/4, south is TRIG\_MAX\_ANGLE/2, and so on.

 typedef void(\* CompassHeadingHandler)(CompassHeadingData heading) 

Callback type for compass heading events.

#### Parameters
 heading

copy of last recorded heading


---


---

# HealthService

Source: https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService/

Get access to health information like step count, sleep totals, etc.

The HealthService provides your app access to the step count and sleep activity of the user.

## Function Documentation

[HealthValue](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthValue) health\_service\_sum([HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) metric, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_start, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_end)

Return the sum of a [HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric)'s values over a time range. The `time_start` and `time_end` parameters define the range of time you want the sum for.

##### Note

The value returned will be based on daily totals, weighted for the length of the specified time range. This may change in the future.

#### Parameters
 metric

The metric to query for data.

 time\_start

UTC time of the earliest data item to incorporate into the sum.

 time\_end

UTC time of the most recent data item to incorporate into the sum.

#### Returns

The sum of that metric over the given time range, if available.

[HealthValue](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthValue) health\_service\_sum\_today([HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) metric)

Convenience wrapper for [health\_service\_sum()](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_sum) that returns the sum for today.

#### Parameters
 metric

The metric to query.

#### Returns

The sum of that metric's data for today, if available.

[HealthValue](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthValue) health\_service\_peek\_current\_value([HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) metric)

Convenience function for peeking at the current value of a metric. This is useful for metrics like HealthMetricHeartRateBPM that represent instantaneous values. It is NOT applicable for metrics like HealthMetricStepCount that must be accumulated over time (it will return 0 if passed that type of metric). This call is equivalent to calling `health_service_aggregate_averaged(metric, time(NULL), time(NULL), HealthAggregationAvg, HealthServiceTimeScopeOnce)`

#### Parameters
 metric

The metric to query.

#### Returns

The current value of that metric, if available.

[HealthValue](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthValue) health\_service\_sum\_averaged([HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) metric, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_start, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_end, [HealthServiceTimeScope](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceTimeScope) scope)

Return the value of a metric's sum over a given time range between `time_start` and `time_end`. Using this call you can specify the time range that you are interested in getting the average for, as well as a `scope` specifier on how to compute an average of the sum. For example, if you want to get the average number of steps taken from 12 AM (midnight) to 9 AM across all days you would specify:

```
time\_t time\_start = time\_start\_of\_today();time\_t time\_end = time\_start + (9 \* SECONDS\_PER\_HOUR);HealthValue value = health\_service\_sum\_averaged(HealthMetricStepCount, time\_start,time\_end, HealthServiceTimeScopeDaily);
```

 If you want the average number of steps taken on a weekday (Monday to Friday) and today is a Monday (in the local timezone) you would specify: 

```
time\_start = time\_start\_of\_today();time\_end = time\_start + SECONDS\_PER\_DAY;HealthValue value = health\_service\_sum\_averaged(HealthMetricStepCount, time\_start,time\_end, HealthServiceTimeScopeDailyWeekdayOrWeekend);
```

Note that this call is the same as calling `health_service_aggregate_averaged(metric, time_start, time_end, HealthAggregationSum, scope)`

#### Parameters
 metric

Which [HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) to query.

 time\_start

UTC time of the start of the query interval.

 time\_end

UTC time of the end of the query interval.

 scope

[HealthServiceTimeScope](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceTimeScope) value describing how the average should be computed.

#### Returns

The average of the sum of the given metric over the given time range, if available.

[HealthValue](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthValue) health\_service\_aggregate\_averaged([HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) metric, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_start, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_end, [HealthAggregation](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthAggregation) aggregation, [HealthServiceTimeScope](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceTimeScope) scope)

Return the value of an aggregated metric over a given time range. This call is more flexible than health\_service\_sum\_averaged because it lets you specify which aggregation function to perform.

The aggregation function `aggregation` is applied to the metric `metric` over the given time range `time_start` to `time_end` first, and then an average is computed based on the passed in `scope`.

For example, if you want to get the average number of steps taken from 12 AM (midnight) to 9 AM across all days you would specify:

```
time\_t time\_start = time\_start\_of\_today();time\_t time\_end = time\_start + (9 \* SECONDS\_PER\_HOUR);HealthValue value = health\_service\_aggregate\_averaged(HealthMetricStepCount, time\_start,time\_end, HealthAggregationSum, HealthServiceTimeScopeDaily);
```

If you want to compute the average heart rate on Mondays and today is a Monday, you would specify:

```
time\_t time\_start = time\_start\_of\_today(),time\_t time\_end = time\_start + SECONDS\_PER\_DAY,HealthValue value = health\_service\_aggregate\_averaged(HealthMetricHeartRateBPM, time\_start,time\_end, HealthAggregationAvg, HealthServiceTimeScopeWeekly);
```

To get the average of the minimum heart rate seen on Mondays for example, you would instead pass in `HealthAggregationMin`

Certain [HealthAggregation](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthAggregation) operations are only applicable to certain types of metrics. See the notes above on [HealthAggregation](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthAggregation) for details. Use [health\_service\_metric\_aggregate\_averaged\_accessible](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_metric_aggregate_averaged_accessible) to check for applicability at run time.

#### Parameters
 metric

Which [HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) to query.

 time\_start

UTC time of the start of the query interval.

 time\_end

UTC time of the end of the query interval.

 aggregation

the aggregation function to perform on the metric. This operation is performed across the passed in time range `time_start` to `time_end`.

 scope

[HealthServiceTimeScope](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceTimeScope) value describing how the average should be computed. Use `HealthServiceTimeScopeOnce` to not compute an average.

#### Returns

The average of the aggregation performed on the given metric over the given time range, if available.

[HealthActivityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthActivityMask) health\_service\_peek\_current\_activities(void)

Return a [HealthActivityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthActivityMask) containing a set of bits, one set for each activity that is currently active.

#### Returns

A bitmask with zero or more [HealthActivityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthActivityMask) bits set as appropriate.

void health\_service\_activities\_iterate([HealthActivityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthActivityMask) activity\_mask, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_start, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_end, [HealthIterationDirection](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthIterationDirection) direction, [HealthActivityIteratorCB](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthActivityIteratorCB) callback, void \* context)

Iterates backwards or forward within a given time span to list all recorded activities. For example, this can be used to find the last recorded sleep phase or all deep sleep phases in a given time range. Any activity that overlaps with `time_start` and `time_end` will be included, even if the start time starts before `time_start` or end time ends after `time_end`.

#### Parameters
 activity\_mask

A bitmask containing set of activities you are interested in.

 time\_start

UTC time of the earliest time you are interested in.

 time\_end

UTC time of the latest time you are interested in.

 direction

The direction in which to iterate.

 callback

Developer-supplied callback that is called for each activity iterated over.

 context

Developer-supplied context pointer that is passed to the callback.

[HealthServiceAccessibilityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask) health\_service\_metric\_accessible([HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) metric, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_start, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_end)

Check if a certain combination of metric and time span is accessible using [health\_service\_sum](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_sum) by returning a value of [HealthServiceAccessibilityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask). Developers should check if the return value is HealthServiceAccessibilityMaskAvailable before calling [health\_service\_sum](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_sum).

Note that this call is the same as calling `health_service_metric_averaged_accessible(metric, time_start, time_end, HealthServiceTimeScopeOnce)`

#### Parameters
 metric

The metric to query for data.

 time\_start

Earliest UTC time you are interested in.

 time\_end

Latest UTC time you are interested in.

#### Returns

A [HealthServiceAccessibilityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask) representing the accessible metrics in this time range.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

[HealthServiceAccessibilityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask) health\_service\_metric\_averaged\_accessible([HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) metric, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_start, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_end, [HealthServiceTimeScope](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceTimeScope) scope)

Check if a certain combination of metric, time span, and scope is accessible for calculating summed, averaged data by returning a value of [HealthServiceAccessibilityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask). Developers should check if the return value is HealthServiceAccessibilityMaskAvailable before calling [health\_service\_sum\_averaged](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_sum_averaged).

Note that this call is the same as calling `health_service_metric_aggregate_averaged_accessible(metric, time_start, time_end, HealthAggregationSum, HealthServiceTimeScopeOnce)`

#### Parameters
 metric

The metric to query for averaged data.

 time\_start

Earliest UTC time you are interested in.

 time\_end

Latest UTC time you are interested in.

 scope

[HealthServiceTimeScope](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceTimeScope) value describing how the average should be computed.

#### Returns

A \HealthServiceAccessibilityMask value decribing whether averaged data is available.

[HealthServiceAccessibilityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask) health\_service\_metric\_averaged\_accessible([HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) metric, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_start, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_end, [HealthServiceTimeScope](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceTimeScope) scope)

Check if a certain combination of metric, time span, and scope is accessible for calculating summed, averaged data by returning a value of [HealthServiceAccessibilityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask). Developers should check if the return value is HealthServiceAccessibilityMaskAvailable before calling [health\_service\_sum\_averaged](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_sum_averaged).

Note that this call is the same as calling `health_service_metric_aggregate_averaged_accessible(metric, time_start, time_end, HealthAggregationSum, HealthServiceTimeScopeOnce)`

#### Parameters
 metric

The metric to query for averaged data.

 time\_start

Earliest UTC time you are interested in.

 time\_end

Latest UTC time you are interested in.

 scope

[HealthServiceTimeScope](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceTimeScope) value describing how the average should be computed.

#### Returns

A \HealthServiceAccessibilityMask value decribing whether averaged data is available.

[HealthServiceAccessibilityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask) health\_service\_metric\_averaged\_accessible([HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) metric, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_start, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_end, [HealthServiceTimeScope](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceTimeScope) scope)

Check if a certain combination of metric, time span, and scope is accessible for calculating summed, averaged data by returning a value of [HealthServiceAccessibilityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask). Developers should check if the return value is HealthServiceAccessibilityMaskAvailable before calling [health\_service\_sum\_averaged](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_sum_averaged).

Note that this call is the same as calling `health_service_metric_aggregate_averaged_accessible(metric, time_start, time_end, HealthAggregationSum, HealthServiceTimeScopeOnce)`

#### Parameters
 metric

The metric to query for averaged data.

 time\_start

Earliest UTC time you are interested in.

 time\_end

Latest UTC time you are interested in.

 scope

[HealthServiceTimeScope](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceTimeScope) value describing how the average should be computed.

#### Returns

A [HealthServiceAccessibilityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask) value describing whether averaged data is available.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

[HealthServiceAccessibilityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask) health\_service\_metric\_aggregate\_averaged\_accessible([HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) metric, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_start, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_end, [HealthAggregation](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthAggregation) aggregation, [HealthServiceTimeScope](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceTimeScope) scope)

Check if a certain combination of metric, time span, aggregation operation, and scope is accessible for calculating aggregated, averaged data by returning a value of [HealthServiceAccessibilityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask). Developers should check if the return value is HealthServiceAccessibilityMaskAvailable before calling [health\_service\_aggregate\_averaged](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_aggregate_averaged).

#### Parameters
 metric

The metric to query for averaged data.

 time\_start

Earliest UTC time you are interested in.

 time\_end

Latest UTC time you are interested in.

 aggregation

The aggregation to perform

 scope

[HealthServiceTimeScope](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceTimeScope) value describing how the average should be computed.

#### Returns

A \HealthServiceAccessibilityMask value decribing whether averaged data is available.

[HealthServiceAccessibilityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask) health\_service\_metric\_aggregate\_averaged\_accessible([HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) metric, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_start, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_end, [HealthAggregation](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthAggregation) aggregation, [HealthServiceTimeScope](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceTimeScope) scope)

Check if a certain combination of metric, time span, aggregation operation, and scope is accessible for calculating aggregated, averaged data by returning a value of [HealthServiceAccessibilityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask). Developers should check if the return value is HealthServiceAccessibilityMaskAvailable before calling [health\_service\_aggregate\_averaged](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_aggregate_averaged).

#### Parameters
 metric

The metric to query for averaged data.

 time\_start

Earliest UTC time you are interested in.

 time\_end

Latest UTC time you are interested in.

 aggregation

The aggregation to perform

 scope

[HealthServiceTimeScope](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceTimeScope) value describing how the average should be computed.

#### Returns

A \HealthServiceAccessibilityMask value decribing whether averaged data is available.

[HealthServiceAccessibilityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask) health\_service\_metric\_aggregate\_averaged\_accessible([HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) metric, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_start, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_end, [HealthAggregation](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthAggregation) aggregation, [HealthServiceTimeScope](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceTimeScope) scope)

Check if a certain combination of metric, time span, aggregation operation, and scope is accessible for calculating aggregated, averaged data by returning a value of [HealthServiceAccessibilityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask). Developers should check if the return value is HealthServiceAccessibilityMaskAvailable before calling [health\_service\_aggregate\_averaged](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_aggregate_averaged).

#### Parameters
 metric

The metric to query for averaged data.

 time\_start

Earliest UTC time you are interested in.

 time\_end

Latest UTC time you are interested in.

 aggregation

The aggregation to perform

 scope

[HealthServiceTimeScope](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceTimeScope) value describing how the average should be computed.

#### Returns

A [HealthServiceAccessibilityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask) value describing whether averaged data is available.

[HealthServiceAccessibilityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask) health\_service\_any\_activity\_accessible([HealthActivityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthActivityMask) activity\_mask, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_start, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) time\_end)

Check if a certain combination of metric, [HealthActivityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthActivityMask) and time span is accessible. Developers should check if the return value is HealthServiceAccessibilityMaskAvailable before calling any other HealthService APIs that involve the given activities.

#### Parameters
 activity\_mask

A bitmask of activities you are interested in.

 time\_start

Earliest UTC time you are interested in.

 time\_end

Latest UTC time you are interested in.

#### Returns

A [HealthServiceAccessibilityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthServiceAccessibilityMask) representing which of the passed [HealthActivityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthActivityMask) values are available under the given constraints.

bool health\_service\_events\_subscribe([HealthEventHandler](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthEventHandler) handler, void \* context)

Subscribe to HealthService events. This allocates a cache on the application's heap of up to 2048 bytes that will be de-allocated if you call [health\_service\_events\_unsubscribe()](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_events_unsubscribe). If there's not enough heap available, this function will return `false` and will not subscribe to any events.

#### Parameters
 handler

Developer-supplied event handler function.

 context

Developer-supplied context pointer.

#### Returns

`true` on success, `false` on failure.

bool health\_service\_events\_unsubscribe(void)

Unsubscribe from HealthService events.

#### Returns

`true` on success, `false` on failure.

bool health\_service\_set\_heart\_rate\_sample\_period([uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) interval\_sec)

Set the desired sampling period for heart rate readings. Normally, the system will sample the heart rate using a sampling period that is automatically chosen to provide useful information without undue battery drain (it automatically samples more often during periods of intense activity, and less often when the user is idle). If desired though, an application can request a specific sampling period using this call. The system will use this as a suggestion, but does not guarantee that the requested period will be used. The actual sampling period may be greater or less due to system needs or heart rate sensor reading quality issues.

Each time a new heart rate reading becomes available, a `HealthEventHeartRateUpdate` event will be sent to the application's `HealthEventHandler`. The sample period request will remain in effect the entire time the app is running unless it is explicitly cancelled (by calling this method again with 0 as the desired interval). If the app exits without first cancelling the request, it will remain in effect even for a limited time afterwards. To determine how long it will remain active after the app exits, use `health_service_get_heart_rate_sample_period_expiration_sec`.

Unless the app explicitly needs to access to historical high-resolution heart rate data, it is best practice to always cancel the sample period request before exiting in order to maximize battery life. Historical heart rate data can be accessed using the `health_service_get_minute_history` call.

#### Parameters
 interval\_sec

desired interval between heart rate reading updates. Pass 0 to go back to automatically chosen intervals.

#### Returns

`true` on success, `false` on failure

[uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) health\_service\_get\_heart\_rate\_sample\_period\_expiration\_sec(void)

Return how long a heart rate sample period request (sent via `health_service_set_heart_rate_sample_period`) will remain active after the app exits. If there is no current request by this app, this call will return 0.

#### Returns

The number of seconds the heart rate sample period request will remain active after the app exits, or 0 if there is no active request by this app.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

[HealthMetricAlert](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricAlert) \* health\_service\_register\_metric\_alert([HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) metric, [HealthValue](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthValue) threshold)

Register for an alert when a metric crosses the given threshold. When the metric crosses this threshold (either goes above or below it), a HealthEventMetricAlert event will be generated. To cancel this registration, pass the returned [HealthMetricAlert](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricAlert) value to [health\_service\_cancel\_metric\_alert](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_cancel_metric_alert). The only metric currently supported by this call is HealthMetricHeartRateBPM, but future versions may support additional metrics. To see if a specific metric is supported by this call, use:

```
time\_t now = time(NULL);HealthServiceAccessibilityMask accessible =health\_service\_metric\_aggregate\_averaged\_accessible(metric, now, now, HealthAggregationAvg,HealthServiceTimeScopeOnce);bool alert\_supported = (accessible & HealthServiceAccessibilityMaskAvailable);
```

In the current implementation, only one alert per metric can be registered at a time. Future implementations may support two or more simulataneous alert registrations per metric. To change the alert threshold in the current implementation, cancel the original registration using `health_service_cancel_metric_alert` before registering the new threshold.

#### Parameters
 metric

Which [HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) to query.

 threshold

The threshold value.

#### Returns

handle to the alert registration on success, NULL on failure

[HealthMetricAlert](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricAlert) \* health\_service\_register\_metric\_alert([HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) metric, [HealthValue](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthValue) threshold)

Register for an alert when a metric crosses the given threshold. When the metric crosses this threshold (either goes above or below it), a HealthEventMetricAlert event will be generated. To cancel this registration, pass the returned [HealthMetricAlert](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricAlert) value to [health\_service\_cancel\_metric\_alert](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_cancel_metric_alert). The only metric currently supported by this call is HealthMetricHeartRateBPM, but future versions may support additional metrics. To see if a specific metric is supported by this call, use:

```
time\_t now = time(NULL);HealthServiceAccessibilityMask accessible =health\_service\_metric\_aggregate\_averaged\_accessible(metric, now, now, HealthAggregationAvg,HealthServiceTimeScopeOnce);bool alert\_supported = (accessible & HealthServiceAccessibilityMaskAvailable);
```

In the current implementation, only one alert per metric can be registered at a time. Future implementations may support two or more simulataneous alert registrations per metric. To change the alert threshold in the current implementation, cancel the original registration using `health_service_cancel_metric_alert` before registering the new threshold.

#### Parameters
 metric

Which [HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) to query.

 threshold

The threshold value.

#### Returns

handle to the alert registration on success, NULL on failure

[HealthMetricAlert](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricAlert) \* health\_service\_register\_metric\_alert([HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) metric, [HealthValue](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthValue) threshold)

Register for an alert when a metric crosses the given threshold. When the metric crosses this threshold (either goes above or below it), a HealthEventMetricAlert event will be generated. To cancel this registration, pass the returned [HealthMetricAlert](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricAlert) value to [health\_service\_cancel\_metric\_alert](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_cancel_metric_alert). The only metric currently supported by this call is HealthMetricHeartRateBPM, but future versions may support additional metrics. To see if a specific metric is supported by this call, use:

```
time\_t now = time(NULL);HealthServiceAccessibilityMask accessible =health\_service\_metric\_aggregate\_averaged\_accessible(metric, now, now, HealthAggregationAvg,HealthServiceTimeScopeOnce);bool alert\_supported = (accessible & HealthServiceAccessibilityMaskAvailable);
```

In the current implementation, only one alert per metric can be registered at a time. Future implementations may support two or more simultaneous alert registrations per metric. To change the alert threshold in the current implementation, cancel the original registration using `health_service_cancel_metric_alert` before registering the new threshold.

#### Parameters
 metric

Which [HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) to query.

 threshold

The threshold value.

#### Returns

handle to the alert registration on success, NULL on failure

bool health\_service\_cancel\_metric\_alert([HealthMetricAlert](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricAlert) \* alert)

Cancel an metric alert previously created with [health\_service\_register\_metric\_alert](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_register_metric_alert).

#### Parameters
 alert

the [HealthMetricAlert](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricAlert) previously returned by [health\_service\_register\_metric\_alert](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_register_metric_alert)

#### Returns

`true` on success, `false` on failure

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) health\_service\_get\_minute\_history([HealthMinuteData](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMinuteData) \* minute\_data, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) max\_records, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) \* time\_start, [time\_t](https://developer.repebble.com/docs/c/Standard_C/Time.md#time_t) \* time\_end)

Return historical minute data records. This fills in the `minute_data` array parameter with minute by minute statistics of the user's steps, average watch orientation, etc. The data is returned in time order, with the oldest minute data returned at `minute_data[0]`.

##### Note

If the return value is zero, `time_start` and `time_end` are meaningless. It's not guaranteed that all records contain valid data, even if the return value is greater than zero. Check `HealthMinuteData.is_invalid` to see if a given record contains valid data.

#### Parameters
 minute\_data

Pointer to an array of [HealthMinuteData](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMinuteData) records that will be filled in with the historical minute data.

 max\_records

The maximum number of records the `minute_data` array can hold.

 time\_start (inout)

On entry, the UTC time of the first requested record. On exit, the UTC time of the first second of the first record actually returned. If `time_start` on entry is somewhere in the middle of a minute interval, this function behaves as if the caller passed in the start of that minute.

 time\_end (inout)

On entry, the UTC time of the end of the requested range of records. On exit, the UTC time of the end of the last record actually returned (i.e. start time of last record + 60). If `time_end` on entry is somewhere in the middle of a minute interval, this function behaves as if the caller passed in the end of that minute.

#### Returns

Actual number of records returned. May be less then the maximum requested.

[MeasurementSystem](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#MeasurementSystem) health\_service\_get\_measurement\_system\_for\_display([HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) metric)

Get the preferred measurement system for a given [HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric), if the user has chosen a preferred system and it is applicable to that metric.

#### Parameters
 metric

A metric value chosen from [HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric).

#### Returns

A value from [MeasurementSystem](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#MeasurementSystem) if applicable, else MeasurementSystemUnknown.

[uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) health\_service\_peek\_hrv\_ppi\_ms(void)

Get the most recent HRV peak-to-peak interval in milliseconds. The value is captured from HealthEventHRVUpdate events, so it only updates while this app is subscribed via [health\_service\_events\_subscribe()](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_events_subscribe) and holds an HRV sample period.

#### Returns

PPI in ms, or 0 if no reading available.

bool health\_service\_set\_hrv\_sample\_period([uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) interval\_sec)

Request HRV (peak-to-peak interval) sampling. While any app holds an HRV sample period, the sensor collects HRV alongside heart rate and HealthEventHRVUpdate events are delivered to health service subscribers. The HRV and heart rate sample periods ([health\_service\_set\_heart\_rate\_sample\_period](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_set_heart_rate_sample_period)) share the app's single sensor subscription: both may be active at once, the sensor is driven at the shorter of the two periods, and setting one period to 0 clears only that request.

#### Parameters
 interval\_sec

desired sampling interval in seconds; 0 unsubscribes.

#### Returns

true on success.

## Data Structure Documentation

struct HealthMinuteData

Structure representing a single minute data record returned by [health\_service\_get\_minute\_history()](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_get_minute_history). The `orientation` field encodes the angle of the watch in the x-y plane (the "yaw") in the lower 4 bits (360 degrees linearly mapped to 1 of 16 different values) and the angle to the z axis (the "pitch") in the upper 4 bits. The `vmc` value is a measure of the total amount of movement seen by the watch. More vigorous movement yields higher VMC values.

#### Data Fields
uint8\_t steps

Number of steps taken in this minute.

uint8\_t orientation

Quantized average orientation.

[uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) vmc

Vector Magnitude Counts (vmc).

bool is\_invalid

`true` if the item doesn't represents actual data and should be ignored.

[AmbientLightLevel](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#AmbientLightLevel) light

Instantaneous light level during this minute.

uint8\_t paddinguint8\_t heart\_rate\_bpm

heart rate in beats per minute

uint8\_t reserved

Reserved for future use.

## Enum Documentation

enum HealthMetric

Health metric values used to retrieve health data. For example, using [health\_service\_sum()](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_sum).

#### Enumerators
HealthMetricStepCount

The number of steps counted.

HealthMetricActiveSeconds

The number of seconds spent active (i.e. not resting).

HealthMetricWalkedDistanceMeters

The distance walked, in meters.

HealthMetricSleepSeconds

The number of seconds spent sleeping.

HealthMetricSleepRestfulSeconds

The number of sleep seconds in the 'restful' or deep sleep state.

HealthMetricRestingKCalories

The number of kcal (Calories) burned while resting due to resting metabolism.

HealthMetricActiveKCalories

The number of kcal (Calories) burned while active.

HealthMetricHeartRateBPM

The heart rate, in beats per minute. This is a filtered value that is at most 15 minutes old.

HealthMetricHeartRateRawBPM

The raw heart rate value of the most recent sample, in beats per minute.

enum HealthServiceTimeScope

Used by [health\_service\_sum\_averaged()](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_sum_averaged) to specify how the average is computed.

#### Enumerators
HealthServiceTimeScopeOnce

No average computed. The result is the same as calling [health\_service\_sum()](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_sum).

HealthServiceTimeScopeWeekly

Compute average using the same day from each week. For example, every Monday if the passed in time range falls on a Monday.

HealthServiceTimeScopeDailyWeekdayOrWeekend

Compute average using either weekdays (Monday to Friday) or weekends (Saturday and Sunday), depending on which day the passed in time range falls.

HealthServiceTimeScopeDaily

Compute average across all days of the week.

enum HealthAggregation

Used by [health\_service\_aggregate\_averaged()](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_aggregate_averaged) to specify what type of aggregation to perform. This aggregation is applied to the metric before the average is computed.

#### Enumerators
HealthAggregationSum

Sum the metric. The result is the same as calling [health\_service\_sum\_averaged()](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_sum_averaged). This operation is only applicable for metrics that accumulate, like HealthMetricStepCount, HealthMetricActiveSeconds, etc.

HealthAggregationAvg

Use the average of the metric. This is only applicable for metrics that measure instantaneous values, like HealthMetricHeartRateBPM.

HealthAggregationMin

Use the minimum value of the metric. This is only applicable for metrics that measure instantaneous values, like HealthMetricHeartRateBPM.

HealthAggregationMax

Use the maximum value of the metric. This is only applicable for metrics that measure instantaneous values, like HealthMetricHeartRateBPM.

enum HealthActivity

Health-related activities that can be accessed using.

#### Enumerators
HealthActivityNone

No special activity.

HealthActivitySleep

The 'sleeping' activity.

HealthActivityRestfulSleep

The 'restful sleeping' activity.

HealthActivityWalk

The 'walk' activity.

HealthActivityRun

The 'run' activity.

HealthActivityOpenWorkout

The 'generic' activity.

enum HealthIterationDirection

Iteration direction, passed to [health\_service\_activities\_iterate()](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_activities_iterate). When iterating backwards (`HealthIterationDirectionPast`), activities that have a greater value for `time_end` come first. When iterating forward (`HealthIterationDirectionFuture`), activities that have a smaller value for `time_start` come first.

#### Enumerators
HealthIterationDirectionPast

Iterate into the past.

HealthIterationDirectionFuture

Iterate into the future.

enum HealthServiceAccessibilityMask

Possible values returned by [health\_service\_metric\_accessible()](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_metric_accessible). The values are used in combination as a bitmask. For example, to check if any data is available for a given request use: bool any\_data\_available = value & HealthServiceAccessibilityMaskAvailable;.

#### Enumerators
HealthServiceAccessibilityMaskAvailable

Return values are available and represent the collected health information.

HealthServiceAccessibilityMaskNoPermission

The user hasn't granted permission.

HealthServiceAccessibilityMaskNotSupported

The queried combination of time span and [HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) or [HealthActivityMask](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthActivityMask) is currently unsupported.

HealthServiceAccessibilityMaskNotAvailable

No samples were recorded for the given time span.

enum HealthEventType

Health event enum. Passed into the [HealthEventHandler](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthEventHandler).

#### Enumerators
HealthEventSignificantUpdate

All data is considered as outdated and apps should re-read all health data. This happens after an app is subscribed via [health\_service\_events\_subscribe()](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_events_subscribe), on a change of the day, or in other cases that significantly change the underlying data.

HealthEventMovementUpdate

Recent values around HealthMetricStepCount, HealthMetricActiveSeconds, or HealthMetricWalkedDistanceMeters have changed.

HealthEventSleepUpdate

Recent values around HealthMetricSleepSeconds, HealthMetricSleepRestfulSeconds, HealthActivitySleep, and HealthActivityRestfulSleep changed.

HealthEventMetricAlert

A metric has crossed the threshold set by [health\_service\_register\_metric\_alert](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_register_metric_alert).

HealthEventHeartRateUpdate

Value of HealthMetricHeartRateBPM or HealthMetricHeartRateRawBPM has changed.

HealthEventHRVUpdate

A new HRV peak-to-peak interval reading is available.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

enum AmbientLightLevel

Light level enum.

#### Enumerators
AmbientLightLevelUnknownAmbientLightLevelVeryDarkAmbientLightLevelDarkAmbientLightLevelLightAmbientLightLevelVeryLight

enum AmbientLightLevel

Light level enum.

#### Enumerators
AmbientLightLevelUnknownAmbientLightLevelVeryDarkAmbientLightLevelDarkAmbientLightLevelLightAmbientLightLevelVeryLight

enum AmbientLightLevel

Light level enum.

#### Enumerators
AmbientLightLevelUnknown

No reading available.

AmbientLightLevelVeryDark

Well below the dark threshold.

AmbientLightLevelDark

Below the dark threshold.

AmbientLightLevelLight

At or slightly above the dark threshold.

AmbientLightLevelVeryLight

Well above the dark threshold.

enum MeasurementSystem

Types of measurement system a [HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) may be measured in.

#### Enumerators
MeasurementSystemUnknown

The measurement system is unknown, or does not apply to the chosen metric.

MeasurementSystemMetric

The metric measurement system.

MeasurementSystemImperial

The imperial measurement system.

## Typedef Documentation

 typedef int32\_t HealthValue

Type used to represent [HealthMetric](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetric) values.

 typedef struct [HealthMetricAlert](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthMetricAlert) HealthMetricAlert

Type used as a handle to a registered metric alert (returned by [health\_service\_register\_metric\_alert](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_register_metric_alert))

 typedef [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) HealthActivityMask

Expresses a set of [HealthActivity](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#HealthActivity) values as a bitmask.

 typedef bool(\* HealthActivityIteratorCB)(HealthActivity activity, time\_t time\_start, time\_t time\_end, void \*context) 

Callback used by [health\_service\_activities\_iterate()](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_activities_iterate).

#### Parameters
 activity

Which activity the caller is being informed about.

 time\_start

Start UTC time of the activity.

 time\_end

End UTC time of the activity.

 context

The `context` parameter initially passed to [health\_service\_activities\_iterate()](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_activities_iterate).

#### Returns

`true` if you are interested in more activities, or `false` to stop iterating.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

 typedef void(\* HealthEventHandler)(HealthEventType event, void \*context) 

Developer-supplied event handler, called when a health-related event occurs after subscribing via [health\_service\_events\_subscribe()](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_events_subscribe);.

#### Parameters
 event

The type of health-related event that occured.

 context

The developer-supplied context pointer.

 typedef void(\* HealthEventHandler)(HealthEventType event, void \*context) 

Developer-supplied event handler, called when a health-related event occurs after subscribing via [health\_service\_events\_subscribe()](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_events_subscribe);.

#### Parameters
 event

The type of health-related event that occured.

 context

The developer-supplied context pointer.

 typedef void(\* HealthEventHandler)(HealthEventType event, void \*context) 

Developer-supplied event handler, called when a health-related event occurs after subscribing via [health\_service\_events\_subscribe()](https://developer.repebble.com/docs/c/Foundation/Event_Service/HealthService.md#health_service_events_subscribe);.

#### Parameters
 event

The type of health-related event that occurred.

 context

The developer-supplied context pointer.

## Macro Definition Documentation

#define HealthActivityMaskAll ((HealthActivityOpenWorkout \<\< 1) - 1)

A mask value representing all available activities.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

#define PBL\_IF\_HEALTH\_ELSE ( if\_true, if\_false)

Convenience macro to switch between two expressions depending on health support. On platforms with health support the first expression will be chosen, the second otherwise.

#define PBL\_IF\_HEALTH\_ELSE ( if\_true, if\_false)

Convenience macro to switch between two expressions depending on health support. On platforms with health support the first expression will be chosen, the second otherwise.

#define PBL\_IF\_HEALTH\_ELSE ( if\_true, if\_false)

Convenience macro to switch between two expressions depending on health support. On platforms with health support the first expression will be chosen, the second otherwise.


---


---

# Microphone

Source: https://developer.repebble.com/docs/c/User_Interface/Microphone/

The APIs on this page will only work with SDK 4.9+.

## Function Documentation

[MicStreamStartResult](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicStreamStartResult) mic\_stream\_to\_phone\_start(MicStreamHandlers handlers, void \* context)

Starts streaming the microphone to the app's PebbleKit JS companion.

#### Parameters
 handlers

`stopped` is required

 context

Passed to the handlers

void mic\_stream\_to\_phone\_stop(void)

Stops streaming. Safe to call when not streaming.

bool mic\_stream\_to\_phone\_is\_active(void)

#### Returns

true while the app is streaming to the phone, including while the phone has yet to accept the stream

MicCaptureStartResult mic\_capture\_start(MicCaptureHandlers handlers, void \* context)

Both handlers are required. Capture starts immediately on success.

void mic\_capture\_stop(void)

Stops capture without calling stopped. Safe while idle.

bool mic\_capture\_is\_active(void)

bool layer\_get\_mic\_accessory\_bounds(const Layer \* layer, [GRect](https://developer.repebble.com/docs/c/Graphics/Graphics_Types.md#GRect) \* bounds\_out)

Get the area next to the system Listening indicator, for the app's own content while it uses the microphone. On rectangular displays the indicator is a bar along the bottom of the screen that shrinks into a square in the bottom-left corner after a few seconds. The bar's height stays obstructed (see [layer\_get\_unobstructed\_bounds](https://developer.repebble.com/docs/c/User_Interface/Layers.md#layer_get_unobstructed_bounds)) and this is the rest of it, to the right of the square: a place for a timer, a level meter or a hint.

Draw in it whenever this returns true. The bar covers it at first and uncovers it as it shrinks, so there is nothing to time. It keeps the bar's height while the indicator slides in and out, so what is drawn in it moves with the indicator. The app redraws whenever it moves, as for the unobstructed area.

It is true from when the app starts using the microphone until the indicator has slid away. On round displays the indicator is a small dome that leaves no room, so this is always false: show that content in the unobstructed area instead.

#### Parameters
 layer

The layer for which to get the area, in its coordinates. The area is clipped to the layer's sides, but not to its top or bottom.

 bounds\_out

The area, or an empty rectangle when there is none.

#### Returns

false when the app is not using the microphone, on round displays and when the area is beside the layer.

#### See Also
[UnobstructedArea](https://developer.repebble.com/docs/c/User_Interface/UnobstructedArea.md)

## Data Structure Documentation

struct MicCaptureHandlers

#### Data Fields
[MicCaptureDataHandler](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicCaptureDataHandler) data[MicCaptureStoppedHandler](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicCaptureStoppedHandler) stopped

struct MicStreamHandlers

#### Data Fields
[MicStreamStartedHandler](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicStreamStartedHandler) started[MicStreamStoppedHandler](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#MicStreamStoppedHandler) stopped

## Enum Documentation

enum MicStreamStartResult

Result of [mic\_stream\_to\_phone\_start](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_stream_to_phone_start).

#### Enumerators
MicStreamStartOk

The stream was requested; `started` is called once the phone accepts it.

MicStreamStartErrBusy

The microphone is in use (by this app or the system)

MicStreamStartErrNotForeground

The app is not in the foreground.

MicStreamStartErrInvalidArgs

Invalid arguments.

MicStreamStartErrNoMemory

Not enough memory to start the stream.

MicStreamStartErrWatchface

Watchfaces can never stream.

MicStreamStartErrUnavailable

This watch has no microphone.

enum MicStreamStopReason

Why the stream ended.

#### Enumerators
MicStreamStopReasonStopped

The app stopped the stream.

MicStreamStopReasonFocusLost

The app lost focus, e.g. a notification appeared.

MicStreamStopReasonInterrupted

The system took the microphone, e.g. for dictation.

MicStreamStopReasonPhone

The phone refused, stopped or lost the stream.

MicStreamStopReasonError

An unexpected error.

enum MicCaptureStartResult

#### Enumerators
MicCaptureStartOkMicCaptureStartErrBusyMicCaptureStartErrNotForegroundMicCaptureStartErrInvalidArgsMicCaptureStartErrWatchfaceMicCaptureStartErrUnavailableMicCaptureStartErrPermissionDeniedMicCaptureStartErrNoMemory

enum MicCaptureStopReason

#### Enumerators
MicCaptureStopReasonFocusLostMicCaptureStopReasonInterruptedMicCaptureStopReasonPermissionRevoked

## Typedef Documentation

 typedef void(\* MicStreamStartedHandler)(void \*context) 

Handler called once the phone has accepted the stream and audio is flowing.

 typedef void(\* MicStreamStoppedHandler)(MicStreamStopReason reason, void \*context) 

Handler called when the stream ends for a reason other than the app stopping it. The stream is gone by the time it is called.

 typedef void(\* MicCaptureDataHandler)(const int16\_t \*samples, size\_t sample\_count, void \*context) 

Runs on the app task. Samples are valid only during this callback. Slow consumers drop frames; each callback receives 320 samples (20 ms).

 typedef void(\* MicCaptureStoppedHandler)(MicCaptureStopReason reason, void \*context) 

Called on the app task when capture ends involuntarily.

## Macro Definition Documentation

#define MIC\_CAPTURE\_SAMPLE\_RATE 16000

Local 16 kHz mono signed 16-bit PCM capture. Requires an explicit Microphone grant synced from the phone. Grants persist offline until updated by the phone. Only foreground watchapps can capture. The system displays its Listening banner (see [layer\_get\_mic\_accessory\_bounds](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#layer_get_mic_accessory_bounds)). Capture and [mic\_stream\_to\_phone\_start](https://developer.repebble.com/docs/c/User_Interface/Microphone.md#mic_stream_to_phone_start) cannot run at the same time.


---


---

# Speaker

Source: https://developer.repebble.com/docs/c/User_Interface/Speaker/

The APIs on this page will only work with SDK 4.9+.

Controlling the speaker

The Speaker API provides calls that let you play sounds through the watch's speaker. You can play simple note sequences (melodies), single tones, or stream raw PCM audio.

Note sequences are compact representations of melodies using MIDI-like note definitions, supporting 4 basic waveforms: sine, square, triangle, and sawtooth.

Raw PCM streaming allows apps to generate arbitrary audio in configurable formats.

## Function Documentation

bool speaker\_play\_notes(const [SpeakerNote](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerNote) \* notes, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) num\_notes, uint8\_t volume)

Play a sequence of notes on the speaker.

#### Parameters
 notes

Array of [SpeakerNote](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerNote) structs defining the melody

 num\_notes

Number of notes in the array (max SPEAKER\_MAX\_NOTES)

 volume

Playback volume (0-100)

#### Returns

true if playback started successfully

bool speaker\_play\_tracks(const [SpeakerTrack](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerTrack) \* tracks, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) num\_tracks, uint8\_t volume)

Play N monophonic tracks in parallel, mixed (polyphony).

#### Parameters
 tracks

Array of track descriptors (notes + optional sample).

 num\_tracks

Number of tracks. Must be \>= 1 and \<= SPEAKER\_MAX\_TRACKS.

 volume

Playback volume (0-100).

#### Returns

true if playback started successfully.

bool speaker\_play\_tone([uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) frequency\_hz, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) duration\_ms, uint8\_t volume, [SpeakerWaveform](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerWaveform) waveform)

Play a single tone on the speaker (convenience wrapper).

#### Parameters
 frequency\_hz

Tone frequency in Hz

 duration\_ms

Tone duration in milliseconds (max 10000)

 volume

Playback volume (0-100)

 waveform

Waveform to use

#### Returns

true if playback started successfully

bool speaker\_stream\_open([SpeakerPcmFormat](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerPcmFormat) format, uint8\_t volume)

Open a raw PCM stream for app-generated audio.

#### Parameters
 format

PCM format specifying sample rate and bit depth

 volume

Playback volume (0-100)

#### Returns

true if stream opened successfully

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) speaker\_stream\_write(const void \* data, [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) num\_bytes)

Write PCM data to the open stream.

#### Parameters
 data

Buffer of PCM data in the format specified at open

 num\_bytes

Number of bytes to write

#### Returns

Number of bytes actually written (may be less if buffer is full)

void speaker\_stream\_close(void)

Close the PCM stream. Buffered data will be played before stopping. Completion is asynchronous; use [speaker\_stop()](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#speaker_stop) to cancel immediately.

void speaker\_stop(void)

Stop any active speaker playback immediately.

void speaker\_set\_volume(uint8\_t volume)

Set the speaker volume.

#### Parameters
 volume

Volume level (0-100)

[SpeakerStatus](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerStatus) speaker\_get\_status(void)

Get the current speaker status.

#### Returns

Current [SpeakerStatus](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerStatus)

void speaker\_set\_finish\_callback([SpeakerFinishedCallback](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerFinishedCallback) cb, void \* ctx)

Register a callback invoked when speaker playback ends. The callback runs on the app task.

#### Parameters
 cb

Callback to invoke, or NULL to unregister.

 ctx

User context passed back to cb.

bool speaker\_is\_muted(void)

Check whether the speaker is currently muted system-wide. The watch can mute the speaker either always-on (Settings → Sounds & Haptics) or for the duration of Quiet Time (Settings → Quiet Time). Apps cannot override the mute, but they can use this to adapt UI or skip long sounds the user won't hear.

#### Returns

true if the speaker is currently muted

## Data Structure Documentation

struct SpeakerNote

A single note in a sequence.

#### Data Fields
uint8\_t midi\_note

MIDI note number (0-127, 60=C4).

0 = rest (silence).

uint8\_t waveform

[SpeakerWaveform](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerWaveform) value.

[uint16\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint16_t) duration\_ms

Note duration in ms (max 10000).

uint8\_t velocity

Volume 0-127 (0 = use global volume).

uint8\_t reserved

Reserved, set to 0.

struct SpeakerSample

A raw PCM sample that can be pitch-shifted when played by a track.

#### Data Fields
const void \* data

Mono signed PCM in the given format.

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) num\_bytes

Size of data in bytes.

[SpeakerPcmFormat](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerPcmFormat) format

Sample rate + bit depth (see [SpeakerPcmFormat](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerPcmFormat)).

uint8\_t base\_midi\_note

The MIDI note at which the sample plays unshifted (e.g.

60 = C4). Notes above/below this value are produced by resampling.

bool loop

If true, the sample restarts from the beginning each time it runs out, and keeps playing until the owning note's duration elapses.

struct SpeakerTrack

A single monophonic voice.

Multiple tracks are mixed together by [speaker\_play\_tracks()](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#speaker_play_tracks) to produce polyphony.

#### Data Fields
const [SpeakerNote](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerNote) \* notes

Array of notes to play sequentially.

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) num\_notes

Length of the notes array.

const [SpeakerSample](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#SpeakerSample) \* sample

If non-NULL, notes are played by pitch-shifting this sample; note.waveform is ignored.

If NULL, notes use their waveform field.

## Enum Documentation

enum SpeakerWaveform

Waveform used to synthesize a note.

#### Enumerators
SpeakerWaveformSine

Sine wave.

SpeakerWaveformSquare

Square wave.

SpeakerWaveformTriangle

Triangle wave.

SpeakerWaveformSawtooth

Sawtooth wave.

SpeakerWaveformCount

Number of waveforms.

enum SpeakerPcmFormat

PCM audio format for speaker streaming.

Bit layout: bit0 = sample rate (0=8kHz, 1=16kHz), bit1 = bit depth (0=8-bit, 1=16-bit). All formats are mono signed PCM (8-bit samples are signed [-128,127], not unsigned).

#### Enumerators
SpeakerPcmFormat\_8kHz\_8bit

8kHz 8-bit signed (1 byte/sample)

SpeakerPcmFormat\_16kHz\_8bit

16kHz 8-bit signed (1 byte/sample)

SpeakerPcmFormat\_8kHz\_16bit

8kHz 16-bit signed little-endian (2 bytes/sample)

SpeakerPcmFormat\_16kHz\_16bit

16kHz 16-bit signed little-endian (2 bytes/sample)

SpeakerPcmFormatCount

Number of formats.

enum SpeakerStatus

Speaker status.

#### Enumerators
SpeakerStatusIdleSpeakerStatusPlayingSpeakerStatusDraining

enum SpeakerFinishReason

Reason reported when speaker playback ends.

#### Enumerators
SpeakerFinishReasonDone

Playback completed naturally.

SpeakerFinishReasonStopped

Playback was stopped by the app.

SpeakerFinishReasonPreempted

Preempted by higher priority source.

SpeakerFinishReasonError

An error occurred.

## Typedef Documentation

 typedef void(\* SpeakerFinishedCallback)(SpeakerFinishReason reason, void \*ctx) 

Callback invoked when playback finishes.

#### Parameters
 reason

Why playback ended

 ctx

User context

## Macro Definition Documentation

#define SPEAKER\_MAX\_NOTES 256

Maximum number of notes in a single [speaker\_play\_notes()](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#speaker_play_notes) call.

#define SPEAKER\_MAX\_TRACKS 4

Maximum number of parallel tracks in a single [speaker\_play\_tracks()](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#speaker_play_tracks) call.

#define SPEAKER\_MAX\_SAMPLE\_BYTES\_TOTAL (16 \* 1024)

Maximum total sample-data bytes across all tracks in one [speaker\_play\_tracks()](https://developer.repebble.com/docs/c/User_Interface/Speaker.md#speaker_play_tracks) call.


---


---

# Vibes

Source: https://developer.repebble.com/docs/c/User_Interface/Vibes/

Controlling the vibration motor

The Vibes API provides calls that let you control Pebble’s vibration motor.

The vibration motor can be used as a visceral mechanism for giving immediate feedback to the user. You can use it to highlight important moments in games, or to draw the attention of the user. However, you should use the vibration feature sparingly, because sustained use will rapidly deplete Pebble’s battery, and vibrating Pebble too much and too often can become annoying for users.

## Function Documentation

void vibes\_cancel(void)

Cancel any in-flight vibe patterns; this is a no-op if there is no on-going vibe.

void vibes\_short\_pulse(void)

Makes the watch emit one short vibration.

void vibes\_long\_pulse(void)

Makes the watch emit one long vibration.

void vibes\_double\_pulse(void)

Makes the watch emit two brief vibrations.

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

void vibes\_enqueue\_custom\_pattern([VibePattern](https://developer.repebble.com/docs/c/User_Interface/Vibes.md#VibePattern) pattern)

Makes the watch emit a ‘custom’ vibration pattern.

#### Parameters
 pattern

An arbitrary vibration pattern

#### See Also
[VibePattern](https://developer.repebble.com/docs/c/User_Interface/Vibes.md#VibePattern)

void vibes\_enqueue\_custom\_pattern([VibePattern](https://developer.repebble.com/docs/c/User_Interface/Vibes.md#VibePattern) pattern)

Makes the watch emit a ‘custom’ vibration pattern.

#### Parameters
 pattern

An arbitrary vibration pattern

#### See Also
[VibePattern](https://developer.repebble.com/docs/c/User_Interface/Vibes.md#VibePattern)

void vibes\_enqueue\_custom\_pattern([VibePattern](https://developer.repebble.com/docs/c/User_Interface/Vibes.md#VibePattern) pattern)

Makes the watch emit a 'custom' vibration pattern.

#### Parameters
 pattern

An arbitrary vibration pattern

#### See Also
[VibePattern](https://developer.repebble.com/docs/c/User_Interface/Vibes.md#VibePattern)

## Data Structure Documentation

- [SDK 3](javascript:void(0);)
- [SDK 4](javascript:void(0);)
- [SDK 4.9+](javascript:void(0);)

struct VibePattern

Data structure describing a vibration pattern.

A pattern consists of at least 1 vibe-on duration, optionally followed by alternating vibe-off + vibe-on durations. Each segment may have a different duration.

Example code:

```
// Vibe pattern: ON for 200ms, OFF for 100ms, ON for 400ms:static const uint32\_t const segments[] = { 200, 100, 400 };VibePattern pat = {.durations = segments,.num\_segments = ARRAY\_LENGTH(segments),};vibes\_enqueue\_custom\_pattern(pat);
```

#### Data Fields
const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) \* durations

Pointer to an array of segment durations, measured in milli-seconds.

The maximum allowed duration is 10000ms.

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) num\_segments

The length of the array of durations.

#### See Also
[vibes\_enqueue\_custom\_pattern](https://developer.repebble.com/docs/c/User_Interface/Vibes.md#vibes_enqueue_custom_pattern)

struct VibePattern

Data structure describing a vibration pattern.

A pattern consists of at least 1 vibe-on duration, optionally followed by alternating vibe-off + vibe-on durations. Each segment may have a different duration.

Example code:

```
// Vibe pattern: ON for 200ms, OFF for 100ms, ON for 400ms:static const uint32\_t const segments[] = { 200, 100, 400 };VibePattern pat = {.durations = segments,.num\_segments = ARRAY\_LENGTH(segments),};vibes\_enqueue\_custom\_pattern(pat);
```

#### Data Fields
const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) \* durations

Pointer to an array of segment durations, measured in milli-seconds.

The maximum allowed duration is 10000ms.

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) num\_segments

The length of the array of durations.

#### See Also
[vibes\_enqueue\_custom\_pattern](https://developer.repebble.com/docs/c/User_Interface/Vibes.md#vibes_enqueue_custom_pattern)

struct VibePattern

Data structure describing a vibration pattern.

A pattern consists of at least 1 vibe-on duration, optionally followed by alternating vibe-off + vibe-on durations. Each segment may have a different duration.

Example code:

```
// Vibe pattern: ON for 200ms, OFF for 100ms, ON for 400ms:static const uint32\_t segments[] = { 200, 100, 400 };VibePattern pat = {.durations = segments,.num\_segments = ARRAY\_LENGTH(segments),};vibes\_enqueue\_custom\_pattern(pat);
```

#### Data Fields
const [uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) \* durations

Pointer to an array of segment durations, measured in milli-seconds.

The maximum allowed duration is 10000ms.

[uint32\_t](https://developer.repebble.com/docs/c/Standard_C.md#uint32_t) num\_segments

The length of the array of durations.

#### See Also
[vibes\_enqueue\_custom\_pattern](https://developer.repebble.com/docs/c/User_Interface/Vibes.md#vibes_enqueue_custom_pattern)


---


---

# PBWatch Class Reference

Source: https://developer.repebble.com/docs/pebblekit-ios/Classes/PBWatch/

| Inherits from | NSObject |
| Declared in | PBWatch.h |

## Overview

Represents a Pebble watch.

## Other Methods

### central

The central that is managing this watch.

`@property (nonatomic, weak, readonly) PBPebbleCentral *central`

#### Discussion

This property is KVO-compliant.

#### Declared In

`PBWatch.h`

### –&nbsp;isNew

YES if the receiver it’s the first time that watch has been seen.

`- (BOOL)isNew`

#### Discussion

This property is KVO-compliant.

#### Declared In

`PBWatch.h`

### connected

YES if the receiver is connected and NO if the receiver is disconnected.

`@property (nonatomic, assign, readonly, getter=isConnected) BOOL connected`

#### Discussion

This property is KVO-compliant.

#### Declared In

`PBWatch.h`

### name

The human-friendly name of the receiver. This is the same name as the user will see in the iOS Bluetooth Settings.

`@property (nonatomic, copy, readonly) NSString *name`

#### Declared In

`PBWatch.h`

### serialNumber

The serial number of the receiver.

`@property (nonatomic, copy, readonly) NSString *serialNumber`

#### Declared In

`PBWatch.h`

### versionInfo

The versionInfo of the receiver.

`@property (nonatomic, strong, readonly) PBVersionInfo *versionInfo`

#### See Also

- `PBVersionInfo`

#### Declared In

`PBWatch.h`

### delegate

The delegate of the watch that will be notified of disconnections and errors.

`@property (nonatomic, weak) id<PBWatchDelegate> __nullable delegate`

#### See Also

- `PBWatchDelegate`

#### Declared In

`PBWatch.h`

### userInfo

The userInfo property can be used to associate application specific data with the watch. Note that the application itself is responsible for persisting the information if neccessary.

`@property (nonatomic, strong) id __nullable userInfo`

#### Declared In

`PBWatch.h`

### lastConnectedDate

The date when the watch was last known to be [connected](#//api/name/connected). This date will be updated automatically when the watch connects and disconnects. While the watch is being [connected](#//api/name/connected), this date will not be updated.

`@property (nonatomic, strong, readonly) NSDate *lastConnectedDate`

#### Declared In

`PBWatch.h`

### –&nbsp;friendlyDescription

Developer-friendly debugging description of the watch.

`- (NSString *)friendlyDescription`

#### Return Value

developer-friendly summary of the receiver, including software and hardware version information, if available.

#### Declared In

`PBWatch.h`

### –&nbsp;releaseSharedSession

Releases the shared session to the watch (if one exists). ( **Deprecated:** Remove usages of this method. The implementation is empty.)

`- (void)releaseSharedSession`

#### Discussion

Depending on availability a per-app dedicated Bluetooth LE based session (CoreBluetooth.framework) will be used to talk to the watch. In other cases a Bluetooth Classic based session (ExternalAccessory.framework) will be used that is shared between all 3rd party iOS apps.

Once the user is done using the app/watch-integration, the shared sessions has to be released using this method so it can be used by other apps.

#### Declared In

`PBWatch.h`

## Golf Methods

### –&nbsp;golfGetIsSupported:

Queries the watch whether Golf Messages are supported.

`- (void)golfGetIsSupported:(void ( ^ ) ( PBWatch *watch , BOOL isGolfSupported ))fetchedBlock`

#### Parameters
_fetchedBlock_The block that will be called when the inquiry has finished. The block will be called asynchronously on the queue that was originally used when calling this method. watch: The watch on which the query was performed. isGolfSupported: YES if Golf Messages are supported, NO if not. 

#### Discussion

Must be called from the main thread.

#### Declared In

`PBWatch+Golf.h`

### –&nbsp;golfAppLaunch:

Send a command to launch the golf app on the watch that the receiver represents.

`- (void)golfAppLaunch:(void ( ^ __nullable ) ( PBWatch *watch , NSError *__nullable error ))onSent`

#### Parameters
_onSent_The handler that will be called when the launch command has been sent or timed out (after 1.5 secs). watch: the recipient of the command. error: nil if the operation was successful, or else an NSError with more information on why it failed. 

#### Discussion

Must be called from the main thread.

#### Declared In

`PBWatch+Golf.h`

### –&nbsp;golfAppKill:

Send a command to kill the golf app on the watch that the receiver represents.

`- (void)golfAppKill:(void ( ^ __nullable ) ( PBWatch *watch , NSError *__nullable error ))onSent`

#### Parameters
_onSent_The handler that will be called when the kill command has been sent or timed out (after 1.5 secs). watch: the recipient of the command. error: nil if the operation was successful, or else an NSError with more information on why it failed. 

#### Discussion

Must be called from the main thread.

#### Declared In

`PBWatch+Golf.h`

### –&nbsp;golfAppUpdate:onSent:

Sends an update to the golf app on the watch that the receiver represents. Must be called from the main thread.

`- (void)golfAppUpdate:(NSDictionary *)update onSent:(void ( ^ __nullable ) ( PBWatch *watch , NSError *__nullable error ))onSent`

#### Parameters
_update_The update to send. Use one or more keys from PBGolfFrontKey, PBGolfMidKey, PBGolfBackKey, PBGolfHoleKey, or PBGolfParKey. Note that the value for each key MUST be of NSString type._onSent_The handler that will be called when the update has been sent or timed out (after 1.5 secs). watch: the recipient of the command. error: nil if the operation was successful, or else an NSError with more information on why it failed. 

#### Declared In

`PBWatch+Golf.h`

### –&nbsp;golfAppAddReceiveUpdateHandler:

Add a receive handler for incoming Golf updates that are send by the Golf watch application.

`- (id)golfAppAddReceiveUpdateHandler:(BOOL ( ^ ) ( PBWatch *watch , GolfAppCommand command ))onReceive`

#### Parameters
_onReceive_The block that will be called every time a new update message arrives. watch: The receiver of the update. command: The command as sent by the watch. 

#### Return Value

An opaque handle object representing the installed receive handler, that can be used in [golfAppRemoveUpdateHandler:](#//api/name/golfAppRemoveUpdateHandler:)

#### Discussion

Must be called from the main thread.

#### See Also

- `GolfAppCommand`
- `- golfAppRemoveUpdateHandler:`

#### Declared In

`PBWatch+Golf.h`

### –&nbsp;golfAppRemoveUpdateHandler:

Removes a receive handler that was previously installed using [golfAppAddReceiveUpdateHandler:](#//api/name/golfAppAddReceiveUpdateHandler:)

`- (void)golfAppRemoveUpdateHandler:(id)opaqueHandle`

#### Parameters
_opaqueHandle_The handle object as returned by golfAppAddReceiveUpdateHandler:

#### Discussion

Must be called from the main thread.

#### See Also

- `- golfAppAddReceiveUpdateHandler:`

#### Declared In

`PBWatch+Golf.h`

### –&nbsp;golfSetTitle:icon:onSent:

Assigns a custom title and icon to the golf app on the watch.

`- (void)golfSetTitle:(NSString *)title icon:(UIImage *)icon onSent:(void ( ^ __nullable ) ( PBWatch *watch , NSError *__nullable error ))onSent`

#### Parameters
_title_The custom title (max. 20 bytes of UTF-8 string)_icon_The custom icon (max. 32x32 pixels, black/white only)_onSent_The handler that will be called when the title and icon have been set or timed out. watch: the recipient of the title and icon. error: nil if the operation was successful, or else an NSError with more information on why it failed. 

#### Discussion

Must be called from the main thread.

It is recommended to perform this as the first call after [golfGetIsSupported:](#//api/name/golfGetIsSupported:) to avoid changing the title and icon while it is being displayed in the menu as to avoid confusion.

#### Declared In

`PBWatch+Golf.h`

## Ping Methods

### –&nbsp;pingWithCookie:onPong:onTimeout:

Sends a ping to the watch.

`- (void)pingWithCookie:(uint32_t)cookie onPong:(void ( ^ __nullable ) ( PBWatch *watch , uint32_t cookie ))onPong onTimeout:(void ( ^__nullable ) ( PBWatch *watch , uint32_t cookie ))onTimeout`

#### Parameters
_cookie_A number identifying the ping._onPong_The block handler that will be called when the “pong” reply from the watch has been received._onTimeout_The block handler that will be called when the watch failed to reply in time.

#### Discussion

Must be called from the main thread.

#### Declared In

`PBWatch+Ping.h`

## SportsDeprecated Methods

### –&nbsp;sportsAppSetLabel:onSent:

Send a command to the sports app on the watch that the receiver represents, to set the preferred data label (either PACE or SPEED) and corresponding units. ( **Deprecated:** Prefer using [PBSportsUpdate pace] or [PBSportsUpdate speed].)

`- (void)sportsAppSetLabel:(BOOL)isPace onSent:(void ( ^ __nullable ) ( PBWatch *watch , NSError *__nullable error ))onSent`

#### Parameters
_isPace_YES to request the pace label or NO to request the speed label._onSent_The handler that will be called when the unit command has been sent or timed out (after 1.5 secs). watch: the recipient of the command. error: nil if the operation was successful, or else an NSError with more information on why it failed. 

#### Discussion

Must be called from the main thread.

#### Declared In

`PBWatch+Sports.h`

### –&nbsp;sportsAppSetMetric:onSent:

Send a command to the sports app on the watch that the receiver represents, to set the preferred unit system, either metric or imperial. ( **Deprecated:** Prefer using [PBWatch(Sports) sportsAppSetUnitSystem:onSent:])

`- (void)sportsAppSetMetric:(BOOL)isMetric onSent:(void ( ^ __nullable ) ( PBWatch *watch , NSError *__nullable error ))onSent`

#### Parameters
_isMetric_YES to request metric units or NO to request imperial units._onSent_The handler that will be called when the unit command has been sent or timed out (after 1.5 secs). watch: the recipient of the command. error: nil if the operation was successful, or else an NSError with more information on why it failed. 

#### Discussion

Must be called from the main thread.

#### Declared In

`PBWatch+Sports.h`

## AppMessages Methods

### –&nbsp;appMessagesGetIsSupported:

Queries the watch whether AppMessages are supported.

`- (void)appMessagesGetIsSupported:(void ( ^ ) ( PBWatch *watch , BOOL isAppMessagesSupported ))fetchedBlock`

#### Parameters
_fetchedBlock_The block that will be called when the inquiry has finished. The block will be called asynchronously on the queue that was originally used when calling this method. watch: The watch on which the query was performed. isAppMessagesSupported: YES if AppMessages are supported, NO if not. 

#### Discussion

Must be called from the main thread.

#### Declared In

`PBWatch+AppMessages.h`

### –&nbsp;appMessagesPushUpdate:onSent:

Pushes an update to the watch application with UUID as set using [[PBPebbleCentral setAppUUID:]](../../Classes/PBPebbleCentral/#//api/name/appUUID).

`- (void)appMessagesPushUpdate:(NSDictionary<NSNumber*,id> *)dictionary onSent:(void ( ^ __nullable ) ( PBWatch *watch , NSDictionary *update , NSError *__nullable error ))onSent`

#### Parameters
_dictionary_Contains the key/value pairs to update. The dictionary can only contain items with an NSNumber key and only contain NSString, NSNumber or NSData values. Use the methods in the NSNumber (stdint) category to create NSNumbers with specific types standard integer types._onSent_The block that will be called when the message was accepted, rejected or timed out. watch: The watch to which the update was sent. update: The dictionary that was sent. error: If there was a problem, this will contain information about the underlying problem. See PBErrorCode for error codes. 

#### Discussion

Must be called from the main thread.

#### Declared In

`PBWatch+AppMessages.h`

### –&nbsp;appMessagesPushUpdate:withUUID:onSent:

Pushes an update to the watch application with the specified UUID.

`- (void)appMessagesPushUpdate:(NSDictionary<NSNumber*,id> *)dictionary withUUID:(NSUUID *)appUUID onSent:(void ( ^ __nullable ) ( PBWatch *watch , NSDictionary *update , NSError *__nullable error ))onSent`

#### Parameters
_dictionary_Contains the key/value pairs to update. The dictionary can only contain items with an NSNumber key and only contain NSString, NSNumber or NSData values. Use the methods in the NSNumber (stdint) category to create NSNumbers with specific types standard integer types._appUUID_The UUID of the watchapp to which the update should be sent._onSent_The block that will be called when the message was accepted, rejected or timed out. watch: The watch to which the update was sent. update: The dictionary that was sent. error: If there was a problem, this will contain information about the underlying problem. See PBErrorCode for error codes. 

#### Discussion

Must be called from the main thread.

#### Declared In

`PBWatch+AppMessages.h`

### –&nbsp;appMessagesAddReceiveUpdateHandler:

Add a receive handler for incoming updates that are send by the watch application with UUID as set using [[PBPebbleCentral setAppUUID:]](../../Classes/PBPebbleCentral/#//api/name/appUUID).

`- (id)appMessagesAddReceiveUpdateHandler:(BOOL ( ^ ) ( PBWatch *watch , NSDictionary<NSNumber*,id> *update ))onReceive`

#### Parameters
_onReceive_The block that will be called every time a new update message arrives. watch: The watch that has sent the update. update: The dictionary containing the values sent by the watch. 

#### Return Value

An opaque handle object representing the installed receive handler, that can be used in [appMessagesRemoveUpdateHandler:](#//api/name/appMessagesRemoveUpdateHandler:)

#### Discussion

Must be called from the main thread.

#### See Also

- `- appMessagesRemoveUpdateHandler:`

#### Declared In

`PBWatch+AppMessages.h`

### –&nbsp;appMessagesAddReceiveUpdateHandler:withUUID:

Add a receive handler for incoming updates that are send by the watch application with the specified UUID.

`- (id)appMessagesAddReceiveUpdateHandler:(BOOL ( ^ ) ( PBWatch *watch , NSDictionary<NSNumber*,id> *update ))onReceive withUUID:(NSUUID *)appUUID`

#### Parameters
_onReceive_The block that will be called every time a new update message arrives. You should always return YES so than an ACK is sent to the watch. watch: The watch that has sent the update. update: The dictionary containing the values sent by the watch. _appUUID_The UUID of the watchapp for which sent messages should be handled by the onReceive block.

#### Return Value

An opaque handle object representing the installed receive handler, that can be used in [appMessagesRemoveUpdateHandler:](#//api/name/appMessagesRemoveUpdateHandler:)

#### Discussion

Must be called from the main thread.

#### See Also

- `- appMessagesRemoveUpdateHandler:`

#### Declared In

`PBWatch+AppMessages.h`

### –&nbsp;appMessagesRemoveUpdateHandler:

Removes a receive handler that was previously installed using [appMessagesAddReceiveUpdateHandler:](#//api/name/appMessagesAddReceiveUpdateHandler:)

`- (void)appMessagesRemoveUpdateHandler:(id)opaqueHandle`

#### Parameters
_opaqueHandle_The handle object as returned by appMessagesAddReceiveUpdateHandler:

#### Discussion

Must be called from the main thread.

#### See Also

- `- appMessagesAddReceiveUpdateHandler:`

#### Declared In

`PBWatch+AppMessages.h`

### –&nbsp;appMessagesLaunch:

Sends a command to launch the watch application with UUID as set using [[PBPebbleCentral setAppUUID:]](../../Classes/PBPebbleCentral/#//api/name/appUUID)

`- (void)appMessagesLaunch:(void ( ^ __nullable ) ( PBWatch *watch , NSError *__nullable error ))onSent`

#### Parameters
_onSent_The block that will be called after the launch command has been sent to the watch. watch: The watch to which the command was sent. error: If there was a problem, this will contain information about the underlying problem. See PBErrorCode for error codes. 

#### Discussion

Must be called from the main thread.

#### Declared In

`PBWatch+AppMessages.h`

### –&nbsp;appMessagesLaunch:withUUID:

Sends a command to launch the watch application with the specified UUID.

`- (void)appMessagesLaunch:(void ( ^ __nullable ) ( PBWatch *watch , NSError *__nullable error ))onSent withUUID:(NSUUID *)appUUID`

#### Parameters
_onSent_The block that will be called after the launch command has been sent to the watch. watch: The watch to which the command was sent. error: If there was a problem, this will contain information about the underlying problem. See PBErrorCode for error codes. _appUUID_The UUID of the watch application to launch.

#### Discussion

Must be called from the main thread.

#### Declared In

`PBWatch+AppMessages.h`

### –&nbsp;appMessagesKill:

Sends a command to kill the watch application with UUID as set using [[PBPebbleCentral setAppUUID:]](../../Classes/PBPebbleCentral/#//api/name/appUUID).

`- (void)appMessagesKill:(void ( ^ __nullable ) ( PBWatch *watch , NSError *__nullable error ))onSent`

#### Parameters
_onSent_The block that will be called after the kill command has been sent to the watch. watch: The watch to which the command was sent. error: If there was a problem, this will contain information about the underlying problem. See PBErrorCode for error codes. 

#### Discussion

Must be called from the main thread.

#### Declared In

`PBWatch+AppMessages.h`

### –&nbsp;appMessagesKill:withUUID:

Sends a command to kill the watch application with the specified UUID.

`- (void)appMessagesKill:(void ( ^ __nullable ) ( PBWatch *watch , NSError *__nullable error ))onSent withUUID:(NSUUID *)appUUID`

#### Parameters
_onSent_The block that will be called after the kill command has been sent to the watch. watch: The watch to which the command was sent. error: If there was a problem, this will contain information about the underlying problem. See PBErrorCode for error codes. _appUUID_The UUID of the watch application to launch.

#### Discussion

Must be called from the main thread.

#### Declared In

`PBWatch+AppMessages.h`

## Legacy Methods

### –&nbsp;closeSession:

Closes the communication session with the watch. ( **Deprecated:** Use [PBWatch releaseSharedSession])

`- (void)closeSession:(void ( ^ __nullable ) ( void ))onDone`

#### Parameters
_onDone_Callback block that will be called after the closing of the session has completed. If there is no open session, the onDone block will (also) be executed asynchronously on the calling queue.

#### Discussion

Since there is only one, shared session for all 3rd party iOS apps, an app should close the session after the user is done using the app/watch-integration, so it can be used by other apps.

The communication session is implicitely opened automatically when needed.

#### Declared In

`PBWatch+Legacy.h`

## Sports Methods

### –&nbsp;sportsGetIsSupported:

Queries the watch whether Sports Messages are supported.

`- (void)sportsGetIsSupported:(void ( ^ ) ( PBWatch *watch , BOOL isSportsSupported ))fetchedBlock`

#### Parameters
_fetchedBlock_The block that will be called when the inquiry has finished. The block will be called asynchronously on the queue that was originally used when calling this method. watch: the recipient of the query. isSportsSupported: YES if Sports API is supported, NO otherwise. 

#### Discussion

Must be called from the main thread.

#### Declared In

`PBWatch+Sports.h`

### –&nbsp;sportsAppLaunch:

Send a command to launch the sports app on the watch that the receiver represents.

`- (void)sportsAppLaunch:(void ( ^ __nullable ) ( PBWatch *watch , NSError *__nullable error ))onSent`

#### Parameters
_onSent_The handler that will be called when the launch command has been sent or timed out (after 1.5 secs). watch: the recipient of the command. error: nil if the operation was successful, or else an NSError with more information on why it failed. 

#### Discussion

Must be called from the main thread, and before [sportsAppSetMetric:onSent:](#//api/name/sportsAppSetMetric:onSent:) or [sportsAppUpdate:onSent:](#//api/name/sportsAppUpdate:onSent:).

#### Declared In

`PBWatch+Sports.h`

### –&nbsp;sportsAppKill:

Send a command to kill the sports app on the watch that the receiver represents.

`- (void)sportsAppKill:(void ( ^ __nullable ) ( PBWatch *watch , NSError *__nullable error ))onSent`

#### Parameters
_onSent_The handler that will be called when the kill command has been sent or timed out (after 1.5 secs). watch: the recipient of the command. error: nil if the operation was successful, or else an NSError with more information on why it failed. 

#### Discussion

Must be called from the main thread.

#### Declared In

`PBWatch+Sports.h`

### –&nbsp;sportsAppSetUnitSystem:onSent:

Send a command to the sports app on the watch that the receiver represents, to set the preferred unit system.

`- (void)sportsAppSetUnitSystem:(PBUnitSystem)unitSystem onSent:(void ( ^ __nullable ) ( PBWatch *watch , NSError *__nullable error ))onSent`

#### Parameters
_unitSystem_PBUnitSystemMetric to request metric units or PBUnitSystemImperial to request imperial units._onSent_The handler that will be called when the unit command has been sent or timed out (after 1.5 secs). watch: the recipient of the command. error: nil if the operation was successful, or else an NSError with more information on why it failed. 

#### Discussion

Must be called from the main thread.

#### Declared In

`PBWatch+Sports.h`

### –&nbsp;sportsAppSetActivityState:onSent:

Send a command to the sports app on the watch that the receiver represents, to set the state of the sports activity. Currently only `SportsAppActivityStateRunning` and `SportsAppActivityStatePaused` are supported.

`- (void)sportsAppSetActivityState:(SportsAppActivityState)state onSent:(void ( ^ __nullable ) ( PBWatch *watch , NSError *__nullable error ))onSent`

#### Parameters
_state_The new sports activity state_onSent_The handler that will be called when the unit command has been sent or timed out (after 1.5 secs). watch: the recipient of the command. error: nil if the operation was successful, or else an NSError with more information on why it failed. 

#### Discussion

Must be called from the main thread.

#### Declared In

`PBWatch+Sports.h`

### –&nbsp;sportsAppUpdate:onSent:

Sends the update to the sports app on the watch that the receiver represents.

`- (void)sportsAppUpdate:(NSDictionary *)update onSent:(void ( ^ __nullable ) ( PBWatch *watch , NSError *__nullable error ))onSent`

#### Parameters
_update_The update to send._onSent_The handler that will be called when the unit command has been sent or timed out (after 1.5 secs). watch: the recipient of the command. error: nil if the operation was successful, or else an NSError with more information on why it failed. 

#### Discussion

Must be called from the main thread.

The valid keys and values for the dictionary are the following:

- `PBSportsTimeKey`: the string representing the time. The value must be an `NSString`. The maximum number of characters is about 8.
- `PBSportsDistanceKey`: the string representing the distance. The value must be an `NSString`. The maximum number of characters is about 5.
- `PBSportsDataKey`: the string representing the pace or the speed. The value must be an `NSString`. The maximum number of characters is about 5.
- `PBSportsActivityStateKey`: the state of the activity. The value must be an `NSNumber` created using +[NSNumber(stdint) pb\_numberWithUint8:]. The value must be one of the values from the enum [SportsAppActivityState](../../Constants/SportsAppActivityState/).
- `PBSportsIsPaceKey`: whether the value sent in `PBSportsDataKey` is the pace (use value 1) or the speed (use value 0). You don’t need to continously send this value. The value must be an `NSNumber` created using +[NSNumber(stdin) pb\_numberWithUint8:].
- `PBSportsHeartBPMKey`: the current heart rate in beats per minute. The value must be an `NSNumber` created using [NSNumber(stdin) pb\_numberWithUint8:].
- `PBSportsCustomLabelKey`: the string to show as a custom label. The value must be an `NSString`. The maximum number of characters is about 10. The string will be transformed into upper case before being sent to the watch.
- `PBSportsCustomValueKey`: the string to show as a custom value. The value must be an `NSString`. The maximum number of characters is about 8.

#### Declared In

`PBWatch+Sports.h`

### –&nbsp;sportsAppAddReceiveUpdateHandler:

Add a receive handler for incoming Sports updates that are send by the Sports watch application.

`- (id)sportsAppAddReceiveUpdateHandler:(BOOL ( ^ ) ( PBWatch *watch , SportsAppActivityState state ))onReceive`

#### Parameters
_onReceive_The block that will be called every time a new update message arrives. watch: The watch that has sent the update. state: The new sports activity state as set by the watch. 

#### Return Value

An opaque handle object representing the installed receive handler, that can be used in [sportsAppRemoveUpdateHandler:](#//api/name/sportsAppRemoveUpdateHandler:).

#### Discussion

Must be called from the main thread.

#### See Also

- `SportsAppActivityState`
- `- sportsAppRemoveUpdateHandler:`

#### Declared In

`PBWatch+Sports.h`

### –&nbsp;sportsAppRemoveUpdateHandler:

Removes a receive handler that was previously installed using [sportsAppAddReceiveUpdateHandler:](#//api/name/sportsAppAddReceiveUpdateHandler:).

`- (void)sportsAppRemoveUpdateHandler:(id)opaqueHandle`

#### Parameters
_opaqueHandle_The handle object as returned by sportsAppAddReceiveUpdateHandler:

#### Discussion

Must be called from the main thread.

#### See Also

- `- sportsAppAddReceiveUpdateHandler:`

#### Declared In

`PBWatch+Sports.h`

### –&nbsp;sportsSetTitle:icon:onSent:

Assigns a custom title and icon to the sports app on the watch.

`- (void)sportsSetTitle:(NSString *)title icon:(UIImage *)icon onSent:(void ( ^ __nullable ) ( PBWatch *watch , NSError *__nullable error ))onSent`

#### Parameters
_title_The custom title (max. 20 bytes of UTF-8 string)_icon_The custom icon (max. 32x32 pixels, black/white only). This image cannot be nil._onSent_The handler that will be called when the title and icon have been set or timed out. watch: the recipient of the custom title and icon. error: nil if the operation was successful, or else an NSError with more information on why it failed. 

#### Discussion

Must be called from the main thread.

It is recommended to perform this as the first call after [sportsGetIsSupported:](#//api/name/sportsGetIsSupported:) to avoid changing the title and icon while it is being displayed in the menu as to avoid confusion.

#### Declared In

`PBWatch+Sports.h`


---


---

# PBWatchDelegate Protocol Reference

Source: https://developer.repebble.com/docs/pebblekit-ios/Protocols/PBWatchDelegate/

| Conforms to | NSObject |
| Declared in | PBWatch.h |

### –&nbsp;watchDidDisconnect:

Called when the watch got disconnected.

`- (void)watchDidDisconnect:(PBWatch *)watch`

#### Parameters
_watch_The watch that was disconnected.

#### Declared In

`PBWatch.h`

### –&nbsp;watch:handleError:

Called when the watch caught an error.

`- (void)watch:(PBWatch *)watch handleError:(NSError *)error`

#### Parameters
_watch_The watch that caught the error._error_The error catch by the watch.

#### Declared In

`PBWatch.h`

### –&nbsp;watchWillResetSession:

Called when an internal session is about to be reset.

`- (void)watchWillResetSession:(PBWatch *)watch`

#### Parameters
_watch_The watch that will reset its session.

#### Declared In

`PBWatch.h`

### –&nbsp;watchDidOpenSession:

Called when an internal session is opened

`- (void)watchDidOpenSession:(PBWatch *)watch`

#### Parameters
_watch_The watch that opened a session.

#### Declared In

`PBWatch.h`

### –&nbsp;watchDidCloseSession:

Called when an internal EASession is closed

`- (void)watchDidCloseSession:(PBWatch *)watch`

#### Parameters
_watch_The watch that closed its session.

#### Declared In

`PBWatch.h`


---


---

# Accelerometer

Source: https://developer.repebble.com/pebbleos/docs/drivers/accel/

An accelerometer reports batches of samples, shakes and double taps to the listener a consumer registers, the accelerometer service in the Pebble firmware. Drivers keep no buffers and hide the hardware state, such as FIFO modes: the consumer asks for a sampling interval and a batch size, and the driver picks the configuration.

| 

 | 

 |
| --- | --- |
| 

Directory

 | 

`drivers/imu`

 |
| 

Header

 | 

`pbl/drivers/accel.h`

 |
| 

Kconfig

 | 

`CONFIG_ACCEL`, enabled by the application

 |
| 

Role

 | 

`ACCEL`

 |
| 

Sample

 | 

[Accelerometer: Samples and gestures](https://developer.repebble.com/pebbleos/docs/samples/drivers/accel.md)

 |
| 

API

 | 

[API reference](https://developer.repebble.com/pebbleos/apidoc/d9/d01/group __drivers__ accel.html)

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

ST LIS2DW12

 | 

`st,lis2dw12`

 | 

`CONFIG_ACCEL_LIS2DW12`

 |
| 

ST LSM6DSO

 | 

`st,lsm6dso`

 | 

`CONFIG_ACCEL_LSM6DSO`

 |
| 

Simulator

 | 

—

 | 

`CONFIG_ACCEL_SIM`

 |

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/drivers/accel.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/drivers/accel.md).


---


---

# Battery

Source: https://developer.repebble.com/pebbleos/docs/drivers/battery/

A battery describes the cell a board has, from the devicetree, for chargers and fuel gauges: its capacity, charge currents and voltage, internal resistance and open-circuit voltage curve. It is a description, not a device, built when the devicetree has one.

| 

 | 

 |
| --- | --- |
| 

Directory

 | 

`drivers/battery`

 |
| 

Header

 | 

`pbl/drivers/battery.h`

 |
| 

API

 | 

[API reference](https://developer.repebble.com/pebbleos/apidoc/d3/d4b/group __drivers__ battery.html)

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

Simple battery

 | 

`simple-battery`

 | 

`CONFIG_BATTERY_SIMPLE`

 |

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/drivers/battery.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/drivers/battery.md).


---


---

# Bluetooth

Source: https://developer.repebble.com/pebbleos/docs/subsystems/bluetooth/

`subsys/bluetooth/` is the Bluetooth Low Energy stack interface. Its public API is `include/pbl/bluetooth/`, enabled by `CONFIG_BT`; the [API reference](https://developer.repebble.com/pebbleos/apidoc/d3/ddb/group__bluetooth.html) lists every module.

## Layering

The subsystem does not wrap NimBLE: it runs its host and adds what an application needs around it, and everything else is done with NimBLE directly. A connection is named by its NimBLE handle everywhere, and whoever needs its events follows them with `ble_gap_event_listener_register()`.

```
flowchart TD
  fw["Firmware<br/>pebble/services/bluetooth/"]
  glue["Bluetooth subsystem<br/>subsys/bluetooth/"]
  nimble["NimBLE host and port<br/>third_party/nimble"]
  nrf["NimBLE controller<br/>nRF52 radio"]
  sdc["SoftDevice Controller<br/>nRF54L, nonfree"]
  sifli["SiFli LCPU<br/>IPC, SF32LB52"]
  fake["Fake controller<br/>QEMU"]
  uart["H4 controller<br/>CONFIG_NIMBLE_HCI_UART"]
  fw --> glue --> nimble
  fw --> nimble
  nimble -- HCI --> nrf
  nimble -- HCI --> sdc
  nimble -- HCI --> sifli
  nimble -- HCI --> fake
  nimble -- HCI --> uart

  classDef app fill:#fa4a36,stroke:#fa4a36,color:#ffffff
  classDef system fill:#fd8a7c,stroke:#fd8a7c,color:#171717
  classDef base fill:#525252,stroke:#525252,color:#ffffff
  class fw app
  class glue,nimble system
  class nrf,sdc,sifli,fake,uart base
```

What the subsystem has:

| 

Part

 | 

Header

 | 

What for

 |
| --- | --- | --- |
| 

Start and stop

 | 

`pbl/bluetooth/init.h`

 | 

The host task, the services and the identity address

 |
| 

Bonds

 | 

`pbl/bluetooth/bond.h`

 | 

The store, and what is in it

 |
| 

Pairing

 | 

`pbl/bluetooth/gap.h`, `pairing_confirm.h`, `pairability.h`

 | 

Who may pair, and the confirmation by the user

 |
| 

Response time

 | 

`pbl/bluetooth/responsiveness.h`

 | 

The connection parameters, see below

 |
| 

Advertising

 | 

`pbl/bluetooth/adv.h`

 | 

What is on air, and at which interval, see below

 |
| 

GATT services

 | 

`pbl/bluetooth/gatts.h`, `subsys/bluetooth/services/`

 | 

What the device serves, see below

 |
| 

GATT clients

 | 

`pbl/bluetooth/clients/`

 | 

What it uses of a peer, see below

 |

The first four are the subsystem proper, `CONFIG_BT`. Advertising, the GATT server helpers and the clients each have an option of their own and build with NimBLE alone. Changes to the bonds and pairings are reported to listeners (`PBL_BT_BOND_LISTENER_DEFINE()`, `PBL_BT_PAIRING_LISTENER_DEFINE()`). With `CONFIG_SHELL` the subsystem has the `bt` command set, to which its users add their commands.

Beneath it sits NimBLE (`third_party/nimble`), which can also be used on its own, with `CONFIG_NIMBLE`: its port runs the host, and the link layer when the controller is in the image, on threads that `nimble_port_pebble_init()` starts, and the [NimBLE samples](https://developer.repebble.com/pebbleos/docs/samples.md) use its API directly. The HCI transport is chosen per SoC (`NIMBLE_HCI`): the NimBLE controller on the nRF52 radio, the Nordic SoftDevice Controller on the nRF54L, from the nonfree libraries and called directly with no HCI framing, the SiFli LCPU over IPC on SF32LB52, and a fake controller on QEMU that acknowledges every command so the host runs without a radio. On QEMU the phone link is the emulator’s serial channel, `pebble/debug/qemu/`.

## NimBLE port

`third_party/nimble` builds NimBLE from its submodule, with every option of its `syscfg.yml` files generated into Kconfig (`scripts/README.md`). The PebbleOS side of it is split by what it does:

| 

Directory

 | 

Contents

 |
| --- | --- |
| 

`port/`

 | 

The NPL on the kernel, `nimble_port_pebble_init()` and the threads it starts, the nRF52 interrupts and the TRNG

 |
| 

`transport/`

 | 

The HCI transports, chosen with `NIMBLE_HCI`, and the identity address the controller is given

 |
| 

`store/`

 | 

The backends NimBLE’s config store persists in

 |

An application brings NimBLE up as on its other ports: `nimble_port_init()`, then `ble_hs_cfg`, the store with `ble_store_config_init()` and the GATT services, then `nimble_port_pebble_init()`. The store keeps the keys of bonded peers and their CCCDs where its backend, `NIMBLE_STORE_BACKEND`, says:

| 

Backend

 | 

Keeps

 |
| --- | --- |
| 

`NIMBLE_STORE_BACKEND_RAM`

 | 

Nothing across a reset

 |
| 

`NIMBLE_STORE_BACKEND_SETTINGS`

 | 

Everything in `/nimble_store`, along with a local IRK generated once. The default with `CONFIG_SETTINGS`

 |
| 

`NIMBLE_STORE_BACKEND_PRF`

 | 

One bonding in the PRF store; the local IRK is left to whoever uses the store

 |

With `NIMBLE_STORE_SETTINGS_PRF_MIRROR` the settings backend shares its bonding with the PRF store as well: the one written last goes there, and the one found there is taken when the store loads.

The PRF store (`pbl/bluetooth/prf_store.h`, `BT_PRF_STORE`, in `subsys/bluetooth/prf_store`) is a flash partition of its own with the one bonding and the root keys the recovery firmware and the normal firmware share. It needs NimBLE for its types only. Recovery firmware in the field reads it, so the layout a device ships with is fixed. `BT_PRF_STORE_LAYOUT` chooses it:

| 

Layout

 | 

Is

 |
| --- | --- |
| 

`BT_PRF_STORE_LAYOUT_RECORDS`

 | 

A log of 140-byte records with one CRC, each holding all the store keeps: the last valid one is the store. The default

 |
| 

`BT_PRF_STORE_LAYOUT_LEGACY`

 | 

Entries of 256 bytes made of fields with a CRC each. What Asterix, Obelix and Getafix shipped with, and keep

 |

The types that describe a layout are the store’s own: a bonding goes in and comes out as the keys NimBLE stores for a peer, `struct ble_store_value_sec`. What writes returns an errno if the flash failed.

The Bluetooth subsystem uses that store too, and it is the only place bonds are kept. `pbl/bluetooth/bond.h` lists them by the peer’s identity address, deletes them, and reports the ones the stack adds, changes and deletes.

The firmware builds on that in its Bluetooth service:

- It keeps one bond, the phone’s: a new one replaces the others.

- The normal firmware keeps the store in the settings file, mirrored to the PRF store for the recovery firmware. That is also how a bond made in recovery firmware, or by firmware that kept bonds in a database of its own, comes in.

- The recovery firmware has no filesystem and uses the PRF backend.

- Both take the local IRK from the root keys in the PRF store, so that a phone sees one watch. The phone’s name is kept there as well.

## Response time

A connection is slow and frugal, or fast and costly, and which one is a matter of its parameters. Whoever needs it fast asks for a response time on a connection with `pbl_bt_responsiveness_request()`, with a request it owns (`struct pbl_bt_responsiveness_req`) and for a limited period; the fastest one asked for is negotiated with the central:

| 

Response time

 | 

Interval

 | 

Peripheral latency

 | 

Supervision timeout

 |
| --- | --- | --- | --- |
| 

`PBL_BT_RESPONSE_TIME_MAX`

 | 

45 to 60 ms

 | 

4

 | 

6 s

 |
| 

`PBL_BT_RESPONSE_TIME_MIN`

 | 

15 ms

 | 

0

 | 

6 s

 |

These are the defaults of the `BT_RESPONSE_TIME_*` options.

The interval is the time between two connection events, where both ends meet on a channel; the latency is the number of them the peripheral may skip when it has nothing to send, which saves it power without costing it latency of its own; the supervision timeout is how long the link survives without one.

Nothing is asked of the central before the first request, nor within a second of connecting: the specification recommends five, but iOS connects with a 720 ms supervision timeout and never raises it on its own, so the link is fragile until then. A request the central does not answer in 5 s is made again, three times at most; one that collides with a procedure of the central is made again 2 s later and does not count. A response time taken back holds for 2 s more, so that consecutive transfers do not go back and forth.

## The link of the firmware

The watch is a peripheral with one connection, the link (`pebble/services/bluetooth/link.c`). It follows it with a GAP listener, and tells the rest of the firmware about it:

- Any connection and disconnection, with `PEBBLE_BT_CONNECTION_EVENT`.

- The gateway: the link becomes the gateway’s once it is encrypted and its peer is bonded, and only then are the services of the phone used. That, and the loss of it, is told to the gateway service (`pebble/services/bluetooth/gateway.c`), which runs the clients on the main thread.

- The device name of the peer, read with the GAP client and kept with its bond.

## GATT clients

The clients of the services of a peer are built on NimBLE alone, and can be used without the rest of the subsystem:

- `pbl/bluetooth/clients/gatt.h` (`BT_GATT_CLIENT`) is what clients share. `pbl_bt_gattc_discover()` finds one service and the value and CCCD handles of its characteristics. A service client (`PBL_BT_GATTC_SERVICE_DEFINE()`) builds on it for one service of one connection: it subscribes, writes and reads by characteristic, and reports the outcomes and the notifications. Discoveries, subscriptions, reads and writes with a response are queued and run one at a time on the host task, since NimBLE cannot tell the responses of concurrent procedures apart; a write without a response is sent at once. Notification listeners are fed from a GAP event listener of the clients’ own, whoever handles the GAP events of a connection.

- `pbl/bluetooth/clients/gap.h` reads the device name of a peer.

- `pbl/bluetooth/clients/service_changed.h` tells when the services of a peer change, for the other clients to look for theirs again.

- `pbl/bluetooth/clients/ancs.h` (`BT_ANCS_CLIENT`) is the client of the Apple Notification Center Service. It reports the notifications of the device, and on request gets their attributes and those of their apps, gathering the responses that come in parts, and performs their actions. A client (`PBL_BT_ANCS_CLIENT_DEFINE()`) serves one connection and runs one request at a time; the values of the service are in `pbl/bluetooth/ancs.h`. The [iOS clients sample](https://developer.repebble.com/pebbleos/docs/samples/subsys/bluetooth/ios_clients.md) shows it.

- `pbl/bluetooth/clients/ams.h` (`BT_AMS_CLIENT`) is the client of the Apple Media Service: it sends commands to the media player, registers for attributes of the player, the queue and the track and reports their values as the device updates them, and reads the whole of a value that was cut. A client (`PBL_BT_AMS_CLIENT_DEFINE()`) serves one connection; the values of the service are in `pbl/bluetooth/ams.h`. The same sample shows it.

The firmware uses them for everything it needs from the phone, which it calls the gateway: the bonded peer, once its link is encrypted. `pebble/services/bluetooth/gateway.c` starts a client of each service when the gateway connects, and stops them when it goes:

| 

Service

 | 

Client

 | 

What for

 |
| --- | --- | --- |
| 

PPoGATT

 | 

`subsys/pp/transports/gatt/`

 | 

Sessions with the phone app, and with other apps: each hosts an instance of the service

 |
| 

Generic Attribute

 | 

The Service Changed client

 | 

When the phone indicates it, every client looks for its service again

 |
| 

ANCS

 | 

`pebble/services/notifications/ancs/ancs.c`, on the ANCS client

 | 

iOS notifications

 |
| 

AMS

 | 

`pebble/services/music/ams.c`, on the AMS client

 | 

iOS media control

 |

Each looks for its own service, in that order, so that the session with the phone app comes first. What a client reports on the NimBLE host thread is passed on to KernelMain, where the sessions (queueing, timeouts, the liveness check, the music service, the PPoGATT state machine) run.

## GATT services

`pbl/bluetooth/gatts.h` (`BT_GATT_SERVER`) is what the services of the device share: adding their definitions, notifying a value, and the order they are added in. Each service is defined with `PBL_BT_GATTS_SERVICE_DEFINE()` and a position, and `pbl_bt_start()` adds them by it. The order sets the attribute handles, which bonded peers cache, so it does not change for services that shipped:

| 

Position

 | 

Service

 | 

Where

 |
| --- | --- | --- |
| 

10

 | 

Device Information

 | 

`subsys/bluetooth/services/dis`

 |
| 

20

 | 

Pebble Pairing

 | 

`subsys/bluetooth/services/pps`

 |
| 

30

 | 

Battery

 | 

`subsys/bluetooth/services/bas`

 |
| 

40

 | 

Reversed PPoGATT

 | 

`subsys/pp/transports/gatt`, with the transport that uses it

 |

## Advertising

`pbl/bluetooth/adv.h` (`BT_ADV`) keeps connectable advertising in line with what there is to advertise. Whoever advertises describes its advertisements, each a function that sets the payloads, in order of priority, and enables them as they apply. The first one enabled is on air while there is no connection: at a short interval for a while, then at a long one. Advertising resumes when a connection ends or fails to establish, is tried again a second later when the stack refuses it, and is aired anew when the host synchronizes with its controller again. A peer that connects and drops over and over stops bringing the short interval back.

The firmware has two (`pebble/services/bluetooth/advertising.c`): one to be discovered, while there is no bond or a pairing screen is open, and one for the bonded phone to reconnect to, with an empty payload. They air at 20 ms, then at 1022.5 ms. The second one is behind `SERVICE_BLUETOOTH_ADV_RECONNECT`, which the recovery firmware leaves off: it only advertises to be discovered. A new phone, or the bonded one after it deleted its side of the bond, can then always find it.

## Modules

The [API reference](https://developer.repebble.com/pebbleos/apidoc/d3/ddb/group__bluetooth.html) documents every Bluetooth module.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/subsystems/bluetooth.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/subsystems/bluetooth.md).


---


---

# Heart rate monitor

Source: https://developer.repebble.com/pebbleos/docs/drivers/hrm/

A heart rate monitor measures heart rate and blood oxygen with an optical sensor, and reports its readings to the HRM manager service.

| 

 | 

 |
| --- | --- |
| 

Directory

 | 

`drivers/hrm`

 |
| 

Header

 | 

`pbl/drivers/hrm.h`

 |
| 

Kconfig

 | 

`CONFIG_HRM`, enabled by the application

 |
| 

API

 | 

[API reference](https://developer.repebble.com/pebbleos/apidoc/d3/d21/group __drivers__ hrm.html)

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

Goodix GH3X2X

 | 

—

 | 

`CONFIG_HRM_GH3X2X`

 |
| 

QEMU

 | 

—

 | 

`CONFIG_HRM_QEMU`

 |

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/drivers/hrm.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/drivers/hrm.md).


---


---

# STMicroelectronics STM32H747I-DISCO (stm32h747i_disco)

Source: https://developer.repebble.com/pebbleos/docs/boards/stm32h747i_disco/

## Overview

[![](https://developer.repebble.com/pebbleos/docs/images/stm32h747i_disco1.webp)](https://developer.repebble.com/pebbleos/docs/images/stm32h747i_disco1.webp)Board:

`stm32h747i_disco/m7`, `stm32h747i_disco/m4`

SoC:

ST STM32H747

The STM32H747I-DISCO is the ST Discovery kit for the dual-core STM32H747. Each core is a board of its own: `stm32h747i_disco/m7` for the Cortex-M7 and `stm32h747i_disco/m4` for the Cortex-M4.

## Hardware

- **SoC** : ST STM32H747XIH6, with an Arm Cortex-M7 with double-precision FPU and an Arm Cortex-M4 with single-precision FPU, 2 MiB flash and 1 MiB RAM

- **SDRAM** : 32 MiB

- **Flash** : two 64 MiB Quad-SPI NOR flashes

- **Clocks** : 25 MHz and 32.768 kHz crystals

- **Display** : 4” 800 × 480 TFT LCD with capacitive touch, on a MIPI DSI daughterboard

- **Audio** : SAI audio codec with a headset jack, and digital MEMS microphones

- **Ethernet** : 10/100 Mbit/s, on RJ45

- **USB** : USB OTG high-speed, on micro-AB

- **Storage** : microSD card slot

- **Buttons** : four-way joystick with select, a user button and a reset button

- **LEDs** : four user LEDs, green, orange, red and blue

- **Debug** : ST-LINK/V3E, with a virtual COM port, which also powers the kit

- **Connectors** : Arduino Uno V3, STMod+ and 8-bit camera

## Low power

The system reaches Stop and Standby only once both cores stop. The Cortex-M4 does not boot at reset on this kit: the Cortex-M7 starts it (`st,auto-boot`), and it has to run firmware that idles. A Cortex-M4 left held keeps the system out of both, and the Cortex-M7 warns of it at power-off.

## Flashing

The board embeds an ST-LINK, through which the `openocd` runner flashes it.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/boards/stm32h747i\_disco/index.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/boards/stm32h747i_disco/index.md).


---


---

# Local microphone capture

Source: https://developer.repebble.com/pebbleos/docs/reference/local-microphone/

SDK revision 111 adds `mic_capture_start`, `mic_capture_stop` and `mic_capture_is_active`. A watchapp receives signed 16-bit mono PCM at 16 kHz on its app task, in 320-sample (20 ms) callbacks. No audio is sent to the phone by this API. The sample pointer is valid only for the callback. A slow app drops frames once the two-frame kernel queue fills.

```
static void on\_audio(const int16\_t \*samples, size\_t count, void \*context) {// Consume or copy samples here.}static void on\_stopped(MicCaptureStopReason reason, void \*context) {// Capture has ended; a new start is required.}MicCaptureStartResult result = mic\_capture\_start((MicCaptureHandlers) {.data = on\_audio,.stopped = on\_stopped,}, NULL);// Later: mic\_capture\_stop();
```

Declare `manifestVersion: 2` and `usesPermissions: ["WatchMicrophone"]` in the `pebble` block of `package.json`. The updated phone app syncs only explicitly allowed Microphone decisions for installed apps while its experimental permission system is enabled. Permission granted automatically by a policy does not authorize local capture: enable the permission on the app’s page. Before the first sync, start returns `MicCaptureStartErrPermissionDenied` and the hardware remains stopped.

The grant is stored on the watch, so capture works after disconnecting the phone or rebooting the watch. An offline watch cannot receive a new grant or revocation until it reconnects. A connected revocation discards queued samples, stops capture and reports `MicCaptureStopReasonPermissionRevoked`. Disabling the permission system on the phone resyncs app metadata with microphone access denied.

Only foreground watchapps may capture. Watchfaces and workers are rejected. The OS displays its Listening banner; focus loss, app exit and dictation preemption stop capture. Permission updates that retain the current app’s grant do not interrupt it. Local capture and phone streaming share the microphone manager, so only one may run at a time: either start returns busy while the other runs, including while a stream waits for the phone.

## Synchronization

Firmware advertises capability bit 27, `app_permissions_support`. CoreApp keeps the watch microphone grant in its existing locker entry and sends it through the normal AppDB (`0x02`) sync, with the same app selection, sync limits and deletion handling. No separate permission database or UUID snapshot exists.

The optional wire extension is a little-endian `uint32_t` appended after the 96-byte app name: bit 0 authorizes the microphone. Only extended metadata (130 bytes) sets or clears the grant; legacy metadata (126 bytes), as an older companion sends, leaves the stored grant unchanged. Apps without a stored grant read as denied. CoreApp sends the extension only to capable firmware. The watch stores the grant in its own AppDB record keyed by the app UUID, keeping the app record at the legacy size that older firmware expects after a downgrade. Permission-only updates, extended metadata whose first 126 bytes match the stored record, preserve the app install ID and cached binary, so toggling the permission does not close or reinstall the app. Any other insert, including a resend of identical metadata, is handled as a reinstall. Metadata deletion revokes the grant.

Streaming and local capture share the same explicit Microphone decision. Automatic approval policies do not grant either API access. Decisions remain in the phone’s existing permission store; the locker field is its watch-sync projection, updated transactionally with the app’s sync hash.

### Trust

The AppDB permissions field is the only consent point for local capture: any extended insert with bit 0 set grants capture to that UUID, with no prompt on the watch beyond the Listening banner while the microphone runs. The watch keeps it out of apps’ reach (only the mobile app talks to BlobDB, and no app syscall writes the AppDB), but it cannot check what the companion does. A companion must only ever set the field from its own consent UI, never from an API an app can reach, including the app’s own PebbleKit JS.

The grant belongs to the app UUID, which the developer chooses, and survives reinstalls and upgrades. The companion is responsible for asking again when a different binary arrives under a granted UUID, e.g. a sideloaded app reusing it.

The AppDB extension is phone-controlled and not writable by an app syscall. Capture syscalls check task, app UUID and session token, validate app buffers, and copy PCM into the app’s memory. Events contain session tokens, never pointers into kernel memory. A stale event cannot dispatch into a later capture session.

The firmware and SDK must ship together: an older firmware does not contain the revision 111 function table entries. The existing `mic_stream_to_phone_*` API remains unchanged. Frozen SDK platforms expose unavailable stubs: start returns `MicCaptureStartErrUnavailable`, stop is a no-op and is-active returns false.

## In the emulator

The QEMU boards capture what the host sends over QEMU protocol 14 (`QemuProtocol_MicAudio`, 16 kHz mono signed 16-bit little-endian PCM), and silence when it sends nothing. The firmware queues up to 250 ms of it while an app captures or streams, and drops it otherwise. `pebble emu-mic` sends a tone, white noise or a WAV file, paced to real time.

The SDK emulator’s phone, pypkjs, stands in for CoreApp. It grants the microphone to every app that declares `WatchMicrophone` with manifestVersion 2, as if the user had allowed it, and refuses it to the rest with a log line saying why. It sends the grant in the app’s AppDB entry at install and answers streams to the running app’s PebbleKit JS with the same `audiostreamstart`, `audiostream` and `audiostreamstop` events. `pebble emu-permission WatchMicrophone --deny` refuses it as a user would, including mid-capture or mid-stream, and `--reset` undoes that. A watch emulator without pypkjs, such as `pbl qemu` with `pebble install --qemu`, gets no grant and has no phone to stream to.

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/reference/local-microphone.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/reference/local-microphone.md).


---


---

# Accelerometer: Samples and gestures

Source: https://developer.repebble.com/pebbleos/docs/samples/drivers/accel/

This sample reads the accelerometer, `ACCEL`, once with `pbl_accel_peek()`, then has it sample every 40 ms for 5 seconds, in batches of up to 10 samples, and counts the shakes and double taps it detects. A listener set with `pbl_accel_set_listener()` gets the batches and events. Batches carry the sensor’s raw samples with how to scale them to milli-g, and the listener runs with the device lock held, so the main thread takes that lock to read what it wrote.

On a watch, move it, shake it or tap it twice while the sample runs. On the emulator the simulator reports the watch lying flat, `z=-1000`, and no events.

Run:

`pbl samples samples/drivers/accel`

Boards:

every board

## Sources

src/main.c

```
#include \<errno.h\>#include \<stdint.h\>#include \<stdio.h\>#include \<pbl/drivers/accel.h\>#include \<pbl/kernel/delay.h\>#include \<pbl/util/math.h\>#define INTERVAL\_US 40000U#define BATCH 10U#define LISTEN\_S 5/\* Written by the listener, which runs with the device lock held. \*/static struct pbl\_accel\_sample s\_last;static unsigned int s\_samples;static unsigned int s\_shakes;static unsigned int s\_taps;static int16\_t prv\_axis(const AccelRawBatch \*batch, const uint8\_t \*sample, IMUCoordinateAxis axis) {const uint8\_t \*p = sample + batch-\>axis[axis].offset;int16\_t raw = (int16\_t)((uint16\_t)p[0] | ((uint16\_t)p[1] \<\< 8U));return (int16\_t)(batch-\>axis[axis].sign \* (int32\_t)raw \* batch-\>scale\_num / batch-\>scale\_den);}/\* Batches carry the sensor's raw samples, which the batch says how to scale to milli-g. \*/static void prv\_samples(const struct pbl\_accel \*accel, const AccelRawBatch \*batch,void \*user\_data) {const uint8\_t \*last = batch-\>data + (batch-\>num\_samples - 1U) \* batch-\>stride;if (batch-\>num\_samples == 0U) {return;}s\_last.x = prv\_axis(batch, last, AXIS\_X);s\_last.y = prv\_axis(batch, last, AXIS\_Y);s\_last.z = prv\_axis(batch, last, AXIS\_Z);s\_samples += batch-\>num\_samples;}static void prv\_event(const struct pbl\_accel \*accel, const struct pbl\_accel\_event \*event,void \*user\_data) {if (event-\>type == PBL\_ACCEL\_EVENT\_SHAKE) {s\_shakes++;} else if (event-\>type == PBL\_ACCEL\_EVENT\_DOUBLE\_TAP) {s\_taps++;}}static const struct pbl\_accel\_listener s\_listener = {.samples = prv\_samples,.event = prv\_event,};int main(void) {struct pbl\_accel\_sample now;uint32\_t interval\_us;uint32\_t batch;int ret;ret = pbl\_accel\_peek(ACCEL, &now);if (ret != 0) {fprintf(stderr, "accel: peek failed (%d)\n", ret);return ret;}printf("accel: now x=%d y=%d z=%d mg\n", now.x, now.y, now.z);pbl\_accel\_set\_listener(ACCEL, &s\_listener);ret = pbl\_accel\_set\_sampling\_interval(ACCEL, INTERVAL\_US, &interval\_us);if (ret != 0) {fprintf(stderr, "accel: could not set the sampling interval (%d)\n", ret);return ret;}/\* Up to BATCH samples per report, so the sensor can sleep between them. \*/batch = PBL\_MIN(BATCH, pbl\_accel\_get\_max\_num\_samples(ACCEL));ret = pbl\_accel\_set\_num\_samples(ACCEL, batch);if (ret != 0) {fprintf(stderr, "accel: could not start sampling (%d)\n", ret);return ret;}printf("accel: sampling every %d us, batches of up to %d\n", (int)interval\_us, (int)batch);/\* Not every sensor detects these: -ENOTSUP is not an error. \*/ret = pbl\_accel\_set\_shake\_detection(ACCEL, true);if (ret != 0 && ret != -ENOTSUP) {fprintf(stderr, "accel: could not enable shake detection (%d)\n", ret);return ret;}ret = pbl\_accel\_set\_double\_tap\_detection(ACCEL, true);if (ret != 0 && ret != -ENOTSUP) {fprintf(stderr, "accel: could not enable double tap detection (%d)\n", ret);return ret;}for (int i = 0; i \< LISTEN\_S; i++) {pbl\_sleep\_ms(1000);/\* The lock keeps the listener out while reading what it wrote. \*/pbl\_accel\_lock(ACCEL);printf("accel: x=%d y=%d z=%d mg, %d samples so far\n", s\_last.x, s\_last.y, s\_last.z,(int)s\_samples);pbl\_accel\_unlock(ACCEL);}(void)pbl\_accel\_set\_shake\_detection(ACCEL, false);(void)pbl\_accel\_set\_double\_tap\_detection(ACCEL, false);(void)pbl\_accel\_set\_num\_samples(ACCEL, 0U);pbl\_accel\_set\_listener(ACCEL, nullptr);printf("accel: %d samples, %d shakes, %d double taps\n", (int)s\_samples, (int)s\_shakes,(int)s\_taps);printf("Sample done\n");return 0;}
```

## Output

```
accel: now x=-?\d+ y=-?\d+ z=-?\d+ mg
accel: sampling every \d+ us, batches of up to \d+
accel: x=-?\d+ y=-?\d+ z=-?\d+ mg, \d+ samples so far
accel: \d+ samples, \d+ shakes, \d+ double taps
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/drivers/accel.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/drivers/accel.md).


---


---

# Bluetooth: iOS clients

Source: https://developer.repebble.com/pebbleos/docs/samples/subsys/bluetooth/ios_clients/

This sample is a peripheral that shows the notifications of an iOS device with the ANCS client (`pbl/bluetooth/clients/ancs.h`) and what it plays with the AMS client (`pbl/bluetooth/clients/ams.h`), on NimBLE alone.

It advertises a solicitation for the Apple Notification Center Service, so that iOS lists it among the accessories to pair with. Once a device connects, the sample asks it to secure the link, since the services are only there for a paired accessory, and then starts the clients: each looks for its service and subscribes to it when the device has it.

Each client is in a file of its own, and the sample has an option for each: `CONFIG_SAMPLE_ANCS` and `CONFIG_SAMPLE_AMS`, both on by default. With only the second, the sample solicits the Apple Media Service instead.

## Notifications

The ANCS client subscribes to the Data Source and the Notification Source, in that order so that no response is missed. Each notification the device adds, modifies or removes is printed as the client reports it. For the first two the sample then asks the client for the title and the message, and prints them once the client has the whole response. The client runs one request at a time, so the attributes of a notification that comes while another is being asked about are not got.

## Media

The AMS client subscribes to the Remote Command, which tells the commands the media player takes, and to the Entity Update, with which it then registers for the playback info and the volume of the player, and for the artist, the album, the title and the duration of the track. Their values are printed as the device tells them: once registered, and whenever they change. A value that did not fit comes cut, and the sample then reads the whole of it.

## Bluetooth

The clients call back on the NimBLE host thread.

The bond is kept by NimBLE’s config store in RAM, its default without settings: it is lost when the watch resets, and the iOS device, which keeps its own, then has to forget the watch and pair again.

Run:

`pbl samples samples/subsys/bluetooth/ios_clients`

Boards:

every board

### Sources

src/main.c

```
#include "sample.h"#include \<stdint.h\>#include \<stdio.h\>#include \<string.h\>#include \<pbl/bluetooth/ams.h\>#include \<pbl/bluetooth/ancs.h\>#include \<pbl/kernel/sem.h\>#include \<pbl/kernel/types.h\>#include \<pbl/util/size.h\>#include \<host/ble\_hs.h\>#include \<host/util/util.h\>#include \<nimble/nimble\_port.h\>#include \<nimble/nimble\_port\_pebble.h\>#include \<services/gap/ble\_svc\_gap.h\>#include \<services/gatt/ble\_svc\_gatt.h\>#define NAME "PebbleOS"static PBL\_SEM\_DEFINE(s\_synced, 0, 1);static uint8\_t s\_own\_addr\_type;/\* iOS lists the accessories that ask for ANCS; the payload has room for one service. \*/#if defined(CONFIG\_SAMPLE\_ANCS)#define SOLICITED\_UUID PBL\_BT\_ANCS\_UUID\_SERVICE#else#define SOLICITED\_UUID PBL\_BT\_AMS\_UUID\_SERVICE#endifstatic int prv\_gap\_event(struct ble\_gap\_event \*event, void \*arg);static void prv\_advertise(void) {/\* \* Flags, and a solicitation for a service of the device. The payload is built by hand, as \* NimBLE's advertising fields have no solicitation: each field is its length (type and \* data), its type and its data. \*/static const uint8\_t data[] = {1 + 1,BLE\_HS\_ADV\_TYPE\_FLAGS,BLE\_HS\_ADV\_F\_DISC\_GEN | BLE\_HS\_ADV\_F\_BREDR\_UNSUP,1 + 16, BLE\_HS\_ADV\_TYPE\_SOL\_UUIDS128, SOLICITED\_UUID,};const struct ble\_hs\_adv\_fields rsp\_fields = {.name = (const uint8\_t \*)NAME,.name\_len = strlen(NAME),.name\_is\_complete = 1,};const struct ble\_gap\_adv\_params params = {.conn\_mode = BLE\_GAP\_CONN\_MODE\_UND,.disc\_mode = BLE\_GAP\_DISC\_MODE\_GEN,};int rc;rc = ble\_gap\_adv\_set\_data(data, sizeof(data));if (rc == 0) {rc = ble\_gap\_adv\_rsp\_set\_fields(&rsp\_fields);}if (rc == 0) {rc = ble\_gap\_adv\_start(s\_own\_addr\_type, nullptr, BLE\_HS\_FOREVER, &params, prv\_gap\_event,nullptr);}if (rc != 0) {printf("ios\_clients: advertising failed (%d)\n", rc);return;}printf("ios\_clients: advertising as %s\n", NAME);}/\* Runs on the host thread. \*/static int prv\_gap\_event(struct ble\_gap\_event \*event, void \*arg) {struct ble\_gap\_conn\_desc desc;switch (event-\>type) {case BLE\_GAP\_EVENT\_CONNECT:if (event-\>connect.status != 0) {prv\_advertise();break;}printf("ios\_clients: connected\n");/\* The services are only there for a paired accessory, over an encrypted link. \*/(void)ble\_gap\_security\_initiate(event-\>connect.conn\_handle);break;case BLE\_GAP\_EVENT\_DISCONNECT:printf("ios\_clients: disconnected, reason 0x%03x\n", event-\>disconnect.reason);#if defined(CONFIG\_SAMPLE\_ANCS)sample\_ancs\_stop();#endif#if defined(CONFIG\_SAMPLE\_AMS)sample\_ams\_stop();#endifprv\_advertise();break;case BLE\_GAP\_EVENT\_ENC\_CHANGE:if (event-\>enc\_change.status != 0) {printf("ios\_clients: encryption failed (%d)\n", event-\>enc\_change.status);break;}#if defined(CONFIG\_SAMPLE\_ANCS)sample\_ancs\_start(event-\>enc\_change.conn\_handle);#endif#if defined(CONFIG\_SAMPLE\_AMS)sample\_ams\_start(event-\>enc\_change.conn\_handle);#endifbreak;case BLE\_GAP\_EVENT\_REPEAT\_PAIRING:/\* A bonded peer that lost its keys: forget ours, and pair again. \*/if (ble\_gap\_conn\_find(event-\>repeat\_pairing.conn\_handle, &desc) == 0) {(void)ble\_store\_util\_delete\_peer(&desc.peer\_id\_addr);}return BLE\_GAP\_REPEAT\_PAIRING\_RETRY;default:break;}return 0;}static void prv\_on\_sync(void) {pbl\_sem\_give(&s\_synced);}int main(void) {int rc;nimble\_port\_init();ble\_hs\_cfg.sync\_cb = prv\_on\_sync;ble\_hs\_cfg.store\_status\_cb = ble\_store\_util\_status\_rr;ble\_store\_config\_init();ble\_svc\_gap\_init();ble\_svc\_gatt\_init();rc = ble\_svc\_gap\_device\_name\_set(NAME);if (rc != 0) {printf("ios\_clients: setting the name failed (%d)\n", rc);return rc;}nimble\_port\_pebble\_init();pbl\_sem\_take(&s\_synced, PBL\_FOREVER);rc = ble\_hs\_util\_ensure\_addr(0);if (rc == 0) {rc = ble\_hs\_id\_infer\_auto(0, &s\_own\_addr\_type);}if (rc != 0) {printf("ios\_clients: no address (%d)\n", rc);return rc;}prv\_advertise();return 0;}
```

src/ancs.c

```
#include "sample.h"#include \<stdint.h\>#include \<stdio.h\>#include \<pbl/bluetooth/clients/ancs.h\>#include \<pbl/util/size.h\>#define TITLE\_MAX 32#define MESSAGE\_MAX 96static const struct pbl\_bt\_ancs\_attr\_req s\_attrs[] = {{.id = PBL\_BT\_ANCS\_NOTIF\_ATTR\_TITLE, .max\_len = TITLE\_MAX},{.id = PBL\_BT\_ANCS\_NOTIF\_ATTR\_MESSAGE, .max\_len = MESSAGE\_MAX},};/\* Room for the response: its header, and each attribute with its own. \*/PBL\_BT\_ANCS\_CLIENT\_DEFINE(s\_client,5 + 2 \* sizeof(struct pbl\_bt\_ancs\_attr) + TITLE\_MAX + MESSAGE\_MAX);static void prv\_discovered(struct pbl\_bt\_ancs\_client \*client, int status) {if (status != 0) {printf("ancs: not on the peer (%d)\n", status);return;}printf("ancs: found\n");/\* The Data Source first, so that no response is missed. \*/(void)pbl\_bt\_ancs\_client\_subscribe(client, PBL\_BT\_ANCS\_SOURCE\_DATA, true);(void)pbl\_bt\_ancs\_client\_subscribe(client, PBL\_BT\_ANCS\_SOURCE\_NOTIFICATION, true);}static void prv\_subscribed(struct pbl\_bt\_ancs\_client \*client, enum pbl\_bt\_ancs\_source source,bool enable, int status) {if (status != 0) {printf("ancs: subscribing failed (%d)\n", status);} else if (source == PBL\_BT\_ANCS\_SOURCE\_NOTIFICATION) {printf("ancs: subscribed\n");}}static void prv\_notification(struct pbl\_bt\_ancs\_client \*client,const struct pbl\_bt\_ancs\_notif \*notif) {static const char \*const events[] = {"added", "modified", "removed"};if (notif-\>event \>= PBL\_ARRAY\_SIZE(events)) {return;}printf("ancs: notification %u %s, category %u%s\n", (unsigned int)notif-\>uid,events[notif-\>event], notif-\>category,(notif-\>flags & PBL\_BT\_ANCS\_FLAG\_PRE\_EXISTING) ? ", from before" : "");/\* One request at a time: the attributes of a notification that comes meanwhile are not got. \*/if (notif-\>event != PBL\_BT\_ANCS\_EVENT\_REMOVED) {(void)pbl\_bt\_ancs\_client\_get\_notif\_attrs(client, notif-\>uid, s\_attrs, PBL\_ARRAY\_SIZE(s\_attrs));}}static void prv\_notif\_attrs(struct pbl\_bt\_ancs\_client \*client, int status, uint32\_t uid,const struct pbl\_bt\_ancs\_attr \*const \*attrs, uint8\_t num\_attrs) {static const char \*const names[] = {"title", "message"};if (status != 0) {/\* E.g. the notification is gone since. \*/printf("ancs: request refused (%d)\n", status);return;}for (uint8\_t i = 0; i \< num\_attrs; i++) {printf("ancs: %s: %.\*s\n", names[i], (int)attrs[i]-\>len, (const char \*)attrs[i]-\>value);}}static const struct pbl\_bt\_ancs\_client\_cb s\_cb = {.discovered = prv\_discovered,.subscribed = prv\_subscribed,.notification = prv\_notification,.notif\_attrs = prv\_notif\_attrs,};void sample\_ancs\_start(uint16\_t conn\_handle) {const int rc = pbl\_bt\_ancs\_client\_start(&s\_client, conn\_handle, &s\_cb);if (rc != 0) {printf("ancs: starting the client failed (%d)\n", rc);}}void sample\_ancs\_stop(void) {pbl\_bt\_ancs\_client\_stop(&s\_client);}
```

src/ams.c

```
#include "sample.h"#include \<stdint.h\>#include \<stdio.h\>#include \<pbl/bluetooth/clients/ams.h\>#include \<pbl/util/size.h\>PBL\_BT\_AMS\_CLIENT\_DEFINE(s\_client);static const uint8\_t s\_player\_attrs[] = {PBL\_BT\_AMS\_PLAYER\_ATTR\_PLAYBACK\_INFO,PBL\_BT\_AMS\_PLAYER\_ATTR\_VOLUME,};static const uint8\_t s\_track\_attrs[] = {PBL\_BT\_AMS\_TRACK\_ATTR\_ARTIST,PBL\_BT\_AMS\_TRACK\_ATTR\_ALBUM,PBL\_BT\_AMS\_TRACK\_ATTR\_TITLE,PBL\_BT\_AMS\_TRACK\_ATTR\_DURATION,};static const char \*prv\_attr\_name(uint8\_t entity, uint8\_t attr) {static const char \*const player[] = {"player", "playback", "volume"};static const char \*const track[] = {"artist", "album", "title", "duration"};if (entity == PBL\_BT\_AMS\_ENTITY\_PLAYER && attr \< PBL\_ARRAY\_SIZE(player)) {return player[attr];} else if (entity == PBL\_BT\_AMS\_ENTITY\_TRACK && attr \< PBL\_ARRAY\_SIZE(track)) {return track[attr];}return "?";}static void prv\_discovered(struct pbl\_bt\_ams\_client \*client, int status) {if (status != 0) {printf("ams: not on the peer (%d)\n", status);return;}printf("ams: found\n");(void)pbl\_bt\_ams\_client\_subscribe(client, PBL\_BT\_AMS\_SOURCE\_REMOTE\_COMMAND, true);(void)pbl\_bt\_ams\_client\_subscribe(client, PBL\_BT\_AMS\_SOURCE\_ENTITY\_UPDATE, true);}static void prv\_subscribed(struct pbl\_bt\_ams\_client \*client, enum pbl\_bt\_ams\_source source,bool enable, int status) {if (status != 0) {printf("ams: subscribing failed (%d)\n", status);return;}/\* The Entity Update only takes registrations once subscribed to. \*/if (source == PBL\_BT\_AMS\_SOURCE\_ENTITY\_UPDATE) {printf("ams: subscribed\n");(void)pbl\_bt\_ams\_client\_register(client, PBL\_BT\_AMS\_ENTITY\_PLAYER, s\_player\_attrs,PBL\_ARRAY\_SIZE(s\_player\_attrs));(void)pbl\_bt\_ams\_client\_register(client, PBL\_BT\_AMS\_ENTITY\_TRACK, s\_track\_attrs,PBL\_ARRAY\_SIZE(s\_track\_attrs));}}static void prv\_commands(struct pbl\_bt\_ams\_client \*client, const uint8\_t \*commands,uint8\_t num\_commands) {printf("ams: the player takes commands");for (uint8\_t i = 0; i \< num\_commands; i++) {printf(" %u", commands[i]);}printf("\n");}static void prv\_update(struct pbl\_bt\_ams\_client \*client, const struct pbl\_bt\_ams\_update \*update) {/\* One read at a time: a value cut while another is being read stays cut. \*/if ((update-\>flags & PBL\_BT\_AMS\_FLAG\_TRUNCATED) &&pbl\_bt\_ams\_client\_read\_attr(client, update-\>entity, update-\>attr) == 0) {return;}printf("ams: %s: %.\*s\n", prv\_attr\_name(update-\>entity, update-\>attr), (int)update-\>len,(const char \*)update-\>value);}static void prv\_registered(struct pbl\_bt\_ams\_client \*client, int status) {if (status != 0) {printf("ams: registering failed (%d)\n", status);}}static void prv\_attr\_read(struct pbl\_bt\_ams\_client \*client, int status,enum pbl\_bt\_ams\_entity entity, uint8\_t attr, const uint8\_t \*value,uint16\_t len) {if (status != 0) {printf("ams: reading failed (%d)\n", status);return;}printf("ams: %s: %.\*s\n", prv\_attr\_name(entity, attr), (int)len, (const char \*)value);}static const struct pbl\_bt\_ams\_client\_cb s\_cb = {.discovered = prv\_discovered,.subscribed = prv\_subscribed,.commands = prv\_commands,.update = prv\_update,.registered = prv\_registered,.attr\_read = prv\_attr\_read,};void sample\_ams\_start(uint16\_t conn\_handle) {const int rc = pbl\_bt\_ams\_client\_start(&s\_client, conn\_handle, &s\_cb);if (rc != 0) {printf("ams: starting the client failed (%d)\n", rc);}}void sample\_ams\_stop(void) {pbl\_bt\_ams\_client\_stop(&s\_client);}
```

Kconfig

```
mainmenu "iOS clients sample"

source "Kconfig.pebbleos"

config SAMPLE_ANCS
    bool "Notifications, with the ANCS client"
    default y
    select BT_ANCS_CLIENT

config SAMPLE_AMS
    bool "Media, with the AMS client"
    default y
    select BT_AMS_CLIENT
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
```

### Output

```
ios_clients: advertising as PebbleOS
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/subsys/bluetooth/ios\_clients.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/subsys/bluetooth/ios_clients.md).


---


---

# Charger: Battery state

Source: https://developer.repebble.com/pebbleos/docs/samples/drivers/charger/

This sample reads the charger three times, a second apart: the battery voltage, current and temperature, whether external power is present and the charge status. It sets a listener too, which prints external power coming or going while it runs.

Plug or unplug the charging cable while it runs to see the listener and the charge status change.

Run:

`pbl samples samples/drivers/charger`

Boards:

every board

## Sources

src/main.c

```
#include \<stdatomic.h\>#include \<stdint.h\>#include \<stdio.h\>#include \<pbl/drivers/charger.h\>#include \<pbl/input/input.h\>#include \<pbl/kernel/delay.h\>#define READS 30#define READ\_MS 1000#define POLL\_MS 100static const char \*const s\_status[] = {[PBL\_CHARGER\_STATUS\_UNKNOWN] = "unknown",[PBL\_CHARGER\_STATUS\_FULL] = "full",[PBL\_CHARGER\_STATUS\_TRICKLE] = "trickle",[PBL\_CHARGER\_STATUS\_CONSTANT\_CURRENT] = "constant current",[PBL\_CHARGER\_STATUS\_CONSTANT\_VOLTAGE] = "constant voltage",};static atomic\_bool s\_toggle;static void prv\_online\_changed(const struct pbl\_charger \*charger,struct pbl\_charger\_listener \*listener) {bool online = false;(void)pbl\_charger\_is\_online(charger, &online);printf("charger: external power %s\n", online ? "connected" : "removed");}static struct pbl\_charger\_listener s\_listener = {.online\_changed = prv\_online\_changed,};/\* Input callbacks may run in an interrupt: the main thread does the I2C work. \*/static void prv\_input\_cb(const struct pbl\_input\_event \*evt, void \*user\_data) {if (evt-\>type == PBL\_INPUT\_EV\_KEY && evt-\>code == PBL\_INPUT\_KEY\_SELECT && evt-\>value != 0) {atomic\_store(&s\_toggle, true);}}PBL\_INPUT\_CALLBACK\_DEFINE(prv\_input\_cb, nullptr);static int prv\_set\_charging(bool enable) {int ret = pbl\_charger\_enable(CHARGER, enable);if (ret != 0) {fprintf(stderr, "charger: could not %s charging (%d)\n", enable ? "enable" : "disable", ret);return ret;}printf("charger: charging %s\n", enable ? "enabled" : "disabled");return 0;}static int prv\_read(void) {struct pbl\_charger\_measurements meas;enum pbl\_charger\_status status;bool online;int ret;ret = pbl\_charger\_get\_measurements(CHARGER, &meas);if (ret != 0) {fprintf(stderr, "charger: measurement failed (%d)\n", ret);return ret;}ret = pbl\_charger\_is\_online(CHARGER, &online);if (ret != 0) {fprintf(stderr, "charger: external power read failed (%d)\n", ret);return ret;}ret = pbl\_charger\_get\_status(CHARGER, &status);if (ret != 0) {fprintf(stderr, "charger: charge status failed (%d)\n", ret);return ret;}printf("charger: %d mV, %d uA, %d mC\n", (int)meas.voltage\_mv, (int)meas.current\_ua,(int)meas.temp\_mc);printf("charger: external power %s, charge %s\n", online ? "present" : "absent",s\_status[status]);return 0;}int main(void) {bool charging = true;int ret = 0;/\* Called from a work queue whenever external power comes or goes. \*/pbl\_charger\_add\_listener(CHARGER, &s\_listener);(void)prv\_set\_charging(charging);printf("charger: press Select to toggle charging\n");for (int i = 0; i \< READS; i++) {ret = prv\_read();if (ret != 0) {break;}for (int t = 0; t \< READ\_MS / POLL\_MS; t++) {if (atomic\_exchange(&s\_toggle, false) && prv\_set\_charging(!charging) == 0) {charging = !charging;}pbl\_sleep\_ms(POLL\_MS);}}(void)prv\_set\_charging(false);pbl\_charger\_remove\_listener(CHARGER, &s\_listener);if (ret != 0) {return ret;}printf("Sample done\n");return 0;}
```

## Output

```
charger: charging enabled
charger: -?\d+ mV, -?\d+ uA, -?\d+ mC
charger: external power (present|absent), charge [a-z]+
charger: -?\d+ mV, -?\d+ uA, -?\d+ mC
charger: external power (present|absent), charge [a-z]+
charger: charging disabled
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/drivers/charger.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/drivers/charger.md).


---


---

# Microphone: Audio levels

Source: https://developer.repebble.com/pebbleos/docs/samples/drivers/mic/

This sample captures two seconds from the board’s microphone, the `MIC` audio device, and prints the peak and RMS level of every 200 ms. The class calls the sample back each time the hardware has filled a period of the ring; the callback, which runs in an interrupt, measures it, gives it back with `pbl_audio_period_ready()` and queues the level of each 200 ms for the main thread to print.

On a watch, speak or tap near the microphone while it listens: the levels rise. The emulator’s microphone is silent unless the host feeds it audio, so it reports 0.

Run:

`pbl samples samples/drivers/mic`

Boards:

every board

## Sources

src/main.c

```
#include \<errno.h\>#include \<stdint.h\>#include \<stdio.h\>#include \<pbl/drivers/audio.h\>#include \<pbl/kernel/msgq.h\>#include \<pbl/util/math.h\>#define RATE 16000U#define PERIOD\_MS 20U#define PERIODS 2U#define WINDOW\_MS 200U#define WINDOWS 10U#define PERIOD\_FRAMES (RATE \* PERIOD\_MS / 1000U)#define WINDOW\_PERIODS (WINDOW\_MS / PERIOD\_MS)struct level {int32\_t peak;int32\_t rms;bool xrun;};/\* The callback runs in an interrupt: it measures and queues, the main thread prints. \*/static PBL\_MSGQ\_DEFINE(s\_levels, sizeof(struct level), WINDOWS);static struct {uint32\_t periods;int32\_t peak;uint64\_t sum\_sq;bool xrun;} s\_win;static void prv\_period\_done(const struct pbl\_audio \*audio, enum pbl\_audio\_dir dir, void \*period,const struct pbl\_audio\_pos \*pos, void \*arg) {const int16\_t \*samples = period;for (size\_t i = 0U; i \< PERIOD\_FRAMES; i++) {int32\_t v = samples[i];s\_win.peak = PBL\_MAX(s\_win.peak, PBL\_ABS(v));s\_win.sum\_sq += (uint64\_t)(v \* v);}s\_win.xrun |= pos-\>xrun;/\* Done with the period: the hardware may fill it again. \*/(void)pbl\_audio\_period\_ready(audio, dir, period);if (++s\_win.periods == WINDOW\_PERIODS) {struct level level = {.peak = s\_win.peak,.rms = integer\_sqrt((int64\_t)(s\_win.sum\_sq / (WINDOW\_PERIODS \* PERIOD\_FRAMES))),.xrun = s\_win.xrun,};(void)pbl\_msgq\_put(&s\_levels, &level, PBL\_NO\_WAIT);s\_win.periods = 0U;s\_win.peak = 0;s\_win.sum\_sq = 0U;s\_win.xrun = false;}}int main(void) {struct pbl\_audio\_stream stream = {.rate = RATE,.channels = 1U,.period\_frames = PERIOD\_FRAMES,.periods = PERIODS,.period\_done = prv\_period\_done,};struct pbl\_audio\_caps caps;int ret;ret = pbl\_audio\_get\_caps(MIC, PBL\_AUDIO\_CAPTURE, &caps);if (ret != 0) {fprintf(stderr, "mic: not ready (%d)\n", ret);return ret;}if ((caps.rates & pbl\_audio\_rate\_bit(RATE)) == 0U || caps.min\_channels \> 1U) {fprintf(stderr, "mic: cannot capture mono at %d Hz\n", (int)RATE);return -ENOTSUP;}/\* The ring must be reachable by DMA: allocate it with the class. \*/stream.buf = pbl\_audio\_buf\_alloc(pbl\_audio\_ring\_bytes(&stream));if (stream.buf == nullptr) {fprintf(stderr, "mic: out of memory\n");return -ENOMEM;}printf("mic: capturing %d ms at %d Hz\n", (int)(WINDOWS \* WINDOW\_MS), (int)RATE);ret = pbl\_audio\_start(MIC, PBL\_AUDIO\_CAPTURE, &stream);for (unsigned int i = 0U; ret == 0 && i \< WINDOWS; i++) {struct level level;ret = pbl\_msgq\_get(&s\_levels, &level, PBL\_MSEC(WINDOW\_MS \* 4U));if (ret == 0) {printf("mic: peak %d, rms %d%s\n", (int)level.peak, (int)level.rms,level.xrun ? ", overrun" : "");}}(void)pbl\_audio\_stop(MIC, PBL\_AUDIO\_CAPTURE);pbl\_audio\_buf\_free(stream.buf);if (ret != 0) {fprintf(stderr, "mic: capture failed (%d)\n", ret);return ret;}printf("Sample done\n");return 0;}
```

## Output

```
mic: capturing 2000 ms at 16000 Hz
mic: peak \d+, rms \d+
mic: peak \d+, rms \d+
mic: peak \d+, rms \d+
mic: peak \d+, rms \d+
mic: peak \d+, rms \d+
mic: peak \d+, rms \d+
mic: peak \d+, rms \d+
mic: peak \d+, rms \d+
mic: peak \d+, rms \d+
mic: peak \d+, rms \d+
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/drivers/mic.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/drivers/mic.md).


---


---

# NimBLE: Heart rate central

Source: https://developer.repebble.com/pebbleos/docs/samples/third_party/nimble/central_hr/

This sample is the client of the [heart rate peripheral](https://developer.repebble.com/pebbleos/docs/samples/third_party/nimble/peripheral_hr.md) sample, or of any heart rate sensor. It scans for a device listing the Heart Rate service in its advertisement, connects to it, finds the measurement characteristic and its CCCD, and subscribes. It prints ten measurements, reading the rate as 8 or 16 bits as the flags of each say, then disconnects.

Run:

`pbl samples samples/third_party/nimble/central_hr`

Boards:

every board

## Sources

src/main.c

```
#include \<stdint.h\>#include \<stdio.h\>#include \<pbl/kernel/sem.h\>#include \<pbl/kernel/types.h\>#include \<host/ble\_hs.h\>#include \<host/util/util.h\>#include \<nimble/nimble\_port.h\>#include \<nimble/nimble\_port\_pebble.h\>#define HRS\_UUID 0x180DU#define HRS\_MEASUREMENT\_UUID 0x2A37U#define CCCD\_UUID 0x2902U#define MEASUREMENTS 10static PBL\_SEM\_DEFINE(s\_synced, 0, 1);static PBL\_SEM\_DEFINE(s\_done, 0, 1);static uint8\_t s\_own\_addr\_type;/\* Only the host thread touches these. \*/static uint16\_t s\_svc\_end\_handle;static uint16\_t s\_measurement\_handle;static uint16\_t s\_cccd\_handle;static int s\_measurements;static int prv\_gap\_event(struct ble\_gap\_event \*event, void \*arg);static void prv\_scan(void) {/\* Active: some sensors only list their services in the scan response. \*/const struct ble\_gap\_disc\_params params = {.filter\_duplicates = 1,};int rc;rc = ble\_gap\_disc(s\_own\_addr\_type, BLE\_HS\_FOREVER, &params, prv\_gap\_event, nullptr);if (rc != 0) {printf("central\_hr: scanning failed (%d)\n", rc);return;}printf("central\_hr: scanning for a heart rate sensor\n");}static bool prv\_has\_hrs(const struct ble\_gap\_disc\_desc \*desc) {struct ble\_hs\_adv\_fields fields;if (ble\_hs\_adv\_parse\_fields(&fields, desc-\>data, desc-\>length\_data) != 0) {return false;}for (uint8\_t i = 0U; i \< fields.num\_uuids16; i++) {if (ble\_uuid\_u16(&fields.uuids16[i].u) == HRS\_UUID) {return true;}}return false;}static void prv\_fail(uint16\_t conn\_handle, const char \*what, int rc) {printf("central\_hr: %s failed (%d)\n", what, rc);(void)ble\_gap\_terminate(conn\_handle, BLE\_ERR\_REM\_USER\_CONN\_TERM);}static int prv\_on\_subscribed(uint16\_t conn\_handle, const struct ble\_gatt\_error \*error,struct ble\_gatt\_attr \*attr, void \*arg) {if (error-\>status != 0) {prv\_fail(conn\_handle, "subscribing", error-\>status);return 0;}printf("central\_hr: subscribed to the measurements\n");return 0;}/\* The CCCD is the descriptor after the value with the 0x2902 UUID. \*/static int prv\_on\_dsc(uint16\_t conn\_handle, const struct ble\_gatt\_error \*error,uint16\_t chr\_val\_handle, const struct ble\_gatt\_dsc \*dsc, void \*arg) {static const uint8\_t notify[] = {0x01U, 0x00U};int rc;if (error-\>status == 0) {if (ble\_uuid\_u16(&dsc-\>uuid.u) == CCCD\_UUID) {s\_cccd\_handle = dsc-\>handle;}return 0;}if (error-\>status != BLE\_HS\_EDONE || s\_cccd\_handle == 0U) {prv\_fail(conn\_handle, "finding the CCCD", error-\>status);return 0;}rc = ble\_gattc\_write\_flat(conn\_handle, s\_cccd\_handle, notify, sizeof(notify), prv\_on\_subscribed,nullptr);if (rc != 0) {prv\_fail(conn\_handle, "subscribing", rc);}return 0;}static int prv\_on\_chr(uint16\_t conn\_handle, const struct ble\_gatt\_error \*error,const struct ble\_gatt\_chr \*chr, void \*arg) {int rc;if (error-\>status == 0) {s\_measurement\_handle = chr-\>val\_handle;return 0;}if (error-\>status != BLE\_HS\_EDONE || s\_measurement\_handle == 0U) {prv\_fail(conn\_handle, "finding the measurement", error-\>status);return 0;}rc = ble\_gattc\_disc\_all\_dscs(conn\_handle, s\_measurement\_handle, s\_svc\_end\_handle, prv\_on\_dsc,nullptr);if (rc != 0) {prv\_fail(conn\_handle, "finding the CCCD", rc);}return 0;}static int prv\_on\_svc(uint16\_t conn\_handle, const struct ble\_gatt\_error \*error,const struct ble\_gatt\_svc \*service, void \*arg) {int rc;if (error-\>status == 0) {s\_svc\_end\_handle = service-\>end\_handle;rc = ble\_gattc\_disc\_chrs\_by\_uuid(conn\_handle, service-\>start\_handle, service-\>end\_handle,BLE\_UUID16\_DECLARE(HRS\_MEASUREMENT\_UUID), prv\_on\_chr, nullptr);if (rc != 0) {prv\_fail(conn\_handle, "finding the measurement", rc);}return 0;}if (error-\>status != BLE\_HS\_EDONE || s\_svc\_end\_handle == 0U) {prv\_fail(conn\_handle, "finding the service", error-\>status);}return 0;}static void prv\_on\_measurement(uint16\_t conn\_handle, struct os\_mbuf \*om) {uint8\_t value[3];uint16\_t len = 0U;unsigned int bpm;/\* Only the flags and the rate: what may follow is cut off. \*/(void)ble\_hs\_mbuf\_to\_flat(om, value, sizeof(value), &len);if (len \< 2U) {return;}/\* Bit 0 of the flags: the rate is 16-bit. \*/bpm = (value[0] & 0x01U) != 0U && len \>= 3U ? get\_le16(&value[1]) : value[1];printf("central\_hr: %u bpm\n", bpm);if (++s\_measurements == MEASUREMENTS) {(void)ble\_gap\_terminate(conn\_handle, BLE\_ERR\_REM\_USER\_CONN\_TERM);}}/\* Runs on the host thread. \*/static int prv\_gap\_event(struct ble\_gap\_event \*event, void \*arg) {int rc;switch (event-\>type) {case BLE\_GAP\_EVENT\_DISC:if (!prv\_has\_hrs(&event-\>disc)) {break;}(void)ble\_gap\_disc\_cancel();rc = ble\_gap\_connect(s\_own\_addr\_type, &event-\>disc.addr, 30000, nullptr, prv\_gap\_event,nullptr);if (rc != 0) {printf("central\_hr: connecting failed (%d)\n", rc);prv\_scan();}break;case BLE\_GAP\_EVENT\_CONNECT:if (event-\>connect.status != 0) {printf("central\_hr: connection failed (%d)\n", event-\>connect.status);prv\_scan();break;}printf("central\_hr: connected\n");s\_svc\_end\_handle = 0U;s\_measurement\_handle = 0U;s\_cccd\_handle = 0U;rc = ble\_gattc\_disc\_svc\_by\_uuid(event-\>connect.conn\_handle, BLE\_UUID16\_DECLARE(HRS\_UUID),prv\_on\_svc, nullptr);if (rc != 0) {prv\_fail(event-\>connect.conn\_handle, "finding the service", rc);}break;case BLE\_GAP\_EVENT\_NOTIFY\_RX:if (event-\>notify\_rx.attr\_handle == s\_measurement\_handle) {prv\_on\_measurement(event-\>notify\_rx.conn\_handle, event-\>notify\_rx.om);}break;case BLE\_GAP\_EVENT\_DISCONNECT:printf("central\_hr: disconnected, reason 0x%03x\n", event-\>disconnect.reason);if (s\_measurements \>= MEASUREMENTS) {pbl\_sem\_give(&s\_done);} else {prv\_scan();}break;default:break;}return 0;}static void prv\_on\_sync(void) {pbl\_sem\_give(&s\_synced);}static void prv\_on\_reset(int reason) {printf("central\_hr: host reset, reason %d\n", reason);}int main(void) {int rc;nimble\_port\_init();ble\_hs\_cfg.sync\_cb = prv\_on\_sync;ble\_hs\_cfg.reset\_cb = prv\_on\_reset;nimble\_port\_pebble\_init();pbl\_sem\_take(&s\_synced, PBL\_FOREVER);rc = ble\_hs\_util\_ensure\_addr(0);if (rc == 0) {rc = ble\_hs\_id\_infer\_auto(0, &s\_own\_addr\_type);}if (rc != 0) {printf("central\_hr: no address (%d)\n", rc);return rc;}prv\_scan();pbl\_sem\_take(&s\_done, PBL\_FOREVER);printf("Sample done\n");return 0;}
```

## Output

```
central_hr: scanning for a heart rate sensor
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/third\_party/nimble/central\_hr.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/third_party/nimble/central_hr.md).


---


---

# NimBLE: Heart rate peripheral

Source: https://developer.repebble.com/pebbleos/docs/samples/third_party/nimble/peripheral_hr/

This sample is a heart rate sensor, as phones and fitness apps expect one: it has the standard Heart Rate service of its own, and NimBLE’s Battery and Device Information services, enabled in its `prj.conf`. It advertises the three services, its name and the heart rate sensor appearance.

Once a peer subscribes to the heart rate measurement, the sample notifies it of a simulated rate every second, building the notification itself with `ble_gatts_notify_custom()`. Every ten seconds the battery level drops by one: NimBLE’s Battery service notifies subscribed peers of it.

Run:

`pbl samples samples/third_party/nimble/peripheral_hr`

Boards:

every board

## Sources

src/main.c

```
#include \<stdatomic.h\>#include \<stdint.h\>#include \<stdio.h\>#include \<string.h\>#include \<pbl/kernel/sem.h\>#include \<pbl/kernel/thread.h\>#include \<pbl/kernel/types.h\>#include \<host/ble\_hs.h\>#include \<host/util/util.h\>#include \<nimble/nimble\_port.h\>#include \<nimble/nimble\_port\_pebble.h\>#include \<services/bas/ble\_svc\_bas.h\>#include \<services/dis/ble\_svc\_dis.h\>#include \<services/gap/ble\_svc\_gap.h\>#include \<services/gatt/ble\_svc\_gatt.h\>#define NAME "PebbleOS HR"#define HRS\_UUID 0x180DU#define HRS\_MEASUREMENT\_UUID 0x2A37U#define HRS\_BODY\_SENSOR\_LOC\_UUID 0x2A38U#define HRS\_BODY\_SENSOR\_LOC\_WRIST 0x02U#define BAS\_UUID 0x180FU#define DIS\_UUID 0x180AU#define APPEARANCE\_HR\_SENSOR 0x0340Ustatic PBL\_SEM\_DEFINE(s\_synced, 0, 1);static uint8\_t s\_own\_addr\_type;static uint16\_t s\_measurement\_handle;static atomic\_uint s\_conn\_handle = BLE\_HS\_CONN\_HANDLE\_NONE;static atomic\_bool s\_subscribed;/\* Only notified: there is nothing to read. \*/static int prv\_measurement\_access(uint16\_t conn\_handle, uint16\_t attr\_handle,struct ble\_gatt\_access\_ctxt \*ctxt, void \*arg) {return BLE\_ATT\_ERR\_READ\_NOT\_PERMITTED;}static int prv\_body\_sensor\_loc\_access(uint16\_t conn\_handle, uint16\_t attr\_handle,struct ble\_gatt\_access\_ctxt \*ctxt, void \*arg) {const uint8\_t loc = HRS\_BODY\_SENSOR\_LOC\_WRIST;if (os\_mbuf\_append(ctxt-\>om, &loc, sizeof(loc)) != 0) {return BLE\_ATT\_ERR\_INSUFFICIENT\_RES;}return 0;}static const struct ble\_gatt\_svc\_def s\_services[] = {{.type = BLE\_GATT\_SVC\_TYPE\_PRIMARY,.uuid = BLE\_UUID16\_DECLARE(HRS\_UUID),.characteristics =(struct ble\_gatt\_chr\_def[]){{.uuid = BLE\_UUID16\_DECLARE(HRS\_MEASUREMENT\_UUID),.access\_cb = prv\_measurement\_access,.flags = BLE\_GATT\_CHR\_F\_NOTIFY,.val\_handle = &s\_measurement\_handle,},{.uuid = BLE\_UUID16\_DECLARE(HRS\_BODY\_SENSOR\_LOC\_UUID),.access\_cb = prv\_body\_sensor\_loc\_access,.flags = BLE\_GATT\_CHR\_F\_READ,},{},},},{},};static int prv\_gap\_event(struct ble\_gap\_event \*event, void \*arg);static void prv\_advertise(void) {static const ble\_uuid16\_t uuids[] = {BLE\_UUID16\_INIT(HRS\_UUID),BLE\_UUID16\_INIT(BAS\_UUID),BLE\_UUID16\_INIT(DIS\_UUID),};const char \*name = ble\_svc\_gap\_device\_name();struct ble\_hs\_adv\_fields fields = {.flags = BLE\_HS\_ADV\_F\_DISC\_GEN | BLE\_HS\_ADV\_F\_BREDR\_UNSUP,.name = (const uint8\_t \*)name,.name\_len = strlen(name),.name\_is\_complete = 1,.uuids16 = uuids,.num\_uuids16 = ARRAY\_SIZE(uuids),.uuids16\_is\_complete = 1,.appearance = APPEARANCE\_HR\_SENSOR,.appearance\_is\_present = 1,};const struct ble\_gap\_adv\_params params = {.conn\_mode = BLE\_GAP\_CONN\_MODE\_UND,.disc\_mode = BLE\_GAP\_DISC\_MODE\_GEN,};int rc;rc = ble\_gap\_adv\_set\_fields(&fields);if (rc != 0) {printf("peripheral\_hr: setting the data failed (%d)\n", rc);return;}rc = ble\_gap\_adv\_start(s\_own\_addr\_type, nullptr, BLE\_HS\_FOREVER, &params, prv\_gap\_event, nullptr);if (rc != 0) {printf("peripheral\_hr: advertising failed (%d)\n", rc);return;}printf("peripheral\_hr: advertising as %s\n", name);}/\* Runs on the host thread. \*/static int prv\_gap\_event(struct ble\_gap\_event \*event, void \*arg) {switch (event-\>type) {case BLE\_GAP\_EVENT\_CONNECT:if (event-\>connect.status != 0) {printf("peripheral\_hr: connection failed (%d)\n", event-\>connect.status);prv\_advertise();break;}atomic\_store(&s\_conn\_handle, event-\>connect.conn\_handle);printf("peripheral\_hr: connected\n");break;case BLE\_GAP\_EVENT\_DISCONNECT:atomic\_store(&s\_subscribed, false);atomic\_store(&s\_conn\_handle, BLE\_HS\_CONN\_HANDLE\_NONE);printf("peripheral\_hr: disconnected, reason 0x%03x\n", event-\>disconnect.reason);prv\_advertise();break;case BLE\_GAP\_EVENT\_SUBSCRIBE:if (event-\>subscribe.attr\_handle == s\_measurement\_handle) {atomic\_store(&s\_subscribed, event-\>subscribe.cur\_notify != 0U);printf("peripheral\_hr: measurements %s\n",event-\>subscribe.cur\_notify != 0U ? "on" : "off");}break;default:break;}return 0;}static void prv\_notify\_measurement(uint8\_t bpm) {/\* Flags: an 8-bit value, no sensor contact, energy or RR-interval fields. \*/const uint8\_t value[] = {0x00U, bpm};struct os\_mbuf \*om;int rc;om = ble\_hs\_mbuf\_from\_flat(value, sizeof(value));if (om == nullptr) {return;}/\* Takes the buffer, even when it fails. \*/rc = ble\_gatts\_notify\_custom(atomic\_load(&s\_conn\_handle), s\_measurement\_handle, om);if (rc != 0) {printf("peripheral\_hr: notifying failed (%d)\n", rc);}}static void prv\_on\_sync(void) {pbl\_sem\_give(&s\_synced);}static void prv\_on\_reset(int reason) {printf("peripheral\_hr: host reset, reason %d\n", reason);}int main(void) {uint8\_t addr[6];uint8\_t battery = 100U;int rc;nimble\_port\_init();ble\_hs\_cfg.sync\_cb = prv\_on\_sync;ble\_hs\_cfg.reset\_cb = prv\_on\_reset;/\* NimBLE's own services, then the one of this sample. \*/ble\_svc\_gap\_init();ble\_svc\_gatt\_init();ble\_svc\_bas\_init();ble\_svc\_dis\_init();rc = ble\_gatts\_count\_cfg(s\_services);if (rc == 0) {rc = ble\_gatts\_add\_svcs(s\_services);}if (rc == 0) {rc = ble\_svc\_gap\_device\_name\_set(NAME);}if (rc == 0) {rc = ble\_svc\_dis\_manufacturer\_name\_set("PebbleOS");}if (rc == 0) {rc = ble\_svc\_dis\_model\_number\_set("Heart rate sample");}if (rc != 0) {printf("peripheral\_hr: adding the services failed (%d)\n", rc);return rc;}nimble\_port\_pebble\_init();pbl\_sem\_take(&s\_synced, PBL\_FOREVER);rc = ble\_hs\_util\_ensure\_addr(0);if (rc == 0) {rc = ble\_hs\_id\_infer\_auto(0, &s\_own\_addr\_type);}if (rc == 0) {rc = ble\_hs\_id\_copy\_addr(s\_own\_addr\_type, addr, nullptr);}if (rc != 0) {printf("peripheral\_hr: no address (%d)\n", rc);return rc;}printf("peripheral\_hr: address %02x:%02x:%02x:%02x:%02x:%02x (%s)\n", addr[5], addr[4], addr[3],addr[2], addr[1], addr[0], s\_own\_addr\_type == BLE\_OWN\_ADDR\_PUBLIC ? "public" : "random");(void)ble\_svc\_bas\_battery\_level\_set(battery);prv\_advertise();/\* A simulated rate every second, and a battery that drains every ten. \*/for (unsigned int i = 1U;; i++) {pbl\_thread\_sleep(PBL\_SEC(1));if (atomic\_load(&s\_subscribed)) {prv\_notify\_measurement(60U + (i % 20U));}if (i % 10U == 0U && battery \> 0U) {battery--;/\* Notifies a subscribed peer itself. \*/(void)ble\_svc\_bas\_battery\_level\_set(battery);printf("peripheral\_hr: battery at %u%%\n", battery);}}return 0;}
```

prj.conf

```
CONFIG_CONSOLE=y
CONFIG_CONSOLE_STDOUT=y
CONFIG_NIMBLE=y
CONFIG_NIMBLE_BLE_SVC_BAS=y
CONFIG_NIMBLE_BLE_SVC_DIS=y
CONFIG_NIMBLE_BLE_SVC_DIS_DEFAULT_READ_PERM=0
```

## Output

```
peripheral_hr: address ([0-9a-f]{2}:){5}[0-9a-f]{2} \((public|random)\)
peripheral_hr: advertising as PebbleOS HR
peripheral_hr: battery at 99%
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/third\_party/nimble/peripheral\_hr.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/third_party/nimble/peripheral_hr.md).


---


---

# A lab: the hardware wired to this host. pbl reads it from --lab, else# $PBL\_LAB, else ~/.config/pbl/lab.yaml. Commands that reach a watch take# its ports from the watch running the build; command-line options override# it. `pbl lab` shows it.# Watches, by name. `board` may leave out the revision to match any.# `serial` is the debug serial port (console, sftool, serial debuggers),# `probe` the debug probe as the probe-rs runner names it, VID:PID[:SERIAL]# (the nrfutil runner takes its serial number), `supply` the one# wired to its battery terminals and `voltage` what that supplies, in mV,# required with a supply. `usb` is where the board's own USB device sits on# the host's bus, as \<bus\>-\<port\>[.\<port\>...] (pyusb's bus and# port\_numbers), for the USB tests to tell it from other boards with the# same IDs.watches:obelix:board: obelix@pvtserial: /dev/tty.wchusbserial5B7A1355001getafix:board: getafix@dvt2serial: /dev/tty.wchusbserial5B7A1354971supply: ppk2voltage: 3800asterix:board: asterixserial: /dev/tty.usbmodem0010500000001probe: 1366:1051:001050000000stm32h747i-disco:board: stm32h747i\_discoserial: /dev/tty.usbmodem113303usb: 1-1.3.4# Power supplies (see docs/pbl/power.md for the types); one powers one# watch at a time.supplies:ppk2:type: ppk2port: auto# or the PPK2's data port# Bluetooth dongles: nRF52840s running an H4 HCI UART firmware (see qemu.md),# by serial port. The integration tests' phone takes the first; the# emulator, with --bt-hci lab, takes the first and the phone the second.dongles:dongle-a:port: /dev/cu.usbmodem112401
```

A device’s `voltage` is the voltage its supply gives it, in millivolts: its battery’s when the supply replaces a battery, its rail’s for a board that a supply powers in place of its regulator. A device with a supply must give one: nothing guesses a voltage, and a lab file without it does not load. It belongs to the device rather than the supply, so that moving a supply to another device cannot carry over a voltage wrong for it. [pbl power](https://developer.repebble.com/pebbleos/docs/pbl/power.md) starts the supply at it and [pbl itest](https://developer.repebble.com/pebbleos/docs/pbl/itest.md) tests at it; both take `--voltage` instead.

Commands that reach a watch take the ports the command line leaves out from the lab’s watch for the build: [pbl run](https://developer.repebble.com/pebbleos/docs/pbl/run.md), [pbl erase](https://developer.repebble.com/pebbleos/docs/pbl/erase.md), [pbl debug](https://developer.repebble.com/pebbleos/docs/pbl/debug.md) and [pbl debugserver](https://developer.repebble.com/pebbleos/docs/pbl/debugserver.md) (`--tty`, `--probe`), [pbl console](https://developer.repebble.com/pebbleos/docs/pbl/console.md) (`--tty`), [pbl image\_resources](https://developer.repebble.com/pebbleos/docs/pbl/image_resources.md) and [pbl image\_recovery](https://developer.repebble.com/pebbleos/docs/pbl/image_recovery.md) (`--tty`), and [pbl itest](https://developer.repebble.com/pebbleos/docs/pbl/itest.md), which takes its whole setup from it. The watch is the one given with `--watch`, else the one on the port given with `--tty`, else the one running the build’s board; when several do, `--watch` has to pick one. [pbl power](https://developer.repebble.com/pebbleos/docs/pbl/power.md) powers it with its supply. With a lab in place, a watch is a `pbl run` away:

```
pbl run --resources
pbl console
```

The USB integration tests find the board’s own USB device by its vendor and product IDs, and for the USB test function by its interface. Boards running the same USB sample share them, so a watch’s `usb` entry says where its device sits on the host’s bus: the bus number, then the hub ports down to it, as pyusb gives them (`bus`, `port_numbers`), e.g. `1-1.3.4`; on Linux, the name of the device under `/sys/bus/usb/devices`, whose tree `lsusb -t` shows. Without it, the tests take the only matching device and fail when there are several.

## Locks

While a command uses a port, it holds a lock on it, so that sessions running in parallel, people or agents, do not use the same watch at once. Another command that needs the port fails right away, naming who holds it:

```
error: serial port /dev/tty.wchusbserial5B7A1355001 is in use by pid 4242 (pbl console, since 2026-11-02T10:12:03+01:00, in /home/me/pebbleos)
```

With `--wait`, it waits for the port instead, saying who it waits for, until it is free or the command is canceled. With `--wait SECONDS`, it waits that long for each port, and fails the same way if the port stays in use. Nested commands, such as the flash of an [pbl itest](https://developer.repebble.com/pebbleos/docs/pbl/itest.md) session, inherit it.

```
pbl run --wait
pbl run --wait 1800
```

A session keeps a watch across its commands by keeping its supply on (see [pbl power](https://developer.repebble.com/pebbleos/docs/pbl/power.md)), while the serial port is free between them. So `--wait` also waits while another checkout holds the watch’s supply; the supply your own checkout holds does not count, as sessions are told apart by their checkouts. Use one checkout per session.

Serial ports are locked by their device path, whether given with `--tty` or taken from the lab, so a `pbl console` on the debug UART blocks the `sftool` runner, which needs the same port, but not an `openocd` flash over the probe. Debug probes are locked per lab watch. An [pbl itest](https://developer.repebble.com/pebbleos/docs/pbl/itest.md) session on a watch holds all of its ports, its supply (unless a [pbl power](https://developer.repebble.com/pebbleos/docs/pbl/power.md) session holds it, which it then uses) and its dongles for as long as it runs; the commands it runs itself go through, and do not wait for the supply.

The locks are `flock`s on files in `$PBL_LOCK_DIR` (default: a `pbl-<uid>` directory in the system’s temporary directory). The kernel drops them when their process exits, so a crashed session leaves none behind.

## Options

```
pbl lab [-h] [-b DIR] [--dry-run] [--lab FILE] [--watch NAME]
        [--wait [SECONDS]] [--json]
```

`--json`

Print it as JSON

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/pbl/lab.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/pbl/lab.md).


---


---

# Speaker: Streaming a tone

Source: https://developer.repebble.com/pebbleos/docs/samples/drivers/speaker/

This sample plays a short melody on the board’s speaker, the `SPEAKER` audio device. It starts a stream over a ring of two periods, and the class calls it back each time the hardware is done with one: the callback, which runs in an interrupt, computes the next 20 ms of the sine and hands the period back with `pbl_audio_period_ready()`. The ring comes from `pbl_audio_buf_alloc()`, so the hardware can reach it, and is filled before the stream starts.

On a watch, listen to four rising notes. The emulator plays them on the host’s audio output when run with `pbl run`; `pbl samples` runs it silent.

Run:

`pbl samples samples/drivers/speaker`

Boards:

every board

## Sources

src/main.c

```
#include \<errno.h\>#include \<stdint.h\>#include \<stdio.h\>#include \<pbl/drivers/audio.h\>#include \<pbl/drivers/charger.h\>#include \<pbl/kernel/sem.h\>#include \<pbl/util/size.h\>#include \<pbl/util/trig.h\>#define RATE 16000U#define PERIOD\_MS 20U#define PERIODS 2U#define NOTE\_MS 200U#define AMPLITUDE (INT16\_MAX / 4)#define PERIOD\_FRAMES (RATE \* PERIOD\_MS / 1000U)#define NOTE\_FRAMES (RATE \* NOTE\_MS / 1000U)/\* C major arpeggio, in Hz. \*/static const uint32\_t s\_notes[] = {523U, 659U, 784U, 1047U};/\* The stream state, written only by the period callback once it starts. \*/static struct {struct pbl\_sem done;uint32\_t frame;uint32\_t phase;uint32\_t tail;uint32\_t xruns;} s\_play = {.done = PBL\_SEM\_INITIALIZER(0, 1),};static void prv\_fill(int16\_t \*samples) {for (size\_t i = 0U; i \< PERIOD\_FRAMES; i++, s\_play.frame++) {size\_t note = s\_play.frame / NOTE\_FRAMES;if (note \>= PBL\_ARRAY\_SIZE(s\_notes)) {samples[i] = 0;continue;}/\* Phase in 1/65536 turns, scaled by 2^16 to keep the fraction. \*/s\_play.phase += (uint32\_t)(((uint64\_t)s\_notes[note] \* TRIG\_MAX\_ANGLE \<\< 16) / RATE);samples[i] = (int16\_t)(sin\_lookup((int32\_t)(s\_play.phase \>\> 16)) \* AMPLITUDE / TRIG\_MAX\_RATIO);}}/\* Runs in an interrupt, each time the hardware is done with a period: refill it and hand it back. \*/static void prv\_period\_done(const struct pbl\_audio \*audio, enum pbl\_audio\_dir dir, void \*period,const struct pbl\_audio\_pos \*pos, void \*arg) {prv\_fill(period);s\_play.xruns += pos-\>xrun ? 1U : 0U;(void)pbl\_audio\_period\_ready(audio, dir, period);/\* Done once the whole ring holds silence: the last notes have played out. \*/if (s\_play.frame \>= PBL\_ARRAY\_SIZE(s\_notes) \* NOTE\_FRAMES && ++s\_play.tail == PERIODS + 1U) {pbl\_sem\_give(&s\_play.done);}}int main(void) {struct pbl\_audio\_stream stream = {.rate = RATE,.channels = 1U,.period\_frames = PERIOD\_FRAMES,.periods = PERIODS,.period\_done = prv\_period\_done,};struct pbl\_audio\_caps caps;int ret;ret = pbl\_audio\_get\_caps(SPEAKER, PBL\_AUDIO\_PLAYBACK, &caps);if (ret != 0) {fprintf(stderr, "speaker: not ready (%d)\n", ret);return ret;}if ((caps.rates & pbl\_audio\_rate\_bit(RATE)) == 0U || caps.min\_channels \> 1U) {fprintf(stderr, "speaker: cannot play mono at %d Hz\n", (int)RATE);return -ENOTSUP;}ret = pbl\_audio\_set\_gain(SPEAKER, PBL\_AUDIO\_PLAYBACK, caps.gain\_default\_mdb);if (ret == 0) {ret = pbl\_audio\_set\_mute(SPEAKER, PBL\_AUDIO\_PLAYBACK, false);}if (ret != 0) {fprintf(stderr, "speaker: gain failed (%d)\n", ret);return ret;}/\* The ring must be reachable by DMA: allocate it with the class. \*/stream.buf = pbl\_audio\_buf\_alloc(pbl\_audio\_ring\_bytes(&stream));if (stream.buf == nullptr) {fprintf(stderr, "speaker: out of memory\n");return -ENOMEM;}/\* Fill the whole ring before starting: the hardware plays it right away. \*/for (uint8\_t i = 0U; i \< PERIODS; i++) {prv\_fill((int16\_t \*)stream.buf + i \* PERIOD\_FRAMES);}printf("speaker: playing %d notes at %d Hz\n", (int)PBL\_ARRAY\_SIZE(s\_notes), (int)RATE);#ifdef CONFIG\_CHARGER\_HIGH\_LOAD/\* The speaker draws more than the battery gives by default. \*/(void)pbl\_charger\_high\_load\_request(CHARGER);#endifret = pbl\_audio\_start(SPEAKER, PBL\_AUDIO\_PLAYBACK, &stream);if (ret == 0) {ret = pbl\_sem\_take(&s\_play.done, PBL\_MSEC(PBL\_ARRAY\_SIZE(s\_notes) \* NOTE\_MS + 1000U));(void)pbl\_audio\_stop(SPEAKER, PBL\_AUDIO\_PLAYBACK);}#ifdef CONFIG\_CHARGER\_HIGH\_LOAD(void)pbl\_charger\_high\_load\_release(CHARGER);#endifpbl\_audio\_buf\_free(stream.buf);if (ret != 0) {fprintf(stderr, "speaker: playback failed (%d)\n", ret);return ret;}printf("speaker: done, %d xruns\n", (int)s\_play.xruns);printf("Sample done\n");return 0;}
```

## Output

```
speaker: playing 4 notes at 16000 Hz
speaker: done, \d+ xruns
Sample done
```

Generated from PebbleOS [94e3d98da](https://github.com/coredevices/pebbleos/commit/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f). This page is maintained in the pebbleos repository: [docs/samples/drivers/speaker.md](https://github.com/coredevices/pebbleos/blob/94e3d98daa0dfd6bd204ca1973f1b502eed07d5f/docs/samples/drivers/speaker.md).


---

