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
