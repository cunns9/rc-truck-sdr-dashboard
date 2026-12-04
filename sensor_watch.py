"""Hands-free sensor aiming: the Mac says what the HC-SR04 sees every few seconds.

    python3 sensor_watch.py            # 120 s, announce every 3 s
    python3 sensor_watch.py 60 2

Says "clear" when no reading in the last window was inside the stop distance, otherwise
"<cm> centimetres". Use it while tilting the sensor so empty floor reads clear.
"""
import json, subprocess, sys, time, urllib.request

URL = "http://localhost:8642/api/state"


def main():
    total = float(sys.argv[1]) if len(sys.argv) > 1 else 120.0
    step = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0
    subprocess.run(["say", f"Sensor watch for {int(total)} seconds."])
    t_end = time.time() + total
    while time.time() < t_end:
        near, n, hits, stop_cm = [], 0, 0, 183
        w_end = time.time() + step
        while time.time() < w_end:
            p = json.load(urllib.request.urlopen(URL, timeout=2))["proximity"]
            stop_cm = p.get("stop_cm") or stop_cm
            n += 1
            if p.get("cm") is not None:
                hits += 1
                if p["cm"] < stop_cm:
                    near.append(p["cm"])
            time.sleep(0.1)
        msg = "clear" if not near else f"{min(near)} centimetres"
        print(time.strftime("%H:%M:%S"), f"samples={n} echoes={hits} inside_stop={len(near)}",
              f"min={min(near) if near else None}", "->", msg, flush=True)
        subprocess.run(["say", msg])
    subprocess.run(["say", "Sensor watch finished."])


if __name__ == "__main__":
    main()
