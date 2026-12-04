## 3. Constants

Class **E**: estimated from the images by a stated estimator. **T**: estimated from the targets, as a parameter of the model (closed form, no search over operator outputs). **C**: convention of the a-contrario method or of the lexicon. **J**: judgement; set once from the geometry of the model or by looking at intermediate images, and *not* derived. "Sens." says whether a sensitivity was measured.

| constant | value | class | source / estimator | sens. |
|---|---|---|---|---|
| σ(g), 24 level classes | per image, octave | E | 1.4826 MAD of the band H per class of level (§2.2) | – |
| N, b per cell | per image | E | count and median/ln 2 of the excesses over T₀ (§2.6) | calibration `calib7.txt` |
| b fallback | ×1.25 of the finer octave when N < 30; floor 0.25 | J | ratio of b between octaves ≈ 1.25 (`mcmiss.txt`) | no |
| TOL_T | 15 mm | E | 84 % of excess pairs of strong particles within 15 mm (`time8.txt`) | 10/15/20/30: false 19/18/18/18, missed 4/4/5/5 (`time10.txt`) |
| ρ | 1 mm | E (weak) | half of the excess of matched distances within 1 mm (`time11.txt`) | 0.75/1/1.5: false 16/15/15 |
| σ_S | 3.9 | E (thin) | 1.4826 MAD of score differences of 87 identified pairs (`time14.txt`) | none below 13 |
| δ (size-class shift) | 3.45 | T | ln OR_MH / slope, from the paint (§2.7; `octpaint.txt`) | halves 2.77–3.81; without: 5/17/1/5 vs 4/18/0/4 |
| SUP | 15 mm | T | size of a target (median diameter 16.7 mm, `facts.txt`) | no |
| TOL_V | 20 mm | T | 14 of 17 target pairs within 20 mm (`tv7.txt`) | 10/15/20/30: false 17/17/18/19, missed 4 (`tv8.txt`) |
| mc threshold | ln 12 | C | NFA ≤ 1 per image over 12 cells (Prop. 6) | `mcstats.txt` at 0, −3 |
| region threshold | 0 | C | expected false / allowance ≤ 1 | curves in `tv8.txt` |
| E_SINGLE, E_PAIR | 0.5, 0.5 | C | one expected false region per woman, split evenly | e₁ 0.25/0.1/0.01: missed 5/6/7, false 15/11/8 (`tv8.txt`) |
| MU_MAX | 1 | C | one expected background member per group (Prop. 12) | no |
| level of the increase test | 1.645 | C | one-sided 5 % | 1.0–2.33: no change |
| KMIN | 3 | C | lexicon: a group is at least 3 (literature §1.4) | KMIN 2: no gain (`tv8_K2.txt`) |
| radii | 1…8 mm, ×√2 | C | lexicon: grouped within 1 cm (literature §1.3) | no |
| half contrast | W/2 | C | resolution convention (Prop. 7); bodies | no |
| T₀ | 4 | J | the tail must start above the bulk of noise maxima; the white-noise sd of J is 1.49 | no |
| H₀ | 2.5 | J | any value ≤ T₀ loses nothing (Prop. 4) | by proof |
| H₁ | 1.5 | J | floor of the connected operators; changes contrasts by ≤ 1.5 | no |
| B | disc of 5 px | J | smallest disc with a centre and an isotropic shape that a 2–3 px grain cannot contain | no |
| G₁ pre-smoothing | 1 px | J | scale of the smallest object | no |
| lengths L | 8, 15, 30 px | J | > B; factor ≈ 2; 30 px = 2.1 mm at octave 0 | a fourth length of 60 px: no gain (history, `work/STATE.md`) |
| octaves | 4 | J | thin at 0.35 mm … 2.8 mm | no |
| merge radius | 4 px (coarser) | J | localisation of a maximum across one octave | no |
| RB | ±24 px | J | a body longer than 10 B is not compact | no |
| D_ZONE | 6 mm | J | skin line and its folds (C6) | without zone: +6 false, 0 fewer missed (`ablate7.txt`) |
| margin | 2 mm + B | J | opening undefined at the edge | no |
| R (local null) | 20 mm | J | larger than a target, smaller than the breast | no |
| CLEAR | 10 mm | J | members of an extracted group | no |
| thresholds s | −3…12, step 1.5 | J | from the weakest particle kept to strong calcifications | no |
| breast mask | 31 px mean, air + 40 | J | separates air from tissue in all 152 images (checked by eye) | no |

Three constants are estimated from targets (δ, SUP, TOL_V). None of them was chosen by the error counts: for TOL_V the error counts would have preferred 10–15 mm (17 false instead of 18), and I kept the value of the estimator. The class J has sixteen entries that are not derived. They are the weak part of the explanation: I can say what each one means in the model and why its order of magnitude is forced, but not why 4 and not 3.5.
