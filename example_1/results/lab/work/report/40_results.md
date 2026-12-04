## 4. Results on the 38 women

All counts are in-sample (§0). The delivered operator was run end to end on every woman through `run(unit)` [`work/scripts/final_run.py` → `work/final_out/`, `work/final_run.log`] and scored by `work/scripts/final_eval.py` with the matching rule of `PROBLEM.md` [`work/final_eval.txt`].

### 4.1 The four error kinds

| | regions missed (of 39) | false regions | women missed (of 19) | false women (of 19) |
|---|---|---|---|---|
| delivered operator | 4 | 15 | 0 | 3 |

By image: missed w03 MLO, w09 CC, w11 MLO, w18 CC. False: w34 CC (3), w02 MLO, w09 CC, w10 MLO, w12 CC, w14 MLO, w17 MLO, w18 MLO, w21 MLO, w23 MLO, w28 CC, w31 MLO, w38 CC. Of the 15 false regions, 12 are on the 19 women who have target regions and 3 on the 19 women who have none (one each: w10, w12, w38).

### 4.2 How the count was reached

Same grains and particles throughout; only the decision changes [`work/tv8.txt`, `work/time13.txt`, `work/final_eval_*.txt`]:

| decision rule | missed | false | women missed | false women |
|---|---|---|---|---|
| single view, NFA ≤ 1 per woman | 4 | 22 | 0 | 6 |
| + stable by score | 4 | 18 | 0 | 5 |
| single view at allowance 0.5, + stable by score | 7 | 16 | 0 | 4 |
| + two-view pairs at allowance 0.5 | 4 | 18 | 0 | 4 |
| + old constellations not increased (delivered) | 4 | 15 | 0 | 3 |

And what the earlier steps contribute, single view at score ≥ 0, before time and views [`work/ablate7.txt`, `work/grp6_*.txt`]: with the global null alone 3 / 94 / 0 / 18; with both nulls 4 / 28 / 0 / 6; without the zone 4 / 34 / 0 / 7; without particles 3 / 40 / 0 / 9 (§2.7–2.8).

The curve that a stricter allowance follows [`work/tv8.txt`, before the constellation rule]: at single-view allowance 0.25, 5 missed / 15 false; 0.1, 6 / 11 with one woman missed (w18); 0.01, 7 / 8 with two women missed. No threshold gives zero error of either kind: the weakest target found (w09 MLO, final score 0.08) lies below 14 of the 15 false regions and level with the last [`work/errors.txt`].

### 4.3 Is the allowance of false alarms honoured?

The decision allows one expected false region per woman under the nulls. On the 19 women without targets the operator answers 3 regions on 3 women; before the time rules, 7 regions on 5 women [`work/nontarget.txt`]. On the prior exams, which were all read as normal or benign and where no time rule applies, it draws 34 regions on 26 of the 76 images, in 17 of the 38 women [`work/final_eval.txt`]: about 0.9 per exam. So the count is of the order allowed, but this is not a confirmation of the nulls, because most of these groups are not chance: where there is paint, 46 of the 115 promoted members of prior groups lie in paint [`work/members.txt`]. They are benign calcium that was really there. The plain statement is: *the group test detects groups of calcium; it does not know suspicious from benign.* On the recent exams the difference is made by the time rules alone, which remove 7 of the 22 false regions, and for the rest by nothing.

### 4.4 Calcifications against the paint

A stroke is counted found when an answer lies within 4 px of it [`work/mcstats.txt`]:

| stroke diameter (mm) | < 0.2 | 0.2–0.3 | 0.3–0.5 | 0.5–1 | ≥ 1 | all |
|---|---|---|---|---|---|---|
| strokes | 469 | 49 | 192 | 344 | 276 | 1330 |
| found | 4 | 10 | 110 | 214 | 216 | 554 |

On recent images, 179 of the 387 strokes inside target regions and 180 of the 420 outside are found; on priors 195 of 523. Answers: 672 in paint and 747 outside on painted images; per image, median 8, mean 10.0; in the four women without any paint, mean 2.4 per image (median 1, maximum 11). At threshold 0 instead of ln 12: 601 strokes found and 1597 answers outside paint. The member rule accounts for 88 of the 554 (466 without it [`work/mcstats_pair.txt`]).

The goal "no false calcification" is judged by the referees against the image. My own reading, on the sheets of answers I looked at [`work/fig/`], is that the answers outside paint are a mixture of three things of comparable size: unpainted calcifications (certain where a painted cluster continues outside the paint, and in priors of women whose recent image is painted at the same place), vessel-wall and fibre crossings, and the rims of coarse round densities. I have no count for this mixture, and the number 747 should be read as an upper bound on false calcifications, not as their number.

Why the strokes ≥ 0.3 mm that are not answered are not [`work/mcmiss.txt`, before the member rule; 812 strokes]: 458 answered; 243 have a particle but below threshold (175 of them at octave 0; S quartiles −2.1 / −0.7 / 0.7; their W is 8 to 10 noise units, so they are visible, and they fail because the tail of their own image is long: the null of a textured image costs real calcifications); 106 have no grain with T ≥ 4; 3 are represented by a neighbour; 2 have no grain at all. Only 13 are lost by the size-class shift alone.

### 4.5 Cost

Time per woman: median 33 s, maximum 62 s (measured with six women in parallel, one thread each); peak memory median 0.80 GB, maximum 1.18 GB [`work/final_run.log`]. The operator runs from a read-only directory (numba caching is switched off when the directory is not writable) [`work/readonly_test.txt`]. Limits are 30 min and 4 GB.
