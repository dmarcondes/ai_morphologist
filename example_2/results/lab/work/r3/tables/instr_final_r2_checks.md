# Checks of the r3 instruments, run `final_r2`

## r3 `imp_th_0` vs r2 `therm_arclen` (73 frames)

Frames with identical answer rows and threshold: 73 of 73.

| run | all | morning | noon | afternoon |
|---|---|---|---|---|
| r3 imp_th_0 | 36 / 24 / 42 | 8 / 18 / 16 | 20 / 2 / 5 | 8 / 4 / 21 |
| r2 therm_arclen | 36 / 24 / 42 | 8 / 18 / 16 | 20 / 2 / 5 | 8 / 4 / 21 |

Cells: AP missed / AT missed / FA at the operator threshold.

## r3 `dev` vs r2 `dev` (73 frames)

Frames with identical answer rows and threshold: 73 of 73.

| run | all | morning | noon | afternoon |
|---|---|---|---|---|
| r3 dev | 33 / 20 / 46 | 8 / 15 / 18 | 17 / 2 / 5 | 8 / 3 / 23 |
| r2 dev | 33 / 20 / 46 | 8 / 15 / 18 | 17 / 2 / 5 | 8 / 3 / 23 |

Cells: AP missed / AT missed / FA at the operator threshold.

## Operator seconds per frame (4 processes in parallel)

| set | frames | median s | max s |
|---|---|---|---|
| cam_0_100 | 217 | 4.49 | 5.28 |
| cam_20_0 | 217 | 5.70 | 9.92 |
| cam_20_50 | 217 | 5.42 | 8.69 |
| cam_40_0 | 217 | 4.67 | 5.59 |
| cam_40_50 | 217 | 4.47 | 5.99 |
| cover_100 | 73 | 6.23 | 8.27 |
| cover_25 | 73 | 4.61 | 6.89 |
| cover_50 | 73 | 5.39 | 9.26 |
| cover_75 | 73 | 5.69 | 8.36 |
| dev | 73 | 5.36 | 7.35 |
| imp_th_0 | 73 | 3.07 | 4.41 |
| imp_th_ap_+16 | 73 | 8.44 | 12.11 |
| imp_th_ap_+16_slot | 70 | 11.09 | 15.33 |
| imp_th_ap_+32 | 73 | 8.14 | 12.10 |
| imp_th_ap_+32_slot | 70 | 11.18 | 16.64 |
| imp_th_ap_+4 | 73 | 5.17 | 7.64 |
| imp_th_ap_+4_slot | 70 | 10.78 | 15.79 |
| imp_th_ap_+8 | 73 | 6.03 | 8.73 |
| imp_th_ap_+8_slot | 70 | 8.55 | 15.07 |
| imp_th_ap_-16 | 73 | 8.27 | 12.86 |
| imp_th_ap_-16_slot | 70 | 8.73 | 13.49 |
| imp_th_ap_-8 | 73 | 9.43 | 12.26 |
| imp_th_ap_-8_slot | 70 | 11.01 | 18.08 |
| imp_th_at_+16 | 73 | 2.67 | 4.39 |
| imp_th_at_+16_slot | 70 | 3.50 | 4.60 |
| imp_th_at_+32 | 73 | 2.39 | 4.22 |
| imp_th_at_+32_slot | 70 | 2.10 | 3.60 |
| imp_th_at_+4 | 73 | 3.15 | 4.28 |
| imp_th_at_+4_slot | 70 | 3.29 | 4.50 |
| imp_th_at_+8 | 73 | 2.80 | 4.30 |
| imp_th_at_+8_slot | 70 | 3.48 | 4.41 |
| imp_th_at_-16 | 73 | 3.36 | 4.41 |
| imp_th_at_-16_slot | 70 | 2.14 | 4.00 |
| imp_th_at_-8 | 73 | 3.12 | 4.40 |
| imp_th_at_-8_slot | 70 | 3.07 | 4.37 |
| imp_vis_ap_+16 | 73 | 9.39 | 14.65 |
| imp_vis_ap_+16_slot | 70 | 5.54 | 8.49 |
| imp_vis_ap_+4 | 73 | 7.21 | 10.13 |
| imp_vis_ap_+4_slot | 70 | 7.98 | 12.29 |
| imp_vis_ap_+8 | 73 | 7.61 | 12.09 |
| imp_vis_ap_+8_slot | 70 | 6.01 | 8.60 |
| imp_vis_at_+16 | 73 | 3.01 | 4.43 |
| imp_vis_at_+16_slot | 70 | 4.06 | 6.22 |
| imp_vis_at_+4 | 73 | 2.24 | 4.34 |
| imp_vis_at_+4_slot | 70 | 2.62 | 4.62 |
| imp_vis_at_+8 | 73 | 2.53 | 4.27 |
| imp_vis_at_+8_slot | 70 | 2.23 | 4.43 |

Total operator time 22178 s over 4097 frame runs (5.41 s each); wall time of the runs: see work/r3/runs/final_r2/run.log.

## Unit of c: s (this instrument) / s (referee P, pixel residual MAD), 25 frames (every 9th)

| size | median | 10% | 90% |
|---|---|---|---|
| AT | 0.95 | 0.62 | 1.34 |
| AP | 0.67 | 0.35 | 1.02 |

```
2026-11-28T20:07:26 start final_r2 sets=dev imp_th_0 imp_th_at_+4 imp_th_at_+8 imp_th_at_+16 imp_th_at_+32 imp_th_at_-8 imp_th_at_-16 imp_vis_at_+4 imp_vis_at_+8 imp_vis_at_+16 imp_th_at_+4_slot imp_th_at_+8_slot imp_th_at_+16_slot imp_th_at_+32_slot imp_th_at_-8_slot imp_th_at_-16_slot imp_vis_at_+4_slot imp_vis_at_+8_slot imp_vis_at_+16_slot imp_th_ap_+4 imp_th_ap_+8 imp_th_ap_+16 imp_th_ap_+32 imp_th_ap_-8 imp_th_ap_-16 imp_vis_ap_+4 imp_vis_ap_+8 imp_vis_ap_+16 imp_th_ap_+4_slot imp_th_ap_+8_slot imp_th_ap_+16_slot imp_th_ap_+32_slot imp_th_ap_-8_slot imp_th_ap_-16_slot imp_vis_ap_+4_slot imp_vis_ap_+8_slot imp_vis_ap_+16_slot every=3 nproc=4 opdir=/lab/operators/final
2026-11-28T21:32:48 end, wall 5122 s
2026-11-28T21:32:50 start final_r2 sets=dev cover_25 cover_50 cover_75 cover_100 every=3 nproc=4 opdir=/lab/operators/final
2026-11-28T21:41:21 end, wall 511 s
2026-11-28T21:41:22 start final_r2 sets=cam_20_0 cam_20_50 cam_40_0 cam_40_50 cam_0_100 every=1 nproc=4 opdir=/lab/operators/final
2026-11-28T22:11:14 end, wall 1792 s
```
