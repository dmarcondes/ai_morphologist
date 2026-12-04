# Five-octave variant of the operator (Reviewer M, round 1)

Hypothesis tested: calcifications wider than 2.8 mm (or coarse ones of 2-3 mm) are not "thin" at any of the 4 octaves, so the
operator sees only fragments of them. If an octave 4 (disc about 5.6 mm) is added, the object should give ONE octave-4 grain
that hosts and absorbs its fragments.

Scripts (all in `reviews/M1/`): `oct5_one.py` (runs `analyse()` on chosen images, loading the operator the same way the harness
does, and records which rule removed each grain), `oct5_sanity.py` (compares grains), `oct5_compare.py` (counts and
lost/gained/changed regions), `oct5_places.py` (tables for item 5), `oct5_women.py` (`harness.one()` for chosen women),
`oct5_crop.py` (detector crop for crop multiple 16 vs 32). Scratch files and raw outputs are in `/tmp/reviewM/oct5/`.

Operators run:
- **op5** = `/tmp/reviewM/oct5/op5`: the specified minimal 5-octave edit (diff below). `q = 2**N_OCT` is left as it is, so the
  crop multiple goes from 16 to 32.
- **op5q16** = `/tmp/reviewM/oct5/op5q16` (scratch): op5 plus one changed line, `q = 2**(N_OCT-1)` (= 16, the crop of the
  delivered operator). I added this run because the sanity check (section 2) showed that the crop change alone alters
  octaves 0-3. op5q16 isolates the effect of octave 4 + ln 15.
- **op4q32** = `/tmp/reviewM/oct5/op4q32` (scratch): the delivered 4-octave operator with `q = 2**(N_OCT+1)` (= 32). This is
  the crop change alone. I ran it only on w18 and w38.

## 1. Diff (`diff -ru -x __pycache__ /tmp/reviewM/op /tmp/reviewM/oct5/op5`)

```diff
diff -ru -x __pycache__ /tmp/reviewM/op/detect.py /tmp/reviewM/oct5/op5/detect.py
--- /tmp/reviewM/op/detect.py	2026-11-21 15:29:30.543416328 +1100
+++ /tmp/reviewM/oct5/op5/detect.py	2026-11-21 16:13:12.985611704 +1100
@@ -5,7 +5,7 @@
 from scipy import ndimage as ndi
 from morpho import diam_open, dynamics, bodies
 
-N_OCT = 4          # octaves 0..3: pixel 2^k * px, objects thinner than W_SE * 2^k pixels
+N_OCT = 5          # octaves 0..4: pixel 2^k * px, objects thinner than W_SE * 2^k pixels
 W_SE = 5           # diameter (px) of the disc of the thin opening
 H1 = 1.5           # floor of the connected operators (noise units)
 H0 = 2.5           # minimal dynamics of a grain (noise units)
@@ -15,7 +15,7 @@
 RB = 24            # body window half-size (px at the octave)
 GRID = 16          # pitch (px) of the low-resolution map of the distance to the breast edge
 COLS = ['y', 'x', 'oct', 'W', 'dyn', 'T8', 'T15', 'T30', 'dskin', 'gray', 'cg', 'barea', 'bext', 'leak',
-        'h0', 'h1', 'h2', 'h3']
+        'h0', 'h1', 'h2', 'h3', 'h4']
 C = {c: i for i, c in enumerate(COLS)}
 
 
@@ -130,7 +130,7 @@
         gray = S[py, px_]
         rows.append(np.column_stack([(py+0.5)*f-0.5+y0+r0, (px_+0.5)*f-0.5+x0+c0, np.full(n, k), g[:, 2], g[:, 3], *Ts,
                                      dsk[py, px_], gray, g[:, 2]*np.interp(gray, gg, sgi), pad(ar*f*f, 0), pad(ex*f, 0),
-                                     pad(lk, 0), pad(np.where(ho >= 0, ho+off[-1], -1), -1), *[np.full(n, -1.0)]*3]))
+                                     pad(lk, 0), pad(np.where(ho >= 0, ho+off[-1], -1), -1), *[np.full(n, -1.0)]*(N_OCT-1)]))
         bmaps.append(bmap); pos.append((py, px_)); off.append(off[-1]+n)
         if k < N_OCT-1:
             c = down2(c); mm = down2(mm.astype(np.float32)) > 0.99
diff -ru -x __pycache__ /tmp/reviewM/op/operator.py /tmp/reviewM/oct5/op5/operator.py
--- /tmp/reviewM/op/operator.py	2026-11-21 15:29:30.543608501 +1100
+++ /tmp/reviewM/oct5/op5/operator.py	2026-11-21 16:13:16.798839080 +1100
@@ -19,8 +19,8 @@
 import temporal
 import views
 
-N_CELLS = 12                          # octaves x lengths: families of grain tests per image
-MC_THRESHOLD = math.log(N_CELLS)      # S >= ln 12: at most one false calcification expected per image under the null
+N_CELLS = 15                          # octaves x lengths: families of grain tests per image
+MC_THRESHOLD = math.log(N_CELLS)      # S >= ln 15: at most one false calcification expected per image under the null
 E_SINGLE = 0.5                        # expected false groups per exam (two images) allowed to the single-view tests
 E_PAIR = 0.5                          # ... and to the two-view pairs: one false group per woman under the nulls in all
 MU_MAX = 1.0                          # members of a significant group are calcifications down to the score at which the nulls expect one particle in its disc
diff -ru -x __pycache__ /tmp/reviewM/op/particles.py /tmp/reviewM/oct5/op5/particles.py
--- /tmp/reviewM/op/particles.py	2026-11-21 15:29:30.543675224 +1100
+++ /tmp/reviewM/oct5/op5/particles.py	2026-11-21 16:13:15.316750708 +1100
@@ -23,7 +23,7 @@
 SMIN = -4.0       # grains below SMIN are not considered further
 RAD_MERGE = 4.0   # px at the coarser octave
 DELTA_COARSE = 3.45   # size-class prior (work/scripts/octpaint.py): a coarse particle (octaves 2-3) of score S is as often calcium as a fine one of score S - 3.45
-S_OBJ = np.log(12.0)   # a host is an object when it is itself a detected calcification (S >= ln 12, operator.MC_THRESHOLD)
+S_OBJ = np.log(15.0)   # a host is an object when it is itself a detected calcification (S >= ln 15, operator.MC_THRESHOLD)
 
 
 def tail_fit(v, t0=T0):
@@ -71,7 +71,7 @@
         h = o[:, C['h0']].astype(int); ab |= (h >= 0) & (o[h, C['leak']] == 0)
     if cross in ('S', 'sig'):
         smin = S_OBJ if cross == 'sig' else -np.inf
-        for c in ('h1', 'h2', 'h3'):
+        for c in ('h1', 'h2', 'h3', 'h4'):
             h = o[:, C[c]].astype(int)
             ab |= (h >= 0) & (S[h] >= S) & (S[h] >= smin) & (o[h, C['leak']] == 0)
     return S, alive & ~ab, fits
```

Notes on the edits:
- `detect.py`: the per-row host fill was `*[np.full(n, -1.0)]*3`. With `h4` added to COLS and that fill left at 3, the
  table would have had 18 columns for 19 names, and the host loop would have written column `hc+3` out of range. It is now
  `*(N_OCT-1)`. The host loop (`hc+k-j-1`, `range(N_OCT)`) and the down-sampling (`k < N_OCT-1`) already scale with N_OCT.
  Other per-octave quantities need no edit: `erode=max(4, 30//f)` gives 4 at f=16; the skin band `MARGIN_MM + w*f*px` is
  7.6 mm at octave 4; RB=24 gives a 55 mm body window at octave 4; `[np.zeros(0)]*3` counts the 3 lengths, not octaves.
- The crop multiple `q = 2**N_OCT` becomes 32. The down2 chain only needs `2**(N_OCT-1)` = 16 for 5 octaves.
- `particles.py`: `score()` and `merge_octaves()` loop over N_OCT / `f.max()`. `evidence()` (`oct >= 2`) applies to
  octave 4 as well. The comparison with S_OBJ uses S before `evidence()` (as in the delivered code).
- `operator.py`: `MC_THRESHOLD = ln 15` also changes the member rule (`MC_THRESHOLD - ln mu1`) and the harness's mc count.
- Grep of all files for 4 octaves / 12 cells / `oct == 3` / `range(4)` / `h3`: no other functional use. The text "ln 12"
  still appears in comments and docstrings (operator.py lines 11 and 128, particles.py line 12) and "octaves 2-3" in the
  DELTA_COARSE comment. I did not edit these.

## 2. Sanity check (woman w18, 4 images, grains recomputed: `oct5_one.py` + `oct5_sanity.py`)

The harness cannot be limited to some women, so `oct5_one.py` loads `operator.py` the way the harness does and calls `analyse()` on each image.
- The unmodified `/tmp/reviewM/op` with the detect path gives grain tables identical (`np.array_equal`) to the cached tables
  in `/tmp/reviewM/cache` for all 4 images. So base.json (made from the cache) matches the --detect path.
- **op5 vs op4, grains with oct <= 3: NOT identical on the 2 recent images.**
  - w18 CC_recent: the crop starts 16 px earlier (x0 1104 -> 1088, because x1 is at the image border); geo grid 91 -> 92 columns.
    Of 16 619 matched (y, x, oct) grains, 14 922 have identical W/T8/T15/T30. 18 grains are only in op4 (W <= 4.65) and 8 only
    in op5 (W <= 5.97). On matched grains the largest differences are |dW| 0.33 and |dT| 1.57, and body area/extent and leak
    flags change.
  - w18 MLO_recent: the crop ends 16 rows earlier (y1 3324 -> 3308, which cuts 16 more breast rows at the image border) and
    starts 16 px earlier in x. Only 31 of 19 553 matched grains are identical; 148 grains are only in op4 and 139 only in op5
    (W up to 6.2 / 5.4); |dT| up to 1.55; dyn differs up to 4.8.
  - w18 CC_prior and MLO_prior: the crop is unchanged and the grains are identical.
  - Why: `_fit` rounds the crop to a multiple of 32 instead of 16. It extends the crop to the other side, or trims it when it
    does not fit, which then cuts breast pixels at the border. The Gaussian filters see a different border, and the
    level-conditional noise scale (`level_sigma`, quantiles over all breast pixels) changes, so J changes everywhere a little.
    The breast grid `geo` (off, d) shifts by one cell. `oct5_crop.py`: **105 of 152 images** get a different crop with
    q = 32.
  - Material: yes. On w18 these small changes alone flip outcomes (section 5): a missed target becomes found and a false
    region disappears. op4q32 (4 octaves, crop multiple 32) reproduces both.
- **op5q16 vs op4: identical** for all grains with oct <= 3 on all 4 images (same y, x, W, dyn, T8/T15/T30, body columns).
  The scores of octaves 0-3 are then identical too, because `score()` is per octave.

## 3. Counts

| run | regions missed | false regions | women missed | false women | regions on priors | mc answers |
|---|---|---|---|---|---|---|
| base (4 octaves) | 4 | 15 | 0 | 3 (w10 w12 w38) | 34 | 1230 |
| op5 (5 octaves, as specified, crop multiple 32) | 4 | 17 | 0 | 3 (w10 w12 w38) | 35 | 1170 |
| op5q16 (5 octaves, crop of the delivered operator) | 5 | 17 | 0 | 4 (w10 w12 w36 w38) | 34 | 1186 |

Harness detail lines:
- op5: `w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w17:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w25:MLO:FALSE1 w27:MLO:MISS1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w38:CC_:FALSE3`
- op5q16: `... w18:CC_:MISS1 w18:MLO:FALSE1 ... w25:MLO:FALSE1 w27:MLO:MISS1 ... w36:MLO:FALSE1 w38:CC_:FALSE1` (the rest as in base)

No crash in either run (exit 0).

## 4. Lost / gained / changed answer regions vs base (`oct5_compare.py`)

Regions on the same image are matched within 5 mm. The classification follows harness.evaluate: found = the highest-final
region within 2 mm of a target; false = any other region on a recent image; prior = any region on a prior image.

### op5 (as specified)
Target and false-region changes:
- GAINED w18 CC_recent (1445,2054), final 1.45: **found target** (the base miss). Caused by the crop change: op4q32
  gives the same region, final 1.46.
- LOST w18 MLO_recent (1597,2055), final 0.48: **false region removed**. Caused by the crop change: also absent in op4q32.
- LOST w27 MLO_recent (2188,1467), final 2.85: **found target lost** (new miss). Caused by octave 4: same in op5q16 (section 5b).
- GAINED w25 MLO_recent (1326,1172), final 12.17 (single-view score 0.14; the final comes from the two-view pair): **false**.
  Same in op5q16.
- GAINED w38 CC_recent (2150,2356), final 1.11: **false**. Caused by the crop change: op4q32 gives it too, op5q16 does not.
- GAINED w38 CC_recent (1702,2396), final 0.11: **false**. Present only in op5: not in op4q32, not in op5q16.

Regions on priors:
- Gained: w01 CC_prior (3166,3302) 1.65; w14 CC_prior (1338,713) 0.75; w14 MLO_prior (2006,624) 0.75; w28 CC_prior
  (2494,1235) 0.10.
- Lost: w06 MLO_prior (3223,3315) 0.86; w38 CC_prior (1889,2252) 3.55; w38 MLO_prior (2400,2646) 0.26.

Final changed by more than 0.05 (class unchanged): see the raw list in the appendix. On recent images:
- found targets: w01 CC/MLO 4.14->4.08; w15 CC 11.12->9.87; w15 MLO 6.86->7.30; w18 MLO (1975,2220) 0.53->1.45;
  w21 CC/MLO 8.37->8.67; w23 CC/MLO 15.55->16.30; w27 CC 2.85->2.18; w34 MLO 4.18->4.25.
- false regions: w09 CC (1807,1469) 1.81->0.93; w14 MLO 0.50->0.25; w21 MLO (3061,1313) 0.83->1.33; the three w34 CC false
  regions +0.06/+0.07.

### op5q16 (octaves 0-3 identical to base)
- LOST w27 MLO_recent (2188,1467), final 2.85: **found target lost**.
- GAINED w25 MLO_recent (1326,1172), final 12.18: **false**.
- GAINED w36 MLO_recent (2468,445), final 0.12: **false** (w36 becomes a false woman).
- Priors: gained w28 CC_prior (2494,1235) 0.10; lost w38 CC_prior (1889,2252) 3.55.
- Final changed by more than 0.05:
  - recent images: w09 CC false 1.81->1.46; w11 CC found 2.87->2.93; w27 CC found 2.85->2.18; w31 CC/MLO found 0.47->0.39.
  - priors: w18 MLO, w30 CC/MLO, w31 CC, w38 CC/MLO.
- All six listed base false regions and both missed targets are unchanged in op5q16. Their finals differ by at most 0.05.

## 5. Places (`oct5_places.py`; A = 4-octave operator, B = 5-octave)

Conventions:
- S0 = score before `evidence()`; S = after.
- barea is in mm2 and bext in mm.
- Status codes: [P] = particle. merge(i) = removed by merge across octaves, by grain i. res = resolution criterion.
  host:hK(i) = host absorption by grain i, K octaves coarser.
- "A particles -> their grain in B" gives each 4-octave particle within 3 mm and the same (y, x, oct) grain in B.

### 5a. Summary per place

op5q16 is the clean octave-4 effect; op5 is the specified operator, which also includes the crop change.

- **w18 MLO_recent (1597,2055), false.**
  - Octave-4 grain (1588,2056), d 0.67 mm: W 12.90, T8/15/30 11.25/12.90/12.90, leak 0, body 10.0 mm2 / ext 3.4 mm.
    S0 2.63 / S -0.82 in op5q16; S0 2.89 / S -0.56 in op5. S0 is below ln 15 = 2.71 in op5q16, so it cannot be a host
    there. It is removed by merge (op5q16: by the octave-1 grain, S0 10.87; op5: by an octave-3 grain).
  - op5q16: the 3 particles (o0 S 7.87, o1 10.87, o1 4.80) stay particles; the group stays (score 1.08).
  - op5: **the region disappears, but not through octave 4.** The octave-3 grain (1592,2060), W 21.8, was removed in A by
    merge with the octave-1 grain (S0 10.87 > 10.54). In op5 its S0 rises to 11.28 because T15 changes 21.80 -> 20.34 and
    the octave-3 T8 cell changes N 29 -> 28, b 1.085 -> 1.036. It now outranks the octave-1 grain (11.13). By merge across
    octaves (radius 32 px) it removes all 3 fine particles. The group is gone, leaving 1 particle. op4q32 does the same.
- **w38 CC_recent (1859,2891), false.**
  - Octave-4 grain (1848,2886), d 0.86: W 4.77-4.84, T 4.8/4.8/4.8, S0 -2.05 (op5q16) / -2.07 (op5), S about -5.5,
    leak 0, body 30.1 mm2 / ext 7.8 mm. Removed by merge (by the o0 grain, S0 14.1).
  - The 3 particles are unchanged. The region stays: final 0.66 -> 0.70 (op5), change below 0.05 in op5q16.
- **w31 MLO_recent (668,2477), false.** No octave-4 grain within 3 mm. All 6 particles are unchanged. The region stays.
- **w34 CC_recent (2069,1566), false.**
  - Octave-4 grain (2068,1580), d 1.02: W 5.86, T 3.81/4.19/4.23, S0 -3.37, S -6.82, leak 0, body 13.8 mm2 / ext 4.5 mm.
    Removed by merge (by the o1 grain, S0 2.28).
  - The 4 particles are unchanged. The region stays.
- **w34 CC_recent (1768,1646), false.** No octave-4 grain within 3 mm. The 4 particles are unchanged. The region stays.
- **w21 MLO_recent (3061,1313), false.**
  - Octave-4 grain (3044,1288), d 2.16: W 4.6, dyn 2.8, T 2.8/2.8/4.6, S0 -3.75, S -7.2, leak 0, body 8.8-10.0 mm2 /
    ext 3.4 mm. Removed by merge (by the o0 grain, S0 24).
  - The 4 particles are unchanged. The region stays. Final 0.83 -> 1.33 in op5 (group score 1.43 -> 1.93, crop effect);
    unchanged in op5q16.
- **w18 CC_recent, missed target** (component centroid (1439,2031), area 157.8 mm2).
  - Octave-4 grain (1432,2056), d 1.82: W 9.89, dyn 6.29, T 6.26/7.65/9.89, S0 -0.09 (op5q16) / -0.54 (op5),
    S -3.5 / -4.0, leak 0, body 60.2 mm2 / ext 13.4 mm. Removed by merge (by the o2 grain (1454,2054)). It hosts nothing
    because its S0 is below ln 15.
  - op5q16: still missed. Particles with S >= -3 inside the target are the same 3 in A and B:
    (1473,1991) o0 S 2.66; (1454,2054) o2 S 2.07; (1420,2052) o3 S -0.02.
  - op5: **found** (group (1445,2054), k 4, s -3, r 1.4, score 1.10, final 1.45), not through octave 4.
    - The octave-3 T8 cell goes from N 29 to 30 grains. That crosses `tail_fit`'s 30-grain rule: b changes from the
      fallback 0.58 x 1.25 = 0.73 to the fitted value 1.55.
    - The octave-3 grain (1420,2052) drops from S0 3.43 to 0.36. It now loses the merge to the o0 grain (1446,2038),
      S0 3.08, and the o0 grains become particles.
    - Particles with S >= -3 inside the target in op5: 5 — (1446,2038) o0 3.08; (1443,2066) o0 -1.87; (1473,1991) o0 2.66;
      (1438,2060) o0 -0.61; (1454,2054) o2 1.78.
    - op4q32 also finds it (final 1.46).
- **w09 CC_recent, missed target** (centroid (888,233), area 375.8 mm2). No octave-4 grain within 3 mm. Still missed in
  both. Particles with S >= -3 inside the target are the same 3 in A, op5 and op5q16: (930,183) o0 S 4.5-4.6;
  (890,213) o0 -0.54; (858,176) o1 7.1-7.7.
- **w09 MLO_recent weak found target** (base region (2018,420), final 0.08).
  - Octave-4 grain (2036,440), d 1.83: W 13.85 (op5q16) / 12.46 (op5), T 11.7/11.7/12.2 (op5q16), S0 4.51 / 3.63,
    S 1.06 / 0.18, leak 0, body 8.8 mm2 / ext 4.5 mm. Its S0 is at least ln 15, so it qualifies as a host. It hosts none of
    the 3 group particles (their peaks are not in its body). It is removed by merge (by the o1 grain, S0 28.5).
  - Group unchanged (score 0.68, k 3); final 0.08 in both.

At these 9 places, no octave-4 grain absorbs any 4-octave particle by host absorption. Every octave-4 grain found there is
itself removed by merge across octaves by a finer grain with a higher S0.

### 5b. The target lost through octave 4: w27 MLO_recent (2188,1467) (op5q16 and op5)
- Octave-4 grain (2180,1480): W 18.28, dyn 15.39, T 13.27/15.39/15.63, S0 6.16, S 2.71, leak 0, body 16.3 mm2 /
  ext 5.6 mm. It is removed by merge by the o0 grain (2185,1470), S0 10.02.
- Even so, it host-absorbs (rule `h4`) two of the three group members: o0 (2200,1467), S0 4.52, and o0 (2179,1463),
  S0 4.96. Host absorption does not require the host to be a particle itself.
- The group of 3 (score 0.87) disappears and the target is missed.
- This is the mechanism of the hypothesis (one octave-4 grain absorbing finer grains), here acting on a found target.

### 5c. Host absorption by octave-4 grains on the 8 place images (op5q16)

| image | octave-4 grains | with S0 >= ln 15 | of those, leak 0 | grains host-absorbed by an octave-4 grain | of those, would otherwise be particles |
|---|---|---|---|---|---|
| w18 MLO_recent | 49 | 0 | 0 | 0 | 0 |
| w18 CC_recent | 49 | 2 | 2 | 20 | 0 |
| w38 CC_recent | 54 | 4 | 3 | 12 | 1 |
| w31 MLO_recent | 99 | 2 | 1 | 31 | 0 |
| w34 CC_recent | 140 | 0 | 0 | 0 | 0 |
| w21 MLO_recent | 136 | 0 | 0 | 0 | 0 |
| w09 CC_recent | 85 | 0 | 0 | 0 | 0 |
| w09 MLO_recent | 114 | 1 | 1 | 10 | 0 |

### 5d. The other new false regions (op5q16)
- w25 MLO_recent (1326,1172): the same 3 particles with the same S in A and B ((1322,1173) o0 4.92; (1317,1163) o0 -2.46;
  (1338,1180) o1 -2.49). No octave-4 grain within 3 mm. The group test changes because of the other particles of the image
  entering the nulls (n(s), m); the geo is identical in op5q16. Single-view score 0.14; final 12.18 through the two-view pair.
- w36 MLO_recent (2468,445): the same 4 particles in A and B; group score 0.51 -> 0.72 (same cause); final 0.12, above 0.

## 6. Run time
- The harness does not record time per woman.
- Wall time of the whole run: op5 1076 s; op5q16 677 s. Each was 38 women with `--procs 3`, on a machine at load average
  about 22, with two other harness sweeps (cfg/SD_S_13.5, cfg/TOL_V_30.0) running at the same time. That is about 85 s and
  53 s per woman per worker on average.
- Per image with `oct5_one.py` (one process, same load), 5 octaves: 4.5-15.4 s for detection + analyse. The first image of a
  fresh operator directory took 41-44 s, which includes numba compilation into that directory's cache. The 4-octave operator
  on the same images took 12-21 s.

## 7. Other observations
- Crop multiple: with `q = 2**N_OCT` = 32, 105 of 152 images get a different crop (`oct5_crop.py`, list in
  /tmp/reviewM/oct5/crop.txt). Most often 16 more breast rows/columns are trimmed at the image border where the breast
  touches it. Sometimes the crop start moves by 16 px. This changes the noise scale and grains at octaves 0-3 on those
  images, and it accounts for part of the op5 changes (the w18 gain and loss, w38 CC (2150,2356), w38 MLO_prior
  (2400,2646), w21 MLO final).
- The `tail_fit` 30-grain rule is a discontinuity. On w18 CC_recent one grain more in the octave-3 T8 cell (29 -> 30)
  doubles b (0.73 -> 1.55).
- Octave-4 cells usually have fewer than 30 grains above T0. The T8 cell had N < 30 in 12 of the 13 images inspected
  (N = 4-29). The T15 cell had N < 30 in 5 of 13, and T30 in 3 of 13. Those cells take b from octave 3 x 1.25.
- `level_sigma` at octave 4: on w18 CC_recent (10 037 breast px at octave 4) every level class has fewer than 200 samples
  after `[::3]`, so the anamorphosis falls back to a single global noise scale. w34 CC_recent and w09 MLO_recent
  (about 20 000 px) keep all 24 classes.
- Octave-4 scores are low at the places: S0 from -3.8 to 6.2, and S = S0 - 3.45 because `evidence()` treats octave 4 as
  coarse. Every octave-4 grain inspected was removed by merge across octaves (radius 4 x 16 px = 4.5 mm) by a finer grain
  with a higher S0. Its body nonetheless still absorbs finer grains when S0 >= ln 15 and leak = 0 (w27 MLO).
- `ln 15` lowers the mc count (1230 -> 1170 / 1186) and raises the host threshold S_OBJ for octaves 1-3 as well.

## Appendix A. Raw sanity output (`oct5_sanity.py`)

op4 (delivered, --detect path) = A vs op5 = B; last line per image: A vs cache

```
('w18', 'CC_recent') off A (np.int64(336), np.int64(1104)) off B (np.int64(336), np.int64(1088)) grid A (170, 91) grid B (170, 92) grains A 16637 B 16676 time A 16s B 44s oct4 grains B 49
  A vs B: oct<=3 grains A 16637 B 16627 matched 16619 (W,T8,T15,T30 identical: 14922) only A 18 only B 8; per octave (A, B, matched) {0: (13080, 13080, 13080), 1: (2654, 2651, 2649), 2: (691, 685, 681), 3: (212, 211, 209)}
    max |diff| on matched: W=0.327 dyn=0.327 T8=1.57 T15=1.5 T30=1.54 cg=15.8 barea=9.14e+03 bext=196 leak=1
    unmatched W max: A 4.654666900634766  B 5.968748092651367
   cache: equal to A
('w18', 'MLO_recent') off A (np.int64(12), np.int64(1200)) off B (np.int64(12), np.int64(1184)) grid A (207, 85) grid B (206, 86) grains A 19701 B 19741 time A 21s B 15s oct4 grains B 49
  A vs B: oct<=3 grains A 19701 B 19692 matched 19553 (W,T8,T15,T30 identical: 31) only A 148 only B 139; per octave (A, B, matched) {0: (15323, 15309, 15226), 1: (3299, 3295, 3261), 2: (859, 867, 847), 3: (220, 221, 219)}
    max |diff| on matched: W=0.133 dyn=4.84 T8=1.55 T15=1.54 T30=1.51 cg=18.5 barea=6.57e+04 bext=392 leak=1
    unmatched W max: A 6.193471908569336  B 5.3797760009765625
   cache: equal to A
('w18', 'CC_prior') off A (np.int64(586), np.int64(1919)) off B (np.int64(586), np.int64(1919)) grid A (170, 88) grid B (170, 88) grains A 16555 B 16624 time A 12s B 8s oct4 grains B 69
  A vs B: oct<=3 grains A 16555 B 16555 matched 16555 (W,T8,T15,T30 identical: 16555) only A 0 only B 0; per octave (A, B, matched) {0: (12979, 12979, 12979), 1: (2666, 2666, 2666), 2: (709, 709, 709), 3: (201, 201, 201)}
    max |diff| on matched: none
   cache: equal to A
('w18', 'MLO_prior') off A (np.int64(12), np.int64(2006)) off B (np.int64(12), np.int64(2006)) grid A (254, 82) grid B (254, 82) grains A 20536 B 20576 time A 13s B 11s oct4 grains B 40
  A vs B: oct<=3 grains A 20536 B 20536 matched 20536 (W,T8,T15,T30 identical: 20536) only A 0 only B 0; per octave (A, B, matched) {0: (15987, 15987, 15987), 1: (3449, 3449, 3449), 2: (853, 853, 853), 3: (247, 247, 247)}
    max |diff| on matched: none
   cache: equal to A
```

op4 = A vs op5q16 = B

```
('w18', 'CC_recent') off A (np.int64(336), np.int64(1104)) off B (np.int64(336), np.int64(1104)) grid A (170, 91) grid B (170, 91) grains A 16637 B 16686 time A 16s B 41s oct4 grains B 49
  A vs B: oct<=3 grains A 16637 B 16637 matched 16637 (W,T8,T15,T30 identical: 16637) only A 0 only B 0; per octave (A, B, matched) {0: (13080, 13080, 13080), 1: (2654, 2654, 2654), 2: (691, 691, 691), 3: (212, 212, 212)}
    max |diff| on matched: none
('w18', 'MLO_recent') off A (np.int64(12), np.int64(1200)) off B (np.int64(12), np.int64(1200)) grid A (207, 85) grid B (207, 85) grains A 19701 B 19750 time A 21s B 14s oct4 grains B 49
  A vs B: oct<=3 grains A 19701 B 19701 matched 19701 (W,T8,T15,T30 identical: 19701) only A 0 only B 0; per octave (A, B, matched) {0: (15323, 15323, 15323), 1: (3299, 3299, 3299), 2: (859, 859, 859), 3: (220, 220, 220)}
    max |diff| on matched: none
('w18', 'CC_prior') off A (np.int64(586), np.int64(1919)) off B (np.int64(586), np.int64(1919)) grid A (170, 88) grid B (170, 88) grains A 16555 B 16624 time A 12s B 8s oct4 grains B 69
  A vs B: oct<=3 grains A 16555 B 16555 matched 16555 (W,T8,T15,T30 identical: 16555) only A 0 only B 0; per octave (A, B, matched) {0: (12979, 12979, 12979), 1: (2666, 2666, 2666), 2: (709, 709, 709), 3: (201, 201, 201)}
    max |diff| on matched: none
('w18', 'MLO_prior') off A (np.int64(12), np.int64(2006)) off B (np.int64(12), np.int64(2006)) grid A (254, 82) grid B (254, 82) grains A 20536 B 20576 time A 13s B 12s oct4 grains B 40
  A vs B: oct<=3 grains A 20536 B 20536 matched 20536 (W,T8,T15,T30 identical: 20536) only A 0 only B 0; per octave (A, B, matched) {0: (15987, 15987, 15987), 1: (3449, 3449, 3449), 2: (853, 853, 853), 3: (247, 247, 247)}
    max |diff| on matched: none
```

## Appendix B. Harness logs

op5 (`/tmp/reviewM/oct5/oct5.log`)

```
op5 | missed 4 | false 17 | women missed 0 [] | false women 3 ['w10', 'w12', 'w38'] | regions on priors 35 | mc answers (S>=thr, before member rule) 1170
    w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w17:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w25:MLO:FALSE1 w27:MLO:MISS1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w38:CC_:FALSE3
exit 0 wall 1076s
```

op5q16 (`/tmp/reviewM/oct5/oct5q16.log`)

```
op5q16 | missed 5 | false 17 | women missed 0 [] | false women 4 ['w10', 'w12', 'w36', 'w38'] | regions on priors 34 | mc answers (S>=thr, before member rule) 1186
    w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w25:MLO:FALSE1 w27:MLO:MISS1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w36:MLO:FALSE1 w38:CC_:FALSE1
exit 0 wall 677s
```

## Appendix C. `oct5_compare.py` output

base vs op5

```
base: missed 4 | false 15 | women missed 0 [] | false women 3 ['w10', 'w12', 'w38'] | regions on priors 34 | mc answers 1230
    w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w38:CC_:FALSE1
variant: missed 4 | false 17 | women missed 0 [] | false women 3 ['w10', 'w12', 'w38'] | regions on priors 35 | mc answers 1170
    w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w17:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w25:MLO:FALSE1 w27:MLO:MISS1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w38:CC_:FALSE3
CHANGED w01 CC_recent  (2126,2960)->(2126,2960) [0.0 mm] final 4.14->4.08 k 4->4 s 3.0->3.0 r 2.0->2.0  [found#1]->[found#1]
CHANGED w01 MLO_recent (1430,2724)->(1430,2724) [0.0 mm] final 4.14->4.08 k 3->3 s 0.0->0.0 r 1.0->1.0  [found#1]->[found#1]
GAINED  w01 CC_prior   (3166,3302) final 1.65 score 2.25 k 5 s -1.5 r 2.8  [prior]
CHANGED w06 CC_prior   (293,3185)->(293,3185) [0.0 mm] final 0.86->0.28 k 7->7 s -3.0->-3.0 r 5.6->5.6  [prior]->[prior]
LOST    w06 MLO_prior  (3223,3315) final 0.86 score 0.70 k 3 s 9.0 r 2.8  [prior]
CHANGED w09 CC_recent  (1807,1469)->(1812,1464) [0.5 mm] final 1.81->0.93 k 7->6 s -3.0->-3.0 r 4.0->2.8  [false]->[false]
CHANGED w09 MLO_prior  (2922,1448)->(2919,1451) [0.3 mm] final 1.69->0.72 k 9->8 s -3.0->-3.0 r 4.0->4.0  [prior]->[prior]
CHANGED w10 CC_prior   (1315,2140)->(1315,2140) [0.0 mm] final 1.50->1.43 k 3->3 s -1.5->-1.5 r 2.0->2.0  [prior]->[prior]
CHANGED w10 MLO_prior  (1932,1846)->(1932,1846) [0.0 mm] final 1.50->1.43 k 3->3 s 1.5->1.5 r 2.0->2.0  [prior]->[prior]
CHANGED w14 MLO_recent (2386,1298)->(2386,1298) [0.0 mm] final 0.50->0.25 k 6->6 s -1.5->-1.5 r 5.6->5.6  [false]->[false]
GAINED  w14 CC_prior   (1338,713) final 0.75 score 0.21 k 6 s -3.0 r 5.6  [prior]
GAINED  w14 MLO_prior  (2006,624) final 0.75 score 1.06 k 5 s -3.0 r 2.8  [prior]
CHANGED w15 CC_recent  (1423,2466)->(1422,2466) [0.0 mm] final 11.12->9.87 k 15->14 s -3.0->-3.0 r 4.0->4.0  [found#1]->[found#1]
CHANGED w15 MLO_recent (1764,2260)->(1764,2260) [0.0 mm] final 6.86->7.30 k 12->12 s -3.0->-3.0 r 4.0->4.0  [found#1]->[found#1]
CHANGED w15 CC_prior   (1472,2315)->(1472,2315) [0.0 mm] final 10.90->11.21 k 10->10 s -3.0->-3.0 r 2.8->2.8  [prior]->[prior]
CHANGED w15 MLO_prior  (1985,2198)->(1985,2198) [0.0 mm] final 10.90->11.21 k 12->12 s -3.0->-3.0 r 8.0->8.0  [prior]->[prior]
CHANGED w17 CC_prior   (1832,1338)->(1831,1340) [0.1 mm] final 3.18->2.66 k 8->7 s 0.0->0.0 r 8.0->8.0  [prior]->[prior]
CHANGED w17 MLO_prior  (2140,1106)->(2140,1106) [0.0 mm] final 3.18->2.66 k 7->7 s -3.0->-3.0 r 1.4->1.4  [prior]->[prior]
GAINED  w18 CC_recent  (1445,2054) final 1.45 score 1.10 k 4 s -3.0 r 1.4  [found#1]
LOST    w18 MLO_recent (1597,2055) final 0.48 score 1.08 k 3 s 4.5 r 1.4  [false]
CHANGED w18 MLO_recent (1975,2220)->(1975,2220) [0.0 mm] final 0.53->1.45 k 4->4 s -1.5->-1.5 r 2.8->2.8  [found#1]->[found#1]
CHANGED w18 MLO_prior  (2329,2907)->(2329,2907) [0.0 mm] final 0.24->0.30 k 4->4 s -3.0->-3.0 r 2.0->2.0  [prior]->[prior]
CHANGED w21 CC_recent  (1244,514)->(1244,514) [0.0 mm] final 8.37->8.67 k 11->11 s -3.0->-3.0 r 8.0->8.0  [found#1]->[found#1]
CHANGED w21 MLO_recent (1936,455)->(1936,455) [0.0 mm] final 8.37->8.67 k 14->14 s -3.0->-3.0 r 4.0->4.0  [found#1]->[found#1]
CHANGED w21 MLO_recent (3061,1313)->(3061,1313) [0.0 mm] final 0.83->1.33 k 3->3 s 1.5->1.5 r 1.0->1.0  [false]->[false]
CHANGED w23 CC_recent  (1387,2467)->(1387,2467) [0.0 mm] final 15.55->16.30 k 9->9 s -1.5->-3.0 r 5.6->5.6  [found#1]->[found#1]
CHANGED w23 MLO_recent (1828,2114)->(1829,2113) [0.1 mm] final 15.55->16.30 k 16->17 s -3.0->-3.0 r 5.6->5.6  [found#1]->[found#1]
GAINED  w25 MLO_recent (1326,1172) final 12.17 score 0.14 k 3 s -3.0 r 1.4  [false]
CHANGED w27 CC_recent  (1804,1790)->(1804,1790) [0.0 mm] final 2.85->2.18 k 6->6 s -1.5->-1.5 r 2.8->2.8  [found#1]->[found#1]
LOST    w27 MLO_recent (2188,1467) final 2.85 score 0.87 k 3 s 4.5 r 1.4  [found#1]
GAINED  w28 CC_prior   (2494,1235) final 0.10 score 0.70 k 3 s -1.5 r 1.4  [prior]
CHANGED w30 CC_prior   (1464,850)->(1464,850) [0.0 mm] final 1.88->2.16 k 3->3 s 3.0->3.0 r 1.4->1.4  [prior]->[prior]
CHANGED w30 MLO_prior  (2326,684)->(2326,684) [0.0 mm] final 1.88->2.16 k 3->3 s -1.5->-1.5 r 1.4->1.4  [prior]->[prior]
CHANGED w31 CC_prior   (3210,3238)->(3210,3238) [0.0 mm] final 0.47->0.18 k 11->11 s -3.0->-3.0 r 5.6->5.6  [prior]->[prior]
CHANGED w34 CC_recent  (2877,1635)->(2877,1635) [0.0 mm] final 4.18->4.25 k 16->16 s -3.0->-3.0 r 8.0->8.0  [false]->[false]
CHANGED w34 CC_recent  (1768,1646)->(1768,1646) [0.0 mm] final 3.62->3.68 k 3->3 s 3.0->3.0 r 2.0->2.0  [false]->[false]
CHANGED w34 CC_recent  (2069,1566)->(2069,1566) [0.0 mm] final 2.80->2.87 k 4->4 s -3.0->-3.0 r 2.0->2.0  [false]->[false]
CHANGED w34 MLO_recent (2180,1461)->(2180,1461) [0.0 mm] final 4.18->4.25 k 4->4 s 1.5->1.5 r 2.0->2.0  [found#1]->[found#1]
CHANGED w35 MLO_prior  (1910,2412)->(1910,2412) [0.0 mm] final 0.26->0.34 k 3->3 s -3.0->-3.0 r 1.0->1.0  [prior]->[prior]
GAINED  w38 CC_recent  (2150,2356) final 1.11 score 1.72 k 4 s 0.0 r 2.0  [false]
GAINED  w38 CC_recent  (1702,2396) final 0.11 score 0.71 k 3 s 1.5 r 1.4  [false]
LOST    w38 CC_prior   (1889,2252) final 3.55 score 0.52 k 5 s -3.0 r 2.8  [prior]
CHANGED w38 CC_prior   (2305,2182)->(2303,2176) [0.5 mm] final 3.26->3.33 k 13->12 s -3.0->-3.0 r 8.0->8.0  [prior]->[prior]
LOST    w38 MLO_prior  (2400,2646) final 0.26 score 0.86 k 3 s 3.0 r 2.0  [prior]
CHANGED w38 MLO_prior  (2787,2234)->(2787,2234) [0.0 mm] final 3.55->3.33 k 4->4 s 6.0->6.0 r 1.4->1.4  [prior]->[prior]
CHANGED w38 MLO_prior  (2384,2262)->(2399,2202) [4.3 mm] final 2.02->2.46 k 5->10 s 3.0->-3.0 r 2.8->8.0  [prior]->[prior]
```

base vs op5q16

```
base: missed 4 | false 15 | women missed 0 [] | false women 3 ['w10', 'w12', 'w38'] | regions on priors 34 | mc answers 1230
    w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w38:CC_:FALSE1
variant: missed 5 | false 17 | women missed 0 [] | false women 4 ['w10', 'w12', 'w36', 'w38'] | regions on priors 34 | mc answers 1186
    w02:MLO:FALSE1 w03:MLO:MISS1 w09:CC_:MISS1 w09:CC_:FALSE1 w10:MLO:FALSE1 w11:MLO:MISS1 w12:CC_:FALSE1 w14:MLO:FALSE1 w17:MLO:FALSE1 w18:CC_:MISS1 w18:MLO:FALSE1 w21:MLO:FALSE1 w23:MLO:FALSE1 w25:MLO:FALSE1 w27:MLO:MISS1 w28:CC_:FALSE1 w31:MLO:FALSE1 w34:CC_:FALSE3 w36:MLO:FALSE1 w38:CC_:FALSE1
CHANGED w09 CC_recent  (1807,1469)->(1807,1469) [0.0 mm] final 1.81->1.46 k 7->7 s -3.0->-3.0 r 4.0->4.0  [false]->[false]
CHANGED w11 CC_recent  (2514,835)->(2514,835) [0.0 mm] final 2.87->2.93 k 5->5 s -3.0->-3.0 r 1.4->1.4  [found#1]->[found#1]
CHANGED w18 MLO_prior  (2329,2907)->(2329,2907) [0.0 mm] final 0.24->0.30 k 4->4 s -3.0->-3.0 r 2.0->2.0  [prior]->[prior]
GAINED  w25 MLO_recent (1326,1172) final 12.18 score 0.14 k 3 s -3.0 r 1.4  [false]
CHANGED w27 CC_recent  (1804,1790)->(1804,1790) [0.0 mm] final 2.85->2.18 k 6->6 s -1.5->-1.5 r 2.8->2.8  [found#1]->[found#1]
LOST    w27 MLO_recent (2188,1467) final 2.85 score 0.87 k 3 s 4.5 r 1.4  [found#1]
GAINED  w28 CC_prior   (2494,1235) final 0.10 score 0.70 k 3 s -1.5 r 1.4  [prior]
CHANGED w30 CC_prior   (1464,850)->(1464,850) [0.0 mm] final 1.88->2.16 k 3->3 s 3.0->3.0 r 1.4->1.4  [prior]->[prior]
CHANGED w30 MLO_prior  (2326,684)->(2326,684) [0.0 mm] final 1.88->2.16 k 3->3 s -1.5->-1.5 r 1.4->1.4  [prior]->[prior]
CHANGED w31 CC_recent  (1646,2659)->(1646,2659) [0.0 mm] final 0.47->0.39 k 3->3 s 3.0->3.0 r 4.0->4.0  [found#1]->[found#1]
CHANGED w31 MLO_recent (2656,2566)->(2656,2566) [0.0 mm] final 0.47->0.39 k 3->3 s 6.0->6.0 r 4.0->4.0  [found#1]->[found#1]
CHANGED w31 CC_prior   (3210,3238)->(3210,3238) [0.0 mm] final 0.47->0.18 k 11->11 s -3.0->-3.0 r 5.6->5.6  [prior]->[prior]
GAINED  w36 MLO_recent (2468,445) final 0.12 score 0.72 k 4 s -3.0 r 2.0  [false]
LOST    w38 CC_prior   (1889,2252) final 3.55 score 0.52 k 5 s -3.0 r 2.8  [prior]
CHANGED w38 CC_prior   (2305,2182)->(2303,2176) [0.5 mm] final 3.26->3.33 k 13->12 s -3.0->-3.0 r 8.0->8.0  [prior]->[prior]
CHANGED w38 MLO_prior  (2787,2234)->(2787,2234) [0.0 mm] final 3.55->3.33 k 4->4 s 6.0->6.0 r 1.4->1.4  [prior]->[prior]
CHANGED w38 MLO_prior  (2384,2262)->(2394,2207) [3.9 mm] final 2.02->1.25 k 5->9 s 3.0->-3.0 r 2.8->8.0  [prior]->[prior]
```

## Appendix D. `oct5_places.py` output

A = 4-octave (cached grains), B = op5

```

=== false: w18 MLO_recent at (1597,2055)
 A groups within 5 mm: ['(1597,2055) score=1.08 k=3 s=4.5 r=1.4']
 B groups within 5 mm: -
 B octave-4 grains within 3.0 mm: 1
    #19692 (1588,2056) d=0.67 o4 W=12.90 dyn=12.90 T8/15/30=11.25/12.90/12.90 S0=2.89 S=-0.56 leak=0 barea=10.04 bext=3.36 [merge(19473:o3,S0=11.28)]
 A particles within 3.0 mm: 3 -> their grain in B
   A #4 (1603,2055) d=0.42 o0 W=19.74 dyn=16.86 T8/15/30=6.56/9.67/16.86 S0=7.87 S=7.87 leak=1 barea=1.89 bext=2.38 [P]
     B #4 (1603,2055) d=0.42 o0 W=19.76 dyn=16.85 T8/15/30=6.60/9.71/16.85 S0=7.82 S=7.82 leak=1 barea=1.90 bext=2.38 [merge(19473:o3,S0=11.28)]
   A #15329 (1590,2042) d=0.99 o1 W=23.64 dyn=23.64 T8/15/30=7.10/13.05/23.64 S0=10.87 S=10.87 leak=0 barea=2.33 bext=2.24 [P]
     B #15315 (1590,2042) d=0.99 o1 W=23.74 dyn=23.74 T8/15/30=7.10/13.14/23.74 S0=11.13 S=11.13 leak=0 barea=2.33 bext=2.24 [merge(19473:o3,S0=11.28)]
   A #15333 (1598,2066) d=0.81 o1 W=16.92 dyn=10.51 T8/15/30=5.21/10.51/16.92 S0=4.80 S=4.80 leak=0 barea=0.22 bext=0.70 [P]
     B #15319 (1598,2066) d=0.81 o1 W=16.94 dyn=10.48 T8/15/30=5.16/10.48/16.94 S0=4.93 S=4.93 leak=0 barea=0.22 bext=0.70 [merge(19473:o3,S0=11.28)]
 B particles within 3.0 mm that are not A particles: 1
    #19473 (1592,2060) d=0.50 o3 W=21.84 dyn=21.84 T8/15/30=19.14/20.34/21.84 S0=11.28 S=7.83 leak=0 barea=2.20 bext=1.68 [P]

=== false: w38 CC_recent at (1859,2891)
 A groups within 5 mm: ['(1859,2891) score=1.26 k=3 s=3.0 r=1.4']
 B groups within 5 mm: ['(1859,2891) score=1.30 k=3 s=3.0 r=1.4']
 B octave-4 grains within 3.0 mm: 1
    #18348 (1848,2886) d=0.86 o4 W=4.84 dyn=4.84 T8/15/30=4.84/4.84/4.84 S0=-2.07 S=-5.52 leak=0 barea=30.11 bext=7.84 [merge(2:o0,S0=14.07)]
 A particles within 3.0 mm: 3 -> their grain in B
   A #2 (1858,2881) d=0.70 o0 W=17.38 dyn=17.38 T8/15/30=15.51/17.38/17.38 S0=14.15 S=14.15 leak=0 barea=0.06 bext=0.28 [P]
     B #2 (1858,2881) d=0.70 o0 W=17.29 dyn=17.29 T8/15/30=15.43/17.29/17.29 S0=14.07 S=14.07 leak=0 barea=0.06 bext=0.28 [P]
   A #3 (1866,2893) d=0.51 o0 W=16.50 dyn=16.50 T8/15/30=10.57/14.21/14.21 S0=7.87 S=7.87 leak=0 barea=0.06 bext=0.42 [P]
     B #3 (1866,2893) d=0.51 o0 W=16.40 dyn=16.40 T8/15/30=10.50/14.13/14.13 S0=7.83 S=7.83 leak=0 barea=0.06 bext=0.42 [P]
   A #14792 (1852,2900) d=0.75 o1 W=16.56 dyn=16.56 T8/15/30=4.95/11.07/16.56 S0=3.89 S=3.89 leak=0 barea=1.18 bext=1.96 [P]
     B #14601 (1852,2900) d=0.75 o1 W=16.62 dyn=16.62 T8/15/30=4.97/11.12/16.62 S0=3.84 S=3.84 leak=0 barea=1.18 bext=1.96 [P]
 B particles within 3.0 mm that are not A particles: 0

=== false: w31 MLO_recent at (668,2477)
 A groups within 5 mm: ['(668,2477) score=3.61 k=4 s=-1.5 r=1.4']
 B groups within 5 mm: ['(668,2477) score=3.57 k=4 s=-1.5 r=1.4']
 B octave-4 grains within 3.0 mm: 0
 A particles within 3.0 mm: 6 -> their grain in B
   A #2 (663,2471) d=0.55 o0 W=17.52 dyn=17.52 T8/15/30=7.24/10.70/15.61 S0=6.08 S=6.08 leak=0 barea=0.45 bext=1.12 [P]
     B #2 (663,2471) d=0.55 o0 W=17.52 dyn=17.52 T8/15/30=7.24/10.70/15.61 S0=6.08 S=6.08 leak=0 barea=0.45 bext=1.12 [P]
   A #7 (669,2465) d=0.84 o0 W=14.45 dyn=12.11 T8/15/30=8.25/12.11/12.54 S0=3.49 S=3.49 leak=0 barea=0.19 bext=0.70 [P]
     B #7 (669,2465) d=0.84 o0 W=14.45 dyn=12.11 T8/15/30=8.25/12.11/12.54 S0=3.49 S=3.49 leak=0 barea=0.19 bext=0.70 [P]
   A #237 (689,2502) d=2.29 o0 W=6.58 dyn=6.58 T8/15/30=6.58/6.58/6.58 S0=-2.58 S=-2.58 leak=0 barea=0.07 bext=0.35 [P]
     B #237 (689,2502) d=2.29 o0 W=6.58 dyn=6.58 T8/15/30=6.58/6.58/6.58 S0=-2.58 S=-2.58 leak=0 barea=0.07 bext=0.35 [P]
   A #23664 (676,2492) d=1.18 o1 W=14.00 dyn=14.00 T8/15/30=14.00/14.00/14.00 S0=8.40 S=8.40 leak=0 barea=0.18 bext=0.56 [P]
     B #23664 (676,2492) d=1.18 o1 W=14.00 dyn=14.00 T8/15/30=14.00/14.00/14.00 S0=8.40 S=8.40 leak=0 barea=0.18 bext=0.56 [P]
   A #23759 (664,2480) d=0.30 o1 W=7.64 dyn=7.64 T8/15/30=7.64/7.64/7.64 S0=-0.62 S=-0.62 leak=0 barea=1.53 bext=1.82 [P]
     B #23759 (664,2480) d=0.30 o1 W=7.64 dyn=7.64 T8/15/30=7.64/7.64/7.64 S0=-0.62 S=-0.62 leak=0 barea=1.53 bext=1.82 [P]
   A #24051 (658,2510) d=2.37 o1 W=5.69 dyn=5.69 T8/15/30=5.69/5.69/5.69 S0=-3.37 S=-3.37 leak=0 barea=0.18 bext=0.56 [P]
     B #24051 (658,2510) d=2.37 o1 W=5.69 dyn=5.69 T8/15/30=5.69/5.69/5.69 S0=-3.37 S=-3.37 leak=0 barea=0.18 bext=0.56 [P]
 B particles within 3.0 mm that are not A particles: 0

=== false: w34 CC_recent at (2069,1566)
 A groups within 5 mm: ['(2069,1566) score=0.41 k=4 s=-3.0 r=2.0']
 B groups within 5 mm: ['(2069,1566) score=0.43 k=4 s=-3.0 r=2.0']
 B octave-4 grains within 3.0 mm: 1
    #37792 (2068,1580) d=1.02 o4 W=5.86 dyn=5.86 T8/15/30=3.81/4.19/4.23 S0=-3.37 S=-6.82 leak=0 barea=13.80 bext=4.48 [merge(30065:o1,S0=2.28)]
 A particles within 3.0 mm: 4 -> their grain in B
   A #19 (2058,1577) d=1.09 o0 W=9.81 dyn=9.81 T8/15/30=4.05/7.38/9.81 S0=-0.71 S=-0.71 leak=0 barea=0.57 bext=1.47 [P]
     B #19 (2058,1577) d=1.09 o0 W=9.81 dyn=9.81 T8/15/30=4.05/7.38/9.81 S0=-0.71 S=-0.71 leak=0 barea=0.57 bext=1.47 [P]
   A #34 (2084,1560) d=1.13 o0 W=9.00 dyn=9.00 T8/15/30=4.73/5.48/9.00 S0=-1.82 S=-1.82 leak=0 barea=0.19 bext=1.12 [P]
     B #34 (2084,1560) d=1.13 o0 W=9.00 dyn=9.00 T8/15/30=4.73/5.48/9.00 S0=-1.82 S=-1.82 leak=0 barea=0.19 bext=1.12 [P]
   A #65 (2072,1559) d=0.53 o0 W=8.23 dyn=4.71 T8/15/30=4.22/4.71/8.23 S0=-2.87 S=-2.87 leak=0 barea=0.21 bext=1.12 [P]
     B #65 (2072,1559) d=0.53 o0 W=8.23 dyn=4.71 T8/15/30=4.22/4.71/8.23 S0=-2.87 S=-2.87 leak=0 barea=0.21 bext=1.12 [P]
   A #30065 (2062,1570) d=0.52 o1 W=12.91 dyn=12.91 T8/15/30=6.96/9.52/12.91 S0=2.28 S=2.28 leak=0 barea=0.27 bext=0.56 [P]
     B #30065 (2062,1570) d=0.52 o1 W=12.91 dyn=12.91 T8/15/30=6.96/9.52/12.91 S0=2.28 S=2.28 leak=0 barea=0.27 bext=0.56 [P]
 B particles within 3.0 mm that are not A particles: 0

=== false: w34 CC_recent at (1768,1646)
 A groups within 5 mm: ['(1768,1646) score=1.33 k=3 s=3.0 r=2.0']
 B groups within 5 mm: ['(1768,1646) score=1.33 k=3 s=3.0 r=2.0']
 B octave-4 grains within 3.0 mm: 0
 A particles within 3.0 mm: 4 -> their grain in B
   A #13 (1774,1652) d=0.59 o0 W=10.48 dyn=10.48 T8/15/30=10.48/10.48/10.48 S0=5.30 S=5.30 leak=0 barea=0.04 bext=0.28 [P]
     B #13 (1774,1652) d=0.59 o0 W=10.48 dyn=10.48 T8/15/30=10.48/10.48/10.48 S0=5.30 S=5.30 leak=0 barea=0.04 bext=0.28 [P]
   A #80 (1738,1642) d=2.12 o0 W=7.83 dyn=7.83 T8/15/30=5.93/5.93/7.83 S0=-3.43 S=-3.43 leak=1 barea=3.57 bext=3.43 [P]
     B #80 (1738,1642) d=2.12 o0 W=7.83 dyn=7.83 T8/15/30=5.93/5.93/7.83 S0=-3.43 S=-3.43 leak=1 barea=3.57 bext=3.43 [P]
   A #30061 (1766,1632) d=1.02 o1 W=13.82 dyn=13.82 T8/15/30=11.72/12.18/13.82 S0=7.54 S=7.54 leak=0 barea=0.18 bext=0.56 [P]
     B #30061 (1766,1632) d=1.02 o1 W=13.82 dyn=13.82 T8/15/30=11.72/12.18/13.82 S0=7.54 S=7.54 leak=0 barea=0.18 bext=0.56 [P]
   A #30069 (1764,1656) d=0.71 o1 W=11.61 dyn=11.61 T8/15/30=5.35/11.61/11.61 S0=3.56 S=3.56 leak=0 barea=0.25 bext=0.70 [P]
     B #30069 (1764,1656) d=0.71 o1 W=11.61 dyn=11.61 T8/15/30=5.35/11.61/11.61 S0=3.56 S=3.56 leak=0 barea=0.25 bext=0.70 [P]
 B particles within 3.0 mm that are not A particles: 0

=== false: w21 MLO_recent at (3061,1313)
 A groups within 5 mm: ['(3061,1313) score=1.43 k=3 s=1.5 r=1.0']
 B groups within 5 mm: ['(3061,1313) score=1.93 k=3 s=1.5 r=1.0']
 B octave-4 grains within 3.0 mm: 1
    #27693 (3044,1288) d=2.16 o4 W=4.63 dyn=2.76 T8/15/30=2.76/2.76/4.63 S0=-3.76 S=-7.21 leak=0 barea=10.04 bext=3.36 [merge(0:o0,S0=24.05)]
 A particles within 3.0 mm: 4 -> their grain in B
   A #0 (3060,1309) d=0.29 o0 W=24.90 dyn=24.90 T8/15/30=21.48/22.49/24.90 S0=23.94 S=23.94 leak=0 barea=0.05 bext=0.28 [P]
     B #0 (3060,1309) d=0.29 o0 W=24.89 dyn=24.89 T8/15/30=21.48/22.48/24.89 S0=24.05 S=24.05 leak=0 barea=0.05 bext=0.28 [P]
   A #6 (3056,1315) d=0.38 o0 W=18.18 dyn=18.18 T8/15/30=12.46/18.18/18.18 S0=11.72 S=11.72 leak=0 barea=0.07 bext=0.35 [P]
     B #6 (3056,1315) d=0.38 o0 W=18.16 dyn=18.16 T8/15/30=12.45/18.16/18.16 S0=11.68 S=11.68 leak=0 barea=0.07 bext=0.35 [P]
   A #20714 (3068,1314) d=0.54 o1 W=11.14 dyn=5.91 T8/15/30=5.91/11.14/11.14 S0=2.31 S=2.31 leak=0 barea=0.92 bext=1.54 [P]
     B #20663 (3068,1314) d=0.54 o1 W=11.19 dyn=5.93 T8/15/30=5.93/11.19/11.19 S0=2.36 S=2.36 leak=0 barea=0.92 bext=1.54 [P]
   A #25782 (3050,1282) d=2.35 o2 W=7.34 dyn=7.34 T8/15/30=5.54/7.34/7.34 S0=-2.23 S=-5.68 leak=0 barea=0.86 bext=1.40 [P]
     B #25747 (3050,1282) d=2.35 o2 W=7.25 dyn=7.25 T8/15/30=5.42/7.25/7.25 S0=-2.39 S=-5.84 leak=0 barea=0.86 bext=1.40 [P]
 B particles within 3.0 mm that are not A particles: 0

=== missed target: w18 CC_recent at (1439,2031) [target component #1, area 157.8 mm2]
 A groups within 5 mm: -
 B groups within 5 mm: ['(1445,2054) score=1.10 k=4 s=-3.0 r=1.4']
 B octave-4 grains within 3.0 mm: 1
    #16629 (1432,2056) d=1.82 o4 W=9.89 dyn=6.29 T8/15/30=6.26/7.65/9.89 S0=-0.54 S=-3.99 leak=0 barea=60.21 bext=13.44 [merge(15733:o2,S0=5.23)]
 A particles within 3.0 mm: 2 -> their grain in B
   A #15736 (1454,2054) d=1.88 o2 W=15.85 dyn=15.85 T8/15/30=6.13/13.95/15.85 S0=5.52 S=2.07 leak=0 barea=5.10 bext=3.92 [P]
     B #15733 (1454,2054) d=1.88 o2 W=15.85 dyn=15.85 T8/15/30=6.13/13.95/15.85 S0=5.23 S=1.78 leak=0 barea=5.10 bext=3.92 [P]
   A #16431 (1420,2052) d=2.01 o3 W=10.61 dyn=10.61 T8/15/30=8.96/10.61/10.61 S0=3.43 S=-0.02 leak=0 barea=2.20 bext=2.24 [P]
     B #16422 (1420,2052) d=2.01 o3 W=10.61 dyn=10.61 T8/15/30=8.96/10.61/10.61 S0=0.36 S=-3.09 leak=0 barea=2.20 bext=2.24 [merge(9:o0,S0=3.08)]
 B particles within 3.0 mm that are not A particles: 5
    #9 (1446,2038) d=0.69 o0 W=11.24 dyn=11.24 T8/15/30=7.87/11.24/11.24 S0=3.08 S=3.08 leak=0 barea=0.06 bext=0.28 [P]
    #12 (1443,2066) d=2.48 o0 W=10.45 dyn=10.45 T8/15/30=6.48/7.62/8.84 S0=-1.87 S=-1.87 leak=1 barea=3.98 bext=3.36 [P]
    #34 (1434,2067) d=2.57 o0 W=8.52 dyn=6.90 T8/15/30=4.82/6.90/6.90 S0=-3.33 S=-3.33 leak=1 barea=2.19 bext=1.82 [P]
    #82 (1438,2060) d=2.05 o0 W=7.33 dyn=7.33 T8/15/30=7.33/7.33/7.33 S0=-0.61 S=-0.61 leak=1 barea=5.48 bext=3.43 [P]
    #15753 (1418,2058) d=2.42 o2 W=7.92 dyn=5.44 T8/15/30=4.92/6.01/7.92 S0=-2.61 S=-6.06 leak=0 barea=1.49 bext=1.40 [P]
 A particles with S >= -3 inside the target component: 3
    #19 (1473,1991) d=3.65 o0 W=9.12 dyn=9.12 T8/15/30=9.12/9.12/9.12 S0=2.66 S=2.66 leak=0 barea=0.05 bext=0.28 [P]
    #15736 (1454,2054) d=1.88 o2 W=15.85 dyn=15.85 T8/15/30=6.13/13.95/15.85 S0=5.52 S=2.07 leak=0 barea=5.10 bext=3.92 [P]
    #16431 (1420,2052) d=2.01 o3 W=10.61 dyn=10.61 T8/15/30=8.96/10.61/10.61 S0=3.43 S=-0.02 leak=0 barea=2.20 bext=2.24 [P]
 B particles with S >= -3 inside the target component: 5
    #9 (1446,2038) d=0.69 o0 W=11.24 dyn=11.24 T8/15/30=7.87/11.24/11.24 S0=3.08 S=3.08 leak=0 barea=0.06 bext=0.28 [P]
    #12 (1443,2066) d=2.48 o0 W=10.45 dyn=10.45 T8/15/30=6.48/7.62/8.84 S0=-1.87 S=-1.87 leak=1 barea=3.98 bext=3.36 [P]
    #19 (1473,1991) d=3.65 o0 W=9.12 dyn=9.12 T8/15/30=9.12/9.12/9.12 S0=2.66 S=2.66 leak=0 barea=0.05 bext=0.28 [P]
    #82 (1438,2060) d=2.05 o0 W=7.33 dyn=7.33 T8/15/30=7.33/7.33/7.33 S0=-0.61 S=-0.61 leak=1 barea=5.48 bext=3.43 [P]
    #15733 (1454,2054) d=1.88 o2 W=15.85 dyn=15.85 T8/15/30=6.13/13.95/15.85 S0=5.23 S=1.78 leak=0 barea=5.10 bext=3.92 [P]

=== missed target: w09 CC_recent at (888,233) [target component #1, area 375.8 mm2]
 A groups within 5 mm: -
 B groups within 5 mm: -
 B octave-4 grains within 3.0 mm: 0
 A particles within 3.0 mm: 1 -> their grain in B
   A #30 (890,213) d=1.41 o0 W=8.69 dyn=8.69 T8/15/30=3.50/8.69/8.69 S0=-0.54 S=-0.54 leak=0 barea=0.07 bext=0.35 [P]
     B #29 (890,213) d=1.41 o0 W=8.71 dyn=8.71 T8/15/30=3.51/8.71/8.71 S0=-0.56 S=-0.56 leak=0 barea=0.07 bext=0.35 [P]
 B particles within 3.0 mm that are not A particles: 0
 A particles with S >= -3 inside the target component: 3
    #0 (930,183) d=4.59 o0 W=13.70 dyn=13.70 T8/15/30=7.27/9.67/13.70 S0=4.53 S=4.53 leak=0 barea=0.08 bext=0.42 [P]
    #30 (890,213) d=1.41 o0 W=8.69 dyn=8.69 T8/15/30=3.50/8.69/8.69 S0=-0.54 S=-0.54 leak=0 barea=0.07 bext=0.35 [P]
    #21815 (858,176) d=4.45 o1 W=15.12 dyn=15.12 T8/15/30=5.14/15.12/15.12 S0=7.10 S=7.10 leak=0 barea=0.73 bext=1.40 [P]
 B particles with S >= -3 inside the target component: 3
    #0 (930,183) d=4.59 o0 W=13.73 dyn=13.73 T8/15/30=7.29/9.69/13.73 S0=4.61 S=4.61 leak=0 barea=0.08 bext=0.42 [P]
    #29 (890,213) d=1.41 o0 W=8.71 dyn=8.71 T8/15/30=3.51/8.71/8.71 S0=-0.56 S=-0.56 leak=0 barea=0.07 bext=0.35 [P]
    #21830 (858,176) d=4.45 o1 W=15.30 dyn=15.30 T8/15/30=5.19/15.30/15.30 S0=7.70 S=7.70 leak=0 barea=0.71 bext=1.40 [P]

=== weak found target: w09 MLO_recent at (2018,420)
 A groups within 5 mm: ['(2018,420) score=0.68 k=3 s=1.5 r=2.8']
 B groups within 5 mm: ['(2018,420) score=0.68 k=3 s=1.5 r=2.8']
 B octave-4 grains within 3.0 mm: 1
    #39386 (2036,440) d=1.83 o4 W=12.46 dyn=12.46 T8/15/30=10.35/10.42/10.80 S0=3.63 S=0.18 leak=0 barea=8.78 bext=4.48 [merge(31268:o1,S0=28.94)]
 A particles within 3.0 mm: 3 -> their grain in B
   A #4 (2027,413) d=0.83 o0 W=12.82 dyn=12.82 T8/15/30=8.63/10.74/12.82 S0=2.75 S=2.75 leak=1 barea=2.08 bext=2.10 [P]
     B #4 (2027,413) d=0.83 o0 W=12.79 dyn=12.79 T8/15/30=8.60/10.71/12.79 S0=2.76 S=2.76 leak=1 barea=2.08 bext=2.10 [P]
   A #31338 (1996,418) d=1.49 o1 W=33.57 dyn=33.57 T8/15/30=17.33/33.57/33.57 S0=28.48 S=28.48 leak=0 barea=0.29 bext=0.84 [P]
     B #31268 (1996,418) d=1.49 o1 W=33.69 dyn=33.69 T8/15/30=17.32/33.69/33.69 S0=28.94 S=28.94 leak=0 barea=0.29 bext=0.84 [P]
   A #37388 (2030,430) d=1.05 o2 W=26.70 dyn=26.70 T8/15/30=22.18/26.70/26.70 S0=15.78 S=12.33 leak=0 barea=1.02 bext=1.40 [P]
     B #37313 (2030,430) d=1.05 o2 W=27.10 dyn=27.10 T8/15/30=22.56/27.10/27.10 S0=15.38 S=11.93 leak=0 barea=1.02 bext=1.40 [P]
 B particles within 3.0 mm that are not A particles: 0
```

A = 4-octave (cached grains), B = op5q16

```

=== false: w18 MLO_recent at (1597,2055)
 A groups within 5 mm: ['(1597,2055) score=1.08 k=3 s=4.5 r=1.4']
 B groups within 5 mm: ['(1597,2055) score=1.08 k=3 s=4.5 r=1.4']
 B octave-4 grains within 3.0 mm: 1
    #19701 (1588,2056) d=0.67 o4 W=12.90 dyn=12.90 T8/15/30=11.25/12.90/12.90 S0=2.63 S=-0.82 leak=0 barea=10.04 bext=3.36 [merge(15329:o1,S0=10.87)]
 A particles within 3.0 mm: 3 -> their grain in B
   A #4 (1603,2055) d=0.42 o0 W=19.74 dyn=16.86 T8/15/30=6.56/9.67/16.86 S0=7.87 S=7.87 leak=1 barea=1.89 bext=2.38 [P]
     B #4 (1603,2055) d=0.42 o0 W=19.74 dyn=16.86 T8/15/30=6.56/9.67/16.86 S0=7.87 S=7.87 leak=1 barea=1.89 bext=2.38 [P]
   A #15329 (1590,2042) d=0.99 o1 W=23.64 dyn=23.64 T8/15/30=7.10/13.05/23.64 S0=10.87 S=10.87 leak=0 barea=2.33 bext=2.24 [P]
     B #15329 (1590,2042) d=0.99 o1 W=23.64 dyn=23.64 T8/15/30=7.10/13.05/23.64 S0=10.87 S=10.87 leak=0 barea=2.33 bext=2.24 [P]
   A #15333 (1598,2066) d=0.81 o1 W=16.92 dyn=10.51 T8/15/30=5.21/10.51/16.92 S0=4.80 S=4.80 leak=0 barea=0.22 bext=0.70 [P]
     B #15333 (1598,2066) d=0.81 o1 W=16.92 dyn=10.51 T8/15/30=5.21/10.51/16.92 S0=4.80 S=4.80 leak=0 barea=0.22 bext=0.70 [P]
 B particles within 3.0 mm that are not A particles: 0

=== false: w38 CC_recent at (1859,2891)
 A groups within 5 mm: ['(1859,2891) score=1.26 k=3 s=3.0 r=1.4']
 B groups within 5 mm: ['(1859,2891) score=1.30 k=3 s=3.0 r=1.4']
 B octave-4 grains within 3.0 mm: 1
    #18601 (1848,2886) d=0.86 o4 W=4.77 dyn=4.77 T8/15/30=4.77/4.77/4.77 S0=-2.05 S=-5.50 leak=0 barea=30.11 bext=7.84 [merge(2:o0,S0=14.15)]
 A particles within 3.0 mm: 3 -> their grain in B
   A #2 (1858,2881) d=0.70 o0 W=17.38 dyn=17.38 T8/15/30=15.51/17.38/17.38 S0=14.15 S=14.15 leak=0 barea=0.06 bext=0.28 [P]
     B #2 (1858,2881) d=0.70 o0 W=17.38 dyn=17.38 T8/15/30=15.51/17.38/17.38 S0=14.15 S=14.15 leak=0 barea=0.06 bext=0.28 [P]
   A #3 (1866,2893) d=0.51 o0 W=16.50 dyn=16.50 T8/15/30=10.57/14.21/14.21 S0=7.87 S=7.87 leak=0 barea=0.06 bext=0.42 [P]
     B #3 (1866,2893) d=0.51 o0 W=16.50 dyn=16.50 T8/15/30=10.57/14.21/14.21 S0=7.87 S=7.87 leak=0 barea=0.06 bext=0.42 [P]
   A #14792 (1852,2900) d=0.75 o1 W=16.56 dyn=16.56 T8/15/30=4.95/11.07/16.56 S0=3.89 S=3.89 leak=0 barea=1.18 bext=1.96 [P]
     B #14792 (1852,2900) d=0.75 o1 W=16.56 dyn=16.56 T8/15/30=4.95/11.07/16.56 S0=3.89 S=3.89 leak=0 barea=1.18 bext=1.96 [P]
 B particles within 3.0 mm that are not A particles: 0

=== false: w31 MLO_recent at (668,2477)
 A groups within 5 mm: ['(668,2477) score=3.61 k=4 s=-1.5 r=1.4']
 B groups within 5 mm: ['(668,2477) score=3.57 k=4 s=-1.5 r=1.4']
 B octave-4 grains within 3.0 mm: 0
 A particles within 3.0 mm: 6 -> their grain in B
   A #2 (663,2471) d=0.55 o0 W=17.52 dyn=17.52 T8/15/30=7.24/10.70/15.61 S0=6.08 S=6.08 leak=0 barea=0.45 bext=1.12 [P]
     B #2 (663,2471) d=0.55 o0 W=17.52 dyn=17.52 T8/15/30=7.24/10.70/15.61 S0=6.08 S=6.08 leak=0 barea=0.45 bext=1.12 [P]
   A #7 (669,2465) d=0.84 o0 W=14.45 dyn=12.11 T8/15/30=8.25/12.11/12.54 S0=3.49 S=3.49 leak=0 barea=0.19 bext=0.70 [P]
     B #7 (669,2465) d=0.84 o0 W=14.45 dyn=12.11 T8/15/30=8.25/12.11/12.54 S0=3.49 S=3.49 leak=0 barea=0.19 bext=0.70 [P]
   A #237 (689,2502) d=2.29 o0 W=6.58 dyn=6.58 T8/15/30=6.58/6.58/6.58 S0=-2.58 S=-2.58 leak=0 barea=0.07 bext=0.35 [P]
     B #237 (689,2502) d=2.29 o0 W=6.58 dyn=6.58 T8/15/30=6.58/6.58/6.58 S0=-2.58 S=-2.58 leak=0 barea=0.07 bext=0.35 [P]
   A #23664 (676,2492) d=1.18 o1 W=14.00 dyn=14.00 T8/15/30=14.00/14.00/14.00 S0=8.40 S=8.40 leak=0 barea=0.18 bext=0.56 [P]
     B #23664 (676,2492) d=1.18 o1 W=14.00 dyn=14.00 T8/15/30=14.00/14.00/14.00 S0=8.40 S=8.40 leak=0 barea=0.18 bext=0.56 [P]
   A #23759 (664,2480) d=0.30 o1 W=7.64 dyn=7.64 T8/15/30=7.64/7.64/7.64 S0=-0.62 S=-0.62 leak=0 barea=1.53 bext=1.82 [P]
     B #23759 (664,2480) d=0.30 o1 W=7.64 dyn=7.64 T8/15/30=7.64/7.64/7.64 S0=-0.62 S=-0.62 leak=0 barea=1.53 bext=1.82 [P]
   A #24051 (658,2510) d=2.37 o1 W=5.69 dyn=5.69 T8/15/30=5.69/5.69/5.69 S0=-3.37 S=-3.37 leak=0 barea=0.18 bext=0.56 [P]
     B #24051 (658,2510) d=2.37 o1 W=5.69 dyn=5.69 T8/15/30=5.69/5.69/5.69 S0=-3.37 S=-3.37 leak=0 barea=0.18 bext=0.56 [P]
 B particles within 3.0 mm that are not A particles: 0

=== false: w34 CC_recent at (2069,1566)
 A groups within 5 mm: ['(2069,1566) score=0.41 k=4 s=-3.0 r=2.0']
 B groups within 5 mm: ['(2069,1566) score=0.43 k=4 s=-3.0 r=2.0']
 B octave-4 grains within 3.0 mm: 1
    #37792 (2068,1580) d=1.02 o4 W=5.86 dyn=5.86 T8/15/30=3.81/4.19/4.23 S0=-3.37 S=-6.82 leak=0 barea=13.80 bext=4.48 [merge(30065:o1,S0=2.28)]
 A particles within 3.0 mm: 4 -> their grain in B
   A #19 (2058,1577) d=1.09 o0 W=9.81 dyn=9.81 T8/15/30=4.05/7.38/9.81 S0=-0.71 S=-0.71 leak=0 barea=0.57 bext=1.47 [P]
     B #19 (2058,1577) d=1.09 o0 W=9.81 dyn=9.81 T8/15/30=4.05/7.38/9.81 S0=-0.71 S=-0.71 leak=0 barea=0.57 bext=1.47 [P]
   A #34 (2084,1560) d=1.13 o0 W=9.00 dyn=9.00 T8/15/30=4.73/5.48/9.00 S0=-1.82 S=-1.82 leak=0 barea=0.19 bext=1.12 [P]
     B #34 (2084,1560) d=1.13 o0 W=9.00 dyn=9.00 T8/15/30=4.73/5.48/9.00 S0=-1.82 S=-1.82 leak=0 barea=0.19 bext=1.12 [P]
   A #65 (2072,1559) d=0.53 o0 W=8.23 dyn=4.71 T8/15/30=4.22/4.71/8.23 S0=-2.87 S=-2.87 leak=0 barea=0.21 bext=1.12 [P]
     B #65 (2072,1559) d=0.53 o0 W=8.23 dyn=4.71 T8/15/30=4.22/4.71/8.23 S0=-2.87 S=-2.87 leak=0 barea=0.21 bext=1.12 [P]
   A #30065 (2062,1570) d=0.52 o1 W=12.91 dyn=12.91 T8/15/30=6.96/9.52/12.91 S0=2.28 S=2.28 leak=0 barea=0.27 bext=0.56 [P]
     B #30065 (2062,1570) d=0.52 o1 W=12.91 dyn=12.91 T8/15/30=6.96/9.52/12.91 S0=2.28 S=2.28 leak=0 barea=0.27 bext=0.56 [P]
 B particles within 3.0 mm that are not A particles: 0

=== false: w34 CC_recent at (1768,1646)
 A groups within 5 mm: ['(1768,1646) score=1.33 k=3 s=3.0 r=2.0']
 B groups within 5 mm: ['(1768,1646) score=1.33 k=3 s=3.0 r=2.0']
 B octave-4 grains within 3.0 mm: 0
 A particles within 3.0 mm: 4 -> their grain in B
   A #13 (1774,1652) d=0.59 o0 W=10.48 dyn=10.48 T8/15/30=10.48/10.48/10.48 S0=5.30 S=5.30 leak=0 barea=0.04 bext=0.28 [P]
     B #13 (1774,1652) d=0.59 o0 W=10.48 dyn=10.48 T8/15/30=10.48/10.48/10.48 S0=5.30 S=5.30 leak=0 barea=0.04 bext=0.28 [P]
   A #80 (1738,1642) d=2.12 o0 W=7.83 dyn=7.83 T8/15/30=5.93/5.93/7.83 S0=-3.43 S=-3.43 leak=1 barea=3.57 bext=3.43 [P]
     B #80 (1738,1642) d=2.12 o0 W=7.83 dyn=7.83 T8/15/30=5.93/5.93/7.83 S0=-3.43 S=-3.43 leak=1 barea=3.57 bext=3.43 [P]
   A #30061 (1766,1632) d=1.02 o1 W=13.82 dyn=13.82 T8/15/30=11.72/12.18/13.82 S0=7.54 S=7.54 leak=0 barea=0.18 bext=0.56 [P]
     B #30061 (1766,1632) d=1.02 o1 W=13.82 dyn=13.82 T8/15/30=11.72/12.18/13.82 S0=7.54 S=7.54 leak=0 barea=0.18 bext=0.56 [P]
   A #30069 (1764,1656) d=0.71 o1 W=11.61 dyn=11.61 T8/15/30=5.35/11.61/11.61 S0=3.56 S=3.56 leak=0 barea=0.25 bext=0.70 [P]
     B #30069 (1764,1656) d=0.71 o1 W=11.61 dyn=11.61 T8/15/30=5.35/11.61/11.61 S0=3.56 S=3.56 leak=0 barea=0.25 bext=0.70 [P]
 B particles within 3.0 mm that are not A particles: 0

=== false: w21 MLO_recent at (3061,1313)
 A groups within 5 mm: ['(3061,1313) score=1.43 k=3 s=1.5 r=1.0']
 B groups within 5 mm: ['(3061,1313) score=1.43 k=3 s=1.5 r=1.0']
 B octave-4 grains within 3.0 mm: 1
    #27725 (3044,1288) d=2.16 o4 W=4.61 dyn=2.78 T8/15/30=2.78/2.78/4.61 S0=-3.75 S=-7.20 leak=0 barea=8.78 bext=3.36 [merge(0:o0,S0=23.94)]
 A particles within 3.0 mm: 4 -> their grain in B
   A #0 (3060,1309) d=0.29 o0 W=24.90 dyn=24.90 T8/15/30=21.48/22.49/24.90 S0=23.94 S=23.94 leak=0 barea=0.05 bext=0.28 [P]
     B #0 (3060,1309) d=0.29 o0 W=24.90 dyn=24.90 T8/15/30=21.48/22.49/24.90 S0=23.94 S=23.94 leak=0 barea=0.05 bext=0.28 [P]
   A #6 (3056,1315) d=0.38 o0 W=18.18 dyn=18.18 T8/15/30=12.46/18.18/18.18 S0=11.72 S=11.72 leak=0 barea=0.07 bext=0.35 [P]
     B #6 (3056,1315) d=0.38 o0 W=18.18 dyn=18.18 T8/15/30=12.46/18.18/18.18 S0=11.72 S=11.72 leak=0 barea=0.07 bext=0.35 [P]
   A #20714 (3068,1314) d=0.54 o1 W=11.14 dyn=5.91 T8/15/30=5.91/11.14/11.14 S0=2.31 S=2.31 leak=0 barea=0.92 bext=1.54 [P]
     B #20714 (3068,1314) d=0.54 o1 W=11.14 dyn=5.91 T8/15/30=5.91/11.14/11.14 S0=2.31 S=2.31 leak=0 barea=0.92 bext=1.54 [P]
   A #25782 (3050,1282) d=2.35 o2 W=7.34 dyn=7.34 T8/15/30=5.54/7.34/7.34 S0=-2.23 S=-5.68 leak=0 barea=0.86 bext=1.40 [P]
     B #25782 (3050,1282) d=2.35 o2 W=7.34 dyn=7.34 T8/15/30=5.54/7.34/7.34 S0=-2.23 S=-5.68 leak=0 barea=0.86 bext=1.40 [P]
 B particles within 3.0 mm that are not A particles: 0

=== missed target: w18 CC_recent at (1439,2031) [target component #1, area 157.8 mm2]
 A groups within 5 mm: -
 B groups within 5 mm: -
 B octave-4 grains within 3.0 mm: 1
    #16639 (1432,2056) d=1.82 o4 W=9.89 dyn=6.29 T8/15/30=6.26/7.65/9.89 S0=-0.09 S=-3.54 leak=0 barea=60.21 bext=13.44 [merge(15736:o2,S0=5.52)]
 A particles within 3.0 mm: 2 -> their grain in B
   A #15736 (1454,2054) d=1.88 o2 W=15.85 dyn=15.85 T8/15/30=6.13/13.95/15.85 S0=5.52 S=2.07 leak=0 barea=5.10 bext=3.92 [P]
     B #15736 (1454,2054) d=1.88 o2 W=15.85 dyn=15.85 T8/15/30=6.13/13.95/15.85 S0=5.52 S=2.07 leak=0 barea=5.10 bext=3.92 [P]
   A #16431 (1420,2052) d=2.01 o3 W=10.61 dyn=10.61 T8/15/30=8.96/10.61/10.61 S0=3.43 S=-0.02 leak=0 barea=2.20 bext=2.24 [P]
     B #16431 (1420,2052) d=2.01 o3 W=10.61 dyn=10.61 T8/15/30=8.96/10.61/10.61 S0=3.43 S=-0.02 leak=0 barea=2.20 bext=2.24 [P]
 B particles within 3.0 mm that are not A particles: 0
 A particles with S >= -3 inside the target component: 3
    #19 (1473,1991) d=3.65 o0 W=9.12 dyn=9.12 T8/15/30=9.12/9.12/9.12 S0=2.66 S=2.66 leak=0 barea=0.05 bext=0.28 [P]
    #15736 (1454,2054) d=1.88 o2 W=15.85 dyn=15.85 T8/15/30=6.13/13.95/15.85 S0=5.52 S=2.07 leak=0 barea=5.10 bext=3.92 [P]
    #16431 (1420,2052) d=2.01 o3 W=10.61 dyn=10.61 T8/15/30=8.96/10.61/10.61 S0=3.43 S=-0.02 leak=0 barea=2.20 bext=2.24 [P]
 B particles with S >= -3 inside the target component: 3
    #19 (1473,1991) d=3.65 o0 W=9.12 dyn=9.12 T8/15/30=9.12/9.12/9.12 S0=2.66 S=2.66 leak=0 barea=0.05 bext=0.28 [P]
    #15736 (1454,2054) d=1.88 o2 W=15.85 dyn=15.85 T8/15/30=6.13/13.95/15.85 S0=5.52 S=2.07 leak=0 barea=5.10 bext=3.92 [P]
    #16431 (1420,2052) d=2.01 o3 W=10.61 dyn=10.61 T8/15/30=8.96/10.61/10.61 S0=3.43 S=-0.02 leak=0 barea=2.20 bext=2.24 [P]

=== missed target: w09 CC_recent at (888,233) [target component #1, area 375.8 mm2]
 A groups within 5 mm: -
 B groups within 5 mm: -
 B octave-4 grains within 3.0 mm: 0
 A particles within 3.0 mm: 1 -> their grain in B
   A #30 (890,213) d=1.41 o0 W=8.69 dyn=8.69 T8/15/30=3.50/8.69/8.69 S0=-0.54 S=-0.54 leak=0 barea=0.07 bext=0.35 [P]
     B #30 (890,213) d=1.41 o0 W=8.69 dyn=8.69 T8/15/30=3.50/8.69/8.69 S0=-0.54 S=-0.54 leak=0 barea=0.07 bext=0.35 [P]
 B particles within 3.0 mm that are not A particles: 0
 A particles with S >= -3 inside the target component: 3
    #0 (930,183) d=4.59 o0 W=13.70 dyn=13.70 T8/15/30=7.27/9.67/13.70 S0=4.53 S=4.53 leak=0 barea=0.08 bext=0.42 [P]
    #30 (890,213) d=1.41 o0 W=8.69 dyn=8.69 T8/15/30=3.50/8.69/8.69 S0=-0.54 S=-0.54 leak=0 barea=0.07 bext=0.35 [P]
    #21815 (858,176) d=4.45 o1 W=15.12 dyn=15.12 T8/15/30=5.14/15.12/15.12 S0=7.10 S=7.10 leak=0 barea=0.73 bext=1.40 [P]
 B particles with S >= -3 inside the target component: 3
    #0 (930,183) d=4.59 o0 W=13.70 dyn=13.70 T8/15/30=7.27/9.67/13.70 S0=4.53 S=4.53 leak=0 barea=0.08 bext=0.42 [P]
    #30 (890,213) d=1.41 o0 W=8.69 dyn=8.69 T8/15/30=3.50/8.69/8.69 S0=-0.54 S=-0.54 leak=0 barea=0.07 bext=0.35 [P]
    #21815 (858,176) d=4.45 o1 W=15.12 dyn=15.12 T8/15/30=5.14/15.12/15.12 S0=7.10 S=7.10 leak=0 barea=0.73 bext=1.40 [P]

=== weak found target: w09 MLO_recent at (2018,420)
 A groups within 5 mm: ['(2018,420) score=0.68 k=3 s=1.5 r=2.8']
 B groups within 5 mm: ['(2018,420) score=0.68 k=3 s=1.5 r=2.8']
 B octave-4 grains within 3.0 mm: 1
    #39459 (2036,440) d=1.83 o4 W=13.85 dyn=13.85 T8/15/30=11.69/11.69/12.17 S0=4.51 S=1.06 leak=0 barea=8.78 bext=4.48 [merge(31338:o1,S0=28.48)]
 A particles within 3.0 mm: 3 -> their grain in B
   A #4 (2027,413) d=0.83 o0 W=12.82 dyn=12.82 T8/15/30=8.63/10.74/12.82 S0=2.75 S=2.75 leak=1 barea=2.08 bext=2.10 [P]
     B #4 (2027,413) d=0.83 o0 W=12.82 dyn=12.82 T8/15/30=8.63/10.74/12.82 S0=2.75 S=2.75 leak=1 barea=2.08 bext=2.10 [P]
   A #31338 (1996,418) d=1.49 o1 W=33.57 dyn=33.57 T8/15/30=17.33/33.57/33.57 S0=28.48 S=28.48 leak=0 barea=0.29 bext=0.84 [P]
     B #31338 (1996,418) d=1.49 o1 W=33.57 dyn=33.57 T8/15/30=17.33/33.57/33.57 S0=28.48 S=28.48 leak=0 barea=0.29 bext=0.84 [P]
   A #37388 (2030,430) d=1.05 o2 W=26.70 dyn=26.70 T8/15/30=22.18/26.70/26.70 S0=15.78 S=12.33 leak=0 barea=1.02 bext=1.40 [P]
     B #37388 (2030,430) d=1.05 o2 W=26.70 dyn=26.70 T8/15/30=22.18/26.70/26.70 S0=15.78 S=12.33 leak=0 barea=1.02 bext=1.40 [P]
 B particles within 3.0 mm that are not A particles: 0
```
