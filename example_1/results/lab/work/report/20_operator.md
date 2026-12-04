## 2. The operator, derived from the model

The chain, with the module of `operators/final/` that holds each step:

```
field, breast, octaves 0..3                       detect.py     M1
anamorphosis J = Φ(G1 * I)                        detect.py     M2    Prop. 1
thin top-hat W = J − γ_B J                        detect.py     M3    Prop. 2
grains: maxima of W of dynamics ≥ H0              morpho.py     M3    Prop. 3, 4
length contrasts T_L = W − γ^diam_L W             morpho.py     M3    Prop. 5
score S of a grain (a-contrario, per image)       particles.py  M4    Prop. 6
particles: one per object; size-class prior       particles.py  M5–6  Prop. 7
groups: a-contrario discs, global and local null  groups.py     M7    Prop. 8
time: stability, old constellations               temporal.py   M8    Prop. 9, 10
two views: a-contrario pairs                      views.py      M9    Prop. 11
decision; calcifications of a group; drawing      operator.py         Prop. 12
```

No step is fitted to the targets by a learner. Where a parameter is estimated from the targets (three parameters), it is said so, with the estimator. Constants are collected in §3.

### 2.1 Field, breast, octaves (M1)

A border row or column of the array is *dead* when fewer than 0.5 % of its pixels have a tissue value (above the air mode + 40, below saturation) or when saturated pixels outnumber them; the field is the rectangle left. The breast is the largest connected component of {31×31 mean > air + 40}, holes filled. No grain is sought within 2 mm of the breast edge plus one structuring element, nor within one structuring element of a field border that cuts the breast: there the opening of §2.3 is not defined (the element does not fit) and its top-hat is an artefact of the border, not of the tissue.

The same operators are applied at four octaves k = 0…3 (2×2 block means; pixel 0.07·2^k mm): M3 says a calcification is thin *at some octave*, and block averaging is the cheapest scale change that also divides white noise by two per octave.

### 2.2 Anamorphosis: a contrast is a number of noise units (M2)

Let S = G₁ * I (Gaussian of 1 px: about the blur of the detector, the smallest object being two pixels), and H = G₁ * I − G₂ * I the finest band. Over the breast eroded by 30/2^k px, the pixels are split into 24 quantile classes of the local level G₈ * I, and σ(g) is the robust scale (1.4826 × median absolute deviation) of H in each class, interpolated linearly in g. The MAD ignores the small fraction of pixels on calcifications and edges. Define

  Φ(g) = ∫₀^g du/σ(u),  J = Φ(S).

**Proposition 1.** (a) For every flat operator ψ (dilation, erosion, opening by a structuring element, attribute opening, regional maxima, dynamics) ψ(Φ∘S) = Φ∘ψ(S) up to the values, i.e. the level sets are transformed identically. (b) For the opening γ_B, W(x) := J(x) − γ_B J(x) = ∫ from γ_B S(x) to S(x) of dg/σ(g). (c) If S is perturbed by δ at level g, J is perturbed by δ/σ(g) + O(δ²σ′/σ²): to first order the band fluctuation of J has scale 1 at every level.

*Proof.* Φ is continuous and strictly increasing (σ > 0). A flat operator acts on each threshold set {S ≥ t} separately and stacks the results (Serra 1982, ch. XII; this is the definition of flatness); Φ relabels the thresholds, {Φ∘S ≥ Φ(t)} = {S ≥ t}, which gives (a). Then γ_B J = Φ(γ_B S) and (b) is the fundamental theorem of calculus. (c) is Taylor's formula with Φ′ = 1/σ. ∎

What it buys. The anamorphosis is Serra's term for an increasing change of grey scale; choosing Φ′ = 1/σ is the variance-stabilising transformation of statistics, and it is the idea of Karssemeijer's noise equalisation for mammograms (the physics of the level-dependent noise: literature §4.4). By (b), a top-hat of J is the top-hat of S *measured in the metric dg/σ(g)*: the height of a bright detail above its surroundings, each grey level of the climb counted in the noise units of that level. This remains right when the detail is so bright that the noise at its top differs from the noise at its foot, which a division by a local σ would not handle. All later thresholds (1.5, 2.5, 4 units) are thereby numbers of noise units, the same in every image, level and octave. The unit is the scale of the band H; for white noise the standard deviation of J itself is 1.49 units. Since σ is estimated from the band of the image, "noise" here means all fine fluctuation of normal tissue, quantum noise and fine texture together, which is what M2 states.

### 2.3 Thin top-hat: what is narrower than five pixels (M3)

B is the digital disc of diameter 5 px, γ_B the opening, W = J − γ_B J ≥ 0.

**Proposition 2.** Let J = b + c with c ≥ 0 supported on a set C in which no translate of B fits. Write ω for the oscillation of b over distances ≤ 5 px, and κ(x) for the largest deviation of b from its tangent plane at x within 5 px. Then
 for x ∈ C: c(x) − ω ≤ W(x) ≤ c(x) + κ(x); for x ∉ C: 0 ≤ W(x) ≤ κ(x).
In particular an affine background contributes nothing.

*Proof.* γ_B J(x) = max over translates B_z ∋ x of min over B_z of J. *Upper bound on γ.* Every B_z ∋ x contains a point y ∉ C, where J(y) = b(y) ≤ b(x) + ω; hence γ_B J(x) ≤ b(x) + ω and, on C, W(x) ≥ c(x) − ω. *Lower bound on γ.* γ_B is increasing and J ≥ b, so γ_B J ≥ γ_B b. Let ℓ be the tangent plane of b at x. The affine function ℓ attains its minimum over the digital disc at one of its points v; translate the disc so that v falls on x: on this B_z, min ℓ = ℓ(x) = b(x), and b ≥ ℓ − κ(x), so γ_B b(x) ≥ b(x) − κ(x). Hence W(x) = b(x) + c(x) − γ_B J(x) ≤ c(x) + κ(x). ∎

So W is the calcification itself, to the roughness of the background at the 5-pixel scale; smooth masses, the fat–gland ramp and the thinning of the periphery are removed (κ is second order). What W keeps besides calcifications is exactly what is thin in at least one direction: noise peaks and ridges (fibres, vessel walls). The top-hat is Serra's; the choice "thin" rather than "small" is deliberate, because the form of a calcification is not known (irregular, linear, branching forms are the suspicious ones) whereas its narrowness at some octave is.

### 2.4 Grains: maxima that stand out (M3)

A grain is a regional maximum of W′ = W·1[W ≥ H₁] whose *dynamics* is at least H₀ (H₁ = 1.5, H₀ = 2.5). The dynamics of a maximum p (Grimaud 1992) is W(p) minus the highest level to which one must descend to reach a higher point; it is the persistence of p in the filtration by superlevel sets.

**Proposition 3 (stability; Cohen-Steiner, Edelsbrunner, Harer 2007).** If ‖W − W̃‖∞ ≤ ε, the maxima of W of dynamics > 2ε correspond one-to-one to maxima of W̃ whose dynamics differ by at most 2ε. Hence a threshold on dynamics, unlike a threshold on height or on area, cannot be crossed by a perturbation smaller than half the margin, and a noise bump on the flank of a calcification (large height, small dynamics) is not a second grain.

**Proposition 4 (the pre-selection loses nothing).** Scores (§2.6) are given only to grains with a length contrast T_L ≥ T₀ = 4 (§2.5). Let p be any regional maximum with T_L(p) ≥ T₀ for some L, λ = W(p) − T_L(p), and C the connected component of {W′ > λ} containing p. Let q* be the highest maximum of C. Then dyn(q*) ≥ T_L(p) ≥ T₀ > H₀ and T_L(q*) ≥ T_L(p).

*Proof.* By definition of the diameter opening (§2.5), λ is the highest level at which the component of p reaches extent L; above λ it is C, of extent < L. A path from q* to a strictly higher point must leave C, since q* is the top of C, so it passes through a level ≤ λ: dyn(q*) ≥ W(q*) − λ ≥ W(p) − λ = T_L(p). And q* and p share C, hence the same λ: T_L(q*) = W(q*) − λ ≥ T_L(p). ∎

So every object that can score keeps its top maximum as a grain, with the largest contrast among its maxima: for any H₀ ≤ T₀ the selection by dynamics removes only secondary maxima. H₀ is then a matter of economy and of how many secondary maxima are passed to §2.7, not of detection. The floor H₁ only bounds the cost of the connected operators; it changes a contrast by at most H₁, in favour of the candidate (levels below H₁ are treated as 0).

### 2.5 Length contrasts: a calcification is shorter than what lies under it (M3)

For a connected set, let ext be its Feret extent (largest of its extents in the four directions 0°, 45°, 90°, 135°). The diameter opening is γ^diam_L(W′)(p) = sup{v : the component of {W′ ≥ v} containing p has ext ≥ L}, computed by union-find over the pixels in decreasing order (`morpho.diam_open`), and

  T_L(p) = W(p) − γ^diam_L(W′)(p),  L ∈ {8, 15, 30} px of the octave.

**Proposition 5.** (a) "ext ≥ L" is an increasing criterion, so γ^diam_L is an attribute opening (Breen and Jones 1996) and 0 ≤ T_L ≤ W. (b) T_8 ≤ T_15 ≤ T_30. (c) If p lies on a connected set R with ext(R) ≥ L on which W ≥ h, then T_L(p) ≤ W(p) − h. (d) If the component of {W′ > η} containing p has extent < L, then T_L(p) ≥ W(p) − η.

*Proof.* (a) A set containing a set of extent ≥ L has extent ≥ L; the opening property follows from Breen–Jones. (b) The criterion strengthens with L, so γ^diam_L decreases in L. (c) R is inside one component of {W′ ≥ h}, of extent ≥ L, so γ^diam_L(p) ≥ h. (d) For v > η the component of p in {W′ ≥ v} lies in the component of {W′ > η}, of extent < L. ∎

By (c), a bead or a crossing on a fibre of height h is credited only with its *excess over the fibre*; a point of a ridge has T_L ≈ 0. By (d), a calcification of extent < L on a background where W is below η keeps all its height but η. This is the precise form of "a calcification stands above everything longer than itself", and it is how confusion C2 is met without any assumption on the shape of the calcification other than its extent. Three lengths are used because the right L is not known: L must exceed the calcification (0.56, 1.05, 2.1 mm at octave 0, doubling per octave), while a larger L credits more of the tissue. Which L speaks is decided by significance (§2.6). This step came from reading the false detections of a first detector (difference of Gaussians): they were beads on fibres, with high height and small excess over the fibre.

### 2.6 The score of a grain: rare with respect to the grains of its own image (M4)

A cell is an (octave, length) pair: 12 cells. In a cell of one image let N be the number of grains with T_L ≥ T₀ = 4 and b the scale of their excesses e = T_L − T₀, estimated by b = median(e)/ln 2. M4 says the excesses of background grains are exponential (the peaks-over-threshold limit for light tails, Pickands 1975; the heights of maxima of a random field over a high level, Adler 1981). Define

  NFA_cell(v) = N·exp(−(v − T₀)/b),  S(p) = max over the three L of −ln NFA_cell(T_L(p)).

**Proposition 6.** If the N excesses of every cell are independent exponential variables of scale b, the expected number of grains of an image with S ≥ s is at most 12·e^{−s}. Hence the calcification threshold S ≥ ln 12: at most one background grain per image is expected above it.

*Proof.* In one cell the expected number of grains with −ln NFA_cell ≥ s is N·P(e ≥ b(s + ln N)) = N·e^{−s}/N = e^{−s} when s ≥ −ln N, and at most N ≤ e^{−s} otherwise. A grain has S ≥ s if it passes in at least one of its three cells; summing over the 12 cells gives the bound. ∎

This is the a-contrario principle of Desolneux, Moisan and Morel: a structure is detected when the model of the background expects less than one such structure. Three properties matter. *The null is the image's own.* N and b are estimated on each image and cell, so that a textured, grainy breast raises its own bar; no threshold on contrast is set by me. *The estimate is robust.* The median excess is not moved by calcifications as long as they are fewer than half of the N grains, and what they add raises b, i.e. lowers the scores: errors of estimation are conservative. *The cells are comparable.* S is a logarithm of an expected count in every cell, so grains of different octaves and lengths can be compared, merged and counted on one scale, which the following steps need.

*How well the null holds* [`calib7.py`]. The ratio of the number of grains above 2 medians to that above 1 median should be 0.5 under the exponential law: its median over images is 0.48–0.52 in the 12 cells; from 2 to 3 medians, 0.47–0.58. The tail is exponential near the median and slightly heavy beyond at coarse octaves. Farther out it is heavier: the number of grains with −ln NFA_cell ≥ 0 per image and cell has median 2 to 6 where the model expects 1, and in the four women without any paint the images hold 3.5 grains with S ≥ ln 12 on average (median 2), where Proposition 6 allows 1. So the bound of Proposition 6 is exceeded about threefold on images that the annotators left unpainted. The excess is made of the confusions C2–C4 (structured bright details, which the exponential law of the bulk does not describe) and of unpainted calcium (§1.2 (ii)); I have not separated the two. The score orders grains correctly (the fraction of grains in paint rises from 1 % to 65–79 % along S, table in §2.7); as an absolute expected count it is optimistic by a small factor.

### 2.7 Particles: one object, one particle (M5), and the size-class prior (M6)

*Merging across octaves.* A calcification responds at neighbouring octaves at the same place. Grains of different octaves closer than 4 pixels of the coarser octave are one object, represented by the grain of highest S.

*Resolution.* Two maxima of one octave are two objects only if they are resolved.

**Proposition 7.** For a maximum p, dyn(p) < W(p)/2 if and only if p is connected to a higher maximum inside {W′ > W(p)/2}, i.e. the dip between p and a higher peak stays above half the height of p. (Immediate from the definition of dynamics.)

A maximum with dyn < W/2 is taken as part of the object of the higher peak. Half height is the classical convention of resolution (Rayleigh, Sparrow: two peaks are resolved when the dip between them is marked); it is a convention, and the same one defines bodies below.

*Absorption by a coarser object.* The body of a grain is the connected component of {J ≥ J(p) − W(p)/2} containing p (its half-contrast set), computed in a window of ±24 px; if it runs out of the window it is not a compact object ("leaks": a ridge or a plateau). A grain whose peak lies in the non-leaking body of a grain of a *coarser* octave is part of that coarser object when the coarser grain (the host) is itself a detected calcification (S_host ≥ ln 12) and scores at least as much as the grain. This is confusion C3: the surface relief of a coarse calcification is a set of fine grains inside its body. The condition that the host be a detected object came from one error read in the images: a tissue blob of score −2.2 had absorbed a real cluster lying on it (w08 MLO); a soft blob is not a calcification and has no relief to explain.

*What these steps do* [`ablate7.txt`; single view, score ≥ 0, before time and two views; missed targets / false regions / false women]: full 4 / 28 / 6; without particles (all grains kept) 3 / 40 / 9; without absorption 3 / 32 / 7; absorption by any higher-scoring host 6 / 24 / 6.

*Size-class prior.* The score says how rare a grain is, not how likely it is to be calcium. M6: at equal S, coarse grains (octaves 2–3; thin at 1.4–2.8 mm) are less often calcium than fine ones, because soft nodular densities are common at that scale and coarse calcifications are not (C4). This is the one place where "what is calcium" must come from the paint [`octpaint.py`; particles in the zone of the 122 images that have paint; "in paint" = within 4 px of it]:

| S | [−3,−1.5) | [−1.5,0) | [0,1.5) | [1.5,2.48) | [2.48,4) | [4,6) | [6,9) | ≥ 9 |
|---|---|---|---|---|---|---|---|---|
| fine: in paint / all | 95/7072 | 81/2002 | 81/695 | 39/238 | 67/246 | 73/194 | 86/186 | 201/311 |
| coarse: in paint / all | 9/5724 | 6/1403 | 6/413 | 4/97 | 8/87 | 7/41 | 21/47 | 81/103 |

For S < 6 the Mantel–Haenszel common odds ratio fine/coarse is 6.52, and the log-odds of the fine class grow by β = 0.543 per unit of S (weighted least squares on the six bands). If odds_fine(S) = exp(α + βS) and odds_coarse(S) = odds_fine(S)/OR, a coarse particle of score S is as often calcium as a fine one of score S − δ, δ = ln OR/β = 3.45. The evidence of a particle is therefore S for octaves 0–1 and S − 3.45 for octaves 2–3; from here on S denotes this evidence. The parameter is estimated from targets, by a closed-form estimator of a two-parameter model. Its uncertainty is large: δ = 3.81 on the odd-numbered women and 2.77 on the even, 3.00 to 3.72 leaving one woman out; only 40 coarse particles with S < 6 lie in paint [`octpaint2.py`]. The table also shows the limit of M6: for S ≥ 6 the two classes do not differ, so a constant odds ratio is wrong there. The operator applies δ at all S; a coarse particle with S ≥ 5.93 stays above ln 12 after the shift, so the simplification demotes no strongly significant coarse calcification below the detection threshold, but it lowers their weight in the group tests. Effect of the prior on the full decision rule before the constellation rule [`tv8.txt`, `tv8_Ksig.txt`]: with it 4 missed / 18 false / 0 women missed / 4 false women; without it 5 / 17 / 1 / 5.

### 2.8 Groups: more calcifications than the image would put there (M7)

Points: the particles with S ≥ s lying in the zone Z (the breast minus a band of 6 mm along its edge; C6), n(s) of them. Tests: every point as centre c, radii r ∈ {1, 1.4, 2, 2.8, 4, 5.6, 8} mm, thresholds s ∈ {−3, −1.5, …, 12}; k = number of points of D(c, r), the centre included; only k ≥ 3 is tested. Two nulls:

- global: given the centre, the other n(s) − 1 points are independent and uniform on Z: P_g = P(Bin(n(s) − 1, |D∩Z|/|Z|) ≥ k − 1);
- local: given the m points of D(c, R), R = 20 mm, the other m − 1 are independent and uniform on D(c, R)∩Z: P_l = P(Bin(m − 1, |D(c,r)∩Z|/|D(c,R)∩Z|) ≥ k − 1).

  NFA(c, r, s) = n(s)·7·11·max(P_g, P_l).

**Proposition 8.** Under the global null, and also under the local null, the expected number of tests with NFA ≤ ε is at most ε.

*Proof.* Under the global null P_g is the tail probability of the statistic k − 1 under its own law, so P(P_g ≤ t) ≤ t, and max(P_g, P_l) ≤ t implies P_g ≤ t. For a fixed threshold s there are 7 n(s) tests, each passing with probability ≤ ε/(77 n(s)): at most ε/11 expected; sum over the 11 thresholds. Under the local null the same holds with P_l (conditionally on the points of each D(c, R), hence unconditionally). ∎

Why two nulls. The grains of normal tissue are not uniform in the breast: dense regions hold many (C5). With the global null alone every dense patch is a "cluster": 94 false regions and 18 false women at score ≥ 0, against 28 and 6 with both [`ablate7.txt`, `A_global`]. The local null asks the right question, "denser than the 20 mm around it", but alone it would accept three points in an otherwise empty neighbourhood however many such triples the breast holds; the global null prevents that. Taking the larger of the two p-values makes the test valid under either, at the price of power. The radii up to 8 mm and the minimum of three points are the lexicon's notion of a group (≥ 5 within 1 cm in the 2013 edition, with three used widely; literature §1.4), not fitted; the thresholds on S let a group be made of a few strong calcifications or of many weak ones, the union bound paying for the choice. Weak particles (S down to −3, far below the detection threshold of a single calcification) count: a group is evidence that no member carries alone.

*Extraction.* The most significant disc becomes a region, located at the centroid of its members; the points within max(10 mm, r) of it are removed and the tests recomputed on the rest; a region is not created within 15 mm of an accepted one. The exclusion distance is the size of a target (median diameter 16.7 mm; estimated from the regions, [`facts.py`]): two answers inside one target would be one found and one false. The single-view score of a region is a = −log₁₀ NFA of its disc.

The local null as built is still too kind to texture: inside D(c, 20 mm) the grains of tissue are themselves clustered. I measured this (a local K-function on the prior images gives a squared coefficient of variation c² of the local intensity of 0.14–0.31 for r ≥ 2 mm [`disp2.py`]) and built the corresponding negative-binomial null. It was not adopted: it lowers all scores together and moves along the same error curve as a higher threshold (8 missed / 17 false at score ≥ 0, [`ablate7.txt` `A_cox`]) because real clusters and texture are both over-dispersed in the same way (§6).

### 2.9 Time: stable groups are not targets (M8)

*Frame.* The chest side is the vertical border with more breast; the nipple is the centre of the breast points farthest from it; coordinates are taken relative to the nipple, mirrored to a common side. Measured on strong particles present in both exams [`time8.py`]: of the pairs in excess of chance, 41 % lie within 5 mm, 69 % within 10 mm, 84 % within 15 mm, 89 % within 20 mm. Hence TOL_T = 15 mm for "the same place".

*Stability by score.* A recent group of score a is **stable** when the prior image of the same view holds, within 15 mm, a group of score ≥ a.

**Proposition 9.** Under M8, (a) if a group is unchanged and the exams are exchangeable, the rule declares it stable with probability at least 1/2 whenever its prior counterpart is extracted and registered; (b) a group with no counterpart is declared stable with probability at most the expected number of prior groups of score ≥ a in a disc of 15 mm.

*Proof.* (a) (a_recent, a_prior) is an exchangeable pair, so P(a_prior ≥ a_recent) ≥ 1/2. (b) Markov's inequality on the count of prior groups in the disc. ∎

With 34 groups on the 76 prior images and a zone of median area 19 107 mm², (b) is about 0.45 × 0.037 = 0.017 per recent group [`final_eval.txt`, `zonearea.py`]: the rule almost never removes a new group by accident, and removes a stable one only half the time. It is a rule of low power by construction; it could not be otherwise without identifying the calcifications, which the next rule does.

*Old constellations.* M8: a group moves as a whole by a shift t, |t| ≤ 15 mm, and deforms by at most ρ = 1 mm. Let the recent group have members P₁…P_k (the points of its disc) with scores, and let Q be the particles of the prior image with S ≥ −3. For a shift t = Q_q − P_i (anchor: member i on prior particle q, |t| ≤ 15 mm), let j(t) be the largest number of members that can be matched *one-to-one* to prior particles within ρ after the shift (an assignment problem), and j the maximum over anchors. Let r_g be the radius of the group about its centroid, B the disc of radius 15 + 3r_g + ρ about the centroid, m the number of prior particles in B and A the area of the breast in B.

**Proposition 10.** If the m prior particles of B are independent and uniform on the breast part of B, independently of the recent group, the expected number of anchors under which at least j − 1 other members are matched one-to-one is at most
  NFA_match(j) = k·m·P(Bin(m − 1, (k − 1)πρ²/A) ≥ j − 1).

*Proof.* Fix an anchor. All shifted members lie within r_g + 15 mm of the centroid, and their discs of radius ρ inside B. The j − 1 matched prior particles are distinct and lie in the union U of the k − 1 discs of radius ρ around the other shifted members, |U| ≤ (k − 1)πρ². The number of the m − 1 other particles falling in U is binomial with parameter |U ∩ breast|/A ≤ (k − 1)πρ²/A. There are at most k·m anchors. ∎

A group is **old** when all its members are matched (j = k) with NFA_match ≤ 1. An old group has **not increased** when the mean difference d of the scores of its members and of their matched prior particles is not significantly positive: z = d·√k/σ_S < 1.645, with σ_S = 3.9 the spread (1.4826 MAD) of the score difference of one calcification identified in both exams [`time14.py`; 87 pairs from triples of individually significant particles identified by the same constellation test]. An old group that has not increased is not an answer. Under stability d is symmetric about 0 apart from a selection effect (the members were selected in the recent exam, which biases d upward): the test errs towards "increased", that is towards keeping the group.

The one-to-one requirement is essential and was found by an error of mine: the first version matched each member to its nearest prior particle, so that one prior particle "matched" three members of a tight group, and four targets were declared old [`time11.py`, kept as history]. With one-to-one matching, of the 57 recent groups of single-view score ≥ 0 (36 in targets, 21 not), 6 are old [`time13.txt`]:

| group | k | NFA_match | z | constellation rule | score rule |
|---|---|---|---|---|---|
| w09 MLO, target | 3 | 0.002 | 5.5 | old, increased: kept | not stable |
| w17 MLO, second group in a target | 4 | 0.8 | 2.6 | old, increased | stable: removed |
| w25 CC, false | 5 | 0.027 | 2.3 | old, increased | stable: removed |
| w35 MLO, false | 5 | 4·10⁻⁷ | 1.5 | old, not increased: removed | stable: removed |
| w30 CC, false | 3 | 0.036 | −1.0 | old, not increased: removed | not stable |
| w38 CC, false | 3 | 0.069 | 0.0 | old, not increased: removed | not stable |

The target w09 MLO is the instructive case: its three calcifications were all there before, at scores −1.1, 1.9, 5.5, and are now at 2.7, 28.5, 12.3. It is old and increasing, which is exactly what the problem statement calls suspicious, and a rule that removed whatever was present before would have missed the woman (measured: without the test of increase, 5 missed instead of 4). Two things should be said against the rule. First, it was built after reading the w30 error on these same 38 women, and it changes three regions; its value on new women is unknown. Second, many targets are *partly* old (w15 CC: 9 of 15 members matched, NFA 2·10⁻⁷; w15 MLO 7 of 12; w25 CC 7 of 14; w14 MLO 4 of 7): requiring all members to be matched is what keeps them, and a group whose every member was visible before but which the radiologist still marked, with z < 1.645, would be lost. None of the 36 is in that case; w17 MLO (4 of 4 matched, z = 2.6) is the nearest.

Sensitivity [`time13.txt` (3)]: the answers do not change for σ_S anywhere below 13 (above it w09 MLO would count as not increased), nor for the level of the test between 1.0 and 2.33, nor for ρ = 1.5 mm; at ρ = 0.75 mm the w38 group is no longer matched (16 false regions instead of 15). ρ = 1 mm is weakly estimated: the distances of matched strong particles after a shift exceed chance up to about 1.75 mm, half of the excess within 1 mm [`time11.txt` (1)]; a tolerance proportional to the distance from the anchor would be the better model (§7).

Both rules apply only to the answer regions. Stable and old groups remain calcium: their members are answered as calcifications (§2.12).

### 2.10 Two views: a real group is seen twice (M9)

Let A be a group of one view and B a group of the other view of the same exam, with NFA_A ≤ 1, NFA_B ≤ 1, at nipple distances differing by at most TOL_V = 20 mm (82 % of the target pairs, §1.2; estimated from the regions). Let τ = NFA_A·NFA_B and f the fraction of the zone of the other image lying in the band of nipple distances within ±20 mm (the larger of the two directions).

**Proposition 11.** If the two views are independent and each satisfies its null, the expected number of pairs of tests (one per view, in the band, each of NFA ≤ 1, product of NFAs ≤ τ) is at most
  NFA_pair = f·τ·(1 − ln τ).

*Proof.* Let p, q be the p-values of a test of A's image (N_A tests) and of B's image (N_B tests): independent, each stochastically larger than uniform. The event {N_A p ≤ 1, N_B q ≤ 1, N_A p·N_B q ≤ τ} is a lower set in (p, q), so its probability is at most its value for uniform variables, which is (N_A N_B)^{−1} times the area of {(u, v) ∈ [0,1]² : uv ≤ τ} = τ(1 − ln τ). For each test of one image, the tests of the other lying in the band are, under the null of uniform points, a fraction f of N_B in expectation. Summing over N_A·f·N_B pairs gives the bound. ∎

The factor (1 − ln τ) is Fisher's: a product of two p-values is not a p-value. My first version used f·τ, which is not a bound; the correction changed no decision on the 38 women but lowers every pair score [`tv8.txt`, `tv8_nofisher.txt`]. An approximation remains: the band is evaluated at the centroids of the regions, not at the disc centres of the tests.

A consequence should be stated plainly. Since each of A, B has NFA ≤ 1, NFA_pair ≤ f at worst; on the 38 women f lies between 0.09 and 0.45, so *every* pair in the band passes the allowance of 0.5 below. The rule is in effect: "a group that is meaningful at level 1 in each view, at the same nipple distance, is an answer", with at most f ≤ 0.5 false pairs expected per exam under independence. The pair score only orders them.

### 2.11 The decision

The targets ask for zero error of both kinds, so the allowance of false alarms is the natural unit: one expected false region per woman under the nulls, split evenly between the single-view tests and the pairs (E_SINGLE = E_PAIR = 0.5; a convention). A region that is neither stable nor old-and-not-increased is an answer when
 a − log₁₀(2/E_SINGLE) ≥ 0 (its NFA is at most 0.25: two images per exam), or pair score − log₁₀(1/E_PAIR) ≥ 0 for some partner,
and its final score is the larger of the two left-hand sides; the region threshold is 0. Measured before the constellation rule [`tv8.txt`]: singles alone at this allowance miss 7 targets with 16 false regions; the pairs recover 3 targets (w02 CC, w31 CC, w31 MLO, each too weak alone) for 2 more false regions (w34 CC, w30 MLO).

### 2.12 The calcifications of a group

A calcification is answered when S ≥ ln 12 (Proposition 6). Inside an accepted group this is too severe: the group itself is evidence for its members.

**Proposition 12.** Let D be the disc of a group meaningful at level 1 (whether or not it is stable), and for a threshold t let μ(t) be the expected number of background particles of score ≥ t in D, estimated from the density of such particles outside D: μ(t) = max(n_out(t)·|D∩Z|/|Z∖D|, m_out(t)·|D∩Z|/|(D(c,R)∖D)∩Z|). If the particles of D with score ≥ t are answered for the lowest t ≥ s with μ(t) ≤ 1, then at most one background particle is expected among the answers of each group (under either null).

This is the definition of μ, with the same convention as for single grains (one expected false answer, per group instead of per image). A member gets the score max(S, ln 12 − ln μ), which puts it on the scale of the threshold. Measured against the paint [`members.py`]: over the 36 recent groups lying in target regions the sum of μ is 6.8 for 128 promoted members, 90 in paint; the rule raises the strokes found inside target regions from 119 to 179 of 387. In the 21 recent groups outside targets, 50 members are promoted and 5 are in paint: the calcifications of a false group are false, and the rule inherits the errors of the groups.

### 2.13 Output

`mc`: every particle with its score (members promoted as above), threshold ln 12. `region_labels`: for each answer region the disc of radius max(r, 2 mm) about the centroid of its members, shrunk where needed to keep discs disjoint and inside the image, so that the centroid of the drawn region is the centroid of the group (checked: 0.07 px at most [`final_eval.txt`]). `region_scores`: the final score, threshold 0. Regions are also output on prior images (the same rules without the time step); they are not judged.
