# People-Detection Safety Stop for Site Vehicles

**A camera and an ultrasonic sensor cover each other's blind spots: together they caught a person in situations where either one alone missed.** This project tests that idea on an RC construction truck standing in for a mine or construction-site vehicle, and measures how reliable the stop really is.

*Final project, Mathematics for Data Science (MAP 2192), Florida Atlantic University, Fall 2026.*

![Calibrated camera view from the test station](data/range_checks/20261204_1015_grid_3-5-6-7ft.jpg)

## The problem

Site vehicles share space with people. Sensors that stop a vehicle for a person have two ways to fail:

- **Miss:** a person is in range and the vehicle keeps driving. This is the dangerous error.
- **False alarm:** the vehicle stops for a box or a chair and work slows down.

**Question:** how reliably does each sensor detect a person, and does combining a camera with an ultrasonic sensor work better than either one alone?

## Key findings so far

| Finding | Evidence |
|---|---|
| **The sensors cover different blind spots.** At 5 and 6 ft the camera found the person in **100%** of 48 samples each; the ultrasonic sensor found them in **17%** at 5 ft and not at all at 6 ft (soft clothing absorbs ultrasound). At 1 ft it flips: the camera saw only a torso and didn't recognise a person, while the ultrasonic sensor read 29–31 cm every time. | Checks on 12/4 and 12/16/2026, [`data/range_checks.csv`](data/range_checks.csv), [slides](docs/presentation/rc-truck-safety-stop.pdf) |
| **The software reacts fast.** Median time from detection to stop command: **52 ms** for the camera (36 stops) and **15 ms** for the ultrasonic sensor (93 stops). | [`reaction_times.py`](reaction_times.py), [`docs/stop_events.jsonl`](docs/stop_events.jsonl) |
| **The camera ignores objects; the ultrasonic sensor doesn't.** In one trial the ultrasonic sensor stopped for a chair at 145 cm while the camera correctly ignored it. That's a false alarm, and the reason a combined rule needs care. | [`data/trials.csv`](data/trials.csv), trial 15 |

**Presentation:** [slides (PDF)](docs/presentation/rc-truck-safety-stop.pdf) · [speaker notes](docs/presentation/speaker-notes.pdf), presented 12/16/2026 with a live demo.

**Status:** the controlled experiment (80 shuffled trials) is partly complete. Trials run with a mis-aimed camera or an uncalibrated station were moved to [`data/practice_trials.csv`](data/practice_trials.csv) with notes. The analysis notebook flags practice data so its numbers aren't quoted as results.

## How it works

```
 ESP32-CAM ──USB──┐                         ┌── HackRF One ──2.4 GHz──> RC truck
                  ├── Mac: server.py ───────┤
 HC-SR04 (Mega) ──┘    YOLO person detection └── Live dashboard (localhost:8642)
                       + stop rule (6 ft)
```

1. **Drive by radio.** The truck's remote signals were captured and labelled, so the dashboard drives the truck through a HackRF software-defined radio.
2. **Watch for people.** The camera stream runs through YOLO (`yolo11n`). Only *people* hold the truck; other objects show as grey boxes. Distance comes from the height of the person's bounding box, calibrated at a measured 6 ft floor mark.
3. **Measure distance.** The HC-SR04 ultrasonic sensor reports distance every 0.1 s.
4. **Stop.** If either sensor reports a person within 6 ft, the dashboard sends *idle* instead of the drive command, and logs the event.

## Experimental design

- **Factors:** distance (1, 3, 5 ft) × target (person standing vs. objects: chair, box, bag, cup).
- **Plan:** 80 trials in a **shuffled order** ([`data/trial_order.csv`](data/trial_order.csv)), so time of day, battery level and practice effects don't line up with any one condition.
- **Fixed:** sensor station position, height and aim; one camera calibration; tape-measured floor marks.
- **Metrics:** detection rate (misses) on person trials and false-alarm rate on object trials, each with a **95% Wilson confidence interval**. With 5 trials per setup, "5 of 5" doesn't prove 100% reliability, and the interval shows how sure we can be.
- **Evidence:** 2 photos are saved per trial, so every row can be checked against what actually happened.

## Analysis

[`notebooks/safety_stop_analysis.ipynb`](notebooks/safety_stop_analysis.ipynb) loads the trials, tracks progress against the plan, computes detection and false-alarm rates with confidence intervals, and lists every miss.

| Detection rate by distance | Ultrasonic accuracy | Reaction time |
|---|---|---|
| ![](notebooks/figures/detection_rate_by_distance.png) | ![](notebooks/figures/ultrasonic_accuracy.png) | ![](notebooks/figures/reaction_time.png) |

## What I'd do next

- Finish the 80 trials on one calibration and report the combined (camera **or** ultrasonic) detection rate.
- Make the stop **fail safe**: today, if a sensor goes offline the truck can keep driving. It should hold instead.
- Measure stopping distance: vehicle speed × reaction time, plus coast-down from slow-motion video.
- Move both sensors onto the vehicle itself.

## Tech stack

Python (NumPy, pandas, Ultralytics YOLO) · Jupyter · Arduino C++ (ESP32-CAM, Elegoo Mega) · HackRF One SDR · HTML/JS dashboard

## Run it

```bash
python3 server.py                # dashboard at http://localhost:8642
python3 server.py --no-detect    # without the camera model
```

Hardware: HackRF One, ESP32-CAM, Elegoo Mega with an HC-SR04 (Trig D9, Echo D10). Setup steps for the test station are in [`docs/PITCH_SETUP.md`](docs/PITCH_SETUP.md); the full build history is in [`docs/PROGRESS.md`](docs/PROGRESS.md).

> **Safety note:** this transmits only on the frequencies of the toy's own remote, at short range, for a lab project.
