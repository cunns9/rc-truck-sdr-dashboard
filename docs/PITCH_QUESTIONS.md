# Pitch prep: questions people are likely to ask

The pitch: the RC truck (and loader) stand in for machines on a **mine or construction
site**. A camera and an ultrasonic distance sensor watch for **people**, and the vehicle
stops when someone comes within 6 ft.

For each question: what we can say **now** (measured), and what to **collect on Wednesday
2026-12-09** to give a real number. "Measured" numbers come from the files named in
brackets, not from memory.

## 1. How fast does it stop?

- **Now:** from the moment the laptop has the camera picture showing a person, the stop
  command goes out in a median of **52 ms** (36 camera stops on 2026-12-04; person
  detection itself takes ~30 ms). From a close sensor reading to the stop command it's
  **15 ms** (93 sensor stops). [`reaction_times.py`, `docs/stop_events.jsonl`]
- **Before that:** the camera sends ~4.5 pictures a second over USB (~0.2 s per picture),
  so person-enters-range to stop command is about **0.3-0.5 s** for the camera
  (estimated, not measured end to end). The sensor reads every 0.1 s.
- **Collect:** film the wheels in slow motion during stops to measure **stop command to
  wheels stopped** (fills `time_to_stop_s`). Optional: hold a phone stopwatch in front of
  the camera to measure the camera's own delay.

## 2. How fast was the truck going? How far does it travel before it stops?

- **Now:** no answer. The controls are fixed speed and there is no speed sensor.
- **Collect:** on open floor next to the tape measure, drive each vehicle forward for
  exactly 2 s from the dashboard and measure the distance. Speed = distance ÷ 2.
  Then: **distance travelled before the stop command = speed × reaction time**, plus the
  coast-down from the slow-motion video.

## 3. How reliably does it see a person? Does it ever miss?

- **Now (range checks, 2026-12-04):** the camera found the person in 100% of frames at
  3, 5, 6 and 7 ft once aimed correctly. The ultrasonic sensor saw a person only 0-30% of
  the time at 3-6 ft (soft clothing absorbs ultrasound; a flat board at 3 ft gave ~50%).
  At **1 ft** it was the other way round: the sensor read 29-31 cm every time, while the
  camera did not recognise a person (it only sees a torso that close).
  [`data/range_checks.csv`]
- **Collect:** the 60 person trials give the **detection rate per distance** for camera,
  sensor and both together, with confidence intervals. [notebook]

## 4. Why two sensors?

- **Now:** they cover each other's blind spots. Camera: works from a distance and knows
  a person from an object. Ultrasonic: works up close where the camera can't see a whole
  person, but can't tell a chair from a person.
- **Collect:** the notebook's "camera only / sensor only / both" table and McNemar test
  from the trials.

## 5. Does it stop for things that aren't people? (false alarms)

- **Now:** in the 2026-12-04 object trials the camera ignored the bag, box, cup and chair.
  The ultrasonic sensor stopped the truck for the chair (145 cm). [`data/trials.csv`
  trial 15, `data/trial_photos/`]
- **Collect:** the 20 object trials give the false-alarm rate. On a site, every false stop
  costs work time, so this matters as much as catching people.

## 6. What range does it protect, and why 6 ft?

- **Now:** both stops are set to 6 ft (183 cm). The camera can't measure distance, so it
  is calibrated: it stops for a person whose picture is at least as tall as a person on
  the 6 ft mark. Checked: 5 ft stops, 7 ft doesn't.
- **Scale-up:** a real haul truck needs tens of metres of stopping distance, so it needs
  longer-range sensors (radar, LiDAR, thermal) and the range scales with speed.

## 7. What if a sensor fails, gets unplugged or is blocked? ⚠️

- **Honest answer today:** the system **fails open**. If the camera or sensor goes
  offline, its stop is released and the vehicle keeps driving. (The sensor got unplugged
  during the 2026-12-04 demo.) In `server.py`, `Proximity.blocked()` and
  `Detector.blocked()` both return False when offline.
- **Fix to consider before the pitch:** fail safe, i.e. hold the vehicle whenever an
  enabled sensor is offline. A safety system should stop when it can't see.

## 8. Dark, dusty, rain? Hard hats and hi-vis? Someone crouching or half hidden?

- **Now:** not tested. Lighting was dropped because the lab can't be dimmed. Mines are
  dark and dusty: this is the camera's weak spot and a reason for thermal or radar.
- **Possible extra trials:** crouching, partly behind an object, wearing hi-vis.

## 9. How does it control the vehicle? Would this work on a real machine?

- **Now:** a HackRF radio copies the toy remote's signal and replays "forward" or
  "idle", because we can't get into the toy's electronics. On a real machine the stop
  would go straight into the machine's controller.
- The physical remote **bypasses** the safety stop (it's a separate transmitter).

## 10. Does it work on other machines?

- **Now:** the truck works. The loader's saved controls stopped working (re-paired), so
  they're being re-captured on 2026-12-04. Excavator and tractor: not captured yet.

## 11. How many tests? How sure are you?

- **Collect:** 80 trials (60 person, 20 object), randomized order, every trial with two
  camera photos. The notebook gives rates with 95% confidence intervals.

## 12. What does it cost?

- Cheap parts: ESP32-CAM camera board, HC-SR04 ultrasonic sensor, Elegoo Mega board, plus
  the HackRF (only needed because we can't wire into the toy's controller). Look up and
  fill in the exact prices before the pitch.

## 13. Could it react faster?

- Yes: the slowest step is the camera's USB link (~0.2 s per picture). Sending the
  pictures over WiFi or using a faster camera link would cut most of that.
