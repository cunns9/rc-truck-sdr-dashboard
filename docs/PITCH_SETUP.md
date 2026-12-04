# Pitch day: setting up the floor lines

The pitch is in a different room from the lab, so the station and the floor marks get
set up from scratch the same way they were on 2026-12-04. Bring **blue painter's tape**:
it shows up in the 320x240 camera picture, where small stickers don't.

1. Put the station down (camera on top of the HC-SR04, insulated between the boards),
   pointing at open floor. Nobody should sit in the camera's view, so face it away from
   the laptop seat. Keep the sensor's beam clear of desks and chair legs out to ~8 ft.
2. Start the dashboard, then run `python3 mark_overlay.py`. It draws the 3 / 5 / 6 / 7 ft
   lines and the centre line on a live frame and opens it.
   - The lines assume the camera is about **0.46 m (18 in) above the floor, tilted about
     10° down**, like it was in the lab. If it's mounted differently, the lines move:
     re-estimate `CAM_H_M` / `TILT_DEG` at the top of `mark_overlay.py` (one person on a
     taped mark is enough to check).
   - The lines are a ROUGH guide only (on 2026-12-04 feet landed ~1 ft off them). **The tape measure decides:** measure the real distances
     from the front of the sensor, along the centre line.
3. Tape a short strip across the centre line at 1, 3, 5, 6 and 7 ft. Run
   `mark_overlay.py` again: the blue strips should sit on (or near) the drawn lines.
4. Range check: stand on each strip and run `python3 range_check.py 6ft` and so on
   (results go to `data/range_checks.csv`, with a camera frame per check).
5. Calibrate the camera on the 6 ft strip (dashboard button, 10 s countdown), then check
   that 5 ft holds and 7 ft clears.
