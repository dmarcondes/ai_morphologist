# A classical operator for surface-laid mines in paired visible and thermal drone frames

*Final report, round 3. Operator: `operators/final/` (`operator.py`, `model.py`; numpy and scipy only). Earlier
rounds: `reports/FINAL_REPORT_round1.md`, `reports/FINAL_REPORT_round2.md`, `reports/HISTORY.md`,
`operators/round1/`, `operators/round2/`. The reviews of round 2 are answered in `reports/RESPONSE_2.md`; §7
reports each of its twelve commitments.*

## 0. Summary

**The operator.** No trained model. In each frame: (1) colours are whitened by the frame's own covariance; (2)
every pixel votes for the orientation of its local edge or line with a weight equal to the surprise of its
contrast in that frame; (3) a visible statistic V measures how far the votes on a ring agree with the ring's
radius, and a thermal statistic Th adds a two-sided disc contrast and the same ring agreement on the thermal
display, both over 13 radii; (4) the thermal image is shifted by the one offset that best aligns it with the
objects the visible image answers; (5) the peaks of both statistics are candidates, and each reading becomes an
evidence, −ln of its tail probability under the law of the frame's own peaks; (6) the candidates are a mixture
of background and mines, fitted per frame with priors estimated across the January frames; (7) overlapping
candidates are one object, whose statistic is given its own law among the frame's objects, and a second mixture
gives the object the probability of being a mine; (8) the answered objects that hang together give the
probability that the mines were laid in a regular pattern, and with that probability the distance of an object
to the nearest of them, in units of their spacing, is one more evidence. The answer is every object with
probability at least ½.

**Result on the 217 January frames** (AP missed / AT missed / answers on no box): **90 / 61 / 142** (round 2:
91 / 62 / 138; sensors alone 116 / 98 / 114). The comparison fixed in advance to decide the count: +2 ± 12.8 at
the threshold, +0.8 ± 10.0 misses at equal answers on no box. **Round 3 did not lower the January count; the two
operators are indistinguishable on it.** Of the 142 answers on no box, 72 are on physical mines that have no box
in that frame.

**What round 3 changed is what the score means and what the operator does off the dev frames.**
- *The score is the probability of a mine at the level of the object*: objects at 0.49 are mines 51% of the
  time and at 0.70, 77% (round 2: 59% and 81%; §6.3). M had shown that round 2 owed its calibration to two errors
  that cancelled; the second is repaired by a law for objects (§4.9), the first no longer reaches the answer.
- *The spacing law is applied as far as a pattern is probable.* The test at the 5% level that we had committed
  to was built and measured; our own instruments showed that it switches the law off when evidence is weak
  (53 ± 16 more errors under a re-rendered thermal image), and it is replaced by the posterior probability of a
  pattern (§4.10, §7 R6).
- *The operator can say that a frame is empty*: 146 answers on composites without boxed mines, in 31 frames
  where round 2 answered in 79. The price: in frames with one to three mines it misses 12 more boxes of 386, three
  high-altitude dev frames get no answer, and where mines show weakly it finds fewer of them (§6.4).
- *Two of our own commitments were built, measured and withdrawn on the evidence of the instruments*: the test,
  and the position of an object at its best visible member (R8), which moved thermal-only objects off their
  place.

**What round 3 did not achieve.** Seven statements about the two statistics were built, each with its evidence
named in advance (model R weights, colour outliers, exclusive warm and cold states, palette position, the dome
at the frame's scale, a lightness extremum for small mines, two-illuminant colours). Four moved the views they
were built for; none is adopted (§7). The misses are where they were: one metal dome in morning shadow, one cold
metal AP mine at noon, plastic AP mines of 2–5 px, mines cut by the border, mines seen from above 25 m (§8). The
person of f0043, the most confident false answer of round 2, is still answered.

**What the instruments say for May** (§6.4, §9). A thermal image re-rendered by a camera's own plateau equalisation costs 86 to 156 AT mines of 1,364, nearly all in the
frosty morning; JPEG at quality 40 on the visible image costs 97 ± 24 errors. A mine that only the thermal image shows
is answered at half rate at 12 standard deviations of the clutter. With a quarter of each box covered AP recall falls
from 0.75 to 0.44 and AT recall from 0.96 to 0.93. A thermal display quantised to 16 levels produces 226 answers on no
box. Where round 3 and round 2 differ off the dev frames, round 3 answers less: it invents fewer mines in empty frames
and finds fewer weak ones.

**How far to trust the January count.** With all forty January-estimated numbers taken from two sessions and
applied to the third the count is 91 / 68 / 151: 17 ± 8.3 worse (§6.5). Held out against held out, round 3
answers more than round 2 and ranks the same.

**Rules.** Every constant is in §5 with its kind and origin; none was set by searching the error count. Every
number is produced by a script named in §10. No public copy of the data or of its annotations was sought.

## 1. What the referees found in round 2, and what changed

The round-2 report was wrong in the places below; `reports/RESPONSE_2.md` concedes each with its source and commits
to R1–R12. All twelve were built and measured (§7).

1. **Decisions were taken on differences of dev counts whose noise we had never measured** (M): its standard
   deviation is near 11, and most "not adopted" of round 2 meant "indistinguishable". The rule is replaced (§7).
2. **The posterior was calibrated by two errors that cancelled** (M): the margin of the evidence, and the maximum
   over the candidates of an object (§4.9, §6.3).
3. **The regularity "test" of the spacing law was not a test** (E, M). We built a test at the 5% level, found
   what it costs, and replaced it by a posterior probability (§4.10).
4. **"V is a chosen robust score" gave up too much** (M): its orientation part is the first harmonic of a
   likelihood ratio for a contaminated rim, and the cap is a crude form of the derived weight (§4.2, R4).
5. **§8.1 rested on a withdrawn figure** ("0.73 when wholly in shadow" is a size effect).
6. **The cause of the recolouring cost was in our own test**: clipping. In floating point no answer changes;
   the exposure is to outliers in the frame's weakest colour direction (R5).
7. **"The layouts are never in the operator" was false**: the prior on the number of mines comes from them.
8. **The layout was defective** (S): eight sites had no object under them; four morning AP mines were never
   boxed. Repaired (§2).
9. The most confident false answer is **a person**, not "equipment".
10. **The fusion works only for large mines** (M): in the two smallest bands the other sensor's reading is zero
    for most candidates inside boxes; the registration had not been measured on the delivered statistic (R7 a).
11. **The dome had no real trial** (P): we had a usable scale in the morning frames and did not use it (R9).
12. **The unit of the fit was drawn through one prior only, in the wrong form** (M) (R3).

Corrections of fact, all accepted; `reports/RESPONSE_2.md` §1 lists each with its source. Among them: the code
takes the larger of the predictive and the empirical evidence above the tail level; the degenerate point a = 1 is
removed by the prior, not by the structure; "median 0.00" of the spacing law was an identity and Proposition 9
must be conditional on the sensors' answer; seventeen numbers were of kind E, not eleven; "q_V mean 0.997" was a
mode; F128, F032 and F099 are answers to missed mines a few pixels outside their boxes; the tail constants were
reached by the count and are not neutral; the twenty mines with most misses carried 114 of 153, not 125; three
boxes hold no mine.

**What changed in the operator** (each in §4, each measured in §7): the priors of a and q are estimated on the
mines in view, not on the boxes, and weigh as c candidates per mine; the prior on the number of mines has its
mode at zero; the tail of a list has a shape per band; the thermal image is registered to the visible one in
every frame; an object has its own posterior, from the law of the frame's objects; the spacing law is applied
with the probability that there is a pattern, and has an honest far tail and an edge. **What did not change**:
the two statistics V and Th. Seven statements about them were built (R4, R5, R7 b, R7 c, R9, R10, R11); none is
adopted, each for a stated reason.

## 2. The images and the targets

**Sessions and heights.** f0001–f0075 morning, f0076–f0158 noon, f0159–f0217 afternoon. The AT box size runs from
7 to 59 px; height is not given. Twenty-one frames were taken from above about 25 m (AT box below 13 px),
f0190–f0197 from above about 40 m (S).

**The layout, repaired** (`work/r3/layout/`; R1 d). The frames of a session show the same mines again and again;
registering them from the boxes gives the physical sites. Eight sites of the round-2 layout were displaced
copies of border boxes or slips; they are removed by a stated rule, their boxes re-assigned, and two morning
places that were never boxed are entered as probable mines. Sites: 17 / 20 / 21 (the field holds 12 AT and 9 AP
per session: two morning mines and one noon mine are unaccounted for). A registered frame (185 of 217) has
**11.5 sites in view** (sd 4.65) and 8.1 boxes. Of 2,036 views of a site at least half an AT size inside the
frame, **470 have no box**: P(box | AT in view) = 0.98; for AP mines 0.13 in the morning, 0.62 at noon, 0.44 in
the afternoon, rising with size (`work/r3/tables/visibility_repaired.md`; S's table reproduced). **The target of
`PROBLEM.md` is therefore a mine conspicuous enough to be boxed**; the operator estimates the probability of a
mine, which is not the quantity counted, and every count of "answers on no box" below is split with the layout.
Three boxes hold no mine (f0014, f0044, f0048). The layout is an instrument of analysis, with one exception
(§5): the mean number of mines in view is in the operator.

**The visible image.** Straw and dormant grass; the morning is frosty with long blue shadows. At 15–20 m an AT
mine is a disc of 11–15 px with a rim of one or two pixels, an AP mine a dot.

**The thermal image.** A display: per-frame gain and a palette, three renderings in January; native resolution
half the frame's; offset from the visible image by a median 4.0 px (2.2 / 4.5 / 5.1 by session;
`work/r3/tables/th3_shift_accuracy.txt`). Each mine keeps one sign of contrast through a session, and the sign
follows the body's lightness (rank correlation −0.68 over 18 mines, S): plastic AT bodies are warm in the frosty
morning (96%), light metal bodies read cold at noon. No sign and no magnitude holds across sessions.

**The targets.** 1,763 boxes: 1,180 AT plastic, 184 AT metal, 276 AP plastic, 123 AP metal; 93 touch the border.

## 3. The model

*Background.*
- B1. The ground of a frame is a texture whose statistics can be estimated from the frame.
- B2. The texture is isotropic at the scale of a ring.
- B3. On background, what the two sensors show at a place is independent beyond their marginal laws.
- B4. Background objects fall anywhere in the frame.

*Mines.*
- M1 (rim). A mine is bounded by a closed regular rim; across it the visible image changes, as an edge or a thin
  line, along the radius. On a mine's ring a share of the pixels is rim and the rest is contaminated (M's model R).
- M2 (strong for the frame). The rim is among the stronger structures of the frame; how strong is estimated.
- M3 (thermal). The body differs from its surround in apparent temperature, with either sign, by an amount that
  can be nil: a mine may be silent in a sensor.
- M4 (size). Radii between 2 and 29 px.
- M5 (pattern). Mines do not overlap. With a probability that the frame's answers determine, they were laid in a
  regular pattern: then, given the sensors' answer, the distance to the nearest other mine, in units of the
  frame's own spacing, has a narrow law with a tail for the mine whose neighbour is unseen.
- M6 (evidence). Under the background law the tail probability p of a mine's statistic is small:
  p ~ Beta(a, 1), a < 1, when the mine shows.
- M7 (registration). The two images differ by one offset vector per frame.
- M8 (unit). A mine gives several candidates; they are one object, and the object is the unit of the answer.

*What we believed and the data refuted in round 3*: "the number of candidates of an object is evidence" (R2);
"warm and cold are two exclusive readings that share a rim" (R7 b); "a size law sharpens the answer once the
frame's scale is known" (R9); "a bright dot is a small mine" (R10); "a significance test is the gate of the
pattern" (R6 a); "an object is where its best visible candidate is" (R8).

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
frames and its mean is 0.64; with the anchors moved to random places its mean is 0.21.

**What else changed.** The far tail: round 2 mixed the log-normal with a uniform share η = 0.10; the dev frames
support no such share (the farthest of 1,504 answered boxes is at ρ = 2.5), and the bound of Proposition 9 takes
its place. The edge: the weight of the wide part is by border class, for the mine whose nearest neighbour is out
of view. The main group keeps a stray answer from setting the unit.

On dev (`work/r3/tables/gate_tests_final3__final5.txt`) the law admits 69 boxed mines, 23 mines without a box and 31 non-mines, and removes 6, 3 and 23. The growth is greedy; it is not a point-process posterior.

### 4.11 The answer

All objects are returned with score = final log-odds; **threshold 0**, posterior ½: the Bayes rule for "missed
mines + false answers" at equal costs *if the targets are the mines*. They are the boxed mines (§2); §6.2 gives
the triple along the threshold. If the model fails on a frame, `operator.py` answers nothing; no input we tried
raises (`work/r3/tables/op_check_final_r3.txt`).

## 5. Every constant, and where it comes from

Three kinds: **E** estimated from the dev data as a parameter of the model; **G** fixed by the geometry or
resolution of the images; **C** a convention, with its measured sensitivity. No constant was set by searching
the count of errors. Sensitivities are from `work/r3/sens.py` → `work/r3/tables/sens_final5.txt`: one constant
changed, nothing re-estimated; the difference of the sum against the final operator (90 / 61 / 142) with its
paired standard error. Rows marked *r1* were measured on the round-1 operator and not again.

| constant | value | kind | origin; what changes if it changes |
|---|---|---|---|
| radii; bands | 2·1.25^k, k = 0..12; 4 groups | G, C | mine radii from 5 m to above 40 m; step and grouping not varied |
| σ_v; σ_t | 1 px; 2 px | G | resolution of each image; *r1*: 1.4 px +45 |
| weight cap | 5 nats | C | the derived weight flattens at 5–7 nats (§4.2); *r1*: cap 3 +29, cap 8 −19 |
| ring half-width; annulus; quantiles of ℓ_r | 0.75 px (thermal max(1, 0.15r)); 1.3r–2r; 0.90, 0.99 | C | *r1*: half-width 0.5 px +5, 1.25 px −7; quantiles −3 |
| peaks; reading window | 400 per list, 5×5 maxima, disc exclusion; r_b/3 px | C | *r1*: 250 peaks +5 |
| grey test; palette scalar | channels within 4 levels; R + G + B·clip((G − 160)/60) | C | its unequal slope is an error of the model (§6.4) |
| offset search | |t| ≤ 10 px; at least 3 visible answers | C | median |t| 3.2 px on dev, the bound is reached; 3 after S |
| tail of a list | top 30%, at least 40 values | C | 20%: +4 ± 9.7; 40%: −1 ± 10.4; 25 or 60 values: no change |
| censored share | largest 30% | C | 50%: 88/65/177 (**+37 ± 9.4**); 10%: 101/70/114 (−8 ± 4.8): not neutral (M), not moved |
| **tail shapes** | V 1.01, 1.03, 1.04, 1.10; Th 1.11, 1.07, 1.02, 1.08 | **E** (8) | non-mine peaks of registered frames (`work/r3/tailshape.py`); all 1: 88/67/129 (−9 ± 5.8); +0.03: 76/57/166 (+6 ± 7.6); −0.03: −2 ± 6.1 |
| shortest list; tied tail | 5 values; fewer than max(5, 0.2m) distinct | C | guards for degenerate images |
| s_ref | 2 nats | C | 1.5: +1 ± 4.1; 3: +6 ± 4.8 |
| **prior of a_V, a_Th** | Gamma(8.18, 88.99), Gamma(1.84, 9.24) | **E** (4) | law across the 185 registered frames of the per-frame maximum-likelihood value on the mines in view, boxed or not (`work/r3/hyper.py`): a_V mean 0.092, sd 0.032; a_Th mean 0.200, sd 0.147 |
| **prior of q_V, q_Th** | Beta(3.90, 1.30), Beta(2.72, 2.31) | **E** (4) | same: q_V mean 0.906, sd 0.143; q_Th mean 0.568, sd 0.247. Both priors at half weight +2 ± 4.4, double −4 ± 4.9, a tenth +5 ± 9.2. Flat predictive prior for q_V (M): 80/49/248 (**+84 ± 17.7**; §6.4) |
| **candidates per mine c** | 3.48 | **E** (1) | Σ candidate posteriors / Σ object posteriors, self-consistent; 2.5: +6 ± 4.2; 4.5: −5 ± 3.8; 1: +4 ± 7.4 |
| **mean number of mines in view** | 11.5 (rate 0.0867) | **E** (1) | repaired layout; the exponential form is the model's (§4.8). 5.8: 95/65/126 (−7 ± 5.2); 23: 85/57/157 (+6 ± 6.0) |
| band pseudo-count | 0.25 mines | C | 0.1: −4 ± 3.7; 1: +2 ± 6.9 |
| thermal q ordered by band | non-decreasing | C | free: 100/63/139 (+9 ± 4.9) |
| EM; clips | starts (0.3, 0.8, 0.01), (0.9, 0.5, 0.001); 10⁻⁴; 300; a ∈ [0.001, 1]; q ∈ [0.02, 0.999]; π ≤ 0.3 (candidates), 0.5 (objects) | C | same point from both starts in 217 frames; no clip active at a fitted point |
| link level | L ≥ −2 | C | −1: −2 ± 1.9; −3: −1 ± 2.9 |
| **object priors** | a ~ Gamma(10.32, 140.7); q ~ Beta(3.62, 1.21) | **E** (4) | per-frame maximum likelihood on the objects of the mines in view: a mean 0.073, sd 0.023; q mean 0.926, sd 0.134. Half weight −3 ± 2.4; double −6 ± 3.9; a tenth +6 ± 6.2 |
| passes of the object law | 1 | C | none: 104/76/92 (**−21 ± 10.1**); two: 85/58/164 (+14 ± 7.8); §4.9 |
| object EM | start (0.3, 0.8, 10/m); 200 iterations; fewer than 5 objects: no answer | C | at most 40 iterations on dev |
| position | founder | C | best visible member (R8): +1 ± 3.8 here; −5 ± 3.3 in its favour with everything re-estimated (§7) |
| spacing: main group | at least 4, linked at 3 spacings | C | 3: no change; 6: **+5 ± 2.2**; 2 spacings: −4 ± 3.0; 4: +5 ± 3.2 |
| **law of ln cv on a pattern** | N(−2.46, 1.16) for n < 6; N(−1.71, 0.60) for n ≥ 6 | **E** (4) | main groups of the 189 dev frames that have one (`work/r3/hyper.py: pattern_law`) |
| spacing: prior of a pattern; cap of its likelihood ratio | ½; 400 | C | prior 0.1: 91/71/137 (+6 ± 6.4); 0.25: +6 ± 3.8; 0.75: 83/61/141 (−8 ± 5.9); cap 20: −2 ± 1.9; the test at 5% instead: +3 ± 8.4 (laws unchanged) |
| **spacing laws** | §4.10 | **E** (14) | `work/r3/hyper.py: spacing_laws` |
| spacing: grid, bin, passes, floor of e | 4 px, 0.1, 6, −30 nats | C | one pass: +5 ± 3.4; one law for all objects: 99/71/157 (**+34 ± 9.3**); no law: +35 ± 15.4 |
| threshold | log-odds 0 | model | §6.2 |

**Forty numbers of kind E** (round 2: seventeen). §6.5 measures the operator with all of them estimated on two
sessions and applied to the third. The mean number of mines is the one place where the layout, an instrument
built from the targets, enters the operator.

Numerical conventions of `model.py` not in the table, none varied: the covariance on every ninth pixel; ranks by
a histogram of 4,096 bins; ℓ_r on every third pixel; reflected padding; pre-selection of 2,400 maxima per list;
smoothing and pseudo-count of the background histogram of ρ; fallback to the whole frame if a border class has
fewer than 50 grid points; minimum weights of the weighted list law; the simulation's seed and whole-pixel hard
core; at most 5,000 rows returned; the `except` of `operator.py` (§4.11).

## 6. Evidence

All counts are triples AP missed / AT missed / answers on no box on the 217 dev frames (399 AP and 1,364 AT
boxes), by `work/lib/evalmines.py` as in `PROBLEM.md`. The three counts are added only where "sum" or
"equal-cost count" is written. "± x" is the paired block-bootstrap standard error of a difference (§7).

### 6.1 Result

| | AP missed | AT missed | on no box | morning | noon | afternoon |
|---|---|---|---|---|---|---|
| sensors only (before the spacing law) | 116 | 98 | 114 | 22 / 77 / 56 | 62 / 2 / 29 | 32 / 19 / 29 |
| **final operator** | **90** | **61** | **142** | 19 / 42 / 64 | 50 / 2 / 29 | 21 / 17 / 49 |
| round 2 | 91 | 62 | 138 | 21 / 44 / 67 | 48 / 3 / 18 | 22 / 15 / 53 |

Final against round 2: +2 ± 12.8 on the sum; indistinguishable (§7). Spacing law against none: −35 ± 15.4 at the
threshold and −47.9 ± 11.7 misses at the matched point; it finds 26 AP and 37 AT boxes more and adds 28 answers
on no box. Of the 142 answers on no box, **72 are on a physical mine that has no box in that frame**, 66 on no
site of the layout (35 of them at eleven places answered in several frames, §8.3) and 4 in frames that could not
be registered. Recall by class (round 2 in brackets): AT plastic 0.98 [0.97], AT metal 0.83 [0.83], AP plastic
0.81 [0.82], AP metal 0.69 [0.67]. Three frames get no answer (f0164, f0191, f0195; §8.1 e). The operator
takes 1.8 s per frame (at most 2.1 s; 0.37 GB) alone on this machine; the limit is one minute.

### 6.2 The triple along the threshold

| log-odds | posterior | AP missed | AT missed | on no box | of which: mine without box / no site / unregistered | sum |
|---|---|---|---|---|---|---|
| +3 | 0.95 | 163 | 138 | 22 | 14 / 5 / 3 | 323 |
| +2 | 0.88 | 141 | 116 | 34 | 22 / 9 / 3 | 291 |
| +1.5 | 0.82 | 129 | 100 | 52 | 38 / 11 / 3 | 281 |
| +1 | 0.73 | 119 | 90 | 70 | 47 / 20 / 3 | 279 |
| +0.5 | 0.62 | 107 | 75 | 93 | 58 / 32 / 3 | 275 |
| **0** | **0.50** | **90** | **61** | **142** | 72 / 66 / 4 | **293** |
| −0.5 | 0.38 | 66 | 53 | 229 | 97 / 127 / 5 | 348 |
| −1 | 0.27 | 54 | 46 | 360 | 128 / 224 / 8 | 460 |

The equal-cost count against boxes is lowest near +0.5 (275), 18 below the model's threshold; in round 2 it was
9 below. This is what §2 predicts: between log-odds 0 and +1 the operator makes 72 answers on no box, 25 of them
on mines without a box, to find 58 boxes. An operator calibrated for mines answers more than the boxes reward.
We do not shift the threshold: a shift chosen on two sessions did not transfer to the third (round 2, M), and
the annotation of May is unknown. At 138 answers on no box the operator misses 90 / 62 (round 2: 91 / 62).

### 6.3 Are the probabilistic claims true?

"Mine" below means a physical mine of the repaired layout, boxed or not, in the 185 registered frames
(`work/r3/calib.py` → `work/r3/tables/calib_final5.txt`, after M's two-level table). Mean posterior → share on a
mine; n objects in brackets.

| posterior bin | candidates | objects, sensors only | **objects, final** | morning / noon / afternoon (final) | round 2, final |
|---|---|---|---|---|---|
| 0.05–0.20 | 0.10 → 0.39 | 0.09 → 0.08 | 0.09 → 0.07 (2,334) | 0.09 / 0.06 / 0.04 | |
| 0.20–0.40 | 0.28 → 0.68 | 0.28 → 0.31 | 0.28 → 0.28 (358) | 0.35 / 0.29 / 0.19 | 0.28 → 0.24 |
| 0.40–0.60 | 0.49 → 0.86 | 0.49 → 0.56 | **0.49 → 0.51** (154) | 0.48 / 0.59 / 0.47 | 0.50 → 0.59 |
| 0.60–0.80 | 0.70 → 0.90 | 0.70 → 0.70 | **0.70 → 0.77** (98) | 0.93 / 0.68 / 0.63 | 0.69 → 0.81 |
| 0.80–0.95 | 0.89 → 0.96 | 0.89 → 0.94 | 0.88 → 0.92 (106) | 1.00 / 0.80 / 0.90 | 0.88 → 0.92 |
| 0.95–0.99 | 0.97 → 0.99 | 0.97 → 0.97 | 0.98 → 0.97 (104) | 0.98 / 0.97 / 0.97 | |

1. **Candidates are not calibrated** (0.49 → 0.86): a mine has several candidates and each is judged as if
   alone. This is the first of the two errors M found; it is still there, and by Proposition 10 it no longer
   reaches the answer.
2. **Objects are calibrated to within about 1.5 binomial errors** of each bin (0.04 at n = 154) from 0.05 to
   0.95. In round 2 the same table read 0.50 → 0.59 and 0.69 → 0.81. This is what the object law (R2) was built
   for, and it is the measurable gain of round 3.
3. **Per session it holds less well**: morning objects between 0.6 and 0.95 are mines more often than they say
   (0.93 at 0.69, n = 41), afternoon objects at 0.2–0.4 less often (0.19). The priors pool three sessions.
4. **The share on a *boxed* mine** at posterior 0.4–0.6 is 0.32, at 0.6–0.8 0.54, at 0.8–0.95 0.68: against
   boxes the same objects are over-confident by 0.2. This is the fact of §6.2.
5. The level-2 margin is not calibrated (§4.7). B3 was checked in round 2 and not again.

### 6.4 Off the dev frames: composites, altered inputs, instruments

Each row is the final operator on a transformed copy of the dev frames, with the paired difference from round 2
on the same frames (`work/r3/final/harness_pairs.py`; its blocks give ± 13.1 where `lab.py` gives ± 12.8).

| input (217 frames) | AP missed | AT missed | on no box | sum | round 2 | round 3 − round 2 (sum) |
|---|---|---|---|---|---|---|
| dev frames | 90 | 61 | 142 | 293 | 91/62/138 | +2 ± 13.1 |
| thermal as grey = arc length along the palette | 85 | 79 | 136 | 300 | 98/81/128 | −7 ± 15.1 |
| the same, polarity inverted | 84 | 79 | 137 | 300 | 98/81/128 | −7 ± 15.5 |
| thermal quantised to 16 levels | 86 | 53 | 226 | 365 | 91/57/150 | +67 ± 44.5 |
| thermal as grey = normal scores | 95 | 137 | 127 | 359 | 98/117/117 | +27 ± 17.9 |
| thermal as grey = ranks (256 levels) | 104 | 213 | 94 | 411 | 102/188/111 | +10 ± 16.6 |
| thermal saturated over 30% of the frame | 110 | 227 | 84 | 421 | 105/189/102 | +25 ± 14.7 |
| thermal constant | 103 | 248 | 85 | 436 | 103/226/97 | +10 ± 13.4 |
| camera rendering: control (linear) | 82 | 86 | 131 | 299 | 98/81/130 | −10 ± 16.7 |
| camera: warm area 20%, plateau equalisation, linear share 50% | 96 | 163 | 119 | 378 | 98/137/108 | +35 ± 19.3 |
| camera: warm area 40%, linear share 50% | 85 | 147 | 116 | 348 | 100/134/114 | +0 ± 13.8 |
| camera: warm area 20%, linear share 0 | 109 | 210 | 98 | 417 | 102/190/104 | +21 ± 15.8 |
| camera: warm area 40%, linear share 0 | 100 | 217 | 96 | 413 | 101/181/111 | +20 ± 20.0 |
| visible: contrast halved | 85 | 67 | 149 | 301 | 104/67/136 | −6 ± 17.7 |
| visible: gamma 0.6 | 90 | 57 | 165 | 312 | 116/67/127 | +2 ± 12.9 |
| visible: Gaussian blur of 1 px | 97 | 79 | 162 | 338 | 109/66/139 | +24 ± 16.1 |
| visible: logarithm log(1 + I/16) | 117 | 56 | 180 | 353 | 131/66/140 | +16 ± 13.2 |
| visible: recoloured towards green and clipped | 100 | 67 | 170 | 337 | 106/71/192 | −32 ± 19.6 |
| visible: JPEG quality 40 | 128 | 125 | 137 | 390 | 149/117/128 | −4 ± 10.8 |

- **Rendering of the thermal image.** A grey image proportional to the position along the palette costs 18 ± 7 AT mines
  (+7 ± 11 on the sum); inverting its polarity changes two answers, through the 8-bit rounding of the test. Normal scores
  cost 76 AT mines, 256 equal-frequency ranks 152, saturation over 30% of the frame 166, a constant thermal image 187,
  and a camera's own plateau equalisation (S) 86 to 156: **the thermal statistic depends on the rendering** (M), and
  round 3 did not change that. Against round 2 the sums are inside two standard errors, but the split moved: on the
  five most degraded renderings round 3 misses 20 to 38 more AT mines (each beyond two standard errors) and makes 6
  to 18 fewer answers on no box: the prior with its mode at zero, priced below.
- **Thermal quantised to 16 levels**: **226 answers on no box** (round 2: 150; +76 ± 43). Sixty-one of them are in three
  frames from above 40 m (f0193, f0195, f0196; round 2: 15): the plateaus of the quantised display make compact thermal
  dots, and an object that only the thermal image shows now pays 2.9 nats for visible silence where it paid 6.4.
- **Visible image.** Contrast halved +8 ± 10; gamma +19 ± 14; blur of one pixel +45 ± 15; logarithm +60 ± 15; recoloured
  and clipped +44 ± 11; JPEG at quality 40 +97 ± 24 (64 AT mines). Against round 2 every row is inside two standard
  errors on the sum; AP misses fall in every row (by 6 to 26) and answers on no box rise under gamma and the
  logarithm (+38 ± 8, +40 ± 12).

**Composites without boxed mines** (every box covered with texture of its own frame;
`work/r3/tables/r3_composites_final5.txt`). 146 answers in 31 of 217 frames, 0.67 per frame (round 2: 149 in 79
frames); by session 1.64 / 0.02 / 0.36; from above 25 m 0.15. Of the 146, 42 are on mines that never had a box
in that frame and are still there, 5 on a covered box, 83 on no mine, 16 in unregistered frames: **0.38 answers
on no mine per mine-free frame**. The morning carries them: an AP mine in view there has a box 13% of the time,
so a "mine-free" morning composite is not mine-free. Prior at half weight 155 answers, at double weight 129.

**Composites with 1–3 boxes kept** (194 frames; 93 AP, 293 AT). 32 / 31 / 99; round 2 28 / 23 / 102: AP
+4 ± 1.7, AT +8 ± 3.7. **Worse in misses, outside two standard errors**: recall with 1 / 2 / 3 boxes kept is
0.75 / 0.83 / 0.87 (round 2: 0.78 / 0.87 / 0.89) and 17 frames get no answer (9).

**The prior on the number of mines is a trade, and the instruments price both sides.** With the Gamma law of
January's sites in the consistent unit (mode 9.7 mines) the operator gives 26 / 20 / 168 on the few-mine
composites and 388 answers on the mine-free ones (`r3_composites_ref3.txt`). With the exponential law: 32 / 31 /
99 and 146. On the transformed sets (`ladder_instr_*.txt`, the step from one prior to the other): camera
rendering AT +27 ± 7.3, answers on no box −23 (sum +7 ± 11.4); rank rendering AT +23 ± 6.8 (sum +3 ± 10.8);
visible image fully covered at the mines, **AT +91 ± 19.5**. A prior with its mode at zero does not invent
mines where there are none, and does not find weak ones where there are some. We chose not to invent; a reader
who is sure that every May frame is over the mines should prefer the Gamma law.

**Implants** (R1 b; `work/r3/tables/instr_final_r3_implants.md`; 73 frames, 292 discs per cell, placed at random among the
frame's real mines; contrast c in standard deviations of the local clutter; share of discs answered).

| disc | c = 4 | 8 | 16 | 32 | −8 | −16 | half found at |
|---|---|---|---|---|---|---|---|
| thermal, AT size | 0.01 | 0.25 | 0.66 | 0.77 | 0.22 | 0.66 | 12.2 (cold 12.4) |
| the same, round 2 | 0.01 | 0.18 | 0.63 | 0.76 | 0.15 | 0.58 | 13.1 (cold 14.1) |
| the same, flat predictive prior of q_V (M) | 0.02 | 0.37 | 0.72 | 0.83 | 0.33 | 0.75 | 10.3 (cold 10.6) |
| thermal, AP size | | 0.01 | 0.14 | 0.24 | | | above 32 |
| visible, AT size | 0.00 | 0.19 | 0.74 | | | | 11.8 (morning 7.6) |

A mine that only the thermal image shows is answered at half rate at 12 clutter standard deviations, and at AP
size hardly at all. The fitted q_V falls from 0.95 to 0.76 as the discs grow strong. M's predictive form of the prior of q_V (visible silence then
costs 1.6 nats) finds the discs at 10 standard deviations, and on the same 73 frames makes 76 answers on no box
where the operator makes 43; on the dev frames it gives 80 / 49 / 248 (+84 ± 17.7). Both forms are measured, as
M asked: January can price the second and cannot say what share of May's mines would need it.

**Partial cover** (P; `instr_final_r3_cover.md`; a fraction p of each box replaced by strips of the frame's own
texture, 73 frames). AP recall 0.75, 0.44, 0.28, 0.23, 0.23 and AT recall 0.96, 0.93, 0.83, 0.70, 0.61 at
p = 0, 25, 50, 75, 100% (round 2: AP 0.73, 0.44, 0.28, 0.21, 0.27; AT 0.96, 0.92, 0.83, 0.72, 0.67). Round 2's
"V degrades in proportion and not by a cliff" is true of AT mines; an AP mine loses two fifths of its recall
with the first quarter covered. With the box fully covered round 3 is worse than round 2 (+27 ± 9.6; AT
+24 ± 9.7). The ladder on that set (217 frames, `ladder_instr_cover_100.txt`) puts AT +91 ± 19.5 on the
exponential prior and AT +14 ± 4.7 on the registration, which then aligns the thermal image to visible answers
that are clutter; the probability of a pattern gives back 30 ± 12.1 and the founder's position 22 ± 6.0.

**Camera rendering** (S; rows of the table). Morning AT misses go from 42 to 124–190; noon and afternoon lose
almost nothing (AT 2–3 and 21–25 against 2 and 17): the warm plastic bodies of the frosty morning are the hot
tail that an equalised display compresses.

### 6.5 What the dev-estimated numbers owe to the frames they are tested on

`work/r3/loso.py` estimates all forty numbers of kind E on two sessions and answers the third.

| held-out session | sensors only | final | same, all-frames estimates |
|---|---|---|---|
| morning | 22 / 82 / 57 | 20 / 49 / 67 | 19 / 42 / 64 |
| noon | 64 / 2 / 36 | 51 / 2 / 34 | 50 / 2 / 29 |
| afternoon | 32 / 19 / 30 | 20 / 17 / 50 | 21 / 17 / 49 |
| all | 118 / 103 / 123 | 91 / 68 / 151 (310) | 90 / 61 / 142 (293) |

**The held-out count is higher by 17 ± 8.3** (@138 +12.6 ± 5.6): the dev count of this operator is optimistic
by about that much; round 2's was by 9, with seventeen numbers. One family at a time replaced by its two-session estimate (`work/r3/final/loso_parts.py` → `loso_parts_final5.txt`): spacing laws +9 ± 4.3; candidate priors and c 0 ± 5.1; mean number of mines −1 ± 0.9; tail shapes −4 ± 4.3; object priors −6 ± 3.7. Only the spacing laws, eighteen numbers with the law of the pattern, lose on their own, and the parts do not add up to the whole. Priors at half or a quarter of their weight give 314 and 318 held out: weaker priors do not transfer better. Without tail shapes: 304 held out (284 in sample).

Held out against held out (`loso_final5_pairs.txt`; round 2 by a re-run of its script that gives 108 / 76 / 116
where the round-2 report had 103 / 70 / 127, same sum, from a configuration whose cache is gone): **round 3
minus round 2, +10 ± 13.3 at the threshold** (AP −17 ± 9.5, AT −8 ± 4.9, answers on no box +35 ± 13.3); @138
−4.6 ± 11.1. Held out, round 3 finds 25 more boxes and answers 35 more times on no box; ranked at equal answers the two are
indistinguishable. Not covered: the conventions of §5, and that all three sessions are one field in one month.

### 6.6 Sensitivity

The table of §5 gives every row. Beyond two standard errors against the final operator, upward: the censored
share at 50% (+37), one spacing law for all objects (+34), a main group of at least 6 (+5); downward: no pass of
the object law (−21 ± 10.1). Four more rows lower the count by 1.5 to 1.9 standard errors; each says "answer
less", which is §6.2 again. We move none: each is a January number, and choosing among forty-three rows by the
count is the search the rules exclude.

## 7. The twelve commitments: what was built, what was measured, what was decided

**The rule** (stated in the rebuttal before any measurement). A change is a statement of the model. It is decided
by evidence that speaks of that statement: the objects it was built for, the calibration at the level where it
acts, the instruments of R1. The dev triple is the outcome, reported with the paired standard error of its
difference (blocks of ten consecutive frames within a session; `work/r3/lab.py: boot`, after M's
`reviews/m2_boot.py`), at the threshold and at the matched point fixed in advance: misses at 138 answers on no
box ("@138"). Inside two standard errors a difference is **indistinguishable** and decides nothing; the
statement is then adopted if its own evidence supports it and no instrument shows harm.

**The one comparison that was to decide the count** (pre-stated): the final operator against that of round 2.
**+2 ± 12.8 at the threshold (AP −1 ± 6.3, AT −1 ± 4.7, answers on no box +4 ± 11.1; by session −7 ± 9.4,
+12 ± 7.3, −3 ± 5.4); +0.8 ± 10.0 misses @138. Indistinguishable.** Resampling physical mines instead of frames:
missed boxes −2 ± 6.1. Round 3 did not lower the count. What it changed is what the score means (§6.3) and what
the operator does off the dev frames (§6.4).

**The ladder** (`work/r3/tables/ladder_inf.txt`, `cmp_*.txt`; at each step every dev-estimated number
re-estimated).

| step | triple | against the step before | @138 |
|---|---|---|---|
| 0. round 2 | 91 / 62 / 138 | | 153 misses |
| 1. R3: unit through every prior; priors on the mines in view | 99 / 69 / 122 | −1 ± 7.4 | +2.9 ± 6.5 |
| 2. R2: tail shape per band | 98 / 64 / 154 | **+26 ± 6.8** | +8.6 ± 6.6 |
| 3. R2: object posterior (§4.9) | 87 / 63 / 166 | 0 ± 12.7 | −5.9 ± 6.4 |
| 4. R8: object at its best visible member | 85 / 62 / 161 | −8 ± 4.5 | −2.3 ± 3.2 |
| 5. R6: main group, laws with tail and edge (round-2 gate) | 83 / 61 / 143 | **−21 ± 10.2** | −10.9 ± 5.7 |
| 6. R6: the test at 5% | 93 / 64 / 141 | +11 ± 8.4 | +11.0 ± 6.4 |
| 7. R3: exponential prior on the number of mines | 96 / 66 / 134 | −2 ± 8.6 | +6.0 ± 4.4 |
| 8. R7 a: registration | 90 / 66 / 148 | +8 ± 10.4 | +0.9 ± 8.9 |
| 9. R6: probability of a pattern in place of the test | 89 / 63 / 146 | −6 ± 6.9 | −7.4 ± 4.5 |
| 10. R8 removed: object at its founder (= final) | 90 / 61 / 142 | −5 ± 3.3 | −2.6 ± 1.5 |

Steps 4 and 6 were adopted and later removed or replaced, each after an instrument spoke (R8, R6 a).

**R1. Instruments.** Built: (a) the bootstrap, by frame blocks and by physical mine; (b) implants
(`work/r3/tests/instruments.py`): a disc at the frame's AT or AP size, in either image, at graded contrast in
units of the local clutter's standard deviation, among the frame's real mines (P); (c) a camera rendering (S):
the January scalar with a warm area over 20 or 40% of the frame, re-rendered by plateau equalisation with a
linear share of 0 or 50%; partial cover (P); (d) the layouts repaired (§2); (e) every number of this report is
in a file (§10). Results in §6.4. **The instruments changed two decisions** (R6 a, R8).

**R2. The posterior of an object.** M's two-level table reproduced on the round-2 run: candidates 0.49 → 0.84,
objects 0.49 → 0.59. Then:
- *The margin per band* (§4.6). The labelled shapes exceed 1 in every band and are stable with a session left
  out. On the round-2 objects the step costs +26 ± 6.8 (32 more answers on no box); with the object law above it,
  removing the shapes changes the final operator by −9 ± 5.8 in sample and −6 held out (§6.5): Proposition 10
  absorbs most of it. **Adopted** as the measured law of background peaks.
- *The censored count from the fit*: indistinguishable, calibration not better. Not adopted.
- *Level 3 as committed*, "ranked among the frame's objects of the band": 245 misses @138 against 201 with the
  maximum; a mine seen at 6 px competes in a list of some 150 objects whose tail the mixture cannot estimate.
  **Refuted as committed.**
- *Pooled over the frame*: the ranking of the maximum, under-confident (0.49 → 0.75) because "all objects"
  includes the mines; *with one pass of deconvolution* 0.49 → 0.50, 0.70 → 0.76. **Adopted**: the gate the
  commitment named.
- *Grouping by geometry before the fit* (M): 215–220 misses @138. *The number of candidates of an object as
  evidence*: 1,064 answers on no box (tufts and shadows have as many candidates as mines). *An evidence-only
  statistic with the prior at the object level*: over-confident (0.49 → 0.26). **Refuted or not adopted.**

**R3. The unit through every prior.** Built as M derived it (§4.8). c is defined once (Σ candidate posteriors /
Σ object posteriors, self-consistent at 3.48). The priors of a and q are estimated on one population, the mines
in view, boxed or not: q_V has mean 0.91, not a mode at 0.997. Dev −1 ± 7.4. Composites with the prior at half
and double weight: §6.4. Can the frame say it is empty? Weakly: the gain of the object mixture over "no mines"
is larger on a dev frame than on a mine-free composite with probability 0.98. The session-out test re-estimates
c and the mean number of mines (§6.5).

**R4. Model R for the visible statistic** (`work/r3/tables/modelR_results.md`). Own evidence, for: held-out
likelihood of ring orientations better than ε = 1 in six cases of six; missed views of noon:15 17 → 10, of
morning:10 28 → 24. Count: 92 / 61 / 140, −11 ± 12.1 (@138 −10.3 ± 10.1); held out −21 ± 13.2: indistinguishable,
leaning for. Instrument: **under JPEG at quality 40 it is worse by +25 ± 8.5** on 73 frames (`r4_stress.txt`),
and it loses AT mines in the frames above 25 m (14 → 20). **An instrument named in advance shows harm: not
adopted.** A reader who holds that May's frames are compressed no more than January's would adopt it.
The energy term, with the law of ring means from the frame's rings: +27 ± 10.

**R5. Outliers in the colour metric** (`work/r3/tables/colour3_results.md`). E's decomposition: recolouring in
floating point changes nothing; rounding −2 ± 4.7; clipping +53 ± 12.4. (a) *Pixels at the rails left out of the
moments*: no effect (181 → 178 answers on no box on the clipped set). *And their votes set to zero*: +91 ± 18 on
dev, morning AT misses 48 → 112: 95% of the morning boxes contain a saturated pixel, the mine's highlight.
**Harmful.** (b) *Winsorising the whitened deviation* at the level of the frame's 13 most deviant pixels: clipped
set 181 → 177; dev −9 ± 4.1 with the reference priors, +5 ± 3.3 re-estimated (`remeasure_final.txt`): the 2.2
standard errors were chance. At the 99.9% quantile: 167, at +10 ± 3.4 AP misses. A robust covariance: nothing.
**None adopted: no form removes the exposure it was built for.**

**R6. The spacing law** (`r6_final3.txt`, `gate_tests_final3__final4.txt`, `ladder_instr_*.txt`,
`cfg_on_sets_final3__final4.txt`, `gate_tests_final3__final5.txt`).
- (a) *The test at 5%*, as committed, level fixed in advance and not moved. The law then applies in 117 frames
  (round-2 gate: 186); price on dev +17 ± 7.4. Its price off dev was found by the instruments: with the thermal
  image re-rendered as a camera would, the operator with the test lost 38 ± 14.3 more than round 2 had, and the
  ladder run on that set puts **+53 ± 16.1 on the test alone** (+50 ± 16.5 on the rank rendering): with fewer
  anchors the test cannot reject randomness. **Built, measured, and replaced** by the posterior probability of
  a pattern (§4.10). Against the test: dev −6 ± 6.9 (@138 −7.4 ± 4.5); camera rendering −19 ± 8.6; rank
  rendering −24 ± 10.6; visible image covered −30 ± 12.1; held out −13 ± 7.5 (@138 −13.1 ± 4.3); composites unchanged.
- (b) *Anchors without a pattern* (final operator unless said). Anchors moved to as many random non-overlapping
  places: 122 / 99 / 123 against 116 / 98 / 114 without the law (+16 ± 4.5; P₁ has mean 0.21); with the test,
  +6 ± 2.4; with the round-2 gate and the laws of the test, 133 boxed mines removed. Anchors sheared and
  staggered into another pattern: 103 / 87 / 138 (with the test 112 / 100 / 125). M's mirror test (unanswered
  objects mirrored through the centre): 30 non-mines admitted against 31 at the true positions, 7 boxed mines
  against 69: **the non-mines the law admits are the chance rate; its mines are real.**
- (c) *The edge.* One weight for all border classes: +1 ± 0.9, and the same admissions of unanswered boxed mines
  near the border (3 of 11, 7 of 15; measured with the test). The border loss M measured is not repaired: there
  the mines lack candidates, not prior. Kept as the model's statement.
- (d) *The far tail and the foreign body.* Under the test the person of f0043 was refused (+12.8 → −17.2); under
  the probability it is answered again (+9.7; §8.3): **the remedy of round 3 for this object did not survive the
  replacement of the test.** The round-2 law removed 14 boxed mines that the sensors answered; the present one
  removes 6. S's third population (8·10⁻⁴ per mine): built; no answer changes on dev; not in the operator.
- (e) Proposition 9 is conditional (§4.10). By session the law is worth −30 ± 14.0, −12 ± 6.0, +7 ± 2.2: **the
  afternoon is still a net loss**.
- (f) *With and without the law*: 116 / 98 / 114 without, 90 / 61 / 142 with: −35 ± 15.4 at the threshold;
  −47.9 ± 11.7 misses @138. It admits 92 mines for 31 non-mines.

**R7. The thermal sensor** (`work/r3/tables/thermal3_results.md`, `th3_pairs.txt`).
- (a) *Registration*, ungated, on the delivered statistic: §4.4. Count +8 ± 10.4, @138 +0.9 ± 8.9; answers on no
  box +14 ± 6.9; missed views of morning:6 9 → 5, of afternoon:14 6 → 4, of noon:15 17 → 15, of morning:10
  28 → 31. **Adopted**: the statement is M7, the offset is found, the count indistinguishable.
- (b) *Warm and cold as exclusive states*, each one-sided with its own lists and q, likelihood ratio
  (1 − q_w − q_c) + q_w LR_w + q_c LR_c (M), on top of the object level and the registration: **+44 ± 18.1; @138
  +63.7 ± 14.7: worse.** Noon:15, the site it was built for, goes from 17 missed views to 21; the morning loses
  28 ± 16.6 AT mines. Diagnosis, tested with a signed rim term (still +29.2 ± 11.2 @138): the two states share
  the rim term of Th, and the exclusive form charges a warm mine for the cold evidence of its own rim. As
  alternatives inside one sensor: noon:15 17 → 12; +12 ± 15.8; morning AT misses +10 ± 6.5, beyond the one
  standard error stated in advance as the limit. **Not adopted.**
- (c) *Palette position* in place of τ: exclusive +6 ± 18.6 against the same form with τ; alternatives
  −12 ± 16.1, morning AT +13 ± 5.1. **Not adopted.** M's argument (the reference owes morning mines to the
  stretched hot end of an arbitrary scalar) is confirmed as a fact and does not make the palette position
  better: the morning's warm bodies are where τ is steep.

**R8. Where an object is.** Built: the object at its best visible member. Before the registration: −8 ± 4.5.
After it the cause is mostly gone, as the commitment anticipated: M030 (E's F032) and the strap of afternoon:3
(F128, a slip of the target by S's reading) are found with either placement, M129 (F099) with neither; with the
chain re-estimated the founder's position gives 90 / 61 / 142 against 89 / 63 / 146, −5 ± 3.3. And the implants
showed harm (`instr_final_r3_founder_implants.md`, `instr_r3_visible_implants.md`): of 292 thermal-only discs at
32 clutter standard deviations the operator found 56% with R8 and 77% at the founder; any visible peak inside
the object's extent, however weak, moved the answer off the disc. On the transformed sets
(`cfg_on_sets_final4__final5.txt`) the founder's position gives −22 ± 6.0 with the visible image covered,
+2 ± 3.3 under the camera rendering and +8 ± 3.3 under the rank rendering, the one reading against it. **Built,
measured, removed.**

**R9. The frame's scale, used once properly.** Two passes: k̂ from the answered objects of the first; in the
second, a dome statistic (radially organised lightness) read at k̂ only is a second evidence of the visible
sensor (`dome3_results.md`, `r9_runs.log`). Own evidence: morning:10 missed 28 → 24. Count: +28 ± 14 @138; P's
halves apart: dome present raising only +28 ± 12, dome absent lowering only +44 ± 18. The size prior in place of
the free band shares: 197 misses @138 against 157 (a prior that differs between candidates breaks the list law
of §4.9). Re-estimated under the final inference: +19 ± 15.0, @138 +22.5 ± 14.2. **Not adopted.**

**R10. The small bright body.** A size-selected lightness extremum as a third sensor in the two smallest bands
(`dot3_results.md`). Own evidence: it finds 19 of 50 small noon views and 12 afternoon ones, among them M117,
M125 and M126. Cost: +67 ± 20 answers on no box; re-estimated +57 ± 15.6, @138 +27.7 ± 12.6; its fitted q in
frost is 0.27, not nil. **Not adopted**: S's expectation (3–8 background dots per frame at the level of the
median missed mine) is what happened.

**R11. Two illuminants** behind the conjunction (bimodality and `time_of_day == "morning"`); the colours of
round 2's C8. On the final statistics (`quick_g_two2.txt`, `cmp_final3__g_two2.txt`): 86 / 63 / 184,
**+29 ± 12.7** (answers on no box **+36 ± 8.3**); @138 +3.2 ± 11.1. Its target views, the evidence named in
advance: missed views of morning:6 5 → 2, of morning:12 11 → 1, of morning:10 31 → 27: all for it; its objects
stay calibrated. Of the 33 answers on no box it adds in the morning, 12 are on mines without a box and 18 on no
site. Misfire (`r11_misfire.txt`): on recoloured-and-clipped morning frames the test still fires in 19 and gives
1 / 29 / 18 against 1 / 29 / 10. **Not adopted**: the views are for it and the matched point is indifferent,
but at the operator's threshold the count is against it beyond two standard errors, through answers of which
most are on no mine; and it is the only step that would read the metadata. The closest refusal of the round.

**R12. The report.** §1 carries the corrections, §5 the missing constants, §2 the heights, the annotation and
S's thermal sign, §8 our errors against M's and E's tables. P's sentence, which we said we would write if R2–R11
bore it out: **for evidence of the kind this operator uses, the January frames are close to used up.** Seven
statements about the statistics were built with their evidence named in advance; four moved their target views;
none moved the count outside its noise in its favour.

**Decisions.** 37 statements were decided in round 3: 11 adopted (unit; population of the priors; exponential
prior; tail shape; object law; its deconvolution pass; probability of a pattern; main group; tail of the spacing
law; edge classes; registration), 26 not, among them two we had committed to and built: the test at 5% and the
position of R8. R4–R11 were re-measured on the first assembly (test and R8 in place); neither change touches the
statistics.

## 8. The errors

Every error of the final run is set against the physical mines of the repaired layout
(`work/r3/layout/account.py` → `work/r3/tables/account_final_r3.md`; groups: `error_groups_final_r3.txt`; named
views: `final_final_r3.txt` §7–9; places: `account_final_r3_offsite.txt`, `offsite_origin_final_r3.txt`).

### 8.1 Missed boxes (151), in disjoint groups

| group (in this order) | boxes | missed | round 2 |
|---|---|---|---|
| boxes on no mine (slips of the targets: f0014, f0044, f0048) | 3 | 3 | 3 |
| boxes touching the frame border | 93 | 19 | 20 |
| frames from above about 25 m (21 frames) | 163 | 21 | 15 |
| morning:10, AT metal dome | 41 | 25 | 25 |
| noon:15, AP metal, cold at noon | 26 | 13 | 14 |
| noon:1, AP plastic | 37 | 15 | 13 |
| morning:12, AP plastic | 15 | 10 | 10 |
| morning:6, AT plastic | 41 | 2 | 4 |
| other AP boxes below 4 px half-size | 28 | 15 | 12 |
| other AP boxes of 4–6 px | 98 | 16 | 19 |
| other AP boxes above 6 px | 164 | 9 | 13 |
| other AT boxes | 1,054 | 3 | 5 |

Thirty-three of the sixty sites are missed at least once; four of them carry 67 of the 127 misses that fall on a
site. Recall is 0.46 below 4 px half-size, 0.83 at 4–6 px, 0.91–1.00 above; 0.80 for boxes touching the border
against 0.92.

**(a) Morning:10 (28 missed views of 50; 27 in round 2).** A metal dome lit from the side, half in frost shadow:
its rim is not a closed contour in the frame's colour metric (median visible evidence 5.7 nats, thermal 1.0).
Three statements were built for it: the two-illuminant colours (R11) find four more of its views, with 36 more
answers on no box; the dome at the frame's scale (R9) finds four and costs more elsewhere; model R (R4) finds
four and fails under compression. **Cause named, three remedies measured, none adopted.**

**(b) Noon:15 (14 of 27).** A light metal AP body that reads cold at noon: visible evidence 7.7 nats, thermal
zero. With warm and cold as alternatives of one sensor 12 views are missed instead of 17, at +10 ± 6.5 morning
AT misses (R7 b).

**(c) Small plastic AP mines** (noon:1: 15 of 39, median half-size of the missed views 2.7 px; "other AP below
6 px": 31). The ring statistic at these radii tests "a compact strong dot" (§4.2), and a frame has hundreds. The
lightness extremum (R10) finds a third of them at 67 more answers on no box.

**(d) Morning:12 (10 of 15).** Plastic AP, 6.4 px, visible evidence 5.8 nats, no thermal reading; the
two-illuminant colours find all but one (R11).

**(e) From above 25 m (21; 15 in round 2).** Mostly AT plastic seen at 3–5 px (S, E). Round 3 made this group
worse, and the reason is the prior with its mode at zero (§4.8): in f0164, f0191 and f0195 nothing is
individually convincing and the operator answers nothing. Round 2 answered there by a floor that the mine-free
composites showed to be wrong. Of E's seven bright AP views M125 is now found; M120 and M121 stand at log-odds
−0.1 and −0.3 (visible evidence 10.9 and 10.5 nats, thermal zero); M117, M122, M126 and M137 lower. E's question
about the level-set generator of round 2 (`work/r3/tables/levelset_check_final_r3.txt`): it places a component
of at least one nat of persistence on 15 of the 19 missed border boxes (on 72 of the 74 found ones), and on M152 (4.5 nats, cold side). **So the remedy for
the border is "use the generator that exists", with a law for its persistence**; M152 itself is now found, and
13 of the 19 border misses are AT mines cut by the frame.

**(f) The pattern.** The spacing law removes 6 boxed mines that the sensors answer (round 2: 14) and admits 69
that they do not.

Against M's and E's tables of round 2: of the 153 boxes missed then, 25 are now found, and 23 found then are
missed now; the cause lists agree group by group (dome, cold disc, dots, border, height), and round 3 moved no
group by more than four boxes except (e), in the wrong direction.

### 8.2 Answers on a physical mine without a box (72)

64 fall on sites boxed in other frames and 8 on the two morning places that were never boxed (S). By site:
morning:16 17 answers, afternoon:16 12, noon:20 7, morning:18 6, morning:5 5 (the strongest thermal object of its
frames, unboxed five times). Detections of mines that count as errors: half of all answers on no box.

### 8.3 Answers on no site of the layout (66; round 2: 54), and 4 in unregistered frames

Of the 66, **35 fall on 11 places answered in two or more frames**; one object is answered at the same ground
position in eight noon frames, 5.5 AT sizes from the nearest site. The inventory has three mines the layout does
not hold (two morning, one noon); we cannot say that these places are those mines, and we count them as errors.
By session 19 / 21 / 26; noon had 12 in round 2. Of the 21 noon answers the sensors alone make 15, and round 2
had answered 4: its spacing law, applied through a gate that was no test, refused the others as off the
pattern. Now the pattern is probable in only 5 of their frames, and the law refuses in proportion
(Proposition 9). Eleven answers on no box lie within 12 px of the frame border, four of them on mines without a
box; round 2 had twelve.

**The person of f0043** (the most confident false answer of round 2) is answered again: sensor log-odds +12.8,
final +9.7. Under the test at 5% the law refused it (−17.2); with P₁ = 0.955 in that frame the law may take at
most ln(1 − P₁) = 3.1 nats. S's third population (a foreign body, 8·10⁻⁴ per mine) would take 2.6 more and not
change the answer. Nothing in the model lowers the evidence of an object unlike January's clutter.

## 9. What to expect in May

**Estimated in each frame**, and so expected to carry over: the colour metric; the surprise of an edge; the
thermal offset; the law of each list of peaks and of the frame's objects; the weight of each sensor (a, q),
within what the priors allow; the unit of the pattern, and how probable a pattern is.

**January numbers in the operator**: forty (§5). With one session left out they cost +17 ± 8.3 (§6.5).

**The annotation.** The operator estimates the probability of a mine; the score counts boxes. In January half of
the answers on no box at the model's threshold are mines without a box. If May is annotated as January's
morning was, that share will be higher (S); whether May's boxes were drawn on the thermal image we do not know.
§6.2 gives the triple along the threshold; we build in no shift.

**The thermal image.** S's forecast is that May's contrasts are weaker and of mixed sign at an unknown hour. The
thermal statistic is two-sided and its weight is fitted per frame, down to silence. A thermal-only mine is
answered at half rate at 12 clutter standard deviations; a camera that equalises its display costs up to
156 AT mines in a frosty morning and almost nothing later in the day; a quantised display produces false
answers (§6.4).

**The visible image.** Taller green grass covers part of each mine: with a quarter of each box covered AP recall
falls from 0.75 to 0.44 and AT recall from 0.96 to 0.93. Compression and clipping remain an
exposure (JPEG at quality 40: 128 / 125 / 137).

**Weak or few mines.** Where the mines of a frame show weakly, or are one to three, the operator finds fewer of
them than round 2 did, and above about 40 m it may answer nothing (§6.4, §8.1 e). On composites without boxed
mines it gives 0.67 answers per frame, 0.38 on no mine.

**The pattern.** If May's mines are not laid regularly, P₁ falls and the operator approaches the sensors-only
one: with the dev anchors moved to random places it gives 122 / 99 / 123 against 116 / 98 / 114 without the law.
If they are laid in another regular pattern the unit d₀ adapts and the laws, which are dimensionless, are
January's (anchors sheared and staggered: 103 / 87 / 138).

## 10. Where each number comes from

| section | scripts | outputs (`work/r3/tables/` unless said) |
|---|---|---|
| operator, port, time | `operators/final/`; `work/r3/final/port_check.py`, `op_check.py` | `op_check_final_r3.txt` |
| §2 | `work/r3/layout/` | `mines_in_view_repaired.txt`, `visibility_repaired.md` |
| §4 | `work/r3/stats/modelR_fit.py`; `final/registration_eval.py`, `modes.py`; `tailshape.py`; `calib.py` | `modelR_results.md`, `registration_final_r3.txt`, `modes_final_r3.txt`, `tailshape_base.txt`, `calib_final5.txt`, `passes_final3.txt` |
| §5 | `work/r3/chain.py`, `hyper.py`, `sens.py` | `chain_pl_founder.txt`, `sens_final5.txt` |
| §6.1–6.3 | `final/final_run.py`, `final_tables.py`, `boot_sites.py`; `lab.py cmp` | `final_final_r3.txt`, `cmp_r2_final_r2__final_r3.txt`, `boot_sites_*.txt` |
| §6.4 | `work/r2/tests/run_tests.py`; `work/r3/tests/run_instruments.py`; `r3_composites.py`; `final/harness_pairs.py`, `ladder_instr.py` | `work/r2/tables/tests_final_r3.md`; `instr_final_r3_*.md`, `instr_final_r2_*.md`, `harness_pairs_final_r3.txt`, `r3_composites_final5.txt`, `ladder_instr_*.txt` |
| §6.5 | `loso.py`; `final/loso_parts.py`, `loso_r2.py` | `loso_final5.txt`, `loso_final5_pairs.txt`, `loso_parts_final5.txt` |
| §7 | `ladder.py`, `quick.py`, `r6.py`; `final/gate_tests.py`, `cfg_on_sets.py`, `remeasure.py`; `work/r3/stats/` | `ladder_inf.txt`, `r6_final3.txt`, `gate_tests_*.txt`, `cfg_on_sets_*.txt`, `remeasure_final.txt`, `*_results.md`, `cmp_*.txt` |
| §8 | `work/r3/layout/account.py`; `final/error_groups.py`, `offsite.py`, `levelset_check.py` | `account_final_r3.*`, `error_groups_final_r3.txt`, `levelset_check_final_r3.txt` |

The run `final5` (the staging pipeline `work/r3/model.py` on cached candidate tables) and the run `final_r3` (the
delivered file on the images) give the same answers on all 217 frames. Two earlier assemblies of this round are
kept in `work/r3/final/superseded/`: `test5` (the test at 5% and R8; tables `final3`, `r3_test5`), on which
R4–R11 were re-measured, and `visible` (the probability of a pattern with R8; tables `final4`, `r3_visible`).
Neither change touches the statistics.

**Where the ideas came from.** The noise of a count difference, the two-level reliability table, model R, the
consistent unit, the mirror test, the three-way thermal likelihood: referee M. The test that is a test, anchors
without a pattern, composites with the prior at half and double weight, the clipping mechanism: referee E.
Implants, partial cover, the dome at the frame's scale, the conjunction for the two illuminants: referee P. The
defective sites, the camera rendering, the thermal sign, the third population, the heights: referee S. Ours: the
object law with its pass, the exponential prior, the labelled tail shapes, the probability of a pattern, the
main group and the two-component spacing law by border class, the registration by the visible answers.

## 11. Unfinished work

1. **A law for the persistence of level-set components**, so that mines cut by the border and non-circular
   bodies get candidates (§8.1 e).
2. **A cold reading that does not tax warm mines** (§8.1 b): the rim term must be signed and conditional on the
   state.
3. **The metal dome in two illuminants** (§8.1 a): three remedies, each with its own evidence and its own harm.
4. **Few or weak mines**: the operator can now say "no mines" where there are some, and under a degraded thermal
   image this costs AT mines (§6.4).
5. **The thermal rendering**: the statistic depends on the display; quantised displays produce false answers.
6. **Outliers in the colour metric** (R5): clipping and compression.
7. **The afternoon and the spacing law**: a net loss of 7 ± 2.2 there.
8. **Objects unlike January's clutter** (the person of f0043) and **persistent objects off the pattern** (§8.3).
9. **The candidate level is not calibrated** (§4.7); the object law hides it and does not repair it.
