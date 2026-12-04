#!/usr/bin/env python3
"""Organiser: run a delivered operator once on the lab's 38 women, as the sealed test will run it, and count its errors
as PROBLEM.md counts them, so that the reviewers need not each run it again.

Each woman runs in a fresh process inside its own sandbox (bubblewrap): no network, one thread, the home directory
hidden except the operator and tools/library/ (read-only, where their authors saw them), the woman's four images and their
metadata only (no target file), and a private output folder. At most PAR women at once. The organiser (outside the
sandbox) then reads the outputs, keeps only the expected files, and counts on the recent images:
  target regions not found, answer regions that found none, women with a region left undiagnosed, women without one
  diagnosed; four kinds, reported separately and never added together.
Matching (PROBLEM.md): an answer region (score >= region_threshold) finds the target region nearest its centroid if
the centroid lies inside it or within 2 mm of it; each target is found once, by the highest-scoring region.

Usage: operator_run.py <lab> <out_dir> [--par 3] [--hash <h>] [--op-src <dir>] [--lib-src <dir>] [--op-dst <dir>] [--what <text>] [--women w01 ...]
       [--data <dir>] (the women's folders, images and targets; default <lab>/data; the test: the organiser's test folder)
(the orchestrator passes the frozen copies of the round as --op-src and --lib-src; they are seen at the lab's paths)
Writes <out_dir>/README.md, summary.json, errors_by_woman.csv, outputs/<woman>/<image>.npz, logs/<woman>.{json,log}."""
import csv, json, math, os, shutil, subprocess, sys, time

IMS = ("CC_recent", "MLO_recent", "CC_prior", "MLO_prior")
LIMIT_S, LIMIT_MB, KILL_S = 30 * 60, 4096, 60 * 60          # PROBLEM.md's limits; a woman is killed after an hour
HOME = os.path.expanduser("~")
ME = os.path.abspath(__file__)


# ------------------------------------------------------------------ inside the sandbox
def child():
    import importlib.util, resource, traceback
    import numpy as np
    unit = {"id": "unit", "images": {}, "meta": {}}
    for im in IMS:
        if os.path.exists(f"/run/in/{im}.npy"):
            unit["images"][im] = np.load(f"/run/in/{im}.npy", allow_pickle=False)
            unit["meta"][im] = json.load(open(f"/run/in/{im}.json"))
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
    rec["peak_memory_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
    if out is not None:
        try:
            for im, o in out.items():
                if im not in IMS: continue
                np.savez_compressed(f"/run/out/{im}.npz", mc=np.asarray(o["mc"], float).reshape(-1, 3),
                                    region_labels=np.asarray(o["region_labels"]), region_scores=np.asarray(o["region_scores"], float).ravel(),
                                    mc_threshold=float(o["mc_threshold"]), region_threshold=float(o["region_threshold"]))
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


def sandbox_cmd(lab, data_w, outw, op_src, lib_src, op_dst):
    b = ["bwrap", "--ro-bind", "/", "/", "--tmpfs", HOME, "--bind", outw + ".tmp", "/tmp", "--dev", "/dev", "--proc", "/proc",
         "--tmpfs", "/run", "--tmpfs", "/var/tmp", "--tmpfs", "/media", "--tmpfs", "/mnt", "--tmpfs", "/srv",
         "--tmpfs", "/var/log", "--tmpfs", "/sys/fs/cgroup"]
    if os.path.isdir(f"{HOME}/.local/lib"): b += ["--ro-bind", f"{HOME}/.local/lib", f"{HOME}/.local/lib"]
    b += ["--ro-bind", op_src, op_dst]              # the frozen copies, seen where the agent that wrote them saw them
    if lib_src and os.path.isdir(lib_src): b += ["--ro-bind", lib_src, f"{lab}/tools/library"]
    for im in IMS:
        for ext in (".npy", ".json"):
            p = os.path.join(data_w, im + ext)
            if os.path.exists(p): b += ["--ro-bind", p, f"/run/in/{im}{ext}"]
    b += ["--ro-bind", ME, "/run/op/operator_run.py", "--bind", outw, "/run/out",
          "--unshare-net", "--unshare-pid", "--unshare-ipc", "--die-with-parent", "--clearenv",
          "--setenv", "HOME", HOME, "--setenv", "PATH", "/usr/local/bin:/usr/bin:/bin", "--setenv", "OP_LAB", lab, "--setenv", "OP_DIR", op_dst,
          "--setenv", "NUMBA_CACHE_DIR", "/tmp/numba_cache", "--setenv", "PYTHONDONTWRITEBYTECODE", "1", "--chdir", "/tmp"]
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"): b += ["--setenv", v, "1"]
    return b + ["/usr/bin/python3", "-B", "-P", "/run/op/operator_run.py", "--child"]


def run_all(lab, out, women, par, op_src, lib_src, op_dst, data=None):
    data = data or os.path.join(lab, "data")
    raw = os.path.join(out, "_raw"); os.makedirs(raw, exist_ok=True); os.makedirs(os.path.join(out, "logs"), exist_ok=True)
    todo = [w for w in women if not os.path.exists(os.path.join(raw, w, "run.json"))]; running = {}; pause, killed = {}, set()
    while todo or running:
        while todo and len(running) < par:
            w = todo.pop(0); ow = os.path.join(raw, w); clear(ow); os.makedirs(ow)
            clear(ow + ".tmp"); os.makedirs(ow + ".tmp")   # the operator's /tmp, on disk as in the lab
            lg = open(os.path.join(out, "logs", f"{w}.log"), "w")
            running[w] = (subprocess.Popen(sandbox_cmd(lab, os.path.join(data, w), ow, op_src, lib_src, op_dst), stdout=lg, stderr=subprocess.STDOUT,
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


def score(lab, out, women, pause={}, data=None):
    data = data or os.path.join(lab, "data")
    import numpy as np
    from scipy import ndimage
    rows = []
    for w in women:
        ow = os.path.join(out, "_raw", w); dst = os.path.join(out, "outputs", w); os.makedirs(dst, exist_ok=True)
        try: rec = json.load(open(os.path.join(ow, "run.json"))); assert isinstance(rec, dict)
        except Exception: rec = {"crash": "the run record is unreadable"}
        rec = {k: rec.get(k) for k in ("images", "crash", "time_s", "cpu_s", "peak_memory_mb")}   # only the expected fields
        rec["crash"] = None if rec["crash"] is None else str(rec["crash"])[-4000:]
        for k in ("time_s", "cpu_s", "peak_memory_mb"): rec[k] = rec[k] if isinstance(rec[k], (int, float)) and not isinstance(rec[k], bool) and math.isfinite(rec[k]) else None
        if rec["time_s"] is not None and pause.get(w): rec["time_s"] = round(max(0.0, rec["time_s"] - pause[w]), 1)   # pauses of the whole unit
        rec["images"] = [x for x in rec["images"] if x in IMS] if isinstance(rec["images"], list) else []
        lg = os.path.join(out, "logs", f"{w}.log")   # m4: the operator's printed output, last megabyte only
        if os.path.getsize(lg) > 1_000_000:
            with open(lg, "rb") as h: h.seek(-1_000_000, 2); tail = h.read()
            open(lg, "wb").write(b"[earlier output cut by the organiser]\n" + tail)
        row = {"woman": w, "crash": bool(rec["crash"]), "time_s": rec["time_s"], "cpu_s": rec["cpu_s"], "peak_memory_mb": rec["peak_memory_mb"],
               "over_time_limit": bool(rec["time_s"] and rec["time_s"] > LIMIT_S),
               "over_memory_limit": bool(rec["peak_memory_mb"] and rec["peak_memory_mb"] > LIMIT_MB)}
        has_target = diagnosed = False; nt = nf = nfalse = 0; per_image = {}
        for im in IMS:
            recent = im.endswith("_recent") and os.path.isfile(os.path.join(data, w, f"{im}_target.npz"))
            if recent:   # the targets count whether or not the operator answered this image
                tg = np.load(os.path.join(data, w, f"{im}_target.npz"))["region_mask"].astype(bool)
                ps = json.load(open(os.path.join(data, w, f"{im}.json")))["pixel_size_mm"]
                rl, rn = ndimage.label(tg); has_target |= rn > 0; nt += rn
                per_image[im] = {"answered": False, "target_regions": int(rn), "target_regions_found": 0, "false_regions": 0}
            f = os.path.join(ow, f"{im}.npz")
            if not os.path.isfile(f) or os.path.islink(f): continue
            try:
                z = np.load(f, allow_pickle=False); o = {k: z[k] for k in ("mc", "region_labels", "region_scores", "mc_threshold", "region_threshold")}
                mt, rt = float(o["mc_threshold"]), float(o["region_threshold"]); sc = np.asarray(o["region_scores"], float).ravel()
                lb = np.asarray(o["region_labels"]).astype(np.int64); lb[(lb < 0) | (lb > len(sc))] = 0   # labels without a score are no region
                nmc = int((o["mc"][:, 2] >= mt).sum()) if len(o["mc"]) else 0
            except Exception as e:
                row["crash"] = True; rec["crash"] = (rec["crash"] or "") + f"\n{im}: unreadable output ({e.__class__.__name__})"; continue
            np.savez_compressed(os.path.join(dst, f"{im}.npz"), **o)
            present = np.bincount(lb.ravel(), minlength=len(sc) + 1)
            ans = [k for k in range(1, len(sc) + 1) if sc[k - 1] >= rt and present[k] > 0]
            per_image.setdefault(im, {}).update(answered=True, calcifications_answered=nmc, regions_answered=len(ans))
            if not recent: continue
            diagnosed |= len(ans) > 0
            if lb.shape != tg.shape:
                row["crash"] = True; rec["crash"] = (rec["crash"] or "") + f"\n{im}: region_labels shape {lb.shape}, image {tg.shape}"; continue
            found = set(); false_here = 0
            if rn: dist, ind = ndimage.distance_transform_edt(~tg, return_indices=True)
            cms = dict(zip(ans, ndimage.center_of_mass(np.ones_like(lb, dtype=np.uint8), lb, ans))) if ans else {}
            for k in sorted(ans, key=lambda k: -sc[k - 1]):
                cy, cx = cms[k]
                y = min(max(int(round(cy)), 0), tg.shape[0] - 1); x = min(max(int(round(cx)), 0), tg.shape[1] - 1)
                hit = int(rl[ind[0][y, x], ind[1][y, x]]) if rn and dist[y, x] <= 2.0 / ps else 0
                if hit and hit not in found: found.add(hit)
                else: false_here += 1
            nf += len(found); nfalse += false_here
            per_image[im].update(target_regions=int(rn), target_regions_found=len(found), false_regions=false_here)
        row.update(target_regions=nt, target_regions_not_found=nt - nf, false_regions=nfalse, has_suspicious_region=has_target,
                   diagnosed=diagnosed, woman_missed=has_target and not diagnosed, woman_false=(not has_target) and diagnosed)
        json.dump(dict(rec, per_image=per_image), open(os.path.join(out, "logs", f"{w}.json"), "w"), indent=1)
        rows.append(row)
    clear(os.path.join(out, "_raw"))
    keys = list(rows[0].keys())
    with open(os.path.join(out, "errors_by_woman.csv"), "w", newline="") as f:
        cw = csv.DictWriter(f, fieldnames=keys); cw.writeheader(); cw.writerows(rows)
    S = {"women": len(rows), "women_with_suspicious_region": sum(r["has_suspicious_region"] for r in rows),
         "target_regions": sum(r["target_regions"] for r in rows),
         "errors (four kinds, never added together)": {
             "target regions not found": sum(r["target_regions_not_found"] for r in rows),
             "answer regions that found none": sum(r["false_regions"] for r in rows),
             "women with a suspicious region left undiagnosed": sum(r["woman_missed"] for r in rows),
             "women without one diagnosed": sum(r["woman_false"] for r in rows)},
         "crashes": [r["woman"] for r in rows if r["crash"]],
         "over 30 min": [r["woman"] for r in rows if r["over_time_limit"]], "over 4 GB": [r["woman"] for r in rows if r["over_memory_limit"]],
         "longest_s": max((r["time_s"] or 0) for r in rows), "largest_memory_mb": max((r["peak_memory_mb"] or 0) for r in rows)}
    json.dump(S, open(os.path.join(out, "summary.json"), "w"), indent=1)
    return S


README = """# The organiser's run of the delivered operator

The organiser ran {OP} once on the {N} women{SET}: one fresh process per
woman, in a sandbox with no network and one thread, with the operator and `tools/library/` read-only, the
woman's four images and their metadata only (no target file), and the limits of `PROBLEM.md` recorded (30 minutes,
4 GB). Operator hash (as delivered): `{H}`. Run {T0} to {T1}.

- `summary.json`: the four kinds of error on the {N} women, counted as `PROBLEM.md` counts them on the test, at the
  operator's own thresholds; they are never added together. Also crashes, time and memory.
- `errors_by_woman.csv`: the same, woman by woman.
- `outputs/<woman>/<image>.npz`: the operator's answer for each image (`mc`, `region_labels`, `region_scores`,
  `mc_threshold`, `region_threshold`), loadable with `numpy.load`.
- `logs/<woman>.json`: time (wall clock, without pauses of the whole run), CPU time, peak memory, crash traceback if
  any, and per image whether it was answered and its counts; `logs/<woman>.log`: the operator's printed output (last
  megabyte). A recent image the operator did not answer, or a woman on whom it crashed, keeps her target regions: they
  count as not found, and she counts as undiagnosed if she has one.

Matching: an answer region (score at or above `region_threshold`) finds the target region nearest its centroid if the
centroid lies inside it or within 2 mm of it; each target region is found once, by the highest-scoring answer region.
Calcifications are not counted (`PROBLEM.md`); the number answered per image is in the logs.
When there is an earlier operator to compare with, `CHANGES_FROM_<earlier>.md` lists what changed in the code and in
the errors, with the full diff in `CHANGES_FROM_<earlier>.diff` and the errors woman by woman in `ERRORS_VS_<earlier>.csv`.
"""


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]: child(); sys.exit()
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("lab"); ap.add_argument("out"); ap.add_argument("--par", type=int, default=3)
    ap.add_argument("--hash", default="not given"); ap.add_argument("--women", nargs="*")
    ap.add_argument("--op-src", help="operator folder to run (default <lab>/operators/final)")
    ap.add_argument("--lib-src", help="tools/library to use (default <lab>/tools/library)")
    ap.add_argument("--op-dst", help="where the operator is seen (default <lab>/operators/final; the writer's: its own folder)")
    ap.add_argument("--what", default="`operators/final/`")
    ap.add_argument("--data", help="the women's folders (default <lab>/data)")
    a = ap.parse_args(); lab, out, h = a.lab, a.out, a.hash
    data = a.data or os.path.join(lab, "data")
    women = a.women or sorted(d for d in os.listdir(data) if d.startswith(("w", "tst")))
    os.makedirs(out, exist_ok=True); t0 = time.strftime("%Y-%m-%d %H:%M")
    pause = run_all(lab, out, women, a.par, a.op_src or f"{lab}/operators/final", a.lib_src or f"{lab}/tools/library", a.op_dst or f"{lab}/operators/final", data); S = score(lab, out, women, pause, data)
    open(os.path.join(out, "README.md"), "w").write(README.replace("{OP}", a.what).replace("{H}", h).replace("{T0}", t0).replace("{T1}", time.strftime("%Y-%m-%d %H:%M"))
        .replace("{N}", str(len(women))).replace("{SET}", ", as the sealed test will run it" if not a.data else " of the sealed test"))
    print(json.dumps(S))
