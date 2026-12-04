#!/usr/bin/env python3
"""Organiser: run a delivered operator once on a set of frames (the lab's 217, or the sealed test's), as the sealed
test will run it, and count its errors as PROBLEM.md counts them, so that the reviewers need not each run it again.

Each frame runs in a fresh process inside its own sandbox (bubblewrap): no network, one thread, the home directory
hidden except the operator and tools/library/ (read-only, where their authors saw them), the frame's two images and its
metadata only (no target file), and a private output folder. At most PAR frames at once. The organiser (outside the
sandbox) then reads the outputs, keeps only the expected ones, and counts at the operator's threshold
(scoring/mines_eval.py): anti-personnel mines not found, anti-tank mines not found, answer points that found no mine;
three kinds, reported separately and never added together.
A frame without a valid answer counts as an empty answer: every mine of the frame not found. So does a frame whose
run took more than 1 minute (wall clock, pauses of the whole run excluded) or more than 4 GB (peak resident memory):
the limits of PROBLEM.md. The operator's process cannot allocate more than 4 GB of data (RLIMIT_DATA, a MemoryError
beyond), and is killed after KILL_S.
--hidden (the held frames): nothing of the run is kept but the errors: no outputs, no printed output of the operator,
no crash message, no time or memory; per frame only the three errors, their counts, and whether it crashed or
exceeded a limit.

Usage: operator_run.py <lab> <out_dir> [--par 3] [--hash <h>] [--op-src <dir>] [--lib-src <dir>] [--op-dst <dir>] [--what <text>]
       [--units id ...] [--data <dir>] (the frames' folders with their targets; default <lab>/data) [--hidden]
       [--held <dir>] (after the run on --data, the same operator on these frames with --hidden, into <out_dir>/held/)
Writes <out_dir>/README.md, summary.json, errors_by_frame.csv, outputs/<id>.npz, logs/<id>.{json,log}."""
import csv, json, math, os, shutil, subprocess, sys, time, zipfile

IMS = ("rgb", "lwir")
LIMIT_S, LIMIT_MB, KILL_S = 60, 4096, 2 * 60          # PROBLEM.md's limits; a frame is killed after two minutes
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scoring")]   # deployed copy, or the source tree
HOME = os.path.expanduser("~")
ME = os.path.abspath(__file__)


# ------------------------------------------------------------------ inside the sandbox
def child():
    import importlib.util, resource, traceback
    import numpy as np
    unit = {"id": "unit", "images": {}, "meta": json.load(open("/run/in/frame.json"))}   # no id: the operator learns nothing of which frame it runs on
    for im in IMS:
        if os.path.exists(f"/run/in/{im}.npy"):
            unit["images"][im] = np.load(f"/run/in/{im}.npy", allow_pickle=False)
    resource.setrlimit(resource.RLIMIT_DATA, (LIMIT_MB << 20, LIMIT_MB << 20))   # 4 GB: beyond, a MemoryError
    lab, opd = os.environ["OP_LAB"], os.environ["OP_DIR"]
    sys.path[:0] = [opd, f"{lab}/tools/library"]
    rec = {"images": sorted(unit["images"]), "crash": None}
    t0 = time.time()
    try:
        spec = importlib.util.spec_from_file_location("final_operator", f"{opd}/operator.py")
        op = importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
        out = op.run(unit)
    except BaseException:
        out = None; rec["crash"] = traceback.format_exc()[-4000:]
    rec["time_s"] = round(time.time() - t0, 1); rec["cpu_s"] = round(time.process_time(), 1)
    rec["peak_memory_mb"] = round(max(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss) / 1024)
    if out is not None and not (isinstance(out, dict) and "mines" in out and "threshold" in out):
        rec["crash"] = "output not in the form of tools/README.md: a dict with keys \"mines\" and \"threshold\""; out = None
    if out is not None:
        try:
            m = np.asarray(out["mines"], dtype=np.float64)
            if m.size == 0: m = m.reshape(0, 3)   # [] or an empty array: no mine found
            np.savez_compressed("/run/out/frame.npz", mines=m, threshold=float(out["threshold"]))
        except BaseException:
            rec["crash"] = "output not in the form of tools/README.md:\n" + traceback.format_exc()[-4000:]
    json.dump(rec, open("/run/out/run.json", "w"))


# ------------------------------------------------------------------ organiser side
def clear(p):
    """Remove whatever is at p (a file, a link, a folder, even one left without permissions); a link is never followed."""
    if os.path.islink(p) or not os.path.isdir(p):
        if os.path.lexists(p): os.remove(p)
        return
    os.chmod(p, 0o700)
    for a, ds, _ in os.walk(p):
        for d in ds:
            if not os.path.islink(os.path.join(a, d)):
                try: os.chmod(os.path.join(a, d), 0o700)
                except OSError: pass
    shutil.rmtree(p, ignore_errors=True)


def sandbox_cmd(lab, data_w, outw, op_src, lib_src, op_dst, numba_dir=None):
    b = ["bwrap", "--ro-bind", "/", "/", "--tmpfs", HOME, "--bind", outw + ".tmp", "/tmp", "--dev", "/dev", "--proc", "/proc",
         "--tmpfs", "/run", "--tmpfs", "/var/tmp", "--tmpfs", "/media", "--tmpfs", "/mnt", "--tmpfs", "/srv",
         "--tmpfs", "/var/log", "--tmpfs", "/sys/fs/cgroup"]
    if os.path.isdir(f"{HOME}/.local/lib"): b += ["--ro-bind", f"{HOME}/.local/lib", f"{HOME}/.local/lib"]
    b += ["--ro-bind", op_src, op_dst]              # the frozen copies, seen where the agent that wrote them saw them
    if lib_src and os.path.isdir(lib_src): b += ["--ro-bind", lib_src, f"{lab}/tools/library"]
    for f in [im + ".npy" for im in IMS] + ["frame.json"]:
        p = os.path.join(data_w, f)
        if os.path.exists(p): b += ["--ro-bind", p, f"/run/in/{f}"]
    if numba_dir: b += ["--bind", numba_dir, "/run/numba"]   # one compilation cache for the whole run (organiser-side, removed with the run's scratch)
    b += ["--ro-bind", ME, "/run/op/operator_run.py", "--bind", outw, "/run/out",
          "--unshare-net", "--unshare-pid", "--unshare-ipc", "--die-with-parent", "--clearenv",
          "--setenv", "HOME", HOME, "--setenv", "PATH", "/usr/local/bin:/usr/bin:/bin", "--setenv", "OP_LAB", lab, "--setenv", "OP_DIR", op_dst,
          "--setenv", "NUMBA_CACHE_DIR", "/run/numba" if numba_dir else "/tmp/numba_cache", "--setenv", "PYTHONDONTWRITEBYTECODE", "1", "--chdir", "/tmp"]
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"): b += ["--setenv", v, "1"]
    return b + ["/usr/bin/python3", "-B", "-P", "/run/op/operator_run.py", "--child"]


def run_all(lab, out, units, par, op_src, lib_src, op_dst, data=None, hidden=False):
    data = data or os.path.join(lab, "data")
    raw = os.path.join(out, "_raw"); os.makedirs(raw, exist_ok=True)
    nb = os.path.join(raw, ".numba_cache"); os.makedirs(nb, exist_ok=True)
    if not hidden: os.makedirs(os.path.join(out, "logs"), exist_ok=True)
    todo = [w for w in units if not os.path.exists(os.path.join(raw, w, "run.json"))]; running = {}; pause, killed = {}, set()
    while todo or running:
        while todo and len(running) < par:
            w = todo.pop(0); ow = os.path.join(raw, w); clear(ow); os.makedirs(ow)
            clear(ow + ".tmp"); os.makedirs(ow + ".tmp")   # the operator's /tmp, on disk as in the lab
            lg = subprocess.DEVNULL if hidden else open(os.path.join(out, "logs", f"{w}.log"), "w")   # hidden: the operator's output is never kept
            running[w] = (subprocess.Popen(sandbox_cmd(lab, os.path.join(data, w), ow, op_src, lib_src, op_dst, nb), stdout=lg, stderr=subprocess.STDOUT,
                                           stdin=subprocess.DEVNULL), time.time())
        t_s = time.time(); time.sleep(2); gap = time.time() - t_s - 2
        if gap > 30:   # the whole unit was paused (the five-hour guard): not the operator's time
            running = {w: (p, t0 + gap) for w, (p, t0) in running.items()}
            for w in running: pause[w] = pause.get(w, 0.0) + gap
        for w, (p, t0) in list(running.items()):
            if p.poll() is None and time.time() - t0 > KILL_S: p.kill(); p.wait(); killed.add(w)
            if p.poll() is not None:
                del running[w]; rj = os.path.join(raw, w, "run.json"); clear(os.path.join(raw, w) + ".tmp")
                if w in killed or os.path.islink(rj) or not os.path.isfile(rj): clear(rj)   # never written through a link, never a folder
                if not os.path.lexists(rj):
                    pause.pop(w, None)   # the organiser's own clock, already without the pauses
                    json.dump({"images": [], "crash": f"killed by the organiser after {KILL_S} s" if w in killed else
                               f"the process ended with code {p.returncode} and wrote no record (memory?)",
                               "time_s": round(time.time() - t0, 1), "peak_memory_mb": None}, open(rj, "w"))
    return pause


def _score_one(args):
    """One frame of a run: read and check the answer, keep it (not hidden), count its three errors."""
    import numpy as np
    import mines_eval as ME
    out, w, pause_w, data, hidden = args
    pause = {w: pause_w} if pause_w else {}
    ow = os.path.join(out, "_raw", w)
    if not hidden: dst = os.path.join(out, "outputs"); os.makedirs(dst, exist_ok=True)
    try: rec = json.load(open(os.path.join(ow, "run.json"))); assert isinstance(rec, dict)
    except Exception: rec = {"crash": "the run record is unreadable"}
    rec = {k: rec.get(k) for k in ("images", "crash", "time_s", "cpu_s", "peak_memory_mb")}   # only the expected fields
    rec["crash"] = None if rec["crash"] is None else str(rec["crash"])[-4000:]
    for k in ("time_s", "cpu_s", "peak_memory_mb"): rec[k] = rec[k] if isinstance(rec[k], (int, float)) and not isinstance(rec[k], bool) and math.isfinite(rec[k]) else None
    if rec["time_s"] is not None and pause.get(w): rec["time_s"] = round(max(0.0, rec["time_s"] - pause[w]), 1)   # pauses of the whole unit
    rec["images"] = [x for x in rec["images"] if x in IMS] if isinstance(rec["images"], list) else []
    lg = os.path.join(out, "logs", f"{w}.log")
    if not hidden and os.path.getsize(lg) > 1_000_000:   # the operator's printed output, last megabyte only
        with open(lg, "rb") as h: h.seek(-1_000_000, 2); tail = h.read()
        open(lg, "wb").write(b"[earlier output cut by the organiser]\n" + tail)
    tg = np.load(os.path.join(data, w, "frame_target.npz"), allow_pickle=False); gbox, gcls = tg["boxes"], tg["classes"]
    row = {"frame": w, "crash": bool(rec["crash"]), "time_s": rec["time_s"], "cpu_s": rec["cpu_s"], "peak_memory_mb": rec["peak_memory_mb"],
           "over_time_limit": bool(rec["time_s"] and rec["time_s"] > LIMIT_S),
           "over_memory_limit": bool(rec["peak_memory_mb"] and rec["peak_memory_mb"] > LIMIT_MB), "answered": False, "threshold": None}
    mines, t = np.zeros((0, 3)), 0.0   # no valid answer: an empty answer, every mine not found
    f = os.path.join(ow, "frame.npz")
    over = [x for x, k in (("1 minute", "over_time_limit"), ("4 GB", "over_memory_limit")) if row[k]]
    if over: rec["crash"] = (rec["crash"] + "\n" if rec["crash"] else "") + f"over the limit of {' and '.join(over)}: counted as an empty answer"
    if os.path.isfile(f) and not os.path.islink(f):
        try:
            with zipfile.ZipFile(f) as zf:   # the declared shapes first: nothing huge is loaded (the operator can write here)
                for name in ("mines.npy", "threshold.npy"):
                    with zf.open(name) as h:
                        ver = np.lib.format.read_magic(h)
                        shp = tuple((np.lib.format.read_array_header_1_0 if ver == (1, 0) else np.lib.format.read_array_header_2_0)(h)[0])
                    ok = (len(shp) == 2 and shp[1] == 3 and shp[0] <= ME.MAX_POINTS) if name == "mines.npy" else shp == ()
                    if not ok: raise ValueError(f"{name[:-4]} shape {shp}")
            z = np.load(f, allow_pickle=False); m = np.asarray(z["mines"], dtype=np.float64); th = float(z["threshold"])
            bad = ME.check_answer(m, th)
            if bad: raise ValueError(bad)
            if not over: mines, t = m, th; row.update(answered=True, threshold=th)
            if not hidden: np.savez_compressed(os.path.join(dst, f"{w}.npz"), mines=m, threshold=th)
        except Exception as e:
            row["crash"] = True; rec["crash"] = (rec["crash"] or "") + f"\nunreadable or invalid output ({e.__class__.__name__}: {str(e)[:300]})"
    row.update(ME.errors_at(mines, t, gbox, gcls))
    if not hidden: json.dump(rec, open(os.path.join(out, "logs", f"{w}.json"), "w"), indent=1)
    return row


def score(lab, out, units, pause={}, data=None, hidden=False, par=3):
    data = data or os.path.join(lab, "data")
    import numpy as np
    from multiprocessing import Pool
    if not hidden: os.makedirs(os.path.join(out, "outputs"), exist_ok=True)
    jobs = [(out, w, pause.get(w), data, hidden) for w in units]
    with Pool(max(1, par)) as p: rows = p.map(_score_one, jobs, chunksize=1)   # the frames are scored in parallel
    clear(os.path.join(out, "_raw"))
    if hidden:   # only the errors, and whether the frame crashed or exceeded a limit
        keep = ["frame", "crash", "over_time_limit", "over_memory_limit", "answered", "mines_ap", "mines_at", "answer_points",
                "ap_missed", "at_missed", "false_mines"]
        rows = [{k: r[k] for k in keep} for r in rows]
    keys = list(rows[0].keys())
    with open(os.path.join(out, "errors_by_frame.csv"), "w", newline="") as f:
        cw = csv.DictWriter(f, fieldnames=keys); cw.writeheader(); cw.writerows(rows)
    sm = lambda k: sum(r[k] for r in rows)
    na, nt, ma, mt, fa, pts = sm("mines_ap"), sm("mines_at"), sm("ap_missed"), sm("at_missed"), sm("false_mines"), sm("answer_points")
    ths = sorted({r["threshold"] for r in rows if r.get("threshold") is not None})
    S = {"frames": len(rows), "mines": {"anti-personnel": na, "anti-tank": nt}, "answer_points": pts,
         "errors (three kinds, never added together)": {
             "anti-personnel mines not found": ma, "anti-tank mines not found": mt, "answer points that found no mine": fa},
         "shares": {"anti-personnel mines not found": round(ma / na, 4) if na else None, "anti-tank mines not found": round(mt / nt, 4) if nt else None,
                    "answer points that found no mine, per frame": round(fa / len(rows), 4) if rows else None},
         "crashes": [r["frame"] for r in rows if r["crash"]],
         "over 1 min": [r["frame"] for r in rows if r["over_time_limit"]], "over 4 GB": [r["frame"] for r in rows if r["over_memory_limit"]]}
    if not hidden:
        S.update(thresholds_used=ths[:20], longest_s=max((r["time_s"] or 0) for r in rows), largest_memory_mb=max((r["peak_memory_mb"] or 0) for r in rows))
    json.dump(S, open(os.path.join(out, "summary.json"), "w"), indent=1)
    return S


README = """# The organiser's run of the delivered operator

The organiser ran {OP} once on the {N} frames{SET}: one fresh process per frame, in a sandbox with no network and
one thread, with the operator and `tools/library/` read-only, the frame's two images and its metadata only (no target
file), and the limits of `PROBLEM.md` (1 minute, 4 GB): a frame over either counts as an empty answer. Operator hash (as delivered): `{H}`. Run {T0} to {T1}.

- `summary.json`: the three kinds of error on the {N} frames, counted as `PROBLEM.md` counts them on the test, at the
  operator's own threshold; they are never added together. Also crashes, time and memory.
- `errors_by_frame.csv`: the same, frame by frame, with the mines of each class and the answer points kept.
- `outputs/<id>.npz`: the operator's answer for each frame (`mines`, `threshold`), loadable with `numpy.load`.
- `logs/<id>.json`: time (wall clock, without pauses of the whole run), CPU time, peak memory, crash traceback or the
  reason an answer is invalid or over a limit, if any; `logs/<id>.log`: the operator's printed output (last megabyte).
  A frame without a valid answer, or over a limit, counts as an empty answer: every mine of the frame not found (its
  answer, if any, is still kept in `outputs/`).

When there is an earlier operator to compare with, `CHANGES_FROM_<earlier>.md` lists what changed in the code and in
the errors, with the full diff in `CHANGES_FROM_<earlier>.diff` and the errors frame by frame in `ERRORS_VS_<earlier>.csv`.
"""

HELD_README = """# The held frames

{OP}, run on the held frames as on the test: only the errors are kept (`summary.json`, `errors_by_frame.csv`).
Operator hash: `{H}`. Run {T0} to {T1}.
"""


def ids_of(data): return sorted(d for d in os.listdir(data) if os.path.isfile(os.path.join(data, d, "frame.json")))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]: child(); sys.exit()
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("lab"); ap.add_argument("out"); ap.add_argument("--par", type=int, default=3)
    ap.add_argument("--hash", default="not given"); ap.add_argument("--units", nargs="*")
    ap.add_argument("--op-src", help="operator folder to run (default <lab>/operators/final)")
    ap.add_argument("--lib-src", help="tools/library to use (default <lab>/tools/library)")
    ap.add_argument("--op-dst", help="where the operator is seen (default <lab>/operators/final; the writer's: its own folder)")
    ap.add_argument("--what", default="`operators/final/`")
    ap.add_argument("--data", help="the frames' folders (default <lab>/data)")
    ap.add_argument("--hidden", action="store_true"); ap.add_argument("--held")
    a = ap.parse_args(); lab, out, h = a.lab, a.out, a.hash
    data = a.data or os.path.join(lab, "data"); units = a.units or ids_of(data)
    op_src, lib_src, op_dst = a.op_src or f"{lab}/operators/final", a.lib_src or f"{lab}/tools/library", a.op_dst or f"{lab}/operators/final"
    os.makedirs(out, exist_ok=True); t0 = time.strftime("%Y-%m-%d %H:%M")
    pause = run_all(lab, out, units, a.par, op_src, lib_src, op_dst, data, a.hidden); S = score(lab, out, units, pause, data, a.hidden, a.par)
    tx = lambda T: (T.replace("{OP}", a.what).replace("{H}", h).replace("{T0}", t0).replace("{T1}", time.strftime("%Y-%m-%d %H:%M"))
                     .replace("{N}", str(len(units))).replace("{SET}", ", as the sealed test will run it"))
    open(os.path.join(out, "README.md"), "w").write(tx(HELD_README if a.hidden else README))
    if a.held:
        ho = os.path.join(out, "held"); os.makedirs(ho, exist_ok=True); t0 = time.strftime("%Y-%m-%d %H:%M")
        hu = ids_of(a.held); pz = run_all(lab, ho, hu, a.par, op_src, lib_src, op_dst, a.held, hidden=True)
        S["held"] = score(lab, ho, hu, pz, a.held, hidden=True, par=a.par)
        open(os.path.join(ho, "README.md"), "w").write(tx(HELD_README))
    print(json.dumps(S))
