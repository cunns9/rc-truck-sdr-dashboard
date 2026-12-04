"""How fast the safety stop reacts, from docs/stop_events.jsonl.

    python3 reaction_times.py [YYYY-MM-DD]

For every switch to idle while driving (tx_idle), finds what triggered it just before:
  camera: frame arrived at the Mac (frame_at) -> person found (camera_person) -> idle sent
  sensor: close reading arrived (sensor_near) -> idle sent
Wheel coast-down after idle is NOT in this log (needs slow-motion video).
"""
import json, statistics as st, sys, time

day = sys.argv[1] if len(sys.argv) > 1 else time.strftime("%Y-%m-%d")
t_lo = time.mktime(time.strptime(day, "%Y-%m-%d")); t_hi = t_lo + 86400
ev = [e for e in (json.loads(l) for l in open("docs/stop_events.jsonl")) if t_lo <= e["t"] < t_hi]
cam, sen, infer = [], [], []
for i, e in enumerate(ev):
    if e["event"] != "tx_idle":
        continue
    prev = [p for p in ev[max(0, i - 200):i] if e["t"] - p["t"] <= 1.5]
    if e.get("camera") and not e.get("sensor"):
        cp = [p for p in prev if p["event"] == "camera_person"]
        if cp:
            p = cp[-1]
            cam.append((e["t"] - p["frame_at"]) * 1000)
            infer.append(p.get("infer_ms") or 0)
    elif e.get("sensor") and not e.get("camera"):
        sn = [p for p in prev if p["event"] == "sensor_near"]
        if sn:
            sen.append((e["t"] - sn[-1]["t"]) * 1000)

def show(name, xs):
    if xs:
        xs = sorted(xs)
        print(f"{name}: n={len(xs)} median {st.median(xs):.0f} ms, middle half {xs[len(xs)//4]:.0f}-{xs[3*len(xs)//4]:.0f} ms, max {xs[-1]:.0f} ms")
    else:
        print(f"{name}: no matched events")

print(day)
show("camera  frame at Mac -> idle sent", cam)
show("camera  YOLO inference alone   ", infer)
show("sensor  reading at Mac -> idle sent", sen)
