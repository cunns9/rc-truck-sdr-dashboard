# Next class: start here

> **Pitch day:** the lines get set up again in the new room with blue tape and
> `mark_overlay.py`; see [PITCH_SETUP.md](PITCH_SETUP.md).

> **Friday 2026-11-20 plan** (from 2026-11-18, details in [PROGRESS.md](PROGRESS.md)):
> 1. Plug in HackRF, Mega (sensor), ESP32-CAM; `python3 server.py`; open http://localhost:8642
>    (reload with the browser's ↻ button; the keyboard is a PC keyboard).
> 2. Level the camera + sensor (straight ahead, ideally waist height; insulate between boards).
> 3. Sensor range test on a person: stand at 3, 5, 6 ft and read the Person distance tile.
>    If it can't see a person at 6 ft, decide a shorter stop distance for BOTH stops.
> 4. Calibrate: click "Calibrate on the 6 ft mark (10 s countdown)", walk to the mark,
>    hold still at the beep. Then check: 5 ft both hold, 7 ft both clear.
> 5. Move trials 1-18 to data/practice_trials.csv, then run the real trials from 1 with
>    Auto-drive (T = start, 10 s walk-out, beep, 8 s drive, two beeps).
> 6. End of class: commit, push as cunns9, log out of gh.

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
