# RC truck project: progress log

HackRF dashboard that drives a 2.4 GHz RC construction set (truck, loader, excavator,
tractor) from the Mac, plus a person-proximity safety stop and an on-truck camera.

Run the dashboard: `python3 server.py` then open http://localhost:8642
(stop it with `pkill -f server.py`).

**Starting a new class? Read [NEXT_CLASS.md](NEXT_CLASS.md) first.**

## Hardware

| Part | Role | Status |
|---|---|---|
| HackRF One | Transmits remote packets to the vehicles | Working |
| Elegoo Mega 2560 + HC-SR04 | Desk distance sensor over USB | **Working** (2026-10-28) |
| ESP32-CAM (AI-Thinker, OV2640) on ESP32-CAM-MB | Truck camera, own WiFi network | **Flashed and streaming** (2026-10-28) |
| Benewake TFmini-S LiDAR | Truck distance sensor (0.1-12 m, UART) | Found, not wired yet |
| Logitech C920 | Desk webcam for documentation photos/video | Working, plug in as needed |
| ESP32-S3 DevKitC-1 (N16R8) | Earlier sensor board | Retired: HC-SR04 never echoed on it |

## 2026-10-28

### Distance sensor works on the Mega
- The HC-SR04 gave no echo at all on the 3.3 V ESP32-S3 (sessions 10-21 and 10-23).
  Moving it to a 5 V Elegoo Mega 2560 fixed it on the first try.
- Wiring (direct, no resistors): VCC -> 5V, GND -> GND, Trig -> D9, Echo -> D10.
- `sensor/sensor.ino` builds for both boards (`#ifdef ARDUINO_AVR_MEGA2560` picks the pins).
  Flash: `arduino-cli upload -p /dev/cu.usbmodem* --fqbn arduino:avr:mega sensor`
  (stop `server.py` first, it holds the port).
- Dashboard "Person distance" tile reads it live; the safety stop reports *blocked*
  under the 152 cm (5 ft) threshold. Not yet tested against a real truck transmission.

### Truck camera
- Goal: camera + distance sensor on the truck, battery powered, video on the dashboard
  while driving.
- Parts found in the lab: ESP32-CAM, its ESP32-CAM-MB USB base, TFmini-S LiDAR.
  Planned truck kit: ESP32-CAM + TFmini-S + USB power bank into the MB's micro-USB
  (the TFmini-S takes 5V/GND from the ESP32-CAM). Don't power the camera from the
  Mega's 5V pin: WiFi bursts brown it out.
- ESP32-CAM checks: CH340 port `/dev/cu.usbserial-*`, ESP32-D0WD-V3, 4 MB flash, PSRAM,
  OV2640 sensor. The MB enters upload mode by itself (no buttons).
- `truckcam/truckcam.ino`: the board creates WiFi network **TruckCam**
  (channel 6, address 192.168.4.1).
  - `http://192.168.4.1/` live view page
  - `http://192.168.4.1:81/stream` MJPEG stream (for the dashboard)
  - `http://192.168.4.1/capture` single JPEG (for person detection)
  - Flash: `arduino-cli upload -p /dev/cu.usbserial-* --fqbn esp32:esp32:esp32cam truckcam`

### Truck camera on the dashboard (USB bench mode)
- The Mac has no Ethernet right now, so joining TruckCam WiFi would cut its internet.
  For bench work the dashboard pulls frames over the camera's USB cable instead.
- Protocol (truckcam sketch): boots at 115200; "f" -> "JPG" + 4-byte LE length + JPEG,
  "q"/"v" = 320x240/640x480, "b" + 4-byte LE baud changes speed. The Mac's CH340 driver
  is only reliable up to 460800 baud (921600 and 2M garble), giving ~7-14 frames/s at
  320x240.
- `server.py` `Camera` class finds the CH340 port (USB vendor 0x1a86), reboots the board
  into a known state, and serves `/api/camera.mjpg` (live) and `/api/camera.jpg` (latest
  frame). The distance-sensor reader skips that port. Override with `--camera <port>`.
- Dashboard "Truck camera" card shows the live view. Working 2026-10-28 (the first
  frames were black until the lens was uncovered / pointed at something).

### Detection on the camera (YOLO)
- `ultralytics` 8.4 + `torchvision` 0.23 installed for the system `python3` (3.9, torch
  2.8 was already there; numpy pinned at 2.0.2). Model `models/yolo11n.pt` (5 MB,
  git-ignored, auto-downloads if missing). Runs on the Mac GPU (MPS), ~15-30 ms/frame.
- `server.py` `Detector` class runs on every camera frame, draws boxes, and reports
  everything the model knows (80 COCO classes). People and animals (person, bird, cat,
  dog, horse, sheep, cow, elephant, bear, zebra, giraffe) count as **living** (red box);
  everything else is an **object** (grey box). `--no-detect` turns it off.
- Dashboard camera card: "Living in view: ..." / "Objects: ...", red border when
  something living is seen. The page re-attaches the video after a server restart.
- Limits: unknown things (paper, boxes, walls) aren't detected at all, which is why the
  distance sensor stays. Toy animals / photos probably count as living (safe direction).
  Close-up, partial views can be wrong: a close-up of a chin was called "bird".
- **Not yet verified on a whole person** (camera kept pointing at the ceiling/chair).
  Detection does NOT trigger the safety stop yet.

### Documentation media
- C920 recordings and photos are kept in `docs/recordings/` (local only, git-ignored
  via `.git/info/exclude`; decide later whether to commit them). Video only, no audio.

## 2026-10-30: camera safety stop, first real stop test PASSED
- **Person detection verified:** person found at 80-94% confidence, steady, with brief
  (<1 s) dropouts while moving or partly in frame. A cup (Owala tumbler) was found as
  "cup" up to 90% / "bottle" 87%, with the person boxed separately. Chairs, phones etc.
  also show up as objects (grey) and never trigger the stop.
- **Camera stop:** `Detector.blocked()` is true while a person/animal was seen in the last
  `CAMERA_HOLD_S` (1 s, rides out the dropouts). `Radio.blocked()` = distance sensor OR
  camera, used by `Radio.guarded()`. Dashboard "Camera stop" checkbox (POST /api/guard
  {"camera": bool}); the status line says which one is holding. Like the sensor, a frozen
  or unplugged camera clears the stop (fails open).
- **First real safety-stop test PASSED:** driving the truck from the dashboard via the
  HackRF, it drives with nobody in frame and does not move when a person is detected
  (guard_stops reached 106). The distance-sensor stop was tested with the truck on 2026-10-28.
- The physical remote bypasses the safety stop completely; drive from the dashboard.
- The Wave Rover found in the lab is a separate project: ~/Desktop/Wave Rover.

## 2026-11-06: TFmini-S LiDAR on the ESP32-CAM (in progress)
- Decided: LiDAR instead of the HC-SR04 on the truck. It connects to the ESP32-CAM with
  4 wires (3.3 V signals, no resistors or breadboard), so the Mega isn't needed. Trade-off:
  narrow beam (~2 deg) vs the ultrasonic's wide cone; the camera covers the wide view.
- `truckcam.ino` now reads the TFmini-S on UART2 (green TX -> IO13, white RX -> IO14,
  red -> 5V, black -> GND), 9-byte 0x59 0x59 frames, readings with strength < 100 dropped.
  New USB commands: `d` -> "DST" + uint16 cm (0xFFFF = no valid reading, or none in 0.5 s);
  `l` -> text line "LIDAR bytes=.. frames=.. cm=.. strength=.." (wiring check).
  Compiled and flashed; camera protocol unchanged.
- First check: **no data from the LiDAR** (bytes=1 in 5 s; expect ~900/s). Wiring not yet
  confirmed (may not have been finished). Next: confirm 5V/GND/IO13/IO14 with a close-up
  photo, re-run `l`, then make server.py's Camera ask `d` and feed Proximity.
- server.py is NOT changed yet; the dashboard still expects the Mega for distance.

## 2026-11-18: camera and sensor stop at the same distance
- The camera calibration used to be a single frame and didn't record its distance, so the
  camera and the sensor could stop at different distances. Now `Detector.calibrate()`
  takes the median person box height over 2 s (rejects >1 person or no person), saves it
  with `cal_cm` = the sensor's stop distance and `sensor_cm` = what the HC-SR04 read
  during calibration, and warns if the sensor read differs by more than 30 cm or the
  person fills the picture (box >= 90% of the frame height) or their head is cut off at the top (then box height grows as the feet drop, and the camera may hold farther than the sensor). `camera_person` events now log `sensor_cm`, so a slow walk-in shows the distance where each stop triggered. The dashboard shows the calibrated distance and turns red with
  "recalibrate" if the stop slider no longer matches it. Trial rows gain `camera_cal_cm`.
- Unit-tested with fake frames (median of jittery boxes, two people, nobody, sensor
  disagreeing, old camera_cal.json format, reset, stale camera). Not yet run on hardware.
- Trials 1-4 were recorded before calibration: re-run them (same numbers overwrite).
- Camera stop now reacts to **people only** (`LIVING = {"person"}`): animals were dropped
  at the user's request (YOLO had mislabelled lab furniture as "bird"). Animals and all other
  classes show as grey objects and never hold the truck.
- Auto-drive trials (Start/T -> walk-out countdown -> forward for 8 s -> idle -> off; Esc/Stop
  cancels without saving; `auto_drive` column). Trials 5-8 were run from the old page (no
  auto-drive, nobody holding up) so the truck never drove: invalid.

### 2026-11-18 end of class (where to pick up on Friday 2026-11-20)
- Hardware all worked together: Mega + HC-SR04, ESP32-CAM (USB), HackRF. Camera is stacked
  about 6 cm above the sensor so they point the same way (put insulation between the boards:
  the Mega went silent once after stacking; restarting the dashboard revived it).
- Auto-drive works on the real truck (trial 18: countdown, forward, idle, transmitter off).
- **Rows 1-18 in data/trials.csv are NOT valid data:** 1-4 and 9-18 ran with the camera
  uncalibrated (it held for anyone in view, e.g. trial 15 "chair" was stopped by a person),
  5-12 mostly never drove (old page, nobody holding up). Move them to
  data/practice_trials.csv and restart the real trials at 1 (not done yet: waiting for the
  user's OK).
- **Camera NOT calibrated** (camera_cal.json cleared). The HC-SR04 did not see a person
  standing on the 6 ft mark (no echo), and by the end the camera was tilted down at the floor.
- Calibrate button now has a 10 s walk-out countdown with beeps (one person can do it).

## 2026-12-04: station fixed, camera calibrated, voice-guided trials

- Pulled the analysis notebook pushed from home (37c1611). Moved the 19 uncalibrated rows
  from Nov 13/18 to `data/practice_trials.csv` (merged headers).
- Station problems found and fixed, each with a saved frame in `data/range_checks/`:
  the camera saw the laptop seat (station turned to open floor); the HC-SR04, stacked
  under a camera tilted down, echoed off the shiny floor (moved beside the camera, tipped
  up: 0% echoes on empty floor); the truck on its stand in front of the sensor caused
  nonstop false stops and stuttering wheels (moved behind the station: 0 false stops
  while driving).
- New tools: `range_check.py` (sensor + camera per mark, logs `data/range_checks.csv` +
  a frame), `sensor_watch.py` (says the sensor reading aloud while aiming it),
  `mark_overlay.py` (rough floor-line guide on a camera frame; see PITCH_SETUP.md),
  `trial_voice.py` (reads each trial's instructions aloud), `trial_sheet.py` (photo
  contact sheets). `server.py` now saves 2 camera photos per trial (`data/trial_photos/`).
- Camera calibrated 10:26 on the 6 ft sticker: `min_box_h` 0.796. Box heights: 3 ft 0.98,
  5 ft 0.86, 6 ft 0.79, 7 ft 0.73. 5 ft holds, 7 ft clears, empty clears. Re-checked
  10:48 after the station moved: same numbers. Marks were stickers placed by eye (not
  tape-measured).
- HC-SR04 barely sees a person (loose clothing): about 0-30% echoes at 3-6 ft. A flat board
  at 3 ft gives ~50%. This is a finding, not a fault.
- Decisions: the truck stands in for a mine/construction-site truck that must stop for
  people (TRIAL_PLAN "The setting"); keep the 20 object trials; drop lighting (the lab
  can't be dimmed, all trials are "room").
- Trials: 31 run, most invalid (truck in the sensor beam, objects never placed, wrong
  distance; the photos showed it). Kept 1, 3, 5, 8 (a second person), 17; the rest are in
  practice with notes. Finish everything on Wednesday 2026-12-09 (NEXT_CLASS.md).
- 11:27-11:39 (professor present): `trial_voice.py` run, 17 more trials (22 in trials.csv).
  Object trials were done right (object placed, nobody in view); trial 15 shows the
  ultrasonic sensor stopping for a chair (145 cm) while the camera ignored it. But the camera
  was knocked to point at the floor around 11:28, so person trials 2-22 only show legs and
  the calibration doesn't apply (noted in each row). At 1 ft the sensor read 29-31 cm every
  time while the camera didn't recognise a person (torso only): the two sensors cover each
  other's blind spots.

## 2026-12-16: presentation day, recalibrated, 8-slide deck
- Set up for the presentation. The HC-SR04 wires had come off the Mega and were put back
  (VCC->5V, GND->GND, Trig->9, Echo->10). HackRF, Mega and ESP32-CAM all online.
- Three blue tape strips. By the sensor with a flat chart: near strip 142 cm (4.7 ft, 114 of 114
  echoes), middle strip 167 cm (5.5 ft, only 16 of 114 echoes), farthest strip about 6 ft. Set from
  sensor readings, **not tape-measured** (`tape_distance.py`, `data/tape_distance.csv`).
- **Camera recalibrated 09:20 on the 6 ft strip:** `min_box_h` 0.819 (it holds at 0.778 and up).
  The first try failed because a second person was in view.

  | Check (about 5 s each) | Box height | Camera stop on | Sensor echoes |
  |---|---|---|---|
  | 5 ft | 0.97 | 100% | 17% |
  | 6 ft | 0.82 | 100% | 0% |
  | 7 ft (redo 09:22) | 0.74 | 0% | 0% |
  | Nobody | - | 0% | 0% |

  The first 7 ft check (09:21:18) is invalid: the person was still on the 6 ft strip.
- **Truck drives (trials 25-27), from the log and photos.** The log shows the packets sent, not the
  wheels, and the distances in `trials.csv` don't match where people stood, so don't count these as
  distance trials.
  - 25 (09:49:13): stop and go while the person was at the edge of the picture, then a steady stop
    once they were in the middle.
  - 26 (09:49:37): held while a person stood in front, drove again after they walked off.
  - 27 (11:08:44): **did not stop.** People were sitting in chairs around and behind the 6 ft strip.
    The camera saw a person but judged them too far away, and the sensor gave no close reading.
    Likely reason: range is judged by how tall a person looks, so someone sitting looks farther
    away than they are. Needs a proper test, sitting and crouching, at measured distances.
  - The photos of trials 25 and 26 are kept on the Mac only, because they show the faces of people
    who were watching.
- New tools: `calibrate_voice.py` (talks you through calibrating and the 5/6/7 ft checks),
  `tape_distance.py` (distance of a floor mark by sensor).
- Slides, speaker notes and how to rebuild them: [presentation/](presentation/README.md).
- Still open: everything in NEXT_CLASS.md from the 2026-12-09 plan (80 trials, speed test, slow-motion
  stop video, loader re-capture, fail-safe decision), and close checks at 1 and 3 ft.

## Open issues / next steps
1. **Mac networking:** the Mac is on the lab WiFi (Ethernet inactive). Joining TruckCam
   would cut its internet. Options: plug Ethernet back in (preferred), put the camera on
   the lab WiFi (needs credentials from the professor), or add a USB WiFi adapter.
   Meanwhile, view the stream from a phone.
2. ~~Verify detection on a whole person, make "living in view" hold the truck~~ (done
   2026-10-30). Switch the camera to WiFi once networking is sorted.
3. Wire the TFmini-S to the ESP32-CAM (sketch side done 2026-11-06, no data yet) and
   feed its distance to `Proximity` from the Camera class.
4. **Radio interference:** the truck remote uses 2415/2435/2470 MHz, which overlaps every
   WiFi channel. Test driving with the stream running; lower the resolution or move the
   channel if commands drop.
5. ~~First real safety-stop test~~ (done 2026-10-30, camera stop with the HackRF).
6. Excavator and tractor: no controls captured yet.
