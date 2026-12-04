# Next class: start here

> **Pitch day:** the lines get set up again in the new room with blue tape and
> `mark_overlay.py`; see [PITCH_SETUP.md](PITCH_SETUP.md).

> **Wednesday 2026-12-09 plan: finish everything** (what happened on 2026-12-04 is in
> [PROGRESS.md](PROGRESS.md)). Bring **blue tape**, a **tape measure**, and a **bag, box, cup, chair**.
> 1. Plug in HackRF, Mega (sensor), ESP32-CAM; `python3 server.py`; open http://localhost:8642.
> 2. Station: face it **away from the laptop seat** at open floor. Sensor **beside** the camera,
>    level or tipped up a little (pointing down, it echoes off the shiny floor). Camera aimed like
>    `data/range_checks/20261204_104713_pre-recal.jpg` (far wall across the top third).
>    **Truck on its stand BEHIND the station** (in front of the sensor, it causes false stops).
> 3. Floor lines: `python3 mark_overlay.py` shows roughly where 1/3/5/6/7 ft fall. **Measure each
>    with the tape measure** from the front of the sensor along the centre line and put a blue
>    strip there. Run `mark_overlay.py` again to see the strips in the picture.
> 4. Sensor check, nobody in view: `python3 sensor_watch.py 60` must say "clear" every time
>    (also with the truck's wheels spinning).
> 5. Calibrate the camera on the 6 ft strip (dashboard button, 10 s countdown). Check with
>    `python3 range_check.py 7ft` (camera_blocked 0) and `range_check.py 5ft` (camera_blocked 1).
> 6. `data/trials.csv` holds 22 trials from 2026-12-04 (stickers, not taped). Trials 2-22 from
>    11:30-11:39 ran with the **camera knocked down to the floor** (see their notes and
>    `data/trial_photos/sheet_20261204_1130-1139_2s.jpg`). Recommended: move all 22 to practice
>    so all 80 trials share the taped marks and one calibration.
> 7. Run the trials: `python3 trial_voice.py` in a second Terminal (reads each trial aloud),
>    tick **Auto-drive** on the Trials card, press **T** each time. Lighting is "room" (dropped).
>    Object trials: object on the strip, **nobody in view**. 1 ft = right in front of the station.
>    ~25 s per trial, so 80 trials is under an hour.
> 8. Every ~10 trials check the photos: `python3 trial_sheet.py 1,2,3,4 /tmp/check.jpg`.
> 9. Wrap up: run `notebooks/safety_stop_analysis.ipynb`, commit, push as cunns9, log out of gh.
> 10. Also for the pitch (see [PITCH_QUESTIONS.md](PITCH_QUESTIONS.md)):
>    - **Speed test:** each vehicle forward for exactly 2 s beside the tape measure; speed = distance ÷ 2.
>    - **Slow-motion video** of the wheels during stops → `time_to_stop_s` (stop command to wheels stopped).
>    - **Loader:** its saved controls no longer work (re-paired). Remote on (truck remote off), find its
>      channel, re-capture forward/reverse/left/right/lift-up/lift-down **and idle** on one channel, delete the old ones.
>    - **Decide:** make the stops fail SAFE (hold while a sensor is offline)? Today both fail open.

> **Update 2026-11-13:** the LiDAR was dropped (the HC-SR04 on the Mega is the distance
> sensor). The project now finishes with the approved experiment in
> [TRIAL_PLAN.md](TRIAL_PLAN.md): run `python3 server.py` (stop distance defaults to 6 ft)
> and use the **Trials** card. Section 2 below is out of date.

Where we stopped (2026-10-30): the camera safety stop works on the real truck. Driving from
the dashboard through the HackRF, the truck drives with nobody in view and holds (sends
idle) while a person is in view. The distance-sensor stop was tested on 2026-10-28.
Full history: [PROGRESS.md](PROGRESS.md). Planned experiment (draft): [TRIAL_PLAN.md](TRIAL_PLAN.md).

## 1. Setup (5 min)
1. Plug into the USB hub: **HackRF**, **Elegoo Mega** (HC-SR04 on Trig D9 / Echo D10,
   VCC 5V, GND), **ESP32-CAM on its MB board** (micro-USB data cable).
2. Check GitHub is your account before pushing: `gh api user -q .login` must print `cunns9`.
   If not: `gh auth login --web` (other people's accounts are also on this Mac).
   **Last class's work is committed locally but NOT pushed yet**: push it first (section 4).
3. Start the dashboard from this folder:
   `cd ~/Desktop/SDR/dashboard && python3 server.py`, then open http://localhost:8642
4. Check the dashboard shows: Person distance, Truck camera (live picture), the
   "Living in view" line, and both **Safety stop** and **Camera stop** ticked.
5. Truck: switch it on and drive it **from the dashboard** (truck controls are on 2415 MHz).
   Keep the physical remote off: it bypasses the safety stop.

If the camera picture freezes, reload the page. If the camera port is missing, replug the
MB; it shows as `/dev/cu.usbserial-*`.

## 2. Today's goal: TFmini-S LiDAR on the ESP32-CAM
This lets the camera and the distance sensor ride on the truck on one board, replacing the Mega.

Wiring (check the colours against the TFmini-S label; its signals are 3.3 V, no resistors):

| TFmini-S wire | ESP32-CAM pin |
|---|---|
| Red (+5V) | 5V |
| Black (GND) | GND |
| Green (TX, sends the distance) | GPIO 13 |
| White (RX) | GPIO 14 |

GPIO 13 / 14 are free because the SD card isn't used. Avoid GPIO 0, 2, 12, 15 (boot pins)
and GPIO 4 (flash LED).

**Status 2026-11-06:** step 1 is done and flashed, but the board got no data from the
LiDAR (wiring not confirmed). Check: stop the dashboard, open the CAM port at 115200, send
`l`; `bytes` should climb by ~900 a second. If not, recheck red 5V / black GND / green IO13.

Steps:
1. ~~`truckcam.ino`: read the TFmini-S (115200 baud, 9-byte frames starting 0x59 0x59,
   distance in cm) on GPIO 13 and send it to the Mac along with the camera frames.~~
2. `server.py`: feed that distance into the Person distance tile and the safety stop
   (`Proximity`), so the Mega isn't needed.
3. Check the reading against a tape measure at about 1, 2 and 3 ft, then do one hold test
   on the truck.

## 3. Still open
- **WiFi for the camera:** the Mac can't join `TruckCam` without losing internet. Bring/ask
  for an Ethernet cable, or get the lab WiFi login from the professor.
- **Battery for the truck:** USB power bank into the MB's micro-USB.
- **2.4 GHz interference:** camera WiFi overlaps the truck's channels; test before relying on it.
- Excavator and tractor controls not captured yet.
- Camera stop fails open (frozen camera = no hold), same as the distance sensor. Revisit
  before relying on it with people around.

## 4. Before leaving
- `pkill -f server.py`
- Commit and push (HTTPS, as cunns9):
  `git -c credential.helper= -c credential.helper='!gh auth git-credential' push origin HEAD:main`
- Log your GitHub out of this shared Mac: `gh auth logout -u cunns9`
