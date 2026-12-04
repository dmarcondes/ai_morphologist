## 7. The twelve commitments: what was built, what was measured, what was decided

Rule stated in the rebuttal: a change is adopted if it is the model's statement and lowers the equal-cost count on
the dev frames without worsening the tests of C2; corrections of errors are adopted unless the calibration gets
worse; every measurement is reported either way, per session. Statistics were measured on the development
pipeline at the stage it had at their turn (reference run `c4_P`: **135 / 120 / 62**, sum 317; by session
22/92/30, 80/6/13, 33/22/19), and those that came close again on the final configuration with the spacing law
(**91 / 62 / 138**, sum 291). Helper agents built C3, C4, C6–C9 from written briefs (`work/r2/stats/`, reports in
`work/r2/tables/*_results.md`); we checked their reference run and re-ran what mattered on the final configuration.

| | commitment | built | result (AP / AT / no box) | decision |
|---|---|---|---|---|
| C1 | mixture rebuilt | §4.5–4.8 | 149/128/45 → 118/107/101 (sensors only); no degenerate frame | adopted |
| C2 | tests the report lacked | `work/r2/tests/` | §6.4 | adopted (instrument) |
| C3 | thermal statistic: palette position, one-sided, own extent; level sets | 7 + 3 variants | best variants 130/120/71 (321) and 126/130/66 (322) against 135/120/62 (317) | not adopted |
| C4 | registration before fusion | two-pass shift | shift applied in 45% of frames, within 2 px of the truth in 81% of those; 134/132/61 → 130/125/69 | not adopted |
| C5 | spacing law | §4.9 | 118/107/101 → 91/62/138 | adopted |
| C6 | frame scale and size law | two estimators | scale within ×1.25 in 82–90% of frames; size law 281 or 270 against 274 | not adopted |
| C7 | ring likelihood ratio; cap; two orders by covariance | 8 forms | LR 459 against 317; no cap 314; covariance 85/63/150 against 91/62/138 | not adopted; statistic kept, no longer called derived |
| C8 | two-phase frame; dome | 3 + 3 variants | two-phase 81/55/154 against 91/62/138; dome 335 against 317 | not adopted |
| C9 | closed convex outline | DP on the cylinder | 128/131/57 against 135/120/62 | not adopted |
| C10 | colour coordinates | 3 runs | per-channel 189/197/56 against 131/115/74; floored: identical | full whitening kept |
| C11 | layouts and accounting | `work/r2/layout/` | §8 | adopted (instrument, not in the operator) |
| C12 | the report | this document | | |

Decisions taken by looking at a dev count: twenty-one (numbered below). Four of them selected what
is in the operator (candidates as units; the tail of §4.5; the spacing law; the unit of the prior, against the
count); the others rejected a change. The
operator's dev count is optimistic by what these selections bought, on top of the 9 errors of §6.5.

**C1. The mixture.** In the order things happened.
(a) *Objects as units* (M's first option): peaks merged before the fit, one pooled evidence per sensor and object.
Six ways of pooling (maximum over members: 170/146/286; reading in the object's band: 153/163/81; four others):
all gave a worse trade-off than round 1 (`work/r2/pipe/m2.py`, runs `c1_*`). Cause, found by an A/B
(`work/r2/pipe/ab.py`): a pair of evidences means something only if both are read at one place and band. Hence
candidates as units (§4.7). *Decision 1.*
(b) *The law of a list re-estimated inside the fit* with weights 1 − ρ (committed): 125/118/98 against 135/120/62,
and 149/160 against 139/137 at 45 answers on no box: down-weighting the strongest candidates shortens the tails
the others are judged by. Not adopted (*decision 2*); the censored estimator of §4.5 keeps mines out of the scale
without a loop.
(c) *A Weibull tail shape* (committed as generalised Pareto): margins calibrate, posterior over-confident (§6.3);
not adopted (*decision 3*). *A second sparse background component* (committed "if the far tail still fails"):
built (`hyper_bg.py`, run `c1_bg2`), no change in any count; not adopted (*decision 4*).
(d) *Tail from the top 10% of a list* (about 30 values), our first form: at 45 answers on no box 185/182 against
153/133 for the round-1 law on the same candidates; a scale from 30 values moves too much between frames. The top
30% with censoring was then fixed (*decision 5*; §6.6).
(e) *Zero inflation, the prior of λ, convergence, two starts, hierarchical priors*: §4.7. First complete form:
**135/120/62**, no frame without an answer, recall 0.79 in frames with 1–3 boxes (0.73 in round 1).
(f) Three errors of ours found while writing the proofs, each corrected and measured: the mine's "shown" law was
a sub-density, short by a factor (1 − p₀)^a (135/120/62 → 131/115/74); the predictive tail used m in place of r
(→ 132/116/71); the prior of λ counted mines where the model counts candidates (→ 118/107/101). The last raises
the count against boxes by 16 with the spacing law (275 → 291) and makes the posterior calibrated against physical
mines (§6.3). We adopted it against the count: the alternative is a prior known to be wrong by a factor 3.4 that
happens to compensate for the missing boxes. *Decision 6*, the only adoption that raised the count.
(g) *Dependence of the sensors on background*: measured, not built (§6.3).
Per session, C1 as a whole (round 1 → sensors only): morning 23/91/24 → 21/85/49, noon 82/9/7 → 70/4/23,
afternoon 44/28/14 → 27/18/29.

**C2. Tests.** §6.4. The β floor is replaced by "a tied tail certifies nothing" (§4.5): with a constant thermal
image the round-1 operator gave 3,154 answers on no box; the final one gives 97 (103 / 226 / 97).

**C3. Thermal statistic.** The image formation is written in §4.1. Four parts were built on the thermal side and
measured separately and together (`work/r2/stats/thermal2.py`; reference 135/120/62, sum 317; by session 144 / 99 /
74):
(a) *position along the palette*: the display of each frame is mapped by a per-channel gain and offset onto one
palette curve and τ becomes the arc length (M f). The per-frame fit is reliable (correlation with the position
from a pooled fit 0.975–0.998; a grey frame gives grey/255 exactly; `th2_palette_check.txt`); the curve itself is
fitted on January frames. Result 132/136/55 (323): fewer answers on no box, 14 more morning AT misses: the hot
plastic bodies of the morning profited from the stretched hot end of our scalar.
(b) *one-sided evidences* (warmer, colder, each with its own law, as alternatives): 134/132/61 (327); morning AT
92 → 103. (a) + (b): 137/149/55 (341).
(c) *the body at its own extent* (disc of 2r against the ring 2.6r–4r, added as alternatives): with (b),
135/131/60 (326).
(d) with the registration of C4: (b) + (d) 130/125/69 (324); (b) + (c) + (d) **130/120/71 (321)**; all four
**126/130/66 (322)**.
By session, every variant loses in the morning (144 → 153–168) and all but one gain at noon (99 → 89–97). The
cold metal mine noon:15, the case the commitment was about: missed 26 of 27 views with the reference, 23 with
(b) + (c), 20 with (b) + (c) + (d), **16 with all four**, its median thermal evidence going from 0 to 3.0 nats.
*M's competitor, level sets* (`work/r2/stats/thermal_ls.py`): compact connected components of {τ ≥ level} and
{τ ≤ level} at 29 levels, evidence = persistence. It commutes with increasing maps exactly (identical fields from
τ, its ranks and exp(τ/50)). In place of Th: 132/255/88; as alternatives to Th: 134/118/91 (343); hot side only:
133/249/64. *Renderings* (AT missed on dev / arc length / rank / normal scores, same configuration): reference
120 / 135 / 247 / 198; level sets in place of Th 255 / 246 / 260 / 246; palette position V2RENDER; all four parts
V7RENDER. The level-set statistic is invariant, at the level of the reference's worst rendering: the thermal sign
of a mine is a small extreme core inside the body, whose components live in smaller bands than the candidate and
merge within 1–3 nats.
By the stated rule (smaller spread over the renderings *at a dev count not above the present one*) no variant
qualifies; none is adopted (*decision 16*). Established: the cause of the noon metal misses (the statistic, not
the image); that each remedy costs morning AT mines; that neither route buys invariance to the rendering at an
acceptable cost. The thermal statistic of round 1 stays, with its rendering dependence measured in §6.4.

**C4. Registration.** Two passes: the objects answered by a visible-only fit say where the thermal field sits; the shift
(at most 10 px) maximising the thermal evidence at those places is applied if it passes a 5% test against random
places. Applied in 98 of 217 frames (45%); when applied it is within 2 px of the shift computed from the boxes in
81% (median error 2.0 px against 4.1 px unregistered; `th2_shift_oracle.txt`). The gate is strict: the ungated
best shift is within 2 px in 70% of all frames. Effect: (b) 134/132/61 → 130/125/69; (b) + (c) 135/131/60 →
130/120/71: 4–5 AP and 7–11 AT mines gained, 8–11 answers on no box added, sum −3 to −5, and still above the
reference. It costs 2 s per frame. Not adopted (*decision 17*); the reading window of r_b/3 stays. Not measured:
registration with the round-1 thermal statistic alone, and an ungated version.

**C5. The spacing law.** §4.9. On the configuration of its turn: one pass 120/86/85, with growth 105/77/88
(P's one-pass diagnostic on the round-1 operator: 124/83/73). On the final configuration: sensors only
118/107/101; one pass 94/70/135; growth without removal 82/58/163; growth with removal **91/62/138**
(`work/r2/tables/layout_variants_c10.txt`). Per session (sensors only → final): morning 21/85/49 → 21/44/67, noon
70/4/23 → 48/3/18, afternoon 27/18/29 → 22/15/53. The split P asked for, of the answers on no box: on a physical
mine without a box 40 → 62, on no mine 50 → 65. In the afternoon the law is a net loss against boxes (74 → 90):
8 more boxed mines found, 24 more answers on no box, 13 of them on mines without a box (afternoon:16 alone, an AP
metal mine boxed in 13 of the frames that show it, is answered in 8 more). Stability: on the composites with 1–3
mines the law rarely applies and changes nothing (§6.4); with the thermal column removed it lowers the count
(475 → 431 on the configuration of its turn). P's test case, the hole of f0160–f0163 (off the layout, 1.36
spacings from the nearest site, never boxed in 29 views): answered in 4 of 4 frames by round 1, by the sensors in
3 of 4 now and after the spacing law in 2 of 4; the pattern removes one answer (log-odds 0.9 → −0.5) and raises
two (0.6 → 2.0, 2.5 → 3.6), so it does not settle the case. *Decision 7.* Not done: a birth-and-death sampler
(declared in the rebuttal); a model of the thinning.

**C6. The frame's scale.** The scale can be had: the upper quartile of the ring radii of the answered objects is
within a factor 1.25 of the frame's AT box size in 82% of frames (95 / 84 / 63% by session), and with the outline
of C9 in 90%; P's 11% came from the merged extent of an object instead of its ring radius
(`work/r2/tables/outline_results.md`). The bar we set (80%) is cleared, so the size law was built
(`work/r2/pipe/sizelaw.py`): the prior of candidate i becomes λ g(k_i − k̂)/n(k_i), with k the radius index, k̂ the
frame's scale and g the law of a mine's radius relative to it (AT bodies at 0, AP bodies 2–6 steps below), in
place of the four free shares s_b. With the spacing law, against 274 without the size law on the same
configuration: 281 with the quartile scale; 270 with the scale estimated by maximum likelihood under the size law
(`sizelaw_ml.py`); **251 with the true scale read from the boxes** (`sizelaw_oracle.py`). A size law is worth
about 20 errors and our scale is not good enough to collect them: it hits the right radius step in 44–46% of
frames and the neighbouring one in another 41%. Not adopted (*decision 8*): the sign of the effect depends on the
estimator. Over-size objects are still not refused.

**C7. The visible statistic derived.** Written under: orientation uniform on background; on a rim, von Mises about
the radius with concentration equal to the weight; weights Exp(1) on background and Exp(α) on a rim. The
log-likelihood ratio of a ring is then Σ [w cos 2(θ − φ) − ln I₀(w)] + (1 − α) Σ w per order, without cap, the
orders added if independent. Measured (`work/r2/tables/visible2_results.md`): orientation term alone 198/216/45
(459); with the energy term (α → 0) 125/140/74 (339); the present statistic 135/120/62 (317). **The derived form is
refuted, and the assumption that fails is "every pixel of the ring of a mine is a rim pixel"**: the term −ln I₀(w)
charges up to 2w nats for one strong structure that crosses the ring (a straw, a shadow edge, the border of a
neighbouring tuft), and real rings are crossed. Measured directly: around the targets the mean of cos 2(θ − φ) is
0.39–0.63 for weights of 1–4 nats, where the von Mises law predicts 0.60–0.88 (`vis2_kappa.txt`). The statistic
we use is the linear part of that likelihood ratio with bounded weights, i.e. its robust version; we say so in
§4.3 and no longer call it derived. *The cap*: removing it (exact ranks, up to 12.7 nats) gives 113/114/87 (314):
22 fewer AP misses, 25 more answers on no box; a trade, as in round 1; the cap stays as a declared
Winsorisation. *The two orders through their covariance*: per radius, the ring means of the two orders have a background covariance over the
frame (correlation −0.1 at 2 px, 0.4–0.55 from 3.9 px up), and the linear statistic with the
largest ratio of a common shift to background spread is (1,1)Σ⁻¹(a − med a, b − med b); in practice it gives the
second-order vote 1.3–1.8 times the weight of the first. On the configuration of its turn: 118/123/61 (302, −15,
all at noon). On the final configuration (`orders='cov'` in `model.py`, off): sensors only 105/101/104 (310
against 326); with the spacing law **85/63/150 (298 against 291)**. Not adopted. Together with the two-phase
colours of C8: sensors only 94/76/122 (292); with the spacing law 71/54/164 (289); see C8. (*decisions 9–11*.)

**C8. The two-phase morning frame and the dome.** (a) *Illumination edge* (S change 6). If a frame is lit by
two illuminants (sun; sky-lit shadow), I_c = ρ_c E_c and an edge of illumination alone is a step along one fixed
vector e in log colour. In frames whose blue chromaticity is bimodal (Otsu separability above 0.65, just above
the 2/π of a single Gaussian; all 75 morning frames and no other), colours are replaced by log colours with the
component along e (mean shadow minus mean sun) projected out. On the configuration of its turn: 129/96/71 (296;
morning 22/92/30 → 17/69/40; missed views of morning:10 39 → 30, morning:6 22 → 12, morning:12 12 → 3). On the
final configuration (switch `eta_two` in `model.py`, off): sensors only 118/107/101 → 109/77/121; with the spacing
law **81/55/154 against 91/62/138** (290 against 291); at 45 / 90 / 150 answers on no box 148/102, 117/70, 82/55
against 145/116, 113/77, 87/58 (`work/r2/tables/twophase_c11.txt`). With the spacing law in place most of the
recovered views are found anyway and 14 more answers fall on no mine. Two further measurements decided against it
(`work/r2/tables/twophase_forced_c13.txt`). *The cost of a misfire*: with the switch forced on in every frame,
noon goes from 48/3/18 to 105/4/25 and the afternoon from 22/15/53 to 53/22/37. *The stability of the test*: the
sessions are separated by a gap of 0.013 in the separability (noon at most 0.641, morning at least 0.654), and
under the affine recolouring of §6.4 the test fires in 19 of the 75 morning frames and in 13 afternoon frames;
under JPEG in 4 afternoon frames. A switch that doubles the errors of a frame when it misfires, and whose test is
not invariant to the colour rendering, does not go into an operator bound for another season. Not adopted
(*decision 12*). Combined with the covariance weighting of C7 the curve is better than the final operator's
everywhere (at 45 / 90 / 150 answers on no box: 135/102, 97/66, 73/55 against 145/116, 113/77, 87/58; 289
against 291 at the model's threshold): this is the largest gain we leave on the table, and a robust two-phase
test is the way to collect it (§11). Variants: the same projection in every frame along the first principal axis
of log colour, 645; ranking the gradient energy within its own phase, 307.
(b) *The dome* (P4): P's concentricity (share of the variance of a disc explained by its radial mean profile)
at every pixel and radius, as an alternative signature of the visible sensor with its own law: 138/126/71 (335),
worse in every session (+8 / +4 / +6); alone 948. Frost rosettes and tufts are radially symmetric too. Not adopted
(*decision 13*). P measured it at the radius given by the boxes; we could only give it all radii, since C6 did
not deliver a scale.

**C9. A closed convex outline.** At each peak of V, the closed curve r(φ) on a log-polar grid whose normal stays
within 45° of the radius (squares, ellipses up to 2.4:1) and that maximises the alignment of the orientation field
with its own normal, by dynamic programming on the cylinder; arcs outside the frame contribute nothing. As an
alternative visible signature: **128/131/57** against 135/120/62 (by session 23/95/29, 72/9/12, 33/27/16). The six
square or rectangular sites: missed views 15, 11, 2, 12, 11, 3 → 15, 11, 2, 13, 8, 3. Boxes on the border: 72 → 71
of 93 found. Cost 5.9 s per frame. Not adopted (*decision 14*): as P warned, a freer curve fits stones as well (it
beats the ring on 27% of non-mines and 9% of mines), and it could not help the border or the squares because the
*centres* come from the ring statistic on the reflected image, which puts no candidate at the centre of a cut or
square body. The reflecting boundary stays, with its seam answers (§8.3).

**C10. Colour coordinates.** On the configuration of its turn (131/115/74; with the spacing law 100/69/105):
per-channel centring and scaling 189/197/56 (with spacing 154/135/81), worse in every session; full whitening
with eigenvalues floored at the noise variance of each component: identical answers (the smallest eigenvalue is
above its noise floor in every frame). M's own runs on the round-1 operator gave 222/209/38 for per-channel
against 149/128/45. The full matrix stays (*decision 15*); M's objection that the invariance group is larger than
the nuisance is granted as a matter of principle (§4.1) and has no measurable cost here.

**C11. Instruments.** The session layouts (`work/r2/layout/`, from P's scripts): every box and every answer is
given the identity of a physical mine (§8). The law P(box | mine in view) was fitted on two sessions against size
and class and tested on the third (`work/r2/tables/visibility_law.txt`): for the morning the fitted law predicts
0.94 where 0.69 is observed and does worse than a constant (log-likelihood −0.98 against −0.83). An annotator law
does not transfer even within January; none is in the operator, and the posterior is that of a mine (§6.3).

**C12.** This report: corrections in §1; constants in §5; the triple along the threshold in §6.2.

*Other decisions on dev counts* (18–21): the tie rule of §4.8 (no effect on the count); the selection of the fit
by the objective instead of the likelihood gain (no effect); "the law follows what the sensors said" for objects
removed by the pattern (a bug fix, 289 → 291); growth with removal rather than without (model statement; 291
against 303).
