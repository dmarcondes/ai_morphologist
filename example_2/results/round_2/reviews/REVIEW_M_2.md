# Review M (mathematics), round 2

Scope: is the theory correct; is the model a model of the images, of what is sought and of what it is confused
with; is the operator what follows from it; which steps, constants and choices do not follow; where is the model too
weak to explain an error or to remove it.

**What I read and ran.** `operators/final/model.py` and `operator.py` in full; `LAB_PROMPT.md`, `PROBLEM.md`; my
predecessor's review and reply (`REVIEW_M_1.md`, `REVIEW_M_1_reply1.md`, from the corrected version), the rebuttal
`RESPONSE_1.md`; `reports/HISTORY.md`, `work/r2/pipe/README.md`, the scripts behind the constants (`hyper3.py`,
`hyper_layout.py`, `cbar.py`, `calib3.py`) and the helpers' result files in `work/r2/tables/`; the organiser's run
`organiser_runs/round_2/`; then the report in full. I looked at every one of the 153 missed boxes and 138 false
answers of the organiser's run, visible and thermal crop side by side with the model's own numbers
(`reviews/m2_sheets.py`, sheets in `/tmp/revM2/sheets/`). The organiser's answers are identical, frame by frame,
to what steps 3–8 of `model.py` give on the lab's cached candidate tables (`reviews/m2_lib.py`: 91 / 62 / 138), so
variants of the mixture and of the spacing law could be measured in minutes; variants of the statistics could not
(the shared machine ran at about a minute per frame during this review), and where a measurement of mine is an
emulation or a subset I say so. My scripts are `reviews/m2_*.py`; their outputs are in `/tmp/revM2/` (scratch: the scripts regenerate them, and every number used is in this text; `m2_window.py`, the full-operator form of a test of §5, was not run to its end). Helper agents
did the heavy recomputations (the bootstrap, the ring laws, the recolouring runs, the check of the numbers, the
sheets). I verified against the lab's files or the code the items my findings rest on; the bootstrap standard
deviations of §1 and the variance ratios of §3 are the helpers' computations, which I read and did not recompute. Counts are *AP missed / AT missed /
false answers* and are not added, except where "equal-cost count" is written (the lab's reading).

**Verdict.** The round did what it committed to, and reported it with unusual candour. Its two adopted parts, the
rebuilt mixture and the spacing law, are mathematically better founded than what they replace, and I confirm
several of their claims independently (§12). But the model of the *images* is that of round 1: the two statistics
are unchanged, there is still one signature for 21 kinds of mine and none for what mines are confused with, and
six commitments that would have changed them were built and then rejected by a gate (a difference of dev counts)
whose noise the lab did not measure and which, measured, is of the size of those differences (§1). The
posterior is calibrated in January because two errors offset each other, one that the report states and one that
it does not identify, as in round 1 (§2). The visible statistic was declared underivable one step before the
derivation of its orientation part (§3). The proofs are correct; three statements around them are not what the
code or the files say, and about twenty numbers in the report are not those of the files it cites (§8).

---

## 1. Six commitments were rejected on differences that are inside the noise of the count

**Fact.** The rebuttal's rule: a change is adopted if it is the model's statement *and* lowers the equal-cost count
on the dev frames. The report lists twenty-one decisions taken by that count. No standard error of the count, or of
a difference of counts, appears anywhere. I had it computed from the lab's stored predictions
(`reviews/m2_boot.py`, `/tmp/revM2/boot/result.md`): paired resampling of blocks of ten consecutive frames within
a session (the frames of a flight show the same mines, so frames are not the unit), 2,000 draws.

| decision (variant − reference of its turn) | D of the equal-cost count | sd of D | by session (M / N / A) |
|---|---|---|---|
| C3 thermal, all four parts (`th2_V7`) | +5 | 8.8 | +11 / −10 / +4 |
| C3 + C4, own extent with registration (`th2_V6`) | +4 | 9.5 | +11 / −9 / +2 |
| C3 level sets as alternatives (`ls_LS2_P`) | +26 | 15.5 | +15 / −3 / +14 |
| C7 two orders through their covariance, at its turn | −15 | 8.7 | 0 / −14 / −1 |
| C7 the same, final configuration | +7 | 12.1 | +4 / +3 / 0 |
| C7 no cap | −3 | 10.6 | +16 / −9 / −10 |
| C8 two-phase frame, at its turn | −21 | 12.5 | −18 / −1 / −2 |
| C8 the same, final configuration | −1 | 11.1 | −4 / +2 / +1 |
| C8 dome | +18 | 9.9 | +8 / +4 / +6 |
| C9 free outline | −1 | 4.1 | +3 / −6 / +2 |
| C6 size law (quartile scale / ML scale) | +7 / −4 | 8.6 / 10.9 | −1/−2/+10, −3/−2/+1 |
| C1 f unit of the prior of λ (adopted against the count) | +18 | 7.7 | +6 / −5 / +17 |
| C5 spacing law, final configuration | −35 | 17.2 | −23 / −28 / +16 |
| C5 spacing law, at its turn | −47 | 15.2 | −22 / −23 / −2 |
| the whole round: final operator − round-1 operator | −31 | 22.2 | −6 / −29 / +4 |

The standard deviation of a difference between two variants is about 11 (4 to 22). **Only three of the differences
exceed two standard deviations: the spacing law (twice) and the unit correction.** Every decision on a statistic
(C3, C4, C6, C7, C8, C9) was taken inside that band, most inside one standard deviation, and thirteen of the
seventeen differences change sign from one session to another. Two rejections have some support: the dome and the
level sets (1.8 and 1.7 standard deviations, the dome with the same sign in the three sessions). The seventh
commitment not adopted, C10, is not in question: per-channel colours cost 120 errors. The equal-cost gain of the whole round over round 1
(−31) is itself 1.4 standard deviations; what is beyond doubt is the shift along the trade-off (by physical mine
the misses fall by 118, interval −173 to −66, and the false answers rise by 93). The block bootstrap rests on 23
blocks and is itself rough; the conclusion does not need more precision than that.

**Why this is the first finding.** By the lab's own rule (`LAB_PROMPT.md`) "a step settled by running the operator
against the targets was found by search". That holds for a rejection as for an adoption. In C3 the model's
statement was established and then set aside for five errors: the cause of the misses of the cold metal body at
noon was shown (the statistic, not the image), the remedy reads it (median thermal evidence of noon:15 from 0 to
3.0 nats, missed views 26 → 16) and narrows the spread over renderings (AT missed 130/132/234/180 against
120/135/247/198), and it was rejected at 322 against 317, a difference of +5 with a standard deviation of 9. The
same for the registration of C4, which improved both configurations it was tried on (−3, −5) and was rejected
because those configurations were; it was never measured on the delivered statistic, as the report says itself.
The size law of C6 is the model's own M4 and was dropped because "the sign of the effect depends on the
estimator": +7 and −4, with standard deviations of 9 and 11, are the same number. Conversely the two changes of C7
and C8 that the lab calls "the largest gain we leave on the table" (289 against 291) are not a gain that the data
can show.

**What I would do.** (i) Give the standard error of every difference used for a decision (paired, by flight
segment and by physical mine; my script can be reused) and state the rule as "indistinguishable" when it is.
(ii) Decide a model statement by evidence that speaks of that statement: does the remedy move the evidence of the
objects it was built for (the lab has the instrument, `site_curves.py`), do the calibration tables hold, does the
spread over renderings shrink. The count is then reported as the outcome, as my predecessor asked for C1 (reply,
point e). (iii) With three sessions as the only nearly independent units, treat a change that helps one session
and hurts another as a statement about the sessions, and say which image fact makes the difference (C3 does this
well for the morning: "the hot plastic bodies profited from the stretched hot end of the scalar"; that sentence is
worth more than the count, and it says the reference owes those mines to an artefact of the rendering, which is a
reason to adopt the palette position, not to reject it).

## 2. The posterior is calibrated by a balance of two errors, and the report names the wrong second one

**What the report says (§6.3).** The background evidence is understated beyond 2 nats (observed/nominal 0.59 /
0.41 / 0.29 at 4 / 6 / 8 nats). With a Weibull tail "the margins then calibrate, and the posterior becomes badly
over-confident (0.70 → 45% mines) because the candidates beyond 8 nats that are not mines are compact objects, not
draws from the texture. The exponential law stays, with this table as its known error."

**That explanation cannot be right.** The correction is estimated on those very candidates, compact objects
included; after it they are exactly as frequent as the law says. And the over-confidence sits in the bins from 0.2
to 0.95, which are made of evidences of 3 to 7 nats. A posterior that is calibrated with a margin known to be wrong,
and wrong by a factor three in odds once the margin is right, is calibrated by a second error of the opposite sign.
Round 1 ended at the same place (M §2.5), and the reply (point e) asked that C1 be judged as one model against its
own tables for that reason.

**Which error it is.** I repeated the lab's experiment in a form that needs no tail family: a fixed increasing map
per sensor and band that makes the margin of the non-mine candidates exact on the dev frames
(`reviews/m2_minelaw.py cal`; a diagnostic that uses the labels, not an operator). Result 71 / 60 / 384, object
posterior 0.70 → 44% mines: the lab's finding, reproduced. Then the same posteriors one level down, on the
candidates the mixture is fitted on (`reviews/m2_candrel.py`; sensors only; "mine" = in a box or on an unboxed
site; mean posterior → share on a mine):

| | bin 0.4–0.6 | 0.6–0.8 | 0.8–0.95 |
|---|---|---|---|
| delivered law, candidates | 0.49 → 0.84 | 0.71 → 0.91 | 0.89 → 0.97 |
| delivered law, objects | 0.49 → 0.54 | 0.70 → 0.75 | 0.89 → 0.93 |
| margin corrected, candidates | 0.49 → 0.59 | 0.70 → 0.73 | 0.89 → 0.88 |
| margin corrected, objects | 0.48 → 0.22 | 0.69 → 0.43 | 0.88 → 0.71 |

With the margin right, the mixture is close to calibrated *on its own sampling unit* and over-confident by a factor
three on objects. **The second error is the maximum over the candidates of an object** (§4.8 of the report: "an
approximation … checked as a whole in §6.3"; my predecessor's §7 iii and open point a). An object within two nats
of the threshold overlaps a median of five or six candidates when it is no mine (eleven to fifteen when it is
one), strongly dependent; the factor three says that the largest of them exceeds a level about three times as
often as a single one, ln 3 = 1.1 nats, which is the understatement of the background evidence at 6–8 nats. The
first row shows the first error directly (on candidates the delivered posterior is under-confident by more than a
nat); the second row is the delivered operator, where the two cancel. (A candidate in a box counts as "on a mine"
whatever its evidence; the convention is the same in the four rows. Below 0.4 the corrected candidate posterior is
still under-confident, 0.28 → 0.42.)
Two controls. The mine law is *not* the second error: replacing the exponential M6 by a Gamma law of shape 2 or 3
(the best candidate of a box has a·excess of mean 1.27 and standard deviation 0.64, where M6 says 1 and 1) leaves
the over-confidence as it is (0.70 → 0.42, 0.44). And the correction is not "subtract ln k": with the margin right
that gives 0.49 → 0.78 (`reviews/m2_objmax.py`), because the candidates of an object are not independent draws and
because their number is itself evidence (mines attract twice as many).

**Why it matters.** Each error has its own dependence on the frame and they are tied to each other by nothing.
The understatement of the margin grows with the radius (at 8 nats: 0.5 nat in band 0, 2.5 in band 3, `calib_c10_P.txt`)
and varies between frames by a factor four at 5 nats (5%–95% of frames: 0.21–0.83 of nominal; thermal by session
0.39 / 0.67 / 0.71; `reviews/m2_hetero.py`): the docstring's "u means the same on every frame" holds to within
1.4 nats. The inflation by the maximum grows with the number of candidates an object attracts, hence with every
statistic added "as an alternative": I suspect, and have not verified, that this is part of why the dome and the
level sets, added as alternatives, came back with more false answers (+9, +29). The sentence of §6.3, "the posterior is the
probability of a physical mine to within a few points in every bin", is true of January and is not a property of
the model.

**What I would do.** Repair each where it is. (a) The margin per band: a ring mean over more pixels has a lighter
tail, which is a statement about r that can be derived and was instead pooled into one shape. (b) The object: its
log-odds from the law of *its own* statistic, the maximum over its candidates, under background. The lab already
has the device: level 2 ranks a candidate's evidence among the band's candidates; a level 3 ranks an object's
maximum among the frame's objects of that band, and the number of its candidates enters as evidence with its two
laws. This puts the object where the decision is taken without pooling evidence before the fit, which is what
failed in the six object-unit variants of C1. Then the reliability table at both levels, per session, is the gate.

## 3. The visible statistic was declared "refuted" one step before the derivation of its orientation part

**What the lab did.** C7 wrote the ring likelihood ratio under "every pixel of the ring of a mine is a rim pixel,
its orientation von Mises about the radius with concentration equal to the weight", measured it (459 against 317),
found the assumption that fails (real rings are crossed by other structures) and concluded: "the derived form is
refuted … V is a *chosen* robust score, not derived as optimal". The helper's own file names the next step ("a
robust form, each ring pixel a rim pixel with some probability, would be the next thing to derive. I did not try
it"). An assumption shown false and replaced by nothing is, in the lab's terms, a cause named with a remedy not
built.

**The step.** Model R: on the ring of a mine a pixel of weight w is a rim pixel with probability ε(w), and then
ψ = 2(θ − φ) is von Mises(0, κ(w)); otherwise ψ is uniform; the weight has density g(w) on a mine's ring and e^{−w}
on background. The log-likelihood ratio of a pixel is

  ln[g(w) e^{w}] + ln[1 − ε + ε e^{κ cos ψ}/I₀(κ)],

which is bounded below by ln(1 − ε) whatever crosses the ring: the bounded influence the lab chose is a consequence
of the model. Its Fourier series in ψ is e(w) + c₀(w) + c₁(w) cos ψ + c₂(w) cos 2ψ + …, and the operator's A is the
single term c₁ cos ψ with c₁(w) = min(w, 5).

**Measured** (`reviews/m2_ringlr*.py`, `/tmp/revM2/ringlr/part1_tables.md`, figure `c1.png`): the rings of the
1,610 boxes the operator finds, 135,000 pixels per order, exact weights; ε and κ by maximum likelihood in bins of w.
On 4,830 background rings ψ is uniform and w is Exp(1) up to 4 nats, as B2 and Proposition 3 say. First order:

| w (nats) | 0.26 | 0.75 | 1.25 | 1.75 | 2.5 | 3.5 | 4.5 | 5.5 | 6.8 | 8.9 |
|---|---|---|---|---|---|---|---|---|---|---|
| ε | 0.74 | 0.81 | 0.79 | 0.85 | 0.89 | 0.92 | 0.95 | 0.97 | 0.98 | 0.97 |
| κ | 0.8 | 1.2 | 1.9 | 2.1 | 2.7 | 3.5 | 4.5 | 5.6 | 6.4 | 5.9 |
| c₁(w), derived | 0.57 | 0.90 | 1.15 | 1.40 | 1.71 | 2.02 | 2.34 | 2.56 | 2.92 | 2.61 |
| min(w, 5), scaled to agree at w = 3 | 0.16 | 0.47 | 0.78 | 1.09 | 1.55 | 2.18 | 2.81 | 3.12 | 3.12 | 3.12 |
| e(w) + c₀(w), left out | −1.60 | −1.16 | −0.87 | −0.59 | −0.27 | +0.21 | +0.74 | +1.49 | +2.12 | +2.59 |

(the second order has the same shape: c₁ from 0.43 to 1.75 at 5.5 nats, then 1.85 and 2.06. With the rings taken
from the boxes, all 1,763 of them, so that nothing is selected by the operator's own answers: the same shape about
a quarter lower, c₁ from 0.49 to 2.65 at 6.8 nats; the shape is the same in the three sessions and in three classes
of radius to within 0.1–0.3.) Two facts follow.
(i) κ(w) ≈ w on the rings the operator finds: the lab's identification of the concentration with the weight was
right; what was wrong was ε = 1. With 2 to 26% of the ring's pixels off the rim, c₁ is concave and **flattens
between 5 and 7 nats. The cap is a crude form of the first harmonic of the contaminated-rim likelihood ratio, and
its level is a parameter that can be estimated** instead of being varied against the count ("cap 3: +29, cap 8:
−19, not moved").
(ii) Where the derived weight differs from min(w, 5) is at the bottom: it does not start at zero, and a weak
aligned pixel is worth three to four times what the linear weight gives it relative to a pixel of 3 nats.

**In the operator** (on every third frame, 73 frames, because of the machine; delivered operator on the same
frames 33 / 20 / 46; `/tmp/revM2/ringlr/result.md`). With c₁(w) in place of min(w, 5), exact weights, no cap,
nothing else changed: **34 / 20 / 37**, and 32/18 against 31/19 at the delivered operator's 46 false answers
(sensors only 42 / 31 / 31 against 44 / 35 / 28). The derived weight does what the chosen one does. With the
isotropic term e + c₀ added, the full likelihood ratio of model R: 46 / 29 / 31, and 42/25 against 31/19 at 46
false answers: worse, as the lab's energy variant was. The assumption that fails there is identified, and it is
not in the angular part: the product over the pixels of a ring takes them as independent, and over the background
the variance of a ring mean is 4.5 times the independent-pixel value for the orientation terms and **11.4 times
for the energy term**. Strong pixels come in patches; a ring through clutter collects them together, and the
pixel-wise product counts each as a separate witness.

So the lab's conclusion should be reversed in one half and sharpened in the other. *The orientation part of V
follows from the model* (uniform orientation on background, a contaminated von Mises rim), with three estimated
functions in place of a cap and a linear weight, at no cost in errors; "a chosen robust score, not derived" gives
up more than the data require. *The energy of a ring does not enter as a product over pixels*; what refutes it is
the dependence of the texture's energy along the ring, which is a property of the background (B1–B2 say nothing of
it) and the place where the model of the visible image is too weak. My predecessor asked for the energy term
(§4.2 b); two measurements now say that it needs that model first.

**What I would do.** Put model R in §3 of the report in place of "robust score"; estimate ε and κ from rings
defined by the boxes (two sessions, test on the third: functions of one variable, the same kind of estimate as the
priors of a and q); let the cap and the relative weight of the two orders (their c₁ differ: 2.6–2.9 against
1.8–2.1 at the top) come out of it, so that the covariance weighting of C7 and the cap variants stop being separate
experiments. For the energy: the law of a ring's mean energy under background estimated from the frame's own
rings (as ℓ_r does for A), not from its pixels.

## 4. The spacing law: its null hypothesis holds, its gate is not a test, and half of what it admits is counted as error

I checked the law more closely than any other step, because it carries the round (the only decision clearly
outside the noise). `reviews/m2_spacing.py`, `/tmp/revM2/spacing.txt`.

**4.1 What holds (not in the report, and it should be).** Proposition 9 needs a background object to fall
uniformly. On the dev frames the mean likelihood ratio exp(evidence) of the 5,209 non-mine objects with sensor
log-odds between −4 and 0 is **1.05** (it must be 1); and when the positions of the unanswered objects are
mirrored through the centre of the frame, so that the pattern of anchors has nothing to do with them, the law
admits **32 non-mines, against 31 at their true positions**, and 13 boxed mines against 84. So B4 holds for the
clutter, the 31–34 non-mines the law admits are the chance rate that the proposition predicts, and the gain in
mines is real. The report's "unfinished (i): the law admits objects at the right distance whatever they are" is
therefore not a defect of the law; it is its false-alarm rate, 0.6% of the non-mine objects within 4 nats below the
threshold, and it can only be lowered by a narrower alternative (4.3).

**4.2 The regularity gate is not a test.** "The law is applied only if the nearest-neighbour distances are regular
(coefficient of variation below 0.5; points thrown at random give about 0.52)", and §9 relies on it: "the
regularity test switches the law off when the answered objects are not regularly spaced". For n points thrown
uniformly in the frame the gate passes **68% of the draws at n = 4, 49% at n = 8, 43% at n = 12, 34% at n = 24**
(2,000 draws each): a threshold placed at the mean of the null statistic is a coin. When random points pass, they
support each other: mean likelihood ratio 1.5 to 2.9, a third of them gain more than a nat (the unit d₀ is their own
median, so "ln ρ has median 0.00" for answered objects is an identity, not an estimate). On the dev frames the
coefficient of variation of the anchors has quartiles 0.09 / 0.18 / 0.30 and 94% are below 0.5: the data would
support a real test (the 5% point of the null distribution of the statistic for the frame's n, by simulation, costs
nothing), and the claim of §9 would then be true. As it stands, a May frame whose answers are scattered clutter
gets the law about half the time.

**4.3 "A regular pattern" is a hard core.** The layouts (`work/r2/layout/out/map.png`) are not lattices; they are
points with an inhibition distance, differently arranged in the three sessions. The law uses the first
nearest-neighbour distance only, so its "mine" region is a ring around every anchor: for an unanswered object, one
standard deviation of the law covers ρ from 0.63 to 1.16, about three d₀² per anchor, most of the field. That is
why the chance rate of 4.1 cannot fall. What the pattern offers beyond a ring is in the model already (M5: two
mines do not overlap, and the spacing is narrow): a position at the right distance from *two or more* anchors and
at no less than the hard core from all of them. The joint law of the distances to the two nearest anchors is
estimable from the same boxes with the same instrument and is the next step that follows from M5; the "extent of
the pattern" of §11 is a by-product (outside the hull the second distance is wrong).

**4.4 Edge.** The law of ρ ignores the window: a mine within one d₀ of the frame border may have its nearest
neighbour out of view. Measured: unanswered objects in a box within one d₀ of the border are admitted in 10 of 38
cases, against 57% (of 129) farther in; the median evidence of answered boxed objects is +1.6 near the border and
+2.1 inside. The correction is classical (a mine's law of ρ conditional on its distance to the border, or the
border method); it bears on the recall of boxes at the border (0.78 against 0.92), which the report attributes to
the reflected ring alone.

**4.5 What it costs under the count of `PROBLEM.md`.** Admitted: 86 objects in a box, 31 on a physical mine without
a box, 34 on no mine. Removed: 19 on no mine, 9 on unboxed mines, **14 boxed mines that the sensors had answered**
(M007, M010, M042, M043, M066, M070, M087, M115, M123, M125, M126, M134, M137, M139 of my sheets; among them
bright AP bodies of the afternoon with visible evidence of 9–11 nats, M125, M126, M137, and a mine cut by the
border, M139). The premise of
Proposition 9, "position independent of the sensors' evidence given the class", is contradicted by the operator's
own two laws; conditioning on the event "answered" is a legitimate stratification and the proposition should be
stated that way. The three session values of the spread of ln ρ are 0.12 / 0.16 / 0.22 against the 0.12 used: the
afternoon, where the law is a net loss, is where its narrowness is most wrong.

## 5. The two sensors are fused only for large mines; the registration commitment was not measured on the delivered operator

A candidate reads the other sensor within r_b/3 pixels: 1, 2, 3 and 6 px for the four bands. The lab measures the
registration error at 3.2–4.1 px (median). Consequence (`reviews/m2_facts.py`, `m2_fusion.py`): among non-mine
candidates the reading of the other sensor is exactly zero for 99% / 95% of the thermal peaks and 97% / 92% of the
visible peaks of bands 0 / 1; among the candidates *inside boxes*, for 79–92% in band 0 and 57–68% in band 1.
For the boxes of half-size 4–6 px, a thermal candidate of at least 4 nats lies in the box in 27% of cases, and the
candidate that decides the object carries it in 9%; for 6–9 px, 52% against 37%. So for the mines where the
errors are, the mixture is a visible operator and a thermal operator side by side, and the statement of §8.1 a
("the thermal camera does not resolve the body") is in part a statement about the window. Twenty-six of the 153
missed boxes hold a thermal candidate of at least 4 nats (12 of at least 6); in eight the deciding candidate reads
less than 2.

A wider window is not the remedy, and I say so because I tried it: letting a candidate also read the peaks of the
other sensor within 4 px (an emulation on the cached candidates, `reviews/m2_window2.py`; the level-2 calibration
re-ranks the readings by itself) gives 88 / 61 / 152, and 158/123 against 145/115 at 45 false answers (within 6 px: 96 / 58 / 189). A window pairs clutter as well as mines; this agrees with what S and E measured in round 1. What the model says is something
else: the offset is *one vector per frame* (the lab's C4 estimates it within 2 px in 81% of the frames where it
is applied, against 4.1 px unregistered), so the pairing should be a shift, not a tolerance. C4 was built, gained 4–5
AP and 7–11 AT mines for 8–11 false answers on the two configurations it was tried on, and was rejected with them
(§1). "Not measured: registration with the round-1 thermal statistic alone, and an ungated version" (report, §7):
that is the measurement the commitment was about, and by the lab's rules the round is not complete without it.

The thermal statistic itself is that of round 1, and every finding of my predecessor's §3 on it stands as the
report now says (Proposition 2 restricted to affine maps of τ; AT misses from 62 to 188 over four renderings).
Two remarks on the tests of C3. The level-set competitor was built to the letter of my predecessor's proposal
(components of *global* extreme level sets, p ≤ 0.25) and I accept its failure; the letter was too narrow, since a
mine is a local extreme and the frames have large-scale thermal relief. And the "rank" rendering is 256
equal-frequency grey levels of 1,280 pixels each: every hot level above p = 1/256 collapses into one value, more
pixels than the hot core of any mine. No statistic survives that, and "AT misses triple under a rank rendering"
measures the 8-bit quantisation of the test as much as the non-linearity (the helper says so in
`thermal_ls_results.md`; the report does not).

## 6. The unit of the fit: the composite likelihood is weighed against the priors as if candidates were mines

The report answers my predecessor's open point (the sampling unit) correctly in principle: candidates, a composite
likelihood, 3.4 candidates per mine, "every count the model makes is a count of candidates". It then applies the
consequence to one prior only, and not in the form that follows. (i) If mines are Poisson(μ) with μ ~ Gamma(5.39,
0.399) and a mine gives c candidates, R candidate-posteriors carry the information of R/c mines: the update is
λ = (R + c·4.39)/(1 + 0.399), not (R + 4.39)/(1 + 0.399/c). The lab's form makes the prior nearly flat
(λ = 0.90 R + 3.9); "the unit error" was λ = 0.71 R + 3.1; the consistent form is 0.71 R + 10.7. (ii) The priors
of a and q were estimated on *objects* (the object of each box, `hyper3.py`) and enter an M-step whose sums run over
candidates: the data are counted c times against them. (iii) c itself: `cbar.py` defines it as the sum of the
candidate posteriors per answered object, which is the quantity R of the M-step, and that is 4.4 on the final run;
the 3.4 of the report is the other number the script prints (candidates above ½ per answered object).
Measured (`reviews/m2_variants.py`): (i) alone 92 / 63 / 150; (i) and (ii) together, every prior given the weight
of c = 3.4 candidates, **101 / 70 / 112** (283), and at 45 / 90 / 138 false answers 138/106, 108/79, 86/62 against
145/115, 113/77, 91/62 for the delivered operator. The lab's own row "priors at double weight: 277" says the same.
I do not ask for this because of the count (§1: 8 errors are nothing): it is what the stated model implies, and
the report declined it as "a convention we did not search".

The same remark for two populations that the priors mix: q_V (0.997) is the share of *boxed* mines that show in the
visible image, while the number of mines in view (13.5) counts the sites of the layout: 842 times in 185 frames a site in
view has no box and, by the lab's reliability table, in about 660 of them no object reaches a posterior of 0.05. A prior that says
"13.5 mines, each visible with probability 0.997" describes neither population. The effect is small because the
prior of λ is nearly flat; it should be one or the other.

## 7. What is sought: the lab's choice of the physical mine is defensible; say what it costs and why it cannot be undone at the threshold

`PROBLEM.md`: the boxes "are what is sought, and what your errors are counted on". The operator's posterior is
that of a physical mine, and I confirm that it is calibrated as such in each session, not only pooled
(`reviews/m2_reliab.py`: mines among objects with log-odds in [−0.5, 0.5): 0.58 / 0.57 / 0.52 at a mean posterior of
0.5; in [0.5, 1.5): 0.80 / 0.86 / 0.75 at 0.71; in [1.5, 3): 0.88 / 0.88 / 0.90 at 0.89). I looked at the 64
answers on unboxed sites: most are plainly mines to the eye (F003–F021, F043–F060: the same olive disc, the same
white dot with its hot spot, the same plastic AT body with a thermal evidence of 8–14 nats, boxed in the
neighbouring frames and not in these). Nothing in the images tells them from boxed ones.
Is there a law of the annotator that would? P(box | mine, log-odds) is 0.57 / 0.80 / 0.58 by session at log-odds 0
and 0.79 / 0.94 / 0.64 at 1: it is not a stable function of the evidence either. And a threshold chosen on two
sessions and applied to the third gives 122 / 69 / 103 (294) against 291 at the model's threshold: no gain. So
the lab's refusal to build in "+0.5" is supported by the one test available, and I withdraw the suspicion with
which I started. What the report should add to §9 is the expectation that follows: under January's rate of
unboxed mines, about 45% of the false answers at the model's threshold are detections of mines, and that share is
a property of the annotation, not of the operator.

## 8. The propositions, and statements that are not what the code or the files say

- **Proposition 6** is correct (type-II censoring; predictive tail). The code does not compute it: above the tail
  level the evidence is `max(predictive, empirical)` (`apply_law`), not the predictive value alone. And its
  premise, an exponential tail from the 70% quantile of the list up, fails in a way that depends on the radius
  as well as on the frame (§2): on each list's own non-mine peaks the ratio observed/nominal at 2 / 4 / 6 / 8 nats is
  1.83 / 1.53 / 1.34 / 1.15 in band 0 and 1.24 / 0.75 / 0.34 / 0.06 in band 3 (`calib_c10_P.txt`, block 1, which the
  report does not quote; the factor at 2 nats is the level-2 shift). A ring mean over more pixels has a lighter
  tail; that is derivable and was pooled away (one Weibull shape for all bands), against the caution of my
  predecessor's reply (c).
- **Proposition 7** is correct, and its use is coherent: the mixture is a marginal model of a random candidate of
  the band. I tested the obvious refinement and it is worse, as it should be (§12).
- **Proposition 8.** (iii) is correct algebra. What removes the degenerate point is the prior (β − α + 1 > 0),
  not the structure of the model: with a flat prior the update at a = 1 returns ē⁻¹ ≥ 1 and the point is still
  there. That is acceptable (my predecessor expected the hierarchical prior, reply d) but the text should say it.
  The sentence "the two starts end at the same fixed point in all 217 frames (parameters equal to the third
  decimal)" is not what `modes_o3.txt` says: its first line reads "in 111", with differences of log-odds up to
  0.56 and a_Th differing in the third decimal in fifteen frames. No candidate changes side, so this is the
  stopping rule (10⁻⁴ on ρ, an absolute tolerance, loose for small posteriors), not a second mode; but it is
  not convergence "to the third decimal". (ii), "no mines is not a fixed point", has a consequence the report
  states only as a test result: the prior of λ has its mode at 37 candidates, eleven mines, and its floor at 3.9;
  the model cannot say that a frame is empty (149 answers on the 217 mine-free composites, 81 in round 1).
- **Proposition 9**: see 4.5.
- **§6.3**, "both causes on the conservative side": true of the pooled table; false for the smallest rings, where
  own peaks are 15–34% more frequent at 6–8 nats than the law says, and those are the rings of the 38 false
  answers of radius 3 px or less. "Understated by up to 1.2 nats at 8 nats": 1.7 for the thermal sensor pooled
  (ratio 0.18), 2.5 and 3.9 in single bands. B3, "at or below the product except for five candidates": the lab's
  table has three more cells above 1 (1.54, 2.08, 1.52; 48 candidates).
- **§6.4**, the recolouring test, "we do not have the cause". The cause is the clipping to [0, 255] in the test's
  own transform, which is not an affine map (`reviews/m2_recolour_*.py`, `/tmp/revM2/recolour/result.md`; every
  third frame, 73 frames, unmodified 33 / 20 / 46). The same map kept in floating point: 33 / 20 / 46, no frame
  changes, so Proposition 1 holds exactly. Rounded and not clipped: 30 / 21 / 46. Clipped and not rounded:
  39 / 22 / 65, the whole loss of the lab's test (37 / 22 / 64 on these frames). The mechanism is worth a line in
  §4.1: the weakest colour direction of a frame has a standard deviation of 2 to 3 grey levels, the whitening
  brings it to one, and a clipping error of a few grey levels becomes a compact spot of 10 to 19 standard
  deviations there; all ten new false answers examined lie on clipped pixels, the mixture then raises the share of
  the smallest band tenfold (f0178: 0.0005 → 0.0055), and the spacing law adds a few. The damage follows the
  presence of small clipped clusters, not the clipped area (noon: almost no clipping, +31 false answers). In the
  frames as given 1.1% of the morning pixels have a channel at 255; answers on boxes and false answers lie next to
  such pixels at similar rates (20% and 25%, `reviews/m2_saturation.py`), so I see no damage on dev; the exposure
  is to a sensor that saturates differently.
- **§8.1**, "20 physical mines carry 125 of the 153 misses": the lab's account gives 114 for the first twenty; 125
  is reached at the thirtieth.
- **§6.6**, "three rows would lower the count": eight do, five of them in the report's own table.
- The other mismatches found by the check of the numbers are in the appendix; none changes a conclusion beyond
  those above. The organiser's run and the tables of §6.1, §6.2, §6.4 and §6.5 match their files exactly.

## 9. Constants and choices that do not follow

The table of §5 is a real improvement, and its kinds (E, G, C) are honestly assigned. What I would add or move:

- **The tail of a list (top 30%, largest 30% censored)** is filed as a convention with its sensitivity. It was
  arrived at by the count (§7 C1 d: top 10% first, rejected at "185/182 against 153/133", then 30% "fixed"), and it
  moves the operating point as much as the threshold does: censoring 10% → 50% takes the false answers from 90 to
  174. The model has a statement here that was not used: the number of mine peaks in a list is what the mixture
  estimates (λ s_b), and the level above which the uncensored excesses are exponential can be tested on the list.
- **s_ref = 2**, **the 4 anchors**, **cv < 0.5** (§4.2), **link −2**: conventions, the third not neutral in meaning.
- **Weight cap 5, sum of the two orders, ring half-width**: see §3.
- **Estimated from the boxes (E)**: the report counts eleven numbers; `PARAMS` holds seventeen (4 + 4 for the priors
  of a and q, 6 for the two spacing laws, 2 for the mines in view, and c). The leave-one-session-out test covers
  them and is the right test.
- **Not in the table** (about thirty items of `model.py`): the EM's minimum of six iterations before the stopping
  test, the pre-selection of 6 × 400 maxima and an exclusion radius that is the larger of the two peaks' radii,
  the reading window as a square, the 4,096-bin histograms and the [::3], [::9] sub-samples of the rank
  transforms, the 10⁻⁶ ridge of the colour covariance, the floors of the laws (10⁻⁶ on shares, 1/(n + 1) on the
  empirical survival), the lower clip of π, the truncation of the answer at 5,000 rows and the `except` of
  `operator.py` that turns any error into an empty answer. None is likely to matter; the last should be said.
- **The reflecting border** remains (seam answers: six of the 65 lie within one radius of the border).

## 10. The errors against the model

From the sheets and `reviews/m2_errtab.py`. Of the 153 missed boxes: 44 end within one nat of the threshold;
35 hold a visible candidate of at least 7 nats (15 of them under 5 px, no thermal reading); 26 hold a thermal
candidate of at least 4 nats; 20 touch the border; 14 were answered by the sensors and removed by the pattern.

| errors | what the report says | what I find |
|---|---|---|
| metal AT in the frosty frames (31 morning views missed) | rim crossed by a shadow edge; illumination-edge remedy helps the sensors, not the total | agreed on the cause. On every tile the body is a smooth dark dome with one specular highlight at its centre, inside a rough texture, and in about a quarter of them the thermal image shows a cold core with a warm rim (M024, M026, M028, M042–M045). The rejection of the remedy is inside the noise (§1). The model has no signature for this class; the dome was tried once, as a concentricity of grey levels at all radii, without a scale |
| cold metal AP at noon (20) | cause shown, three remedies, none good enough | the cold patch is the darkest thing in the thermal tile (M066, M067, M070, M071, M073). The remedy was rejected for +5 ± 9 (§1) |
| small AP bodies, noon and afternoon (70 with the row above) | evidence equal to the strongest clutter; out of reach of the rim statistic | agreed for the smallest. But 35 misses carry 7–11 nats of visible evidence and are lost to the prior odds of a band of 800 candidates; these are what a size law is for (C6: 251 against 274 with the true scale) |
| morning plastic AT with a displaced hot blob (13) | one-sensor mines | median thermal evidence in the box 5.2 nats; the answer sometimes falls on the blob, outside the box (M057 and F078 in f0041: one miss and one false answer for one mine). §5 |
| removed by the pattern (14) | "removes 42 answers, none above 2.1" | 14 of the 42 are boxed mines; isolated bodies and the border (§4.4, 4.5) |
| answers on unboxed mines (64) | detections by the model, errors by the count | agreed (§7) |
| small-radius answers on no site (23 of 65 at r ≤ 3.2 px) | compact dots | eight are *dark* dots (F077, F083, F085, F086, F092, F105, F120, F122), while most of the missed AP dots of noon and afternoon on my sheets are brighter than the ground. The statistic is blind to the sign of the contrast by construction (double angle). I do not propose a sign rule (it would be a January catalogue); I note that the one fact the eye uses is outside the model |
| thermal-texture answers with nothing in the visible tile (F096, F108, F109, F112, F118, F124, F126, F133) | — | large radii, admitted by the pattern or by thermal evidence alone in the blurred frames; over-size objects are still not refused (C6) |
| equipment f0043 (log-odds 11.1), hole, warm object | no statement of the model lowers them | agreed |

## 11. What became of the findings of round 1 (from the corrected version, `REVIEW_M_1_reply1.md`)

| finding | now |
|---|---|
| §1 degenerate fixed point | **resolved**: no frame without an answer (organiser's run). By the prior, not by the structure (§8) |
| §2.1 k₀ = 25 | **resolved**: gone; replaced by the censored tail, whose two constants are conventions reached by the count (§9) |
| §2.2 the anchor counts the mines as background | **mostly resolved**: the censoring protects the scale; the level-2 count still includes the mines (0.14 nat on average, by the lab's table) |
| §2.3 law proved on one population, used on another | **resolved** by level 2 (Proposition 7); coherent as a marginal model (§12) |
| §2.4 tail wrong in both directions | **stands**, now measured by the lab: understated by 0.5–2.5 nats between 4 and 8 nats depending on the band, thermal band 2 still heavy beyond 10 (1.5, 3.6). The repair was tried in the form my predecessor warned against (one pooled shape) and dropped (§2, §8) |
| §2.5 the reliability table as the net of opposite errors | **stands in a new form** (§2) |
| §3 thermal: affine premise, rendering | **conceded in the text; the statistic is unchanged.** The grey test is replaced by four renderings; the spread fell from 128–250 to 62–188 through the mixture, not through the statistic |
| §4.2 the visible statistic is not derived | **stands in the report**; the orientation part can be derived, the energy term cannot be added as a product over pixels (§3) |
| §4.3 below 6 px V is not a test of circularity | **resolved** in the text |
| §4.4 one signature for 21 kinds of mine | **stands**: dome, outline and cold disc built, none adopted (§1) |
| §5.1 the mine's evidence is zero-inflated and not exponential | zero-inflation **adopted**. The part that shows is still not exponential, but a Gamma law changes nothing (§2): **no longer a concern** |
| §5.2 the hole | **resolved** as a claim; five thermal-alone answers of the afternoon remain, all on no mine |
| §6.1 scale; §6.2 layout | scale **measured** (within ×1.25 in 82–90% of frames), size law not adopted (§1); layout **adopted and sound** (§4) |
| §7 threshold | **resolved**: the triple along the threshold is the result; (iii), the maximum over candidates, is now stated as an approximation; it is the second of the two errors that balance (§2) |
| §8 whitening | withdrawn by my predecessor; C10 confirms |
| §9, §11 constants and corrections | **resolved** in the main (§9) |
| reply (a) the sampling unit | **answered**: candidates, composite likelihood; objects were tried in six forms. The weight of the composite likelihood against the priors is not drawn (§6) |
| reply (b) identifiability of zero-inflation against a second background component | **resolved** by the priors and the order constraint on q_Th |
| reply (c) tail shape cannot be estimated per frame | followed too far: pooled over the bands, where the shape differs (§8) |
| reply (d) a frame cannot carry its parameters | **resolved**: hierarchical priors, tested with a session left out |
| reply (e) judge C1 as one model against its own tables | **not followed** for the tail and the object rule (§2) |
| reply (f) palette fitted per frame | **resolved**: gain and offset onto one curve, reliable (0.975–0.998); then not adopted |
| reply (g) spacing law: family, thinning | family stated (log-normal with a uniform share); thinning absorbed by a second law, not modelled; edge not treated (§4.4) |

## 12. What I checked and found sound

- The organiser's 91 / 62 / 138 from the cached candidates, frame by frame; the tables of §6.1, §6.2, §6.4, §6.5.
- Propositions 1, 3–9 as mathematics (with the remarks of §8); Proposition 1 numerically, in floating point (§8).
- The posterior against physical mines, per session (§7).
- The uniformity of the clutter and the chance rate of the spacing law (§4.1).
- **The pooled level-2 law.** The background law of an evidence depends strongly on a covariate the fit ignores,
  whether the candidate is a peak of that sensor or a reading at a peak of the other (own peaks: no atom,
  observed/nominal 1.6 at 2 nats; cross readings: atom 0.73–0.76, ratio 0.2). I expected an error and tested it:
  calibrating level 2 and u_min by type gives 111 / 66 / 176, and 168/122 against 145/115 at 45 false answers
  (`reviews/m2_variants.py type`). My reading of why: the prior odds of the type and the type-conditional likelihood ratio cancel to first order
  (the small mines' candidates are visible peaks), and a variant that conditions the background side only removes
  one of the two. The marginal model is the coherent one.
- The thermal-alone answers: a mine silent in the visible image is not priced out (boxes with visible evidence
  below 3 and thermal evidence of 6–8 nats: 14 of 15 found), contrary to what the prior q_V = 0.997 suggested to me.
- The threshold: no transferable shift (§7).
- The lab's account of its errors by physical mine, tile by tile, apart from the count of §8.

## 13. In order, what I would ask for in round 3

1. A standard error beside every difference of counts that decides something, and the decisions on C3, C4, C6, C7
   and C8 taken again by evidence that speaks of the statement tested (§1). Registration measured on the delivered
   statistic (§5).
2. The posterior of an object derived as such: the law of the maximum over its candidates under background
   (a "level 3"), the number of candidates as evidence, the margin corrected per band; the reliability table at
   candidate and at object level, per session, as the gate (§2).
3. Model R for the visible statistic, its functions estimated from rings defined by the boxes with a session
   left out; the cap and the weights of the two orders taken from it; a statement of the model on the dependence
   of the texture's energy along a ring (§3).
4. The spacing law with a regularity test that has a level, the joint law of the two nearest anchors, an edge
   correction, and Proposition 9 stated conditionally on the sensors' answer (§4).
5. The priors weighed against a composite likelihood as the stated unit requires, and one population for q_V
   and for the number of mines (§6).
6. The corrections of §8 and the constants of §9.

What I do not ask for: a shifted threshold (§7), a wider reading window (§5), a background law by type of
candidate (§12), a Gamma law for the mine (§2). I tested each and it does not do what I expected.

## Appendix. Other numbers of the report that are not those of the cited files

From the check of the numbers (a helper compared the report with the files of its §10; I verified the items used in
§8 myself). Report → file.

- §4.7, iterations "median 21, maximum 77": `modes_o3.txt` has maxima 73 and 68; 77 is in `final_final_r2.txt`.
- §5, "eleven numbers" estimated from the boxes: `PARAMS` holds seventeen (§9). "Candidates per mine 3.4":
  no output file; recomputed 3.38 as candidates above ½ per answered object, 4.38 by the definition in the
  docstring of `cbar.py` (§6).
- §6.6, "unchanged to within 4 … (286, 295)": 286 is 5 below 291.
- §7 C1 f, "275 → 291": the stored run `c9_P_lay` gives 273.
- §7 C1 c, second background component "no change in any count": `c1_bg2` gives 128/132/147 against 127/131/151
  and 126/125/158 for the two candidates for its base.
- §7 C3, "every variant loses in the morning (144 → 153–168) and all but one gain at noon": all seven gain at noon
  (89–97 against 99); the morning range is 154–168.
- §7 C4, "within 2 px in 70% of all frames": 142 of the 202 frames that have a box-based shift.
- §7 C7, "0.39–0.63 for weights of 1–4 nats, where the von Mises law predicts 0.60–0.88": over the same bins the
  prediction is 0.60–0.84; 0.88 belongs to the next bin, where 0.72 is observed.
- §7 C8, "against 145/116": the final run has 145/115; under the recolouring the test also fires in one noon
  frame, and under JPEG it fails in one morning frame.
- §7 C11, visibility law "against size and class … 0.94 where 0.69": those are the numbers of the model with
  size only; with size and class 0.95 against 0.67.
- §8.1, "the other thirteen … all in their smallest third": ten further sites are listed, four of them with
  misses outside the smallest third; fourteen sites have 2–4 misses in the account.
- §8.1, E's groups in round 1 "6/58" and "15/25": the round-1 account gives 5 and 14.
- §8.2, "thirteen other sites": fourteen. §8.3, "in view in 40": 40 and 39.
- No file behind: the Weibull shapes 1.11 and 1.17; "185/182 against 153/133" (C1 d); the correlations and
  weights of C7 (−0.1, 0.4–0.55, 1.3–1.8); "2 s per frame" of C4; the splits of §6.4 (45/57, 48/101) and of §8.3
  (34 / 17 / 5 / 5; 23; six); the 11 mines of f0164–f0197 and their evidences (§6.3); border recall 0.77 in
  round 1. Several are printed by scripts that write no file; they should be written.
