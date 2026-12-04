# Calcifications and suspicious groups in screening mammograms: a morphological and a-contrario operator

Final report of the lab. Operator: `operators/final/` (`operator.py`, `run(unit)`). Every number below comes from a script in `work/scripts/` whose output is the file named in brackets next to it; §9 maps them.

## 0. Summary and standing

**What was built.** An operator with no trained part, in six steps that follow from a model of the image (§1.4): (i) a noise-equalising anamorphosis, after which a contrast is a number of noise units at every grey level; (ii) a thin top-hat and length contrasts, which measure how far a bright detail stands above everything longer than itself; (iii) an a-contrario score of each grain against the grains of its own image; (iv) the reduction of grains to one particle per calcified object; (v) a-contrario groups of particles under a global and a local null; (vi) two tests of time (a group at least as significant before, or whose every calcification was already there and has not increased, is not an answer) and a test of two views (a group seen in both views at the same nipple distance). Twelve propositions state what each step computes under the model, with proofs or, for two known results, references (§2).

**Result on the 38 women given** [`work/final_eval.txt`, end-to-end run of the delivered operator]:

| error kind | count |
|---|---|
| target regions not found | 4 of 39 |
| false regions | 15 |
| women with regions and no answer | 0 of 19 |
| women without regions and an answer | 3 of 19 (w10, w12, w38) |

This is not zero error, and none of these numbers is a test result: the 38 women are the only data, the model was built by looking at them, and two rules were added after reading single errors on them (absorption only by detected hosts, §2.7, after the miss of w08 MLO; the constellation rule of §2.9, after the false region of w30: it removes three regions). I expect the sealed test set to be worse, mainly in false regions: the group test finds groups of calcium, and what separates a suspicious group from a benign one in this operator is only time and the allowance of false alarms.

**Calcifications** [`work/mcstats.txt`]. Of the 1330 strokes of paint, 554 are answered (42 %); of the 812 strokes of diameter ≥ 0.3 mm, 540 (67 %); of the 469 strokes below 0.2 mm, 4. For these smallest strokes I show that the image holds nothing under them that differs from the tissue 60 pixels away (§5.3), so I count them out of reach of any operator working on these pixels. 672 answers lie in paint and 747 outside on the painted images; I could not judge from the images how many of the latter are unpainted calcium (some certainly are, §1.2).

**What is explained and what is not.** Explained, in the sense of the prompt: the anamorphosis, the top-hat, the dynamics pre-selection (shown to lose nothing), the length contrasts, the scores and the three families of a-contrario tests, each with a proved bound; the thresholds ln 12, 0, and the allowances are the conventions "one expected false answer". Estimated from data by named estimators: the noise law of each image, N and b of each cell of each image, the registration tolerances, the size-class shift (from the paint), the exclusion distance (from the regions). Not explained: sixteen constants set by judgement (§3, class J), most of them in the front end, whose sensitivity I measured only in part; and the grain null, whose bound is exceeded about threefold on unpainted images (§2.6).

**Unfinished.** All 4 misses and all 15 false regions have a cause I can name in the image (§5). For none of them have I shown that the image cannot tell it from a right answer, so by the standard of the lab they are unfinished work, not errors out of reach. The remedies I did build and measure without gain are in §6; those I did not build are in §7.
## 1. The images

Everything below was measured on the 38 women given (152 images); the script behind each number is named in brackets and its output is in `work/`.

### 1.1 What is in an image

**Material** [`facts.py` → `work/facts.txt`]. Each woman has four 12-bit images (CC and MLO, recent and prior); 144 are 4096×3328, 6 are 3328×2560, 2 are 4084×3328; the pixel is 0.07 mm on 122 images and 0.065 mm on 30. The values are "for presentation": bright is attenuating, air is a constant low value, a few pixels saturate. Around the image proper most arrays carry dead bands (blank or saturated header rows and columns, 12 rows at 0.07 mm, 17 at 0.065 mm); the border of the *image field* is therefore not the border of the array, and an operator that ignores this finds "structures" along the band (this produced false regions in two women before the field was modelled).

**The breast.** Inside the field the breast is one connected bright domain against air. Its interior is a cloud of fibroglandular tissue (bright) in fat (dark), smooth at the millimetre scale, crossed by linear structures of every orientation: ligaments, ducts and vessels, which appear as ridges 0.2–2 mm wide and centimetres long. Towards the skin line the breast thins; the manufacturer's processing compensates, which changes both the level and the local noise there, and the skin itself (pores, folds, dermal calcifications) adds small bright details. The literature review (`reports/literature.md` §4.5, §5) describes the processing and the skin as sources of mimics; the images confirm it: without excluding a peripheral band the group stage produces 6 more false regions and finds no additional target [`ablate7.txt`, rows `A_nozone` vs `KsigD`].

**Noise.** The fluctuation of the image in the finest band (difference of Gaussians of 1 and 2 px) is not constant: within one image its robust scale varies with the local grey level by a factor 3.9 in median (quartiles 3.3–4.5) across 24 level classes, and by 3.5 at the coarsest octave used [`facts.py`]. The cause is physical (quantum noise depends on exposure; the presentation look-up curve then stretches levels unequally; literature §4.4–4.5). A contrast of ten grey levels is a strong signal in one part of an image and nothing in another. This is the first fact the operator must absorb.

**Calcifications.** Calcium deposits attenuate far more than tissue, so a calcification is a *bright, compact* spot with a sharp edge, sitting on whatever the tissue does underneath. Sizes run from the limit of the detector (0.1–0.2 mm, i.e. 1–3 pixels) to several millimetres. Read in the images at the painted places, they come in the kinds the BI-RADS lexicon names (literature §1): fine irregular specks in tight groups; round or punctate specks, scattered; coarse dense bodies of 1–4 mm, some with a lucent centre (rim or "eggshell"); parallel tracks along a vessel; and single isolated specks anywhere.

**Other bright compact things.** Normal tissue also makes small bright spots: noise peaks; the crossing of two fibres (two ridges superimposed add up to a compact bump); beads along a fibre; the wall of a vessel seen end-on; small nodular densities of 1–3 mm. These are the confusions, taken up in §1.3.

### 1.2 What is sought, as the targets mark it

**The paint** [`facts.py`, `tiny1.py`, `tiny2.py`]. The calcification masks hold 1330 strokes (8-connected components) on 122 of the 152 images: 387 on recent images inside target regions, 420 on recent images outside any region, 523 on prior images. So the paint marks calcium wherever the annotator saw it, benign or suspicious, recent or prior; four women (w04, w06, w13, w29) have no paint at all. The equivalent diameter of a stroke has quartiles 0.14 / 0.45 / 0.85 mm and maximum 4.2 mm.

Two facts about the paint decide how it can be used.

*(i) The smallest strokes mark nothing that the image holds.* 469 strokes (35 %) are smaller than 0.2 mm (1–7 pixels). Under them the image is indistinguishable from the image 60 pixels away. In noise units of the thin top-hat (§2.3), the maximum within 2 px of the stroke has quartiles 0.9 / 1.5 / 2.6, against 0.9 / 1.5 / 2.4 for the displaced control; without any smoothing or morphology, with z = (pixel − median of its 5×5 neighbourhood)/σ(level), the mean of z over the stroke has percentiles (10, 25, 50, 75, 90) = (−0.94, −0.42, 0.05, 0.56, 1.31) against (−1.01, −0.47, −0.01, 0.53, 1.19) for the control, and the maximum of z within 1 px of the stroke has (0.49, 0.95, 1.49, 2.07, 2.77) against (0.45, 1.05, 1.53, 2.09, 2.70). Only the top 3 % differ (97th percentile of the maximum 4.69 against 3.50). From 0.2 mm upward the strokes do carry signal: the maximum top-hat has median 4.5 for [0.2, 0.3) mm, 9.6 for [0.3, 0.5), 10.6 for [0.5, 1) and for ≥ 1 mm, against 2.0–4.2 for the controls. I conclude that the tiny strokes are positions marked by a reader who had information these images do not contain (another processing, magnification, or simply intent), and that no operator on these images can find them; they are *out of reach by evidence*, and are 119 of the 387 strokes inside target regions.

*(ii) Paint is evidence of calcium, its absence is not evidence of none.* Many bright compact objects that have every property of a painted calcification are unpainted, in painted and unpainted women alike. The paint is used below only where a parameter of the model must be estimated from "what is calcium" (one parameter, §2.7), never as a target for fitting.

**The regions** [`facts.py`]. 39 regions on the recent images of 19 women (19 on CC, 20 on MLO; w25 has two per view; w34 has one on MLO only); none on priors by construction. A region is a blob of equivalent diameter 8.0 to 23.8 mm (median 16.7 mm) drawn generously around a *group of calcifications*: on average 10 strokes per region. Looking at each of the 39 (my reading of the images): 35 are groups of three or more visible calcifications within a few millimetres; the others are a pair of specks inside a mass (w03 MLO), a faint group of which barely two specks rise above the noise (w11 MLO), three coarse specks (w09 CC), and a single large irregular calcification that was not there before (w18 CC). So the regions are what the lexicon calls *grouped* calcifications judged suspicious, plus rare cases judged on other grounds.

What separates a marked group from an unmarked one is not in one image only. 420 strokes on the recent images lie *outside* every region: benign calcifications, scattered or grouped. `PROBLEM.md` states the two further sources of the judgement, and the images show both:

- *Time.* The prior exam was read as normal or benign. A group that is already there, with the same members no brighter than now, is not new; the lexicon and the problem statement say stable groups are less suspicious. But most targets are *also visible in the prior*, fainter or with fewer members: among the 35 target groups the operator finds, the prior image holds a matched subset of the members in many (e.g. 9 of 15 members in w15 CC, 7 of 14 in w25 CC [`time13.txt`]), and the scores of calcifications identified in both exams are higher in the recent exam by 4.5 units in median [`time14.txt`]. "New or increasing" is thus the operative notion, not "absent before".
- *Two views.* A group of calcium is a three-dimensional object and appears in both views of the exam. Its distance to the nipple is roughly preserved between CC and MLO: for the 17 women with one target per view the difference is 8.6 mm in median absolute value, within 20 mm for 14 of 17, 42.8 mm at worst [`tv7.py`]. A chance group of one projection has no reason to have a partner.

### 1.3 What a target is confused with, and why

Each confusion is a statement about the images; each one is met by one step of the operator, or is listed in §5 as unfinished.

| # | confusion | why it resembles the target | what distinguishes it in the image |
|---|---|---|---|
| C1 | noise peaks | a calcification of 0.15 mm is 2 px; so is a noise grain | contrast in local noise units, against the image's own distribution of such peaks (§2.2–2.6) |
| C2 | beads and crossings on fibres, vessel walls | compact local maximum, sharp | the bump rises little above a structure that is *long*; a calcification rises above everything longer than itself (§2.5) |
| C3 | several maxima on one calcification; one calcification seen at several scales | the relief of a coarse calcification looks like a tight cluster of specks | the maxima are not resolved from one another (dip above half height), or lie in the body of a coarser detected object (§2.7) |
| C4 | soft nodular densities of 1–3 mm | bright, compact at coarse scale | none found in one grain; they are more numerous than coarse calcifications: a prior (§2.7) |
| C5 | dense or textured tissue | many weak grains per cm² | the excess must be local: denser than the 20 mm neighbourhood, not only than the breast (§2.8) |
| C6 | periphery: skin, pores, thinning | grains concentrated in a band | position: within 6 mm of the breast edge (§2.8) |
| C7 | benign groups, stable in time | they are real groups of calcium | the same constellation, no brighter, in the prior exam (§2.9) |
| C8 | chance groups of a single projection | significant alone | no partner in the other view (§2.10) |
| C9 | vascular tracks, fragments of rim calcifications, benign groups that are new | real calcium, grouped, new | arrangement (two parallel lines; a ring) and the form of each speck: *not modelled*; see §5 and §7 |

### 1.4 The model

The operator is derived from the following statements. Each has parameters; §3 says how each is set.

- **M1 (field).** The image is defined on a rectangle (the field) inside the array; the breast is the largest connected domain above the air level.
- **M2 (noise).** Within an image, the band fluctuation of normal tissue has a scale σ(g) that depends on the local level g and on nothing else.
- **M3 (calcification).** In the equalised image J (§2.2), a calcification adds a non-negative term c supported on a compact set that is thin at some octave k ≤ 3 (no disc of 5·2^k pixels fits in it) to a background smooth at that scale; and its support is shorter than any normal structure of the same brightness under it.
- **M4 (background grains).** Normal tissue produces thin bright grains too. In each image, at each octave and length, the contrasts of these grains above a threshold are exponentially distributed, with a number and a scale proper to the image.
- **M5 (objects).** One calcification gives one object, though it may have several maxima and respond at several octaves.
- **M6 (size).** A weak coarse grain (thin at 0.3–0.6 mm pixel) is less often calcium than a weak fine grain of the same significance, by a constant odds ratio.
- **M7 (target).** A target is a *group*: at least three calcifications inside a disc of radius at most 8 mm, in excess over what the grains of the image would put there, both on the scale of the breast and on the scale of the neighbourhood (20 mm), away from the breast edge.
- **M8 (time).** Between the two exams of a view a point of the breast keeps its position relative to the nipple up to a displacement of at most 15 mm; a group moves as a whole and deforms by at most 1 mm. The exams are exchangeable for what has not changed. Groups of the prior exam are benign. A target is new or has increased.
- **M9 (two views).** The two views are projections of the same breast: a real group appears in both, at nipple distances differing by at most 20 mm. Chance groups of the two views are independent.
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
## 3. Constants

Class **E**: estimated from the images by a stated estimator. **T**: estimated from the targets, as a parameter of the model (closed form, no search over operator outputs). **C**: convention of the a-contrario method or of the lexicon. **J**: judgement; set once from the geometry of the model or by looking at intermediate images, and *not* derived. "Sens." says whether a sensitivity was measured.

| constant | value | class | source / estimator | sens. |
|---|---|---|---|---|
| σ(g), 24 level classes | per image, octave | E | 1.4826 MAD of the band H per class of level (§2.2) | – |
| N, b per cell | per image | E | count and median/ln 2 of the excesses over T₀ (§2.6) | calibration `calib7.txt` |
| b fallback | ×1.25 of the finer octave when N < 30; floor 0.25 | J | ratio of b between octaves ≈ 1.25 (`mcmiss.txt`) | no |
| TOL_T | 15 mm | E | 84 % of excess pairs of strong particles within 15 mm (`time8.txt`) | 10/15/20/30: false 19/18/18/18, missed 4/4/5/5 (`time10.txt`) |
| ρ | 1 mm | E (weak) | half of the excess of matched distances within 1 mm (`time11.txt`) | 0.75/1/1.5: false 16/15/15 |
| σ_S | 3.9 | E (thin) | 1.4826 MAD of score differences of 87 identified pairs (`time14.txt`) | none below 13 |
| δ (size-class shift) | 3.45 | T | ln OR_MH / slope, from the paint (§2.7; `octpaint.txt`) | halves 2.77–3.81; without: 5/17/1/5 vs 4/18/0/4 |
| SUP | 15 mm | T | size of a target (median diameter 16.7 mm, `facts.txt`) | no |
| TOL_V | 20 mm | T | 14 of 17 target pairs within 20 mm (`tv7.txt`) | 10/15/20/30: false 17/17/18/19, missed 4 (`tv8.txt`) |
| mc threshold | ln 12 | C | NFA ≤ 1 per image over 12 cells (Prop. 6) | `mcstats.txt` at 0, −3 |
| region threshold | 0 | C | expected false / allowance ≤ 1 | curves in `tv8.txt` |
| E_SINGLE, E_PAIR | 0.5, 0.5 | C | one expected false region per woman, split evenly | e₁ 0.25/0.1/0.01: missed 5/6/7, false 15/11/8 (`tv8.txt`) |
| MU_MAX | 1 | C | one expected background member per group (Prop. 12) | no |
| level of the increase test | 1.645 | C | one-sided 5 % | 1.0–2.33: no change |
| KMIN | 3 | C | lexicon: a group is at least 3 (literature §1.4) | KMIN 2: no gain (`tv8_K2.txt`) |
| radii | 1…8 mm, ×√2 | C | lexicon: grouped within 1 cm (literature §1.3) | no |
| half contrast | W/2 | C | resolution convention (Prop. 7); bodies | no |
| T₀ | 4 | J | the tail must start above the bulk of noise maxima; the white-noise sd of J is 1.49 | no |
| H₀ | 2.5 | J | any value ≤ T₀ loses nothing (Prop. 4) | by proof |
| H₁ | 1.5 | J | floor of the connected operators; changes contrasts by ≤ 1.5 | no |
| B | disc of 5 px | J | smallest disc with a centre and an isotropic shape that a 2–3 px grain cannot contain | no |
| G₁ pre-smoothing | 1 px | J | scale of the smallest object | no |
| lengths L | 8, 15, 30 px | J | > B; factor ≈ 2; 30 px = 2.1 mm at octave 0 | a fourth length of 60 px: no gain (history, `work/STATE.md`) |
| octaves | 4 | J | thin at 0.35 mm … 2.8 mm | no |
| merge radius | 4 px (coarser) | J | localisation of a maximum across one octave | no |
| RB | ±24 px | J | a body longer than 10 B is not compact | no |
| D_ZONE | 6 mm | J | skin line and its folds (C6) | without zone: +6 false, 0 fewer missed (`ablate7.txt`) |
| margin | 2 mm + B | J | opening undefined at the edge | no |
| R (local null) | 20 mm | J | larger than a target, smaller than the breast | no |
| CLEAR | 10 mm | J | members of an extracted group | no |
| thresholds s | −3…12, step 1.5 | J | from the weakest particle kept to strong calcifications | no |
| breast mask | 31 px mean, air + 40 | J | separates air from tissue in all 152 images (checked by eye) | no |

Three constants are estimated from targets (δ, SUP, TOL_V). None of them was chosen by the error counts: for TOL_V the error counts would have preferred 10–15 mm (17 false instead of 18), and I kept the value of the estimator. The class J has sixteen entries that are not derived. They are the weak part of the explanation: I can say what each one means in the model and why its order of magnitude is forced, but not why 4 and not 3.5.
## 4. Results on the 38 women

All counts are in-sample (§0). The delivered operator was run end to end on every woman through `run(unit)` [`work/scripts/final_run.py` → `work/final_out/`, `work/final_run.log`] and scored by `work/scripts/final_eval.py` with the matching rule of `PROBLEM.md` [`work/final_eval.txt`].

### 4.1 The four error kinds

| | regions missed (of 39) | false regions | women missed (of 19) | false women (of 19) |
|---|---|---|---|---|
| delivered operator | 4 | 15 | 0 | 3 |

By image: missed w03 MLO, w09 CC, w11 MLO, w18 CC. False: w34 CC (3), w02 MLO, w09 CC, w10 MLO, w12 CC, w14 MLO, w17 MLO, w18 MLO, w21 MLO, w23 MLO, w28 CC, w31 MLO, w38 CC. Of the 15 false regions, 12 are on the 19 women who have target regions and 3 on the 19 women who have none (one each: w10, w12, w38).

### 4.2 How the count was reached

Same grains and particles throughout; only the decision changes [`work/tv8.txt`, `work/time13.txt`, `work/final_eval_*.txt`]:

| decision rule | missed | false | women missed | false women |
|---|---|---|---|---|
| single view, NFA ≤ 1 per woman | 4 | 22 | 0 | 6 |
| + stable by score | 4 | 18 | 0 | 5 |
| single view at allowance 0.5, + stable by score | 7 | 16 | 0 | 4 |
| + two-view pairs at allowance 0.5 | 4 | 18 | 0 | 4 |
| + old constellations not increased (delivered) | 4 | 15 | 0 | 3 |

And what the earlier steps contribute, single view at score ≥ 0, before time and views [`work/ablate7.txt`, `work/grp6_*.txt`]: with the global null alone 3 / 94 / 0 / 18; with both nulls 4 / 28 / 0 / 6; without the zone 4 / 34 / 0 / 7; without particles 3 / 40 / 0 / 9 (§2.7–2.8).

The curve that a stricter allowance follows [`work/tv8.txt`, before the constellation rule]: at single-view allowance 0.25, 5 missed / 15 false; 0.1, 6 / 11 with one woman missed (w18); 0.01, 7 / 8 with two women missed. No threshold gives zero error of either kind: the weakest target found (w09 MLO, final score 0.08) lies below 14 of the 15 false regions and level with the last [`work/errors.txt`].

### 4.3 Is the allowance of false alarms honoured?

The decision allows one expected false region per woman under the nulls. On the 19 women without targets the operator answers 3 regions on 3 women; before the time rules, 7 regions on 5 women [`work/nontarget.txt`]. On the prior exams, which were all read as normal or benign and where no time rule applies, it draws 34 regions on 26 of the 76 images, in 17 of the 38 women [`work/final_eval.txt`]: about 0.9 per exam. So the count is of the order allowed, but this is not a confirmation of the nulls, because most of these groups are not chance: where there is paint, 46 of the 115 promoted members of prior groups lie in paint [`work/members.txt`]. They are benign calcium that was really there. The plain statement is: *the group test detects groups of calcium; it does not know suspicious from benign.* On the recent exams the difference is made by the time rules alone, which remove 7 of the 22 false regions, and for the rest by nothing.

### 4.4 Calcifications against the paint

A stroke is counted found when an answer lies within 4 px of it [`work/mcstats.txt`]:

| stroke diameter (mm) | < 0.2 | 0.2–0.3 | 0.3–0.5 | 0.5–1 | ≥ 1 | all |
|---|---|---|---|---|---|---|
| strokes | 469 | 49 | 192 | 344 | 276 | 1330 |
| found | 4 | 10 | 110 | 214 | 216 | 554 |

On recent images, 179 of the 387 strokes inside target regions and 180 of the 420 outside are found; on priors 195 of 523. Answers: 672 in paint and 747 outside on painted images; per image, median 8, mean 10.0; in the four women without any paint, mean 2.4 per image (median 1, maximum 11). At threshold 0 instead of ln 12: 601 strokes found and 1597 answers outside paint. The member rule accounts for 88 of the 554 (466 without it [`work/mcstats_pair.txt`]).

The goal "no false calcification" is judged by the referees against the image. My own reading, on the sheets of answers I looked at [`work/fig/`], is that the answers outside paint are a mixture of three things of comparable size: unpainted calcifications (certain where a painted cluster continues outside the paint, and in priors of women whose recent image is painted at the same place), vessel-wall and fibre crossings, and the rims of coarse round densities. I have no count for this mixture, and the number 747 should be read as an upper bound on false calcifications, not as their number.

Why the strokes ≥ 0.3 mm that are not answered are not [`work/mcmiss.txt`, before the member rule; 812 strokes]: 458 answered; 243 have a particle but below threshold (175 of them at octave 0; S quartiles −2.1 / −0.7 / 0.7; their W is 8 to 10 noise units, so they are visible, and they fail because the tail of their own image is long: the null of a textured image costs real calcifications); 106 have no grain with T ≥ 4; 3 are represented by a neighbour; 2 have no grain at all. Only 13 are lost by the size-class shift alone.

### 4.5 Cost

Time per woman: median 33 s, maximum 62 s (measured with six women in parallel, one thread each); peak memory median 0.80 GB, maximum 1.18 GB [`work/final_run.log`]. The operator runs from a read-only directory (numba caching is switched off when the directory is not writable) [`work/readonly_test.txt`]. Limits are 30 min and 4 GB.
## 5. The errors, one by one

Each error was looked at in the image at full resolution with the grains, particles and paint overlaid [`work/scripts/fview.py`, `viewo.py` → `work/fig/fmiss*.png`, `ffalse*.png`; listing with scores in `work/errors.txt`]. The causes below are my reading of the images; I am not a radiologist and the specialist referee should check them. "Single" is the single-view score a; "final" the score of the answer.

### 5.1 Targets not found (4)

All four are in women whose other view is found, so no woman is missed; in all four the operator holds no group at all (NFA ≤ 1) within 2 mm of the target.

| target | what the image shows | why the model fails | remedy, status |
|---|---|---|---|
| w03 MLO | two calcifications inside a mass | a group of two is outside M7 (k ≥ 3); with k ≥ 2 allowed, two points in a disc are too common to be meaningful: no gain [`work/tv8_K2.txt`] | view transfer (below): not built |
| w11 MLO | a very faint cluster; only 2 particles survive with S ≥ −3; found in CC (final 2.87) | below the front end: the grains exist with T < 4, the tail of the image is long | view transfer; a lower T₀ inside a band: not built |
| w18 CC | a single large irregular calcification, new | one object is not a group: outside M7 | a test of a single new object (strong particle with no counterpart before): not built |
| w09 CC | three coarse calcifications, weak at octaves 2–3 | their evidence after the size-class shift is low; the same shift is what keeps the woman found in MLO (without it she is missed, §2.7) | scoring of coarse objects by their own null (their bodies, not their thinness): not built |

*View transfer*, the common remedy for three of the four: when a group is accepted in one view, the other view is searched in the band of nipple distances with a null restricted to the band (fewer tests, so k = 2 or weaker particles can be meaningful). It follows from M9 and Proposition 11 with one view fixed. I did not build it: the band is 40 mm wide and the answer must fall within 2 mm of the target, so the rule has to choose a place, and with two weak particles I could not derive how. This is unfinished work.

### 5.2 False regions (15)

| region | single / final | k, s, r (mm) | what the image shows (my reading) | class |
|---|---|---|---|---|
| w34 CC | 1.95 / 4.18 | 16, −3, 8 | many weak grains spread over dense fibrous tissue, none of them a visible calcification | texture |
| w02 MLO | 3.72 / 3.12 | 16, −3, 5.6 | a net of thin fibres; the grains are its crossings | texture |
| w09 CC | 2.41 / 1.81 | 7, −3, 4 | fibres converging to one point; the grains are crossings | texture |
| w17 MLO | 0.76 / 0.15 | 13, −1.5, 8 | nodes of a net of septa | texture |
| w10 MLO | 0.68 / 0.08 | 11, −3, 8 | weak grains beside and on a dense band (muscle edge or fold) | texture |
| w23 MLO | 2.23 / 1.62 | 8, 3, 8 | one large rod-shaped calcification and a chain of elongated ones along the same line (vessel or duct) | linear benign |
| w12 CC | 1.34 / 0.74 | 3, 0, 1 | small calcifications on the two walls of a vessel (tram track) | linear benign |
| w28 CC | 1.04 / 0.44 | 9, −3, 5.6 | a row of calcifications along one straight tubular structure | linear benign |
| w38 CC | 1.26 / 0.66 | 3, 3, 1.4 | one coarse calcification with a lucent centre; the grains are pieces of its rim | one object |
| w18 MLO | 1.08 / 0.48 | 3, 4.5, 1.4 | one coarse round calcification of 3 mm; the grains are its relief | one object |
| w31 MLO | 3.61 / 3.00 | 4, −1.5, 1.4 | one coarse lobulated calcification with two small satellites | real calcium |
| w21 MLO | 1.43 / 0.83 | 3, 1.5, 1 | three round smooth calcifications touching each other | real calcium |
| w34 CC | 1.33 / 3.62 | 3, 3, 2 | two coarse irregular calcifications with satellites, at the nipple distance of the MLO target (this woman has a target in MLO only) | real calcium |
| w34 CC | 0.41 / 2.80 | 4, −3, 2 | weak group, answer only by its pair with the MLO target | pair free-rider |
| w14 MLO | 1.10 / 0.50 | 6, −1.5, 5.6 | five or six punctate calcifications scattered over 8 mm of dense tissue, outside the target | real calcium |

**Texture (5 regions; the largest class).** Groups of many weak particles (k 7–16 at the lowest thresholds, radii 4–8 mm): a patch of fibrous tissue whose crossings give more grains than the 20 mm around it. Cause in the model: the local null takes the grains of a neighbourhood as uniform, and they are not (§2.8). Remedy built: the negative-binomial null, which failed because real clusters are over-dispersed alike (§6). Remedies not built: (a) a null on the *marks*, not only the count: in a texture patch the member scores are those of the local background, in a real cluster they exceed it, so the test statistic should be the sum of the members' excess over the local score distribution; (b) orientation: crossings lie on fibres, so their grains have an elongated T_30 − T_8 signature and their neighbours align. Unfinished.

**Linear benign (3).** Calcified vessel walls and rod-like calcifications are calcium (they belong in `mc`) but are not a group in the sense of M7: they lie on one or two smooth curves. Remedy not built: an a-contrario test of alignment of the members (Desolneux–Moisan–Morel's alignments, here for points on a curve of bounded curvature, the two walls parallel), which would move a linear group out of the answers; the lexicon's "linear, branching" suspicious distributions are also linear, so the test must be on parallel pairs of tracks and smooth long curves, not on linearity alone. Unfinished, and risky without the specialist.

**One object (2).** A coarse calcification with a lucent centre shows a rim that breaks into three or more grains; its half-contrast body is a ring or leaks, so absorption (§2.7) does not see one object. Remedy not built: bodies defined on the closing of the rim (fill the hole of the half-contrast set at the coarser octave), then absorption as now. Unfinished.

**Real calcium (4) and the free-rider (1).** In these the image holds evident calcifications at the answer; the radiologists did not mark a region there, presumably because of their form (coarse, round, smooth, scattered) or because one view sufficed (w34). Nothing in M1–M9 describes the *form* of calcifications or the benign distributions, so the model cannot tell these from targets. This is the main thing missing from the model, not an accident: the literature review (§1–2 of `reports/literature.md`) says that the 4/5 call is driven by morphology and distribution, and I modelled only number, contrast and time. I have not shown that the images cannot tell them apart; I believe they can (round with lucent centre, or uniformly round and scattered, against fine pleomorphic), at least for the larger particles. Unfinished. The free-rider is a defect of Proposition 11 as used: any group with NFA ≤ 1 in the band of an accepted target passes (§2.10); a stricter pair rule (the partner itself rarer, or the partner's place predicted better than by a 40 mm band) would remove it and would also lose w02 CC, w31 CC and w31 MLO, which are found only as pairs.

Of the women without targets, w10 is answered for texture, w12 for a vessel, w38 for the rim of a coarse calcification (she has three such calcifications; the group on another of them is removed by the constellation rule).

### 5.3 Calcifications: what is out of reach

Of the 1330 strokes, 469 are smaller than 0.2 mm in equivalent diameter (119 of them inside recent target regions). For these I compared the image under the stroke with the image under the same stroke displaced by 60 px [`work/tiny1.txt`, `work/tiny2.txt`]:

| statistic | under the strokes | under the displaced strokes |
|---|---|---|
| max of W, stroke dilated by 2 px (quartiles) | 0.9 / 1.5 / 2.6 | 0.9 / 1.5 / 2.4 |
| mean of z over the stroke (10, 25, 50, 75, 90 %) | −0.94 / −0.42 / 0.05 / 0.56 / 1.31 | −1.01 / −0.47 / −0.01 / 0.53 / 1.19 |
| max of z, dilated by 1 px (same percentiles) | 0.49 / 0.95 / 1.49 / 2.07 / 2.77 | 0.45 / 1.05 / 1.53 / 2.09 / 2.70 |

(z = (pixel − median of its 5×5 neighbourhood)/σ(level).) The two columns agree to within the sampling error at every quantile but the far tail (97 % point of the maximum 4.7 against 3.5: a few of these strokes do sit on something). For the rest, no statistic of the pixels under the stroke I could think of differs from the tissue beside it: the paint there is the radiologist's knowledge (a mark placed on a cluster seen as a whole, or on a magnification view), not a measurable object at 0.07 mm. I count these strokes out of reach of an operator on these images, with the reservation that I tested the first-order statistics of single strokes and not a joint statistic of all the strokes of one cluster. For comparison, strokes of 0.3–0.5 mm have W quartiles 7.3 / 9.6 / 12.3 against 2.0 / 2.6 / 3.4 for the control.

The strokes ≥ 0.3 mm that are not answered are *not* out of reach: most are visible at 8–10 noise units and fail the test against their own image (§4.4). A null that excluded the structured part of the tail (fibre crossings, by the alignment of §5.2) would lower the bar for them. Unfinished.
## 6. Built, measured, not adopted

Counts are missed / false regions / women missed / false women on the 38 women. The history of the earlier detectors (difference-of-Gaussians candidates, flank top-hat, ridge penalty, area-opening cells, a fourth length of 60 px, solidity of bodies, grey ratio host/grain) is in `work/STATE.md` with their scripts; none of them is in the operator.

| what | derived from | result | why not adopted | files |
|---|---|---|---|---|
| negative-binomial (Cox) local null: counts over-dispersed with c² measured on priors by a local K-function (0.14–0.31 for r ≥ 2 mm) | M4/C5: tissue grains cluster | 8 / 17 / 0 / 6 at score ≥ 0 (binomial: 4 / 28 / 0 / 6; the binomial at score ≥ 1 gives 9 / 16 / 0 / 4, `grp7_KsigD.txt`) | same error curve as raising the threshold: real clusters and texture share the over-dispersion | `disp1.py`, `disp2.py`, `ablate7.txt` (A_cox) |
| absorption by any coarser host of higher score (not only detected hosts) | M5 | 6 / 24 / 0 / 6 | tissue blobs absorb real clusters lying on them (w08 MLO) | `ablate7.txt` (A_crossS) |
| absorption by half-contrast bodies of the same octave in place of the resolution criterion | M5 | 3 / 27 / 0 / 7 single view; kept the criterion with a proof (Prop. 7) | no clear difference; one fewer mechanism | `ablate7.txt` (A_body) |
| groups of two (KMIN = 2) | w03 MLO | 4 / 29 / 0 / 6 single view; 4 / 19 / 0 / 4 full rule (KMIN 3: 4 / 18 / 0 / 4) | the pair of w03 MLO is still not meaningful | `grp7_K2.txt`, `tv8_K2.txt` |
| temporal test on counts: p-value of the recent count in the disc given the prior count at the registered place | M8 | targets: p ≤ 0.05 for 19 of 36, > 0.5 for 2; false regions: 5 of 21 and 7 of 21 | separates too little; registration at 15 mm makes the prior count noisy | `time7.py`, `time7.txt` |
| Bayes factor "stable" against "new or increasing" from the count of prior particles at the registered place (Poisson models) | M8 | factor > 1 for 22 of 36 targets and 13 of 21 false regions; > 3 for one region | no separation: a count in a disc of 15 mm says too little | `time9.py`, `time9.txt` |
| stability with a margin (prior score ≥ recent − 1, − 2) | M8 | 5 / 16 / 0 / 4; 6 / 16 / 0 / 4 (single view; margin 0: 4 / 18 / 0 / 5) | loses targets that grew | `time10.txt` |
| constellation matching without the one-to-one condition | M8 | 8 missed, one woman missed | wrong (§2.9) | `time11.py`, `time11.txt` |
| old groups removed without the test of increase | M8 | 5 / 15 / 0 / 3 | loses w09 MLO, old and increasing | `time13.txt` |
| unequal split of the allowance (single 0.25, 0.1, 0.01) | §2.11 | 5 / 15 / 0 / 3; 6 / 11 / 1 / 2; 7 / 8 / 2 / 1 (before the constellation rule) | a threshold moved along the error curve, with no reason in the model for the split | `tv8.txt` |
| pair score without the Fisher factor | §2.10 | same decisions | not a bound | `tv8_nofisher.txt` |
| no size-class shift (δ = 0) | M6 | single view 3 / 24 / 0 / 7; full rule 5 / 17 / 1 / 5 | adopted δ = 3.45 from the paint (§2.7); the comparison is given because it is *not* a clear gain in region counts | `ablate7.txt` (A_delta0), `tv8_Ksig.txt` |

Two of these deserve a remark. The over-dispersed null is, in my judgement, the *right* model of C5 and its failure is informative: clustering as such does not separate a suspicious group from fibrous tissue, so the separating variable must be something else (the marks of the points, their alignment; §5.2). And the last row shows that a parameter estimated from the paint, with a derivation, moved the region errors in both directions; I kept it because the estimate does not depend on the operator's answers, and report it as unproven on the region task.
## 7. What I would do next

In the order I believe pays most, each with what it follows from and how it would be measured.

1. **Form of the calcifications (model, missing).** The largest gap: M1–M9 hold nothing on morphology, and 4 of the 15 false regions are real benign-looking calcium, and so, by the paint, are many of the 34 groups of the priors (§4.3). First step, descriptive and without the operator: for the particles of octaves 1–3 measure on the half-contrast body its area, its roundness (area over Feret² ), the regularity of its outline (dynamics of the secondary maxima of W inside the body) and the presence of a lucent centre (a regional minimum of J inside the filled body); tabulate them inside and outside target regions among painted strokes. If coarse round smooth particles are as rare in targets as the lexicon says, the group test should count only the others. This would also replace the size-class shift by something truer than "octave ≥ 2".

2. **One object with a rim.** Fill the holes of half-contrast bodies at octaves 2–3 and take absorption on the filled body. Measured by the two "one object" false regions and by the three eggshell calcifications of w38, with the found targets as control.

3. **Alignment.** An a-contrario test that the members of a group lie on one smooth curve or on two parallel ones (number of tests: pairs of members × a family of curvatures; null: the group's own points permuted in its disc). Linear benign groups and fibre crossings both have this signature; the suspicious linear distribution (fine linear calcifications in a duct) has it too, so the test must be combined with 1. To be decided with the specialist referee.

4. **A null on marks for the group test.** Replace "count of particles above s" by the sum of the members' excess over the local distribution of scores, with the null law obtained by convolution of the empirical local law. It keeps Proposition 8 (a p-value under the local null) and removes the grid of thresholds; it answers the texture class directly.

5. **View transfer** (§5.1), for the three targets missed in one view while found in the other. Needs the choice of a place inside the band; a constellation match across views is impossible (different projections), so the place must come from the strongest local excess inside the band, with the band's own number of tests.

6. **Registration proportional to depth.** The 15 mm and 1 mm tolerances are single numbers; the displacement between exams grows with the distance from the nipple and the chest wall under different compression. Estimating an affine map per pair of images from the strong particles common to both (the 87 identified pairs of `time14.py` show that they exist in most women) would shrink both tolerances and make the constellation test usable on partly old groups: a target whose old members are stable and whose new members are new is the "increasing" case in its exact form, which the present rule only reaches through the scores.

7. **The front-end constants of class J.** A sensitivity table for T₀, H₁, B, L and the merge radius on the stroke statistics (not on the region errors), so that their values are either shown to be indifferent or estimated.

8. **Calibration of the grain null.** Separate, in the threefold excess over Proposition 6 on unpainted images, the structured part (crossings, rims) from the heavy tail of noise, by the alignment of 3 applied to single grains.
## 8. Where each idea came from

| idea | source |
|---|---|
| top-hat, flat operators, anamorphosis as a change of grey scale | Serra, *Image Analysis and Mathematical Morphology* (1982, 1988); Matheron's openings and granulometries behind them |
| noise equalisation of mammograms by the level-dependent noise | Karssemeijer (1993), known to me before the lab (the one idea taken from the detection literature); the physics of the level-dependent noise is in literature §4.4; the integral form Φ = ∫dg/σ is the variance-stabilising transformation |
| Proposition 2 (bounds of the top-hat) | my derivation |
| dynamics of maxima; stability | Grimaud (1992); Cohen-Steiner, Edelsbrunner, Harer (2007) |
| attribute openings; union-find by decreasing level | Breen and Jones (1996); Vincent's area opening (1993); Tarjan's union-find |
| diameter (Feret) opening and the length contrasts T_L; Propositions 4 and 5 | my construction, after seeing that the false detections of a first difference-of-Gaussians detector were beads on fibres |
| a-contrario detection, number of false alarms | Desolneux, Moisan, Morel (2000, 2008); for spots on textured backgrounds Grosjean and Moisan (2009) |
| exponential law of excesses | Pickands (1975); Adler (1981) for maxima of random fields |
| estimating the null on each image and cell by the median | mine; it is what "a-contrario against the image itself" requires |
| half-contrast resolution criterion | Rayleigh's and Sparrow's criteria, transposed to dynamics |
| absorption by detected hosts only | reading the miss of w08 MLO |
| size-class shift | the paint (table of §2.7); Mantel and Haenszel (1959) for the common odds ratio |
| groups in discs with binomial tails | Desolneux–Moisan–Morel's clusters; the lexicon for radii and the minimum of three (literature §1.3–1.4) |
| the local null and max(P_g, P_l) | mine, after the global null gave 94 false regions; Ripley's K for the over-dispersion measurement |
| nipple frame | radiological practice (distance from the nipple is how a lesion is reported in two views; literature §6) |
| stability by score | `PROBLEM.md`: "new or increasing calcifications are more suspicious than ones stable for years" |
| constellation rule and test of increase | the same sentence, and reading the false region of w30 (a triple present at the same relative places in the prior); the one-to-one condition from my own error |
| pairs of views, Fisher factor | a-contrario principle applied to two independent images; Fisher (1932) for the law of a product of p-values |
| member rule | mine; the convention of one expected false answer applied inside a group |
| the tiny-stroke control (displaced strokes) | mine |

No method was taken from the literature on computer-aided detection of microcalcifications beyond the noise equalisation; the review was read for the phenomenon (`reports/literature.md`).
## 9. Files

**Operator** (`operators/final/`): `operator.py` (run, decision, drawing), `detect.py` (field, breast, anamorphosis, grains), `morpho.py` (diameter opening, dynamics, bodies; numba), `particles.py` (scores, particles, size-class shift), `groups.py` (group tests, extraction, members), `temporal.py` (frame, stability, constellation), `views.py` (pairs).

**Reproduction** (from the lab root; single thread per process):
`python work/scripts/final_run.py wNN` for each woman → `work/final_out/wNN.pkl`, log line in `work/final_run.log`; then `python work/scripts/final_eval.py > work/final_eval.txt`, `mcstats.py`, `members.py`, `errors.py`, `nontarget.py` likewise.

| output | script | content |
|---|---|---|
| `work/final_eval.txt` | `final_eval.py` | the four error kinds, timing, memory, agreement with the cache |
| `work/errors.txt` | `errors.py` | every false, missed and found region with scores |
| `work/mcstats.txt`, `mcmiss.txt`, `members.txt` | `mcstats.py`, `mcmiss.py`, `members.py` | calcification answer against the paint |
| `work/tiny1.txt`, `tiny2.txt` | `tiny1.py`, `tiny2.py` | what lies under strokes, by size, with control |
| `work/facts.txt`, `zonearea.txt` | `facts.py`, `zonearea.py` | dataset facts |
| `work/calib7.txt` | `calib7.py` | calibration of the grain null |
| `work/octpaint.txt`, `octpaint2.txt` | `octpaint.py`, `octpaint2.py` | size-class shift and its split-half values |
| `work/ablate7.txt`, `grp7_*.txt`, `grp6_*.txt` | `grp7.py`, `ablate7.sh`, `grp6.py` | ablations of the single-view pipeline |
| `work/disp1.txt`, `disp2*.txt` | `disp1.py`, `disp2.py` | over-dispersion of tissue grains |
| `work/time7.txt` … `time14.txt` | `time7.py` … `time14.py` | registration, stability, constellation, σ_S |
| `work/tv7.txt`, `tv8*.txt` | `tv7.py`, `tv8.py` | two views: nipple distances, pair rule, allowances |
| `work/nontarget.txt` | `nontarget.py` | regions on women without targets |
| `work/readonly_test.txt` | – | run from a read-only copy |
| `work/fig/` | `fview.py`, `viewo.py` and others | the image sheets read for §1 and §5 |

**History and state**: `work/STATE.md` (dated log of every stage, with numbers and decisions); archives of earlier operators `work/final_out_*/` with their `final_eval_*.txt`. **Literature**: `reports/literature.md`.
