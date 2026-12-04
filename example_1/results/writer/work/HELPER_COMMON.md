# Common brief for helper agents (read first)

You help the writer of a technical report on an image operator (detection of calcifications and of suspicious regions in screening
mammograms). Root: /lab_writer.

Rules
- Write only inside writer/ : scripts in writer/scripts/, results in writer/work/, figures in writer/figs/. Never write in lab/ or data/.
- Create new files only. Do not modify writer/operator/, writer/work/variants/, writer/work/runs/ or any existing script.
- No network. Do not look for any copy of the dataset or for targets other than those in data/. No trained models, no learner fitted to targets.
- One task. Every number you report must be printed by your script into your result file. Scripts are deterministic (fixed seeds),
  take their input directories as arguments, and start with a docstring saying what they compute and how to run them.
- Do not use more than 3 processes at a time. Python: python3 (numpy, scipy, scikit-image, matplotlib available).
- Final reply: at most 25 lines: the key numbers, the paths of the files written, and anything that surprised you or that you could not do.
  Do not claim more than the numbers show; say what is not measured.

Data
- data/wNN/{CC,MLO}_{recent,prior}.npy : uint16 images (12 bit). .json: pixel_size_mm (0.07 or 0.065), view, round.
- data/wNN/<image>_target.npz : mc_mask (bool, painted calcifications), region_mask (bool, target regions; only recent images of 19
  women have any), mc (rows). 38 women w01..w38.

Operator
- Frozen copy of the delivered operator, import it from there (read only): writer/work/variants/lab/{operator,detect,morpho,body,
  particles,groups,temporal,views}.py . Load it like writer/scripts/run_one.py or writer/scripts/replay.py do (operator.py shadows the
  standard module name: see how those scripts load it). What each step computes: writer/work/MODEL_FROM_CODE.md (read it).
- Saved tables of its run on the 38 women: writer/work/runs/lab/wNN/internals.pkl (written by writer/scripts/run_one.py: read that
  script). Per image name: o = object table (columns named in detect.COLS, index dict detect.C; o[:, :2] = (y, x) in pixels of the full
  array), S = object scores (natural log scale; an object is an answered calcification when S >= ln 7), ib = row of the object's body
  in geo['bodies'] (-1: none; columns named in body.MB, index dict body.B), regions = the single-image groups (dict cy, cx (px), score =
  -log10 NFA, r, s, k, mem, cal, mu, mu1, rd), geo (off = offset of the cropped field, q = pitch in mm of the coarse grid, d = distance in
  mm to the breast edge on that grid, area, bodies, gfit), pl (c = place in px, P = place in the nipple frame in mm, rad mm, A mm2, lc,
  S). Plus LOG (registration and time tests per recent image), INFO, DISMISSED.
- Outputs of the run: writer/work/runs/lab/wNN/<image>.npz : mc (rows y, x, score), region_labels, region_scores, mc_threshold,
  region_threshold. Error counting as the problem card does it: writer/scripts/evaluate.py (import its functions rather than rewrite).
- The same scripts will be re-run later on another runs directory (same format), so take the runs directory as an argument.

Addendum (column names). The column layout of the object table `o` and of the body table geo['bodies'] can differ between runs
directories. Each runs directory has <runs_dir>/columns.json = {"COLS": [...names of the columns of o...], "MB": [...names of the columns
of geo['bodies']...]}. Build the index dicts from that file (C = {c: i for i, c in enumerate(COLS)}), not from detect.C / body.B.
Use only these columns of o: y, x, oct, W, dyn, T8, T15, T30, dskin, gray, cg, G, body, sy, sx (the others will not exist in later runs).
