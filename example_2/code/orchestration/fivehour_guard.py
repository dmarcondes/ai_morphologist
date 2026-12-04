#!/usr/bin/env python3
"""Organiser: freeze the whole lab unit (an account that reports only the seven-day window: that window, same rule) (cgroup freeze: nothing is killed) when the five-hour utilisation reaches LIMIT,
and thaw it two minutes after that five-hour window resets. It never thaws if the weekly utilisation is at or above
WEEKLY (the weekly guard's pause belongs to the author) or if <STATE>/HOLD exists (a pause by the organiser).
Reads the rate_limit_event lines the lab's own CLI writes to its transcripts (no credentials used). The lab is not told.
Usage: fivehour_guard.py <LIMIT e.g. 0.90> <WEEKLY e.g. 0.50> <UNIT> <STATE_DIR> <RESULTS_DIR>"""
import glob, json, os, subprocess, sys, time
LIMIT, WEEKLY, UNIT, ST, REPO = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
UNITS = UNIT.split(",")  # units frozen and thawed together; the first one is checked
UNIT = UNITS[0]
def now(): return time.strftime("%Y-%m-%dT%H:%M:%S%z")
def glog(m): open(os.path.join(ST, "fivehour_guard.log"), "a").write(f"{now()} {m}\n")
def runlog(m):
    os.makedirs(os.path.join(REPO, "logs"), exist_ok=True)
    open(os.path.join(REPO, "logs", "run.log"), "a").write(f"{now()} | organiser | {m}\n")
def latest():
    """The current five-hour window's utilisation: over the last rate-limit event of every recent transcript,
    the window that resets last, and the highest utilisation seen in it."""
    recs = []
    for f in sorted(glob.glob(os.path.join(ST, "director_*.jsonl")) + glob.glob(os.path.join(ST, "review_*.jsonl")) + glob.glob(os.path.join(ST, "writer_*.jsonl")) + glob.glob(os.path.join(ST, "wreview_*.jsonl")), key=os.path.getmtime)[-8:]:
        with open(f, "rb") as h:
            h.seek(0, 2); h.seek(max(0, h.tell() - 3_000_000)); lines = h.read().decode("utf-8", "replace").splitlines()
        for line in reversed(lines):
            if '"rate_limit_event"' not in line: continue
            try: w = json.loads(line)["rate_limit_info"].get("unifiedWindows") or {}
            except Exception: continue
            if "five_hour" in w:
                recs.append((int(w["five_hour"]["resetsAt"]), float(w["five_hour"]["utilization"]), float((w.get("seven_day") or {}).get("utilization", 0))))
            elif "seven_day" in w:   # an account that reports only the weekly window: guard that window the same way
                recs.append((int(w["seven_day"]["resetsAt"]), float(w["seven_day"]["utilization"]), 0.0))
            break
    if not recs: return None
    r = max(x[0] for x in recs); cur = [x for x in recs if x[0] == r]
    return (time.time(), max(x[1] for x in cur), r, max(x[2] for x in cur))
def state(): return subprocess.run(["systemctl", "--user", "show", UNIT, "-p", "FreezerState", "--value"], capture_output=True, text=True).stdout.strip()
glog(f"guard started: freeze {UNIT} at five-hour {LIMIT:.2f}, thaw after the window resets (never if weekly >= {WEEKLY:.2f} or HOLD exists)")
FB = os.path.join(ST, "guard_frozen_by_me.json")
frozen_by_me = json.load(open(FB)) if os.path.exists(FB) else None   # resetsAt of the window in which this guard froze the units (kept on disk)
def keep(v):
    json.dump(v, open(FB, "w"))
    return v
while True:
    try:
        w = latest(); st = state()
        if w:
            _, u, reset, wk = w
            if st == "running" and u >= LIMIT and time.time() < reset:
                [subprocess.run(["systemctl", "--user", "freeze", x]) for x in UNITS]; frozen_by_me = keep(reset)
                glog(f"FROZE at five-hour {u:.2f}; window resets {time.strftime('%H:%M', time.localtime(reset))}")
                runlog(f"five-hour utilisation {u:.2f} >= {LIMIT:.2f}: lab paused until the window resets at {time.strftime('%Y-%m-%d %H:%M', time.localtime(reset))}")
            elif st == "frozen" and frozen_by_me and time.time() > frozen_by_me + 120:
                if wk >= WEEKLY: glog(f"window reset but weekly {wk:.2f} >= {WEEKLY:.2f}: stays frozen (author's decision)"); frozen_by_me = keep(None)
                elif os.path.exists(os.path.join(ST, "HOLD")): glog("window reset but HOLD exists: stays frozen"); frozen_by_me = keep(None)
                else:
                    runlog("five-hour window reset: lab resumed"); [subprocess.run(["systemctl", "--user", "thaw", x]) for x in UNITS]
                    glog("THAWED after window reset"); frozen_by_me = keep(None)
    except Exception as e:
        glog(f"error {e!r}")
    time.sleep(30)
