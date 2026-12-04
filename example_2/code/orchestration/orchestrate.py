#!/usr/bin/env python3
"""Organiser of a run of the agentic mathematical morphology lab: lab rounds with four isolated reviewers, then
the independent writer and the writer's reviewer, then the writer's test section.

Per round r:
  work      the director works (first start with LAB_PROMPT.md, later resumed) until it ends its session with
            reports/FINAL_REPORT.md and operators/final/ written after the round began
  archive   results/round_r: the report and a frozen copy of the operator and of tools/library/ (hashes recorded)
  operator_run  the organiser runs the frozen operator once on the 217 frames, as the
            test will (operator_run.py), and puts its outputs and its errors per frame in the lab's organiser_runs/round_r/ for the reviewers; from
            round 2, with what changed since the previous round (run_compare.py)
  review    reviewers M, E, P, S in parallel, each in its own sandbox: the lab read-only, and only its own private
            copies of reports/ and reviews/ writable, so no reviewer can read another's review of the round; when all
            four have delivered, the orchestrator copies their files into the lab and records their hashes
  rebuttal  the director writes reports/RESPONSE_r.md
  reply     the same reviewer sessions, isolated the same way, write reports/REVIEW_X_r_reply1.md
  gate      the author decides: <state>/GO_round_<r+1> (next round) or <state>/GO_writer (end of the lab);
            after max_rounds only GO_writer is accepted
Writer:
  writer           the writer (fresh session, own sandbox: PROBLEM.md, the lab and the data read-only, only writer/
                   writable) ends its session with writer/REPORT.tex
  writer_operator_run  the organiser runs the writer's operator once on the 217 frames (as for the rounds) and says what
                   changed from the lab's final operator, in organiser_run/ (read-only for the writer and its reviewer)
  writer_review    the writer's reviewer (fresh session; lab and writer read-only, only writer_review/ writable)
                   writes writer_review/REVIEW.md
  writer_response  the writer answers (writer/RESPONSE.md) and delivers its final version; report and operator hashed
  test_gate        the organiser runs the sealed test on every round's operator, the lab's final and the writer's, puts
                   the results in writer/test/ and creates <state>/TEST_READY (author's order)
  writer_test      the writer adds the test section; done
A step is delivered only when its file is new AND the session that wrote it ended successfully. Nothing goes on with a
deliverable missing. A session that ends successfully twice without delivering is not resumed again: the orchestrator
waits for the author (<state>/ACCEPT_<step> takes what exists, <state>/RETRY_<step> tries again).
The prompts are frozen into <state>/prompts/ at the first start and verified by hash at every start.
Fable-cap gates: a phase (work, reviews, rebuttal, replies, each writer step) starts only if the weekly Fable cap
(seven_day_overage_included, read from the Fable sessions' own transcripts) is at or below its gate in config
fable_cap_gates; otherwise the orchestrator waits for the weekly reset. A phase that has started is not gated again.
At the end of each step (phase or round changed), and at a STOP, results/ is committed to the local git repository
(config git_commit, git_dir; never pushed). Every action is appended to results/logs/run.log; the lab, the writer's folders, transcripts and logs are synced into
results/. At every sync and every 10 min during sessions, any helper transcript on a model other than the helpers' is
logged as an ALERT. <state>/STOP stops the orchestrator between steps.

Usage: orchestrate.py <config.json>"""
import glob, gzip, hashlib, json, os, shutil, subprocess, sys, time, uuid

C = json.load(open(sys.argv[1]))
LAB, W, ST, REPO = C["lab"], C["writer_root"], C["state"], C["repo"]
RES, PR = C.get("results_dir") or os.path.join(REPO, "results"), os.path.join(ST, "prompts")
SH, EFF, MAXR = C["lab_shell"], C.get("effort", "high"), C.get("max_rounds", 3)
HELPER_MODEL = C.get("helper_model", "claude-opus-5-5")
PAUSE, POLL, BREATH = C.get("pause_s", 1800), C.get("poll_s", 60), C.get("breath_s", 20)   # shortened only in dry runs
CAPS = {**{"work": 0.85, "review": 0.82, "rebuttal": 0.93, "reply": 0.93, "writer": 0.70, "writer_review": 0.90,
           "writer_response": 0.90, "writer_test": 0.95}, **C.get("fable_cap_gates", {})}   # a partial setting keeps the other gates
OVERALL_WRITER = C.get("overall_gate_writer", 0.80)   # the writer also needs the overall weekly limit at or below this
DIS = ["--disallowedTools", "Artifact", "ArtifactComments", "ArtifactData", "DesignSync", "PushNotification",
       "RemoteTrigger", "CronCreate", "CronDelete", "CronList", "ListAgents", "Skill"]
COMMON = ["--dangerously-skip-permissions", "--output-format", "stream-json", "--verbose", "--strict-mcp-config"] + DIS
PROMPT_FILE = {"M": "REVIEWER_M_E.md", "E": "REVIEWER_M_E.md", "P": "REVIEWER_P.md", "S": "REVIEWER_S.md"}
ALL = "MEPS"
SF = os.path.join(ST, "orch_state.json")
S = json.load(open(SF)) if os.path.exists(SF) else {"round": 1, "phase": "work", "started": False, "director_sid": str(uuid.uuid4()),
                                                     "next_msg": None, "reviewers": {}, "rev_last": {}}
S.setdefault("rev_last", {})

def save(): json.dump(S, open(SF + ".tmp", "w"), indent=1); os.replace(SF + ".tmp", SF)
def now(): return time.strftime("%Y-%m-%dT%H:%M:%S%z")
def sha_file(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def sha_dir(d):
    h = hashlib.sha256()
    for root, dirs, files in os.walk(d):
        dirs[:] = sorted(x for x in dirs if x != "__pycache__")
        for f in sorted(files):
            p = os.path.join(root, f)
            if f.endswith(".pyc") or os.path.islink(p): continue
            h.update(os.path.relpath(p, d).encode()); h.update(b"\0"); h.update(open(p, "rb").read()); h.update(b"\0")
    return h.hexdigest()
def copytree(a, b): shutil.copytree(a, b, dirs_exist_ok=True, symlinks=True, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
def newer(p, t): return os.path.isfile(p) and os.path.getmtime(p) > t
def rm_hard(d):
    """Remove a folder even if something in it was left without permissions; links are not followed."""
    if os.path.isdir(d) and not os.path.islink(d):
        os.chmod(d, 0o700)
        for a, ds, _ in os.walk(d):
            for y in ds:
                if not os.path.islink(os.path.join(a, y)):
                    try: os.chmod(os.path.join(a, y), 0o700)
                    except OSError: pass
    shutil.rmtree(d, ignore_errors=True)

def runlog(line):
    os.makedirs(os.path.join(RES, "logs"), exist_ok=True)
    with open(os.path.join(RES, "logs", "run.log"), "a") as f: f.write(f"{now()} | {S['phase']} | round {S['round']} | {line}\n")

# ---------------------------------------------------------------- audits (run at every sync)
AUD = {}
def audits():
    for f in glob.glob(os.path.join(ST, "ovl*", "projects", "**", "*.jsonl"), recursive=True):   # helpers started remotely
        sz = os.path.getsize(f)
        if AUD.get(("remote", f)) == sz: continue
        AUD[("remote", f)] = sz
        if AUD.get(("remote_hit", f)): continue
        try:
            if '"isolation":"remote"' in open(f, errors="replace").read():
                AUD[("remote_hit", f)] = True; runlog(f"ALERT: a helper was started with remote isolation in {os.path.relpath(f, ST)}")
        except Exception: pass
    for f in glob.glob(os.path.join(ST, "ovl*", "projects", "*", "*.jsonl")):   # the agents' own model
        o = os.path.relpath(f, ST).split(os.sep)[0]
        want = {"ovl": C["director_model"], "ovl_writer": C["writer_model"], "ovl_wreview": C["writer_reviewer_model"]}.get(o) or (RVM.get(o[-1]) if o.startswith("ovl_review_") else None)
        sz = os.path.getsize(f)
        if not want or AUD.get(("main", f), (0, set()))[0] == sz: continue
        seen = AUD.get(("main", f), (0, set()))[1]
        try:
            for line in open(f, errors="replace"):
                if '"type":"assistant"' not in line: continue
                m = (json.loads(line).get("message") or {}).get("model")
                if m and m != want and not m.startswith("<") and m not in seen: seen.add(m); runlog(f"ALERT: session {os.path.relpath(f, ST)} ran on {m}, not {want}")
        except Exception: pass
        AUD[("main", f)] = (sz, seen)
    for f in glob.glob(os.path.join(ST, "ovl*", "projects", "**", "subagents", "*.jsonl"), recursive=True):   # helpers' model
        sz = os.path.getsize(f)
        if AUD.get(f, (0, set()))[0] == sz: continue
        seen = AUD.get(f, (0, set()))[1]
        try:
            for line in open(f, errors="replace"):
                if '"type":"assistant"' not in line: continue
                m = (json.loads(line).get("message") or {}).get("model")
                if m and m != HELPER_MODEL and not m.startswith("<") and m not in seen:
                    seen.add(m); runlog(f"ALERT: helper transcript {os.path.relpath(f, ST)} ran on {m}, not {HELPER_MODEL}")
        except Exception: pass
        AUD[f] = (sz, seen)

def disk_check():
    free = shutil.disk_usage(LAB).free / 2**30
    if free < 5 and not os.path.exists(os.path.join(ST, "STOP")):
        open(os.path.join(ST, "STOP"), "w").write(f"disk: {free:.1f} GB free\n"); runlog(f"ALERT: only {free:.1f} GB of disk free: STOP written")
    elif free < 15 and time.time() - AUD.get("_disk", 0) > 3600:
        AUD["_disk"] = time.time(); runlog(f"ALERT: only {free:.1f} GB of disk free")

def gz(src, dst):
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(src, "rb") as a, gzip.open(dst, "wb") as b: shutil.copyfileobj(a, b)

def sync():
    """The lab (no frame data, no large arrays or caches), the writer's folders, every transcript and the logs, into results/."""
    ex = ["--exclude", "data/", "--exclude", "tools/library/", "--exclude", "__pycache__/", "--exclude", "*.pyc", "--exclude", "*.npy",
          "--exclude", "*.npz", "--exclude", "cache/", "--exclude", "*.sock", "--exclude", "*.pkl"]   # *.pkl: grain caches
    subprocess.run(["rsync", "-a"] + ex + [LAB + "/", os.path.join(RES, "lab") + "/"], check=False)
    for d in ("writer", "writer_review"):
        if os.path.isdir(os.path.join(W, d)): subprocess.run(["rsync", "-a"] + ex + [os.path.join(W, d) + "/", os.path.join(RES, d) + "/"], check=False)
    for f in glob.glob(os.path.join(ST, "*.jsonl")):
        if not os.path.basename(f).startswith("fetch_log"): gz(f, os.path.join(RES, "transcripts", os.path.basename(f) + ".gz"))
    for f in glob.glob(os.path.join(ST, "ovl*", "projects", "**", "*.jsonl"), recursive=True):   # every session, helpers included
        gz(f, os.path.join(RES, "transcripts", "sessions", os.path.relpath(f, ST) + ".gz"))
    for f in ["fetch_log.jsonl", "fivehour_guard.log", "director.err", "review.err", "writer.err", "proxy.log", "prompts.sha256", "scheduled_launch.log"]:
        p = os.path.join(ST, f)
        if os.path.exists(p): os.makedirs(os.path.join(RES, "logs"), exist_ok=True); shutil.copy(p, os.path.join(RES, "logs", f))
    try: audits()
    except Exception as e: runlog(f"audit error {e!r}")
    disk_check()

def log(action):
    runlog(action); sync()

def commit(msg):
    """Commit results/ (the lab's synced state, transcripts, logs) in the local git repository (config git_dir); never pushed."""
    if not (C.get("git_commit") and os.path.isdir(os.path.join(C.get("git_dir", ""), ".git"))): return
    sync(); lk = ["flock", os.path.join(ST, "git.lock")]; gd = C["git_dir"]
    subprocess.run(lk + ["git", "-C", gd, "add", "-A", RES], check=False, capture_output=True)
    q = subprocess.run(lk + ["git", "-C", gd, "commit", "-q", "-m", msg[:200]], check=False, capture_output=True, text=True)
    if q.returncode == 0: runlog(f"committed: {msg[:120]}")
    elif "nothing to commit" not in (q.stdout + q.stderr): runlog(f"ALERT: git commit failed: {(q.stdout + q.stderr)[-300:]!r}")

def commit_step():
    """At the end of each step (the phase or the round changed): one commit of the state reached."""
    step = [S["round"], S["phase"]]; last = S.get("committed_step")
    if last == step: return
    commit(f"round {last[0]} {last[1]} ended; next: round {step[0]} {step[1]}" if last else f"orchestrator started at round {step[0]} {step[1]}")
    S["committed_step"] = step; save()

def stop_requested():
    if os.path.exists(os.path.join(ST, "STOP")):
        log("STOP file found: orchestrator exits"); commit(f"STOP during round {S['round']} {S['phase']}"); return True
    return False

def wait_proxy():
    p = os.path.join(ST, "proxy", "proxy.sock"); told = False
    while not os.path.exists(p):
        if not told: log("the filtering proxy is not running (no socket): waiting for it"); told = True
        if stop_requested(): sys.exit(0)
        time.sleep(POLL)

def hold(step, why):
    """Wait for the author: ACCEPT_<step> or RETRY_<step> in the state folder. Returns 'accept' or 'retry'."""
    log(f"{why}: waiting for the author (ACCEPT_{step} takes what exists, RETRY_{step} tries again)")
    while True:
        if stop_requested(): sys.exit(0)
        for k in ("ACCEPT", "RETRY"):
            p = os.path.join(ST, f"{k}_{step}")
            if os.path.exists(p):
                os.replace(p, p + ".used_" + time.strftime("%Y%m%d_%H%M%S")); log(f"author's decision: {k}_{step}"); return k.lower()
        time.sleep(POLL)

# ---------------------------------------------------------------- Fable-cap gates
def fable_limits():
    """(Fable cap, its reset, overall weekly, its reset) from the last rate-limit event of the most recent Fable session
    transcript that carries the Fable cap (reviewer E runs on Opus and its lines do not). None if there is none yet."""
    fs = [f for f in glob.glob(os.path.join(ST, "*.jsonl")) if os.path.basename(f).startswith(("director_", "writer_", "wreview_"))
          or (os.path.basename(f).startswith("review_") and os.path.basename(f).split("_")[3:4] != ["E"])]
    for f in sorted(fs, key=os.path.getmtime, reverse=True)[:12]:
        with open(f, "rb") as h:
            h.seek(0, 2); h.seek(max(0, h.tell() - 3_000_000)); lines = h.read().decode("utf-8", "replace").splitlines()
        for line in reversed(lines):
            if '"rate_limit_event"' not in line or "seven_day_overage_included" not in line: continue
            try:
                w = json.loads(line)["rate_limit_info"]["unifiedWindows"]; c, d = w["seven_day_overage_included"], w.get("seven_day") or {}
                return float(c["utilization"]), int(c["resetsAt"]), float(d.get("utilization", 0)), int(d.get("resetsAt", 0))
            except Exception: continue
    return None

def cap_gate(name):
    """Start phase `name` only with the Fable cap at or below its gate (and, for the writer, the overall limit below
    OVERALL_WRITER); else wait for the weekly reset. Passed once per phase and round (a restart does not re-gate it)."""
    key = f"gate_passed_{name}_{S['round']}"
    if name not in CAPS or S.get(key): return
    told = False
    while True:
        lim = fable_limits()
        if lim is None: break
        u, ru, w, rw = lim; t = time.time()
        if t > ru + 120: u = 0.0
        if t > rw + 120: w = 0.0
        if u <= CAPS[name] and (name != "writer" or w <= OVERALL_WRITER): break
        if not told:
            told = True; waits = ([ru] if u > CAPS[name] else []) + ([rw] if name == "writer" and w > OVERALL_WRITER else [])
            log(f"Fable cap at {u:.0%} (gate for {name}: {CAPS[name]:.0%})" + (f", overall weekly {w:.0%} (gate {OVERALL_WRITER:.0%})" if name == "writer" else "")
                + f": {name} waits for the weekly reset at {time.strftime('%Y-%m-%d %H:%M', time.localtime(max(waits)))}"
                + f" (or the author's PASS_GATE_{name}_{S['round']})")
        pg = os.path.join(ST, f"PASS_GATE_{name}_{S['round']}")
        if os.path.exists(pg):
            os.replace(pg, pg + ".used_" + time.strftime("%Y%m%d_%H%M%S")); log(f"author's decision: PASS_GATE_{name}_{S['round']}"); break
        if stop_requested(): sys.exit(0)
        time.sleep(POLL)
    if told: log(f"Fable cap gate for {name} passed")
    S[key] = True; save()

# ---------------------------------------------------------------- the organiser's run of the delivered operator
def organiser_run(name, op_src, lib_src, op_dst, h, dst, res_dir, what, cmp=None):
    """Run a frozen operator once on the 217 frames (operator_run.py, sandboxed, the operator seen at op_dst); then, if cmp =
    (label, earlier operator, earlier library, earlier run) is given, what changed (run_compare.py). The result goes to
    dst (read-only for the agents that read it) and res_dir/organiser_run/. A failure is logged and said in dst's README;
    the run goes on (the agents can run the operator themselves)."""
    here = os.path.dirname(os.path.abspath(__file__)); stage = os.path.join(ST, "organiser_runs", name)
    rm_hard(stage)
    return _organiser_run(name, op_src, lib_src, op_dst, h, dst, res_dir, what, cmp, here, stage)

def _organiser_run(name, op_src, lib_src, op_dst, h, dst, res_dir, what, cmp, here, stage):
    cmd = [sys.executable, os.path.join(here, "operator_run.py"), LAB, stage, "--par", str(C.get("operator_run_par", 3)), "--hash", h,
           "--op-src", op_src, "--op-dst", op_dst, "--what", what] + (["--lib-src", lib_src] if lib_src and os.path.isdir(lib_src) else [])
    if C.get("held_data"): cmd += ["--held", C["held_data"]]   # no held set in this experiment
    if C.get("operator_run_units"): cmd += ["--units"] + C["operator_run_units"]   # dry runs only
    t0 = time.time(); lg = os.path.join(ST, f"organiser_run_{name}.log")
    p = subprocess.Popen(cmd, stdout=open(lg, "w"), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL); last = time.time()
    while p.poll() is None:   # STOP and the disk are watched during the run
        time.sleep(5)
        if os.path.exists(os.path.join(ST, "STOP")):
            p.terminate()
            try: p.wait(60)
            except subprocess.TimeoutExpired: p.kill(); p.wait()
            log(f"STOP file found during the organiser's run of {name}: run stopped, orchestrator exits (it runs again at the next start)"); sys.exit(0)
        if time.time() - last > 600: last = time.time(); disk_check()
    txt = open(lg, errors="replace").read()
    if sha_dir(op_src) != h: runlog(f"ALERT: the frozen operator {name} changed during the organiser's run")
    ok = p.returncode == 0 and os.path.isfile(os.path.join(stage, "summary.json"))
    hd = os.path.join(stage, "held")   # of the held run, only its three result files may ever leave the organiser's side
    if os.path.isdir(hd):
        for f in os.listdir(hd):
            if f not in ("README.md", "summary.json", "errors_by_frame.csv"): rm_hard(os.path.join(hd, f))
        if not os.path.isfile(os.path.join(hd, "summary.json")): rm_hard(hd)
    if not ok:
        os.makedirs(stage, exist_ok=True); open(os.path.join(stage, "README.md"), "w").write(
            f"# The organiser's run of the delivered operator\n\nThe organiser's run of {what} failed (exit {p.returncode}); "
            "what it completed is here, and nothing of the held frames but their errors, if it reached them. "
            "Run the operator yourself where you need it.\n")
        runlog(f"ALERT: the organiser's run of {name} failed (exit {p.returncode}): {txt[-500:]!r}")
    note = ""
    if cmp:
        label, pop, plib, prun = cmp
        q = subprocess.run([sys.executable, os.path.join(here, "run_compare.py"), label, pop, op_src, plib or "-", lib_src or "-", prun or "-", stage, stage],
                           capture_output=True, text=True)
        note = f"; CHANGES_FROM_{label}.md written" if q.returncode == 0 else f"; comparison with {label} failed"
        if q.returncode: runlog(f"ALERT: run_compare.py failed for {name}: {q.stderr[-500:]!r}")
    for q in (os.path.dirname(dst), dst):   # never through a link, never over a file: whatever is there is moved aside
        if os.path.islink(q) or (os.path.lexists(q) and not os.path.isdir(q)):
            os.rename(q, f"{q}.moved_by_the_organiser_{int(time.time())}"); runlog(f"ALERT: {q} was a link or a file, not a folder: moved aside")
    rd = os.path.join(res_dir, "organiser_run"); os.makedirs(os.path.dirname(dst), exist_ok=True)
    for b in (dst, rd):   # only the results, never the run's scratch folder; nothing kept of an earlier attempt
        shutil.rmtree(b, ignore_errors=True)
        shutil.copytree(stage, b, symlinks=True, ignore=shutil.ignore_patterns("_raw", "__pycache__", "*.pyc"))
    json.dump({"operator_sha256_dir": h, "results_sha256_dir": sha_dir(stage), "seconds": int(time.time() - t0), "ok": ok},
              open(os.path.join(res_dir, "organiser_run.json"), "w"), indent=1)
    if not ok: return "FAILED (README in its folder says so)" + note
    sm = json.load(open(os.path.join(stage, "summary.json")))
    hp = os.path.join(stage, "held", "summary.json")
    hs = json.load(open(hp)).get("errors (three kinds, never added together)") if os.path.isfile(hp) else None
    return (f"done in {int(time.time() - t0)} s: {json.dumps(sm['errors (three kinds, never added together)'])}; crashes {sm['crashes']}"
            + (f"; held frames: {json.dumps(hs)}" if hs else "") + note)

def round_run(r):
    fz = lambda n: os.path.join(ST, "frozen", n)
    cmp = (f"round_{r - 1}", fz(f"round_{r - 1}"), fz(f"round_{r - 1}_library"), os.path.join(RES, f"round_{r - 1}", "organiser_run")) if r > 1 else None
    return organiser_run(f"round_{r}", fz(f"round_{r}"), fz(f"round_{r}_library"), os.path.join(LAB, "operators", "final"), S["final_hash"],
                         os.path.join(LAB, "organiser_runs", f"round_{r}"), os.path.join(RES, f"round_{r}"), "the lab's `operators/final/`", cmp)

def writer_run():
    op = os.path.join(W, "writer", "operator"); fr = os.path.join(ST, "frozen", "writer_first"); dst = os.path.join(W, "organiser_run")
    if not os.path.isfile(os.path.join(op, "operator.py")):
        shutil.rmtree(dst, ignore_errors=True); os.makedirs(dst)
        open(os.path.join(dst, "README.md"), "w").write("# The organiser's run of the writer's operator\n\nThere was no `writer/operator/operator.py` when the writer delivered; nothing was run.\n")
        return "no writer/operator/operator.py: nothing run"
    shutil.rmtree(fr, ignore_errors=True); h = freeze_operator(op, "writer_first")
    lf = os.path.join(ST, "frozen", "lab_final"); last = S["round"]
    if sha_dir(lf) == S.get("final_hash"): prun = os.path.join(RES, f"round_{last}", "organiser_run")   # the lab's final = the last round's operator
    else:   # changed after the last round's delivery: it has no organiser's run yet
        runlog("the lab's final operator differs from the last round's delivery: the organiser runs it too")
        runlog("organiser's run of the lab's final operator: " + organiser_run("lab_final", lf, os.path.join(ST, "frozen", "lab_final_library"), os.path.join(LAB, "operators", "final"),
               sha_dir(lf), os.path.join(LAB, "organiser_runs", "lab_final"), os.path.join(RES, "lab_final"), "the lab's final `operators/final/`"))
        prun = os.path.join(RES, "lab_final", "organiser_run")
    return organiser_run("writer_first", fr, os.path.join(ST, "frozen", "lab_final_library"), op, h, dst, os.path.join(RES, "writer_first"),
                         "the writer's `writer/operator/`", ("lab_final", lf, os.path.join(ST, "frozen", "lab_final_library"), prun))

# ---------------------------------------------------------------- prompts, frozen at the first start
def freeze_prompts():
    hp = os.path.join(ST, "prompts.sha256")
    if not os.path.isdir(PR):
        shutil.copytree(os.path.join(REPO, "prompts"), PR)
        with open(hp, "w") as f:
            for p in sorted(os.listdir(PR)): f.write(f"{sha_file(os.path.join(PR, p))}  prompts/{p}\n"); os.chmod(os.path.join(PR, p), 0o444)
    bad = [l.split()[1] for l in open(hp) if sha_file(os.path.join(ST, l.split()[1])) != l.split()[0]]
    for a, b in (("LAB_PROMPT.md", "LAB_PROMPT.md"), ("PROBLEM.md", "PROBLEM.md"), ("TOOLS_README.md", "tools/README.md")):
        if sha_file(os.path.join(PR, a)) != sha_file(os.path.join(LAB, b)): bad.append(f"lab copy {b} differs from prompts/{a}")
    if bad: runlog(f"refusing to run: frozen prompts or the lab's copies changed: {bad}"); sys.exit(1)

freeze_prompts()
MSG = json.load(open(os.path.join(PR, "ORGANISER_MESSAGES.json")))
WMSG = json.load(open(os.path.join(PR, "WRITER_MESSAGES.json")))
RV = json.load(open(os.path.join(PR, "REVIEWER_PARTS.json")))
RVM = {**RV["models"], **C.get("reviewer_models", {})}   # the config may override the models

def session_ok(out):
    """The session written to `out` ended with a successful result."""
    if not out or not os.path.exists(out): return False
    res = []
    for l in open(out, errors="replace"):
        if '"type":"result"' in l:
            try: res.append(json.loads(l))
            except Exception: pass
    return bool(res) and not res[-1].get("is_error") and res[-1].get("subtype") == "success"

def watch(procs):
    """Wait for {key: (Popen, out, t0)}; every 10 min during long sessions the audits run (helpers' model).
    Returns {key: (exit code, seconds)}."""
    last_audit, res = time.time(), {}
    while len(res) < len(procs):
        for k, (p, out, t0) in procs.items():
            if k in res: continue
            if p.poll() is not None: res[k] = (p.returncode, int(time.time() - t0))
        if time.time() - last_audit > 600:
            last_audit = time.time()
            for k, (p, out, t0) in procs.items():
                if k not in res and os.path.exists(out) and time.time() - os.path.getmtime(out) > 3 * 3600 and not AUD.get(("stale", out)):
                    AUD[("stale", out)] = True
                    runlog(f"ALERT: session {os.path.basename(out)} has written nothing for 3 hours (a background command that never ends? or the lab is paused)")
            try: audits(); disk_check()
            except Exception as e: runlog(f"audit error {e!r}")
        time.sleep(2)
    return res

def run(src, cmd, out, err, env_extra, wait=True, binds=()):
    env = dict(os.environ, **env_extra)
    if binds:
        bf = out[:-6] + ".binds"; open(bf, "w").write("\0".join(binds) + "\0"); env["SBX_BINDS_FILE"] = bf
    p = subprocess.Popen([SH, src, ST, "--"] + cmd, stdout=open(out, "w"), stderr=open(os.path.join(ST, err), "a"),
                         stdin=subprocess.DEVNULL, env=env)
    return watch({0: (p, out, time.time())})[0][0] if wait else (p, out, time.time())

def stamp(prefix): return os.path.join(ST, f"{prefix}_{time.strftime('%Y%m%d_%H%M%S')}.jsonl")
def has_session(ovl, sid): return bool(glob.glob(os.path.join(ST, ovl, "projects", "*", sid + ".jsonl")))

def attempt(call, first_msg, later_msg, done, what, step):
    """Run `call(msg)` (-> duration, ok) until `done()`. Quick failures (quota window?): 30 min pause after three.
    Two successful sessions without delivery: hold for the author. Returns 'done' or 'accepted'."""
    quick = idle = slow = 0; msg = first_msg
    while not done():
        if stop_requested(): sys.exit(0)
        wait_proxy()
        dt, ok = call(msg)
        log(f"{what} session ended after {int(dt)} s ({'successful' if ok else 'not successful'})")
        if done(): break
        if ok:
            msg = later_msg; quick = slow = 0; idle += 1
            if idle >= 2:
                if hold(step, f"{what} ended its session successfully twice without delivering") == "accept": return "accepted"
                idle = 0
        else:
            quick = quick + 1 if dt < 120 else 0
            slow = slow + 1 if dt >= 120 else 0
            if quick >= 3: log("three quick failures in a row (quota window?): waiting 30 min"); time.sleep(PAUSE); quick = 0
            if slow >= 3:
                if hold(step + "_FAILURES", f"{what} ended in error three times in a row after long sessions") == "accept": return "accepted"
                slow = 0
        time.sleep(BREATH)
    return "done"

# ---------------------------------------------------------------- director
def director(prompt):
    exists = has_session("ovl", S["director_sid"])
    sid = ["--resume", S["director_sid"]] if exists else ["--session-id", S["director_sid"]]
    if not exists: prompt = open(os.path.join(PR, "LAB_PROMPT.md")).read()   # the first session never started
    out = stamp("director"); S["director_last"] = out; save(); t0 = time.time()
    run(LAB, ["claude", "-p", prompt] + sid + ["--model", C["director_model"], "--effort", EFF] + COMMON, out, "director.err", {"SBX_MODE": "director"},
        binds=[x for rel in instr_files(os.path.join(LAB, "reviews")) for x in ("--ro-bind", empty_file(), os.path.join(LAB, "reviews", rel))])
    ok = session_ok(out)
    if ok and S.get("next_msg") and prompt == S["next_msg"]: S["next_msg"] = None; save()   # cleared only once delivered
    return time.time() - t0, ok

def delivered(since):
    rep = os.path.join(LAB, "reports", "FINAL_REPORT.md"); op = os.path.join(LAB, "operators", "final", "operator.py")
    return newer(rep, since) and os.path.isfile(op) and session_ok(S.get("director_last"))

def empty_file():
    e = os.path.join(ST, "empty_mask")
    if not os.path.exists(e): open(e, "w").close(); os.chmod(e, 0o444)
    return e

INSTR = ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md")
def instr_files(root):
    """Regular files Claude Code may load as instructions, relative to root: CLAUDE.md, CLAUDE.local.md, AGENTS.md anywhere, and
    every file under a .claude/ folder below the top level. A symbolic link is replaced by its target when that is a regular
    file inside root; a link that dangles or leaves root, and a linked .claude folder, cannot be masked and is logged."""
    out, skipped, rr = set(), [], os.path.realpath(root)
    for a, ds, fs in os.walk(root):
        rel_dir = os.path.relpath(a, root)
        in_claude = ".claude" in rel_dir.split(os.sep) and rel_dir != ".claude"
        skipped += [os.path.relpath(os.path.join(a, d), root) for d in ds if os.path.islink(os.path.join(a, d)) and (d == ".claude" or in_claude)]
        for f in fs:
            p = os.path.join(a, f)
            if not (f in INSTR or in_claude): continue
            if os.path.islink(p):
                t = os.path.realpath(p)
                if os.path.isfile(t) and t.startswith(rr + os.sep): out.add(os.path.relpath(t, rr))
                else: skipped.append(os.path.relpath(p, root))
            elif os.path.isfile(p): out.add(os.path.relpath(p, root))
    if skipped and AUD.get(("links", root)) != sorted(skipped):
        AUD[("links", root)] = sorted(skipped); runlog(f"ALERT: instruction-file links that cannot be masked under {root}: {sorted(skipped)[:10]}")
    return sorted(out)

def masks(*seen_roots):
    """Bind an empty read-only file over every instruction file the lab contains, at each path where it is seen, so that
    nothing written by the director is loaded as instructions by a reviewer, the writer or the writer's reviewer."""
    out = []
    for rel in instr_files(LAB):
        for root in seen_roots: out += ["--ro-bind", empty_file(), os.path.join(root, rel)]
    return out

# ---------------------------------------------------------------- reviewers (isolated)
def priv(r, X, phase): return os.path.join(ST, "review_private", f"round_{r}", X, phase)
def review_name(X, r, phase): return f"REVIEW_{X}_{r}.md" if phase == "first" else f"REVIEW_{X}_{r}_reply1.md"
def review_done(r, X, phase):
    return os.path.isfile(os.path.join(priv(r, X, phase), "reports", review_name(X, r, phase))) and session_ok(S["rev_last"].get(f"{r}{X}{phase}"))
def active(r, phase):
    """Reviewers expected in this phase: all four in the first; in the reply, those whose first review is in the lab."""
    return ALL if phase == "first" else "".join(X for X in ALL if os.path.isfile(os.path.join(LAB, "reports", review_name(X, r, "first"))))
def review_missing(r, phase): return "".join(X for X in active(r, phase) if not review_done(r, X, phase))

def reviewers(r, phase, only):
    procs = {}
    os.makedirs(os.path.join(LAB, "reviews"), exist_ok=True)
    for X in only:   # first every private copy, then the launches: an error while copying starts nobody
        pv = priv(r, X, phase)
        if not os.path.isdir(pv):   # first launch of this reviewer in this phase: its private copies, built aside, renamed last
            tmp = pv + ".building"; shutil.rmtree(tmp, ignore_errors=True)
            copytree(os.path.join(LAB, "reports"), os.path.join(tmp, "reports")); copytree(os.path.join(LAB, "reviews"), os.path.join(tmp, "reviews"))
            snap = {os.path.relpath(os.path.join(a, f), os.path.join(tmp, "reviews")): sha_file(os.path.join(a, f))
                    for a, _, fs in os.walk(os.path.join(tmp, "reviews")) for f in fs if os.path.isfile(os.path.join(a, f)) and not os.path.islink(os.path.join(a, f))}
            json.dump(snap, open(os.path.join(tmp, ".reviews_snapshot.json"), "w")); os.replace(tmp, pv)
    for X in only:
        pv = priv(r, X, phase)
        key = f"{r}{X}"; sid = S["reviewers"].get(key) or str(uuid.uuid4()); S["reviewers"][key] = sid; save()
        exists = has_session(f"ovl_review_{key}", sid)
        if phase == "first":
            if exists: cmd = ["claude", "-p", MSG["resume"], "--resume", sid]
            else:
                b = open(os.path.join(PR, PROMPT_FILE[X])).read()
                prev = "" if r == 1 else RV["prev"][X].replace("{P}", str(r - 1))
                b = b.replace("{X}", X).replace("{R}", str(r)).replace("{MANDATE}", RV["mandate"].get(X, "")).replace("{PREV}", prev)
                cmd = ["claude", "-p", b, "--session-id", sid]
        else:
            if not exists: log(f"reviewer {X} has no first-phase session to resume for its reply"); continue
            cmd = ["claude", "-p", RV["reply"].replace("{X}", X).replace("{R}", str(r)), "--resume", sid]
        cmd += ["--model", RVM[X], "--effort", RV.get("effort", EFF)] + COMMON
        binds = ["--bind", f"{pv}/reports", f"{LAB}/reports", "--bind", f"{pv}/reviews", f"{LAB}/reviews"] + masks(LAB)
        env = {"SBX_MODE": "ro", "SBX_OVL": os.path.join(ST, f"ovl_review_{key}")}
        out = os.path.join(ST, f"review_{r}_{phase}_{X}_{time.strftime('%Y%m%d_%H%M%S')}.jsonl")
        S["rev_last"][f"{r}{X}{phase}"] = out; save()
        procs[X] = run(LAB, cmd, out, "review.err", env, wait=False, binds=binds)
    return watch(procs)

def seal(path):
    S.setdefault("sealed", {})[os.path.relpath(path, LAB)] = sha_file(path); save()

def check_sealed(where):
    bad = [rel for rel, h in S.get("sealed", {}).items() if not (os.path.isfile(os.path.join(LAB, rel)) and sha_file(os.path.join(LAB, rel)) == h)]
    new = [b for b in bad if b not in S.get("sealed_alerts", [])]
    if new:
        S.setdefault("sealed_alerts", []).extend(new); save()
        runlog(f"ALERT ({where}): collected reviews or rebuttals changed in the lab after collection: {new} (originals in results/round_*/)")

def collect(r, phase):
    """After all four have delivered: copy each reviewer's review and its new or changed files in reviews/ into the lab.
    Files of reviews/ are never overwritten: a conflicting file goes to reviews/_from_<X>_<r>_<phase>/."""
    notes = []
    for X in ALL:
        pv = priv(r, X, phase); n = review_name(X, r, phase); p = os.path.join(pv, "reports", n)
        if not os.path.isdir(pv): notes.append(f"{X}: never launched"); continue
        if os.path.isfile(p): shutil.copy(p, os.path.join(LAB, "reports", n)); seal(os.path.join(LAB, "reports", n)); notes.append(f"{n} {sha_file(p)[:12]}")
        else: notes.append(f"{n} MISSING")
        extra = []
        for a, _, fs in os.walk(os.path.join(pv, "reports")):
            for f in fs:
                q = os.path.join(a, f); rel = os.path.relpath(q, os.path.join(pv, "reports")); l = os.path.join(LAB, "reports", rel)
                if rel == n or rel == ".reviews_snapshot.json" or os.path.islink(q) or not os.path.isfile(q): continue
                try:
                    if not (os.path.isfile(l) and sha_file(l) == sha_file(q)): extra.append(rel)
                except OSError: extra.append(rel)
        if extra: notes.append(f"{X} also wrote in reports/ (not copied): {', '.join(sorted(extra))}")
        base = os.path.join(pv, "reviews"); snap = json.load(open(os.path.join(pv, ".reviews_snapshot.json")))
        for a, _, fs in os.walk(base):
            for f in fs:
                q = os.path.join(a, f); rel = os.path.relpath(q, base)
                try:
                    if os.path.islink(q) or not os.path.isfile(q) or snap.get(rel) == sha_file(q): continue
                    dst = os.path.join(LAB, "reviews", rel)
                    if os.path.exists(dst) and not (os.path.isfile(dst) and sha_file(dst) == sha_file(q)):
                        dst = os.path.join(LAB, "reviews", f"_from_{X}_{r}_{phase}", rel); notes.append(f"{X}: reviews/{rel} kept apart (conflict)")
                    os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy2(q, dst)
                except OSError as e: notes.append(f"{X}: reviews/{rel} not copied ({e.__class__.__name__})")
    d = os.path.join(RES, f"round_{r}", "reviews"); os.makedirs(d, exist_ok=True)
    for X in ALL:
        q = os.path.join(LAB, "reports", review_name(X, r, phase))
        if os.path.isfile(q): shutil.copy(q, d)
    return notes

# ---------------------------------------------------------------- writer and its reviewer
def writer_binds(rw):
    b = ["--ro-bind", LAB, f"{W}/lab", "--ro-bind", f"{LAB}/data", f"{W}/data", "--bind", f"{W}/{rw}", f"{W}/{rw}",
         "--ro-bind", LAB, LAB] + masks(f"{W}/lab", LAB)   # the lab also at its own path
    other = "writer" if rw == "writer_review" else "writer_review"   # nothing one of the two wrote is loaded as instructions by the other
    if os.path.isdir(os.path.join(W, other)):
        for rel in instr_files(os.path.join(W, other)): b += ["--ro-bind", empty_file(), os.path.join(W, other, rel)]
    return b

def writer(prompt):
    exists = has_session("ovl_writer", S["writer_sid"])
    sid = ["--resume", S["writer_sid"]] if exists else ["--session-id", S["writer_sid"]]
    if not exists: prompt = open(os.path.join(PR, "WRITER_PROMPT.md")).read()
    out = stamp("writer"); S["writer_last"] = out; save(); t0 = time.time()
    run(W, ["claude", "-p", prompt] + sid + ["--model", C["writer_model"], "--effort", EFF] + COMMON, out, "writer.err",
        {"SBX_MODE": "ro", "SBX_OVL": os.path.join(ST, "ovl_writer")}, binds=writer_binds("writer"))
    return time.time() - t0, session_ok(out)

def writer_reviewer(prompt):
    if "wreview_sid" not in S: S["wreview_sid"] = str(uuid.uuid4()); save()
    exists = has_session("ovl_wreview", S["wreview_sid"])
    sid = ["--resume", S["wreview_sid"]] if exists else ["--session-id", S["wreview_sid"]]
    if not exists: prompt = open(os.path.join(PR, "WRITER_REVIEWER_PROMPT.md")).read()
    out = stamp("wreview"); S["wreview_last"] = out; save(); t0 = time.time()
    run(W, ["claude", "-p", prompt] + sid + ["--model", C["writer_reviewer_model"], "--effort", EFF] + COMMON, out, "writer.err",
        {"SBX_MODE": "ro", "SBX_OVL": os.path.join(ST, "ovl_wreview")}, binds=writer_binds("writer_review"))
    return time.time() - t0, session_ok(out)

def setup_writer_root():
    for d in ("lab", "data", "writer", "writer_review"): os.makedirs(os.path.join(W, d), exist_ok=True)
    p = os.path.join(W, "PROBLEM.md")
    if os.path.exists(p): os.chmod(p, 0o644)
    shutil.copy(os.path.join(PR, "PROBLEM.md"), p); os.chmod(p, 0o444)

def freeze_operator(src, name):
    links = [os.path.relpath(os.path.join(a, f), src) for a, ds, fs in os.walk(src) for f in fs + ds if os.path.islink(os.path.join(a, f))]
    if links: runlog(f"ALERT: {name} contains symbolic links (copied as links, not hashed): {links[:10]}")
    dst = os.path.join(ST, "frozen", name); copytree(src, dst); h = sha_dir(dst)
    if h != sha_dir(src): raise RuntimeError(f"frozen copy {name} differs from its source")
    return h

# ---------------------------------------------------------------- main loop
log(f"orchestrator started (phase {S['phase']}, round {S['round']}); prompts verified")
while True:
  try:
    r = S["round"]
    commit_step()
    if stop_requested(): break
    ph = S["phase"]
    if ph == "work":
        if S.get("work_since") is None: S["work_since"] = time.time(); save()
        if not S["started"]:
            S["started"] = True; S["next_msg"] = None; save(); log("lab started: director's first session with LAB_PROMPT.md")
        if S.get("next_msg"): log("organiser message for the director: continue under the original instructions")
        cap_gate("work")
        res = attempt(director, S.get("next_msg") or MSG["resume"], MSG["resume"], lambda: delivered(S["work_since"]), "director", f"DELIVERY_{r}")
        rep, op = os.path.join(LAB, "reports", "FINAL_REPORT.md"), os.path.join(LAB, "operators", "final", "operator.py")
        if res == "accepted" and not (os.path.isfile(rep) and os.path.isfile(op)):
            log("ACCEPT given but FINAL_REPORT.md or operators/final/operator.py is missing: still waiting"); continue
        S["final_hash"] = sha_dir(os.path.join(LAB, "operators", "final"))
        log(f"director delivered FINAL_REPORT.md and operators/final ({S['final_hash'][:12]}){' (accepted by the author)' if res == 'accepted' else ''}: round {r} work ends")
        S["phase"] = "archive"; save(); continue
    if ph == "archive":
        d = os.path.join(RES, f"round_{r}"); os.makedirs(d, exist_ok=True)
        shutil.copy(os.path.join(LAB, "reports", "FINAL_REPORT.md"), d)
        copytree(os.path.join(LAB, "operators", "final"), os.path.join(d, "final_operator"))
        h = freeze_operator(os.path.join(LAB, "operators", "final"), f"round_{r}")
        lib = os.path.join(LAB, "tools", "library")
        hl = freeze_operator(lib, f"round_{r}_library") if os.path.isdir(lib) else "no tools/library"
        json.dump({"final_operator_sha256_dir": h, "tools_library_sha256_dir": hl, "report_sha256": sha_file(os.path.join(d, "FINAL_REPORT.md")), "archived": now()},
                  open(os.path.join(d, "final_operator.json"), "w"), indent=1)
        log(f"round {r} archived in results/round_{r} (operator {h[:12]}, tools/library {hl[:12]})"); S["phase"] = "operator_run"; save(); continue
    if ph == "operator_run":
        log(f"the organiser runs round {r}'s frozen operator once on the 217 frames (sandboxed, as the test will)")
        log(f"organiser's run of round {r}: {round_run(r)}"); S["phase"] = "review"; save(); continue
    if ph in ("review", "reply"):
        phase = "first" if ph == "review" else "reply"; fails = 0; accepted = S.get(f"accepted_{r}_{phase}", False)
        check_sealed(f"round {r} {phase} start")
        cap_gate("review" if phase == "first" else "reply")
        while not accepted:
            miss = review_missing(r, phase)
            if not miss: break
            if stop_requested(): sys.exit(0)
            wait_proxy()
            log(f"reviewers {'started' if phase == 'first' else 'asked to reply'}: " + ", ".join(f"{X} ({RVM[X]})" for X in miss) + ", isolated, in parallel")
            rc = reviewers(r, phase, miss)
            still = review_missing(r, phase)
            log(f"{phase} sessions ended (exit code, seconds) {rc}; " + (f"still missing: {still}" if still else "all asked delivered"))
            if not still: break
            fails += 1
            if fails >= 6:
                if hold(f"REVIEWS_{r}_{phase}", f"{phase} reviews still missing from {still} after {fails} attempts") == "accept":
                    accepted = True; S[f"accepted_{r}_{phase}"] = True; save(); break
                fails = 0; continue
            if any(not session_ok(S["rev_last"].get(f"{r}{X}{phase}")) for X in still):
                log("waiting 30 min (quota window?) before resuming the missing reviewers"); time.sleep(PAUSE)
            else: time.sleep(BREATH)
        notes = collect(r, phase)
        missing, skipped = review_missing(r, phase), "".join(X for X in ALL if X not in active(r, phase))
        log(f"{phase} reviews collected into the lab" + (f" WITHOUT {missing} (author's ACCEPT)" if missing else "")
            + (f"; {skipped} not asked (no first review)" if skipped else "") + ("" if missing or skipped else " (all four)") + ": " + "; ".join(notes))
        S["phase"] = "rebuttal" if ph == "review" else "gate"; S["rebuttal_since"] = time.time(); save(); continue
    if ph == "rebuttal":
        cap_gate("rebuttal")
        log("reviews sent to the director: rebuttal requested")
        resp = os.path.join(LAB, "reports", f"RESPONSE_{r}.md"); m = MSG["rebuttal"].replace("{R}", str(r))
        res = attempt(director, m, m, lambda: newer(resp, S["rebuttal_since"]) and session_ok(S.get("director_last")), "director (rebuttal)", f"REBUTTAL_{r}")
        if not os.path.isfile(resp): log("no RESPONSE file: still waiting"); continue
        shutil.copy(resp, os.path.join(RES, f"round_{r}")); seal(resp); log(f"rebuttal written: RESPONSE_{r}.md {sha_file(resp)[:12]}")
        S["phase"] = "reply"; save(); continue
    if ph == "gate":
        check_sealed(f"round {r} gate")
        go_next, go_w = os.path.join(ST, f"GO_round_{r + 1}"), os.path.join(ST, "GO_writer")
        if os.path.exists(go_w):
            h = freeze_operator(os.path.join(LAB, "operators", "final"), "lab_final")
            if os.path.isdir(os.path.join(LAB, "tools", "library")): freeze_operator(os.path.join(LAB, "tools", "library"), "lab_final_library")
            json.dump({"lab_final_operator_sha256_dir": h, "frozen": now()}, open(os.path.join(RES, "lab_final_operator.json"), "w"), indent=1)
            log(f"author's decision: the lab ends after round {r} (lab's final operator frozen, {h[:12]}); writer phase begins")
            S["phase"] = "writer"; save(); continue
        if os.path.exists(go_next) and r < MAXR:
            S["round"] = r + 1; S["phase"] = "work"; S["next_msg"] = MSG["continue"].replace("{R}", str(r)); S["work_since"] = None; save()
            log(f"author's go: round {r + 1} begins"); continue
        if not S.get(f"gate_{r}_logged"):
            S[f"gate_{r}_logged"] = True; save()
            log(f"round {r} complete: waiting for the author's decision ({'GO_writer' if r >= MAXR else f'GO_round_{r + 1} or GO_writer'} in the state folder)")
        time.sleep(POLL); continue
    if ph == "writer":
        cap_gate("writer")
        if "writer_sid" not in S:
            setup_writer_root(); S["writer_sid"] = str(uuid.uuid4()); S["writer_since"] = time.time(); save()
            log(f"writer started (fresh session, {C['writer_model']}): lab and data read-only, only writer/ writable")
        rep = os.path.join(W, "writer", "REPORT.tex")
        res = attempt(writer, WMSG["resume"], WMSG["resume"], lambda: newer(rep, S["writer_since"]) and session_ok(S.get("writer_last")), "writer", "WRITER")
        if not os.path.isfile(rep): log("no writer/REPORT.tex: still waiting"); continue
        log(f"writer delivered REPORT.tex {sha_file(rep)[:12]}"); S["phase"] = "writer_operator_run"; save(); continue
    if ph == "writer_operator_run":
        log("the organiser runs the writer's operator once on the 217 frames (sandboxed, as the test will)")
        log(f"organiser's run of the writer's operator: {writer_run()}"); S["phase"] = "writer_review"; S["wreview_since"] = time.time(); save(); continue
    if ph == "writer_review":
        cap_gate("writer_review")
        log(f"writer's reviewer (fresh session, {C['writer_reviewer_model']}): lab and writer read-only, only writer_review/ writable")
        rv = os.path.join(W, "writer_review", "REVIEW.md")
        attempt(writer_reviewer, WMSG["resume"], WMSG["resume"], lambda: newer(rv, S["wreview_since"]) and session_ok(S.get("wreview_last")), "writer's reviewer", "WRITER_REVIEW")
        if not os.path.isfile(rv): log("no writer_review/REVIEW.md: still waiting"); continue
        log(f"writer's review written: REVIEW.md {sha_file(rv)[:12]}"); S["phase"] = "writer_response"; S["wresp_since"] = time.time(); save(); continue
    if ph == "writer_response":
        cap_gate("writer_response")
        resp = os.path.join(W, "writer", "RESPONSE.md")
        attempt(writer, WMSG["review"], WMSG["review"], lambda: newer(resp, S["wresp_since"]) and session_ok(S.get("writer_last")), "writer (response and final version)", "WRITER_RESPONSE")
        rep, op = os.path.join(W, "writer", "REPORT.tex"), os.path.join(W, "writer", "operator")
        d = os.path.join(RES, "writer_final"); os.makedirs(d, exist_ok=True)
        for f in ("REPORT.tex", "RESPONSE.md", "CHANGES.md"):
            if os.path.exists(os.path.join(W, "writer", f)): shutil.copy(os.path.join(W, "writer", f), d)
        hop = None
        if os.path.isdir(op): copytree(op, os.path.join(d, "operator")); hop = freeze_operator(op, "writer")
        shutil.copy(rep, os.path.join(ST, "frozen", "writer_REPORT_before_test.tex"))
        h = {"report_sha256": sha_file(rep), "operator_sha256_dir": hop, "frozen": now()}
        json.dump(h, open(os.path.join(d, "final.json"), "w"), indent=1)
        log(f"writer's final version frozen before the test: report {h['report_sha256'][:12]}, operator {str(hop)[:12]}")
        S["phase"] = "test_gate"; save(); continue
    if ph == "test_gate":
        if os.path.exists(os.path.join(ST, "TEST_READY")):
            log("sealed-test results in writer/test/: writer asked for its test section"); S["phase"] = "writer_test"; S["wtest_since"] = time.time(); save(); continue
        if not S.get("test_gate_logged"):
            S["test_gate_logged"] = True; save()
            log("waiting for the sealed test (author's order): frozen operators in state/frozen/ (round_*, lab_final, writer); results to writer/test/, then TEST_READY")
        time.sleep(POLL); continue
    if ph == "writer_test":
        cap_gate("writer_test")
        rep = os.path.join(W, "writer", "REPORT.tex")
        attempt(writer, WMSG["test"], WMSG["test"], lambda: newer(rep, S["wtest_since"]) and session_ok(S.get("writer_last")), "writer (test section)", "WRITER_TEST")
        shutil.copy(rep, os.path.join(RES, "writer_final", "REPORT_with_test.tex"))
        log(f"writer's test section written: REPORT.tex {sha_file(rep)[:12]}; run complete"); S["phase"] = "done"; save(); continue
    if ph == "done":
        log("nothing left to do: orchestrator exits"); break
  except SystemExit:
    raise
  except Exception as e:
    log(f"orchestrator error {type(e).__name__}: {e}; retrying in 5 min"); time.sleep(PAUSE // 6)
