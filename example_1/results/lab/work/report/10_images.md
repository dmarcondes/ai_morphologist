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
