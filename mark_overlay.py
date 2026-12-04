"""Draw where the floor tape marks should be on a live camera frame.

    python3 mark_overlay.py                 # grab a frame from the dashboard, save + open the overlay

Geometry (estimated 2026-12-04 from two frames: a person standing on the 3 ft mark with
feet at y=215 of 240, and a ~1.7 m person far back with box y 7..84): camera about 0.46 m
above the floor, tilted about 10 deg down, vertical focal length ~321 px at 320x240.
A wider-lens assumption (f=257 px, h=0.62 m, tilt 13.9 deg) puts the lines within 1-2 px
of these, so the overlay doesn't depend much on the lens. It is a GUIDE: measure the real
marks with a tape from the front of the sensor, on the centre line. Re-estimate if the
camera is moved or re-tilted.
"""
import math, os, subprocess, sys, time, urllib.request

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
F_PX, CAM_H_M, TILT_DEG = 321.0, 0.455, 10.0        # at 320x240
SENSOR_HALF_DEG = 7.5                               # HC-SR04 beam, roughly +-7.5 deg
MARKS = [(1, "1 ft"), (3, "3 ft"), (5, "5 ft"), (6, "6 ft  CALIBRATE here"), (7, "7 ft  should NOT stop")]


def floor_y(d_m, h=240):
    """Image row (in an h-row frame) where the floor is d_m metres away."""
    a = math.atan2(CAM_H_M, d_m) - math.radians(TILT_DEG)
    return (h / 2) + F_PX * (h / 240) * math.tan(a)


def main():
    url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8642/api/camera.jpg"
    img = cv2.imdecode(np.frombuffer(urllib.request.urlopen(url, timeout=3).read(), np.uint8), cv2.IMREAD_COLOR)
    S = 3
    img = cv2.resize(img, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
    H, W = img.shape[:2]
    cx = W // 2
    over = img.copy()
    half = int(F_PX * S * math.tan(math.radians(SENSOR_HALF_DEG)))
    horizon = int(H / 2 - F_PX * S * math.tan(math.radians(TILT_DEG)))
    cv2.rectangle(over, (cx - half, horizon), (cx + half, H), (0, 200, 255), -1)   # sensor beam band
    img = cv2.addWeighted(over, 0.18, img, 0.82, 0)
    cv2.line(img, (cx, H), (cx, horizon), (0, 200, 255), 2)
    cv2.putText(img, "walk out along this centre line", (cx + 8, horizon + 22),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 200, 255), 2)
    for ft, label in MARKS:
        y = floor_y(ft * 0.3048, H)
        if y >= H:
            cv2.putText(img, f"{label}: below the picture (feet out of view)", (10, H - 12),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            continue
        y = int(round(y))
        colour = (0, 0, 255) if ft == 6 else (60, 220, 60) if ft == 7 else (255, 255, 255)
        cv2.line(img, (0, y), (W, y), (0, 0, 0), 4)
        cv2.line(img, (0, y), (W, y), colour, 2)
        cv2.putText(img, label, (10, y - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 4)
        cv2.putText(img, label, (10, y - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.7, colour, 2)
    cv2.putText(img, "rough guide only: the tape measure decides (measure from the sensor front)", (10, 24),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 4)
    cv2.putText(img, "rough guide only: the tape measure decides (measure from the sensor front)", (10, 24),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
    out = os.path.join(HERE, "data", "range_checks", time.strftime("%Y%m%d_%H%M%S") + "_mark_overlay.jpg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cv2.imwrite(out, img)
    print(out)
    for ft, _ in MARKS:
        print(f"{ft} ft -> row {floor_y(ft * 0.3048):.0f} of 240")
    subprocess.run(["open", out])


if __name__ == "__main__":
    main()
