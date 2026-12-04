# Calcifications and suspicious groups in screening mammograms: objects, their groups, and what changed between two exams

*Final report, round 2. Operator: `operators/final/` (the round-1 operator is kept in `operators/round1/`, the round-1 report in `reports/FINAL_REPORT_round1.md`). Lab log with every rule entry and its time stamp: `work/STATE.md`. Every number below names its script or its output file in brackets; scripts are in `work/scripts/`, outputs in `work/r2/` unless a path is given.*

## 0. Summary and standing

**What was built.** An operator in the manner of Matheron and Serra, with no trained model: a noise-equalising anamorphosis; flat connected operators (thin top-hat, dynamics, diameter openings) that give *grains*; for each grain the *body*, a level set bounded by the sharpest contour the image holds around it; a-contrario tests for objects, for groups of objects, for the registration of the two exams of a view, for "this group was there and has not gained", for "this body is new", and for pairs of groups in the two views. Round 2 rebuilt the middle of the chain. The referees showed that the round-1 operator did not know what a calcification is (one large calcification was several "particles", and counted as a group), and compared exams in a frame too loose to say what was there before. The answer was a new statement of the model (the body, §1.4 M3′; time on registered objects, M8′) and the steps derived from it.

**Result on the 38 women given** [`eval_FINAL.txt`: the installed operator run from the images; identical in every region and every calcification answer to the frozen run `X1d`, `cmp_FINAL_X1d.txt`]. The four error kinds, never added:

| | round 1 as delivered | round 2 final |
|---|---|---|
| target regions missed (of 39) | 4 | **5** |
| false regions on recent images | 15 | **14** |
| women with targets missed (of 19) | 0 | **0** |
| women without targets answered (of 19) | 3 | **2** (w12, w13) |
| regions answered on prior images (not an error kind; reported) | 34 | 30 |

Zero error is not reached, and the count is nearly where it was. What changed is which errors remain and how many of them are explained. The round-1 answer on w18 was right for a wrong reason (fragments of one body); it is now given by a rule made for it. Two false women of round 1 are gone for reasons stated in advance (w10: a fold and the clipped border; w38: an eggshell that is in the prior); w13 (a group in the chest-wall corner) entered with the recalibrated front end and is unfinished work.

**What to expect on the sealed test** [`k19_score_F.txt`, bootstrap over women within strata, 30 + 30]: missed regions 7.9 (90 % 4–12), false regions 22.1 (13–32), false women 3.2 (1–6); no woman was missed here (0 of 19; the 90 % interval of that rate allows up to 4.4 of 30). I expect errors of all four kinds on the test.

**What I know to be weak**, in order of consequence.
1. *Four of the 19 women are found by a margin smaller than the operator's own instability.* w18 (0.13), w09 (0.23), w03 (0.32), w31 (0.42) have their best true region below 0.5; the three recalibrations of the front end during round 2 moved 5, 9 and 17 regions of score below 1.5 across the threshold (§4.2). w18's answer rests on one estimated rate whose interval includes "not answered" (§2.11).
2. *Time.* The exams of a view register on their own calcifications in 34 of 76 pairs. Where they do, the rule derived in §2.10 is used; where they do not, the two frame rules of round 1 remain, and they dismiss one true target (w08 CC) and the unpainted CC view of w34's lesion; the registered rule itself dismisses one true target (w09 CC) (§5).
3. *The operating point is a convention* (allowances of ½ false region per exam for each of three families of tests), not a rule set from design material as referee E asked; §4.3 says what the design material shows about it.
4. *Fine objects without a body that are answered away from paint are mostly tissue* (my reading: 8–23 % calcium, §4.4); the bound "one false calcification per image" holds for them only in the sense of §2.6.
5. *Rules that came from single errors* (four in round 1, listed in §7.3) and constants that are choices (class J in §3) are not explained by the model, however they score.

**How the work was done.** Every rule of round 2 was entered in `work/STATE.md`, with its source, its constants and what I expected, before its result on the recent images was seen; rules and constants were designed on material that holds no region target (the 76 prior images, the women without targets, paint outside target regions). Three limits of that protocol are stated in §4.2: I have read all 38 women; the "even-numbered half" promised as held out was not held out; acceptance of a step was judged on all 38.

## 1. The images

Measured on the 38 women given (152 images). §1.1–1.3 keep the facts of the round-1 report that stood review, corrected where a referee or a later measurement contradicted them; what round 2 learned is marked **(r2)**.

### 1.1 What is in an image

**Material** [`work/facts.txt`]. Four 12-bit images per woman (CC and MLO, recent and prior); 144 are 4096×3328, 6 are 3328×2560, 2 are 4084×3328; pixel 0.07 mm on 122 images, 0.065 mm on 30. Bright is attenuating; air is a constant low value. Most arrays carry dead bands around the image field. **(r2)** Along the field border the detector also clips: sets at the top of the scale (≥ 4000 of 4095) touch the border where the chest wall or the pectoral muscle is cut, and a breast mask that takes them for breast makes a false edge with "calcifications" along it (31 round-1 answers within 1 mm of the border, 29 of them on the thorax band [`k14_list.txt`]). A skin fold is an edge of air inside the breast's outline; a mask with holes filled hides it (the fold answers of w10 MLO and w25 MLO prior).

**The breast** is one bright domain against air: a cloud of fibroglandular tissue in fat, smooth at the millimetre scale, crossed by ligaments, ducts and vessels (ridges 0.2–2 mm wide, centimetres long), thinning towards the skin, where the manufacturer's processing changes level and noise.

**Noise.** The fluctuation in the finest band (difference of Gaussians of 1 and 2 px) varies with the local grey level by a factor 3.9 in median within one image (quartiles 3.3–4.5) [`work/facts.txt`]. A contrast of ten grey levels is a signal in one place and nothing in another.

**Calcifications (r2).** A calcification is a deposit far more attenuating than tissue, with a boundary: in the image, a *compact bright set bounded by a border as sharp as the detector allows*, sitting on whatever the tissue does underneath. Its calibre runs from the limit of the detector (0.15 mm, two pixels) to the largest painted stroke (4.2 mm). Round 1 described it as "thin at some octave", which is true of the speck and false of the body: a calcification of 3 mm is not thin, and its relief (lobes, a lucent centre, a broken rim) gave several maxima at several octaves that the operator counted as several calcifications. Read at the painted places, the kinds are those of the lexicon (literature review `reports/literature.md` §1): fine irregular specks in tight groups; round or punctate specks, scattered; coarse dense bodies of 1–4 mm, some with a lucent centre or as an eggshell rim, often incomplete; tracks along vessels; single specks. A soft bright nodule differs from a body by its border, whose width grows with the nodule, whereas the border of calcium has the width of the point spread whatever the size (§2.7).

**Other bright compact things**: noise peaks; the crossing of two fibres; beads on a fibre; a vessel wall end-on; small nodular densities. **(r2)** Looking at 45 answers of the operator away from paint, stratified by score and kind [`k18_sheet.py`, my labels in `k18_reading.txt`, table `k18_tab_x1.txt`]: fine objects without body are fibre crossings (7), bright fibre segments (6), soft blobs (2), against 3 sharp dots and 3 unclear, at every score; objects with a body are sharp dots and bodies (17 of 24: unpainted calcifications, members of unpainted groups, vessel tracks), 3 fibre segments, 4 unclear.

### 1.2 What is sought, as the targets mark it

**The paint** [`k23_tiny.txt`]. 1330 strokes on 122 of 152 images: 387 on recent images inside target regions, 420 on recent images outside, 523 on priors; four women have no paint (w04, w06, w13, w29). Stroke diameter: quartiles 0.14 / 0.45 / 0.85 mm, maximum 4.2 mm.

*(i) The tiny strokes (r2, replacing the round-1 explanation).* 469 strokes are under 0.2 mm (1–7 pixels): 119 of the 387 inside target regions, 150 of 420 outside, 200 of 523 on priors [`k23_tiny.txt`]. `PROBLEM.md` says such dabs "can be marks of the annotation with nothing beneath"; round 1 claimed a reader with information the images lack, which nothing supported. What the images show [`k18_iso2.txt`, on the 466 inside the breast mask]: under the tiny strokes that have other paint within 6 px (311) the thin top-hat is that of the control 60 px away (AUC 0.48, 90 % 0.45–0.51; 4.5 % above the control's 95th percentile): they are the ragged fringe of larger strokes and marks with nothing beneath. Of the 155 isolated ones, those of 1–3 px are also at the control (7 % above its 95th percentile, n 126); only the isolated ones of 4 px or more carry a signal (27.6 % above the control's 95th percentile, median top-hat 1.62 against 1.18 noise units, n 29). The operator answers 2 of the isolated ones [`k18_iso_x1.txt`]. So nearly all tiny strokes are out of reach *by evidence* (nothing in the image tells them from the control), and at most about ten isolated specks of 4–7 px (the excess over the control among the 29) are real, weak calcifications below the operator's threshold: lowering the threshold to reach them would answer the control at the same rate, and I do not.

*(ii) Paint is evidence of calcium; its absence is not evidence of none.* **(r2)** This now has a number: of the operator's answers away from paint that have a body, 68–91 % are calcium by my reading (unclear counted as tissue or as calcium) [`k18_tab_x1.txt`]. The paint cannot be the judge of false calcifications for bodies; it is one for fine objects only in part.

**The regions** [`work/facts.txt`]. 39 regions on the recent images of 19 women (19 CC, 20 MLO; w25 two per view; w34 on MLO only), equivalent diameter 8.0–23.8 mm, median 16.7. 35 are groups of three or more visible calcifications within a few millimetres; the others are a pair of specks in a mass (w03 MLO), a faint group (w11 MLO), three coarse specks (w09 CC) and a single large irregular calcification that was not there before (w18 CC; its MLO view is the same body). 420 strokes on recent images lie outside every region: benign calcium, scattered or grouped. Two more sources of the judgement, both stated by `PROBLEM.md`:

- *Time (r2).* The prior exam was read as normal or benign. Most targets are *visible in the prior*, fainter or with fewer members; "new or increasing" is the notion, not "absent before". Measured on the places where the two exams register (§2.9): a painted answer has its counterpart in the other exam with probability 0.72 (0.62–0.80), within 0.83 mm (σ of the matched component; 95 % within 2 mm); an unpainted one with probability 0.33 [`k22_mix_x1.txt`]. Calcium persists; what is not calcium repeats half as often. A weak object of one exam (S < 15) is absent from the other more often than not, in either direction [`k9_q.py`, `work/STATE.md` 20:50]: *one weak object cannot be called new*. And benign change exists: an eggshell fragment of w38 CC grew between the exams (referee P), a member of the stable group of w09 CC went from 0.08 to 1.29 mm² [`k10_grown_b3.txt`]. Of the 20 target groups that reach a time rule in the final run, two are, by every measure I have, unchanged (w08 CC, w09 CC): the clause "an unchanged group is not sought" is contradicted by the targets one time in ten, and I keep it knowing the cost (§5).
- *Two views.* A group of calcium is three-dimensional and appears in both views at about the same distance from the nipple: for the 17 women with one target per view the difference is 8.6 mm in median, within 20 mm for 14 of 17 [`tv7.py`, round 1]. **(r2)** The two views do not show the same members: over the 16 pairs of target groups found in both views, one pair in ten differs by more than a factor 1.4 in the number of objects, 2.3 in reach, 6 in the total area of the bodies (q90 of the absolute log ratios 0.31, 0.82, 1.78) [`k12_measure_x1.txt`]. Referee S states that the CC group at (1765, 1645) of w34 (the operator's group at (1767, 1648)) is the lesion's CC projection although only MLO is outlined; I take that as fact: it is an unpainted target.

### 1.3 What a target is confused with, and why

| # | confusion | why it resembles the target | what distinguishes it in the image | met by |
|---|---|---|---|---|
| C1 | noise peaks | a 0.15 mm speck is two pixels | contrast in noise units against the tail of tissue grains | §2.2–2.6 |
| C2 | beads on fibres, vessel walls | compact, sharp maximum | rises little above a structure longer than itself | §2.5 |
| C2′ | crossing of two fibres | the two heights add into a compact bump | two arms through the place, the bump no higher than the second arm | §2.5 (T^×); only for fibres thinner than 5 px |
| C3 | several maxima on one calcification | relief of a coarse body looks like a cluster | all inside one sharp border | §2.7 |
| C4 | soft nodular densities | bright, compact at coarse scale | border as wide as the nodule | §2.7 |
| C5 | dense or textured tissue | many weak grains per cm² | excess must be local (20 mm) | §2.8; *not met*: w17 MLO, w02 MLO, w09 CC false (§5) |
| C6 | periphery, folds, clipped border | grains along an edge | position; the edge itself | §2.1, §2.8 |
| C7 | benign groups stable in time | real groups of calcium | the same objects at the same registered places, no more new than lost | §2.10 where the exams register; frame rules elsewhere |
| C8 | chance groups of one projection | significant alone | no partner in the other view | §2.12 |
| C9 | vascular tracks; benign groups that are new or not registered | real calcium, grouped | arrangement along a vessel; form | *not met* (w12, w23, w14; §5, §6 K17) |
| C10 | rim (eggshell) fragments | several sharp bodies close together | parts of one ring; present in the prior | by time only (§6 K5) |

### 1.4 The model

- **M1 (field, breast).** The image lives on a rectangle inside the array. The breast is the largest connected domain above the air level, seen at the resolution of the skin line; air inside its outline (a fold) is an edge; a clipped set touching the field border is not breast. Attenuations of superimposed structures add.
- **M2 (noise).** Within an image the band fluctuation of normal tissue has a scale σ(g) depending on the local level g only.
- **M3 (grain).** In the equalised image a calcification adds a non-negative term on a compact support to a background smooth at that scale, and its support is shorter than any normal structure of like brightness under it.
- **M3′ (body) (r2).** The support of a calcification is a connected set bounded by a border across which the image falls with the width of the point spread, whatever the size of the set. Tissue bumps have borders as wide as themselves.
- **M4′ (background grains) (r2).** Normal tissue makes thin bright grains. At each of the two fine octaves and each length, their contrasts above T₀, divided by a scale b, have one tail G for all images; b is proper to the image and varies little over the population (ln b normal about ln b₀ with spread τ).
- **M5′ (objects) (r2).** One calcification is one object: its body with every maximum inside it; a speck too small to have a border of its own is an object by its grain at the two fine octaves.
- **M7 (target group).** At least three objects in a disc of radius ≤ 8 mm, in excess over what the objects of the image would put there on the scale of the breast and on that of the 20 mm around, away from the breast edge.
- **M8′ (time) (r2).** The two exams of a view show the same breast under a rotation about the nipple (≤ 20°) and a shift (≤ 15 mm) of the nipple frame, up to a residual of 2 mm. A calcification present in both falls on its own trace. The exams are exchangeable for what has not changed. A target is a group that shows more new objects than lost ones, or a body of 1 mm² or more with no trace before.
- **M9 (views).** A target group is seen in both views of the exam at nipple distances within 20 mm; chance groups of the two projections are independent.

M6 of round 1 (a size-class prior δ for coarse grains) is withdrawn: M3′ replaces a prior on size by a property of the object (§6 K3).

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

## 3. Constants

Classes: **E** estimated from the images without any target (priors, tissue grains, registered pairs); **T** estimated with the paint or the regions; **C** follows from a count or a proof; **J** a choice: unexplained by the model, whatever it scores. Intervals are 90 % bootstrap intervals over women. "Sens." gives the count (missed/false/women missed/false women) when the constant is moved on **the final operator** [`sweep3/K20_round2.txt`; adopted: 5/14/0/2], or, for the front end, on **a copy of the round-1 operator** [`sweep/K20_frontend.txt`; base 4/15/0/3], because a front-end constant changes the cached grains and the tables estimated on them. "=" means no change. A first sweep of the round-2 constants ran on a superseded operator and is not reported; two rows (SUP, CLEAR) first ran with a harness fault that returned empty answers, and were re-run.

| constant | value | class | how set; interval | sens. |
|---|---|---|---|---|
| W_SE (disc B) | 5 px | J | "thinner than five pixels"; no derivation (K21) | 3: 12/56/2/12; 7: 8/11/2/2 (r1) |
| G₁ | 1 px | J | blur of the detector | 0.7: 6/14/1/3; 1.4: 12/17/4/3 (r1) |
| H₁, H₀ | 1.5, 2.5 | J | economy (Prop. 4: no detection lost for H₀ ≤ T₀) | H₁ 1.0: 5/19/0/2; 2.0: 3/14/0/2; H₀ within ±1 (r1) |
| lengths L | 8, 15, 30 px | J | must exceed the calcification | shorter 7/19/0/4; longer 5/23/0/8 (r1) |
| T₀ | 4 | E | start of the plateau of b(T₀) (§2.6) | 3.5: 4/15/0/4; 5: 5/21/0/4 (r1) |
| skin margin | 2 mm | J | | 1.5: 4/18/0/4; 3: 4/13/0/2 (r1) |
| mask window; hole; L_SAT; clipped set | 5 px; 1 mm²; 4000; 5 mm | J | resolution of the skin line; noise against air; full scale; largest body | round-1 window 21: 3/13/0/2; 45: 3/18/0/4 (r1) |
| b₀, τ per cell | 0.52–1.06; 0.02–0.07 | E | 76 priors; b₀ ±0.01 (octave 0), ±0.02 (octave 1); τ intervals reach 0 in three cells [`k24_loo_x1.txt`] | leave-one-woman-out: 5/15/0/2 |
| G per cell | table | E | 76 priors; ln G(10) −8.0…−9.2, intervals ±0.4…±0.9 [`k24_loo_x1.txt`] | same run |
| ring of T^×, arm angles | 4–6 px; 60°, 30° | J | outside a grain thinner than B; a bend allowed | not swept |
| families; MC threshold | 7; ln 7 | C | count of tests | — |
| G₀ (floor of sharpness tail) | 3 | J | | not swept |
| half-height resolution | ½ | C | Rayleigh–Sparrow (Prop. 7) | — |
| radii, thresholds, k ≥ 3 | §2.8 | J | lexicon's group; union bound pays | KMIN 4: 8/12/1/2 |
| R (local null) | 20 mm | J | cannot be derived (§2.8) | 15: 10/6/2/2; 30: 5/18/0/3 |
| D_ZONE | 6 mm | J | periphery | 4: 5/15/0/3; 8: 5/13/0/2 |
| SUP; CLEAR | 15; 10 mm | J; T | size of a target (median diameter 16.7 mm, `facts.txt`) | SUP 10: 5/15; 20: 5/12; CLEAR 7: =; 14: 5/15 |
| RES | 2 mm | E | 0.94 quantile (0.88–0.97) of the matched component, σ = 0.84 mm (0.76–0.97) [`k22_mix_x1.txt`] | 1.5: 5/15; 3: 5/16/0/3 |
| T_MAX; A_MAX | 15 mm; 20° | E | measured shifts 1.6–18 mm, rotations to 15° [`k9_measure.py`] | = |
| landmark levels | ln 7, 0, −1.5 | J | NFA × 3 | not swept |
| EPS_GROUP | 1 | J | false registration rate measured 9.1 % (§2.9) | 0.1: =; 10: 4/14 |
| EPS_NEW | 0.01 | J | false rate 0.25 % | 0.001: =; 0.1: 5/18/0/3 |
| ALPHA_E | 0.01 | J | level of Prop. 10(a) | 0.001: 5/15/0/3; 0.05: = |
| S_TRACE | −3 | C | lowest score of the group tests | −4: 6/15/0/3; −2: = |
| A_NEW; FAC | 1 mm²; 3 | E; J | false-new rate of bodies of 0.3–1 mm² 2/10, 2/12 (§2.11); spread of log area | A_NEW 0.5: 5/15/0/3; 2: =; FAC: = |
| Q_NEW | 1.5/65 | E | 1 of 64; interval 0.0008–0.072 [`k22_qnew.txt`] | half: =; double: 7/14/1/2 |
| TOL_T, RHO, SD_S, Z_INC (frame rules) | 15 mm, 1 mm, 3.9, 1.64 | T | round 1 (§2.10); no mixture fit: used on unregistered pairs only | TOL_T 10: 4/14; 20: 5/13; RHO 0.5: 4/14; SD_S, Z_INC: = |
| TOL_V | 20 mm | T | 14 of 17 target pairs within it (`tv7.txt`) | 15: =; 25: 5/13 |
| E_SINGLE, E_PAIR, E_NEW | ½ each | J | operating point (§4.3) | E_SINGLE ¼: 6/12/0/2; 1: 5/20/0/4; E_NEW ¼: 7/14/1/2; all ¼: 8/12/1/2; all 1: 5/20/0/4 |
| MU_MAX; RHO_MIN | 1; 2 mm | C; J | one expected false member; matching tolerance of `PROBLEM.md` | = |

Read as a whole: the count is flat in most constants and steep in four places. The scale of the thin object (W_SE, G₁) sets the operating point of the front end; R sets how much texture passes; the allowance trades the two error kinds along one curve; and Q_NEW, E_NEW decide w18. Several rows score better than the adopted value (SUP 20, D_ZONE 8, TOL_V 25, TOL_T 10, RHO 0.5, EPS_GROUP 10). None was moved: each is a difference of one or two regions of score below 1.5, and §4.2 shows such regions change with every recalibration.

Switches [`sweep3/K20_round2.txt`]: without the registered rule 4/17/0/3 (w38); without the new-body rule 7/14/1/2 (w18 missed); frame rules never 4/15/0/3 (w30), always 5/13/0/2; view pairs many-to-one 5/16/0/2; matching between exams many-to-one 7/11/0/1; coarse grains kept with the round-1 prior ("K3 without") 5/14/0/3 [`eval_Fdelta.txt`].

## 4. Results on the 38 women

In-sample throughout: every woman's errors have been read, in both rounds.

### 4.1 The four error kinds [`eval_FINAL.txt`]

Target regions missed: 5 of 39 (w01 MLO, w03 MLO, w08 CC, w09 CC, w11 MLO). False regions on recent images: 14 (10 on women with targets, 4 on women without). Women with targets missed: 0 of 19. Women without targets answered: 2 of 19 (w12, w13). On the prior images, which hold no targets by construction and are not scored, the operator answers 30 regions in 38 exams, 20 of them on paint.

### 4.2 How the count was reached, rule by rule [`k24_rules.txt`]

| step (entry in `work/STATE.md` before its run) | all 38 | odd women | even women |
|---|---|---|---|
| round 1 as delivered | 4/15/0/3 | 3/5/0/0 | 1/10/0/3 |
| K14 mask, clipped sets | 4/16/0/3 | 3/6/0/0 | 1/10/0/3 |
| K7 nipple; K11 one-to-one view pairs | 4/16/0/3 | = | = |
| K1–K4 objects | 7/17/1/4 | 4/4/0/0 | 3/13/1/4 |
| K8–K10 registration, registered rule (many-to-one), new body | 8/13/1/2 | 7/3/1/0 | 1/10/0/2 |
| K11 between exams (one-to-one) | 5/14/0/3 | 4/3/0/0 | 1/11/0/3 |
| frame rules only where unregistered | 4/14/0/3 | 4/3/0/0 | 0/11/0/3 |
| K6 shrinkage | 4/15/0/2 | 4/4/0/0 | 0/11/0/2 |
| K21 pooled tail shape | 5/13/0/2 | 4/4/0/0 | 1/9/0/2 |
| K15 T^×, one disc (final) | 5/14/0/2 | 4/7/0/1 | 1/7/0/1 |

Reading. *Objects made the count worse and the operator right*: w18 was answered in round 1 because one body counted as several particles; with objects it can be answered only as what it is, and was missed until K10. w01 MLO (one lobulated body) and w08 CC were lost with the particles and w01 has not come back (§5). *The first registered rule failed its acceptance test* (targets w15, w17, w03 dismissed, a woman missed) and was revised before the next run, from a reading of why: an object is not two. *The three front-end steps (K6, K21, K15) were adopted by rules stated on design material, whatever they would score*, and each moved the regions of low score both ways: K6 3 in, 2 out; K21 3 in, 6 out; K15 9 in, 8 out, none of them named in an entry. The lesson is the one in §0: the regions with scores under 1.5 are decided by the calibration of the front end, not by anything the model says about them. w08 CC was found before K21 and lost after it (its pair's registration NFA went from 0.60 to 2.31, and the frame rule `old` applied).

The protocol and its limits (K24). (i) Rules and constants were designed on priors, women without targets, and paint outside target regions; each entry precedes its run. (ii) The rebuttal promised the effect of each rule on odd- and even-numbered women, "the even ones not having been used for any choice within that rule". The table gives both halves; **the even half was not held out**: I have read all 38 women, in both rounds; no half was kept apart; the acceptance of every step was judged on all 38. The two halves differ more than any rule's effect (false regions 7 against 7 at the end, but 3 against 11 in between), which says the unit of variation is the woman. (iii) Leave-one-woman-out for the estimated tables (b₀, τ, G re-estimated without her two priors, the operator run on her): 5/15/0/2, one more false region (w12 MLO at 0.49) [`k24_loo_eval.txt`]. Constants estimated with targets (TOL_V, CLEAR, the frame-rule constants) are not left out.

### 4.3 Scores, margins, operating point [`k19_score_F.txt`]

*Scores.* The 34 true regions have quartiles 2.8 / 5.5 / 8.0 (six are below 0.5); the 14 false regions 0.63 / 0.77 / 1.32 (maximum 3.09, w34 CC). At score ≥ 1: 28 true, 5 false; ≥ 2: 27 and 2; ≥ 3: 24 and 1; ≥ 5: 20 and 0. The score orders regions, and an ordering is what the organisers' curve will read.

*Margins.* Best true region per woman with targets: w18 0.13; w09 0.23; w03 0.32; w31 0.42; w01 2.07; w08 2.79; w19 2.81; w34 3.09; w27 3.37; w11 4.36; the other nine above 5. Best region of the women without targets: w13 2.05; w12 0.63; w36 −0.29; w32 −0.30; w38 −0.60; the other 14 have no candidate group at all.

*Threshold* (in-sample; shown, not used): at −0.3: 5/20/0/4; at 0: 5/14/0/2; at 0.2: 7/12/1/2 (w18); at 0.5: 11/12/3/2; at 1.0: 11/5/4/1; at 2.0: 12/2/4/1. No threshold gives zero error of either women kind: w13 (2.05) stands above the best region of four women with targets (w18, w09, w03, w31).

*The operating point.* Referee E asked that it be set by a rule from design material. It was not: the allowances are the round-1 convention (½ expected false region per exam for single-view groups, ½ for pairs) plus ½ for the new-body family, stated in the K10 entry before its run. What design material says about it: on the 38 prior exams the operator answers 10 regions off paint (0.26 per exam); on the recent exams of the women without targets, 4 false regions in 19 exams (0.21 per exam); the nulls allow 1.5. The nulls are honoured with room; the false regions that remain are not chance groups: they are real groups of real things (§5.2). By the order of criteria of `PROBLEM.md` (a missed woman weighs most) the point should sit where no woman is missed; in-sample that is any threshold ≤ 0.13, set by w18. I keep 0.

*Prediction for the sealed set* (30 + 30). Bootstrap of women within the two strata, 20 000 draws: missed regions 7.9 (4–12), false regions 22.1 (13–32), women missed 0 (none observed; the 90 % interval of a rate of 0/19 reaches 0.146, i.e. up to 4.4 of 30), false women 3.2 (1–6). This resamples in-sample errors, so it is optimistic to the extent that rules were accepted on these women; the margins say which way it will err: four women with targets sit below 0.5.

### 4.4 Calcifications against the paint

The operator gives 1306 calcification answers on the 152 images: 648 on paint, 658 away [`eval_FINAL.txt`].

*Found fraction of strokes by diameter*, objects alone, no promotion [`k1_objects_x1.txt`] (round 1 in brackets): < 0.2 mm 0.00 (0.01); 0.2–0.3: 0.06 (0.20); 0.3–0.5: 0.33 (0.57); 0.5–0.7: 0.44 (0.58); 0.7–1.0: 0.55 (0.66); 1.0–1.5: 0.69 (0.71); 1.5–2.5: 0.88 (0.84); ≥ 2.5 mm: 1.00 (0.83), n = 30. The operator finds fewer small strokes than round 1 and more large ones. The loss below 0.7 mm is the price of the corrected tail: round 1 answered them with a score that broke its own bound (§2.6). On design strokes only (outside target regions, 943): 0.01 / 0.06 / 0.35 / 0.48 / 0.55 / 0.74 / 0.90 / 1.00. The 15 strokes ≥ 1.5 mm with no answer are listed in the file; four are inside target regions.

*Promotions apart* (referee E) [`r2_members_X1d.txt`]. Of the 1306 answers, 972 stand by their own score and 334 are promoted members. Recent, inside target regions: 155 own (125 on paint), 156 promoted (109 on paint). Recent, outside target regions: 398 own (190 on paint), 69 promoted (4 on paint). Priors: 419 own (176 on paint), 109 promoted (43 on paint). With promotions the strokes found inside target regions rise from 114 to 192 of 387; outside from 349 to 382 of 943. Outside target regions promotion adds almost nothing true: 65 of the 69 promoted answers are off paint.

*Answers away from paint* [`k18_tab_x1.txt`, 45 tiles read by me, strata weighted]. Share of calcium, counting unclear tiles as tissue / as calcium: fine objects 0.08 / 0.23 (299 answers in the population read); objects with a body 0.68 / 0.91 (449). Per image, away from paint: 2.5 bodies and 0.7 fine objects (round 1: 5.6 answers); on the 16 images of the women without paint, 0.9 and 0.5 (round 1: 2.4) [`k1_objects_x1.txt`]. So the goal "no false calcification" is missed by roughly half a fine answer per image that is tissue, and by an unknown but small share of the bodies; and the goal "every calcification" is missed for most calcium under 0.5 mm.

### 4.5 Stability and cost

The installed operator run from the images reproduces the cached run exactly (78 of 78 regions, 1306 of 1306 answers) [`cmp_FINAL_X1d.txt`]. Under a trim of 16 rows of the array (K6's routine test) 77 of 78 regions and 1288 of 1306 answers are the same; the count becomes 4/14/0/2: w08 CC is found under the trim, which is the knife edge described in §5.1 [`cmp_Ftrim_Fscratch.txt`]. Time per woman, single process: median 44 s, maximum 95 s when run four at a time; memory 1.18 GB [`run_FINAL.log`, `cmp_Fscratch_X1d.txt`]. No cache is written in the operator directory; an exception in one image returns an empty answer for that image. Imported under the name `operator` ahead of the standard module, the file lends it its names (one guard line, inert otherwise; same answers on w18 and w23, `final_modeb.txt`).

## 5. The errors, one by one

Read on the pair sheets (recent beside prior, the two views) [`r2_errors.py` → `errors_F.txt`; sheets `work/r2/fig/k10_pair_*`]. For each: what the operator saw, the cause in the image, and whether a remedy exists. None of the five missed targets and none of the fourteen false regions is shown to be out of reach; where the evidence goes some way towards that, it is said.

### 5.1 The five missed targets

**w01 MLO** (three strokes; the woman is found on CC at 2.07). The lesion is one lobulated body of 2.3 mm²; the operator answers it as a calcification and, being one object, it is no group. It could only be answered as a new body, and the MLO pair does not register (NFA_reg 21: too few landmarks), so the question is never asked. In round 1 it was answered because one body counted as several particles: a right answer for a wrong reason. *Cause named, remedy not built*: a registration that does not need calcified landmarks (the anatomy, not the calcium), or a transfer of the CC answer to the MLO band for single bodies; the transfer was measured (K13): by groups and by fine detail the band's best disc is elsewhere (the target is second of 103, behind a disc of NFA 0.54).

**w03 MLO** (found on CC at 0.32). Two specks inside a soft mass: fewer than three objects at any threshold, and the place is 50 mm of nipple distance away from the CC group (105.6 against 55.9 mm), outside the band of the views. The pair is registered (NFA 0.01) and the new-body rule answers nothing there. *Not shown out of reach*: I have not tested whether the two specks are new by the registered places; with n = 2 Proposition 10 has no power, which is a limit of the test and not of the image.

**w08 CC** (found on MLO at 2.79). A group of three within 1.4 mm, single-image score 4.23. The CC pair registers at NFA_reg 1.5, just above ε = 1, so the registered rule does not apply and the frame rule `old` does (prior answers near the members' places in the nipple frame). This is a knife edge: the region is answered under a 16-row trim, at EPS_GROUP 10, at TOL_T 10 mm, at RHO 0.5 mm, with the round-1 nipple, and with the frame rules off (§3). *Cause named*: a coarse rule decides where the fine one stops at a hard threshold; `old` fires on 40 % of own-prior comparisons at k = 3 (§2.10). *Remedy not built*: one test that uses the registration evidence by degrees.

**w09 CC** (found on MLO at 0.23). A group of four, score 1.93; the pair registers and all four members have their counterpart (P_e = 7·10⁻⁵): the rule answers as derived: this group was there. What changed is one member, from 0.08 to 1.29 mm². "Grown" was measured before any rule (K10): the reversed comparison ("shrunk", which calcium does not do) fires on 5 of 34 bodies, because the sharpest contour of one body is not the same contour in two exams (§2.7). At that rate the rule would be allowed only in images with one body tested, and it would answer an eggshell fragment of w38. *Cause named, remedy not found*: a size of a body that is stable between exams (area, extent and integrated excess have a 90th percentile of |ln ratio| of 1.2–2.0 over 70 matched bodies; only the edge height stays under 1, at 0.89) [`k9_size_b2.txt`, `k10_grown_b3.txt`].

**w11 MLO** (found on CC at 4.36). Faint: three objects within 1.4 mm at score ≥ −3, nothing above ln 7. In the band opened by the CC answer its disc has NFA 0.79; one band in seven of unrelated women holds a disc as significant (K13). *As far as the statistics of this operator go, the image does not tell it from chance at better odds than one in seven*; the statistic of fine bright detail without separated objects (referee S) puts it third of the 55 discs of its band (K13): closer, not first.

### 5.2 The fourteen false regions

**Calcified vessels (6).** *w12 CC (1332,2607) and w12 MLO (2566,2646)*: dots along a faint tram-track, each below the allowance alone (0.19, −0.33), lifted to 0.63 by pairing with each other. *w12 CC (3320,2846)*, 0.13: three dots on a track that is in the prior too; the pair registers, two of three have counterparts, P_e = 0.11: a vessel's dots are not stable one-to-one and three members cannot reach 0.01. *w23 CC (1987,1229) and w23 MLO (2616,951)*, 1.35: lifted by their pair (alone −0.32). *w23 CC (2466,1165)*, 0.88: a 20 mm chain of painted rod-like calcifications near the skin, 9 of 11 new. These make w12 a false woman. *Cause named; remedies measured and refused* (K17): the members are not rods by their axes; the only statistic that catches the w23 chain (members on one line of the tissue) catches the linear target of w15 MLO as well, the suspicious kind. The likeness of K12 removes the w23 pair and costs targets. *Not built*: following the vessel itself, the wide bright curve outside the group.

**Edges of the breast (2).** *w13 CC (3089,56)*, 2.05, nine weak marks in a disc of radius 5.6 mm, 4 mm from the chest-wall corner of the field; it makes w13 a false woman and is the highest false score but one. *w02 MLO (225,481)*, 0.66, seven weak marks at the pectoral edge, in a part of the breast outside the prior's field. Neither holds a painted stroke. *Cause named, remedy not built*: zones for the pectoral edge and the chest-wall corner with their own null (K14 built the mask, the fold and the clipped sets; the pectoral corner holds *fewer* marks than the rest, 0.56: a zone null there would make a group more significant; the remedy is the edge as a line).

**Texture (2).** *w09 CC (1812,1464)*, 0.90, six marks where fibres converge; registered; five of six have no counterpart. *w17 MLO (1501,1854)*, 0.18: one dense calcification and six weak marks; strictly registered; none has a counterpart. A weak mark of one exam is absent from the other more often than not (q = 0.79–0.84), so "new" is the ordinary state of a texture group and Proposition 10 cannot dismiss it, by design. The two remedies proposed were measured and refuted (K16): texture groups reject a null on marks *more* than weak targets do, and seven target groups are not tight. These are the false regions the allowance pays for (§4.3).

**Calcifications that are real and not outlined (3).** *w14 MLO (2759,1058)*, 0.63: four painted punctate calcifications; the prior is blurred and the pair does not register (NFA 44). *w28 CC (2184,128)*, 0.65: twelve objects, eight new, 9 mm from the border; the specialist referee asked that nothing be designed against it. *w25 MLO (2599,1100)*, 1.25: a second answer inside a target already found, 13 strokes; the target is 31 mm long and SUP is 15 mm (at SUP 20 it is gone; not moved, §3).

**w34 CC (2069,1566)**, 3.09, the highest false score. The lesion's own CC group (1767,1648; 1.20) is removed by the frame rule `old` on a pair that registers at NFA 1.2: the same knife edge as w08. Then a group of rim fragments about 310 pixels away pairs with the MLO target and takes its lift (alone −0.01). The total areas of the pair differ by a factor 4 (da = 1.38). *Cause named*: the same hard threshold; and a pair that cannot ask whether the two views show the same thing (K12).

### 5.3 Calcifications

*Out of reach, by evidence: strokes under 0.2 mm that are not isolated* (311 of the 466 inside the mask). The top-hat at the stroke does not differ from that of control places in the same tissue (AUC 0.48, 90 % 0.45–0.51) [`k18_iso2.txt`]. The operator finds almost none (14 of the 518 strokes under 0.3 mm), and nothing in the image tells them from their surroundings. The same holds for isolated strokes of 1–3 pixels (7 % above the controls' 95th percentile, where 5 % is chance).

*Unfinished: isolated strokes of four pixels or more under 0.2 mm* (29): 28 % exceed the controls' 95th percentile (median top-hat 1.62 against 1.18). There is a signal and the operator answers 2 of the 195 isolated tiny strokes. A test for a lone speck at a lower level, paid for by its own count, was not built [`k18_iso2.txt`].

*Unfinished: strokes between 0.3 and 1 mm* found at 0.33 to 0.55. The corrected tail (§2.6) took the weak ones away; they are visible to me on the tiles. What would recover them is evidence beyond one grain's contrast (a body too small for a ring; the group's support), not a lower threshold.

*Unfinished: fine answers on tissue.* Of the fine answers read as tissue, seven are crossings of fibres wider than the thin class, six are segments of a fibre, two are soft blobs [`k18_tab_x1.txt`]. T^× credits the crossing of thin fibres only (§2.5).

*Not read: the 15 strokes of 1.5 mm or more without an answer* [`k1_objects_x1.txt`]. Six hold no grain at all (best score −9: broad soft strokes or paint off the object); nine hold objects under the threshold. I list them and have not explained them one by one.

## 6. Every commitment of the rebuttal

Status: **A** adopted in the final operator; **N** built and measured, not adopted; **U** could not be built or derived, with the evidence; **R** reported. Entries and readings are in `work/STATE.md`, dated.

| | commitment | what was built and measured | status |
|---|---|---|---|
| K1 | the body | sharpest ring of the chain of level sets, existence test (§2.7, Prop. 7′). Strokes ≥ 1.5 mm found 0.88–1.00 (round 1 0.83) [`k1_objects_x1.txt`]. Variants of ring thickness: no gain [`k1_ringw.txt`] | A |
| K2 | one or several by geometry | cross-octave merge by score removed; extent = outermost contour that is itself a body. w18's lesion is one object in each view (no flip possible); 132 of 158 large strokes get exactly one answer, 11 several | A |
| K3 | δ replaced | coarse grains are seeds of bodies only; no weight is estimated, so the paint's selectivity (M) no longer enters. With δ kept: 5/14/0/3. Away from paint, unpainted images: 1.4 answers per image against 2.4. w09 CC: still missed, for another cause (§5.1) | A |
| K4 | groups count objects | triples recounted: 10 single-image groups at k = 3, 5 answered, 3 in targets, 2 false (round 1: six and five) [`k21_R_x1.txt` C] | A |
| K5 | benign single forms | thin-shell model: recognises 0 of 509 objects ≥ 0.5 mm² (rims in the data are incomplete) [`k5_list_b2.txt`]. Lucent centre at half height: 11 of 325 objects, none of 40 in targets [`k5_lucent_b3.txt`]; used only in the new-body rule. "Round or oval dense body gives no members": measured [`k5_round_x1.txt`]. The form (≥ 1 mm², elongation ≤ 2, not lucent) holds for 0.71 of the bodies in target regions and 0.80 of the painted ones outside: it does not mark the benign. As a rule on the 46 answered groups it removes no false group and leaves fewer than three members in two target groups (w09 MLO, the woman's only found region; w31 CC): refuted, not installed | N |
| K6 | continuous b; trim test | shrinkage (Prop. 6); pyramid aligned on the field. Trim of 16 rows: 77 of 78 regions, 1288 of 1306 answers unchanged | A |
| K7 | nipple validity | prominence of the skin line; 152 images: moved > 5 mm in 9, > 20 mm in 4 (w21 MLO prior 192 mm, w19 MLO both, w13 MLO prior); prominence < 5 mm in 2 [`k7_nipple.txt`]. No change in the count | A |
| K8 | registration by bodies | §2.9. 34 of 76 pairs register at NFA ≤ 1 [`k10_measure_x1.txt`]; a painted answer lies within σ = 0.83 mm of its counterpart [`k22_mix_x1.txt`]. *Fewer than half the pairs*: the others fall back on the frame | A |
| K9 | measurement, then test | repetition rates by score and paint, reversed comparison, size instability [`k10_tab.py`, `k9_q.py`, `k9_size_b2.txt`]; then Prop. 10. First version failed acceptance (three targets dismissed), revised by the one-to-one clause | A |
| K10 | new or grown body | "new": false rate measured first (0/30 forward, 1/34 reversed), then entered; answers w18 CC and MLO only. "Grown": reversed 5/34; not adopted (§5.1 w09). w01 MLO: not reached (unregistered) | A / N |
| K11 | one-to-one | views and exams. On the round-1 front end with K7: 4/15/0/3/34; I do not reproduce the harness figure 4/14/0/3/33 of referee M, whose run differs in the nipple | A |
| K12 | like with like | measured: the views do not show the same members (targets: in one pair in ten the number of objects differs by a factor 1.4 and the total area by 6). Built on total area (DA_MAX 0.78 from six design pairs): 5/11/0/2, removes three false regions and nothing true [`eval_K12.txt`]. *Not installed*, as written before the run: a real pair fails the likeness one time in two; w31 is found only by her pair. "A pair never raises a benign single form": no handle (K5) | N |
| K13 | view transfer | group test in the band of the other view, null from other women's bands (holds). At the allowance ½: answers nothing; at 1: w11 MLO and one false (w23 MLO) [`k13_measure_C3.txt`]. Statistic of fine detail without separated objects (mean over a 1.5 mm disc of the thin top-hat in no structure ≥ 15 px): built and measured outside the operator [`k13_detail.txt`, `k13_transfer.txt`]. Of the 34 target regions found, 26 are first among the ≈ 100 independent discs of their band; of the five missed, none (w01 MLO 2nd of 103, w11 MLO 3rd of 55, w08 CC 5th, w09 CC 12th, w03 MLO 24th). Transfer to an empty band at NFA ≤ ½ (null: the 29,421 unpainted discs of the priors): 6 on the priors, 2 on recent exams (w08 CC, w14 CC), none in a target region: refuted, not installed. On one view the image's top disc at NFA ≤ 0.05 is in a target region in 16 of 38 images of women with targets, elsewhere in 2, and fires in 4 of 38 images of women without: it measures calcium, not what makes it a target. w34: read; S's statement taken as fact (§1.2) | N |
| K14 | field, mask, zones | fine mask, folds as edges, clipped border sets, one margin: 24 of 31 border answers gone, fold answers of w10 and w25 gone [`k14_measure.txt`]. Zones [`k14_zones_x1.txt`]: retroareolar density of marks 3–6 times the rest in CC; upper deep corner of MLO (the pectoral muscle) 0.56 (0.50–0.63) of the zone's density; no off-paint group lies within 30 mm of the nipple: a zone null would remove no false group, none built. Pectoral edge as a line, chest-wall corner of CC: not built (§5.2) | A / part |
| K15 | additive reference | T^× (Prop. 5′); entered with a rule on design material, met, built [`k15_tab.txt`]. Moved 17 marginal regions, counts 5/13 → 5/14: it changed more than "little" | A |
| K16 | null on marks; tightness | both built in a-contrario form (the tree statistic by Cayley's count) and refuted by measurement (§5.2) [`k16_tab_b3.txt`] | N |
| K17 | vessel and rod | form of members, line statistic: nothing separates the w23 chain from w15 MLO [`k17_look_b3.txt`, `k17_line_b3.txt`]. Vessel calcium is answered in `mc`; not withheld from groups | N |
| K18 | calcification goal | found fraction by size; my reading of 45 stratified tiles; the 195 isolated tiny strokes; explanation of the tiny strokes replaced (§1.2, §4.4, §5.3) | R |
| K19 | score, operating point | §4.3; region and members on one disc (built). The allowance was *not* re-chosen by a rule from design material | R / part |
| K20 | sensitivity | front end on the round-1 operator; all constants on the final one; switches re-run on final code; `KsigD` at equal thresholds: 89 against 89 regions, no image differs, centroids within 0.10 px, so the difference of round 1 was the threshold [`k20_ksigd.txt`] | R |
| K21 | R, T₀, B derived | R: the pair correlation of tissue objects on the priors falls from 3.5 to 1.03 between 0 and 50 mm without a range: *not derivable*, stays J. T₀: start of the plateau. B: reclassed J, with its sensitivity, the largest of all. Tail shape (the referee's point on Prop. 6): pooled empirical G, calibrated on unused material | U / A |
| K22 | intervals | §3 [`k24_loo_x1.txt`, `k22_mix_x1.txt`, `k22_qnew.txt`]; SUP reclassed J (14 of 39 targets spread over more than 10 mm, 5 over 15) [`k22_sup.txt`] | R |
| K23 | the report | §7.1 | R |
| K24 | protocol | §4.2, with its three limits | R, part |

What I said I would not do, I did not: no octave added, nothing discarded by size or alignment, no threshold lowered for tiny strokes, no constant moved to a better-scoring value (§3 lists six that score better).

## 7. Corrections, unfinished work, admissions

### 7.1 Corrections promised (K23)

The round-1 report is kept unedited. (1) Its single-view row 4/28/0/6 is in `grp7_KsigD.txt`, not `ablate7.txt`. (2) "119 of 387 strokes inside target regions are under 0.2 mm" now has a script [`k23_tiny.py`]. (3) σ_S: 3.9 is from 87 matched pairs of which only 43 are one-to-one; another estimate gave 11.9 (§2.10); "no change below 13" was derived from w09's z, not read from a run. The constant now acts on unregistered pairs only. (4) Each sensitivity states its stage (§3). (5) See K20. (6) "46 of 106", not 115; the excess of ρ reaches about 2 mm; δ had been estimated by a loop over all 152 images: all three concern the particles and δ, which are gone. (7) The fallback of b is replaced by the shrinkage. (8) Round 1 cost 50.5 s and 1.22 GB by the organiser's measure, not my parallel-run figures. (9) The over-dispersion of round 1 was quoted in part: the median Pearson dispersion is 6.8–22.8 at r = 1 mm for strong particles on the priors, up to 31.7 over all images [`disp1.txt`], which is the reason the local null exists. (10) "This is how confusion C2 is met" is deleted; a crossing is credited min(a, b) (§2.5). (11) Error descriptions: §5. Propositions 6, 9, 10 are stated for what they do; the greedy extraction is said to be valid for its first pass only (§2.8).

### 7.2 Unfinished work, named

In the order I would take it: (i) one graded test in place of the hard switch between the registered rule and the frame rules (w08 CC, w34 CC: two errors and the highest false score); (ii) registration from the anatomy, for the 42 of 76 pairs without calcified landmarks (w01 MLO, w14 MLO, w02 MLO); (iii) the pectoral edge and the chest-wall corner as edges (w13, w02); (iv) the vessel as an object (w12, w23); (v) a likeness between views on the bodies both views find (w23, w34 CC); (vi) a size stable between exams (w09 CC); (vii) the lone speck (§5.3); (viii) an operating point set by a rule; (ix) the fine-detail statistic of K13 as evidence inside the group test: it ranks the found targets first without separating an object, a surprise; seen on the target regions before any entry, it is not in this operator.

### 7.3 Rules that came from single errors

Four in round 1, none derived: the *host condition* (removed with the particles); *one-to-one matching in the constellation* (now a clause of Prop. 10); the *constellation rule `old`* (kept, on unregistered pairs only; it costs w08 CC and is half of the w34 CC error); the *Fisher factor* for pairs (kept: without it the pair NFA is not valid). In round 2: that clause, entered after three targets were dismissed; EXTENT = 1 after the size surprise; the frame rules kept only where the exams do not register (which returned w08 CC until the tail shape changed). All three were entered before their runs, and all three came from reading errors on these women.

## 8. Where each idea came from

*Mathematical morphology*: flat operators and their commutation with anamorphoses, openings, the top-hat, connected operators, the coarea view of a function as its level sets (Matheron; Serra); dynamics of maxima (Grimaud); attribute and diameter openings (Breen and Jones; Vincent); stability of maxima under bounded perturbation (Cohen-Steiner, Edelsbrunner and Harer). *Detector physics*: noise equalisation by a square-root-like transform (Karssemeijer's work on mammograms; the form used is estimated from each image). *Statistics of detection*: number of false alarms and the a-contrario principle (Desolneux, Moisan and Morel); its use for spots in textured mammographic background (Grosjean and Moisan), which I read for the phenomenon of over-dispersed texture; Fisher's combination for a product of two p-values; shrinkage of a scale under a normal–normal model (James–Stein, empirical Bayes); Clopper–Pearson; pair correlation (Ripley); Cayley's count of trees. *Geometry*: coarea formula (Federer); Crofton's formula for the π/4; the half-height criterion (Rayleigh, Sparrow). *The domain* (lexicon of `PROBLEM.md`; referee S): a group is three or more within about a centimetre; benign forms (rim, vascular, rod, round dense); what changed between exams matters most; S's readings of w34 CC and w28 CC.

*From the referees*: M: the crossing credited min(a, b) and the additive reference; the flips of w18; the tail shape refuting Prop. 6; R cannot be derived. E: the 26 large strokes without answer; promotions counted apart; the mixture for RES; each number to a script. P: the inventories of w18 and w38 that showed fragments counted as objects; benign growth; rotation between exams; the tightness statistic. S: the forms, and the instruction not to design against w28 CC.

*From my own reading of the sheets*: the body as the sharpest ring (w18's disc, w38's eggshells: a calcification's border is as sharp as the detector allows, a mass's is not); the outermost contour that is itself a body (w18's prior ring split in five); the hard core for landmarks (clusters made the registration null invalid); "an object is not two" (the three targets dismissed by many-to-one matching); the block phase of the pyramid as the source of the trim instability.

Nothing came from another method applied to this dataset; no public copy of it, of its annotations, or of work on it was sought.

## 9. Files

`operators/final/`: `operator.py` (`run(unit)`), `detect.py` (field, mask, anamorphosis, top-hat, grains), `morpho.py` (openings, reconstructions), `particles.py` (scores, tables b₀, τ, G), `body.py` (chains, rings, objects), `groups.py`, `temporal.py` (nipple, registration, rules between exams), `views.py`. It is the code of `work/r2/op_F` plus the guard line of §4.5. `work/r2/op_K12` is the K12 variant.

`work/STATE.md`: the log, dated; every rule entry stands above the result it precedes. Operator frozen 23:33; sweeps, K12, intervals, K5 and K13 detail after the freeze (no change to the operator).

`work/scripts/`: `r2_run.py` (runs an operator directory on the 38 women), `r2_eval.py` (the four counts → `eval_*.txt`), `r2_errors.py`, `r2_members.py`, `r2_tables.py` (estimates the tables from the priors), `k24_rules.py`, `k24_loo.py`, and one script per measurement (last: `k5_round.py`, `k13_detail.py`, `k13_detail2.py`, `k13_transfer.py`), named as its output: `work/scripts/kNN_name.py` → `work/r2/kNN_name_<cache>.txt`. Sweeps: `work/r2/sweep/` (front end), `work/r2/sweep3/` (final operator). Round-1 scripts and outputs are in `work/scripts/` and `work/` as cited in the round-1 report.
