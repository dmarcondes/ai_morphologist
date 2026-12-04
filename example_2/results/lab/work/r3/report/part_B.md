## 4. The operator, step by step

For each step: what is computed, what it is under the model, its constants (all in `PARAMS` of
`operators/final/model.py`, numpy and scipy only; origins in §5). Notation: frame of 512×640 pixels; radii
r_k = 2·1.25^k, k = 0..12 (2 to 29.1 px); bands b = 0..3 = indices {0,1,2}, {3,4,5}, {6,7,8}, {9..12}; evidences
in nats. Steps 4.1–4.3 and 4.5 are those of round 2; 4.4 and 4.9 are new; 4.6, 4.8 and 4.10 are changed.

### 4.1 Colour coordinates; thermal scalar

**Step.** Y = (I − μ)W, with μ, C the mean and covariance of the frame's colours and W = UΛ^{−1/2} (C = UΛUᵀ).
τ = mean of the channels if the thermal display is grey, else τ = R + G + B·clip((G − 160)/60, 0, 1).

**Proposition 1.** If I′ = IM + c with M invertible, then Y′ = YQ with Q orthogonal, and the quantities of §4.2
are unchanged. *Proof.* C′ = MᵀCM; Q = W⁻¹MW′ satisfies QᵀQ = I. ∎

The whitening is the metric of the frame's colour clutter. The proposition is exact for real-valued images: the
78 errors of round 2's recolouring test came from the clipping inside the test (E, M). The true exposure: the
weakest colour direction of a frame has a standard deviation of 2–3 grey levels, and a clipped or compressed
speck becomes, whitened, a compact spot of 10–19 standard deviations (R5).

τ is increasing along the palette, with a slope that varies by a factor of about 7. The statistics are invariant
to gain, offset and polarity of τ only; §6.4 measures what a re-rendering costs.

### 4.2 Orientation field and surprise weights

**Step (visible; σ = 1 px).** With Gaussian derivatives of the three channels of Y: J = Σ_c ∇Y_c∇Y_cᵀ and
S = Σ_c H_c². For T ∈ {J, S}: the orientation θ_T of its principal axis, its energy e_T = trace T and the weight
w_T = min(−ln(1 − F_T(e_T)), 5), F_T the empirical distribution function of e_T over the frame. The field is
**t** = w_J(cos 2θ_J, sin 2θ_J) + w_S(cos 2θ_S, sin 2θ_S). **Thermal (σ = 2 px):** the same with τ, first order
only.

**Proposition 3.** If e has a continuous law F over the frame, w = −ln(1 − F(e)) is Exp(1) there: the surprise
of the local contrast in this frame.

**Proposition 4.** (i) On a straight edge or line with normal n, both J and S have principal axis n. (ii) For a
radial profile Y_c = f_c(ρ): the first-order axis is the radius wherever some f_c′ ≠ 0; the second-order axis is
the radius where Σ f_c″² > Σ (f_c′/ρ)². (iii) For an unresolved dot f = A exp(−ρ²/2s²) the second-order axis is
the radius for ρ > √2·s. *Proof.* Differentiation in polar coordinates. ∎ By (iii), below about 6 px the
statistic tests "a compact strong dot", not "a circle".

**Where the weight comes from (model R; M, R4).** Let ψ = 2(θ − φ) be the orientation of a ring pixel relative
to the radius. Model R: a ring pixel of weight w is rim with probability ε(w), and then ψ is von Mises(0, κ(w));
otherwise ψ is uniform. The log-likelihood ratio of a ring against isotropic background is the sum over its
pixels of ln[1 − ε + ε e^{κ cos ψ}/I₀(κ)], whose first harmonic is c₁(w) cos ψ. Estimated on 1,673 rings defined
by the boxes, c₁ is concave and flattens: 1.14, 1.51, 1.78, 2.38, 2.92, 2.92 at w = 1, 2, 3, 5, 8, 12 for the
first order; 0.93 to 1.79 for the second. **min(w, 5) is a crude form of a weight that can be derived**; the
operator keeps it (§7, R4), and we do not present V as optimal.

### 4.3 Ring statistic V and thermal statistic Th

**Step.** A(x, r) = mean over the ring | |y − x| − r | ≤ h of **t**(y)·(cos 2φ, sin 2φ), φ the polar angle of
y − x (h = 0.75 px; by FFT with a reflected border). Thermal: A_τ likewise (h = max(1, 0.15 r)) and
K(x, r) = |mean of τ on the disc of radius r − mean on the annulus 1.3r..2r|. Each field Z(·, r) is passed
through ℓ_r(z) = −ln P̂_r(Z ≥ z) (empirical to the 0.90 quantile, exponential beyond with the rate given by the
0.90 and 0.99 quantiles). **V = ℓ_r(A)**, **Th = ℓ_r(K) + ℓ_r(A_τ)**.

**Proposition 5.** (i) If orientation is uniform and independent of position on the ring, E[A] = 0. (ii) On a
ring that follows a rim satisfying Proposition 4, A is the mean weight of the rim, w̄_J + w̄_S.

On background the median of A is 0.00 at every radius; at the targets 2.5–3.8. ℓ_r only makes radii
commensurable. With the contrast two-sided, a warm body and a cold one are alternatives inside one statistic;
the exclusive form was built (R7 b) and is worse.

### 4.4 Registration of the thermal image (new; M7, R7 a)

Round 2 let a candidate read the other sensor within r_b/3 px: 1–2 px in the two smallest bands, against an
offset of 4 px.

**Step.** Pass 1: steps 4.5–4.8 and the grouping of §4.9, on the visible statistic alone, give the objects that
the visible image answers (candidate log-odds ≥ 0). The offset t is the integer vector with |t| ≤ 10 px that maximises E(t) = Σ over those
objects of the maximum of Th(object + t) over the radii of the object's band; ties go to the smallest |t|; with
fewer than 3 such objects, t = 0. Th is translated by t and the operator proceeds.

**Under the model.** If mines are where both images respond and the images differ by one vector (M7), E(t) is,
up to a constant, the sum of the thermal evidences of the visible mines under offset t. No box is used and
there is no gate. **Measured** against the offset given by the boxes
(`work/r3/tables/registration_final_r3.txt`; 202 frames with at least 3 boxes): within 2 px in 142 frames (70%);
median error 1.4 px, against 4.0 px with no registration.

What it does not do: the share of in-box candidates whose other reading is exactly zero falls by only 2–3 points
(0.82 → 0.79 for visible peaks in the smallest band; `work/r3/tables/th3_report.txt`): a reading is zero when it
lies below the smallest of the 400 peaks of its list. M's finding stands: for small mines the sensors are fused
weakly.

### 4.5 Candidates and their readings

**Step.** For each statistic Z ∈ {V, Th} and band b: M_b(x) = max of Z(x, r) over the radii of b. *Peaks*: local
maxima of M_b (5×5), strongest first, dropping any peak inside the disc of a stronger one, at most 400 per
statistic and band. **Candidates** are all peaks of both statistics in all bands (about 3,080 per frame), each
with a position, a radius and a band. A candidate reads its own statistic at its peak and the other as the
maximum of M_b within r_b/3 px (r_b the middle radius of the band).

### 4.6 What a list of peaks certifies (level 1; changed, R2)

Fix a statistic and a band; let x_(1) ≥ … ≥ x_(n) be its peak values in the frame.

**Model T_k.** The background peaks above a level t have excesses e such that e^k are independent exponential
variables of unknown scale θ. Mines, if any, are among the largest values.

**Step.** m = ⌈max(40, 0.3 n)⌉ − 1 and t = x_(m+1). Let e_(1) ≤ … ≤ e_(m) be the excesses over t and r = ⌈0.7 m⌉.
With the m − r largest censored: S = Σ_{i≤r} e_(i)^k + (m − r) e_(r)^k. With û(x) = −ln(#{j : x_(j) ≥ x}/n),

  u(x) = û(x) for x ≤ t;  u(x) = max(û(x), −ln(m/n) + r·ln(1 + (x − t)^k/S)) for x > t,

and u = 0 for x below every value of the list. A list with fewer than 5 values, or whose tail values are tied,
certifies nothing.

**Proposition 6 (as coded).** Under T_k: (i) S/r is the maximum-likelihood estimator of θ under type-II
censoring, and 2S/θ ~ χ²_{2r} whatever the m − r largest excesses are. (ii) With the prior dθ/θ, the predictive
probability that a new background excess exceeds e is (1 + e^k/S)^{−r}. (iii) u is the larger of −ln of that and
the empirical value: the more surprising of two estimates of one tail probability, hence not itself a
predictive probability. *Proof.* (i) Epstein and Sobel (1953) applied to e^k. (ii) The posterior of 1/θ is
Gamma(r, S). ∎

**The shape.** Round 2 assumed k = 1, against M's caution. Two estimates
(`work/r3/tables/tailshape_base.txt`). *Without labels* (censored profile likelihood pooled over the 217 lists
of a statistic and band): k between 0.99 and 1.06; the test of k = 1 rejects at the 5% level in 5–8% of the V
lists and 15–16% of the two smallest thermal bands. *With labels* (peaks of registered frames on no mine,
nothing censored): **k = 1.01, 1.03, 1.04, 1.10 for V and 1.11, 1.07, 1.02, 1.08 for Th**, each within 0.06 with
a session left out. The operator uses the second set: the law of what the model calls background, including
the upper third that the censoring hides from the first.

### 4.7 The evidence of a candidate (level 2)

A candidate's reading of the *other* statistic is not a draw from that statistic's list of peaks: 39% of the
candidates have u = 0 for the visible sensor and 35% for the thermal one.

**Step.** For each sensor g and band b, with N_b candidates and s_i the level-1 evidence of candidate i: v_i = 0
if s_i = 0; v_i = −ln(rank of s_i among the band's candidates/N_b) if 0 < s_i < s_ref; v_i = s_i − ln c′ if
s_i ≥ s_ref, with c′ = #{s ≥ s_ref}/(N_b e^{−s_ref}) and s_ref = 2.

**Proposition 7.** For every t between u_min = −ln(1 − p₀) and s_ref − ln c′, p₀ the share of the band's
candidates with s = 0, the share of the band's candidates with v ≥ t is e^{−t}. *Proof.* By construction. ∎

On non-mine candidates (`work/r3/tables/calib_final5.txt`) the share with v > t is 0.88, 0.65, 0.53, 0.43 of
e^{−t} at t = 2, 4, 6, 8 (visible) and 0.89, 0.76, 0.51, 0.34 (thermal); on own peaks of the smallest band it is
1.8, 1.5, 1.3, 1.0. **The candidate level is not calibrated**, and §4.9 is built so that it need not be.

### 4.8 The mixture of background and mines, on candidates (changed, R3)

**Sampling unit.** A mine gives several candidates (c = 3.48 on average), often with the same evidences. The fit
on candidates is a composite likelihood (Lindsay 1988): consistent if the margins are right, but carrying c
times the information the mines carry. Round 2 corrected this in one prior, in the wrong form (M). The
consistent statement: **the log composite likelihood is divided by c before it meets any prior**; equivalently
every prior pseudo-count is multiplied by c.

**Model.** Candidate i of band b has evidences v_i = (v_i1, v_i2).
- *Background* (probability 1 − π_i): sensors independent; v_g = 0 with probability p₀_gb, otherwise
  v_g − u_min,gb ~ Exp(1).
- *Mine* (probability π_i): independently in each sensor the mine *shows* with probability q_gb, and then
  v_g − u_min,gb ~ Exp(a_g), a_g ≤ 1; otherwise it is silent there and v_g has the background law.
- LR_i = Π_g [(1 − q_gb) + q_gb a_g exp((1 − a_g)(v_ig − u_min) + u_min)·1{v_ig > 0}];  π_i = λ s_b/N_b.
- q of the visible sensor is common to the bands; q of the thermal sensor is non-decreasing with the band.
- Priors: a_g ~ Gamma(α_g, β_g), q_g ~ Beta(α′_g, β′_g), estimated across the dev frames **on the mines in view**
  (§5); the number of mines μ = λ/c ~ Gamma(1, 1/11.5), an exponential law; (s_b) ~ Dirichlet(1.25).

**Step.** Maximum a posteriori by EM. E-step: ρ_i = π_i LR_i/(1 − π_i + π_i LR_i), τ_ig = P(shows | mine, v_ig).
M-step, with w_ig = ρ_i τ_ig, e_ig = v_ig − u_min, R_b = Σ_{i∈b} ρ_i, R = Σ R_b:

  a_g = (Σ_i w_ig + c(α_g − 1))/(Σ_i w_ig e_ig + cβ_g);
  q_gb = (Σ_{i∈b} w_ig + c(α′ − 1))/(R_b + c(α′ + β′ − 2)), pooled over bands for the visible sensor, made
  non-decreasing in b by weighted isotonic regression for the thermal one;
  λ = R/(1 + 1/11.5);  s_b = (R_b + 0.25c)/(R + c).

Two starts; the fit with the larger objective is kept. L_i = ln(π_i/(1 − π_i)) + ln LR_i.

**Proposition 8.** (i) Each update maximises the expected complete-data log posterior, with the composite
likelihood divided by c. (ii) a_g = 1 is returned only if W_g(1 − ē_g) ≥ c(β_g − α_g + 1), W_g = Σ w_ig and ē_g
the weighted mean excess: the degenerate point of round 1 is excluded **by the prior**, not by the structure.
(iii) With an exponential prior on μ, **"no mines" is admitted**: λ = R/1.087, so if no candidate keeps a
posterior the fit ends at λ → 0. *Proof.* Differentiation; for λ, (R/c) ln μ − μ − μ/11.5 is maximal at
μ = (R/c)/(1 + 1/11.5). ∎

Measured on the 217 frames (`work/r3/tables/modes_final_r3.txt`): the two starts end at the same point in every
frame; at most 36 iterations; a_V between 0.067 and 0.126, a_Th between 0.08 and 0.32; q_V between 0.91 and 0.96
(5%–95%), never at its clip. **The price of visible silence**, ln(1 − q_V), is −2.9 nats (median). In round 2
it was −6.4, the value of a prior mode at the boundary, which M showed to be a convention; the present value
is an estimate: of the mines in view, boxed or not, 9% do not show in the visible statistic. Thermal silence
costs 0.8 to 1.2 nats by band.

Why the prior on μ is exponential (E, R3). Round 2's prior made "at least 3.9 mine candidates" certain. The
Gamma law fitted to the sites in view (mean 11.5, sd 4.65) has its mode at 9.7 mines and gave 388 answers on
composites without boxed mines (round 2: 149). We keep the mean and drop the shape: **the exponential law is the
maximum-entropy law of a positive number with a given mean, and its mode is zero**. With it the composites give
146 answers; what it costs where mines are few or weak is in §6.4.

### 4.9 Objects and their posterior (new: M8, R2)

**Objects.** Candidates in decreasing order of L (equal L: the visible peak first). A candidate whose disc
overlaps the extent of an object already made belongs to it; otherwise it founds a new object. The extent grows
through members centred inside the founder's disc with L ≥ −2. A frame has 600 to 800 objects.

Round 2 gave an object the log-odds of its founder: a maximum over 1 to 20 candidates, read as one draw (the
second of the two errors M found). The statement of the model: the object is one thing with one statistic, and
that statistic has its own background law, which the frame supplies.

**Step.** (1) M_j = the largest candidate log-odds in object j. (2) z_j = −ln P̂₀(M ≥ M_j), P̂₀ the law of §4.6
(k = 1) on the list of the frame's M_j. (3) A mixture on objects: background z ~ Exp(1); a mine shows with
probability q (then z ~ Exp(a), a < 1) or is silent; μ ~ Gamma(1, 1/11.5); a ~ Gamma(10.32, 140.7),
q ~ Beta(3.62, 1.21) (§5); **the unit is the object, so no c appears**. EM as in §4.8 gives ρ_j. (4) The list
law is re-estimated with each object weighted by 1 − ρ_j, z is recomputed, and the mixture fitted again. The
object's sensor log-odds is L_j = ln(π/(1 − π)) + ln[(1 − q) + q a e^{(1−a) z_j}].

**Proposition 10.** (i) L_j depends on the candidate log-odds only through the order of the frame's objects
below the tail level of their list and through ratios of excesses above it: any increasing map of the
candidate log-odds that is affine above that level leaves every L_j unchanged. (ii) After (2), z is Exp(1) on
the frame's objects up to the list law; (4) replaces "all objects" by "objects weighted by their probability of
being background", the law the mixture assumes. *Proof.* §4.6 uses ranks below t and ratios of excesses above
it; Proposition 7's argument on the list of M_j. ∎

So the candidate mixture supplies an ordering and the shape of an upper tail; its absolute calibration enters
only through the grouping level −2. **One pass of (4) is used, and that is a convention**: the statement of
the model is the fixed point. Measured on the first assembly of this round (`work/r3/tables/passes_final3.txt`):
with no pass an object at 0.49 is a mine 69% of the time; with one, 0.50 → 0.50 and 0.88 → 0.94; with two or
three, 0.49 → 0.49 and 0.88 → 0.90, and 18 and 27 more answers on no box (+19 ± 5.5 on the sum). The answers a
further pass adds are calibrated against mines and lose against boxes (§6.2); we stop at one because the count,
here, is distinguishable.

**Position.** An object is reported at its founder. The rebuttal committed to "its best visible member" (R8);
that was built, measured and removed (§7): after the registration it earned nothing, and a weak visible peak
inside the extent of a thermal-only object moved the answer off the object.

### 4.10 The spacing law (changed, R6)

**Step.** *Anchors*: the objects with L ≥ 0 from the sensors. *Main group*: anchors are linked when closer than 3
times the median nearest-anchor distance; the largest connected group, if it has at least 4 members and is the
only largest. *Unit*: d₀ = the median nearest-neighbour distance inside the main group. *Is there a pattern?* Let
cv be the coefficient of variation of those distances and n the size of the group. Two hypotheses: the anchors
were laid in a regular pattern, ln cv ~ N(m₁, s₁) (estimated on the dev frames, for n < 6 and n ≥ 6); or they are
n points thrown uniformly, no two closer than twice their median radius, ln cv ~ N(m₀(n), s₀(n)) (400 simulated
draws). With prior ½ and the likelihood ratio kept within [1/400, 400], P₁ = P(pattern | cv, n). For an object
at distance d from the nearest anchor other than itself, ρ = d/d₀,

  e = ln [ f_mine(ρ | class, status) / f_bg(ρ | class) ],  spacing evidence = ln(P₁ e^e + 1 − P₁),

where *class* is the object's distance to the frame border in units of d₀ ([0, ½), [½, 1), [1, ∞)), *status* is
whether the sensors answer the object, f_bg is the density of ρ for a point uniform over the part of the frame in
that class, and f_mine = (1 − w) LN(m, s) + w LN(m₂, s₂) with w depending on the class. The evidence is added to
L. Objects that reach L ≥ 0 and hang with the group become anchors, in position only; repeat until the set of
anchors does not change (at most 6 passes).

**Proposition 9 (conditional).** Suppose that with probability P₁ the mines follow a pattern, and then, *given
what the sensors said of an object* and given the anchors, the position of a mine has the stated law of ρ and is
otherwise spread as the background at equal ρ; that with probability 1 − P₁ a mine's position is uniform; and
that a background object's position is uniform. Then the spacing evidence is the log-likelihood ratio of the
object's position, and it is at least ln(1 − P₁): **the law can refuse an answered object only as far as the
pattern is certain.** *Proof.* The density of a position x is f(ρ(x)) times the density of x given ρ, which
cancels; mix over the two hypotheses. ∎ The premise is conditional on the sensors' status because the two laws
differ (M).

**The numbers** (`work/r3/chain.py` stages D0, D; the 189 dev frames with a main group). Pattern: ln cv ~
N(−2.46, 1.16) for n < 6 (34 frames), N(−1.71, 0.60) for n ≥ 6 (155): a laid pattern, as the sensors see it, has
a median cv of 0.09 to 0.18; random points have 0.36 to 0.52. Answered boxes (n = 1,504): core LN(0.008, 0.072),
wide part LN(−0.013, 0.333) with weight 0.52, 0.53, 0.44 by border class. Unanswered boxes (n = 188):
LN(−0.116, 0.277); their median ρ is 0.87: the anchors are thinned by the misses, and the missed mines are the
AP mines, laid closer.

**Why not a test.** Round 2 applied the law when cv < 0.5, which half of all random point sets pass (E, M). The
rebuttal committed to a test at the 5% level and we built it (§7, R6 a). It protects, but it has little power
where it matters: the dev frames all show the pattern and the test passes in 117 of the 189; with a degraded
thermal image and fewer anchors it passes in 85, and the operator loses 53 ± 16. A significance test asks
whether randomness can be excluded; the model asks how probable the pattern is. On dev P₁ exceeds ½ in 139
frames and its mean is GATE_PMEAN; with the anchors moved to random places its mean is GATE_PRAND.

**What else changed.** The far tail: round 2 mixed the log-normal with a uniform share η = 0.10; the dev frames
support no such share (the farthest of 1,504 answered boxes is at ρ = 2.5), and the bound of Proposition 9 takes
its place. The edge: the weight of the wide part is by border class, for the mine whose nearest neighbour is out
of view. The main group keeps a stray answer from setting the unit.

On dev (`work/r3/tables/gate_tests_final3__final5.txt`) the law admits GATE_ADM, and removes GATE_REM. The growth is greedy; it is not a point-process posterior.

### 4.11 The answer

All objects are returned with score = final log-odds; **threshold 0**, posterior ½: the Bayes rule for "missed
mines + false answers" at equal costs *if the targets are the mines*. They are the boxed mines (§2); §6.2 gives
the triple along the threshold. If the model fails on a frame, `operator.py` answers nothing; no input we tried
raises (`work/r3/tables/op_check_final_r3.txt`).
