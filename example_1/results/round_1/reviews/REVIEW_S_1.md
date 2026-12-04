# Review S, round 1 — the specialist's reading (breast radiology)

Reviewer S. I read `PROBLEM.md`, `LAB_PROMPT.md`, `reports/FINAL_REPORT.md`, `reports/literature.md`, the lab's notes and code, and the organiser's run in `organiser_runs/round_1/`. I did not re-run the operator. I did not open the sealed test, any outside copy of the dataset, or the other reviews.

**What my judgement rests on.** I looked at every error of the organiser's run (15 false regions, 4 missed targets), at about 15 of the 35 found targets, at whole-breast overviews where the place mattered, and at all 34 regions the operator answers on the *prior* images. Figures are in `reviews/S_fig/`, scripts in `reviews/S_scripts/`, helper results in `reviews/S_results/`. A case figure `cases/<kind>_<woman>_<view>_<i>.png` has six panels: (a) 40 mm context with overlays, (b) clean 12 mm, (c) the same with overlays, (d) clean 24 mm, (e) prior at the registered place, (f) prior with overlays. Panel (e) is reliable only when the match is good (NCC above about 0.75, shift under 10 mm; see `cases/index.csv`); where I rely on a prior I say which crop.

**Limits of my reading.** I read screening images in crops, without magnification views or pathology. "Benign" below means "typically benign by form", in the BI-RADS sense. The target is what this dataset's radiologists outlined, which is not always what I would have outlined. Statements marked [V] were checked in a source by a helper (`S_results/lit_S.md`); those marked [F] are knowledge of my field that I did not verify here.

## Summary

The lab's model has two units: the grain and the group of grains. Radiology has a third one between them: the **calcification as an object with a form**, which is compared with the **same object** on the prior exam and in the other view. Most of what goes wrong follows from the missing unit.

- Of the 15 false regions, 8 are calcifications that are benign by form at a glance, 5 contain no calcium and sit on named anatomy, and 2 are not clearly wrong radiologically.
- Of the 34 regions the operator answers on prior images, 11 are single rim or lucent-centred bodies broken into "members".
- Of the 4 missed targets, 2 are single coarse bodies that are new or have grown, 1 is a cluster too tightly packed for the particle model, and 1 I cannot see either.
- Two of my own hypotheses failed when tested, and I report them: the tiny painted strokes carry no signal even when 458 are stacked (the lab's claim in §1.2 stands), and "arms at fibre crossings" does not separate texture from calcium.

The lab wrote that it is "not a radiologist and the specialist referee should check" its reading of the false regions (§5.2). I checked: three of its fifteen descriptions need correcting (§2 below), and its main diagnosis — that form is "the main thing missing from the model" — is right.

## 1. What the radiologists outlined here

M7 says a target is a group of three or more calcifications. The 39 targets are more varied than that, and the variety decides which rules are safe.

| what I see | targets (figure in `cases/`) |
|---|---|
| fine pleomorphic cluster, many particles | w25 CC (≥20 in 5 mm), w14 MLO (≥12), w11 CC (≥10 in 2–3 mm), w21 MLO, w23 MLO |
| pleomorphic particles in rows (linear distribution) | w15 CC (≥25 in rows over 6 × 4 mm) |
| fine linear or branching | w03 CC (≈3 mm casting type), w02 CC (2 mm zigzag), w17 MLO (curvilinear lattice ≈4 mm) |
| few coarse irregular particles, more than before | w09 CC and MLO, w34 MLO (one in the prior, three now), w08 MLO, w28 CC |
| one coarse lobulated body, new | w18 CC and MLO (3.5 mm, absent in the prior), w01 MLO (≈2 mm, 3–4 lobes) |

Two consequences.

- **Coarse is not benign in this dataset.** Six women (w01, w08, w09, w18, w28, w34) have targets made of particles of 0.5 mm to 3.5 mm. Any rule that discards by size alone loses them.
- **What these readers outlined is change.** The coarse targets are those that are new or grew. By form alone I would have called the single bodies of w18 and w01 probably benign (dystrophic or fibroadenoma type) [F]; the readers outlined them, and the lab's goal is the readers' outline.

The operator's score does not rank by suspicion. The casting-type calcifications of w03 CC score 0.99 and the grown coarse group of w09 MLO scores 0.08, while a net of Cooper's ligaments scores 3.12 (w02 MLO) and a breast without calcium scores 4.18 (w34 CC).

## 2. Where the model departs from what radiology knows

Most consequential first.

### 2.1 There is no calcification object, so single benign bodies are counted as groups

A radiologist discards the typically benign forms before asking about groups (Sickles' stepwise reading [F]; the lab's own `literature.md` lists the forms). The first of them is the rim or lucent-centred calcification: one object, benign whatever its size and whether or not it is new [F]. The operator has no object. It sees the bright pieces of the rim as three or four particles and tests them as a group.

On the recent images (figures in `cases/`):

| region | score | what it is |
|---|---|---|
| w38 CC (false woman) | 0.66 | eggshell calcification ≈2.2 mm, thin rim, lucent centre (oil cyst); the three "members" are pieces of the rim |
| w34 CC, third region | 2.80 | curved rim ≈2.3 mm around a lucent centre; the four members lie along the arc |
| w31 MLO | 3.00 | coarse lobulated lucent-centred body ≈1.2 mm with two faint satellites, at the edge of the pectoral muscle |
| w21 MLO | 0.83 | three round, smooth, dense, touching calcifications of 0.5–0.7 mm, one lucent-centred; painted by the readers, not outlined |
| w18 MLO | 0.48 | one smooth round dense body ≈2.4 mm with mottled lucencies; the same body is in the prior |

The lab describes w34 CC's third region as a "weak group" and a "pair free-rider" (§5.2). It is neither: it is a rim calcification, plain in panel (b) of `false_w34_CC_3.png`.

The prior images show how common this is. Of the 34 regions answered there (`prior/clean_01..06.png`, positions in `prior/index.csv`), I read **11 as one large benign body split into members**: w38 (five regions, eggshell and lobulated bodies of 3–5 mm), w26 CC (two eggshells, score 4.73), w35 MLO (3 mm round mottled body, score 5.32), w18 MLO (two), w10 CC and MLO. On the recent images most of these are removed by the time rules, so the report's error table hides the size of the problem. On a woman without a prior-detected counterpart, or where the body changed, they come back.

They do change. Benign rims and dystrophic bodies appear and thicken between screening rounds (fat necrosis: Taboada 2009 [abstract only]). In w38 CC a neighbouring body grew from an irregular ≈0.7 mm speck to a smooth round ≈1.6 mm body between the exams (`w38/w38_prior.png`, `w38/w38_recent.png`: upper left of the three bodies). M8 would call that an increase. A radiologist calls it maturation of a benign calcification.

### 2.2 Time is compared on grain scores; radiologists compare objects

M8 says a target is new or has increased, and decides it by matching grain constellations within 1 mm and comparing scores. Radiologists compare calcification by calcification: is this body there, is it bigger, are there more around it [F]. The difference shows in four places.

- **A stable body is called increased.** The eggshell of w38 CC is on the prior with the same size and the same thin rim (`w38/` crops; the nipple-frame mapping places it within about 2 mm). The lab's rule matches one of its three members and finds a score increase of 16.3 (z = 7.25, `work/time13.txt`). The object is unchanged; only its decomposition into grains changed.
- **A stable body is kept.** The round body of w18 MLO is identical on the prior (`false_w18_MLO_1.png`, NCC 0.78). Two of its three members match and the score fell (z = −1.56), but the rule needs all members matched, so the region stays. The calcified vessel of w12 CC (false woman) is on the prior too (NCC 0.80): two of three members match, z = 1.02, kept.
- **A grown body is missed.** In w09 CC the prior shows the main coarse body with a small tail; the recent shows a new rod-shaped piece of ≈1.5 mm and a larger body (`missed_w09_CC_1.png`, NCC 0.82). That is increase in the radiologist's sense, and it is the reason the readers outlined it. The operator discards the particles for being coarse (M6) before time is consulted.
- **A new single body is outside the model.** In w18 CC the 3.5 mm lobulated calcification is absent on the prior (`missed_w18_CC_1.png`; the same in MLO, NCC 0.87). The report says "one object is not a group" (§5.1). In this dataset one new coarse body is a target twice (w18, w01).

w18 shows the whole point in one woman. She has two coarse mottled bodies of the same kind. The new one is the target and is missed in CC; the old one is a false region in MLO.

By the lab's own statistic, 9 of the 15 false regions did not increase (z < 1.645): w02 MLO, w09 CC, w10 MLO, w12 CC, w17 MLO, w18 MLO and the three of w34 CC. I confirm it on the images for the fold of w10, the septal net of w17, the vessel of w12 and the body of w18. They are kept because the one-to-one match of all members fails. I do not propose relaxing that rule: several targets also have low z (w03 CC, w08 MLO, w15, w21 CC). The comparison has to be made on objects, not on scores.

**Stability is not exoneration for suspicious forms.** The sentence "Groups of the prior exam are benign" (M8) is a fact about the labels, since prior images have no outlines. It is not a fact about the tissue. Eight target lesions were already present on the prior images, some of them florid: w15 CC and MLO (florid rows of pleomorphic particles, prior score 10.90), w14 CC and MLO (fine cluster of ≥10 particles, 6.64), w17 CC and MLO, w09 CC and MLO (`prior/clean_01..03.png`). Malignant calcifications are stable for years in about a quarter of cases (Lev-Toaff 1994 [abstract only]); stability reassures for round and coarse forms, not for fine pleomorphic or linear ones [F]. On the 38 women these targets survive, but narrowly in the case I checked: w15 CC is kept because 6 of its 15 members are unmatched and its score rose (11.72 against 7.25 for the prior group, which the frame places 14.9 mm away against a tolerance of 15 mm); its 9 matched members did not increase (z = 1.14). A lesion like w15 that grew a little less would be removed. What the rule does remove today is of the right kind: w30 CC is three small punctate calcifications and w35 MLO is a 3 mm round mottled body, the forms for which stability does reassure.

### 2.3 The "texture" false regions are named anatomy, and calcium does not look like them

The lab files five false regions under texture and C9 says such things are "not modelled". They are not arbitrary texture. Each sits on a structure a radiologist names and discounts by place.

| region | score | what it is |
|---|---|---|
| w02 MLO | 3.12 | net of Cooper's ligaments in subcutaneous fat; the answers are the crossings |
| w09 CC | 1.81 | fibres converging about 12 mm under the skin |
| w17 MLO | 0.15 | septal net in a fatty breast near the lower skin; the same net is on the prior |
| w10 MLO (false woman) | 0.08 | axillary skin fold, at the notch of the skin line; the same fold is on the prior |
| w34 CC, first region | 4.18 | weak grains over ≈16 mm of dense anterior tissue; no calcium; the score comes only from pairing (§2.4) |

Calcium is far denser than tissue, so for a given calibre it has much more contrast and a sharper edge than a fibre crossing [F; no source found that states it directly]. I had a helper test two descriptors on the operator's own points (`S_results/node_density.md`):

- My first idea, counting fibre "arms" leaving each point, **does not work**: two or more arms in 26 % of texture points and 22 % of painted target points (AUC 0.56).
- Contrast divided by diameter does separate, moderately: median 2.5 for texture points (n = 27) against 6.0 for painted points in found targets (n = 203), AUC about 0.78. Texture points are wide (1.1 mm against 0.6 mm) and weak.
- As a region rule it is not usable alone: requiring three compact points removes 9 false regions and 10 found ones. The samples are small and the points within a region are dependent.

So contrast for calibre is supported as evidence to weigh, not as a sieve.

The 6 mm edge band is not a model of the skin. Skin and subcutaneous structures project over the whole breast, and the operator's particle answers near the edge are almost never on calcium: 2 % of them at 2–6 mm from the edge and 16 % at 6–15 mm lie on paint, against 57 % deeper (`S_results/paint_stats.md`, T6). One more false region is of this kind: w14 MLO (0.50) is a scatter of 5–6 sharp punctate particles over ≈10 mm immediately behind the nipple. That is the areola, a classic site of skin calcifications [V], and a scattered, not grouped, distribution.

### 2.4 The two-view rule matches a place, not a lesion

M9 pairs any two groups whose nipple distances agree within 20 mm, and "every pair in the band passes" (§2.10). A radiologist triangulates within about 1 cm and then asks whether it is the same thing: same kind of particles, similar number and extent [F].

w34 shows the cost. The MLO target is three coarse comma-shaped particles of 0.5–1 mm (`found_w34_MLO_1.png`). In CC the operator answers three regions and all three borrow the target's evidence:

- the first (4.18, the highest false score of the run) contains no calcium;
- the third (2.80) is a rim calcification;
- the second (3.62) is two coarse irregular calcifications of 0.7 and 1.2 mm with a satellite, painted by the readers — very probably the real counterpart.

A like-with-like test would keep the second and drop the other two. Pairing itself must stay: w02 CC and both views of w31 are found only as pairs, and that is how we work. Note also that benign calcifications are seen in two views just as malignant ones are, so two-view agreement is evidence that something is calcium, not that it is suspicious.

### 2.5 Linear arrangement: the answer to the lab's question (§7.3)

The lab asks whether to reject aligned groups. **No, not on alignment alone.** A linear distribution is among the most suspicious in BI-RADS [F], and three targets here are linear: w15 CC (rows), w03 CC (casting), w02 CC (zigzag). Paint clusters outside targets are indeed more elongated than targets (median elongation 6.9 against 2.75, on 9 clusters and 19 targets, `paint_stats.md` T5), but that is because vessels are long, not because lines are benign.

What makes a line benign is what the line is made of [V for the forms]:

- **vessel**: two parallel walls, a tubular track that runs for centimetres and curves, often seen again elsewhere in the breast. w12 CC is this (`false_w12_CC_1.png`; the same woman has a painted vascular track elsewhere in both exams). On the prior images, w36 CC is a vessel ≈1.3 mm wide with stippled walls over 8 mm (score 3.48).
- **large rods**: smooth, dense, 3–5 mm long, 0.5 mm wide or more, pointing to the nipple (mean width 0.6 mm in Graf 2013 [abstract only]). w23 MLO is this, just under the areola (`false_w23_MLO_1.png`, 1.62); whether secretory or sutural, it is benign by form even if new.

**Do not build the rule on w28 CC.** That false region (0.44) is a row of small irregular dashes along a gently curved line at least 21 mm long, running from the chest-wall side toward the nipple (`w28/w28_recent_row.png`). It is unpainted. It lies in line with the target group about 19 mm further on, and on the prior both the row and the target site are fainter with fewer particles (`w28/w28_prior_row.png`; the lab's z = 3.69 agrees). A single calcified vessel wall is the likeliest explanation, and early vascular calcification is a known mimic [V]. But irregular calcifications in a line aimed at the nipple, increasing, next to a suspicious group, are what a segmental process looks like; I would ask for magnification views before calling it benign.

### 2.6 A tight cluster of very fine particles cannot be counted

The missed target of w11 MLO contains a cluster of at least eight fine dots of about 0.1–0.15 mm within 1.5 mm, visible at a glance in panel (b) of `missed_w11_MLO_1.png`. The operator finds two sub-threshold particles there. The same lesion is found in CC (2.87). Fine and amorphous calcifications are perceived as a group before single particles can be resolved ("so small or hazy" that a shape cannot be assigned [V]). A model whose unit is a particle separated at half height, counted three or more at radii of 1–8 mm, cannot represent eight dots in a millimetre and a half. Note that the readers' paint here marks three soft blobs beside the dots, not the dots: paint is not a complete record of the calcium.

On the tiny strokes the lab is right. It says strokes under 0.2 mm are out of reach, with the reservation that it tested single strokes and not a joint statistic (§1.2). I had the joint statistic computed: 458 tiny strokes stacked give −0.015 ± 0.046 noise units at the centre against matched controls, while the same method gives +1.48 ± 0.36 for strokes of 0.2–0.3 mm (`S_results/tiny_stack.md`). The reservation can be lifted. The w11 cluster is a different thing: its dots are visible, only packed.

### 2.7 The size-class shift penalises the wrong property

M6 lowers the evidence of grains at octaves 2–3 by 3.45 because coarse grains are more often texture. Size is the wrong property. The targets of §1 include coarse particles, and w09 CC is missed for this reason by the lab's own account. Meanwhile the five texture regions pass. What distinguishes coarse calcium from coarse texture is contrast for calibre and edge sharpness (§2.3), and what makes a coarse calcification a target here is change (§2.2).

### 2.8 Two "false" regions I would not hold against the operator

- **w34 CC, second region**: probably the same lesion as the MLO target (§2.4). I cannot tell why the readers did not outline it in CC.
- **w28 CC**: ambiguous (§2.5).

And one missed target I cannot see: in w03 MLO the outlined area holds a soft ≈1.5 mm density, present on the prior too, and one bright 0.3 mm dot. The lesion is clear in CC. I would not spend effort on this view.

### 2.9 Incidental, for the other reviewers

The lab's nipple estimate for the prior of w21 MLO falls on the top border of the image (`cases/overview_w21_MLO.png`, magenta cross; `S_results/nipples.txt`), so no member can match there (matched 0 for both regions in `time13.txt`). The estimates for w19 MLO and w37 also look wrong, though consistently in both exams. I did not measure the effect.

## 3. Changes I would make

Each change names the cases it is aimed at and the cases it must not lose. The 34 prior-image regions and the 1330 painted strokes are larger and more independent material for designing form rules than the 15 false regions; I would design on those and check on the errors.

**A. Build calcification objects before groups, and remove rim and smooth round bodies as single benign objects.**
Join the grains that lie on one closed or nearly closed curve around a darker centre, or inside one smooth dense body, into one object (the lab's "hole filling", §7.2, taken further). An object with a thin rim and lucent centre, or a smooth round or oval dense body of 1 mm or more, is one benign calcification and contributes no members to any group.
*Reason:* rim, lucent-centred and round coarse calcifications are typically benign forms, discarded first in reading; their benignity does not depend on size or on being new.
*Aimed at:* w38 CC, w34 CC third region, w31 MLO, w21 MLO, w18 MLO; 11 of the 34 prior regions.
*Must not lose:* the lobulated or irregular coarse targets w18, w01, w09, w34 MLO, w08, w28. The target of w18 is itself a mottled body, so the rule must rest on a regular outline and a rim, never on size. This pair is the hard test.

**B. Compare objects, not scores, between the two exams; and make the meaning of stability depend on form.**
For each object of 0.5 mm or more, find the same object on the prior after local registration, and compare area and outline.
- Same body, same size: stable, remove it and its members (w18 MLO, w38 CC, w12 CC).
- Body grown, or new pieces beside an old one: evidence (w09 CC and MLO, w34 MLO).
- A single new body of 1 mm or more with a lobulated or irregular outline: a candidate by itself (w18 CC, w01 MLO). This rests on two women and on these readers' habit, so it is the weakest part.
- A group of many fine particles of varied size, or particles in rows, is never removed for being stable (w15, w14); a group of a few round or punctate particles is (w30).
*Reason:* radiologists judge change calcification by calcification, and stability reassures only for forms that are benign or indeterminate.

**C. Replace the size-class shift by contrast for calibre.**
Weigh a grain by how much contrast and edge sharpness it has for its width, in place of a fixed penalty for octaves 2–3.
*Reason:* calcium attenuates far more than tissue, so a coarse calcification is much brighter and sharper than a fibre crossing of the same width; size alone does not tell them apart, and coarse targets exist.
*Aimed at:* w09 CC (missed); w02 MLO, w09 CC, w17 MLO, w10 MLO, w34 CC first region (false).
*Caveat:* the separation I measured is moderate (AUC about 0.78), so use it as a weight inside the evidence, not as a threshold.

**D. Pair like with like, in a narrower band.**
Let a pair pass only if the two groups agree in kind (object type, particle size, number, extent), and narrow the band from 20 mm toward the 10 mm of triangulation if the nipple estimate allows. Let a pair raise confidence that a finding is real, never that a benign form is suspicious.
*Reason:* a lesion seen in two views is the same lesion, not two findings at the same depth.
*Aimed at:* w34 CC first and third regions. *Must not lose:* w02 CC, w31 CC and MLO, found only as pairs.

**E. Add a test at the scale of the cluster, steered by the other view.**
Where one view has a detected group, search the corresponding band in the other view for a local excess of fine bright detail in a disc of 1–2 mm, without requiring separated particles (the lab's §7.5 goes in this direction).
*Reason:* fine and amorphous calcifications are recognised as a cluster before their particles are resolved, and a radiologist who finds a group in one view looks for it in the other at the same depth.
*Aimed at:* w11 MLO.

**F. Reject lines only when they carry the signs of a vessel or of rods.**
Signs: two parallel walls, or a tubular track of centimetres that continues outside the group, or smooth dense rods of 0.5 mm width or more. Leave all other linear groups in, with their linearity counted as suspicion.
*Reason:* a linear distribution of small irregular calcifications is among the most suspicious arrangements; it is the vessel or the rod that is benign, not the line.
*Aimed at:* w12 CC, w23 MLO; w36 CC on the prior. *Must not lose:* w15, w03 CC, w02 CC. *Do not fit on:* w28 CC.

**G. Give the model the places where non-lesions live.**
Name the skin line and its folds, the axillary fold, the areola and the subcutaneous fat with its ligaments, and ask for stronger evidence there, in place of a fixed 6 mm band.
*Reason:* skin calcifications, folds and ligament crossings are discounted by where they are.
*Aimed at:* w10 MLO, w14 MLO, w02 MLO, w17 MLO.

**What I would not do.** I would not discard by size. I would not reject by alignment alone. I would not lower thresholds to reach the tiny strokes. I would not relax the "all members matched" condition of M8 while time is still compared on scores.
