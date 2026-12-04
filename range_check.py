"""Range check: what the sensor and camera see right now, sampled from the running dashboard.

    python3 range_check.py 6ft          # 4 s sample, label "6ft"
    python3 range_check.py 7ft 6        # 6 s sample

Prints the HC-SR04 median / hit rate and the camera's person count and box height, and
appends one row to data/range_checks.csv (used to choose and check the stop distance).
"""
import csv, json, os, statistics, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "range_checks.csv")
URL = "http://localhost:8642/api/state"


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else ""
    secs = float(sys.argv[2]) if len(sys.argv) > 2 else 4.0
    cms, hits, n, persons, box_hs, sensor_block, cam_block = [], 0, 0, [], [], 0, 0
    stop_cm = min_box_h = None
    t_end = time.time() + secs
    shot = None
    while time.time() < t_end:
        if shot is None and time.time() > t_end - secs / 2:    # one frame mid-sample, for the record
            os.makedirs(os.path.join(HERE, "data", "range_checks"), exist_ok=True)
            shot = os.path.join(HERE, "data", "range_checks", time.strftime("%Y%m%d_%H%M%S") + f"_{label}.jpg")
            with open(shot, "wb") as f:
                f.write(urllib.request.urlopen(URL.replace("state", "camera.jpg"), timeout=2).read())
        s = json.load(urllib.request.urlopen(URL, timeout=2))
        p, d = s["proximity"], s["detect"]
        stop_cm, min_box_h = p.get("stop_cm"), d.get("min_box_h")
        n += 1
        if p.get("cm") is not None:
            hits += 1
            cms.append(p["cm"])
        sensor_block += bool(p.get("blocked"))
        cam_block += bool(d.get("blocked"))
        persons.append(d.get("persons") or 0)
        for f in d.get("found") or []:
            if f.get("name") == "person" and f.get("box"):
                b = f["box"]
                box_hs.append(round(b[3] - b[1], 3))
        time.sleep(0.1)
    row = {
        "date": time.strftime("%Y-%m-%d"), "time": time.strftime("%H:%M:%S"), "label": label,
        "samples": n, "sensor_hit_rate": round(hits / n, 2) if n else None,
        "sensor_median_cm": statistics.median(cms) if cms else None,
        "sensor_min_cm": min(cms) if cms else None, "sensor_max_cm": max(cms) if cms else None,
        "sensor_blocked_frac": round(sensor_block / n, 2) if n else None,
        "persons_max": max(persons) if persons else 0,
        "person_frac": round(sum(1 for x in persons if x) / n, 2) if n else None,
        "box_h_median": statistics.median(box_hs) if box_hs else None,
        "camera_blocked_frac": round(cam_block / n, 2) if n else None,
        "stop_cm": stop_cm, "min_box_h": min_box_h,
    }
    new = not os.path.exists(OUT)
    with open(OUT, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(row))
        if new:
            w.writeheader()
        w.writerow(row)
    for k, v in row.items():
        print(f"{k:20} {v}")


if __name__ == "__main__":
    main()
