
## 2. The operator, derived from the model

```
field, fine breast mask, clipped border sets, octaves      detect.py     M1        §2.1
anamorphosis J = Φ(G1 * I)                                 detect.py     M2        Prop. 1
thin top-hat W = J − γ_B J; grains (dynamics ≥ H0)         detect, morpho M3       Prop. 2–4
length contrasts T_L, additive reference T^×               detect, morpho M3, M1   Prop. 5, 5′
score S of a grain: shrunk scale, pooled tail shape        particles.py  M4′       Prop. 6
body at the sharpest ring; one object per body             body.py       M3′, M5′  Prop. 7, 7′
groups of objects, global and local null                   groups.py     M7        Prop. 8
registration of the two exams on their objects             temporal.py   M8′       Prop. 9
"was there and has not gained"; frame rules elsewhere      temporal.py   M8′       Prop. 10, 10′
the single new body                                        temporal.py   M8′       Prop. 11
two views, one to one                                      views.py      M9        Prop. 12
decision; members of a group; drawing                      operator.py             Prop. 13
```

For each step: what it computes under the model is proved; where the proof needs a hypothesis that the data can contradict, the hypothesis is named and what the data say is reported. Constants are collected in §3. Proofs of Propositions 1–5, 8 and 12 stood review in round 1 and are given in brief; the full text is in `reports/FINAL_REPORT_round1.md` §2.

### 2.1 Field, breast, octaves (M1)

A border row or column is dead when fewer than 0.5 % of its pixels have a tissue value or saturated pixels outnumber them; the field is the rectangle left. **(r2, K14)** The breast is the largest connected component of {5×5 mean > air + 40}; holes smaller than 1 mm² are noise and are filled, larger ones are air and stay (a fold is an edge). A connected set of clipped pixels (≥ 4000) touching the field border with a bounding box of 5 mm or more is not breast (5 mm: the largest body of M3′; a clipped calcification is smaller). No grain is sought within 2 mm of the mask's edge plus one structuring element, and what continues from that band into the breast is part of the band for the connected operators (a long structure cut by the band keeps its length). The operators run at four octaves (2×2 block means), the pyramid aligned on multiples of 16 pixels of the field so that the grid does not depend on the breast's bounding box (**K6**: the round-1 operator changed its answers when a border was trimmed because the grid moved with the mask).

Measured [`k14_measure.txt`, `k24_rules.txt`]: 24 of the 31 border answers of round 1 and both fold answers are gone; the list of every answer removed or added by the mask is in `k14_measure.txt` (on paint: 24 removed, 16 added at the first step); regions 4/15/0/3 → 4/16/0/3 (one false region more).

### 2.2 Anamorphosis (M2)

S = G₁ * I; H = G₁ * I − G₂ * I. Over the eroded breast, σ(g) is the robust scale (1.4826 MAD) of H in 24 quantile classes of the local level, interpolated; Φ(g) = ∫₀^g du/σ(u), J = Φ(S).

**Proposition 1.** (a) For every flat operator ψ, ψ(Φ∘S) = Φ∘ψ(S). (b) W := J − γ_B J = ∫ from γ_B S to S of dg/σ(g). (c) A perturbation δ of S at level g perturbs J by δ/σ(g) to first order.

*Proof.* Φ is continuous and strictly increasing; a flat operator acts on each threshold set and Φ relabels thresholds (Serra 1982, ch. XII): (a). (b) is the fundamental theorem of calculus applied to (a); (c) is Taylor with Φ′ = 1/σ. ∎

A top-hat of J is the top-hat of S measured in the metric dg/σ(g): each grey level of the climb counted in the noise units of that level. All later thresholds are numbers of noise units. The idea is the variance-stabilising transformation, used for mammograms by Karssemeijer (literature §4.4); the anamorphosis is Serra's.

### 2.3 Thin top-hat (M3)

B = digital disc of diameter 5 px; W = J − γ_B J ≥ 0.

**Proposition 2.** If J = b + c with c ≥ 0 supported on a set C in which no translate of B fits, ω the oscillation of b over 5 px and κ(x) the largest deviation of b from its tangent plane at x within 5 px, then c − ω ≤ W ≤ c + κ on C and 0 ≤ W ≤ κ off C.

*Proof.* γ_B J(x) = max over B_z ∋ x of min_{B_z} J. Every B_z ∋ x has a point off C where J = b ≤ b(x) + ω: the lower bound. γ_B J ≥ γ_B b, and the translate of B on which the tangent plane is minimal at x gives γ_B b(x) ≥ b(x) − κ(x): the upper bound. ∎

The size of B is a choice (class J): it is "narrower than five pixels at the octave", and §3 shows the operator depends on it more than on any other constant. What it follows from is the width of a speck at the limit of the detector (two to three pixels plus the blur G₁); I have no derivation of the number 5 and class it J with its sensitivity (K21).

### 2.4 Grains (M3)

A grain is a regional maximum of W′ = W·1[W ≥ H₁] of dynamics ≥ H₀ (Grimaud 1992).

**Proposition 3** (Cohen-Steiner, Edelsbrunner, Harer 2007). If ‖W − W̃‖∞ ≤ ε, maxima of dynamics > 2ε correspond one-to-one with dynamics changed by at most 2ε.

**Proposition 4.** If a regional maximum p has T_L(p) ≥ T₀ for some L (§2.5), the highest maximum q* of the component of {W′ > W(p) − T_L(p)} containing p has dyn(q*) ≥ T_L(p) > H₀ and T_L(q*) ≥ T_L(p): the selection by dynamics removes only secondary maxima of objects that can score.

*Proof.* λ = W(p) − T_L(p) is the highest level at which the component of p reaches extent L; above it the component C has extent < L. A path from q* to a higher point leaves C, so descends to ≤ λ; q* and p share λ. ∎

### 2.5 Length contrasts, and the additive reference (M3, M1)

ext = Feret extent over four directions; γ^diam_L(W′)(p) = sup{v : the component of {W′ ≥ v} containing p has ext ≥ L}; T_L(p) = W(p) − γ^diam_L(W′)(p), L ∈ {8, 15, 30} px of the octave.

**Proposition 5.** (a) γ^diam_L is an attribute opening (Breen and Jones 1996), 0 ≤ T_L ≤ W. (b) T_8 ≤ T_15 ≤ T_30. (c) If p lies on a connected set of extent ≥ L on which W ≥ h, T_L(p) ≤ W(p) − h. (d) If the component of {W′ > η} containing p has extent < L, T_L(p) ≥ W(p) − η.

*Proof.* The criterion "ext ≥ L" is increasing and strengthens with L; (c) and (d) read the definition. ∎

By (c) a bead on a fibre of height h is credited with its excess over the fibre. Round 1 then claimed that this meets the crossing of two fibres. It does not (referee M, corrected): under M1 attenuations add, so where fibres of heights a ≥ b cross the peak is a + b and the longest structure through it has height a; T_L credits the crossing with b = min(a, b), as if it were a calcification of height b.

**(r2, K15) Additive reference.** Let γ = γ^diam_L(W′). On a ring around the grain (radii 4–6 px of the octave, 24 directions: outside a grain thinner than B) γ shows the fibres through the place as arms. Arm 1 is the direction of the largest ring value; arm 2 the largest at 60° or more from arm 1 (the other side of the same fibre, a bend allowed); l₃ is the largest ring value at 30° or more from both, capped by W(p). T^×_L = max(T_L − l₃, 0).

**Proposition 5′.** Under M1, (a) at the crossing of two straight fibres of heights a ≥ b longer than L and thinner than B, with nothing else within 6 px, T_L = b, l₃ = b and T^× = 0; (b) for a grain on at most one fibre, l₃ = 0 and T^× = T_L.

*Proof.* (a) Each fibre meets the ring in two opposite arcs; γ equals a on those of the first (they belong to a component of extent ≥ L at level a) and b on those of the second. Arms 1 and 2 are the two arcs of the first fibre (180° apart); the arcs of the second lie at the crossing angle from both, and for a crossing angle ≥ 30° l₃ = b. T_L = (a + b) − a = b by additivity and Proposition 5(c, d). (b) With one fibre the ring values away from its two arcs are 0. ∎

What it does not do: fibres crossing at less than 30° are one arm; fibres wider than 5 px or lower than H₁ are not in W′. Measured [`k15_tab.txt`, entry and rule in `work/STATE.md`]: on design material T^× removes 0.38 of the fine answers on tissue and 0.07 of those on calcium (the entry's rule for adoption: at least twice as large a share on tissue as on calcium, and at least 15 % of tissue; n = 50 and 14); but of the fibre crossings I had labelled by eye in the K18 reading, most keep their score (their fibres are wider than B). T^× sees thin fibres only. Adopted; the crossing of wide fibres remains a confusion without remedy (§5.3).

### 2.6 The score of a grain (M4′)

Round 1 assumed that in each image and each cell (octave, length) the excesses T_L − T₀ are exponential with a scale estimated on the image, and proved a bound under that hypothesis (old Proposition 6). **The hypothesis is false** (referees M and E; measured in round 2 on tissue grains of the priors away from paint [`k21_front.py`, `k24_loo_x1.txt`]): the tail follows exp(−x) to about 5 units and is heavier beyond (ln G(10) between −8.0 and −9.2 in the six fine cells, against −10: the exponential understates the tail two- to sevenfold there). With it the "one false answer per image" bound was broken about twofold at the threshold (1.58 and 2.08 fine tissue objects per image against 0.86) [`k21_calib_x1.txt`, row "exponential, own b"]. Two parameters of M4′ replace it.

*Scale (K6).* Over the 76 priors the scale of a cell is nearly one constant: ln b has spread 0.04–0.13 between images, of which 0.02–0.11 is sampling [`k21_front_x1.txt`]. Model: ln b ~ N(ln b₀, τ²); the image's estimate b̂ = median excess / ln 2 from N grains has ln b̂ ~ N(ln b, 1.44²/N) (the sample median of an exponential has relative standard error 1/(ln 2 √N) = 1.44/√N).

**Proposition 6 (shrinkage).** Under this model the posterior mean of ln b, which minimises the mean squared error, is ln b = w ln b̂ + (1 − w) ln b₀ with w = τ²/(τ² + 1.44²/N).

*Proof.* Normal prior, normal likelihood: the posterior is normal with precision the sum of the precisions and mean the precision-weighted mean. ∎

b₀ is the median of b̂ over the priors with N ≥ 30, τ² the robust variance of ln b̂ less the mean sampling variance (floored at 0), per cell. This replaces the round-1 switch at 30 grains, which was a rule without derivation and which, with coarse objects now bodies, was never reached.

*Shape (K21).* G_cell(x) = the share of tissue grains of the cell above T₀ with (T − T₀)/b ≥ x, pooled over the 76 priors (grains at least 8 px from paint, not in a body), tabulated in steps of 0.5 until 20 grains remain and continued with its last slope. T₀ = 4 is where the scale stops depending on the threshold (b falls 20 % from T₀ = 3 to 4, then stays within 8 % to 6, octave 0 [`work/STATE.md` K6 entry]).

  S = max over L of −ln[N_cell G_cell((T^×_L − T₀)/b)], cells of octaves 0 and 1.

**Proposition 6′.** If the normalised excesses of the tissue grains of an image have tail G in each cell, the expected number of tissue grains of the image with −ln(N G) ≥ s in a given cell is at most e^{−s}; over the six fine cells the expected number with S ≥ ln 7 is at most 6/7.

*Proof.* For a grain with excess X, P(N G(X/b) ≤ e^{−s}) ≤ e^{−s}/N since G(X/b) is stochastically larger than uniform; sum over N grains and six cells. ∎

The hypothesis is now an estimate, so the bound is checked on material that did not enter it [`k21_calib_x1.txt`]: on the 38 recent images of the women without targets, fine objects at least 8 px from paint with S ≥ ln 7 number 0.37 ± 0.10 per image (bound 0.86); at S ≥ 0, 3.66 (bound 6); at S ≥ 4, 0.08 (bound 0.11). On the recent images of women with targets, 0.92 ± 0.23 at ln 7: these images hold unpainted calcium. The bound holds where it can be checked. S remains an ordering by rarity among the tissue grains of the population, and nothing more: it says nothing about whether a rare grain is calcium (most are not, §4.4).

### 2.7 The body, and one object per calcification (M3′, M5′)

For a seed (a grain with W ≥ 4, at octave 0 resolution) let C(t) be the connected component of {J ≥ t} containing it, t decreasing: a chain of nested sets, computed by priority flood with area A(t) and perimeter L(t) (4-neighbour edge count; by Crofton's formula the edge count of a digital contour is 4/π times its length in the mean over directions). The chain is cut in rings of about half a pixel (area step = half the perimeter), and each ring has the *sharpness*

  G = Δt · (π/4) · L / ΔA  (noise units per pixel).

**Proposition 7′.** (a) (Coarea.) For smooth J, −A′(t) = ∫ over {J = t} of ds/|∇J|, so L(t)/(−A′(t)) is the harmonic mean of |∇J| along the level line: G estimates it. (b) Under M3′ (a set of height h on a slowly varying ground, seen through a Gaussian point spread of scale s, larger than a few s) the sharpest ring of the chain is the half-height line, where G* = h/(s√(2π)); the edge width e = h/G* = s√(2π) does not depend on the size of the set. (c) For a bump h·exp(−r²/2w²), G* = h/(w√e) at r = w: e = w√e grows with the bump.

*Proof.* (a) is the coarea formula applied to the indicator of {J ≥ t} (Federer; Matheron uses it for the perimeter of level sets). (b) Across the border the profile is hΦ(x/s), whose derivative h φ(x/s)/s is largest at x = 0, the half-height line, uniformly along a border whose radius of curvature exceeds a few s. (c) differentiates the Gaussian. ∎

**The body** of a seed is the set of its chain at the sharpest ring. It exists when the sharpness is rare among the chains of the image: with N chains of sharpness above G₀ = 3 and b_G = (median excess)/ln 2, S_G = (G* − G₀)/b_G − ln N ≥ 0. Under an exponential tail the expected number of tissue chains passing is at most one per image; this hypothesis is of the kind that failed in §2.6 and is only checked in gross: on the 16 images of the four women without paint the operator finds 0.9 bodies per image away from paint [`k1_objects_x1.txt`], and most bodies away from paint are calcium by reading (§4.4). The seventh family of tests is this one: an object is a calcification when S ≥ ln 7 (2 octaves × 3 lengths + the body), "by the count, not chosen".

**One or several (K2), by geometry before any null.** Bodies are accepted in decreasing order of sharpness; a seed inside an accepted body is part of it; a chain stops where it would take in an accepted body. The *extent* of a body is the largest set of its chain that is itself a body (an outer ring with S_G ≥ 0): a ring-shaped calcification split in five sharp fragments has one significant outer contour and is one object (w18 MLO prior). A maximum inside an extent is part of the object when it is not resolved from it:

**Proposition 7** (round 1). dyn(p) < W(p)/2 if and only if p is connected to a higher maximum inside {W′ > W(p)/2}: the dip between them stays above half height (the Rayleigh–Sparrow criterion of resolution, applied to the image).

Grains of the coarse octaves (2–3) are seeds only (**K3**): a coarse object must have a border. The cross-octave merge "keep the highest score" and the host condition of round 1 are removed, and with them the prior δ = 3.45.

What the object stage does on the cases the referees named [`k1_objects_x1.txt`, `work/STATE.md` 19:50–20:50]: the body of w18 is one object in each view (the flips of referee M cannot occur: there is one object to score); of E's 26 strokes ≥ 1.5 mm unanswered in round 1, 14 are answered, each by exactly one answer, and 18 have a body; of the 158 strokes ≥ 1.5 mm, 132 get one answer, 11 several, 15 none. The eggshells of w38 are *not* unified (their rims are incomplete and their fragments resolved at half height): they remain several bodies, and are dismissed by time, not by form (§6 K5).

A surprise recorded as such [`k9_size.py`]: the size of a body is not stable between two exams (spread of ln(area recent/area prior) over 70 matched pairs: 0.60 for the body, 0.40 for the extent). An object has nested sharp contours (core, outer border, pedestal) and which of them is the sharpest changes with the exposure. Consequence: "this body has grown" cannot be tested (§6 K10).

### 2.8 Groups (M7)

Points: the objects with S ≥ s in the zone Z (breast minus 6 mm along its edge), n(s) of them. Tests: every point as centre, radii r ∈ {1, 1.4, 2, 2.8, 4, 5.6, 8} mm, thresholds s ∈ {−3, −1.5, …, 12}, k ≥ 3 points in D(c, r). Global null: the other n(s) − 1 points uniform on Z, P_g = P(Bin(n(s) − 1, |D∩Z|/|Z|) ≥ k − 1). Local null: given the m points of D(c, R), R = 20 mm, the others uniform there, P_l likewise. NFA = n(s)·7·11·max(P_g, P_l).

**Proposition 8.** Under either null the expected number of tests with NFA ≤ ε is at most ε.

*Proof.* Each p-value is the tail of its statistic under its null; the maximum of two is below t only if each is; union bound over 7 n(s) tests per threshold and 11 thresholds. ∎

The most significant disc becomes a region; the points within max(10 mm, r) are removed, the tests recomputed, and no region is created within SUP = 15 mm of an accepted one. Two statements the round-1 report owed (K23). *The bound covers the first pass only*: after removal the tests are conditional on what was extracted, and Proposition 8 does not apply to them. *SUP is a choice* (class J): at 20 mm the count is better (5/12, §3) and I have not moved it.

The radius R of the local null was to be derived as the range at which tissue objects return to Poisson (K21). It cannot be: their pair correlation on the priors decays without a range, from 3.5 below 1 mm through 1.45 at 10–15 mm and 1.25 at 20–25 mm to 1.03 at 40–50 mm [`k21_R_x1.txt`]. R = 20 mm is the size of a target and stays class J. One consequence is reported with it: when no other object of score ≥ s lies within R (m = k) the local p-value is the geometric (|D_r|/|D_R|)^{k−1} whatever the image; 8 of the 46 answered groups are of this kind, 6 of them in target regions (listed in `k21_R_x1.txt`).

### 2.9 Registration of the two exams (M8′, K7, K8)

*Nipple (K7).* Round 1 took the breast point farthest from the chest border; where the pectoral muscle or the abdomen bulges that is not the nipple (w21 MLO prior was 192 mm off). Now: the point of the skin line of largest prominence of the depth profile. On the 152 images the two estimates differ by 0.8 mm in median, by more than 10 mm in 5; the prominence is under 5 mm (the test is not valid) in 2 images, both MLO of w19 [`k7_nipple.txt`]. There is no fallback other than the registration below, which does not need the nipple to be right, only within the search.

*Landmarks.* The objects of an image in its nipple frame; the place of an object is the centre of its extent (the brightest pixel of a flat body moves by its diameter between exams). By decreasing score an object is kept when no kept one is within 2·RES = 4 mm (a cluster is one landmark), at three score levels (S ≥ ln 7, 0, −1.5).

*Search.* Rotations about the nipple in steps of 1°, |α| ≤ 20° (measured rotations reach 15°, w14 CC; referee P: 12° for w31 MLO), shifts up to 15 mm per coordinate; the displacement under which the largest number m of the n_r recent landmarks have a prior landmark within RES.

**Proposition 9.** If the n_q prior landmarks are a Poisson process of their own density in the breast (area A), independent of the recent ones, then for a fixed displacement m ~ Bin(n_r, p) with p = 1 − exp(−n_q π RES²/A), and the expected number of displacements, among N_T fixed ones, matching m or more is NFA_reg = 3·N_T·P(Bin(n_r, p) ≥ m) over the three levels.

*Proof.* The discs of radius RES about the recent landmarks are disjoint (hard core 2·RES), so the events "a prior point falls in the disc" are independent with probability p; union bound over displacements and levels. ∎

N_T = (2·15/RES)²·41 = 9225 counts displacements that differ by one RES or one degree. *This is not proved to bound the search over a continuum*, so the false rate is measured by registering every recent image on the priors of the 37 other women [`k10_measure.py`, final cache]: NFA ≤ 1: 34 of 76 own pairs, 9.1 % of 2812 foreign pairs; ≤ 0.1: 19, 1.85 %; ≤ 0.01: 11, 0.25 %; ≤ 0.001: 5, 0.04 %. The NFA overstates the false rate by a factor 2.5 to 11; at ε = 1 one unrelated pair in eleven registers. Without the hard core the test is invalid (40 % of foreign pairs at NFA ≤ 1), which is how the thinning came to be.

RES is the residual of M8′, estimated [`k22_mix.py` → `k22_mix_x1.txt`]: for answers outside target regions in registered pairs, the distance D to the nearest object of the other exam follows P(D > d) = [1 − p + p·exp(−d²/2σ²)]·exp(−λπd²) (a matched Rayleigh component and Poisson chance); maximum likelihood gives σ = 0.84 mm (bootstrap over women 0.76–0.97), and RES = 2 mm is the 0.94 quantile (0.88–0.97) of the matched component, chance within 2 mm 0.02.

### 2.10 "It was there and has not gained" (M8′, K9, K11)

For a group with disc D(c, r) at threshold s in a pair registered at NFA_reg ≤ EPS_GROUP = 1. A member is *old* when it has its own trace in the prior exam: it lies inside the extent of a prior body, or is paired, in a maximum one-to-one matching, with a prior object (S ≥ −3) at its place (distance less the larger radius ≤ RES). Otherwise it is *new*. Prior objects of D (score ≥ s) without their own recent trace are *gone*.

**Proposition 10.** (a) If the group is new (its members independent of the prior traces, which are Poisson of intensity λ), member i falls on a trace with probability p_i = 1 − exp(−λπ(RES + r_i)²), and P_e = P(Poisson-binomial(p) ≥ n_old) satisfies P(P_e ≤ α) ≤ α: a new group is taken for an old one with probability at most ALPHA_E = 0.01. (b) If nothing changed and the exams are exchangeable, an object of D without its trace in the other exam belongs to the recent exam with a probability π that is the same in D and in the rest of the pair, and n_new given n_new + n_gone is Bin(·, π).

*Proof.* (a) The number of members on a trace is a sum of independent Bernoulli(p_i) under the Poisson hypothesis; the one-to-one matching can only lower n_old. λ is the larger of the density of prior traces in the breast and within 20 mm of c, so p_i is not understated where traces are dense. (b) is exchangeability; π is estimated outside D as (u_R + ½)/(u_R + u_Q + 1). ∎

**Rule.** The group is *unchanged*, and not an answer, when P_e ≤ ALPHA_E and P_c := P(Bin(n_new + n_gone, π) ≥ n_new) > ½. Stated for what it does: (a) is a test at a level; (b) is an even-odds decision, not a test. A group that was there is kept as soon as it shows more new objects than the median of what the rest of the pair shows, so an unchanged group is kept nearly one time in two, and a group whose gain is no larger than that median is dismissed. The matching is one to one in both exams (**K11**): the first form ("its place was occupied") dismissed w15 and w17, whose new members fell on places occupied by other objects, and failed its acceptance test [run C1].

Reached by 29 groups of the final run: 16 in target regions, of which 1 is dismissed (w09 CC: four members, all four old, P_e = 7·10⁻⁵, none new, none gone); 13 outside, of which 3 are dismissed [`k9_log_X1d.txt`]. The rule separates less than I hoped: most groups outside targets that reach it show new objects (weak objects are not refound, §1.2), and stay.

**Where the exams do not register (42 of 76 pairs)** the two frame rules of round 1 are kept (FRAME_RULES = 'unregistered'), in the nipple frames. `stable`: the prior image holds, within 15 mm, a group scoring at least as much. `old`: one shift (≤ 15 mm) sends every member to within RHO = 1 mm of a different prior object, with NFA_match(j) = k·m·P(Bin(m − 1, (k − 1)πρ²/A) ≥ j − 1) ≤ 1 (round-1 Proposition 10), and the scores have not increased (z < 1.64 with SD_S = 3.9).

**Proposition 10′** (what round-1 Proposition 9 proves, restated). If a group is unchanged and the exams exchangeable, `stable` dismisses it with probability at least ½; nothing is proved about groups that changed.

Round 1 let these two statements stand for "stability". What they do, measured [`k9_chance_x1.txt`]: against the priors of the 37 other women `old` fires on 0.26 % of 2331 tests, against the own prior on 7.9 % of 63; `stable` on 1.0 % against 3.2 %. They are specific. They are not sensitive to change: the increase test uses SD_S = 3.9, estimated on 87 matched pairs that are not one to one (43 are, by referee E's count; a second estimate on other material gave 11.9 [`time13.txt`], under which the test would never fire). In the final run the time rules together dismiss seven groups: two targets (w08 CC by `old`, w09 CC by the registered rule), the CC view of w34's lesion (`old`), and four groups outside targets (w25 CC, w38 CC, w38 MLO by the registered rule; w30 CC by `stable`) [`k9_log_X1d.txt`, `k9_frame_X1d.txt`]. Without the registered rule the count is 4/17/0/3; without the frame rules 4/15/0/3 (w30) [`sweep3/K20_round2.txt`].

### 2.11 The single new body (M8′, K10)

A target can be one calcification that was not there (w18). Under a strict registration (NFA_reg ≤ EPS_NEW = 0.01; a loose one makes false new bodies) a recent object with a body of A_NEW = 1 mm² or more, whose place lies in the prior breast, is *new* when (i) no prior trace is at its place; (ii) no prior body of like size (areas within a factor FAC = 3: ln 3 is about twice the measured spread, 0.60, of the log area of one body between exams) lies within 15 mm, not counting bodies that are the trace of another recent body; (iii) it is not lucent-centred (at half height it is a closed rim around its centre: the benign form of K5 that could be built).

The rate Q_NEW at which a body that was there is called new was measured before the rule was entered, on material without targets: forward outside target regions 0 of 30 (of 32 bodies, two more are called new: the painted pieces of w18's ring outside its outline, truly new and not counted), and reversed (prior bodies with no recent trace, which under exchangeability are all false) 1 of 34: Q_NEW = (1 + ½)/(64 + 1) = 0.023 [`k10_new_b3.txt`; on the final cache the counts are 0 of 37 and 1 of 40, `k10_new_x1.txt`; the constant was not re-estimated].

**Proposition 11.** If each of the n bodies tested in an image is falsely new with probability Q_NEW, the expected number of false new bodies is n·Q_NEW; the rule answers the new bodies of an image when n·Q_NEW ≤ E_NEW/2, with score −log₁₀(n·Q_NEW/(E_NEW/2)).

It answers exactly two regions on the 38 women: w18 CC (7.96 mm²) and w18 MLO (9.09 mm²), at score 0.13 with n = 8. *The estimate of Q_NEW decides this answer*: its 90 % Clopper–Pearson interval is 0.0008–0.072, over which w18's score runs from 1.59 to −0.36 [`k22_qnew.txt`]; with Q_NEW doubled w18 is missed. A rate estimated from one event in 64 cannot do better. Bodies under 1 mm² are not tested: their false-new rate at NFA_new ≤ 0.01 was 2 of 10 forward and 2 of 12 reversed at 0.3–1 mm², 8 of 42 and 16 of 53 under 0.3 mm² [`k10_new_b3.txt`]. "Grown" was measured and not built (§6 K10).

### 2.12 Two views (M9, K11)

A, B groups of the two views of an exam, each of NFA ≤ 1, nipple distances within TOL_V = 20 mm; τ = NFA_A·NFA_B; f = share of the other image's zone in the band.

**Proposition 12.** If the views are independent and each satisfies its null, the expected number of pairs of tests in the band with product of NFAs ≤ τ is at most NFA_pair = f·τ·(1 − ln τ).

*Proof.* For independent p-values each stochastically above uniform, P(N_A p ≤ 1, N_B q ≤ 1, N_A p N_B q ≤ τ) ≤ τ(1 − ln τ)/(N_A N_B), the area of {uv ≤ τ} in the unit square (Fisher's factor); a share f of the other image's tests lies in the band. ∎

A group enters at most one pair (**K11**, most significant pair first): a group is one object. Since f ≤ 0.45, every pair of groups each significant at level 1 passes the allowance; the rule is in effect "significant in each view at the same nipple distance".

### 2.13 Decision, members, output

With a the single-image score (−log₁₀ NFA) of a group that the time rules did not dismiss: final score = max(a − log₁₀(2/E_SINGLE), pair score − log₁₀(1/E_PAIR)), or the score of §2.11; a region is answered at final score ≥ 0. E_SINGLE = E_PAIR = E_NEW = ½: under the nulls at most 1.5 false regions per exam. This is the round-1 convention extended by one family, stated before the K10 run; it is an operating point, discussed in §4.3.

**Proposition 13** (members). For the disc D of a significant group and a threshold t, let μ(t) be the expected number of background objects of score ≥ t in D from their density outside D (the larger of the global and local estimates). Answering the objects of D down to the lowest t with μ(t) ≤ 1 puts at most one expected background object among the answers of each group. A promoted member has score ln 7 − ln μ.

Promotions are reported apart, as referee E required (§4.4). The region is drawn as the disc of its members (radius ≥ 2 mm) about their centroid: region and members on one disc (K19). A calcification is a row (y, x, score) of `mc` with threshold ln 7.
