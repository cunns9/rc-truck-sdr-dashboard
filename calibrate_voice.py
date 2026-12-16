"""Voice-guided camera calibration on the 6 ft strip, then 5 ft / 7 ft / empty range checks.

    python3 calibrate_voice.py            # everything
    python3 calibrate_voice.py 5ft 7ft    # only these checks, no calibration

Waits until exactly one person is in view before calibrating. Uses the running dashboard.
"""
import json, os, subprocess, sys, time, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "http://localhost:8642/api/"
SPOKEN = {"6ft": "Stay on the six foot strip.", "5ft": "Now move forward to five feet. Toes just behind the nearest strip.",
          "7ft": "Now move back to seven feet. One foot farther back than the farthest strip.", "empty": "Now step completely out of view."}


def say(text):
    print(time.strftime("%H:%M:%S"), "SAY:", text, flush=True)
    subprocess.run(["say", text])


def people():
    d = json.load(urllib.request.urlopen(BASE + "state", timeout=2))["detect"]
    return sum(f["name"] == "person" for f in d["found"])


def wait_for_one(limit=45):
    """True once exactly one person has been in view for 2 s."""
    t0 = ok_since = time.time()
    reminded = t0
    while time.time() - t0 < limit:
        n = people()
        if n != 1:
            ok_since = time.time()
        if time.time() - ok_since > 2:
            return True
        if time.time() - reminded > 10:
            reminded = time.time()
            say("I can see more than one person. Please clear the view." if n > 1 else "I can not see you yet.")
        time.sleep(0.1)
    return False


def place(target=183, tol=5, limit=60):
    """Talk the person to `target` cm using the sensor (they hold something flat at the chest)."""
    say("Hold the chart flat against your chest, facing the sensor.")
    time.sleep(3)
    t0 = time.time()
    while time.time() - t0 < limit:
        cms, w = [], time.time()
        while time.time() - w < 3:
            s = json.load(urllib.request.urlopen(BASE + "state", timeout=2))
            if s["proximity"]["cm"] is not None:
                cms.append(s["proximity"]["cm"])
            box = [f["box"] for f in s["detect"]["found"] if f["name"] == "person"]
            time.sleep(0.1)
        med = sorted(cms)[len(cms) // 2] if len(cms) >= 3 else None
        print(time.strftime("%H:%M:%S"), "sensor", med, f"({len(cms)} echoes)", "boxes", box, flush=True)
        if med is None:
            say("No reading. Tilt the chart slightly.")
        elif abs(med - target) <= tol:
            say("That is six feet. Keep your feet there.")
            return True
        else:
            inches = max(1, round(abs(med - target) / 2.54))
            say(f"Move {'back' if med < target else 'forward'} {inches} inches.")
            time.sleep(2)
    say("I could not confirm six feet.")
    return False


def check(label):
    say("Hold still.")
    subprocess.run([sys.executable, os.path.join(HERE, "range_check.py"), label, "5"])


def calibrate():
    say("Step back so your toes are on the strip right behind you, the farthest one. Lower the chart, arms at your sides, and face the camera.")
    time.sleep(10)
    if not wait_for_one():
        say("Calibration not done. I need exactly one person in view.")
        return False
    say("Calibrating. Hold still.")
    for attempt in range(6):                       # someone in the background can spoil a 2 s sample: try again
        r = post_calibrate()
        print("calibrate:", r, flush=True)
        if r.get("ok"):
            return True
        time.sleep(1)
    say("Calibration failed. " + str(r.get("error")))
    return False


def post_calibrate():
    req = urllib.request.Request(BASE + "camera/calibrate", b"{}", {"Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=15))
    except urllib.error.HTTPError as ex:
        return json.load(ex)


def main():
    steps = sys.argv[1:]
    if not steps:
        if not calibrate():
            return 1
        check("6ft")
        steps = ["5ft", "7ft", "empty"]
    for label in steps:
        say(SPOKEN[label])
        time.sleep(9)
        check(label)
    say("All done. Thank you.")


if __name__ == "__main__":
    sys.exit(main())
