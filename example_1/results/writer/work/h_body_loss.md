> Note added after the review (2026-11-22). This analysis was first made with the lab's operator. The script now runs
> on `writer/operator` and gives the same numbers (`work/h_body_loss.txt`; the run on the lab's operator is kept as
> `work/h_body_loss_lab.txt`; see `work/check_scripts_rerun.md`). Line numbers below are those of `writer/operator`.
> Three passages describe the lab's code and no longer apply to the delivered one: (i) the "inexact comment" of
> `detect.py` (the delivered comment says "border of the crop", which is exact); (ii) the mentions of `ABS_GRID`
> (the switch was removed by change C1, the band at the border of the crop is unconditional); (iii) "COARSE = 'body'"
> (the switch was removed by C1, the line is unconditional). The numbers and the verdicts are unchanged.

# H1, body loss: five painted calcifications without an object

Script: `writer/scripts/h_body_loss.py` (output with every number below: `writer/work/h_body_loss.txt`). It replays
`detect.grains` line by line with the operator's own functions (delivered operator `writer/operator`), calls the unmodified
`body.bodies`, and checks, for each image, that the replayed grain table equals `detect.grains(a, px)` and that
`particles.objects` of it equals the object table of the saved run. Both checks are True for all five images. So the
conclusions hold for the unmodified code. "Place" = the painted component (8-connected) at the given (y, x). px = 0.07 mm.
Null of the image: G0 = 3, S_G = (G* - G0)/b - ln N, gmin = G0 + b ln N. Area cap amax_body = 4007 px (19.6 mm2), chain cap 6010 px.

## w19 CC_recent (992, 3320): no grain at all (excluded band at the field border)
- Painted set: 88 px = 0.43 mm2, cols 3316..3326. The field ends at col 3327 (array border). The breast reaches the border
  (mask True, distance to the breast edge 20.7 mm).
- `_fit` (detect.py:111-115, called at :149) cuts the 871 field columns to the 16-px grid, so 864 are kept. The pyramid crop ends at
  col 3320 and the place is 0 px from the crop border. Then `band[:, -w:] = True` (detect.py:164, always on with ABS_GRID) excludes cols
  3316..3320, and `Wt[band] = 0` (:165).
- Result: 35 of the 88 painted px are outside the crop. The other 53 are all in the band, at every octave. W before the band reaches
  20.99 at oct 0, then 0 after it. So there is no grain in the painted set (detect.py:168 drops band maxima).
- The single object within 20 px is at 19.4 px, (988, 3301), S = -3.19. It sits inside another painted calcification (component 6, 15.5 px
  from the target). The neighbouring seeds have G* 4.46 and 5.08, below gmin 6.21.
- Verdict: a consequence of the rule. `_fit` documents the trim ("trimmed to the last whole cell inside n"), and the band is
  intended. One inexact point: the comment at detect.py:162-163 says "at a border of the image field ... exclude one SE width". In fact
  the band starts at the trimmed crop edge, so 7 + 5 = 12 px from the field border are excluded here.

## w03 MLO_prior (1968, 958): seeds whose chains fail S_G (the chain leaks into brighter tissue)
- Painted set: 494 px = 2.42 mm2. Distance to the field border 706 px; to the breast edge 43.8 mm. Not in the band.
- Grains with W >= TB in it: oct0 W 4.22, 4.14; oct1 W 4.03 (dyn = W); oct2 W 10.87 (dyn 10.87, T8/15/30 5.23/6.66/7.86).
  No grain is held by a body.
- Seeds (1968,955), (1965,964) and (1976,955) have G* = 3.70, 3.87 and 3.73. The image gives N = 940, b = 0.572, gmin = 6.92, so
  S_G = -5.63, -5.32 and -5.57. `select` only takes seeds with g >= gmin (body.py:274-277), so there is no body (owner 0).
- Why G* is low: the chain leaves the painted set after 325 px, at J = 96.76, with 62 % of it taken. It then floods a component of
  {J >= 96.36} of 8941 px (larger than the 6010-px chain cap and the 4007-px body cap). The chain ends at level 96.36 with 63 % of the
  calcification. So the calcification's own outer border (J about 96 down to 81.5 outside) is never a level set of the chain. The sharpest ring is internal:
  area 1.19-1.38 mm2, h = 13.9, e = h/G* = 3.75 px. Accepted bodies in this image have median e = 1.85 px.
  |grad J| on the painted boundary: median 2.32, max 5.32.
- Object step: the oct 0-1 grains have S_thin = -5.63 to -8.31, below SMIN = -4, so particles.py:95 removes them. The oct-2 grain
  gets S = -inf (particles.py:83, COARSE = 'body').
- Verdict: a consequence of the rule. The chain is by definition the nested components of {J >= t} that contain the seed.

## w26 MLO_prior (1871, 1766): seeds whose chains fail S_G (wide border, partial leak)
- Painted set: 723 px = 3.54 mm2. Distance to the field border 502 px; to the breast edge 26.6 mm.
- Grains: oct0 W 4.35; oct1 W 6.31 (dyn 6.31) and W 6.21 (dyn 4.63); oct2 W 7.01; oct3 W 10.03. No grain is held by a body.
- The best seed (1869,1770) has G* = 4.66, at a ring of 1.94-2.20 mm2 (h = 19.5, e = 4.18 px). The other seeds: G* = 4.58, 4.25.
  The image gives N = 981, b = 0.441, gmin = 6.04, so S_G = -3.12, -3.31 and -4.06. There is no body.
- The chain leaves the painted set at J = 121.28 with 78 % of it taken. It then crosses a saddle plateau at 120.6. Median e of the
  accepted bodies is 3.18 px.
- Object step: the fine grains have S_thin = -4.04 (oct1 W 6.31, only 0.04 below SMIN), -4.18 and -7.85, so particles.py:95
  removes them. The coarse grains get -inf (:83). The nearest object is at 37.7 px, on another painted calcification.
- Verdict: a consequence of the rule.

## w35 CC_prior (2584, 3199): seeds whose chains fail S_G (soft border; no leak)
- Painted set: 478 px = 2.34 mm2. Distance to the field border 128 px; to the breast edge 78.6 mm.
- Grains: oct0 W 6.08; oct1 W 4.74; oct2 W 8.61 (T_L = 8.61 at all three lengths); oct3 W 6.33. No grain is held by a body.
- The chain does follow the calcification: it has 85 % of the painted set when it leaves, at J = 81.35. But the border is soft:
  for the best seed (2590,3196), G* = 4.28, h = 22.4, e = 5.22 px (the other seed: G* = 3.95, e = 5.50). Accepted bodies have median e 2.64 px.
  The image gives N = 708, b = 0.495, gmin = 6.25, so S_G = -3.97 and -4.65. There is no body.
- Object step: the fine grains have S_thin = -5.26 and -5.37, below SMIN (particles.py:95). The oct-2 grain has S_thin = 2.23 in its
  own cell, which is >= ln 7, but particles.py:83 sets it to -inf because coarse grains only seed bodies.
- Verdict: a consequence of the rule. The body model assumes an edge as sharp as the detector blur; this calcification's profile is wider.

## w35 MLO_prior (3483, 3043): seeds whose chains fail S_G (low contrast)
- Painted set: 506 px = 2.48 mm2. Distance to the field border 284 px; to the breast edge 31.4 mm.
- Grains: oct0 W 6.05, 5.23 (dyn 2.64), 4.39, 4.19; oct1 W 5.11; oct2 W 6.37; oct3 W 7.20. No grain is held by a body.
- Best seed (3487,3036): G* = 4.93 at a ring of 2.05-2.29 mm2. That ring holds 85 % of the painted set, so the border is found.
  Its width is ordinary (e = 2.45 px), but its height is small: h = 12.1, against a median h of 26.2 for the accepted bodies.
  The image gives N = 977, b = 0.489, gmin = 6.37, so S_G = -2.94. There is no body.
- Object step: the fine grains have S_thin = -5.78 to -9.41, below SMIN (particles.py:95). The coarse grains get -inf (:83).
- Verdict: a consequence of the rule.

## Conclusion
1. No case is a programming error: the code does what its docstrings and constant comments say. Two texts are inexact. The
   `objects` docstring does not list the S >= SMIN condition, which is stated only at particles.py:19. The comment at detect.py:162-163 says
   "field border" where the code applies the band at the trimmed crop edge.
2. w19 is lost before any grain exists: the ABS_GRID trim plus the 5-px band exclude the 12 px next to the field border.
3. The four others are large calcifications (2.3-3.5 mm2). Their seeds have G* = 3.7-4.9, below gmin = 6.0-6.9, so S_G is between -2.9 and -5.6
   and they get no body (body.py:274-277). The reason is a leak into brighter tissue (w03, partly w26), a soft edge (e 4-5.5 px:
   w35 CC, w26), or low height (w35 MLO). The row is then removed at particles.py:95 (S_thin < SMIN) and at :83 (coarse grains count
   only as seeds).
