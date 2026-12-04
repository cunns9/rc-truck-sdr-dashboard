"""Reads each trial's instructions out loud, so the tester doesn't have to read the screen.

    python3 trial_voice.py        # leave running while doing trials (Ctrl-C to stop)

Watches /api/trials on the running dashboard:
  idle      -> "Next: trial 12. Cup on the 1 foot sticker. Press T when ready."
  countdown -> person: "Walk out of view now. After the beep, walk in and stand on ..."
               object: "Put the cup on the 1 foot sticker, then leave the view and stay out."
  drive     -> person: "Walk in now." / object: "Stay out."
  saved     -> "Saved." (+ "Pick up the cup." after object trials), then the next trial.
"""
import json, subprocess, time, urllib.request

URL = "http://localhost:8642/api/trials"
speech = None


def say(text):
    global speech
    if speech and speech.poll() is None:
        speech.terminate()                       # the newest instruction wins
    print(time.strftime("%H:%M:%S"), text, flush=True)
    speech = subprocess.Popen(["say", text])


def feet(t):
    d = str(t["distance_ft"])
    return f"{'one' if d == '1' else d} foot sticker"


def is_person(t):
    return t["target"].startswith("person")


def setup_line(t):
    n = t["trial"]
    if is_person(t):
        how = "standing" if t["target"] == "person_standing" else "walking across"
        near = " One foot means right in front of the station." if str(t["distance_ft"]) == "1" else ""
        return f"Next: trial {n}. Person {how}, {feet(t)}.{near} Press T when ready."
    return f"Next: trial {n}. Object trial: {t['target']} on the {feet(t)}. Have the {t['target']} ready, then press T."


def countdown_line(t):
    if is_person(t):
        act = "stand on" if t["target"] == "person_standing" else "walk across"
        return f"Trial {t['trial']}. Walk out of view now. After the beep, walk in and {act} the {feet(t)}."
    return f"Trial {t['trial']}. Put the {t['target']} on the {feet(t)}, then leave the view and stay out until the two beeps."


def main():
    prev_run, prev_phase, prev_done, announced = None, None, None, None
    while True:
        try:
            d = json.load(urllib.request.urlopen(URL, timeout=2))
        except OSError:
            time.sleep(1)
            continue
        run, phase, done, nxt = d.get("running"), d.get("phase"), d.get("done"), d.get("next")
        if run and (prev_run is None or run.get("trial") != prev_run.get("trial")):
            say(countdown_line(run) if phase == "lead" else f"Trial {run['trial']} recording.")
        elif run and phase == "recording" and prev_phase == "lead":
            say("Walk in now." if is_person(run) else "Stay out.")
        elif not run and prev_run:
            if prev_done is not None and done > prev_done:
                extra = "" if is_person(prev_run) else f" Pick up the {prev_run['target']}."
                say(f"Saved.{extra} " + (setup_line(nxt) if nxt else "All trials done!"))
            else:
                say(f"Trial {prev_run['trial']} cancelled. " + (setup_line(nxt) if nxt else ""))
            announced = nxt and nxt.get("trial")
        elif not run and nxt and announced != nxt.get("trial"):
            say(setup_line(nxt))
            announced = nxt.get("trial")
        prev_run, prev_phase, prev_done = run, phase, done
        time.sleep(0.25)


if __name__ == "__main__":
    main()
