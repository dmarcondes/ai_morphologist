# m_field: field, crop, bands and zone at octave 0, against paint and target regions

Script `writer/scripts/m_field.py` (args: operator dir [default `writer/work/tmp_m_field/op`, a copy of `writer/operator`], data dir,
runs dir [default `writer/work/runs/final`], output). Output `writer/work/m_field.txt` (every number below is printed there).
152 images, 2 worker processes (about 1 s per image).

What is called / replicated
- Called as is: `detect.field`, `detect.breast_mask` (on `a[r0:r1, c0:c1].astype(float32)`, as `detect.py:142-144`), `detect._fit`
  (`detect.py:148-150`, q = 16).
- Replicated (k = 0): distance to the breast edge `detect.py:156`; skin band `detect.py:161` (d < 2 mm + 5 px); border band
  `detect.py:164` (5 px at each border of the working rectangle); air value from `detect.py:34-35`. Zone: d >= `operator.D_ZONE` = 6 mm.
  `detect.grains` was not run.
- Conventions: outside the working rectangle d := 0 (so in the skin band, d < 6 mm) and the point is in the border band; outside
  the field a pixel is outside M. Stroke centroid = rounded mean of its pixels. Chest side = whichever of left/right has more M
  pixels in its border column of the field (my definition, used only for the "non-chest sides" count).

Check against the saved run (w01 CC_recent, w07 MLO_prior)
- off, q and d[8::16, 8::16] are identical to `geo` in `runs/final` (max |diff| = 0).
- dskin of the saved octave-0 objects equals my d at (y, x) for 109/120 and 119/140 objects. The others had (y, x) moved to their
  body site by `particles.objects`; for them there is an exact match (diff 0) within a 7x7 window. None has dskin in the skin band,
  and none has (y, x) in the skin or border band.

Main numbers
- (a) Dead rows/cols removed: top 151 images, bottom 146, left 85, right 64. Images by number of sides with removal: 1 side 1,
  2 sides 8, 3 sides 143. Air value min/median/max: 0/0/54. M touches the field border: top 146, bottom 126, left 143, right 149.
  Images by number of touched sides: 2 sides 7, 3 sides 30, 4 sides 115. Touched sides other than the chest side: 1 in 7 images,
  2 in 30, 3 in 115.
- (b) Out of 564 (image, touched side) pairs, 263 have trim > 0 (bottom 122/126, right 141/149, top 0, left 0, as `_fit` forces).
  Trim values span 1..15. 151 of 152 images have trim > 0 on a touched side. M pixels outside the working rectangle: 151 images,
  max 61818 px per image.
- (c) 1330 strokes (807 recent, 523 prior; the targets hold 589 + 415 `mc` rows). (i) and (ii) both 0. (iii) 5 (all 5 have their
  centroid outside the working rectangle; 0 inside it). (iv) 7. (v) 12 (7 of them inside the rectangle). For diameter >= 0.3 mm
  (812 strokes): (iii) 2, (iv) 3, (v) 8. Recent / prior: (iii) 4/1, (iv) 5/2, (v) 7/5. The (iii)/(iv) strokes are in w15 MLO_recent,
  w15 CC_prior and w19 CC_recent, all at x >= 3320 (right image edge). The (v)-only strokes are in w17 and w20.
- (d) 39 regions. 0 have their centroid at d < 6 mm (minimum centroid d 11.04 mm). 2 have more than 10 % of their area at d < 6 mm
  (w17 CC_recent 0.105, w17 MLO_recent 0.223); w19 CC_recent has 0.013. 1 region has area outside M (w17 MLO_recent, 2 px). The
  smallest centroid distance to the field border is 3.0 mm (w19 CC_recent).
- (e) Share of the octave-0 mask area in the skin band: median 0.041 (0.022..0.075); in the skin or border band: median 0.045
  (0.026..0.084); in the zone d >= 6 mm: median 0.896 (0.813..0.942).

Not done / caveats
- The band is replicated only at octave 0; octaves 1-3 (wider skin band, coarser mask) are not measured.
- The d := 0 convention outside the working rectangle drives the (iii) counts. The table lists each such stroke with an
  `outside_rect` flag.
