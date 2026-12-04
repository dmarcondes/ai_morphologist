# Writer's operator under white-balance / exposure / tone changes of the visible image (8-bit)

Operator: writer/operator (default PARAMS). All 217 training frames. Only the visible image is transformed; the thermal image is left as is.
The output is uint8, made by rounding and then clipping to [0,255]. Errors are: AP not found | AT not found | answer points that found no mine.

## Baseline check
I re-ran the baseline with the review copy and no transform. Result: 80 | 60 | 163 (morning 16|41|76, noon 45|1|32, afternoon 19|18|55).
s11 against writer/work/ev_writer: +0 / +0 / +0, frames whose errors differ: 0. The answers in all 217 npz files are bit-identical (max abs diff 0).

## Results (baseline 80 | 60 | 163)

"Clipped share" is the share of all 71,106,560 pixels where at least one channel rounds to more than 255 and is therefore clipped. Before any transform, 0.41% of pixels already have a channel at 255.

| transform | clipped share | AP not found | AT not found | false points | by session (morning / noon / afternoon, AP|AT|false) | s11 B - A (s.e. by block bootstrap), frames changed |
|---|---|---|---|---|---|---|
| baseline (re-run) | 0 | 80 | 60 | 163 | 16\|41\|76 / 45\|1\|32 / 19\|18\|55 | +0 / +0 / +0, 0 frames |
| wb_a (1.08,1.02,0.84) | 1.372% (R 975,064 px, G 79,270, B 0) | 85 | 76 | 180 | 22\|56\|66 / 46\|2\|50 / 17\|18\|64 | AP +5 +- 5.9 \| AT +16 +- 6.6 \| false +17 +- 11.4 ; 86 frames |
| wb_b (0.92,1.00,1.16) | 0.916% (B only) | 87 | 69 | 173 | 22\|51\|79 / 47\|1\|37 / 18\|17\|57 | AP +7 +- 5.7 \| AT +9 +- 5.8 \| false +10 +- 10.7 ; 72 frames |
| wb_c (1.16,1.00,0.92) | 3.055% (R only) | 82 | 98 | 232 | 26\|79\|51 / 43\|3\|112 / 13\|16\|69 | AP +2 +- 9.8 \| AT +38 +- 17.4 \| false +69 +- 29.5 ; 121 frames |
| expo_up (x1.30) | 8.334% | 100 | 66 | 168 | 22\|45\|79 / 58\|3\|33 / 20\|18\|56 | AP +20 +- 7.0 \| AT +6 +- 5.1 \| false +5 +- 9.9 ; 97 frames |
| expo_down (x0.60) | 0 (rounding only) | 77 | 62 | 165 | 14\|42\|72 / 44\|2\|36 / 19\|18\|57 | AP -3 +- 3.8 \| AT +2 +- 2.4 \| false +2 +- 7.3 ; 49 frames |
| gamma (^0.7) | 0 (non-affine) | 92 | 62 | 161 | 12\|38\|80 / 57\|1\|25 / 23\|23\|56 | AP +12 +- 7.5 \| AT +2 +- 6.8 \| false -2 +- 11.5 ; 92 frames |

The operator raised no exceptions. Frames without an answer: base 2, wb_a 2, wb_b 2, wb_c 1, expo_up 4, expo_down 1, gamma 4.

For comparison, the referee's lab-operator figure was 90/61/142 -> 86/73/144, with morning AT not found 42 -> 54. With wb_a, the writer's operator goes from 80/60/163 to 85/76/180, with morning AT not found 41 -> 56.

## Exactness check of Prop. 1 (wb_a gains, 10 frames FRAMES[::22], model.statistics V stack, values in [0, ~42])
- Float rgb versus float rgb*gains (no rounding, no clipping): max |dV| per frame is 8.6e-05 to 1.7e-04, and 1.67e-04 over all 10 frames. This is float32 noise, so the proposition holds on real-valued images.
- Float rgb versus round(rgb*gains) (integers, NOT clipped, values above 255 kept): max |dV| per frame is 1.23 to 2.48, and 2.48 over all frames. Mean |dV| per frame is 0.024 to 0.058. Had the result been clipped, 50,382 of 3,276,800 pixels (1.54%) would have gone above 255.
- So rounding to integers alone, with no clipping, already moves V by up to about 2.5 (on a -ln p scale). This fits the expo_down result, which has no clipping and still changes 49 frames. Clipping is not the only way the premise fails. Quantisation alone is enough to change answers.

## Commands (all outputs under writer_review/wb/)
```
W=$R/writer_review/wb; cp -r $R/writer/scripts $W/scripts
# edits in the copy only: s10_eval.py Pool(10)->Pool(3); lib/common.py ROOT='$R'; lib/transforms.py _ROOT='$R'
#   + appended wb_a, wb_b, wb_c, expo_up, expo_down, gamma (visible only; np.clip(np.round(.),0,255).astype(uint8))
cd $W; export OMP_NUM_THREADS=1
python3 -B scripts/s10_eval.py $R/writer/operator $W/out/base
python3 -B scripts/s11_compare.py $R/writer/work/ev_writer $W/out/base
python3 -B clipcount.py $W                      # -> out/clipcount.txt
python3 -B exact.py $W $R/writer/operator       # -> out/exact.txt
run_all.sh: for t in wb_a wb_b wb_c expo_up expo_down gamma:
  python3 -B scripts/s10_eval.py $R/writer/operator $W/out/$t '' $t   # -> out/$t.log
  python3 -B scripts/s11_compare.py $R/writer/work/ev_writer $W/out/$t  # -> out/$t.cmp
```
