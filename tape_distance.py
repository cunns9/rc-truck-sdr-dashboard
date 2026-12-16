"""Voice-guided: estimate how far each floor strip is, from the HC-SR04 reading of a person on it.

    python3 tape_distance.py near far        # one 12 s sample per named strip

Says where to stand, samples the running dashboard, prints the sensor readings and the
camera's person boxes, saves a frame per strip and appends to data/tape_distance.csv.
"""
import csv, json, os, statistics, subprocess, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "http://localhost:8642/api/"
OUT = os.path.join(HERE, "data", "tape_distance.csv")
WALK_S, SAMPLE_S = 12, 12


def say(text):
    subprocess.run(["say", text])


def sample(label):
    cms, n, boxes, people, shot = [], 0, [], 0, None
    t0 = time.time()
    while time.time() - t0 < SAMPLE_S:
        s = json.load(urllib.request.urlopen(BASE + "state", timeout=2))
        n += 1
        if s["proximity"]["cm"] is not None:
            cms.append(s["proximity"]["cm"])
        found = [f["box"] for f in s["detect"]["found"] if f["name"] == "person"]
        people = max(people, len(found))
        if found:
            b = max(found, key=lambda b: b[3] - b[1])            # tallest = nearest person
            boxes.append((round(b[3] - b[1], 3), round(b[1], 3), round(b[3], 3)))
        if shot is None and time.time() - t0 > SAMPLE_S / 2:
            shot = os.path.join(HERE, "data", "range_checks", time.strftime("%Y%m%d_%H%M%S") + f"_tape-{label}.jpg")
            with open(shot, "wb") as f:
                f.write(urllib.request.urlopen(BASE + "camera.jpg", timeout=3).read())
        time.sleep(0.1)
    med = lambda v: round(statistics.median(v), 3) if v else None
    row = {"date": time.strftime("%Y-%m-%d"), "time": time.strftime("%H:%M:%S"), "label": label, "samples": n,
           "echoes": len(cms), "median_cm": med(cms), "min_cm": min(cms, default=None), "max_cm": max(cms, default=None),
           "median_ft": round(med(cms) / 30.48, 2) if cms else None, "people_max": people,
           "box_h": med([b[0] for b in boxes]), "box_top": med([b[1] for b in boxes]), "box_bottom": med([b[2] for b in boxes])}
    new = not os.path.exists(OUT)
    with open(OUT, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(row))
        if new:
            w.writeheader()
        w.writerow(row)
    print(row, "\n  readings:", cms, "\n  frame:", shot, flush=True)


def main():
    for label in sys.argv[1:] or ["near", "far"]:
        say(f"Stand on the {label} strip, facing the sensor, holding something flat at your chest.")
        time.sleep(WALK_S)
        say("Hold still.")
        sample(label)
    say("Done. Thank you.")


if __name__ == "__main__":
    main()
