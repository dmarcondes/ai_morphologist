# Round-2 test harness (`work/r2/tests/`)

Transformed versions of the 217 dev frames, generated on the fly (nothing is written to `data/`), and a runner that
evaluates any operator directory on them.

Files:
- `testsets.py`: `make(setname, fid) -> (rgb, lwir, boxes, classes, info)`, `SETS`, `frames(setname)`. `python3 work/r2/tests/testsets.py fit` re-fits the palette curves.
- `run_tests.py`: `python3 work/r2/tests/run_tests.py OPDIR NAME [set ...] [--nproc N]` (default: all sets, 4 processes, single-threaded numpy). It writes
  `work/r2/runs/NAME/<set>.npz` (per frame id, rows y,x,score, plus `<fid>_thr`), `work/r2/runs/NAME/<set>_frames.tsv` (per-frame counts and transform info),
  `work/r2/tables/tests_NAME.tsv` (one row appended per set and run), `tests_NAME.md` (readable table: the last row per set) and `tests_NAME_details.md`
  (fewmine recall by k; minefree answers per frame and the list of answers). The operator's `operator.py` is loaded with importlib by path, and its directory is never put on sys.path.
- `palette_curves.npz` (keys `morning`, `noon`, `afternoon`: curves with black/white ends, plus `<session>_fit`: the fitted knots alone), `palette_curves.png`.
- `examples.py` -> `examples.png` (contact sheet: f0019, f0118, f0206) and `examples_zoom.png` (larger fewmine/minefree views).

## Sets
| set | frames | what |
|---|---|---|
| `dev` | 217 | unchanged |
| `fewmine` | 194 (frames with >= 4 boxes) | keep k = 1, 2, 3 boxes (k = (n-1) mod 3 + 1 for frame number n), cover all the others; targets = kept boxes |
| `minefree` | 217 | all boxes covered; no targets (every answer is a false alarm, unless it falls on an unannotated object) |
| `therm_arclen` | 217 | lwir -> grey 255 t (t = arc-length position on the session's palette curve) |
| `therm_rank` | 217 | grey 255 rank(t)/(N-1) within the frame, ties broken by a +-1e-7 uniform jitter |
| `therm_gauss` | 217 | grey from normal scores Phi^-1((rank+0.5)/N), clipped at +-3.5, mapped linearly from [-3.5, 3.5] to [0, 255] |
| `therm_arclen_inv` | 217 | grey 255 (1 - t) (black = hot) |
| `therm_const` | 217 | lwir all 128 |
| `therm_sat30` | 217 | palette image; the 30 % of pixels with the largest t (exact count, ranks as in therm_rank) set to the palette's top colour (255,255,255) |
| `therm_q16` | 217 | palette image; t quantised to 16 equal levels, each pixel re-coloured with the curve colour at its level centre |

For the thermal sets the visible image and the targets are unchanged. Grey images are three equal uint8 channels.

### Covering boxes (fewmine, minefree)
- Target rectangle: the box enlarged around its centre to a half-size of max(2.2 h, h + 10) px per axis (h = box half-size), clipped to the image.
- Source rectangle: same size, inside the image, overlapping no enlarged box of the frame (kept or covered) and no source already used in this frame.
  NTRY = 4000 uniform random positions are drawn; the first NCAND = 200 valid ones are scored by the mismatch in the 6 px feather band
  (mean |difference| between target and source, divided by the image's standard deviation, summed over rgb and lwir), and the best one is used.
  *Why:* the first version took the first valid position. The lwir has a strong large-scale gradient (purple edges, red centre), so sources taken
  from the edges showed as obvious purple squares in the centre (seen in the first contact sheet, f0019 and f0206). Border matching removed this.
- If there is no source, the rectangle is shrunk to a half-size of h + 6 (and the exclusion zones use h + 6 too); if there is still none, the frame is skipped and recorded.
- Paste in both images, sources read from the original images, linear feather over 6 px at the rectangle edges inside the image (no ramp at the image border).
- fewmine, extra rule: a random kept subset is rejected and redrawn (up to 200 draws) if the h + 6 rectangle of a covered box would overlap a kept box.
  A covered box whose full-size rectangle would overlap a kept box is covered with the h + 6 rectangle.
- `info` records k, the kept box indices, n_kept, n_covered, n_small (covers using h + 6) and the target/source rectangles.

**Skipped frames: none** in either set. fewmine: 194 frames, 386 kept boxes (65/66/63 frames with k = 1/2/3), 1329 covered boxes,
1 of them with the reduced h + 6 rectangle. minefree: 217 frames, all 1763 boxes covered with the full rectangle.

### Palette curves
The method is reused from the referee scripts `reviews/m_palette_fit.py` (fit), `m_palette_runs.py` and `m_palette_eval.py`. One curve per session
(morning f0001-75, noon f0076-158, afternoon f0159-217) is fitted to locally flat lwir pixels of 30 evenly spaced frames, ordered initially by the lab
thermal scalar, using 60 bins with the median colour per bin, [1,2,1] smoothing and re-projection, 8 iterations. The fitted curves are then extended with
pure black at the cold end and pure white at the hot end, to give a black-purple-red-yellow-white curve. t is the normalised arc length of the nearest polyline point.
Caveat: the morning and afternoon data start at purple (132,0,223) / (154,16,227), so with the black extension their pixels occupy t ~ 0.28-1 (the grey
images use about 70-255). The hot end beyond the last knot is a straight segment to white.

### Seeds (numpy `default_rng`)
fewmine 100000 + n, minefree 200000 + n, rank jitter (therm_rank, therm_gauss, therm_sat30) 300000 + n, where n is the frame number. The palette fit uses seed 0, as the referee did.

## Baseline: delivered operator (`python3 work/r2/tests/run_tests.py operators/final delivered`)
Per session: AP missed / AT missed / FA.

| set | frames | AP | AT | AP missed | AT missed | FA | morning | noon | afternoon | 0-ans frames | max s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| dev | 217 | 399 | 1364 | 149 | 128 | 45 | 23 / 91 / 24 | 82 / 9 / 7 | 44 / 28 / 14 | 5 | 7.23 |
| fewmine | 194 | 93 | 293 | 33 | 31 | 63 | 5 / 17 / 41 | 18 / 3 / 9 | 10 / 11 / 13 | 16 | 4.89 |
| minefree | 217 | 0 | 0 | 0 | 0 | 81 | 0 / 0 / 52 | 0 / 0 / 9 | 0 / 0 / 20 | 180 | 5.51 |
| therm_arclen | 217 | 399 | 1364 | 152 | 144 | 45 | 23 / 109 / 25 | 82 / 8 / 8 | 47 / 27 / 12 | 4 | 5.4 |
| therm_rank | 217 | 399 | 1364 | 153 | 250 | 32 | 23 / 212 / 18 | 82 / 3 / 6 | 48 / 35 / 8 | 5 | 4.99 |
| therm_gauss | 217 | 399 | 1364 | 157 | 204 | 43 | 23 / 169 / 20 | 82 / 4 / 11 | 52 / 31 / 12 | 4 | 5.44 |
| therm_arclen_inv | 217 | 399 | 1364 | 152 | 144 | 45 | 23 / 109 / 25 | 82 / 8 / 8 | 47 / 27 / 12 | 4 | 5.96 |
| therm_const | 217 | 399 | 1364 | 392 | 1276 | 3154 | 46 / 552 / 1078 | 220 / 425 / 1208 | 126 / 299 / 868 | 0 | 6.02 |
| therm_sat30 | 217 | 399 | 1364 | 158 | 258 | 25 | 30 / 222 / 13 | 80 / 4 / 6 | 48 / 32 / 6 | 5 | 4.27 |
| therm_q16 | 217 | 399 | 1364 | 151 | 125 | 47 | 24 / 87 / 24 | 82 / 9 / 8 | 45 / 29 / 15 | 4 | 6.92 |

fewmine recall of kept boxes: k=1 0.769 (50/65), k=2 0.833 (110/132), k=3 0.857 (162/189); about 0.3 FA per frame.
minefree: 81 answers, all false (52 morning, 9 noon, 20 afternoon); 37 frames have at least one answer, max 6 in a frame. Details: `work/r2/tables/tests_delivered_details.md`.

Checks against known facts:
- dev reproduces 149 / 128 / 45 exactly.
- therm_const: f0019 has 15 false answers with scores of about 4.6e6 (the known bug). The bug is general, though: every frame gets 12-17 answers (3154 FA in total, almost no hits).
- Referee: AT missed 144 for arc-length grey and 249 for ranks. Here therm_arclen gives 144 and therm_rank gives 250.
- therm_arclen_inv gives the same totals as therm_arclen, because the operator's thermal cue uses |contrast| (operators/final/model.py, line 155).
  The answers still differ on 14 frames.

Run time: about 4-5 min per set with 4 processes (the covering takes about 2-4 s per frame on top of the operator).
