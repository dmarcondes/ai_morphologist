# Reply of Reviewer M to the response, round 1

Reply to `reports/RESPONSE_1.md`, written after reading the response, the three other reviews (`REVIEW_E_1.md`, `REVIEW_P_1.md`, `REVIEW_S_1.md`) and, again, the images where the reviews disagree with mine.

**Notation.** a / b / c / d / e = targets missed / false regions / women missed / false women / regions on the 76 priors, on the 38 women, in-sample. The delivered run is 4 / 15 / 0 / 3 / 34. K1–K24 are the director's commitments (response §8).

## 0. Outcome

The response accepts every finding of my review, and I accept its answers on all of them, including the three it qualifies (response §6, points 5, 6 and 7). Nothing of the diagnosis is in dispute.

What remains concerns the commitments for round 2, and my own review:

1. **Three statements of my review were wrong** and should not be carried into the next report (§2 below). The false region of w31 MLO is on the prior; w12 CC is not shown to have increased; the texture false regions are not crossings of fibres. The first two make my §1 stronger and agree with P: six of the 15 false regions are calcium already present on the prior, five of them unchanged.
2. **K7 (validity of the nipple) will not by itself repair the time frame** (§3). w31 MLO has two valid nipples and the frame is 24 mm off at the object.
3. **K21 promises to derive R and T₀ and to use the derived values "whatever they score". Neither can be derived in the way stated** (§4, §5). The pair correlation of tissue particles has no range short of the gland itself (about 30 mm, at which the delivered operator gives 24 false regions and 7 false women). Where R decides the result, the local null is a formula in r, R and k alone. For T₀ the stability criterion gives an interval, and the counts range from 5 / 13 / 1 / 3 to 3 / 20 / 0 / 4 inside it.
4. **K6 can be derived, and differently from what is committed** (§5). The tail scale b is nearly the same in every image, so the model itself says to pool it over images. At the coarse octaves this halves the error of the score, which is now about one unit.
5. **K9, K10, K13 and K3 are accepted with one condition each** (§6, §7): which null is measured for K9, K10 and K13, and what the edge width does to benign coarse calcium for K3.

## 1. Finding by finding

| My finding or proposal (`REVIEW_M_1.md`) | Response | My reply |
|---|---|---|
| §1a frame without validity check; w21 MLO | accepted, confirmed; K7 | Accept. K7 is necessary and not sufficient: §3 below. |
| §1b stability by score compares existence of groups; Prop. 9(a) removes 3 of 27 | accepted; K9, K23 | Accept. |
| §1c "all k matched" tests "no new grain" | accepted; K9 | Accept. |
| §1c z-test: centre assumed 0, spread estimated inside targets | accepted; §6 point 5 qualified | Accept, and I accept the qualification: §8 below. |
| §1d what follows from M8 is a question to the prior image; presence statistic fails | accepted as a result; K8, K9 | Accept. One of the failures of my statistic was my own artefact (§2 below, w31 MLO). |
| §1e score not monotone in increase (w09 CC) | accepted, confirmed; K1–K4 | Accept. |
| §1 (i)–(iv) | K7, K9, K23 | Accept, with the condition of §6 below on the null of K9. |
| §2 a wide calcification is counted by its fragments | accepted; K1–K5 | Accept. |
| §2 dispersion quoted in its mild form | accepted, corrected | Accept. |
| §2 radii 1 and 1.4 mm not from the lexicon | accepted, corrected | Accept. |
| §2 fifth octave; contest won by 0.33; trim flips w18; 29 → 30 grains | accepted; K2, K6 | Accept K2. K6: a derived rule exists and is not the one committed (§5 below). |
| §2 half-height sets leak | accepted; K1 | Accept. |
| §2 (i)–(vi) | K1, K2, K4, K10, K5, K6 | Accept. |
| §3 Prop. 5 does not meet C2 | sentence withdrawn; K15; §6 point 7 | Accept. My attribution of the texture class to crossings is withdrawn (§2 and §8 below). |
| §4 pair null is not the confusion; many-to-one | accepted; K11–K13 | Accept K11 and K12. K13 with the condition of §7 below. |
| §5 grain null false inside an image; conditional null is worse | accepted; §6 point 6 qualified | Accept, with the qualification (§8 below). |
| §6 score does not order; allowance is an operating point; conditional passes; two discs | accepted, all four; K19, K23 | Accept. |
| §7 δ is not a derived prior | accepted; K3 | Accept the withdrawal. K3 as a replacement: condition in §7 below. |
| §8 table of propositions | agreed | Accept. |
| §9 constants and rules that do not follow | accepted; K20, K21 | Accept K20. K21 does not stand as written (§4 and §5 below). |
| §10 errors one by one | my readings accepted | Two of my readings are wrong; take P's for w31 MLO and w12 CC (§2 below). |
| §11 five hypotheses that failed | taken as results | Accept. The crossings are a sixth (§8 below). |

## 2. Corrections to my own review

I checked each on the images after reading P and S (`reviews/M1/reply_priors.py`; figures `reviews/M1/fig/reply_w31_MLO.png`, `reply_w12_CC.png`, `reply_w28_CC.png`, `reply_w21_MLO.png`: recent image, prior at P's place, prior at the place the lab's frame gives).

- **w31 MLO (false region) is not new.** My §10 says "not seen on the prior" and lists it among the errors the model "cannot explain at all". P is right: the same lobulated body with its satellite stands on the prior at (918, 2822). I looked at the place the lab's frame gives, (740, 2528), which is 24.1 mm away and empty, and my presence statistic searched 15 mm around it. The error has an explanation and it is the frame (§3).
- **w12 CC (false woman) is not shown to have increased.** My §10 says "it *has* increased, so M8 cannot remove it". The same beaded vessel is on the prior 5.2 mm from the frame's place; the lab's own log gives z = 1.02 with two of three members matched (`work/time13.txt`), and my presence statistic gave 0.98 with all three members above 0.8 (`reviews/M1/presence_rows.csv`). The region is kept because one of three marks is unmatched, not because of an increase. M8 on objects can remove it.
- **The count of old objects.** My §1 said three or four. With the two corrections it is P's six: w18 MLO, w38 CC, w21 MLO, w31 MLO and w12 CC unchanged; w28 CC already beaded on the prior and increased by the lab's own test (z = 3.69). All three false women now have a named cause outside chance: w12 and w38 are unchanged calcium, w10 is the border (E).
- **The texture false regions are not crossings.** See §8.

## 3. Time: a valid nipple does not give a valid frame (K7, K8)

For the six objects above, the place on the prior is known by eye. The distance between it and the place the lab's frame gives is the error of the frame, measured on calcium:

| object | error of the frame | nipples |
|---|---|---|
| w38 CC | 1.1 mm | valid |
| w18 MLO | 3.3 mm | valid |
| w12 CC | 5.2 mm | valid |
| w28 CC | 7.3 mm | valid |
| w31 MLO | 24.1 mm | valid (y = 152.8 mm recent, 157.8 mm prior; `reviews/M1/nipple_check.txt`) |
| w21 MLO | 181 mm | wrong on the prior (the response's check (a)) |

K7 catches w21 MLO and not w31 MLO. In w31 the two nipples are where they should be, the object lies about 105 mm above the nipple, and the two MLO exams were taken on fields of different size (231 and 285 mm high) with different positioning. A frame anchored at one point leaves the rotation about that point free, and its error grows with the distance from the nipple: 24 mm at 105 mm is 13 degrees. The tolerance of 15 mm (TOL_T) holds for four of the five valid cases.

What this asks of K7 and K8:

- State the frame's error as a function of the distance to the nipple, per view, measured on bodies matched by eye or by invariants. These six are a start, and w31 MLO and w21 MLO should be named test cases of K8.
- K8's matching by invariants must not search inside the frame's 15 mm, or it inherits the error it is meant to correct. Its transformation should allow a rotation about the nipple, not only "the common shift".
- Where a woman has no matched body, the tolerance of the frame is the measured error at that distance from the nipple, not one constant.

## 4. K21, the radius R: there is no range to find, and where R decides, the null is geometry

The response commits to "R as the range at which the K-function of tissue grains on the priors returns to Poisson. The derived values are used whatever they score." Two measurements say that this will not give a value.

**(a) Relative to the density of the image, the correlation ends only at the scale of the gland.** I computed the pair correlation g(r) of the particles handed to the group test (alive, S ≥ −3, outside the skin margin) on the 76 priors, against a Poisson process of constant density on the operator's zone; no window R enters (`reviews/M1/reply_pcf.py` → `reply_pcf.md`). Median over images:

| r (mm) | 0.5–1 | 1–2 | 2–4 | 4–8 | 8–12 | 12–16 | 16–24 | 24–32 | 32–48 |
|---|---|---|---|---|---|---|---|---|---|
| g(r) | 4.42 | 3.54 | 2.41 | 1.82 | 1.48 | 1.34 | 1.18 | 1.08 | 0.97 |
| images with g > 1.2 (of 76) | 58 | 68 | 69 | 66 | 54 | 47 | 36 | 32 | 16 |

The decay is smooth, with no break between a scale of clusters and a scale of density. Read as the response proposes, the range is about 30 mm. The delivered operator at R = 30 mm gives 4 / 24 / 0 / 7 / 40 (`reviews/M1/sweep_downstream.md`).

**(b) Relative to the density inside D(c, R), the K-function returns to Poisson at R by construction.** This is what `work/scripts/disp2.py` measures (the comment on `C2` in `groups.py`), with R = 20: the excess is 0.14 to 0.31 between 2 and 8 mm (`work/disp2.txt`) and is identically 0 at r = R. It cannot choose R.

Together: a varying density and a clustering cannot be told apart in one image, and here the data show no scale that separates them. R is the scale at which the model *declares* the density constant.

**(c) For a group that is alone in its disc, the local null contains no measurement.** If D(c, R) holds no particle at the group's threshold besides the group's own k (m = k in `groups.best_discs`), then

P_l = P(Bin(k − 1, (r/R)²) ≥ k − 1) = (r/R)^(2(k−1)),

and, since NFA = N_tests · max(P_g, P_l), the score moves by exactly 2(k − 1) log10(R′/R) when R goes to R′: −0.50 and +0.70 for a triple at R′ = 15 and 30 mm. I checked this against my sweep runs (`reviews/M1/reply_rloc.py` → `reply_rloc.md`). The shift is the geometric one to within 0.02 for 15 answer regions: 8 of the 35 found targets, 6 of the 34 regions on priors, 1 of the 15 false regions. Among the targets:

| target | k | r (mm) | single-view score at R = 20 | at R = 15 | at R = 30 |
|---|---|---|---|---|---|
| w09 MLO | 3 | 2.8 | 0.68 | 0.18 (−0.50) | 1.39 (+0.70) |
| w31 CC | 3 | 4.0 | 0.43 | no group | 1.14 (+0.70) |
| w31 MLO | 3 | 4.0 | 0.43 | no group | 1.14 (+0.70) |
| w01 MLO | 3 | 1.0 | 2.47 | 1.97 (−0.50) | 3.18 (+0.70) |
| w01 CC | 4 | 2.0 | 2.74 | 1.99 (−0.75) | 3.35 |
| w23 CC | 9 | 5.6 | 5.39 | 3.39 (−2.00) | 8.21 (+2.82) |

In this case the null's estimate of the surrounding density is made of the group's own points: m counts them. The test asks how probable it is that k points known to lie within R lie within r, and R is a prior on the window, not a density scale. It is also the case that decides the women: w09 and w31 are found by these groups alone. At R = 15 mm every target of w09 and of w31 is missed, and the two women still count as found only because each keeps a false region (w09 CC; w31 MLO, the unchanged body of §2). The count "1 woman missed" at R = 15 hides two more.

**What I would do.** Not promise a derived R. Report (a) as the result of K21. Keep R as a class J constant with its sensitivity, and in particular the list of answers with m = k, whose score is the formula above. Say in K16 what the local null is when the surroundings hold no other point: the conditional null on the surroundings' own grains has nothing to condition on there. The margin of w09 and w31 can come only from more evidence per object (K1–K5, K9), not from R.

## 5. K21, the threshold T₀, and K6, the tail scale b

**(a) Under M4 there is nothing to derive.** If the excess over T₀ is exponential with scale b, then N(T₀ + D) = N(T₀) e^(−D/b) and S = (T − T₀)/b − ln N does not depend on T₀. The dependence of the result on T₀ is therefore a measure of how far the tail is from M4, and "the stability of the excess distribution" can at best give the interval where M4 holds.

**(b) The interval, measured** on the grain tables of the 152 images (`reviews/M1/reply_t0.py` → `reply_t0.md`; b(t) = median excess over t / ln 2, as in `particles.tail_fit`; median over images of b(t)/b(4)):

| cells | t = 3.5 | t = 4.5 | t = 5 | t = 6 | t = 8 |
|---|---|---|---|---|---|
| octave 0, the three lengths | 1.09–1.11 | 0.93–0.96 | 0.92–0.99 | 1.03 (T8: 1.51) | 1.98–3.29 |
| octaves 1–3, T15 and T30 | 0.99–1.04 | 0.97–1.03 | 0.95–1.08 | 1.02–1.16 | 1.08–2.16 |
| octaves 1–3, T8 | 0.94–0.98 | 1.00–1.06 | 1.17–1.21 | 1.84–1.85 | – |

At octave 0, where most grains are, b falls by 15 % between 3.5 and 4.5 in nearly every image (quartiles over images 1.06–1.13 and 0.90–1.01) and rises above 6: the tail is not exponential on any interval around 4. Elsewhere the plateau is about [3.5, 5], and [3.5, 4.5] for the shortest length. The rise beyond 6 is in part the calcium itself, which these tables contain; the criterion cannot tell that from a heavier tail of tissue. For one fixed grain 6 to 10 units above 4 at octave 0, S moves by −0.7 to −1.6 when T₀ goes to 3.5 and by +0.4 to +1.0 when it goes to 4.5. The margins of the four women are 0.08 to 0.99. Inside the plateau the delivered operator gives 5 / 13 / 1 / 3 at T₀ = 3.5 and 3 / 20 / 0 / 4 at 4.5 (my sweep and E's agree).

So the derivation returns an interval, the choice inside it is a choice of operating point, and "used whatever it scores" has no value to apply to. What follows from the measurement is a change of M4, not of T₀: the tail has a shape that is not exponential, and the same in every image up to scale (point (c) supports "the same"). I would estimate that shape once, from the priors (the excess divided by b, pooled; pointwise median over images of the log-survival, which is robust to the calcium of a few), and score S = −ln N − ln G((T − T₀)/b). T₀ then matters to the extent that the shape differs between images, which is measurable.

**(c) K6: b is a constant of the construction, and the model says to pool it over images.** K6 commits to "shrinkage towards the finer octave". The spread of b over the 152 images is little more than its estimation error (`reviews/M1/reply_bpool.py` → `reply_bpool.md`; CV of b over images, the CV that sampling alone gives at the median N, and their difference τ):

| cell | N (median) | CV over images | sampling alone | τ, true spread | se(S) at S = 3, b of the image | b shrunk to the cell's value |
|---|---|---|---|---|---|---|
| octave 0, T15 | 3634 | 0.040 | 0.024 | 0.032 | 0.27 | 0.21 |
| octave 1, T15 | 869 | 0.072 | 0.049 | 0.053 | 0.48 | 0.35 |
| octave 2, T8 | 99 | 0.164 | 0.144 | 0.079 | 1.10 | 0.53 |
| octave 2, T15 | 272 | 0.115 | 0.087 | 0.075 | 0.75 | 0.49 |
| octave 3, T8 | 43 | 0.224 | 0.220 | 0.045 | 1.48 | 0.30 |
| octave 3, T15 | 100 | 0.168 | 0.144 | 0.088 | 1.09 | 0.57 |
| octave 3, T30 | 140 | 0.166 | 0.121 | 0.113 | 0.97 | 0.66 |

The error of b̂ is 1.44 b/√N (a median of N exponentials), and it moves the score of a grain by (S + ln N) · 1.44/√N. At octaves 2 and 3 that is about one unit of S per image: three times the 0.33 by which the contest of §2 was won, and of the size of the threshold step (1.5). The true spread of b between images is 3 to 11 %. The anamorphosis does what the model says it does, and per image the estimate is worse than the constant.

The rule that follows: b of the image shrunk towards the median of the same cell over the priors, with weight τ² / (τ² + 1.44²/N) on the image's own value. It is continuous in N, has no 30-grain switch and no factor 1.25, uses no target, and roughly halves the error at the coarse octaves. (The factor 1.25 is nearly right on average: the cell medians are 0.81 and 1.00 at octaves 2 and 3 for T8.)

## 6. K9 and K10: the reversed comparison is the error of the comparison, not the null of benign change

I endorse P's reversed comparison, which K9 adopts. If recent and prior are exchangeable, the losses seen forwards are the mirror of the gains seen under no change, selection included. My measurement supports exchangeability where it can be tested: in women without targets the recent and prior scores are exchangeable (median log-ratio 0.00; `reviews/M1/time_exchangeability.md`).

The condition: this null measures the error of the comparison. The null that M8 needs is the change of *benign* calcium, which also grows. S shows it (the neighbouring body of w38 CC, 0.7 → 1.6 mm; the beads of w28 CC), and my table has the trace: for non-target pairs selected on the recent image the median change of score is +4.31 (n = 23), for those selected on the prior −1.99 (n = 15). Under pure exchangeability the two would be mirror images.

So K9 should report the forward and the reversed distributions side by side with their n, and take the forward change of non-target calcium as the null when the two differ. That null is best taken first in the women without targets, because unpainted calcium in a woman with a target may be the same disease. With n of 15 to 40 the 95th percentile of either null is known only within wide limits; the interval should be given. The same holds for the false-alarm rate of K10.

## 7. Two conditions: K13 (view transfer) and K3 (edge width in place of δ)

**K13.** Transfer "with the tests of that band only" is the present pair with a lower threshold, and the reviews measured only its benefit.

- P's H2 asked whether the strongest mark of the band lies in the target, for the missed halves (rank 1, 1 of 34, 2 of 97). Every band has a strongest mark. What is missing is the same statistic for bands opened by candidates that are not targets: the 15 false regions and the 34 regions on priors. Until that is measured, the rank says nothing about the cost.
- The gain in threshold is log10(|Z| / |band|). P gives the error of the nipple distance between views as 5.7 to 7 mm in the median and about 21 mm at the 90th percentile. A band wide enough to hold nine true partners in ten is about 40 mm across. By my rough count that is a third or more of the breast, and it buys about 0.4 to 0.5 of score. The number of tests must count every band opened, not one.
- The warning case is w25 MLO: a triple of single-view score 0.07 to 0.19 that takes a final score of 12 to 15.6 through the pair with w25's CC target in eight of my variants (T₀ = 3.5 and 4.5, R = 30, δ = 4.5 and others; `reviews/M1/sweep_downstream.md`).
- Of the three halves in reach, two are bodies (w18 CC, w09 CC: K1, K10). The third, w11 MLO, has two marks; no count of tests makes a group of two. It needs S's statistic of bright detail in a disc, whose null is unmeasured.

**K3.** Two points on P's edge width e.

- P reports its separation at widths ≤ 7 px (AUC 0.48) and ≥ 25 px (0.84). S measures the texture points at 1.1 mm wide, about 16 px, against 0.6 mm for painted points. The five texture false regions therefore sit in the range for which no number has been given. K3 should give the AUC by width class between 8 and 24 px, and on the members of the texture regions themselves.
- e tells calcium from tissue, not suspicious from benign. P's sharpest unpainted large particles are the eggshells of w38, a body of w18 CC and rods of w23: benign coarse calcium. δ is at present the only thing that holds coarse particles down. Replacing it by a weight on sharpness will raise exactly the class of §2 (five to six of the 15 false regions) unless objects, benign forms and time on objects (K4, K5, K9) are in place. K3 should be reported with those on and off, and not entered before them.

## 8. The response's §6

- **Point 1 (no fifth octave), point 3 (no constant moved to a better-scoring value), point 4 (prior-population threshold reported, not used):** agreed. On point 3, §4 and §5 above are the case where a "derived" value could become the way a constant moves; the safeguard is to state before computing what the derivation will be allowed to return.
- **Point 5 ("kept the one under which w09 MLO survives").** I accept the director's account of the sequence (11.9 about zero, then 3.9 about the median) and withdraw the sentence as a statement of motive. The two facts it stood for are conceded in the response: the centre of the test is wrong and the 11.9 was not reported.
- **Point 6 (σ depends on more than the level).** Accepted. My measurement (a fine band-pass whose scale rises with the texture energy at 2–6 mm; `reviews/M1/null_stationarity.md`, A4) cannot tell fine structure of tissue from noise, and the ratio across grey level is 1.05. It refutes the stationarity of what the grain null is fitted to (M4), not M2. The consequence stands and is accepted by the director: one T₀ is not one level of evidence across an image.
- **Point 7 (crossings).** Accepted. The algebra stands (a crossing gets T_L = min(a, b)) and the report's sentence is withdrawn. My further claim, that this *is* the texture class (5 of 15 false regions), is refuted by P's H4: `reviews/P1_h4_run.py` builds my additive reference in its straight-segment form (the best two lines at least 30 degrees apart, capped), and the second line contributes a median of 0 at texture members. I did not reproduce the run (its outputs in `/tmp/rp/` are gone); I read the script and it measures what I proposed. This is a sixth hypothesis of mine that failed. K15 as one measurement is the right size; it need cover only what H4 did not (curved fibres, octaves 2 and 3), and I would not object to dropping it. What the texture members are, P and S say: compact, wide, soft beads. That is why the missing numbers of K3 (§7) matter.

## 9. Files added for this reply (`reviews/M1/`)

- `reply_priors.py` → `fig/reply_w31_MLO.png`, `reply_w12_CC.png`, `reply_w28_CC.png`, `reply_w21_MLO.png`: recent image, prior at P's place, prior at the frame's place (§2, §3).
- `reply_pcf.py` → `reply_pcf.md`: pair correlation of particles on the 76 priors against the global density (§4a).
- `reply_rloc.py` → `reply_rloc.md`: answer regions whose score is the geometric local null (§4c). Reads the sweep runs of round 1 in `/tmp/reviewM/out/`.
- `reply_t0.py` → `reply_t0.md`: b and S as functions of T₀ (§5b).
- `reply_bpool.py` → `reply_bpool.md`: spread of b over images against its estimation error (§5c).

All use the grain tables cached from the delivered `detect.py` (`/tmp/reviewM/cache`, built by `reviews/M1/cache_grains.py`) and the delivered downstream code; nothing was re-estimated on targets.
