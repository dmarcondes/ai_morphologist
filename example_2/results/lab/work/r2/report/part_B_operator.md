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
