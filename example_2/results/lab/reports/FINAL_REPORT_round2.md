# A transparent operator for surface-laid mines in paired visible / thermal drone frames

Round 2 report. Operator: `operators/final/` (`operator.py`, `model.py`; self-contained, numpy and scipy only).
Rebuttal with the twelve commitments this round had to build: `reports/RESPONSE_1.md`. Round-1 report:
`reports/FINAL_REPORT_round1.md`; round-1 operator: `operators/round1/`. History: `reports/HISTORY.md`. Every number
comes from a script named beside it or in §10; all are measured on the 217 January frames we were given (1,763
boxes: 399 AP, 1,364 AT). No May frame was seen.

## 0. Summary

**The model.** In every frame the ground is a texture whose statistics are estimated from the frame itself. A
mine is a compact object bounded by a closed regular rim: in the visible image the rim is an edge or thin line,
strong for that frame, whose normal points along the radius; in the thermal image the body differs from its
surround, with either sign, or not at all. Each fact is measured as a tail probability under the law of the
frame's own candidates. The candidates are a mixture of background and mines; a mine may be silent in a sensor;
the number of mines in view is small. Mines were laid in a regular pattern, so the distance from a mine to the
nearest other mine, in units of the frame's own spacing, has a narrow law. The operator answers the objects whose
posterior probability of being a mine is at least ½.

**The operator.** (1) Whitened colours; a thermal scalar. (2) An orientation field weighted by the surprise of
its energy; its radial alignment on rings of 13 radii (statistic V); the same on the thermal scalar plus a
disc-against-annulus contrast (Th). (3) Candidates: local maxima of each statistic in four bands of radii.
(4) For each list of peaks, a law that states what the list can certify. (5) Each candidate's evidence calibrated
on the candidates of its band. (6) A zero-inflated two-population mixture with priors, fitted per frame.
(7) Overlapping candidates merged into objects. (8) The spacing evidence; threshold at posterior ½. Steps 4–8
are new in this round.

**Result on the dev frames.** **91 of 399 AP mines missed, 62 of 1,364 AT mines missed, 138 answers on no box**
(round 1: 149 / 128 / 45). Of the 138, the layout of the field that referee P reconstructed places 62 on a
physical mine that has no box in that frame and 65 on no mine. No frame is left unanswered (five in round 1).
Along the threshold the equal-cost count is lowest at 282 (log-odds +0.5) and is 291 at the model's threshold
(§6.2); at the number of answers on no box of round 1 the gain is small (141 / 109 missed against 149 / 128). The
posterior is calibrated against physical mines (0.50 → 56% mines, 0.69 → 77%, 0.88 → 89%; §6.3), not against
boxes. With every dev-estimated parameter estimated on two sessions and applied to the third: 103 / 70 / 127
(§6.5). Time 5 s per frame, memory 0.34 GB.

**What the round found.** Every commitment was built and measured (§7). Two changed the operator: the rebuilt
mixture (C1) and the spacing law (C5); two are instruments (the tests, C2; the layouts, C11). Seven were built,
measured and not adopted, each with its numbers: a thermal statistic in ten variants (C3), registration (C4), a size law from the frame's scale (C6), the
ring likelihood ratio (C7, refuted), the two-phase frame and the dome (C8), a free closed outline (C9), other
colour coordinates (C10). A recurring result: changes that improve the sensors alone (by 13 to 34 errors) stop
paying once the spacing law is in, because the pattern already finds the same mines. Writing the proofs exposed
three errors of our own in the new mixture (§7, C1 f); correcting the last one made the posterior true for mines
and *raised* the count against boxes by 16.

**What is not solved** (§8, §11). Mines smaller than about 4 px of half-size, whose evidence equals that of the
strongest clutter; the metal AT mine of the frosty frames (27 of 50 views missed, 40 in round 1); the cold metal
body at noon, which our thermal statistic still cannot read (cause shown, three remedies built, none good enough);
mines cut by the border and non-circular bodies; a thermal rendering other than January's (AT misses triple under
a rank rendering); six never-boxed objects that sit where the pattern expects a mine; and an object unlike January
clutter, which gets the highest confidence the operator gives.

## 1. What the referees found, and what changed

The round-1 report contained errors of fact and of reasoning that four referees documented; the rebuttal
(`reports/RESPONSE_1.md`) conceded them and made twelve commitments (C1–C12). All twelve were built and measured;
§7 gives each measurement and each decision. The claims withdrawn, in one place:

1. *The fit could fail silently.* In five frames (f0164, f0191, f0192, f0195, f0196) the mixture ended at a = 1,
   every candidate had the same posterior and the operator answered nothing (M §1, E §1). Recall was 0.73 in frames
   with 1–3 boxes. The mixture is rebuilt (§4.7); the fixed point is gone (Proposition 8).
2. *A flat thermal image produced scores of 4.6 × 10⁶* (E §4). A list whose tail is tied now certifies nothing (§4.5).
3. *"k₀ = 25 is derived"* is withdrawn; the constant is gone (§4.5).
4. *"The reliability table shows that the model produces the answer"* is withdrawn (M §2.5): the background
   evidences were not Exp(1) on the fitted population, and the table showed opposite errors cancelling. §4.6 makes
   the law hold by construction on that population; §6.3 measures what remains.
5. *The grey-rendering stress test tested nothing* (M §3.1). §6.4 uses four re-renderings of the thermal frames built
   without our scalar. "Rendering does not matter" is false for our statistic.
6. *The answers on the afternoon "hole" had no visible evidence* (M §5.2): we had described a rim the model had
   not found.
7. *Proposition 1 was overstated as a guarantee about May* (S §2.3); see §4.1.
8. *"Out of reach"* for the small mines and "mines without a box" was asserted, not shown (E §2, §3; P §1.3). §8
   now accounts every error against the physical mines of the field.
9. *The spatial context pointed the wrong way* (M §6.2, S §2.1, P §1.2). Replaced by the spacing law (§4.9).
10. *"The thermal image shows nothing for 81% of noon AP metal mines"* described our statistic, not the image
    (S §2.2, P §1.1, E §2): the cold disc is plain to the eye. We built four remedies (§7, C3); none is adopted,
    and the error stands as unfinished work with its evidence (§8, §11).

Smaller corrections, all accepted (`reports/RESPONSE_1.md` §1): three renderings of the palette in January, not
two; the nearest neighbour of a box is "never less than 1.4 AT sizes" at the first percentile only (minimum 0.81);
the remark that our frames contradict the published account of January noon is withdrawn; σ_t = 2 px is the
native sample spacing, not a measured blur; up to 4.6 s per frame in the organiser's run; non-circular bodies
carry 58–85 misses, not "about 35" (P §1.1); the morning misses of plastic AT mines are dark discs in shadow,
not only "beige squares" (E §6); the line vote, the object rule and the plug-in context were kept because of
their dev count (E §7).

## 2. The images and the targets

**Sessions.** f0001–f0075 morning, f0076–f0158 noon, f0159–f0217 afternoon; each mixes heights. The frames of a
session show the same mines again and again. Referee P registered the frames of each session to one another from
the boxes and obtained the layout of the physical mines: 24 / 21 / 21 sites; we rebuilt it
(`work/r2/layout/`, 185 of 217 frames registered) and use it **as an instrument of analysis only, never in the
operator**. It shows that a registered frame has 13.5 mine sites in view on average (at most 24) and 8.1 boxes: **842
times a physical mine is in view without a box**. The targets are therefore the boxes, not the mines, and every
count of "answers on no box" below is split with the layout.

**Scale.** The AT box size runs from 7 to 59 px across frames; AP boxes are 0.25–0.7 of the AT size. Height is not
given. The operator covers all radii from 2 to 29 px in every frame.

**The visible image.** Resolution about one pixel. Straw and dormant grass; the morning frames are frosty, with
long blue shadows between sunlit tufts (two phases of very different brightness; the blue chromaticity is bimodal
in all 75 morning frames and in no other, S §2.3). Mines are discs (most), squares and small rectangles, in white,
sand, olive, grey-green; at 15–20 m an AT mine is a disc of 11–15 px with a rim one or two pixels wide and an AP
mine is a dot.

**The thermal image.** A display: a per-frame gain and a palette, in three renderings in January; native
resolution half that of the frame; registered to the visible image within a few pixels (median offset 3.2 px on
strong targets in round 1; 4.1 px against the boxes, `work/r2/tables/th2_shift_oracle.txt`). The body of a mine is
warmer than the frosty ground in the morning (plastic AT: 96% warmer), near crossover at noon (metal bodies read
*cold*, as a surface reflecting the sky), weakly warm in the afternoon. No sign and no magnitude holds across
sessions.

**The targets.** 1,763 boxes: 1,180 AT plastic, 184 AT metal, 276 AP plastic, 123 AP metal; 93 touch the frame
border. Boxes are a few pixels loose.

## 3. The model

*Background.*
- B1. The ground of a frame is a texture whose statistics can be estimated from the frame, because mines cover a
  small part of it.
- B2. The texture is isotropic at the scale of a ring.
- B3. On background, what the two sensors show at a place is independent beyond their marginal laws. (§6.3: the
  joint tail is at or below the product of the margins, except for five candidates in 217 frames.)
- B4. Background objects fall anywhere in the frame.

*Mines.*
- M1 (rim). A mine is bounded by a closed regular rim; across it the visible image changes, as an edge or as a thin
  line, in the direction of the radius.
- M2 (strong for the frame). The rim is among the stronger structures of the frame; how strong is estimated.
- M3 (thermal). The body differs from its surround in apparent temperature, with either sign, by an amount that can
  be nil: a mine may be silent in a sensor.
- M4 (size). Radii between 2 and 29 px; the mines of a frame share a height.
- M5 (pattern). Two mines do not overlap, and mines were laid in a regular pattern: the distance from a mine to the
  nearest other mine, in units of the frame's own spacing, has a narrow law.
- M6 (evidence). Under the background law, the tail probability p of a mine's statistic is small: p ~ Beta(a, 1),
  a < 1 (a Lehmann alternative), when the mine shows.

*What we believed and the data refuted* (rounds 1 and 2): "a mine top is smoother than grass"; "a mine is a
compact colour anomaly" (so are stones and holes); "evidences of several visible cues can be added"; "one rank
separates mines from background in a list of peaks"; "objects, not candidates, should be the unit of the fit"
(§7 C1); "a freer outline will find the squares and the mines cut by the border" (C9); "the ring likelihood ratio
under our own assumptions must beat the ring mean" (C7).

## 4. The operator, step by step

For each step: what is computed, what it is under the model, and its constants (all in `PARAMS` of
`operators/final/model.py`; origins in §5). Steps 1–3 are those of round 1, with the corrections the referees
obtained; steps 4–8 are new. Notation: frame Ω of 512×640 pixels; radii r_k = 2·1.25^k, k = 0..12 (2 to 29.1 px);
bands of radii b = 0..3 = indices {0,1,2}, {3,4,5}, {6,7,8}, {9..12}; evidences are in nats.

### 4.1 Colour coordinates; thermal scalar

**Step.** Y = (I − μ)W with μ, C the mean and covariance of the frame's colours and W = UΛ^{−1/2} (C = UΛUᵀ).
τ = mean of the channels if the thermal display is grey, else τ = R + G + B·clip((G − 160)/60, 0, 1).

**Proposition 1 (colour).** If I′ = IM + c with M invertible, then Y′ = YQ with Q orthogonal, and the quantities
of §4.2 (which depend on Y through Σ_c ∇Y_c∇Y_cᵀ and Σ_c H_c²) are unchanged. *Proof.* C′ = MᵀCM; Q = W⁻¹MW′
satisfies QᵀQ = W′ᵀC′W′ = I. ∎

What this is and is not (referee M §8, S §2.3). The whitening is the metric of the frame's colour clutter: a rim
that differs from the ground along the frame's weakest colour direction counts as much as one along its strongest.
The invariance is a by-product, it is larger than the nuisance (gains and an offset), and it says nothing about the
season: May recolours the ground and leaves the mine, so which bodies are camouflaged will change. Measured in
round 2 (C10, §7): per-channel centring and scaling in place of the full matrix costs 122 errors; flooring the
eigenvalues at the pixel-noise variance changes no answer (the floor never binds).

**Thermal scalar.** The display is palette(G_f(T)) with G_f increasing. τ is increasing along the palette
black–purple–red–yellow–white, but its slope along the palette varies by a factor of about 7 (0.35 to 2.33 of its mean;
`work/r2/tables/th2_palette_check.txt`; M and S measured the same), so a hot excursion counts several times a cold one. **Proposition 2
of round 1 holds only for affine changes of τ itself** (gain, offset, polarity); it does not cover a change of
rendering. The measured consequence is in §6.4, and what we built to remove it in §7 (C3).

### 4.2 Orientation field and surprise weights

**Step (visible; σ = 1 px).** With Gaussian derivatives of the three channels of Y: J = Σ_c ∇Y_c∇Y_cᵀ (first
order) and S = Σ_c H_c² (second order). For T ∈ {J, S}: the orientation θ_T of its principal axis, its energy
e_T = trace T and the weight w_T = min(−ln(1 − F_T(e_T)), 5), F_T the empirical distribution function of e_T over
the frame. The field is **t** = w_J(cos 2θ_J, sin 2θ_J) + w_S(cos 2θ_S, sin 2θ_S). **Thermal (σ = 2 px):** the same
with the single channel τ, first order only.

**Proposition 3.** If e has a continuous law F over the frame, w = −ln(1 − F(e)) is Exp(1) there. So w is the
surprise of the local contrast *in this frame*. The cap at 5 nats (the top 0.7% of the frame) is a Winsorisation
and a convention.

**Proposition 4.** (i) On a straight edge or line with normal n, both J and S have principal axis n. (ii) For a
radial profile Y_c = f_c(ρ): the first-order axis is the radius wherever some f_c′ ≠ 0; the second-order axis is
the radius where Σ f_c″² > Σ (f_c′/ρ)². (iii) For an unresolved dot f = A exp(−ρ²/2s²) the second-order axis is the
radius for ρ > √2·s. *Proof.* Differentiation in polar coordinates; for (iii), |f″| > |f′/ρ| iff |ρ²/s² − 1| > 1. ∎

Both orders are needed because a rim wider than about 2σ is an edge and a narrower one is a line (zero gradient on
its axis). By (iii) the rings of the smallest radii respond to *any* compact dot: **below about 6 px the statistic
tests "a compact strong dot", not "a circle"** (M §4.3), and the report no longer presents circularity as what
separates a small mine from a stone.

### 4.3 Ring statistic V and thermal statistic Th

**Step.** A(x, r) = mean over the ring | |y − x| − r | ≤ h of **t**(y)·(cos 2φ, sin 2φ), φ the polar angle of
y − x (h = 0.75 px; by FFT with a reflected border). Thermal: A_τ likewise (h = max(1, 0.15 r)) and
K(x, r) = |mean of τ on the disc of radius r − mean on the annulus 1.3r..2r|. Each field Z(·, r) is passed through
ℓ_r(z) = −ln P̂_r(Z ≥ z) (empirical to the 0.90 quantile, exponential beyond with the rate given by the 0.90 and
0.99 quantiles). **V = ℓ_r(A)**, **Th = ℓ_r(K) + ℓ_r(A_τ)**.

**Proposition 5.** (i) If orientation is uniform and independent of position on the ring (isotropic texture),
E[A] = 0. (ii) On a ring that follows a rim satisfying Proposition 4, A is the mean weight of the rim, w̄_J + w̄_S.

So a mine's response is its mean rim surprise, whatever the frame's contrast. Measured
(`work/tables/ring_check.txt`): on background the median of A is 0.00 at every radius and its robust spread falls
from 0.39 (r ≤ 6 px) to 0.20 (29 px); at the targets the median of A is 2.5–3.8. The variance bound of round 1 is
withdrawn as uninformative: the effective number of samples is not πr (M §11), and the ring means of the two
orders are correlated over the frame (0.4–0.55 from 3.9 px up, measured for C7). The size limit stands as a measurement: small rings have twice the background spread and a frame offers
about 100 times more places for a 3 px ring than for a 29 px one.

ℓ_r only makes radii commensurable before maxima over radii are taken; it is not used as a probability.

*What V is not* (C7). We committed to derive V as a likelihood ratio; the derived form is much worse than A on the
dev frames (§7). V is a *chosen* robust score (bounded influence of any pixel, mean over the ring), supported by
Propositions 4–5 and by measurement, not derived as optimal.

### 4.4 Candidates and their readings

**Step.** For each statistic Z ∈ {V, Th} and band b: M_b(x) = max of Z(x, r) over the radii of b. *Peaks*: local
maxima of M_b (5×5), strongest first, dropping any peak inside the disc of a stronger one, at most 400 per
statistic and band. **Candidates** are all peaks of both statistics in all bands (about 3,000 per frame); each has
a position, a radius and the band of its radius. A candidate *reads* each statistic in its own band: its own value
for the statistic it is a peak of, and for the other the maximum of M_b within r_b/3 pixels (r_b the middle radius
of the band): the two images are registered to a few pixels only (§2).

### 4.5 What a list of peaks certifies (level 1)

Fix a statistic and a band; let x_(1) ≥ … ≥ x_(n) be its peak values in the frame.

**Model T.** The background peaks above a level t have excesses that are independent exponential variables of
unknown scale θ. (Gumbel-domain argument of round 1; the check is the table of §6.3.) Mines, if any, are among the
largest values.

**Step.** m = ⌈max(40, 0.3 n)⌉ − 1 and t = x_(m+1): the tail is the top 30% of the list. Let e_(1) ≤ … ≤ e_(m) be
the excesses over t, and r = ⌈0.7 m⌉. The scale is estimated with the m − r largest excesses censored:
S = Σ_{i≤r} e_(i) + (m − r) e_(r), θ̂ = S/r. The evidence of a value x is

  u(x) = −ln(#{j : x_(j) ≥ x}/n) for x ≤ t;  u(x) = −ln(m/n) + r·ln(1 + (x − t)/S) for x > t,

and u = 0 for x below every value of the list. A list with fewer than 5 values, or whose tail values are tied
(fewer than max(5, 0.2m) distinct values), gives u = 0 for every candidate: it certifies nothing.

**Proposition 6.** Under model T: (i) θ̂ is the maximum-likelihood estimator of θ under type-II censoring, and
2S/θ ~ χ²_{2r}, whatever the m − r largest excesses are; in particular θ̂ does not depend on the values of up to
m − r mines. (ii) With the prior dθ/θ, the predictive probability that a new background excess is larger than e is
(1 + e/S)^{−r}; hence u above is −ln of the predictive tail probability of a background peak. (iii) u(x) ≤
(x − t)/θ̂ − ln(m/n), with near equality for x − t ≪ S; for large x it grows as r·ln x.
*Proof.* (i) The likelihood of the r smallest of m exponential excesses with the others censored at e_(r) is
θ^{−r} exp(−S/θ); S is the total time on test, a sum of r independent Exp(θ) spacings (Epstein and Sobel, 1953).
(ii) The posterior of λ = 1/θ is Gamma(r, S), and ∫ e^{−λe} Gamma(λ; r, S) dλ = (S/(S + e))^r. (iii) ln(1 + z) ≤ z. ∎

What this replaces, and why. Round 1 anchored the tail at rank k₀ = 25, "derived" from premises that were false
(M §2.1, E §5). Here no rank is special: the law uses the 30% of the list that is the tail and ignores the values
of its largest 30%, so up to 0.3 m ≥ 12 mines in one list (36 for a full list) cannot move it; and by (iii) a far
excess is not extrapolated as if θ were known. How the numbers 30%, 40, 70% were arrived at is told in §7 (C1 d).
Measured stability (`work/r2/pipe/resample_u.py`): when the list is resampled, the evidence of a fixed
value has a standard deviation of 0.22 / 0.46 / 0.73 / 1.14 nats at u = 3 / 5 / 8 / 12, against 0.23 / 0.62 / 1.40 / 2.48
with the round-1 law.

### 4.6 The evidence of a candidate (level 2)

The mixture of §4.7 is fitted on the candidates of a band, and a candidate's reading of the *other* statistic is
not a draw from that statistic's list of peaks: many such readings lie below every value of the list (39% of the
candidates have u = 0 for the visible sensor, 35% for the thermal one), and the rest are stochastically smaller than
peaks. Round 1 ignored this (M §2.5: the background evidences were not
Exp(1) on the population the mixture was fitted on, and removing that one error moved the triple by a hundred).

**Step.** For each sensor g (visible: {V}; thermal: {Th}) and band b, with N_b candidates and s_i the level-1
evidence of candidate i (the largest over the statistics of the sensor, if it has several): v_i = 0 if s_i = 0;
v_i = −ln(rank of s_i among the band's candidates / N_b) if 0 < s_i < s_ref; v_i = s_i − ln c if s_i ≥ s_ref,
with c = #{s ≥ s_ref}/(N_b e^{−s_ref}) and s_ref = 2.

**Proposition 7.** For every t between u_min = −ln(1 − p₀) and s_ref − ln c, where p₀ is the share of the band's
candidates with s = 0, the share of the band's candidates with v ≥ t is e^{−t}. Above, v has the shape of the
level-1 law, continued without a jump. *Proof.* By construction of the ranks; at s_ref both branches give
−ln(#{s ≥ s_ref}/N_b). ∎

So on the population that is fitted, the evidence of a sensor is: an atom at 0 of mass p₀, and beyond u_min an
Exp(1) variable, *for the mixed population*. Since mines are a few percent of the candidates, this is the
background law up to the mines' share of each tail, which makes v smaller than the true background surprise
(conservative); the size of that bias is measured in §6.3.

### 4.7 The mixture of background and mines

**Sampling unit** (M's open point). The unit is the candidate. A mine gives several candidates (peaks of both
statistics, in neighbouring bands: 3.4 on average, `work/r2/pipe/cbar.py`), often carrying the same pair of
evidences, so candidates are not independent. The fit is therefore a composite likelihood (a product of
one-candidate margins; Lindsay 1988, Varin et al. 2011): if the margins are right the estimates of the parameters
are consistent, but the fit knows nothing of the dependence, and every count the model makes is a count of candidates.
We built the alternative first, objects merged before the fit with one pooled evidence each, in six variants; all
ranked worse (§7, C1), because pooling over the members of an object mixes readings taken at different places and
bands. The consequences of the choice are stated where they bite: the prior on the number of mines (below) and
the posterior of an object (§4.8).

**Model.** Candidate i of band b has evidences v_i = (v_i1, v_i2) (visible, thermal).
- *Background* (probability 1 − π_i): the sensors are independent; v_g = 0 with probability p₀_gb, otherwise
  v_g − u_min,gb ~ Exp(1).
- *Mine* (probability π_i): independently in each sensor, the mine *shows* with probability q_gb and then
  v_g − u_min,gb ~ Exp(a_g) with a_g ≤ 1; otherwise it is *silent* there and v_g has the background law.
- The likelihood ratio of a candidate is LR_i = Π_g [(1 − q_gb) + q_gb a_g exp((1 − a_g)(v_ig − u_min) + u_min)·1{v_ig > 0}].
- π_i = λ s_b / N_b: λ is the expected number of mine candidates in the frame and s_b the share of band b.
- Constraints: q of the visible sensor is common to the bands; q of the thermal sensor is non-decreasing with the
  band (a larger body is at least as likely to show at the thermal camera's resolution; S §3).
- Priors: a_g ~ Gamma(α_g, β_g) and q_g ~ Beta, both estimated across the dev frames (§5); λ ~ Gamma(5.39,
  0.399/3.4); (s_b) ~ Dirichlet(1.25).

Why this form. *Rate a < 1*: the Lehmann alternative of round 1. *Zero inflation*: M §5.1 measured that the
thermal evidence of 25% of the targets is exactly 0; a mine that does not show in a sensor is a fact of the scene
(thermal crossover; a body the colour of the ground), not a weak draw from the mines' law. *Normalisation* and
*the prior of λ in candidates*: our first version had both wrong (§7, C1 f). The number of mine sites in view has
mean 13.5 and standard deviation 5.8 over the registered dev frames (`work/r2/tables/mines_in_view.txt`), and the
model counts candidates, 3.4 per mine.

**Step.** Maximum a posteriori by EM. E-step: ρ_i = π_i LR_i/(1 − π_i + π_i LR_i) and, for each sensor,
τ_ig = P(shows | mine, v_ig). M-step, with w_ig = ρ_i τ_ig and e_ig = v_ig − u_min:

  a_g = (Σ_i w_ig + α_g − 1)/(Σ_i w_ig e_ig + β_g) (clipped to [0.001, 1]);
  q_gb = (Σ_{i∈b} w_ig + α′ − 1)/(Σ_{i∈b} ρ_i + α′ + β′ − 2), pooled over bands for the visible sensor and made
  non-decreasing in b by weighted isotonic regression for the thermal one;
  λ = (R + 5.39 − 1)/(1 + 0.399/3.4), s_b = (R_b + 0.25)/(R + 1), with R_b = Σ_{i∈b} ρ_i, R = Σ_b R_b.

Iterated until no ρ_i changes by more than 10⁻⁴ (at most 300 iterations), from two starts (a = 0.3, q = 0.8,
π = 0.01; and a = 0.9, q = 0.5, π = 0.001); the fit with the larger objective (log-likelihood plus log priors) is
kept. The posterior log-odds of a candidate is L_i = ln(π_i/(1 − π_i)) + ln LR_i.

**Proposition 8 (the M-step and its fixed points).** (i) Each update maximises the expected complete-data log
posterior in its parameter (for λ with the Poisson approximation of the binomial number of mine candidates; for
the thermal q under the order constraint, by the theorem that the order-restricted maximiser of a sum of binomial
log-likelihoods is the weighted isotonic regression of the unrestricted ones; Robertson, Wright and Dykstra 1988).
(ii) "No mines" is not a fixed point: λ ≥ 4.39/1.117 = 3.9 at every iteration. (iii) Let ē_g = Σ w_ig e_ig/Σ w_ig
be the mean excess of the candidates weighted by the probability that they are mines showing in sensor g, and
W_g = Σ w_ig. Then the update gives a_g < 1 if and only if W_g(1 − ē_g) < β_g − α_g + 1. With the priors of §5,
β − α + 1 = 99.2 (visible) and 5.2 (thermal): a_g = 1 can be returned only if the candidates the fit takes for
mines have a mean excess *below* that of the background (ē < 1) by more than 99.2/W_V or 5.2/W_Th.
*Proof.* (i) Differentiate Σ w(ln a − a e) + (α − 1) ln a − βa, and the analogous expressions. (ii) R ≥ 0.
(iii) a_g = (W_g + α_g − 1)/(W_g ē_g + β_g) < 1 iff W_g + α_g − 1 < W_g ē_g + β_g. ∎

Why (iii) answers the failure of round 1. There, a = 1 was a fixed point (M §1): mines and background had the
same law, the weighted mean evidence was the population mean 1, and the update returned 1; five frames ended there.
Now, at a_g = 1 the weights do not depend on v_ig among the candidates that show, so ē_g is the mean excess of the
band's positive evidences, 1 − O(ln N/N) by Proposition 7, and the condition of (iii) holds with a wide margin
(W ≤ 75 on dev; N in the hundreds per band). Measured on the 217 frames (`work/r2/tables/modes_o3.txt`): the
largest fitted values are a_V = 0.16 and a_Th = 0.71; no run reaches the iteration cap (median 21, maximum 77);
**the two starts end at the same fixed point in all 217 frames** (parameters equal to the third decimal, no
candidate on different sides of ½). The second start is kept as a guard.

What the priors are and what they cost (M d, E). The rebuttal declined a prior on a estimated across frames. The
few-mine frames decided otherwise: with one to three mines a frame cannot supply a, and the choice is between an
explicit prior and a degenerate fit. The prior is the law of a_g and q_g across the dev frames (§5): a January
number, which decides the answer in frames with few mines and is overridden in frames with many (the prior of
a_V weighs as 8 mines of mean evidence 13 nats, that of a_Th as a third of a mine). §6.5 measures it with one
session left out.

### 4.8 Objects

**Step.** Candidates in decreasing order of L (equal L: the visible peak first, as the better localised). A
candidate whose disc overlaps the extent of an object already made belongs to it; otherwise it founds a new
object, with its disc as extent. The extent grows through members centred inside the founder's disc with L ≥ −2.
The object has the position, radius and log-odds of its founder.

Under the model: two mines do not overlap, so overlapping candidates are one object. **The log-odds of an object is
the maximum over its candidates**, not a posterior of the object given all of them: this is the approximation that
goes with the candidate as sampling unit, and it is checked as a whole in §6.3 (the reliability table is computed
on objects against the physical mines).

### 4.9 The spacing law

Round 1's "context" pointed the wrong way (largest at distance zero, inside the hard core of the pattern; M §6.2,
S §2.1, P §1.2). It is replaced by the statement of the model: *mines were laid in a regular pattern*, so the
distance from a mine to the nearest other mine, in units of the pattern's own spacing, has a narrow law, while a
background object falls anywhere.

**Step.** *Anchors*: the objects with L ≥ 0 from the sensors alone. *Unit*: d₀ = the median distance from an
anchor to its nearest anchor. The law is applied only if there are at least 4 anchors and their nearest-neighbour
distances are regular (coefficient of variation below 0.5; points thrown at random give about 0.52). For an object
at distance d from the nearest anchor other than itself, ρ = d/d₀ and

  spacing evidence = ln [ ((1 − η) f_LN(ρ; m, σ) + η f_bg(ρ)) / f_bg(ρ) ],

f_LN the log-normal density and f_bg the density of ρ for a point uniform over the frame, computed for this frame
and these anchors (histogram over a 4 px grid, bins of 0.1). (m, σ, η) depend on what the sensors said of the
object: (0.00, 0.12, 0.10) for an object the sensors answer, (−0.15, 0.27, 0.015) for one they do not. The evidence
is added to L. Objects that reach L ≥ 0 become anchors, in position only: d₀, (m, σ, η) and the sensors' status of
each object are fixed. Repeat until the set of anchors does not change (at most 6 passes).

**Proposition 9.** If, given the anchors, the position of a mine has the stated law of ρ and is otherwise spread
as the background at equal ρ, and the position of a background object is uniform over the frame, then the spacing
evidence is the log-likelihood ratio of the object's position, and adding it to L gives the posterior log-odds if
position is independent of the sensors' evidences given the class. *Proof.* The density of a position x is
f(ρ(x))·(density of x given ρ); the second factor is the same under both classes by assumption and cancels. ∎

The parameters, and why two laws (P's reply). (m, σ, η) are dimensionless and estimated on the dev frames
(`work/r2/pipe/hyper_layout.py`): for every box, ρ to the nearest anchor outside that box. For boxes the sensors
answer, ln ρ has median 0.00 and robust spread 0.12, with 10% farther than 3 spreads (η). For boxes they miss,
the median of ρ is 0.86 (P: 0.87): the anchors are thinned by the misses, and the missed mines are of the kind
laid closer together, the AP mines. This is the thinning bias M asked us to state: d₀ is the spacing of the
*answered* mines, and the law of the missed mines absorbs it empirically, not by a model of the thinning. No
absolute length enters (S).

What the law can and cannot do (`work/r2/tables/facts_c1c5_c10_P.txt`). The evidence of an object the sensors
answer lies between ln η = −2.3 (far from every other anchor) and +3.5 (median +1.9); for an object they do not
answer, between ln η = −4.2 and +3.1 (median −3.5: most background objects are not where the pattern expects a
mine). On dev the pattern admits 151 objects, none with a sensor log-odds below −2.8 (posterior 6%), and removes
42 answers, none with a sensor log-odds above 2.1 (89%): it cannot overturn strong sensor evidence either way. The growth is
greedy: it is not a point-process posterior, and its order dependence is not analysed.

### 4.10 The answer

All objects are returned with score = final log-odds; **threshold 0**, posterior ½, the Bayes rule for the count
"missed mines + false answers" at equal costs *if the posterior is that of a mine*. `PROBLEM.md` gives the three
errors no weights; equal cost is our reading, and §6.2 gives the triple along the threshold.

## 5. Every constant, and where it comes from

Three kinds: **E** estimated from the dev data as a parameter of the model (script named); **G** fixed by the
geometry or resolution of the images; **C** a convention, with its measured sensitivity. No constant was set by
searching the count of errors. Sensitivities marked *r1* were measured on the round-1 operator (round-1 report,
`reports/variants_tables.md`); the others on the final one (`work/r2/pipe/sens.py`, `work/r2/tables/sens_c10.txt`,
given as AP missed / AT missed / answers on no box; the final operator has 91 / 62 / 138).

| constant | value | kind | origin, and what changes if it changes |
|---|---|---|---|
| radii | 2·1.25^k, k = 0..12 | G, C | range: mine radii from 5 m to above 20 m; the step 1.25 is a convention (a rim is at most 12% off the nearest radius) |
| bands | 4 groups of 3–4 radii | C | clutter differs by size; not varied |
| σ_v | 1 px | G | resolution of the visible image; *r1*: 0.7 px +2, 1.4 px +45 errors |
| σ_t | 2 px | C | native thermal sample spacing (1.9 px); *r1*: 1 px −3, 3 px +1 |
| weight cap | 5 nats | C | Winsorisation; *r1*: cap 3 +29, cap 8 −19 errors (43 more mines, 24 more false answers); not moved |
| ring half-width | 0.75 px (thermal max(1, 0.15 r)) | C | *r1*: 0.5 px +5, 1.25 px −7 |
| thermal annulus | 1.3 r to 2 r | C | S §2.2: a surround beyond the halo (2.6–4 r) reads cold bodies better; built in C3, not adopted (§7) |
| quantiles of ℓ_r | 0.90, 0.99 | C | *r1*: 0.95, 0.995: −3 |
| peaks per band and statistic | 400; local maxima over 5×5 | C | *r1*: 250: +5 |
| reading window | r_b/3 px | C | registration error of a few px; C4 measured an explicit registration instead (§7) |
| grey test; palette scalar | channels within 4 levels; R + G + B·clip((G − 160)/60) | C | increasing along the palette; its unequal slope is an error of the model (§6.4) |
| tail of a list | top 30%, at least 40 values | C | 20%: 108/70/107; 40%: 90/57/156; 25 or 60: no change |
| censored share of the tail | largest 30% | C | 50%: 95/64/174; 10%: 107/74/90 |
| shortest list; tied tail | 5 values; fewer than max(5, 0.2m) distinct | C | guards for degenerate images (§6.4, constant thermal) |
| s_ref | 2 nats | C | level where the population law hands over to the list law; 1.5: 91/62/144; 3: 103/66/119 |
| prior of a_V, a_Th | Gamma(9.06, 107.2), Gamma(1.29, 5.47) | E | law across dev frames of the per-frame maximum-likelihood value on the targets (`work/r2/pipe/hyper3.py`): a_V mean 0.084, sd 0.028; a_Th mean 0.236, sd 0.208. at half weight 90/58/163, double 97/65/115, a tenth 89/56/190 |
| prior of q_V, q_Th | Beta(8.95, 1.02), Beta(1.92, 1.55) | E | same script: q_V mean 0.997; q_Th mean 0.63, sd 0.31 |
| mines in view | Gamma(5.39, 0.399) | E | mean 13.5, sd 5.8 sites in view per registered frame (`work/r2/tables/mines_in_view.txt`) |
| candidates per mine | 3.4 | E | answered candidates per answered object, pooled over dev frames, from the fit alone (`work/r2/pipe/cbar.py`). 2: 98/65/123; 5: 92/58/145 |
| band pseudo-count | 0.25 | C | Dirichlet prior on the shares of the bands; 0.1: 92/62/138; 1: 88/62/141 |
| EM starts; stop | (0.3, 0.8, 0.01), (0.9, 0.5, 0.001); 10⁻⁴, 300 | C | both starts reach the same fixed point in all 217 frames (§4.7) |
| clips | a ∈ [0.001, 1], q ∈ [0.02, 0.999], π ≤ 0.3 | C | never active at the fixed points on dev except q_V at 0.999 |
| link level | L ≥ −2 | C | −1 or −3: no change |
| spacing: anchors needed; regularity | 4; cv < 0.5 | C | random points have cv 0.52; 3: 90/62/140; 6: 95/66/134; 0.4: 92/61/144; 0.6: 90/62/131 |
| spacing law, answered | m 0.00, σ 0.12, η 0.10 | E | `work/r2/pipe/hyper_layout.py`: ln ρ of answered boxes to the nearest other anchor (n = 1,414) |
| spacing law, not answered | m −0.15, σ 0.27, η 0.015 | E | same, missed boxes (n = 195) |
| spacing: grid, bin, passes | 4 px, 0.1, 6 | C | numerical; passes: one pass: 94/70/135 |
| threshold | log-odds 0 | model | posterior ½; the triple along the threshold is in §6.2 |

The estimates of kind E use the boxes of the dev frames. They are parameters of an explicit model (a law of a_g
across frames, a law of a distance), eleven numbers in all, and §6.5 measures the operator with each of them
estimated on two sessions and applied to the third.

## 6. Evidence

All numbers are from the 217 dev frames. Run of the final operator: `work/r2/pipe/final_run.py` →
`work/r2/runs/final_r2/`; tables `work/r2/pipe/final_tables.py` → `work/r2/tables/final_final_r2.txt`. A result is a
triple **AP missed / AT missed / answers on no box**; "sum" is the equal-cost count, our reading of `PROBLEM.md`.

### 6.1 Result

| | AP missed (of 399) | AT missed (of 1,364) | answers on no box | sum | morning | noon | afternoon |
|---|---|---|---|---|---|---|---|
| round-1 operator | 149 | 128 | 45 | 322 | 23/91/24 | 82/9/7 | 44/28/14 |
| final, sensors only (before the spacing law) | 118 | 107 | 101 | 326 | 21/85/49 | 70/4/23 | 27/18/29 |
| **final operator** | **91** | **62** | **138** | 291 | 21/44/67 | 48/3/18 | 22/15/53 |

Of the 138 answers on no box, the layout places **62 on a physical mine that has no box in that frame** (40 on
mines boxed in at least five other frames of the session), 65 on no mine, 2 are second answers in a box, and 9
are in frames the layout does not register. For the round-1 operator the same split was 22 / 18 / 1 / 4.
No frame is left without an answer (5 in round 1). Time: 5 s per frame in one process (at most 6.7 s on seven
frames; up to 10.4 s with four processes on a loaded machine); memory 0.34 GB (`work/r2/pipe/op_check.py`).

Recall (final operator): AT plastic 0.97, AT metal 0.83 (morning 0.69), AP plastic 0.82, AP metal 0.67. By box
half-size: 0.51 below 4 px (85 boxes), 0.85 at 4–6, 0.89 at 6–8, 0.94 at 8–11, 0.98–1.00 above 11 px. Boxes
touching the border: 0.78 against 0.92.

### 6.2 The triple along the threshold

| log-odds | posterior | AP missed | AT missed | on no box | of which: mine without box / no mine / unregistered / second in box | sum |
|---|---|---|---|---|---|---|
| +3 | 0.95 | 172 | 156 | 20 | 12 / 4 / 3 / 1 | 348 |
| +2 | 0.88 | 157 | 129 | 35 | 20 / 11 / 3 / 1 | 321 |
| +1.5 | 0.82 | 141 | 109 | 50 | 29 / 16 / 4 / 1 | 300 |
| +1 | 0.73 | 130 | 94 | 63 | 35 / 22 / 4 / 2 | 287 |
| +0.5 | 0.62 | 113 | 77 | 92 | 48 / 37 / 5 / 2 | 282 |
| **0** | **0.50** | **91** | **62** | **138** | 62 / 65 / 9 / 2 | **291** |
| −0.5 | 0.38 | 77 | 53 | 212 | 83 / 113 / 14 / 2 | 342 |
| −1 | 0.27 | 60 | 49 | 322 | 94 / 208 / 18 / 2 | 431 |

The equal-cost count is lowest at +0.5 (282); the model's threshold is 9 above it. (i) At the number of answers
on no box of round 1 (45–50) the operator misses 141 / 109 where round 1 missed 149 / 128: at a strict threshold
the gain of round 2 is small; it lies further along the curve. (ii) Counted against physical mines, the "no mine"
column is the count of false answers: 65 at the model's threshold, 0.3 per frame.

### 6.3 Are the probabilistic claims true?

**The posterior against physical mines** (objects of the 185 registered frames; a "mine" is a boxed target or a
site of the layout without a box in that frame):

| posterior | objects | mean posterior | boxed target | mine without box | no mine | mines in all |
|---|---|---|---|---|---|---|
| 0.05–0.20 | 1,874 | 0.09 | 0.02 | 0.04 | 0.93 | 0.07 |
| 0.20–0.40 | 297 | 0.28 | 0.14 | 0.08 | 0.77 | 0.23 |
| 0.40–0.60 | 140 | 0.50 | 0.34 | 0.22 | 0.44 | 0.56 |
| 0.60–0.80 | 106 | 0.69 | 0.58 | 0.19 | 0.23 | 0.77 |
| 0.80–0.95 | 114 | 0.88 | 0.73 | 0.16 | 0.11 | 0.89 |
| 0.95–0.99 | 119 | 0.98 | 0.97 | 0.01 | 0.02 | 0.98 |
| ≥ 0.99 | 1,335 | 1.00 | 0.99 | 0.01 | 0.00 | 1.00 |

The posterior is the probability of a physical mine to within a few points in every bin. It is *not* the
probability of a box: between 0.4 and 0.95, one mine in four or five has no box. This table is the outcome of the
correction of §7 (C1 f): with the prior of λ in the wrong unit the middle bins of the sensors-only table read 0.49 → 0.67 and
0.72 → 0.85 (under-confident), and the count against boxes was 16 lower. We take the model's statement and report the cost.
It is a January table, it pools three sessions, and its middle bins hold 100–300 objects: each proportion is
known to ±0.05–0.08.

**The background evidences on the population that is fitted** (`work/r2/pipe/calib3.py`,
`work/r2/tables/calib_c10_P.txt`; candidates that are neither in a box nor on an unboxed site; ratio of the
observed share with v > t to e^{−t}):

| sensor | t = 2 | 4 | 6 | 8 | share with v = 0 |
|---|---|---|---|---|---|
| visible | 0.87 | 0.59 | 0.41 | 0.29 | 0.39 |
| thermal | 0.88 | 0.69 | 0.38 | 0.18 | 0.35 |

At t = 2 the ratio is the share of non-mines among the candidates above s_ref, as Proposition 7 says. Beyond, it
falls: the evidence of a far background candidate is *understated*, by up to 1.2 nats at 8 nats. Two causes, both
on the conservative side: the predictive tail of §4.5 is wider than a plug-in exponential, and the tail of the
peaks is somewhat lighter than exponential. We measured the second as a pooled Weibull shape (1.11 visible, 1.17
thermal) and built it: the margins then calibrate, and the posterior becomes badly over-confident (posterior 0.70 →
45% mines; 83 / 67 / 311; `work/r2/tables/weibull_c10.txt`), because the candidates beyond 8 nats that are not
mines are compact objects, not draws from the texture. The exponential law stays, with this table as its known
error.

**Independence of the sensors on background.** P(v_V > s, v_Th > t)/(P·P) on non-mine candidates is 0.49–0.89 for
s, t ≤ 4 (weak negative dependence: conservative) and 10 at s = t = 6, on five candidates in 217 frames: compact
non-mine objects strong in both images. We committed to a dependence parameter "kept only if it changes the
calibration tables" (C1 g); with five candidates there is nothing to estimate it from, and it is not built into
the operator. One of the five is the equipment of f0043 that E singled out (F008): **its log-odds was 12.2 in
round 1, is 13.3 after the new mixture and 11.1 after the spacing law**, which can take away at most
ln(1/η) = 2.3 nats. The model has no statement that makes a compact, rimmed, warm object off the field less
certain than a mine; this remains (§11).

**Answers by the sensor that made them** (P's table; boxed target / mine without box / no mine):

| | morning | noon | afternoon |
|---|---|---|---|
| visible alone (v_V ≥ 6, v_Th < 2) | 39 / 7 / 12 | 360 / 5 / 7 | 189 / 11 / 12 |
| thermal alone (v_V < 2, v_Th ≥ 6) | 18 / 8 / 0 | 0 / 0 / 1 | 0 / 0 / 5 |
| both (≥ 4 each) | 399 / 9 / 4 | 198 / 0 / 2 | 145 / 0 / 0 |

P found that an answer made by the thermal image alone was right 76% of the time in the morning and 23%
elsewhere, and asked that the asymmetry come out of the model rather than be imposed. It does in the morning
(26 of 26 on mines). At noon the fit now gives a thermal-alone object almost no chance (q_Th by band 0.33–0.69,
a_Th 0.23). In the afternoon five such answers remain, all on no mine: two on the "hole" of f0160–f0163 (§7, C5), one
warm object off the field in f0197, two in f0213.

**Fitted parameters** (median per session): a_V 0.12 / 0.09 / 0.10; a_Th 0.15 / 0.23 / 0.17; q_V 1.00; q_Th by
band 0.39–0.92, 0.33–0.69, 0.27–0.87; λ 38 / 38 / 29 mine candidates. The frame says the thermal image is worth
least at noon, as crossover predicts.

**The frames the referees named.** f0164, f0191–f0197 (few and small mines; five of them answered nothing in
round 1): boxes / targets answered are 2/1, 2/1, 1/1, 4/4, 5/2, 3/1, 4/4, 4/0, with 9 other answers in the eight
frames. f0194 and f0197 are the two motion-blurred frames (P §1.6); in f0197 nothing boxed is found. We had
committed to build a brightness-extremum evidence for such frames only if, after C1, something remained that it
would find: what remains is 11 mines in five frames, of half-size 3.0–4.7 px, with visible evidence of 4.3–7.1
nats (the strongest of the 800 background candidates of a band is expected at ln 800 = 6.7) and no thermal
evidence for seven of the ten that have a candidate at all. A brightness extremum would be one more reading of the
same dot; not built.

### 6.4 Tests on altered inputs (C2)

Harness: `work/r2/tests/` (`testsets.py`, `run_tests.py`; `work/r2/tables/tests_final_r2.md`, round-1 operator in
`tests_delivered.md`). Each row is the whole operator on a transformed copy of the dev frames.

| input | AP missed | AT missed | on no box | sum | round-1 operator |
|---|---|---|---|---|---|
| dev frames | 91 | 62 | 138 | 291 | 149 / 128 / 45 (322) |
| composites with 1–3 mines (194 frames; 93 AP, 293 AT) | 28 | 23 | 102 | | 33 / 31 / 63 |
| composites without boxed mines | – | – | 149 | | 81 |
| thermal as grey = arc length along the palette | 98 | 81 | 128 | 307 | 152 / 144 / 45 (341) |
| the same, polarity inverted | 98 | 81 | 128 | 307 | 152 / 144 / 45 |
| thermal as grey = normal scores | 98 | 117 | 117 | 332 | 157 / 204 / 43 (404) |
| thermal as grey = ranks | 102 | 188 | 111 | 401 | 153 / 250 / 32 (435) |
| thermal saturated over 30% of the frame | 105 | 189 | 102 | 396 | 158 / 258 / 25 (441) |
| thermal quantised to 16 levels | 91 | 57 | 150 | 298 | 151 / 125 / 47 (323) |
| thermal constant | 103 | 226 | 97 | 426 | 392 / 1,276 / 3,154 |
| visible: contrast halved | 104 | 67 | 136 | 307 | (323) |
| visible: gamma 0.6 | 116 | 67 | 127 | 310 | (334) |
| visible: Gaussian blur of 1 px | 109 | 66 | 139 | 314 | (369) |
| visible: logarithm log(1 + I/16) | 131 | 66 | 140 | 337 | (348) |
| visible: channels permuted, mean moved to green, contrast ×0.9 | 106 | 71 | 192 | 369 | (353) |
| visible: JPEG quality 40 | 149 | 117 | 128 | 394 | (426) |

- **Few mines** (boxes covered with texture of the same frame until 1–3 remain). Recall with 1 / 2 / 3 boxes
  kept: 0.78 / 0.87 / 0.89 (round 1: 0.77 / 0.83 / 0.86); 9 frames without an answer (16). Of the 102 answers on
  no box, 45 are on physical mines that never had a box in that frame and are still in the composite, 57 on no
  mine (round 1: 26 and 37; `work/r2/pipe/composites_split.py`).
- **No boxed mine.** 149 answers in 79 of 217 frames: 48 on physical mines without a box, 101 on no mine (round 1:
  21 and 60): about 0.5 false answers per mine-free frame, against 0.35 per registered dev frame. **This test got
  worse with C1**, and with the correction of the prior's unit in particular (107 answers before it). Our rule said
  "without worsening the tests of C2"; we kept the correction because it is one, and state the price.
- **Renderings of the thermal image.** Polarity changes nothing (exactly). A grey image proportional to the
  position along the palette costs 19 AT mines, normal scores 55, ranks 126, and saturation over 30% of the frame
  127: the thermal statistic depends on the rendering, as M showed; over the four renderings the AT misses range
  from 62 to 188 (round 1: 128 to 250). Quantisation to 16 levels is harmless.
- **Constant thermal image.** 103 / 226 / 97: the lists of thermal peaks are tied and certify nothing (§4.5);
  round 1 produced 3,154 answers on no box.
- **Visible image.** Halving the contrast costs 16 (round 1: 1), gamma 19, a one-pixel blur 23, the logarithm 46,
  the clipped recolouring towards green 78 (54 of them answers on no box), JPEG at quality 40 103. Proposition 1 is
  exact before rounding; the new operator is more exposed to 8-bit rounding and clipping than round 1 in the two
  recolouring rows, and we do not have the cause.

### 6.5 What the dev-estimated parameters owe to the frames they are tested on

Eleven numbers of the operator are estimated from dev boxes (§5). `work/r2/pipe/loso.py` re-estimates the priors
of a and q and the two spacing laws on two sessions and answers the third with them:

| held-out session | sensors only | with the spacing law | same, all-frames estimates |
|---|---|---|---|
| morning | 22 / 88 / 42 | 20 / 52 / 58 | 21 / 44 / 67 |
| noon | 70 / 4 / 22 | 56 / 3 / 17 | 48 / 3 / 18 |
| afternoon | 27 / 17 / 29 | 27 / 15 / 52 | 22 / 15 / 53 |
| all | 119 / 109 / 93 | 103 / 70 / 127 (300) | 91 / 62 / 138 (291) |

The held-out count is 9 higher: the measured optimism of the dev count from these estimates. The estimates move
between sessions (the prior of a_V has mean 0.068 without the morning and 0.098 without the noon; the missed-mine
spacing law has median ρ 0.82 to 0.91) and the answer is stable to it. Not covered: the conventions of §5, and
the fact that all three sessions are one field in one month.

### 6.6 Sensitivity

`work/r2/pipe/sens.py`, `work/r2/tables/sens_c10.txt`: 26 changes of one constant each, refitted on all frames.
The final operator has 91 / 62 / 138 (291). Unchanged to within 4: the minimum length of a tail, the link level,
the band pseudo-count, the number of anchors (3 or 6), 2 or 5 candidates per mine in the prior of λ (286, 295).
Those that move it:

| change | triple | sum |
|---|---|---|
| tail = top 20% / 40% of the list | 108/70/107, 90/57/156 | 285, 303 |
| largest 50% / 10% of the tail censored | 95/64/174, 107/74/90 | 333, 271 |
| s_ref = 1.5 / 3 | 91/62/144, 103/66/119 | 297, 288 |
| priors of a, q at a tenth / half / double weight | 89/56/190, 90/58/163, 97/65/115 | 335, 311, 277 |
| prior of λ counted in mines (the unit error) | 111/74/90 | 275 |
| thermal q without the order constraint | 105/68/108 | 281 |
| spacing: regularity cv < 0.4 / 0.6 | 92/61/144, 90/62/131 | 297, 283 |
| spacing: one pass; growth without removal | 94/70/135, 82/58/163 | 299, 303 |
| spacing: one law for all objects | 113/74/138 | 325 |

Most of these move the operating point along the curve of §6.2 rather than the curve. Three rows would lower the
count against boxes (less censoring, heavier priors, the unit error); none was taken: two are conventions we did
not search, the third is an error.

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
120 / 135 / 247 / 198; level sets in place of Th 255 / 246 / 260 / 246; palette position 136 / 135 / 247 / 198 (it reads the January display exactly as its arc-length rendering and, being a function of the display, can do nothing for a non-linear re-rendering); all four parts
130 / 132 / 234 / 180. The level-set statistic is invariant, at the level of the reference's worst rendering: the thermal sign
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

## 8. The errors

Instruments: `work/r2/layout/account.py` (every miss and every answer on no box given the identity of a physical
mine; `work/r2/tables/account_final_r2.md`), `work/r2/pipe/site_curves.py`, `offsite_clusters.py`. The final
operator misses 153 boxes and gives 138 answers on no box.

### 8.1 Misses, by physical mine

The 153 missed boxes are views of few objects: **20 physical mines carry 125 of them** and four carry 65. For
each: views found / boxed in three thirds of the box half-size, with the median evidence of the mine (v_V, v_Th)
and, after the semicolon, the median over the same frames of the strongest v_V of an object of the same band that
is no mine (`work/r2/tables/site_curves_final_r2.txt`).

| mine | class | missed / boxed | smallest third | middle third | largest third |
|---|---|---|---|---|---|
| morning:10 | AT metal | 27 / 50 | 5–8 px: 6/17, v 5.3, 0.0; 5.6 | 8–11 px: 4/16, v 3.8, 0.9; 5.6 | 11–22 px: 13/17, v 7.1, 3.4; 5.2 |
| noon:15 | AP metal | 15 / 27 | 3–5 px: 4/9, v 5.4, 0.0; 5.5 | 5–6 px: 5/9, v 7.6, 0.0; 4.6 | 6–11 px: 3/9, v 7.6, 0.0; 4.6 |
| noon:1 | AP plastic | 13 / 39 | 2–4 px: 2/12, v 5.2, 0.0; 5.4 | 4–5 px: 11/14, v 14.4, 0.0; 6.2 | 5–9 px: 13/13, v 18.7, 2.5; 5.1 |
| morning:12 | AP plastic | 10 / 15 | 4–6 px: 0/5, v 4.4, 0.0; 5.7 | 6–7 px: 2/4, v 6.9, 0.7; 5.3 | 7–8 px: 3/6, v 6.0, 0.0; 5.2 |
| morning:6 | AT plastic | 7 / 45 | 6–9 px: 10/15, v 1.5, 6.1; 5.9 | 9–12 px: 13/15, v 3.1, 6.6; 5.4 | 12–21 px: 15/15, v 7.0, 7.3; 5.7 |
| morning:18 | AP metal | 5 / 9 | 6–7 px: 0/3, v 7.0, 0.0; 5.6 | 7–10 px: 1/3, v 7.8, 1.8; 6.3 | 10–12 px: 3/3, v 13.2, 4.4; 5.4 |
| noon:2 | AP plastic | 5 / 30 | 2–4 px: 7/10, v 10.3, 0.0; 6.0 | 4–6 px: 8/10 | 6–8 px: 10/10 |

The other thirteen have 2–4 missed views each, all in their smallest third. Four causes, with what the tables
show and what we tried.

**(a) A small mine whose visible evidence is that of the strongest clutter of its band, and no thermal evidence**
(noon:1, noon:2, noon:0, noon:3, afternoon:14, afternoon:20 and most of the thirteen; about 45 misses; and the 11
misses of f0164–f0197, §6.3). Below about 4 px of half-size, v_V is 5–6 nats, the value the strongest of the 800
background candidates of a band is expected to reach (ln 800 = 6.7), and the thermal camera does not resolve the
body. The same mine one third larger has v_V of 14. Neither statistic separates these views from background, and
the spacing law finds them only where larger mines anchor the pattern. This is the size limit of §4.3, now shown
per object. A size law would give such candidates a prior (C6).

**(b) The metal AT mine in the frosty frames** (morning:10: 27 of 50; round 1: 40 of 50). Its visible evidence is
below the strongest clutter at 8–11 px (3.8 against 5.6) and its thermal evidence is weak (0.9): the rim is
crossed by the edge of a shadow in most views (S §2.3: recall 0.20 when crossed, 0.73 when wholly in shadow). The
illumination-edge remedy recovers 9 of its views on the sensors alone (C8), the spacing law 13; together they do
no better than the spacing law (§7).

**(c) The cold metal body at noon** (noon:15: 15 of 27; round 1: 27 of 27). Its visible evidence is *above* the
strongest clutter of its frames (7.6 against 4.6) and its thermal evidence is exactly 0 in every third: our
thermal statistic does not read a cold disc with a halo, as S, P and E said. Twelve views are now found on the
visible evidence and the pattern. The remedy was built three ways (C3); with all three its misses fall from 26 to
16 on the configuration of that turn, at a cost of 5 errors elsewhere, mostly morning AT mines. Cause
established; remedy not good enough.

**(d) A dark plastic body over a cold spot** (morning:12: 10 of 15; morning:18): visible evidence at the level of
the clutter, thermal evidence nil; morning:12 is a rectangle. The outline of C9 did not help; the
illumination-edge remedy recovers 9 of its 12 round-1 misses on the sensors alone.

E's four groups, then and now (missed / boxed): noon AT metal 6/58 → **0/58**; noon AP metal 33/55 → 20/55;
morning AP plastic 15/25 → 11/25; afternoon AP metal 15/46 → 11/46.

**Non-circular bodies and the border.** Recall on boxes touching the border is 0.78 (0.77 in round 1). The six
square or rectangular sites still lose views (15 + 11 + 2 + 12 + 11 + 3 on the configuration of C9). Both were
commitments of C9 and both failed for the same reason: the candidates come from a ring statistic on a reflected
image. The honest status is "cause known, remedy not built": a candidate generator that does not assume a centre
with a complete ring around it.

### 8.2 Answers on a physical mine without a box (62)

By site: morning:16 (AP metal, boxed in 4 of the frames that show it) is answered 16 times; afternoon:16 (boxed in
13) 9 times; morning:18 and morning:21 6 each; morning:5 (an AT plastic mine boxed in 44 frames) 5; thirteen other
sites 1–3 each. Forty of the 62 are on mines boxed in at least five other frames. These are detections of mines
by the model and errors by the count of `PROBLEM.md`. The operator cannot tell which mines the annotators boxed:
the law of boxing does not transfer between sessions (C11), and E's remark stands that an object consistently
left unboxed is, by the task, not sought. This category rose from 22 to 62 with recall, as P predicted.

### 8.3 Answers on no mine (65, and 9 in unregistered frames)

Forty-three have a posterior below 0.73 and four above 0.95. By origin: 34 were admitted by the spacing law (the
sensors alone left them below ½), 17 are made by the visible image with no thermal support, 5 by the thermal image
alone, 5 by both. By place (`work/r2/tables/offsite_final_r2.txt`): **19 are six places answered in two to six
frames each**: physical objects that sit about one pattern spacing from a mine and were never boxed (two near
morning:1, answered in 5 and 6 frames and in view in 40; the hole of f0160–f0163; three others). The layout is
built from boxes, so an object never boxed cannot be one of its sites; whether these are mines the annotators
never boxed, markers or holes, we cannot say from the boxes. The other 46 are single answers, among
them the equipment of f0043 (log-odds 11.1) and a warm object off the field in f0197 (4.9). Of the 65, 23 have a
radius of 3 px or less and six lie within one radius of the frame border (the seam of the reflected image).

Unfinished here: (i) the spacing law admits objects at the right distance from the pattern whatever they are; it
has no notion of the pattern's *extent* (several of the 34 lie outside the hull of the anchors); (ii) the border
seam; (iii) an object unlike January clutter gets the highest confidence the operator gives (E).

## 9. What to expect in May

Estimated in each frame, and so expected to carry over: the colour metric; the surprise of an edge; the law of
each list of peaks; the weight of each sensor (a, q), within what the priors allow; the unit of the pattern.
January numbers in the operator: the priors of a and q (they decide frames with few mines), the number of mines
in view, the two spacing laws, the conventions of §5. If May shows another laying pattern the spacing laws are
wrong; the regularity test (cv < 0.5) switches the law off when the answered objects are not regularly spaced, and
the operator is then the sensors-only one (118 / 107 / 101 on dev).

Measured warnings (§6.4): a thermal rendering that is a non-linear function of the present one costs up to
126 AT mines; a blur of one pixel or a JPEG of quality 40 costs 23 and 103 errors; on frames
without mines the operator gives about 0.5 false answers per frame. Not measurable here: taller green grass
changes the texture and may hide rims; the thermal contrast will have another sign pattern, which the two-sided
statistic allows but with the cold-body weakness of §8.1 c.

The posterior is calibrated against physical mines in January (§6.3). If May is annotated like January, about a
quarter of the answers between 0.4 and 0.95 will fall on mines without a box and count as errors. A user who
wants the box count can read a threshold off §6.2 (+0.5 was the dev minimum); that is a January number and we do
not build it in.

## 10. Where each number comes from

| section | script | output |
|---|---|---|
| operator; port check | `operators/final/model.py`, `operator.py`; `work/r2/pipe/check_port.py`, `op_check.py` | — |
| §2 | `work/r2/layout/` (README) | `layouts.pkl`, `work/r2/tables/mines_in_view.txt` |
| §4.5, §4.7, §4.9 | `work/r2/pipe/resample_u.py`, `modes.py`, `cbar.py`, `facts_c1c5.py` | `work/r2/tables/resample_u_o3.txt`, `modes_o3.txt`, `facts_c1c5_c10_P.txt` |
| §5 | `work/r2/pipe/hyper3.py`, `hyper_layout.py` | `work/r2/tables/hyper_c8_A.txt`, `hyper_layout_c10_P.txt` |
| §6.1–6.3 | `work/r2/pipe/final_run.py`, `final_tables.py`, `calib3.py` | `work/r2/tables/final_final_r2.txt`, `calib_c10_P.txt` |
| §6.4 | `work/r2/tests/run_tests.py`, `testsets.py`; `work/r2/pipe/composites_split.py` | `work/r2/tables/tests_final_r2.md`, `tests_delivered.md` |
| §6.5, §6.6 | `work/r2/pipe/loso.py`, `sens.py` | `work/r2/tables/loso_c10.txt`, `sens_c10.txt` |
| §7 C1 | `work/r2/pipe/m2.py`, `m3.py`, `run3.py`, `ab.py`, `hyper_bg.py` | `work/r2/runs/c1_*` … `c10_*` (`report.txt`), `weibull_c10.txt` |
| §7 C3, C4 | `work/r2/stats/thermal2.py`, `thermal_ls.py` | `work/r2/tables/thermal2_results.md`, `thermal_ls_results.md`, `th2_render_*.log` |
| §7 C5, C6 | `work/r2/pipe/layout.py`, `eval_layout.py`, `sizelaw*.py` | `work/r2/tables/layout_variants_c10.txt`, `tests_c5.log`, `sizelaw_ml_c7.txt` |
| §7 C7–C10 | `work/r2/stats/visible2.py`, `staged.py`, `outline.py`, `whiten_var.py` | `work/r2/tables/visible2_results.md`, `twophase_c11.txt`, `twophase_forced_c13.txt`, `orders_cov_c12.txt`, `outline_results.md`, `logs_out/fit_wh_*.log` |
| §7 C11, §8 | `work/r2/pipe/visibility_law.py`, `site_curves.py`, `offsite_clusters.py`; `work/r2/layout/account.py`, `hole.py` | `work/r2/tables/visibility_law.txt`, `account_final_r2.*`, `site_curves_final_r2.txt`, `offsite_final_r2.txt` |
| round-1 numbers | `work/scripts/` | `work/tables/`, `reports/variants_tables.md` |

The development pipeline (`work/r2/pipe/m3.py`) and all variant modules load the round-1 statistics from
`operators/round1/` (a frozen copy of the round-1 operator); the final operator is self-contained. Where ideas came
from: zero inflation, the fixed-point analysis, the unit of the fit, the rendering tests and the colour-floor
variant from referee M; the degenerate-input tests, the few-mine composites and the request for hierarchical
priors from referee E; the layouts, the spacing law in its first form, the concentricity statistic, the outline
and the size law from referee P; the two-phase frame, registration before fusion, the cold-body profiles and the
order constraint on q from referee S; the censored tail, the predictive form, the two spacing laws and the
candidate-unit prior are ours; the literature (`work/literature.md`) gave the physics of §2 and the classical
references cited in the text.

## 11. Unfinished work, in order of expected gain

1. **A robust test for two illuminants**, to collect the gain of C8 with C7's weighting (17–27 fewer misses at an
   equal number of answers on no box).
2. **The frame's scale to one radius step.** A size law with the true scale is worth about 20 errors (274 → 251
   with a law estimated on the same frames); with the scale we can estimate, nothing.
3. **A thermal statistic for cold bodies that does not cost the morning** (§8.1 c).
4. **Rendering.** AT misses triple under a rank rendering of the thermal image (§6.4); neither the palette
   position nor level sets removed this at an acceptable dev cost (§7, C3).
5. **Candidates without a full ring**: mines cut by the border and non-circular bodies (§8.1).
6. **The extent of the pattern** and never-boxed objects next to it (§8.3); a model of the thinning of anchors.
   **Objects unlike January clutter** (f0043): nothing in the model lowers their confidence.
7. **The evidence scale beyond 8 nats** is conservative by about a nat (§6.3); a law for compact non-mine objects
   would be the principled repair.
