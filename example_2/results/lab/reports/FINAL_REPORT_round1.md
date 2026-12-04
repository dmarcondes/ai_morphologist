# A transparent operator for surface-laid mines in paired visible / thermal drone frames

Round 1 report. Operator: `operators/final/` (`operator.py`, `model.py`). History of the lab: `reports/HISTORY.md`.
Every number below comes from a script named beside it or in §9; all are measured on the 217 January frames we were
given (the "dev frames": 1,763 target boxes, 399 anti-personnel (AP), 1,364 anti-tank (AT)). No May frame was seen.

## 0. Summary

**The model in one paragraph.** In every frame the ground (grass, straw, soil, shadows) is a texture whose statistics
we estimate from the frame itself. A mine is a compact man-made object bounded by a closed regular rim. In the visible
image the rim is an edge or a thin line, strong for that frame, whose normal points along the radius of a circle; in
the thermal image the mine differs in level from its surround (with either sign) and shows a rim or a crescent. Each
of these two facts is measured as a tail probability under the frame's own background law, so the evidence means the
same thing in every frame, whatever the season, the exposure, the palette or the polarity. The strongest responses of
a frame are a mixture of background and mines; the two sensors are independent on background and agree on mines. The
operator answers the objects whose posterior probability of being a mine is at least ½, which is the Bayes rule for
the count "missed mines + false alarms".

**The operator in one paragraph.** (1) whiten the colours of the frame; reduce the thermal display to a scalar;
(2) compute an orientation field (gradient and Hessian directions, weighted by how surprising their energy is in this
frame) and average its radial alignment on rings of 13 radii (2–29 px): statistic V; the same on the thermal scalar
plus a disc-minus-annulus contrast: statistic Th; (3) take the local maxima of each statistic in four bands of radii
and fit, in each band, the law of the frame's own peaks (rank below, exponential "peaks over threshold" tail above
rank 25); every candidate gets evidences u = −ln p; (4) fit, per frame, a two-population mixture (background:
u ~ Exp(1); mines: u ~ Exp(a), a < 1) by EM and get a posterior; (5) update the posterior once with a third
evidence, the position of the candidate relative to the confident objects; (6) merge candidates that overlap into
objects and answer those with posterior ≥ ½. No constant of the operator is a decision threshold found by search: the one threshold is
the posterior ½.

**Result on the dev frames** (run `final_r1d`, `work/scripts/run_op.py`): **322 errors** for 1,763 targets:
149 of 399 AP missed, 128 of 1,364 AT missed, 45 answers matching no box. Of the 45, 14 are, to the eye, mines
without a box (§6.3). Recall is 0.99 for boxes of half-size ≥ 14 px, 0.89–0.93 from 8 to 14 px, and falls below 0.6
under 6 px (§5.2). The posterior is close to calibrated: among objects given probability 0.6–0.8, 82% are targets;
0.95–0.99, 96% (§5.3). The diagnostic threshold sweep gives 433 / 312 / 322 / 360 / 409 errors at log-odds
−2 / −1 / 0 / +1 / +2: the model threshold is within 10 errors of the best.

**What is not solved** (§6): AT mines with a metal body in the frosty morning frames (49% found); AP mines smaller than
about 10 px across (they are dots, and the frame holds other dots); mines cut by the frame border; rims that are
squares or rectangles (a square statistic was built and measured: worse, §7). **What we cannot know**: how the May
background behaves. The design answers that risk by never using a January number where the frame can supply its own
(§8). Stress tests (§5.5): another thermal rendering or polarity changes nothing; a thermal image replaced by noise
leaves the visible operator (470 errors); a one-pixel blur or a strong JPEG compression of the visible image costs
47 and 104 errors.

## 1. The images and the targets, as we found them

Scripts: `work/scripts/show.py`, `crops.py`; table `work/frames_summary.txt`; literature `work/literature.md`.

**Sessions.** The ids are in flight order: f0001–f0075 morning (75 frames), f0076–f0158 noon (83), f0159–f0217
afternoon (59). Each session mixes heights. The frames of a session show the same ~21 mines again and again: there
are few distinct objects in the dev data, which limits what any statistic over "targets" can claim.

**Scale.** The size of AT boxes (geometric mean of the sides) runs from 7 to 59 px across frames; within a frame AT
boxes differ by ±20% and AP boxes are 0.25–0.7 of the AT size (`work/scripts/data_facts.py`,
`work/tables/data_facts.txt`). With the camera of the literature (thermal 336×256 px over 45°, shown at 640×512), a
30 cm mine spans 46 / 23 / 15 / 11 px at 5 / 10 / 15 / 20 m; the smallest AT boxes (7–10 px, f0191–f0197) therefore
come from above 20 m. The drone's height is not given and we do not estimate it: the operator covers all radii from
2 to 29 px in every frame and lets each frame tell which radii carry mines (§4.4).

**The visible image.** Its resolution is about one frame pixel. In January the ground is straw and dormant grass.
The morning frames are frosty with long blue shadows between sunlit tufts: the background has two phases with very
different brightness. At noon and in the afternoon it is a fine, fairly uniform texture. Mines are discs (most),
squares (a few AT types) and small rectangles (some AP types), in white, sand, olive, grey-green, pale green, with a
yellow one and a blue-capped one. At 5 m their tops show rings, ribs and a fuze well; at 15–20 m an AT mine is a
disc of 11–15 px with a rim one or two pixels wide and an AP mine is a dot.

**The thermal image.** It is a display, not a temperature: a per-frame gain and a palette. All January frames use
the colour palette; the afternoon session is rendered with a raised black level (the green channel never goes below
8–15 there and is 0 elsewhere, `work/tables/data_facts.txt`), so
two renderings of the same palette already exist in January. The native resolution is half that of the frame
(336 px upsampled to 640). How the targets appear, by session and class (`work/scripts/thermal_signs.py`,
`work/tables/thermal_signs.txt`; contrast of the box interior against its surround, in units of the frame's robust
spread of the same quantity at random places):

| session | class | n | warmer (z>2) | colder (z<−2) | neither | median z |
|---|---|---|---|---|---|---|
| morning | AT plastic | 433 | 96% | 0% | 4% | 8.8 |
| morning | AT metal | 87 | 63% | 0% | 37% | 3.2 |
| morning | AP plastic | 24 | 21% | 29% | 50% | −1.4 |
| morning | AP metal | 14 | 50% | 0% | 50% | 1.9 |
| noon | AT plastic | 369 | 39% | 14% | 47% | 0.4 |
| noon | AT metal | 46 | 17% | 48% | 35% | −1.6 |
| noon | AP plastic | 161 | 40% | 7% | 53% | 0.9 |
| noon | AP metal | 52 | 4% | 15% | 81% | −0.7 |
| afternoon | AT plastic | 243 | 58% | 2% | 40% | 2.9 |
| afternoon | AT metal | 24 | 58% | 0% | 42% | 2.4 |
| afternoon | AP plastic | 78 | 28% | 0% | 72% | 0.5 |
| afternoon | AP metal | 43 | 37% | 0% | 63% | 0.7 |

This is the physics of `PROBLEM.md` and of the literature, seen in our frames: after sunrise the plastic bodies have
warmed faster than the frosty ground (hot crescents on the sunlit side); at noon the January scene is near crossover
(half the targets show nothing; metal bodies read cold, as a surface that reflects the sky does; the dry grass itself
is a mosaic of hot tufts and the per-frame gain spreads that mosaic over the whole palette); in the afternoon the
bodies are warm again, more weakly. Small plastic AP mines can be colder than the ground in the morning. No sign and
no magnitude holds across sessions, and May will differ again: the thermal statistic must be two-sided and relative.
(One point where our frames differ from the published account of such a campaign, which calls January noon the most
stable thermal condition: in our dev frames the noon thermal image is where targets show least, and the fitted
weight of the thermal evidence is lowest there, §5.3.)

**Registration.** The two images are registered up to a few pixels: on targets with strong evidence in both images
the thermal maximum sits a median 3.2 px from the visible one (90%: 7.1 px), with a per-frame common part
(`work/scripts/reg_offset.py`, `work/tables/reg_offset.txt`). Part of it is physical (the hot crescent is on the
sunlit side, not at the centre).

**The targets.** 1,180 boxes are AT plastic, 184 AT metal, 276 AP plastic, 123 AP metal (the literature review lists,
for a campaign that matches this description, 10 plastic and 2 metal AT types, 6 plastic and 3 metal AP types, among
them square AT bodies and stake or bounding AP mines that show a small disc from above). Boxes are a few pixels loose. 93 boxes touch the frame border (mines cut by it). Some mines that are
visible in both images carry no box in some frames (§6.3). There are on average 8.1 boxes per frame (1 to 16).

## 2. The model

### 2.1 Background
*B1.* In a frame, the ground is a texture: its local measurements (gradient energy, orientation, ring averages) have
laws that we can estimate from the frame, because mines cover a small part of it (the field holds 21 types of
mine; a dev frame shows at most 16).
*B2.* The texture is isotropic at the scale of a ring: gradient orientation on background is independent of position
on a circle.
*B3.* On background, what the visible image shows and what the thermal image shows at a place are independent beyond
what their marginal laws say. (Checked in §5.3: true in the bulk, not fully in the far tail.)
*B4.* Background responses are spread over the frame without regard to where the mines are.

### 2.2 Mines
*M1 (rim).* A mine is bounded by a closed circular rim; across the rim the visible image changes (step edge between
the body and the ground, or a thin line: bevel, shadow line, groove), so the direction of strongest change at a rim
point is the radius. Inside, further concentric structure (pressure plate, fuze well) has the same property.
*M2 (strong for the frame).* The rim is among the stronger structures of the frame; how strong is not fixed.
*M3 (thermal).* The body differs in apparent temperature from its surround, with either sign, uniformly or as a rim
or crescent, by an amount that can be zero.
*M4 (size).* Radii between 2 and 29 px (5–16 cm bodies from 5 m to above 20 m). Mines of one frame share a height,
so they occupy few of the radius bands.
*M5 (exclusion and layout).* Two mines do not overlap. Mines were laid as a group (in the dev frames the nearest
neighbour of a box is a median 3.1 AT sizes away, never less than 1.4; `work/tables/data_facts.txt`), so a mine is
closer to other mines than a random point of the frame is.
*M6 (evidence scale).* Under the background law the tail probability p of a mine's statistic is small; we model
p ~ Beta(a, 1) with a < 1 (a Lehmann alternative), a to be estimated in each frame.

### 2.3 What we believed and the data refuted
- *"A mine top is smoother than grass."* Measured the angular residual variance inside the box (after removing the
  ring means and a dipole for shading) against the variance of the surround: mines are **not** set apart (median
  log-ratio 1.9–2.4 for mines, 1.6–1.9 for background places, and only 1–3% of the mines exceed the 99th percentile of
  background places; `work/scripts/angres_test.py`). In whitened colour
  the tops carry rings, highlights and shadows as strong as the grass texture. This turned the model from "flat
  disc" to "organised strong structure".
- *"A mine is a compact colour anomaly."* True, but so are stones, bare-soil patches, dead leaves, holes and a green
  weed. A colour-contrast evidence (disc against the median of four annulus quadrants, required on every side) halves
  the misses and multiplies false alarms by ten (§7). Colour contrast tells "object", not "mine".
- *"The two sensors can be added."* A sum of six tail-probability logarithms (rim, colour contrast, edge energy,
  colour rarity, thermal contrast, thermal rim) was worse than the rim alone: the visible cues are dependent and the
  sum counts "blob" several times (`reports/HISTORY.md`, steps 5–8).

## 3. Notation

Frame Ω of 512×640 pixels. I: Ω→ℝ³ visible image; τ: Ω→ℝ thermal scalar. For a centre x and a radius r, the ring
R(x,r) = {y : | |y−x| − r | ≤ h} with half-width h. φ_x(y) is the polar angle of y − x. Radii: r_k = 2·1.25^k,
k = 0..12 (2 to 29.1 px). Bands of radii: b = 0..3 = indices {0,1,2}, {3,4,5}, {6,7,8}, {9..12}
(2–3.1, 3.9–6.1, 7.6–11.9, 14.9–29.1 px). "ln" is the natural logarithm; evidences are in nats.

## 4. The operator, step by step

For each step: what is computed, what it is under the model (with proof where there is something to prove), and its
constants. All constants are in `PARAMS` of `operators/final/model.py`; their origin is tabulated in §4.8.
Figures `reports/fig/pipeline_f0019.png`, `_f0141.png`, `_f0206.png` show, for a morning, a noon and an afternoon
frame: the visible image with the boxes, the thermal display, the maxima over radii of V and of Th, and the answers.

### 4.1 Colour coordinates of the frame; thermal scalar

**Step.** Y = (I − μ) W, where μ and C are the mean and covariance of the frame's colours and W = U Λ^{-1/2} from
C = U Λ Uᵀ. τ = mean of the channels if the thermal display is grey (channels equal within 4 grey levels on average),
else τ = R + G + B·clip((G−160)/60, 0, 1).

**Proposition 1 (colour invariance).** Let I′ = I M + c with M an invertible 3×3 matrix and c a constant colour.
Then Y′ = Y Q with Q orthogonal, and every quantity of §4.2 computed from Y′ equals the one computed from Y.
*Proof.* μ′ = μM + c and C′ = MᵀCM. W′ satisfies W′ᵀC′W′ = I₃. Put Q = W⁻¹MW′; then
QᵀQ = W′ᵀMᵀW⁻ᵀW⁻¹MW′ = W′ᵀMᵀCMW′ = I₃, because WᵀCW = I₃ gives C = W⁻ᵀW⁻¹. Hence Y′ = (I−μ)MW′ = YQ. The
quantities of §4.2 depend on Y through J = DY·DYᵀ and S = Σ_c H_c² (DY the 2×3 Jacobian, H_c the Hessian of channel
c). DY′ = DY·Q gives J′ = J; H′_c = Σ_d Q_dc H_d gives Σ_c H′_c² = Σ_{d,e}(QQᵀ)_{de} H_d H_e = S. ∎

So white balance, exposure, contrast, any linear mixing of channels, and the change of the mean colour of the ground
from straw to green leave the visible statistic unchanged, up to the rounding and clipping of 8-bit values
(measured in §5.5). What changes it is a change of the *geometry* of the texture.

**Proposition 2 (thermal invariance).** If τ′ = ατ + β with α ≠ 0 (a change of gain and offset, and for α < 0 a
change of polarity, white-hot to black-hot), the thermal statistic of §4.2–4.3 is unchanged. If τ′ = g(τ) with g
increasing and smooth (another palette or gain curve), the gradient orientation is unchanged.
*Proof.* ∇τ′ = α∇τ: orientation modulo π is kept and the energy is multiplied by α², which keeps its rank in the
frame, hence its weight w (§4.2). The contrast |mean_disc − mean_annulus| is multiplied by |α|; the transform of
§4.3 is built from ranks and from the ratio (z − z₀)/β of differences of quantiles of the same field, all invariant
under z → |α| z. For g: ∇g(τ) = g′(τ)∇τ with g′ > 0. ∎

The palette scalar is an increasing function of the camera value along "black–purple–red–yellow–white" for both
January renderings (R+G rises until yellow, then B rises); it is not the camera value. We did not fit the palette
(two renderings in 217 frames tell us a third may come): the model asks only for an increasing function.

### 4.2 Orientation field and surprise weights

**Step (visible; σ = 1 px).** With Gaussian derivatives at scale σ of the three channels of Y:
first order J = Σ_c ∇Y_c ∇Y_cᵀ, second order S = Σ_c H_c². For T ∈ {J, S}: the orientation θ_T of its principal
axis, written as the unit vector (cos 2θ_T, sin 2θ_T) = (T_xx − T_yy, 2T_xy)/‖·‖; its energy e_T = trace T; and
the weight w_T = min(−ln(1 − F_T(e_T)), 5), F_T the empirical distribution function of e_T over the frame.
The orientation field is the sum of the two votes: **t** = w_J (cos 2θ_J, sin 2θ_J) + w_S (cos 2θ_S, sin 2θ_S).
**Thermal (σ = 2 px):** the same with the single channel τ and first order only.

**Proposition 3 (weights).** If e has a continuous distribution F over the background of the frame, then
−ln(1 − F(e)) is Exp(1)-distributed there: P(w > s) = e^{−s}. *Proof.* F(e) is uniform on (0,1). ∎
So w is "how many nats of surprise" the local contrast carries *in this frame*: a rim in the top 5% of the frame's
gradient energies has w = 3 whether the frame is a contrasty frosty morning or a flat noon. The cap (5 nats: the top
0.7% of the frame) is a Winsorisation: beyond it a stronger pixel does not count more, so that a ring is not carried
by a few extreme pixels. It is a convention and not a neutral one (§5.4).

**Proposition 4 (what the two orders see).** (i) On a straight step edge or line with unit normal n, ∇Y_c ∥ n and
H_c = λ_c n nᵀ, so both J and S have principal axis n. (ii) For a radial profile Y_c = f_c(ρ) around a centre,
∇Y_c = f_c′(ρ) e_ρ: the first-order axis is the radius wherever some f_c′ ≠ 0; and H_c = f_c″ e_ρe_ρᵀ +
(f_c′/ρ) e_φe_φᵀ, so the second-order axis is the radius where Σ_c f_c″² > Σ_c (f_c′/ρ)². (iii) For an unresolved
dot, f = A exp(−ρ²/2s²) (s² = dot size² + σ²), the second-order axis is the radius for ρ > √2·s.
*Proof.* (i), (ii) by differentiation in polar coordinates. (iii) f″ = (ρ²/s⁴ − 1/s²)f and f′/ρ = −f/s², so
|f″| > |f′/ρ| iff |ρ²/s² − 1| > 1 iff ρ > √2 s. ∎

Why both orders: a rim wider than about 2σ is an edge, and the gradient is maximal on it; a rim narrower than that
(the bevel of an AT mine at 15 m is one pixel wide) is a line: the gradient changes sign across it and is zero on
its axis, where the Hessian is maximal. By (iii) a mine too small to be resolved still votes radially on the rings
of radius ≥ 1.4–2 px, which is why the smallest ring (2 px) can respond at all. The idea came from an error: the
metal AT mine of the morning frames (§6) shows, in the third whitened channel, a clean bright *line* around a dark
centre (`work/fig/atm_f0018.png`), and the first-order field alone gave it no evidence.

### 4.3 Ring statistic and thermal statistic, at every position and radius

**Step.** A(x,r) = (1/|R|) Σ_{y∈R(x,r)} **t**(y)·(cos 2φ_x(y), sin 2φ_x(y)), i.e. the mean over the ring of
w cos 2(θ − φ) for each vote (two correlations with fixed kernels per radius, by FFT with reflecting boundary;
h = 0.75 px). Thermal: A_τ the same with the thermal field and h = max(1, 0.15 r); and
K(x,r) = |mean_{|y−x|≤r} τ − mean_{1.3r<|y−x|≤2r} τ|.
Then each field Z(·, r) is passed through ℓ_r(z) = −ln P̂_r(Z ≥ z), P̂_r the empirical tail of that field up to its
0.90 quantile and an exponential beyond, with the rate given by the 0.90 and 0.99 quantiles.
**V(x,r) = ℓ_r(A)**, **Th(x,r) = ℓ_r(K) + ℓ_r(A_τ)**.

**Proposition 5 (ring statistic).** (i) Under B2 (orientation uniform on [0,π), independent of w and of the place
on the ring), E[A] = 0 and, if the ring holds m effectively independent samples per vote, Var A ≤ 4·E[w²]/(2m) ≤ 4/m
(E[w²] ≤ 2 because w is an Exp(1) variable capped at 5). (ii) On a ring that follows a rim satisfying Proposition 4, cos 2(θ − φ) = 1
and A equals the mean weight of the rim, w̄_J + w̄_S.
*Proof.* (i) E cos 2(θ − φ) = 0 and E cos² = ½ for θ uniform; independence gives the variance of each vote,
E[w²]/(2m) ≤ 1/m; the sum of two votes has at most twice the standard deviation of one. (ii) by definition. ∎

Consequence: the response of a mine is its *mean rim surprise*, a few nats for rims in the top 10% to 1% of the
frame, while background rings have mean 0 and a standard deviation of at most 2/√m. Measured on 55 dev frames
(`work/scripts/ring_check.py`, `work/tables/ring_check.txt`): the background median of A is 0.00 at every radius;
its robust standard deviation is 0.32–0.39 for r ≤ 6 px and falls to 0.20 at 29 px, below the bound 2/√m with
m = πr at every radius; at the targets the median of A is 2.5–3.7 at every radius from 3.9 to 23 px. **This is the
size limit of the method:** a small ring has about twice the background spread of a large one, and a frame offers
(29/3)² ≈ 100 times more independent places for a 3 px ring than for a 29 px ring, so the strongest background ring
of a frame is much stronger at small radii while the mine's response is the same. §5.2 measures the consequence.

ℓ_r is an increasing function chosen per radius; it changes no ordering within a radius. Its only role is to make
radii commensurable before maxima over radii are taken in §4.4. It is not used as a probability: the probability
comes in §4.4. Th adds the two thermal terms because M3 allows a level difference, a rim, or both; the law of the
sum is estimated, not assumed.

### 4.4 Candidates and the background law of each band

**Step.** For each statistic Z ∈ {V, Th} and band b: M_b(x) = max over the radii of b of Z(x,r). *Peaks* of the
band: local maxima of M_b (5×5), strongest first, dropping any peak inside the disc of a stronger one (radius =
the larger of the two maximising radii), at most 400. Let z_(1) ≥ z_(2) ≥ … ≥ z_(n) be their values. The **band
law** is N_b(z) = number of peaks ≥ z for z ≤ z_(25), and for z > z_(25):

  N_b(z) = 25 · exp(−(z − z_(25))/β),  β = (z_(25) − z_(k₁)) / ln(k₁/25),  k₁ = min(150, max(40, 0.3 n)).

*Candidates* are all peaks of both statistics in all bands; a candidate has the band of its radius. Its
**evidence** for statistic Z is u_Z = max(ln n − ln N_b(z), 0), with z the maximum of M_b within r_b/3 pixels of
the candidate (r_b the middle radius of the band): the two sensors need not peak at the same pixel (§1,
registration).

**Proposition 6 (peaks over threshold).** Suppose the background peaks of a band above some level have an
exponential tail of scale β. Then (i) for z above that level the expected number of background peaks ≥ z is
N(z₀)·exp(−(z − z₀)/β); (ii) E[z_(k₀) − z_(k₁)] = β Σ_{j=k₀+1}^{k₁} 1/j ≈ β ln(k₁/k₀) (Rényi's representation of
exponential order statistics), so β above is a moment estimator of the scale, biased by less than 2% for k₀ = 25;
(iii) u = −ln(N(z)/n) of a background peak is Exp(1)-distributed.
*Proof.* (i) is the definition of an exponential tail; (ii) the spacings of exponential order statistics are
independent exponentials of scale β/j; (iii) N(z)/n is the tail probability of z in the peak population, uniform on
background. ∎

Why an exponential tail: the statistics are averages of many bounded, weakly dependent terms transformed by ℓ_r,
whose own tail is exponential by construction; the excesses of such variables over a high level are in the Gumbel
domain, where the peaks-over-threshold limit is exponential (Pickands 1975; Balkema & de Haan 1974). Why rank 25:
**the field holds 21 types of mine, one of each as far as the dev frames show** (at most 16 boxes in a frame), and
by the exclusion rule a mine gives at most one peak per band and statistic, so the ranks from 25 on are background
in any frame. Why bands: clutter differs by size (dots abound, 15 px rings are
rare), so a 12 px mine must be compared with 12 px clutter; and since the mines of a frame share a height (M4), the
band where mines are is also learnt (§4.5). Check of (iii) on the dev frames in §5.3.

### 4.5 Mixture of background and mines; posterior; threshold

**Model.** Candidates i = 1..n with evidences u_i = (u_i1, …, u_iK) and band b(i). With probability 1 − π_b the
candidate is background and its u_ik are independent Exp(1) (B3 and Proposition 6); with probability π_b it is a
mine and its u_ik are Exp(a_k), 0 < a_k ≤ 1 (M6: p = e^{−u} ~ Beta(a_k, 1)), independent across k given that it
is a mine (an assumption: it says the sensors err independently, not that they are unrelated).

**Proposition 7 (posterior and EM).** (i) The log-likelihood ratio of "mine" against "background" is
Λ_i = Σ_k [ln a_k + (1 − a_k) u_ik] and the posterior log-odds are L_i = Λ_i + ln(π_b/(1 − π_b)). (ii) Given
responsibilities ρ_i = 1/(1 + e^{−L_i}), the M-step is a_k = Σρ_i / Σρ_i u_ik (truncated at 1) and π_b = mean of ρ_i
over the band.
*Proof.* (i) ratio of the densities a_k e^{−a_k u} and e^{−u}. (ii) the expected complete log-likelihood is
Σ_i ρ_i Σ_k (ln a_k − a_k u_ik) + Σ_i [ρ_i ln π_b + (1 − ρ_i) ln(1 − π_b)], concave in each parameter. ∎

**Step.** EM, 60 iterations, from a_k = 0.3, π_b = 0.03, with weak priors: two pseudo-mines of evidence 1/0.3 for
each a_k, and π_b = (Σρ + 0.5)/(n_b + 10) clipped to [10⁻⁴, 0.3]. No target is used: the parameters are those of
the frame. The evidence weights (1 − a_k) are therefore set per frame: in the dev frames the fit gives a median
a_Th = 0.15 in the morning (the thermal evidence counts as much as the visible one) and 0.34 at noon (it counts
less), a_V = 0.08–0.12 (§5.3) — the operator finds by itself when the thermal image is worth listening to.

**Proposition 8 (the threshold).** Let each object be answered (d = 1) or not (d = 0), and let P be its posterior
probability of being a mine. The expected number of errors (missed mines + answers that are not mines) is
Σ [d(1 − P) + (1 − d)P], minimal for d = 1 iff P ≥ ½, i.e. L ≥ 0. ∎

The threshold of the operator is L = 0 for this reason and no other. The score returned is L; the posterior of an
object (§4.7) is that of its most probable candidate.

### 4.6 Spatial context

**Step.** Form objects (§4.7) from the first posterior and let D be those with L ≥ 0. If D has at least two members:
for each candidate, s = distance to the nearest member of D other than the object it belongs to, and
p_S = the fraction of the frame area that is at most s away from that same set; u_S = −ln p_S. With the first
posterior ρ_i, estimate a_S = Σρ_i / Σρ_i u_S,i (one M-step, same prior as §4.5) and update once:
L ← L + ln a_S + (1 − a_S) u_S.

**Proposition 9.** Under B4 (background candidates placed uniformly over the frame, independently of D), p_S is
uniform and u_S is Exp(1). *Proof.* p_S is the distribution function of s for a uniform point, evaluated at s. ∎

This is M5 turned into evidence without any length: the unit is the frame's own geometry, and the weight (1 − a_S)
is fitted per frame (median a_S ≈ 0.61–0.70: a weak evidence; if the mines of a frame are not grouped, a_S → 1 and
it is ignored). The update is Bayes' rule for an evidence independent of the two sensors given the class. It is
applied **once**, with the mines as the two sensors found them: an earlier form refitted the whole mixture with
the three evidences, was better by 6 errors on the dev frames (316), and proved unstable when the thermal statistic was taken
away (842 errors instead of 484, §5.4): with a single sensor the refit let the spatial evidence define the mines.
The measured effect of the context is small (§5.4); we keep it because it is the model's statement M5, and say so.

### 4.7 Objects

**Step.** Candidates in decreasing L. A candidate whose disc overlaps the extent of an existing object belongs to
it; otherwise it founds a new object, whose extent is its disc. The extent grows only through members centred
inside the founder's disc with L ≥ −2 (the same object described by a larger ring: extent = distance + radius). The
answer is the founder's position and L.

Under M5 two mines do not overlap, so overlapping candidates are one object (a mine gives a cap, a rim, a shadow
line, each a candidate). The rule has no transitive closure: an earlier version (connected components of
overlapping candidates) chained neighbouring mines through large weak candidates and lost 12 found mines
(`work/tables/error_catalogue.md`, observation 2); the present rule was derived from that error.

### 4.8 Constants and where they come from

| constant | value | origin |
|---|---|---|
| threshold on L | 0 | derived (Prop. 8) |
| first rank of the tail fit, k₀ | 25 | derived: more than the 21 mines the field can show (Prop. 6) |
| null law of each evidence | Exp(1) | derived (Prop. 3, 6, 9); measured §5.3 |
| radii | 2…29 px, ratio 1.25 | physical: 5–16 cm radii from 5 m to above 20 m; the step is a convention (a dense grid gave no gain, `work/lib/feat4.py`) |
| derivative scale, visible / thermal | 1 px / 2 px | resolution of each image (thermal native 336 px shown at 640) |
| ring half-width, visible / thermal | 0.75 px / max(1, 0.15 r) | one pixel ring; thermal blur. Convention; sensitivity §5.4 |
| annulus of the thermal contrast | 1.3 r – 2 r | convention (surround of equal order of area) |
| weight cap | 5 nats | convention (Winsorisation at the top 0.7% of the frame); the least neutral one, sensitivity §5.4 |
| quantiles of ℓ_r | 0.90, 0.99 | convention; ℓ_r is only a monotone rescaling. Sensitivity §5.4 |
| bands | 4 bands of 3–4 radii | convention: a band spans a factor ≈ 1.6 in radius (the spread of AT sizes in a frame is ±20%, AP/AT 0.25–0.75) |
| last rank of the tail fit | min(150, 0.3 n) | convention of threshold choice in peaks-over-threshold; sensitivity §5.4 |
| peaks kept per band | 400 | computing bound |
| evidence window | r_b/3 | registration residual (median 3 px) and scale of a peak |
| EM start and priors | a = 0.3, π = 0.03, 2 pseudo-mines | weak priors; sensitivity §5.4 |
| link level for the extent | L ≥ −2 | convention; sensitivity §5.4 |
| context set | L ≥ 0 | the answered objects |
| context update | one plug-in step | Bayes update by an independent evidence; the iterated refit was unstable (§4.6) |

**None of these was chosen by a search on the dev targets.** What the dev targets did decide is *which model
variants we kept* (§7): each was proposed from the model or from an error, then measured, and adopted or not. The
one adoption that a reader could call a search is the derivative scale of the second-order vote: we kept σ = 1 px
for both orders (the resolution of the image) although σ = 0.7 px for the second order, or a double weight, gave
fewer dev errors (310 and 305 against 328 at that stage; `work/tables/variants_explore.tsv`).

## 5. Evidence

### 5.1 Result on the dev frames
Run `work/runs/final_r1d` (`work/scripts/run_op.py operators/final final_r1d`), evaluation `work/lib/evalmines.py`.

| | AP missed | AT missed | false alarms | errors |
|---|---|---|---|---|
| morning (75 frames) | 23 / 47 | 91 / 579 | 24 | 138 |
| noon (83) | 82 / 223 | 9 / 483 | 7 | 98 |
| afternoon (59) | 44 / 129 | 28 / 302 | 14 | 86 |
| **all (217)** | **149 / 399** | **128 / 1,364** | **45** | **322** |

Diagnostic sweep of the threshold (`work/scripts/sweep.py final_r1d`, `work/tables/final_r1d_sweep.txt`):
433 / 312 / **322** / 360 / 409 errors at L = −2 / −1 / **0** / +1 / +2. The derived threshold is within 10 errors
of the best of the sweep; the residual is the slight under-confidence of the posterior near ½ (§5.3).
Time: 1.6–1.9 s per frame in one thread on our machine, peak memory 330 MB (`work/scripts/time_mem.py`,
`work/tables/time_mem.txt`). On an all-zero frame and on a white-noise frame the operator answers nothing.

**Ground without mines** (`work/scripts/minefree.py`, `work/tables/minefree.txt`). 37 dev frames have a half without
any box; each such half, joined to its mirror image, makes a frame without boxed mines. On these 37 frames the
operator gives 27 answers: 5 sit on the mirror seam (an artefact of the test: the seam is a symmetry axis) and 22
are 11 objects seen twice, i.e. **0.3 answered objects per mine-free frame** (1 in 11 morning frames, the rest at
noon and in the afternoon; the pale stone of §6.3 is one of them). On the full frames the rate is 45/217 = 0.21.
A frame without mines is therefore not silent: the mixture's prior (two pseudo-mines) lets the strongest compact
object of an empty frame through about one time in three.

### 5.2 Who is found (`work/scripts/recall_tables.py 3`, `work/tables/recall_tables3.txt`)

| class | morning | noon | afternoon | all |
|---|---|---|---|---|
| AT plastic | 439/480 (0.91) | 421/425 (0.99) | 248/275 (0.90) | 1108/1180 (0.94) |
| AT metal | 49/99 (0.49) | 53/58 (0.91) | 26/27 (0.96) | 128/184 (0.70) |
| AP plastic | 11/25 (0.44) | 119/168 (0.71) | 54/83 (0.65) | 184/276 (0.67) |
| AP metal | 13/22 (0.59) | 22/55 (0.40) | 31/46 (0.67) | 66/123 (0.54) |

| box half-size (px) | 0–3 | 3–4 | 4–5 | 5–6 | 6–8 | 8–11 | 11–14 | 14–18 | 18–40 |
|---|---|---|---|---|---|---|---|---|---|
| found / total | 0/9 | 10/39 | 41/77 | 64/111 | 254/327 | 475/536 | 283/303 | 185/186 | 174/175 |
| recall | 0.00 | 0.26 | 0.53 | 0.58 | 0.78 | 0.89 | 0.93 | 0.99 | 0.99 |

The curve is the one §4.3 announces. For the best candidate inside each target box, the visible evidence
u_V has median 5.0 nats for half-sizes under 4 px, 9.4 for 4–6 px, 12.7 for 6–8 px, 15.1 above 11 px, while the
strongest *background* candidate of a frame has a median u_V of 5.2–6.0 in every band: below 4 px the typical
target is no stronger than the frame's strongest dot, and 56% of these targets have less than 6 nats in both
sensors. Boxes touching the border: 72/93 found (0.77) against 0.85 inside.

### 5.3 Are the probabilistic claims true? (`work/scripts/calibration.py 3`, `work/tables/calibration3.txt`)

**Background law (Prop. 6, 9).** Over the 639,374 candidates outside every box, P(u > t) against e^{−t}:

| t (nats) | 1 | 2 | 3 | 4 | 5 | 6 | 8 |
|---|---|---|---|---|---|---|---|
| e^{−t} | 0.368 | 0.135 | 0.050 | 0.018 | 0.0067 | 0.0025 | 0.0003 |
| u_V observed | 0.209 | 0.069 | 0.021 | 0.0066 | 0.0022 | 0.0008 | 0.0001 |
| u_Th observed | 0.237 | 0.080 | 0.026 | 0.0073 | 0.0022 | 0.0007 | 0.0001 |
| u_S observed | 0.360 | 0.123 | 0.034 | 0.0058 | 0.0004 | 0 | 0 |

The observed tails are below the nominal ones by a factor 2–3: the evidences are *conservative*. The reason is
known: half the candidates of a band are peaks of the *other* statistic, where this statistic is measured at a
place it did not select. The claim "u ≤ Exp(1) in law on background" holds; equality does not, and the mixture
(which assumes equality) therefore under-uses the evidence slightly. u_S has a lighter tail because p_S cannot be
smaller than the area of the smallest neighbourhood.

**Independence of the sensors on background (B3).** P(u_V > s, u_Th > t)/[P(u_V > s)P(u_Th > t)]: 0.69 at (1,1),
0.82 at (2,2), 1.27 at (3,3), 2.9 at (4,4). In the bulk the association is negative (same reason as above); in the
far tail positive: some background objects are strong in both sensors (the hole with a hot spot, the unboxed mines,
a warm body, §6.3). B3 is thus violated by a factor ≤ 3 where it matters, in the direction of more false alarms
than the model computes.

**The posterior.** Objects grouped by posterior probability; fraction that match a target:

| posterior | 0–0.01 | 0.01–0.05 | 0.05–0.2 | 0.2–0.4 | 0.4–0.6 | 0.6–0.8 | 0.8–0.95 | 0.95–0.99 | 0.99–0.999 | > 0.999 |
|---|---|---|---|---|---|---|---|---|---|---|
| objects | 138,138 | 7,198 | 694 | 126 | 53 | 76 | 100 | 132 | 222 | 979 |
| mean posterior | 0.001 | 0.023 | 0.091 | 0.283 | 0.489 | 0.699 | 0.889 | 0.976 | 0.996 | 1.000 |
| fraction targets | 0.000 | 0.010 | 0.112 | 0.405 | 0.736 | 0.816 | 0.890 | 0.962 | 0.977 | 0.996 |

The posterior of a per-frame, target-free fit is close to the observed frequency over five orders of magnitude; it
is somewhat too low between 0.2 and 0.8 (consistent with the conservative evidences) and somewhat too high above
0.99 (the unboxed mines and the tail dependence). This table is the main evidence that the model, not a tuned
threshold, produces the answer.

**Mixture parameters fitted per frame** (medians): a_V = 0.12 / 0.08 / 0.10, a_Th = 0.15 / 0.34 / 0.25,
a_S = 0.61 / 0.62 / 0.70 for morning / noon / afternoon; π_b ≈ 0.0012, 0.010, 0.015, 0.012 for the four bands.

### 5.4 Ablations and sensitivity (`work/scripts/run_variant.py`, `work/scripts/batch_variants.sh`, `work/tables/variants.tsv`)

Each line is one run of the whole operator on the 217 dev frames with one thing changed
(full table: `reports/variants_tables.md`).

**Ablations.**

| variant | errors | AP missed | AT missed | false alarms | morning | noon | afternoon |
|---|---|---|---|---|---|---|---|
| **final operator** | 322 | 149 | 128 | 45 | 138 | 98 | 86 |
| without the thermal statistic | 484 | 106 | 217 | 161 | 283 | 103 | 98 |
| without the spatial context | 334 | 154 | 135 | 45 | 142 | 103 | 89 |
| visible statistic alone | 483 | 113 | 227 | 143 | 284 | 110 | 89 |
| first-order votes only (no line vote) | 424 | 187 | 164 | 73 | 159 | 144 | 121 |
| context by refitting the whole mixture (earlier form) | 316 | 147 | 122 | 47 | 135 | 98 | 83 |
| same, without thermal | 842 | 102 | 214 | 526 | 282 | 106 | 454 |

The thermal statistic is worth 162 errors, nearly all in the morning (283 against 138), where the bodies are warm
and the visible image is at its worst; at noon it is worth 5. The second-order vote is worth 102. The context is
worth 12. The last two lines are the instability that made us replace the refitted context by the plug-in update
(§4.6).

**Sensitivity to the conventions of §4.8.** The final operator makes 322 errors.

| variant | errors | AP missed | AT missed | false alarms | morning | noon | afternoon |
|---|---|---|---|---|---|---|---|
| k₀ = 15 | 355 | 163 | 156 | 36 | 155 | 110 | 90 |
| k₀ = 40 | 318 | 140 | 123 | 55 | 141 | 98 | 79 |
| last rank ≤ 100 | 320 | 147 | 128 | 45 | 138 | 98 | 84 |
| last rank ≤ 250 | 322 | 149 | 128 | 45 | 138 | 98 | 86 |
| tail fraction 0.2 | 321 | 150 | 128 | 43 | 137 | 99 | 85 |
| tail fraction 0.45 | 316 | 148 | 123 | 45 | 137 | 97 | 82 |
| EM start a = 0.2 | 322 | 150 | 127 | 45 | 138 | 99 | 85 |
| EM start a = 0.45 | 321 | 148 | 128 | 45 | 138 | 97 | 86 |
| EM start π = 0.01 | 318 | 149 | 124 | 45 | 138 | 98 | 82 |
| EM start π = 0.08 | 328 | 149 | 134 | 45 | 138 | 99 | 91 |
| 0.5 pseudo-mines | 322 | 150 | 127 | 45 | 139 | 97 | 86 |
| 6 pseudo-mines | 323 | 149 | 128 | 46 | 138 | 99 | 86 |
| link level −4 | 322 | 149 | 128 | 45 | 138 | 98 | 86 |
| link level 0 | 323 | 149 | 128 | 46 | 138 | 98 | 87 |
| context set L ≥ −1 | 322 | 150 | 126 | 46 | 138 | 98 | 86 |
| context set L ≥ 2 | 323 | 150 | 128 | 45 | 138 | 98 | 87 |
| ring half-width 0.5 px | 327 | 154 | 132 | 41 | 140 | 102 | 85 |
| ring half-width 1.25 px | 315 | 149 | 115 | 51 | 140 | 91 | 84 |
| derivative scale 0.7 px (both orders) | 324 | 158 | 122 | 44 | 135 | 105 | 84 |
| derivative scale 1.4 px (both orders) | 367 | 152 | 142 | 73 | 148 | 116 | 103 |
| three scales 0.7, 1, 1.4 px summed | 309 | 141 | 117 | 51 | 136 | 95 | 78 |
| thermal derivative scale 1 px | 319 | 148 | 124 | 47 | 137 | 101 | 81 |
| thermal derivative scale 3 px | 323 | 150 | 127 | 46 | 143 | 97 | 83 |
| weight cap 3 | 351 | 170 | 149 | 32 | 142 | 98 | 111 |
| weight cap 8 | 303 | 124 | 110 | 69 | 139 | 91 | 73 |
| quantiles of ℓ: 0.95, 0.995 | 319 | 148 | 128 | 43 | 135 | 98 | 86 |
| 250 peaks per band | 327 | 151 | 134 | 42 | 142 | 102 | 83 |
| threshold L ≥ −1 (diagnostic) | 312 | 130 | 96 | 86 | 142 | 91 | 79 |
| threshold L ≥ +1 (diagnostic) | 360 | 167 | 166 | 27 | 158 | 104 | 98 |

Twenty-one of the twenty-seven changes of convention move the result by at most 6 errors. The ones that move it more:
(i) **k₀ = 15** (+33): fewer than the number of mines a frame can show, so mines enter the fit of the background
tail, as Proposition 6 says they must not; k₀ = 40 does no harm. (ii) **The weight cap** (351 / 322 / 303 for
3 / 5 / 8 nats): a higher cap lets very strong rims count more; it finds 43 more mines and gives 24 more false
alarms. (iii) **The derivative scale** (324 / 322 / 367 for 0.7 / 1 / 1.4 px; 309 with the three summed) and the
ring half-width (327 / 322 / 315): the resolution of the visible image is the right scale and coarser is worse.
We did not move any constant to its best value in this table; with
the cap at 8 and three scales the dev count would be lower, and would be a count obtained by search.
The two diagnostic lines show the cost of moving the threshold: −10 errors at L ≥ −1, +38 at L ≥ +1.

### 5.5 Stress tests of the January → May shift (same scripts; transforms defined in `run_variant.py`)

The transforms are applied to the input images of all 217 frames; they test the invariances claimed in §4.1 and
the behaviour when a sensor degrades. They do not imitate May grass.

| input transform | errors | AP missed | AT missed | false alarms | morning | noon | afternoon |
|---|---|---|---|---|---|---|---|
| none (final operator) | 322 | 149 | 128 | 45 | 138 | 98 | 86 |
| thermal shown in grey, white = hot | 321 | 148 | 128 | 45 | 138 | 98 | 85 |
| thermal shown in grey, black = hot | 321 | 148 | 128 | 45 | 138 | 98 | 85 |
| thermal replaced by white noise | 470 | 148 | 291 | 31 | 290 | 90 | 90 |
| visible: channels permuted, mean shifted to green, contrast ×0.9 | 353 | 165 | 127 | 61 | 154 | 108 | 91 |
| visible: contrast halved | 323 | 150 | 128 | 45 | 141 | 97 | 85 |
| visible: gamma 0.6 | 334 | 158 | 117 | 59 | 130 | 108 | 96 |
| visible: Gaussian blur σ = 1 px | 369 | 164 | 145 | 60 | 146 | 122 | 101 |
| visible: JPEG quality 40 | 426 | 188 | 194 | 44 | 163 | 142 | 121 |
| visible: logarithm, log(1 + I/16) | 348 | 174 | 119 | 55 | 121 | 116 | 111 |

- **Thermal rendering and polarity** change nothing (321 against 322: one tie broken differently), as
  Proposition 2 says.
- **Thermal uninformative** (white noise): 470 errors, close to the visible statistic alone (483): the per-frame fit
  discounts a sensor that carries nothing (false alarms even fall, 31), and the loss is the morning mines that only
  the thermal image shows. This is the floor we expect in May if the thermal image there is useless.
- **Colours**: halving the contrast changes nothing (323); an affine recolouring towards green costs 31 errors,
  although Proposition 1 says it should cost none: the proposition holds before the 8-bit rounding and clipping, and
  this transform sends the darkest pixels below zero in two channels and the brightest above 255 in one; we
  attribute the loss to that clipping (half of it is in the morning frames, whose shadows are the darkest). A real green scene is not a clipped recolouring of a straw scene; the test shows the
  invariance is exact for the model and only approximate for 8-bit images that are clipped.
- **Gamma** 0.6: +12. **Logarithm**: +26 in all, but −17 in the morning: relative contrast helps the two-phase frames
  and hurts the others (§6.2 a, §7).
- **Loss of resolution**: a blur of one pixel costs 47 errors and a JPEG of quality 40 costs 104. The rim statistic
  lives on structures one or two pixels wide; if the May frames were softer or more compressed than the January ones
  the operator would lose small mines first.

## 6. The errors

All 322 errors are listed with the model's quantities in `work/tables/errors_final3.tsv` and shown in
`work/fig/errors3/` (24 tiles per sheet). A helper looked at every error tile of an earlier version of the
operator (285 misses, 43 false alarms: `work/tables/error_catalogue.md`); `work/scripts/catalogue_map.py 3`
(`work/tables/error_catalogue_final3.tsv`) carries those judgements over to the final operator's errors by position:
273 of its 277 misses and 42 of its 45 false alarms were catalogued; the final rule of §4.7 found 12 of the
catalogued misses, 10 of them "clear". I looked myself at all false alarms and at about 70 misses.

### 6.1 Misses by what the eye sees

| what is seen at the box | morning | noon | afternoon | all | AP | AT |
|---|---|---|---|---|---|---|
| clear: a distinct regular object | 70 | 31 | 23 | 124 | 51 | 73 |
| a dot (≤ 6 px across) | 1 | 48 | 29 | 78 | 66 | 12 |
| faint: tone of the ground, soft outline | 27 | 5 | 14 | 46 | 23 | 23 |
| cut by the frame border | 12 | 6 | 5 | 23 | 7 | 16 |
| nothing visible | 1 | 1 | 0 | 2 | 1 | 1 |
| not catalogued | 3 | 0 | 1 | 4 | 1 | 3 |

### 6.2 Why they are not found, class by class

**(a) Metal AT mine in the morning (50 of 99 missed; most of the "clear" morning AT misses).** A grey domed disc
with a specular highlight, lying in blue shadow. Its rim is a thin line; with the second-order vote its visible
evidence rose to u_V ≈ 5–6 nats, and its thermal evidence is u_Th ≈ 2.7 (63% of these mines are warmer than the
ground, weakly, §1): posterior log-odds between −1.1 and 0 for the examples examined (`work/tables/errors_final.tsv`,
M011, M015, M018, M022). *Cause in the image:* the frame's law of gradient energy
is dominated by the contrast between sunlit frosty straw and shadow; a rim lying in shadow has, physically, its
contrast multiplied by the low irradiance there, so its rank in the frame, and its weight w, are low. Model
assumption B1 treats the frame as one texture; the morning ground is two (sunlit and shadow). *Remedies tried:*
dividing the energy by its local mean (no gain: the mine's own edges enter the local mean); votes computed on the
logarithm of the image, i.e. relative contrast (morning errors 138 → 124, afternoon 86 → 99: no gain overall, §7).
*Remedy not built:* a law of gradient energy conditional on the local phase (sunlit or shadow), so that a rim is
ranked among the structures of its own phase. This is unfinished work (§10).

**(b) Dots (78; 66 AP).** At half-size under 4 px the target's evidence is that of the frame's strongest background
dot (§5.2); the thermal image shows nothing for 81% of noon AP metal and 53% of noon AP plastic (§1). Within the
two statistics nothing tells these targets from stones and straw tips. Whether something else in the images does
is open: the annotators boxed them, probably helped by knowing where the mines lie. We do not claim they are out of
reach; we claim the rim statistic cannot reach them (§4.3) and that colour contrast, which does respond to them,
responds as much to stones (§7).

**(c) Faint objects (46).** Beige squares the tone of dry grass with a hot thermal blob in the morning (the helper
lists 14, e.g. M072–M085 in its numbering), dark objects in shadow, ring outlines in soil. Here the thermal evidence
exists (u_Th ≈ 8–10 nats) but the visible rim evidence is near zero, and the mixture of §4.5 charges ln a_V ≈ −2
nats to a mine that shows nothing in one sensor: these candidates end at L between −0.6 and 0
(`work/tables/errors_final3.tsv`, e.g. M049, M051, M072). The model says "the contrast can be zero" (M3) for a
frame, through a_k, but not for one mine among others; the zero-inflated mixture of §7 says it for one mine, and
finds 10 more AT mines for 3 more false alarms. A hot blob alone is also what a sunlit tuft gives.

**(d) Squares and rectangles (within "clear" and "faint": about 20 squares, 12–18 small rectangles).** The ring
follows a square on four short arcs only. A square-rim statistic was built (§7): 361 errors against 322; it finds straight
grass edges more than squares.

**(e) Frame border (23).** The ring is cut; the reflecting boundary restores it only when the centre is on the
border. *Remedy not built:* average over the visible part of the ring with the variance correction
√(visible/whole).

**(f) Two close mines** no longer merge (§4.7).

### 6.3 False alarms (45)

| what is seen | count | examples (ids of `error_catalogue.md`) |
|---|---|---|
| looks like a mine, no box | 14 | F000/F018/F020 (the same green disc with a thermal ring in three frames), F021, F036, F041 |
| thermal spot, nothing visible | 8 | noon frames |
| dark hole with a hot spot | 6 | F030–F033: the same hole in four consecutive frames |
| pale stone | 5 | F023–F025: the same stone in three frames |
| grass tuft | 3 | large candidates, r = 23 px |
| bare soil | 2 | |
| frame border | 2 | one is a mine cut by the border, unboxed |
| other | 2 | F006/F007: a warm body and equipment at the frame edge (f0043) |
| not catalogued (new with the final rules) | 3 | `work/fig/errors3/fa_*.png` |

The 14 "mine without a box" answers are, as far as the two images tell, right answers that the targets count as
errors: they are regular discs with a thermal ring or crescent, most of them in the morning frames. Nothing in the images separates them from boxed mines, so these errors are out of reach of any
operator that finds the boxed ones — unless it learns the annotators' habits. The hole and the stone are real
compact objects (the literature names rocks and holes as the classical thermal false alarms): the hole has a dark
round outline *and* a hot spot, i.e. it satisfies M1 and M3. A model that separates it needs something a hole lacks
— a top surface — which we do not measure.

## 7. Built, measured, not adopted

Each line: the idea, why the model suggested it, the measurement (errors on the dev frames at the model threshold
unless said otherwise), the script.

| idea | why | result | where |
|---|---|---|---|
| colour contrast of an isolated object as a third evidence | mines are colour anomalies | misses 221, false alarms 589 (810); with a third "natural object" population in the mixture: 811 | runs `v5_ci_A,CI`, `v5_ci3_o0` |
| same, in union with the rim (Bonferroni) | either evidence suffices | 534 | run `v5_ci_A\|CI` |
| square rims (4 orientations; 6 at an earlier stage) | square mines | 361 (final operator 322): 28 more AT and 13 more AP missed; time ×2.5. (6 orientations: 368 against 316 at that stage.) It finds straight grass edges | `variants.tsv`: `square4`; `variants_r1c_emcontext.tsv`: `square6` |
| thermal translation by cross-correlation of the two statistics | registration residual of 3–7 px | 320 (final operator 322): 8 fewer AT missed, 6 more false alarms | `variants.tsv`: `shift10` |
| local normalisation of gradient energy | shadow phase | 472 (σ = 8), 423 (σ = 16) against 422 at that stage | runs `v5_local8`, `v5_local16` |
| signed, colour-consistent radial derivative | polarity is constant around a rim | separates fewer targets than the unsigned form (72% vs 77%) | `work/lib/feat5.py` |
| evidence taken at the best band of each sensor | the thermal object is larger than the visible one | 490 against 450 at that stage | runs `v5_d3_x1`, `v5_d3_x0` |
| closure (weakest quadrant of the ring) | a rim is closed | separates fewer targets (61–66% vs 69%) | `work/lib/feat3.py` |
| line vote also in the thermal field | thermal rims | 337 against 328 at that stage | `variants_explore.tsv`: `line_vt` |
| second-order scale 0.7 px, or weight 2, or three scales | — | 310, 305, 315 against 328: not adopted, would be a search (§4.8) | `variants_explore.tsv` |
| votes from the logarithm of the image, alone or added to the linear ones | relative contrast in shadow (§6.2 a) | 354 alone, 324 added (base 322): morning 138 → 124–125, afternoon 86 → 99–110 | `variants.tsv`: `exp_logonly`, `exp_logvote` (`work/exp/model_exp.py`) |
| zero-inflated mixture: a mine shows in sensor k with probability q_k, else looks like background there | M3 says the contrast can be zero for a given mine, not only for a whole frame | 312 (base 322): AT misses −10, false alarms +3. Not adopted in this round: the gain is of the size of the conventions' spread (§5.4), and it lowers the price of a one-sensor answer, which is what the May clutter may offer; to be decided with stress tests | `variants.tsv`: `exp_zi` (`work/exp/model_exp.py`) |

## 8. What to expect in May, and why

We have no May frame. What the design guarantees, and what it does not:

1. **Colour of the ground.** By Proposition 1 the visible statistic does not see the change of the mean colour or
   of the colour covariance: green grass instead of straw changes V only through the *geometry* of the texture.
2. **Thermal rendering, gain, polarity, sign of the contrast.** By Proposition 2 and the two-sided contrast, none
   matters. If the thermal frame is grey the scalar is its grey level.
3. **Usefulness of the thermal image.** Not assumed: a_Th is fitted in every frame. If the May thermal image is
   uninformative (the literature reports May noon as the worst thermal condition) the fit gives a_Th → 1 and the
   operator becomes the visible operator with a slightly diluted prior; §5.5 measures this with the thermal image
   replaced by noise. If it is more informative than in January (cool transpiring grass, hot mines), it is used.
4. **Strength of the background.** Every evidence is a rank or a tail probability in the frame; a smoother or a
   rougher canopy changes the laws, and the laws are re-estimated.
5. **What can go wrong.** (i) Bare-soil patches hot at noon: large thermal blobs; they have no visible rim, but a
   round patch with a sharp border would be answered, as the hole is in January. (ii) Taller grass covering part of
   a rim: the ring mean falls in proportion to the hidden arc; small mines go first. (iii) More, or other, compact
   objects (flowers, stones freed from thatch): each is a candidate for the false alarms of §6.3. (iv) A second
   texture phase (sun flecks, shadows of tall grass) would reproduce the morning failure (a). (v) If frames hold
   more than 21 mines the rank 25 is no longer safe; nothing in `PROBLEM.md` suggests it.
6. **A number.** The dev error rate is 322/1,763 = 18% of the targets. We expect May to be worse for small mines
   and do not claim a figure.

## 9. Where each number comes from

| item | script | output |
|---|---|---|
| evaluation rules | `work/lib/evalmines.py` | — |
| final run, per-frame lines | `work/scripts/run_op.py operators/final final_r1d` | `work/runs/final_r1d/summary.txt`, `pred.npz` |
| threshold sweep (diagnostic) | `work/scripts/sweep.py final_r1d` | `work/tables/final_r1d_sweep.txt` |
| data facts of §1 (counts, sizes, spacing, rendering) | `work/scripts/data_facts.py` | `work/tables/data_facts.txt` |
| recall by class, session, size; evidence by size | `work/scripts/recall_tables.py 3` (inputs from `work/scripts/error_table.py 9 3`) | `work/tables/recall_tables3.txt` |
| calibration tables | `work/scripts/calibration.py 3` | `work/tables/calibration3.txt` |
| thermal appearance of targets | `work/scripts/thermal_signs.py` | `work/tables/thermal_signs.txt` |
| registration residual | `work/scripts/reg_offset.py` | `work/tables/reg_offset.txt` |
| ablations, sensitivity, stress | `work/scripts/batch_variants.sh` → `run_variant.py`; `work/scripts/variants_md.py` | `work/tables/variants.tsv`, `reports/variants_tables.md` |
| variants explored before freezing | `run_variant.py` | `work/tables/variants_explore.tsv`, `variants_partial_r1c.tsv` |
| error list, sheets, catalogue | `work/scripts/error_table.py 9 3`, helper agent, `work/scripts/catalogue_map.py 3` | `work/tables/errors_final3.tsv`, `work/fig/errors3/`, `work/tables/error_catalogue.md`, `error_catalogue_final3.tsv`, `error_catalogue_final_counts3.txt` |
| check of Proposition 5 | `work/scripts/ring_check.py` | `work/tables/ring_check.txt` |
| time, memory, degenerate inputs | `work/scripts/time_mem.py` | `work/tables/time_mem.txt` |
| mine-free composites | `work/scripts/minefree.py` | `work/tables/minefree.txt` |
| refuted "smooth interior" | `work/scripts/angres_test.py` | printed; `work/angres_test.pkl` |
| figures | `work/scripts/fig_pipeline.py` | `reports/fig/pipeline_f0019.png`, `_f0141.png`, `_f0206.png` |

**Where the ideas came from.** Tail probabilities under the image's own background law and "number of false
alarms": the a-contrario school (Desolneux, Moisan, Morel). Whitening against the frame's covariance: the RX anomaly
detector (Reed, Yu). Colour structure tensor: Di Zenzo; Förstner; Bigün. Lines from the Hessian: Lindeberg; Steger.
Radial alignment on rings: Hough-type circle statistics, here in harmonic form so that one FFT per radius serves all
centres. Peaks over threshold: Pickands; Balkema and de Haan; Rényi for the spacings. Alternatives p ~ Beta(a,1):
Lehmann. EM: Dempster, Laird, Rubin. The mixture replaced sums of evidences after the sums failed (HISTORY 8–9);
the bands after seeing that the clutter beating a 12 px mine was 2–5 px wide; the second-order vote after looking
at one missed mine in whitened colour; the object rule after 12 found mines were lost by chaining; the rank 25 from
the number of mines in the field. The physics of §1 and the camera facts are from the literature review
(`work/literature.md`). That review recognised, from published text alone, the data set these frames probably come
from; no copy of it, no page hosting it, and no annotation outside `data/` was opened.

## 10. Unfinished work, in order of expected gain

1. **Two-phase background (morning metal AT mines, ~50 targets; shadows in May).** Rank rim contrast within the
   local phase. The logarithm of the image, a blunt version of this, helps the morning and hurts the afternoon (§7).
2. **Border mines (23).** Partial-ring statistic with variance correction.
3. **Non-circular rims (≈ 35).** The square statistic failed on straight grass edges; a rim statistic that requires
   the four sides jointly (weakest side, as the closure test did for arcs) is the next form to try.
4. **Dots (78).** Needs a property that a mine dot has and a stone has not; in single frames we know none. Across
   frames of a flight the mines persist at fixed ground positions and their layout is regular, but the operator is
   given one frame.
5. **Thermal scalar.** With the true palette the thermal contrast would be linear in the camera value; with the
   present scalar it is only monotone. The gain is bounded by the ablation "thermal off" (§5.4).
6. **Dependence in the far tail (B3)** and the conservative evidences (§5.3) could be modelled; the reliability table
   says the loss is small.
7. **One-sensor mines.** The zero-inflated mixture (§7) is the model's own statement M3 made exact; it awaits the
   stress tests that would show what it does when one sensor offers clutter only.
