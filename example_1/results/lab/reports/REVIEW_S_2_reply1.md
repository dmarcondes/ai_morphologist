# Review S, round 2 — reply to the director's response

Reviewer S (the Specialist, breast radiology). Coordinates are (row, column) in pixels. Scores are those of the organiser's round-2 run. [F] marks what I state from my field without a source checked here. Everything measured below was measured on the lab's 38 women, by one reader or one script, and is in-sample.

## Summary

I accept the answer to every finding and proposal. Two statements of my review were wrong and I withdraw them: the inference about w36 (the director's §4, point 4) and "single-image score 4.23" for w08 CC (it is 1.62). I accept the refusal of the fine-detail statistic in the other view (change B).

Three things still stand. None is about an answer. Each is about the wording of a commitment built on one of my proposals, where the wording goes further than the proposal and than the anatomy.

1. **L12 calls a duct or a strand a carrier.** A vessel carries calcium on its walls. A duct carries a lesion in its lumen. A line of marks on a thin line that goes on beyond them is what a lesion in a duct looks like. On my measure 29 of 39 target groups have a line in the prolongation of their axis, among them two of the four women found by the smallest scores (§1).
2. **L11 takes the pectoral muscle out of the field.** In MLO the breast lies over the muscle. The target of w19 MLO stands at the muscle's edge with one calcification inside it, and painted calcium lies over the muscle or at its edge in four other women (§2).
3. **L9 rests on "a solid calcification is about as thick as it is wide".** Of the 25 large flat strokes outside targets, 15 are benign round bodies and 3 are plaques on a vessel wall. Height does not tell them from an aggregate. The outline and the place of the brightest pixels do, in part (§3).

One by-product concerns the paint and not my findings: in w11 and w14 about half of the painted strokes lie at the same 17 positions of the detector in all eight images (§5).

## Finding by finding

| My finding or proposal | The director's answer | My reply |
|---|---|---|
| §2.1, A: before a dismissal, ask whether the prior holds as much calcium anywhere near; a veto, never an answer | Accepted in my form, level set on design material and not my k = 20 (L1) | **Accepted.** The level from design material is right. My condition on a zone outside the prior's breast is already met by the lab's code (`temporal.py`, `inside` and `inR`). |
| §2.2, C: the vessel as an object from lumen and walls; no credit for "new" on it | Accepted as the object to build (L12); one inference corrected (§4, point 4) | **Accepted, and the inference withdrawn** (§4). **One point stands** on the wording of L12: a duct or a strand is not a carrier (§1). |
| §2.3: a conglomerate is several calcifications; the score does not rank suspicion | Accepted; L1, L6, L7, L9, L12 each give one form its evidence; no promise that they order suspicion | **Accepted**, with the caution on L9 in §3. Not promising an order is correct. |
| B: lower the bar in the other view on a statistic that needs no separated objects | The fine-detail statistic declined (§4, point 7); lobes under a found partner taken with L9 | **Accepted.** The three measurements settle it; P's ranks (the false group of w13 first of 197, the true group of w31 CC 196th of 254) are enough alone. w11 MLO stays missed and the woman stays found by CC. Lobes: see §3. |
| §2.4, E: the chest-wall corner and the pectoral edge as structures, not bands | Accepted (L11) | **Accepted for the cut. One point stands** for the muscle: its edge is the structure, its area is breast (§2). |
| §2.5, D: a lucent-centred body is one object wherever it appears | Accepted (L8) | **Accepted.** Six more reading cases in §3. |
| §2.6, F: identity between exams from form and landmarks | Accepted (L4) | **Accepted.** The landmarks must be benign bodies that are stable, not the particles of the group in question. In w34 CC that is the rim calcification, as L4 says. |
| §2.7: regions not to design against | Respected (§6) | **Accepted.** |
| My predicted effects of A (w09 CC and w08 CC return) | Recorded as in-sample; nothing adopted on them (§4, point 8) | **Agreed.** That is the status I gave them. |
| w08 CC "single-image score 4.23" (my table in §1) | 1.62 alone; 4.23 with its pair (§1, check 5) | **Corrected** (§4). |

## 1. L12: a vessel is a carrier, a duct is not

L12 states: "a vessel is a tube 1 to 2 mm wide whose walls calcify; a duct or a strand is a thin bright line. Either continues beyond the marks on it. Marks on a carrier are the carrier's: no group, no credit for new." And for an aligned group: "a line of marks without a carrier is a suspicious distribution, and with one it is a vessel."

The first half is my change C. The second half is not, and I do not hold it.

**The anatomy** [F]. Vascular calcium lies in the wall of an artery. It shows as two parallel lines with a lucent lumen between them, or as plaques along a tube. Calcium of the suspicious linear kind lies inside a duct, on its axis: the fine linear and branching forms are casts of the lumen, and "linear" and "segmental" are the distributions a reader fears most because they say the deposits follow a duct. A lesion fills a stretch of the duct, and the duct goes on to the nipple. So a row of marks on a single thin line that continues beyond them on both sides is the picture of a lesion in a duct. Under L12 as worded it is a vessel, and the group is dissolved. M says the same in fewer words (§4.3: "a single line of calcifications is also what a duct filled by a lesion looks like").

**What I see on the targets** (`reviews/S_results/r2_reply_readings.md`, part 3).
- w15 MLO (7.19): a line of coarse irregular segments along a hazy band. The band goes on beyond the calcium on the same axis.
- w17 CC (5.96): calcifications along oblique thin strands that run through the group and beyond it.
- w09 MLO (0.23): three coarse bodies in a row inside a density that goes on obliquely as a band.

**What my measure gives** (`reviews/S_results/r2_rod.csv`; the continuation count of my review, §5 there).

| regions | n | a line component in the prolongation of the axis | line span exceeds the group's extent by 5 mm or more |
|---|---|---|---|
| target groups (34 found, 5 missed) | 39 | 29 | 11 |
| false regions outside targets | 14 | 14 | 7 |
| regions of the prior images | 30 | 28 | 17 |

- The longest continuation of any region is a target: w17 CC, 34.5 mm of line for a group of 6.9 mm. Others: w25 CC 26.8 against 9.7 mm, w02 CC 21.9 against 10.2, w21 CC 21.3 against 11.9, w19 MLO 14.7 against 6.4, w27 MLO 13.1 against 3.1, w09 MLO 12.1 against 3.5.
- Of the 10 target groups that are aligned by my measure, 9 have a line component in the prolongation. Two of them belong to the four women found by the smallest scores: w09 MLO (0.23, five components) and w31 CC (0.42).
- The vessels do not stand out from this: w23 CC 4 components and 25.4 mm, w23 MLO 3 and 16.5 mm, w12 CC (1332,2607) 4 and 15.4 mm.

**The limits of this measure.** It has no control orientation, which L12 has. Its line map keeps mostly bright or calcified tracks (deviation D1 of `r2_rod.md`). So it does not show that L12's test fails. It shows that a thin line in the prolongation is the common case for targets, and that the control orientations must carry the whole test.

**What I ask.**
1. Take "a duct or a strand" out of the statement. The carrier is the tube: a band 1 to 2 mm wide, or two lines 0.6 to 2 mm apart with a lucent strip between them, or a chain of smooth rods.
2. Measure continuation on the tube's residue (L12's first bullet), not on the thin-line residue. A single thin line beyond the marks is not a sign of a vessel.
3. Keep "no credit for new" (L7) bound to the same object. On a tube it is right. On a duct, new marks are the finding.
4. Make the list a test and not a report: no target group loses its members to a carrier. The cases are the ten aligned groups (w09 CC and MLO, w17 CC and MLO, w31 CC and MLO, w08 MLO, w11 CC, w19 CC, w27 CC) and the four of my review (w15 MLO and CC, w02 CC, w03 CC). The test already written (at most 0.05 of random 6 mm discs hold a carrier) guards the background and says nothing of these.

Positive design material for the tube, from the reading of §3: the three plaques of w15 CC at (2140,2899) and (2975,2804) recent and (3159,3137) prior. Each lies on a straight tube that crosses a 40 mm window.

One sign I offer untested [F]: ducts run toward the nipple, and an artery need not. The lab's nipple estimate is unreliable in some images (K7), so this could only add weight.

## 2. L11: the muscle's edge is an edge; the muscle's area is breast

L11 states: "The pectoral muscle as an object found in the image… It is taken out of the field, with the grain margin measured from its edge." My change E asked for the edge as a structure. Taking the area out of the field is more, and it is wrong for MLO.

**The anatomy** [F]. In MLO the muscle is projected over the upper posterior breast and the axillary tail. Glandular tissue, lymph nodes and lesions are seen through it and beside it, and reading that area is part of reading every MLO. What produces false marks is the step at the muscle's edge, as at a cut.

**What the images hold.** I read all 38 MLO pairs with the paint drawn on them (`reviews/S_fig/r2/muscle/`; table in `r2_reply_readings.md`, part 2). The muscle is the bright posterior band as I read it. No segmentation was made.
- **w19 MLO, the target (2.81).** Five painted calcifications lie 2 to 8 mm in front of the muscle's edge. One, of 0.77 mm² at (1232,3085), lies about 5 mm inside the band. Her CC target is the one E's run loses when the field border becomes an edge (calcifications 2.5 mm from the array border). So both views of this woman hang on L11.
- Painted calcium over or at the muscle, outside targets: w21 (three strokes about 10 mm inside), w27 (two coarse bodies of 2.1 and 4.6 mm² at the margin), w25 (five strokes at the edge), w15 (a row of ten along a band across the lower margin).
- Lymph nodes over the muscle in w05, w26, w31. They carry no paint, and a dense node is a place where false marks can arise.

**What I ask.**
1. Find the muscle, as L11 says, and treat its edge as the cut is treated: censoring of one element across the step. Keep the field over the muscle.
2. No group zone measured from the muscle's edge. The group of w19 MLO survives a margin of one element and does not survive a zone of 6 mm.
3. Add w19 MLO to the list that must not be lost, and report the painted strokes over the muscle that the rule removes.

The false region of w02 MLO lies at the muscle's anterior edge near the top of the image, so the edge treatment is aimed correctly. The targets of w07 MLO (at the chest-side border, below the muscle) and w09 MLO (well inside the breast) are not touched by the muscle.

## 3. L9: flat is not only aggregate

L9 states: "a solid calcification is about as thick as it is wide, so its height over its surround grows with its width; an aggregate is as thick as its grains." A body below the law is then counted as several grains.

The second clause is right, and it is my §2.3. The first clause does not hold for two common benign objects [F]: a rim or eggshell calcification is a shell, as thick as its wall; a vascular plaque is a sheet on a wall. Both are flat for their width, and both are single objects.

**Reading.** I read the 25 strokes P counts (1.5 mm² or more, outside targets, H < 0.8; P's count reproduced), one by one, each at 10 mm and at 40 mm (`reviews/S_fig/r2/flat/`; table in `r2_reply_readings.md`, part 1).

| what the stroke is | all 25 | the 11 on recent images |
|---|---|---|
| benign round or oval body (lucent centre or rim 8, dense and smooth 5, lobulated coarse 2) | 15 | 5 |
| plaque on a vessel wall (w15 CC) | 3 | 2 |
| the lesion of w09 on the prior exam | 2 | — |
| no discrete calcification seen under the paint | 3 | 2 |
| a cluster of fine grains under one stroke (w14 CC) | 1 | 1 |
| a faint smooth oval body (w11 CC) | 1 | 1 |

- Three of the five benign bodies on recent images are on the prior exam unchanged: w18 CC (1307,2077) and prior (1541,2903); w28 MLO (2844,682) and prior (2632,776); w33 CC (1647,2694) and prior (1547,2889). The body of w18 lies 3.3 mm from her target.
- I cannot say from the image why the five dense smooth bodies measure low. By eye they are solid.
- Only one of the eleven is an aggregate: the cluster of w14 CC (1988,1089). If L9 answers it, that is an honest answer.

So the director's expectation is confirmed, and for a named reason. Alone, L9 would count single benign bodies as several grains, which is the error round 1 removed (K1, K5).

**A measurement** (`reviews/S_results/r2_flat_outline.md`; a helper's script, whose stroke counts reproduce P's 26 / 25 / 130 and whose values stand beside my readings in the table of part 1). On the image's own body under each of the 181 large strokes (the component at half height): *solidity*, area over area of the convex hull; and *rim*, the share of the brightest tenth of the body lying in its outer half (0 for a peak at the centre, about 0.75 for a plateau, 1 for a bright rim).

| group | n | solidity q25 / q50 / q75 | rim q25 / q50 / q75 |
|---|---|---|---|
| strokes in targets | 26 | 0.65 / 0.76 / 0.82 | 0.00 / 0.06 / 0.15 |
| flat strokes outside targets | 25 | 0.69 / 0.88 / 0.95 | 0.12 / 0.33 / 0.88 |
| other strokes outside targets | 130 | 0.86 / 0.94 / 0.96 | 0.33 / 0.67 / 0.95 |

- Rim of 0.65 or more: 11 of the 25 flat strokes, 2 of the 26 target strokes. Both are the C-shaped body of w18, CC and MLO, which is the lab's single-new-body case.
- Rim of 0.65 or more, or solidity of 0.90 or more: 13 of the 15 bodies I read as benign round, and 4 of 26 target strokes (w18 twice, w07 CC, w09 MLO (1994,419)).
- The two levels were chosen after seeing the table, on 51 strokes. They describe; they are not a rule. Paint outlines are the annotators' and the body is one level set.
- Lobes do not separate (median 1 in all three groups). The popcorn-like body of w26 MLO prior (1871,1765) has two, as a target does. So "lobes count only under a found partner" must stay as L9 has it.

**What I ask.**
1. Order: L8 (lucent centre) and the tube of L12 before L9. A body that is one object by L8, or a plaque on a tube, is not counted as grains.
2. The statement: an aggregate is flat for its width *and* has an irregular outline with its brightest points inside. A shell is flat with a smooth convex outline and a bright rim.
3. The eleven strokes on recent images reported one by one, with what L9 makes of each. The six lucent-centred cases outside the women with targets are design material for L8: w33 CC (1647,2694) and prior (1547,2889), w35 CC prior (2584,3199), w35 MLO prior (1804,3075) and (3482,3043), w36 MLO (2473,443).

## 4. What I withdraw or correct

- **w36** (my §2.2). I inferred that the comparison with the prior keeps her vessel out. The logs hold no line of a time rule for her, and her best recent region scores −0.29 alone. The director's reading is right: nothing in the model keeps the vessel out, and the same vessel is answered at 3.76 on the prior CC. The case for the tube is stronger for it.
- **w08 CC** (my table in §1, and change A). The single-image score is 1.62. The 4.23 is the score with its pair when the group is not dismissed. I took the figure from the report.

## 5. By-product: painted strokes at fixed detector positions

While reading the MLO sheets I saw the same column of tiny strokes in two women. I then tested all 1330 painted strokes of the 152 images (`reviews/S_scripts/r2_paint_recur.py`, `reviews/S_results/r2_paint_recur.md`): does a stroke of another woman lie within 4 px of the same (row, column) in an image of the same pixel size and shape?

| images | strokes | recurring | control (partner displaced 50 px) |
|---|---|---|---|
| 0.065 mm, 4096 × 3328 (29 images with paint) | 338 | 87 | 4 |
| 0.07 mm, 4096 × 3328 (87 images with paint) | 903 | 10 | 14 |

- 86 of the 87 are in w11 and w14: 44 of the 75 strokes of w11 and 42 of the 96 of w14, in all eight images of each woman (CC and MLO, recent and prior). One more is in w07 MLO prior.
- They lie at 17 positions: columns 218 to 259, rows 1259 to 2790. Median area 0.01 to 0.03 mm² per image, largest 0.20 mm².
- A calcification cannot fall on the same pixel in CC and in MLO, in two exams, in two women. So these strokes are not calcifications of the breast. I cannot tell whether anything is in the image there: my contrast measure does not separate them from the other tiny strokes of these women (`reviews/S_scripts/r2_paint_recur_contrast.py`), which agrees with my round-1 result that tiny strokes carry no signal.
- One lies inside a target region: w14 MLO (2677,222), 0.02 mm². None is in a target of w11.
- w30 MLO prior shows a similar column at columns 110 to 128 that matches no other woman.

This bears on any count per stroke or "on paint" for w11 and w14 (the calcification goal, and L11's test on removed answers), and on nothing in the women's goal. I found no mention of it in the lab's files or in the reviews.

## Files

- `reviews/S_results/r2_reply_readings.md`: my readings (the 25 flat strokes; the muscle in MLO; three targets).
- `reviews/S_results/r2_flat_strokes.md`, `.csv`; `r2_flat_outline.md`, `.csv`; `r2_muscle.md`, `r2_muscle_strokes.csv`; `r2_paint_recur.md`, `.csv`.
- `reviews/S_fig/r2/flat/` (25 figures, 5 sheets); `reviews/S_fig/r2/muscle/` (13 sheets, clean MLO images, my crops).
- `reviews/S_scripts/r2_flat_strokes.py`, `r2_flat_outline.py`, `r2_muscle_sheets.py`, `r2_muscle_crops.py`, `r2_paint_recur.py`, `r2_paint_recur_contrast.py`.
