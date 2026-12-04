# Mine-free composites: the lab's instrument repeated on four variants of the operator

All files are in `writer_review/minefree/` ($R = /lab_writer). Threshold 0 throughout (score >= 0 counts as an answer).

## 1. Construction (exact rebuild)

The lab's script `lab/work/r3/r3_composites.py` does not build images. It reads the candidate caches `lab/work/r3/cache/base_minefree.pkl` and `base_fewmine.pkl`. `lab.build_set` built those caches from `lab/work/r2/tests/testsets.py` `make(set, fid)`, which is deterministic and seeded by the frame number.

- **Mine-free (217 frames):** every box is covered, in box order, by a rectangle of the same frame (same position in both sensors), with seed `default_rng(200000+n)`. The covered rectangle is the box enlarged to half-size max(2.2h, h+10). If no source fits, it falls back to h+6. The source is the same size, lies inside the image, and overlaps no enlarged box and no source already used. Of 4000 uniform random positions, the first 200 valid ones are scored by the mismatch of their 6 px feather band, scaled by each image's standard deviation. The best one is pasted with a 6 px linear feather.
- **1–3 boxes kept (194 frames):** only frames with at least 4 boxes. k = (n−1) mod 3 + 1 boxes are kept at random (seed 100000+n), redrawing if a cover rectangle would overlap a kept box. The other boxes are covered as above, and the "full" enlargement is not allowed where it would touch a kept box.
- **No inpainting failures:** 0 frames were skipped for lack of a source rectangle. The 23 frames with fewer than 4 boxes are excluded from the second set.

I called the lab's own `make()` by path (it is read-only and writes nothing) in `build.py`. It reads `$R/lab/data`, which `diff -rq` shows is identical to `$R/data`.

**The rebuild is exact.** `check_exact.py` found:
- the same frame sets as the lab caches (217 and 194);
- the same kept boxes, classes and kept indices in all 194 frames;
- bit-identical candidate tables (the lab's staging `lab/work/r3/model.py` `candidates()` against the cached tables, max |diff| = 0) in 8 sampled frames (f0001, f0073, f0145, f0217 mine-free; f0001, f0068, f0145, f0217 few-mine).

The V0 numbers below reproduce the lab's results exactly, which confirms the rest.

## 2. Mine-free composites (217 frames: morning 75, noon 83, afternoon 59)

- V0: lab final (`lab/operators/final`)
- V1: writer as delivered
- V2: writer, mu_integrated=False
- V3: writer, ring_border='reflect'
- V4: writer, both switches

| | answers | frames answered | per frame | morning / noon / afternoon (per frame, total) | frames with 0 / 1 / 2–5 / 6+ answers | split: original box / unboxed site / neither | best score per frame: median, share >= 0 |
|---|---|---|---|---|---|---|---|
| V0 | **146** | **31** | 0.67 | 1.64 (123) / 0.02 (2) / 0.36 (21) | 186 / 12 / 12 / 7 | 5 / 33 / 108 | −9.84, 0.143 |
| V1 | 172 | 36 | 0.79 | 1.87 (140) / 0.06 (5) / 0.46 (27) | 181 / 16 / 10 / 10 | 5 / 39 / 128 | −2.28, 0.166 |
| V2 | 168 | 33 | 0.77 | 1.84 (138) / 0.05 (4) / 0.44 (26) | 184 / 13 / 10 / 10 | 5 / 37 / 126 | −9.73, 0.152 |
| V3 | 171 | 34 | 0.79 | 1.92 (144) / 0.05 (4) / 0.39 (23) | 183 / 14 / 10 / 10 | 5 / 38 / 128 | −2.36, 0.157 |
| V4 | 167 | 32 | 0.77 | 1.88 (141) / 0.04 (3) / 0.39 (23) | 185 / 12 / 10 / 10 | 5 / 38 / 124 | −9.76, 0.147 |

**V0 reproduces the lab** on every number reported in `r3_composites_final5.txt`: 146 answers, 31 frames, 0.67 per frame, and 1.64 / 0.02 / 0.36 by session.

How the split was computed:
- "Original box" means within 2 px of a box that is now covered (`common.box_dist`).
- Otherwise, "unboxed site" means `labels.label(f, empty box list, y, x) == 2`, using `writer/work/layout_export/sites.csv`.
- Otherwise the answer counts as "neither".

This split is **not** the lab's split. The lab reports 42 on an unboxed mine, 5 on a covered box, 83 on no mine and 16 unregistered, using its own `labels.point_labels(..., 'r3')`. Here the 16 answers in unregistered frames fall into "neither", and the site radius is the writer's (max(6 px, projected half-size)). The "original box" count (5) agrees with the lab's "covered box" (5). For V0 the lab's 42 + 83 + 16 = 141 corresponds to my 33 + 108.

"Best score" is the largest score among all rows that detect() returns for a frame. No frame had an empty output.

The answers are concentrated in a few morning frames under every variant: f0057, f0058, f0059 and f0021 account for 73 of V0's 146. The per-frame counts for each variant are in `out/tables.txt`.

## 3. Composites with 1–3 boxes kept (194 frames; 386 kept boxes: 93 AP, 293 AT)

The errors are counted with `common.errors` against the kept boxes. The three errors are reported separately and never added.

| | AP not found | AT not found | answers that found no kept box | answers | frames without an answer |
|---|---|---|---|---|---|
| lab report | 32 | 31 | 99 | | 17 |
| V0 | 32 | 31 | 99 | 422 | 17 |
| V1 | 31 | 30 | 123 | 448 | 17 |
| V2 | 33 | 30 | 114 | 437 | 17 |

V0 reproduces the lab's 32 / 31 / 99 and its 17 frames without an answer.

## 4. Original frames with at most 3 boxes (23 frames, no inpainting)

Each error cell is AP not found | AT not found | answers on no box.

| frame | session | boxes (AP/AT) | V0 answers | V0 errors | V1 answers | V1 errors | V2 answers | V2 errors |
|---|---|---|---|---|---|---|---|---|
| f0004 | morning | 3 (0/3) | 3 | 0\|0\|0 | 3 | 0\|0\|0 | 3 | 0\|0\|0 |
| f0010 | morning | 1 (0/1) | 1 | 0\|0\|0 | 1 | 0\|0\|0 | 1 | 0\|0\|0 |
| f0012 | morning | 2 (0/2) | 2 | 0\|0\|0 | 2 | 0\|0\|0 | 2 | 0\|0\|0 |
| f0075 | morning | 3 (0/3) | 4 | 0\|0\|1 | 4 | 0\|0\|1 | 4 | 0\|0\|1 |
| f0082 | noon | 1 (0/1) | 1 | 0\|0\|0 | 1 | 0\|0\|0 | 1 | 0\|0\|0 |
| f0083 | noon | 1 (0/1) | 1 | 0\|0\|0 | 1 | 0\|0\|0 | 1 | 0\|0\|0 |
| f0084 | noon | 2 (1/1) | 2 | 0\|0\|0 | 2 | 0\|0\|0 | 2 | 0\|0\|0 |
| f0085 | noon | 1 (0/1) | 1 | 0\|0\|0 | 1 | 0\|0\|0 | 1 | 0\|0\|0 |
| f0090 | noon | 2 (0/2) | 2 | 0\|0\|0 | 2 | 0\|0\|0 | 2 | 0\|0\|0 |
| f0098 | noon | 2 (1/1) | 1 | 1\|0\|0 | 2 | 0\|0\|0 | 2 | 0\|0\|0 |
| f0099 | noon | 2 (1/1) | 2 | 0\|0\|0 | 2 | 0\|0\|0 | 2 | 0\|0\|0 |
| f0127 | noon | 3 (2/1) | 2 | 1\|0\|0 | 2 | 1\|0\|0 | 2 | 1\|0\|0 |
| f0128 | noon | 1 (0/1) | 1 | 0\|0\|0 | 1 | 0\|0\|0 | 1 | 0\|0\|0 |
| f0129 | noon | 3 (2/1) | 3 | 0\|0\|0 | 3 | 0\|0\|0 | 3 | 0\|0\|0 |
| f0131 | noon | 3 (2/1) | 2 | 1\|0\|0 | 2 | 1\|0\|0 | 2 | 1\|0\|0 |
| f0164 | afternoon | 2 (2/0) | 0 | 2\|0\|0 | 1 | 1\|0\|0 | 1 | 1\|0\|0 |
| f0166 | afternoon | 3 (1/2) | 2 | 1\|0\|0 | 2 | 1\|0\|0 | 2 | 1\|0\|0 |
| f0168 | afternoon | 3 (1/2) | 2 | 1\|0\|0 | 2 | 1\|0\|0 | 2 | 1\|0\|0 |
| f0178 | afternoon | 2 (0/2) | 2 | 0\|0\|0 | 2 | 0\|0\|0 | 2 | 0\|0\|0 |
| f0181 | afternoon | 2 (1/1) | 1 | 1\|0\|0 | 1 | 1\|0\|0 | 1 | 1\|0\|0 |
| f0191 | afternoon | 2 (0/2) | 0 | 0\|2\|0 | 1 | 0\|1\|0 | 0 | 0\|2\|0 |
| f0192 | afternoon | 1 (0/1) | 1 | 0\|0\|0 | 1 | 0\|0\|0 | 1 | 0\|0\|0 |
| f0195 | afternoon | 3 (0/3) | 0 | 0\|3\|0 | 0 | 0\|3\|0 | 0 | 0\|3\|0 |
| **total** | | 49 (18/31) | **36** | **8\|5\|1** | **39** | **6\|4\|1** | **38** | **6\|5\|1** |

In f0195 all three variants give 0 answers and miss all 3 AT mines.

Over these 23 frames there is only one answer on no box per variant (f0075). The differences between variants are 1–2 misses each (f0098, f0164, f0191).

Cross-check: on these 23 frames my V0 and V1 outputs are identical to the writer's earlier full-dev runs `writer/work/ev_lab` and `writer/work/ev_writer` (0 of 23 frames differ).

## Commands (from writer_review/minefree, OMP_NUM_THREADS=1, at most 3 workers)

```
python3 -B build.py                         # composites/ (5 min)  -> out/build.log
python3 -B check_exact.py 4                 # exactness vs lab caches -> out/check_exact.log
python3 -B run.py minefree V0 V1 V2 V3 V4   # 36 min
python3 -B run.py fewmine V0 V1 V2          # 16 min
python3 -B run.py orig V0 V1 V2             # 2 min      -> out/run.log
python3 -B analyze.py > out/tables.txt
```

Raw outputs: `out/<set>_<V>/<fid>.npz` (all rows of detect(), threshold).

The variants are run through `common.load_model` and the override merge of `s10_eval.py`.

## Failures and approximations

- No detector exceptions occurred and no composites failed.
- The composite rebuild is exact.
- The only departure from the lab's instrument is the split in step 2, which uses the writer's layout export and labels rather than the lab's r3 labels (see section 2).
