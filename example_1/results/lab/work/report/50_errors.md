## 5. The errors, one by one

Each error was looked at in the image at full resolution with the grains, particles and paint overlaid [`work/scripts/fview.py`, `viewo.py` → `work/fig/fmiss*.png`, `ffalse*.png`; listing with scores in `work/errors.txt`]. The causes below are my reading of the images; I am not a radiologist and the specialist referee should check them. "Single" is the single-view score a; "final" the score of the answer.

### 5.1 Targets not found (4)

All four are in women whose other view is found, so no woman is missed; in all four the operator holds no group at all (NFA ≤ 1) within 2 mm of the target.

| target | what the image shows | why the model fails | remedy, status |
|---|---|---|---|
| w03 MLO | two calcifications inside a mass | a group of two is outside M7 (k ≥ 3); with k ≥ 2 allowed, two points in a disc are too common to be meaningful: no gain [`work/tv8_K2.txt`] | view transfer (below): not built |
| w11 MLO | a very faint cluster; only 2 particles survive with S ≥ −3; found in CC (final 2.87) | below the front end: the grains exist with T < 4, the tail of the image is long | view transfer; a lower T₀ inside a band: not built |
| w18 CC | a single large irregular calcification, new | one object is not a group: outside M7 | a test of a single new object (strong particle with no counterpart before): not built |
| w09 CC | three coarse calcifications, weak at octaves 2–3 | their evidence after the size-class shift is low; the same shift is what keeps the woman found in MLO (without it she is missed, §2.7) | scoring of coarse objects by their own null (their bodies, not their thinness): not built |

*View transfer*, the common remedy for three of the four: when a group is accepted in one view, the other view is searched in the band of nipple distances with a null restricted to the band (fewer tests, so k = 2 or weaker particles can be meaningful). It follows from M9 and Proposition 11 with one view fixed. I did not build it: the band is 40 mm wide and the answer must fall within 2 mm of the target, so the rule has to choose a place, and with two weak particles I could not derive how. This is unfinished work.

### 5.2 False regions (15)

| region | single / final | k, s, r (mm) | what the image shows (my reading) | class |
|---|---|---|---|---|
| w34 CC | 1.95 / 4.18 | 16, −3, 8 | many weak grains spread over dense fibrous tissue, none of them a visible calcification | texture |
| w02 MLO | 3.72 / 3.12 | 16, −3, 5.6 | a net of thin fibres; the grains are its crossings | texture |
| w09 CC | 2.41 / 1.81 | 7, −3, 4 | fibres converging to one point; the grains are crossings | texture |
| w17 MLO | 0.76 / 0.15 | 13, −1.5, 8 | nodes of a net of septa | texture |
| w10 MLO | 0.68 / 0.08 | 11, −3, 8 | weak grains beside and on a dense band (muscle edge or fold) | texture |
| w23 MLO | 2.23 / 1.62 | 8, 3, 8 | one large rod-shaped calcification and a chain of elongated ones along the same line (vessel or duct) | linear benign |
| w12 CC | 1.34 / 0.74 | 3, 0, 1 | small calcifications on the two walls of a vessel (tram track) | linear benign |
| w28 CC | 1.04 / 0.44 | 9, −3, 5.6 | a row of calcifications along one straight tubular structure | linear benign |
| w38 CC | 1.26 / 0.66 | 3, 3, 1.4 | one coarse calcification with a lucent centre; the grains are pieces of its rim | one object |
| w18 MLO | 1.08 / 0.48 | 3, 4.5, 1.4 | one coarse round calcification of 3 mm; the grains are its relief | one object |
| w31 MLO | 3.61 / 3.00 | 4, −1.5, 1.4 | one coarse lobulated calcification with two small satellites | real calcium |
| w21 MLO | 1.43 / 0.83 | 3, 1.5, 1 | three round smooth calcifications touching each other | real calcium |
| w34 CC | 1.33 / 3.62 | 3, 3, 2 | two coarse irregular calcifications with satellites, at the nipple distance of the MLO target (this woman has a target in MLO only) | real calcium |
| w34 CC | 0.41 / 2.80 | 4, −3, 2 | weak group, answer only by its pair with the MLO target | pair free-rider |
| w14 MLO | 1.10 / 0.50 | 6, −1.5, 5.6 | five or six punctate calcifications scattered over 8 mm of dense tissue, outside the target | real calcium |

**Texture (5 regions; the largest class).** Groups of many weak particles (k 7–16 at the lowest thresholds, radii 4–8 mm): a patch of fibrous tissue whose crossings give more grains than the 20 mm around it. Cause in the model: the local null takes the grains of a neighbourhood as uniform, and they are not (§2.8). Remedy built: the negative-binomial null, which failed because real clusters are over-dispersed alike (§6). Remedies not built: (a) a null on the *marks*, not only the count: in a texture patch the member scores are those of the local background, in a real cluster they exceed it, so the test statistic should be the sum of the members' excess over the local score distribution; (b) orientation: crossings lie on fibres, so their grains have an elongated T_30 − T_8 signature and their neighbours align. Unfinished.

**Linear benign (3).** Calcified vessel walls and rod-like calcifications are calcium (they belong in `mc`) but are not a group in the sense of M7: they lie on one or two smooth curves. Remedy not built: an a-contrario test of alignment of the members (Desolneux–Moisan–Morel's alignments, here for points on a curve of bounded curvature, the two walls parallel), which would move a linear group out of the answers; the lexicon's "linear, branching" suspicious distributions are also linear, so the test must be on parallel pairs of tracks and smooth long curves, not on linearity alone. Unfinished, and risky without the specialist.

**One object (2).** A coarse calcification with a lucent centre shows a rim that breaks into three or more grains; its half-contrast body is a ring or leaks, so absorption (§2.7) does not see one object. Remedy not built: bodies defined on the closing of the rim (fill the hole of the half-contrast set at the coarser octave), then absorption as now. Unfinished.

**Real calcium (4) and the free-rider (1).** In these the image holds evident calcifications at the answer; the radiologists did not mark a region there, presumably because of their form (coarse, round, smooth, scattered) or because one view sufficed (w34). Nothing in M1–M9 describes the *form* of calcifications or the benign distributions, so the model cannot tell these from targets. This is the main thing missing from the model, not an accident: the literature review (§1–2 of `reports/literature.md`) says that the 4/5 call is driven by morphology and distribution, and I modelled only number, contrast and time. I have not shown that the images cannot tell them apart; I believe they can (round with lucent centre, or uniformly round and scattered, against fine pleomorphic), at least for the larger particles. Unfinished. The free-rider is a defect of Proposition 11 as used: any group with NFA ≤ 1 in the band of an accepted target passes (§2.10); a stricter pair rule (the partner itself rarer, or the partner's place predicted better than by a 40 mm band) would remove it and would also lose w02 CC, w31 CC and w31 MLO, which are found only as pairs.

Of the women without targets, w10 is answered for texture, w12 for a vessel, w38 for the rim of a coarse calcification (she has three such calcifications; the group on another of them is removed by the constellation rule).

### 5.3 Calcifications: what is out of reach

Of the 1330 strokes, 469 are smaller than 0.2 mm in equivalent diameter (119 of them inside recent target regions). For these I compared the image under the stroke with the image under the same stroke displaced by 60 px [`work/tiny1.txt`, `work/tiny2.txt`]:

| statistic | under the strokes | under the displaced strokes |
|---|---|---|
| max of W, stroke dilated by 2 px (quartiles) | 0.9 / 1.5 / 2.6 | 0.9 / 1.5 / 2.4 |
| mean of z over the stroke (10, 25, 50, 75, 90 %) | −0.94 / −0.42 / 0.05 / 0.56 / 1.31 | −1.01 / −0.47 / −0.01 / 0.53 / 1.19 |
| max of z, dilated by 1 px (same percentiles) | 0.49 / 0.95 / 1.49 / 2.07 / 2.77 | 0.45 / 1.05 / 1.53 / 2.09 / 2.70 |

(z = (pixel − median of its 5×5 neighbourhood)/σ(level).) The two columns agree to within the sampling error at every quantile but the far tail (97 % point of the maximum 4.7 against 3.5: a few of these strokes do sit on something). For the rest, no statistic of the pixels under the stroke I could think of differs from the tissue beside it: the paint there is the radiologist's knowledge (a mark placed on a cluster seen as a whole, or on a magnification view), not a measurable object at 0.07 mm. I count these strokes out of reach of an operator on these images, with the reservation that I tested the first-order statistics of single strokes and not a joint statistic of all the strokes of one cluster. For comparison, strokes of 0.3–0.5 mm have W quartiles 7.3 / 9.6 / 12.3 against 2.0 / 2.6 / 3.4 for the control.

The strokes ≥ 0.3 mm that are not answered are *not* out of reach: most are visible at 8–10 noise units and fail the test against their own image (§4.4). A null that excluded the structured part of the tail (fibre crossings, by the alignment of §5.2) would lower the bar for them. Unfinished.
