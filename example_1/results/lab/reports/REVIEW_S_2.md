# Review S, round 2 — the specialist's reading (breast radiology)

Reviewer S, external. I judge the lab's model of the image and of what is sought as a breast radiologist would. Proofs, numbers and rules are left to the other reviewers.

## Summary

The round-2 operator now has calcification objects, compares objects between exams, and finds the single new body of w18. The report names the cause of each remaining error candidly. The organiser's run gives 5 target regions missed, 14 false answer regions, 0 women missed, 2 women falsely diagnosed (w12, w13).

I read all 39 target regions, the 14 false regions and the 30 answer regions on the prior images. The remaining errors come from six points where the model departs from what radiology knows. The most consequential first:

1. **Change over time is read as "more calcium at this place than before", not as a count of objects with and without a counterpart.** The operator answers the lesion of w09 on the prior image and removes it on the recent image, where it has grown. Three of the five missed targets involve the time rule or the object count (w09 CC, w08 CC, w01 MLO).
2. **Vessels are objects with their own signs, and they calcify progressively, so the time rule passes them as new.** Five of the 14 false regions and one of the two false women (w12) are calcified vessels or rods. My own attempt to measure the signs failed in the form I specified it (§5).
3. **A conglomerate of coalescent calcifications is several calcifications, not one object; and the score counts objects, it does not rank suspicion.** The four women who are found by the smallest scores carry the most suspicious forms in the set.
4. **Two places where non-lesions live are still not in the model**: the chest-wall corner of the CC view (w13, the other false woman) and the edge of the pectoral muscle (w02 MLO).
5. **A lucent-centred or rim calcification is one benign object.** Its fragments still make a group, and the two-view rule raises it to the highest false score of the run (w34 CC, 3.09).
6. **Identity between exams comes from form and landmarks.** The lesion of w34 CC is still removed as "old" by a mis-identification.

I propose six changes (§3). The first, a comparison of the amount of calcium that needs no registration, I tested: it restores w09 CC and w08 CC, keeps the lab's benign dismissals, and stays negative on all 14 false regions. The test is in-sample and its margin is small at the level I first specified.

## 1. What this review rests on

- **Reading.** One reader. Figures made by a helper and checked by me: six-panel and zoom figures of the 53 recent places (`reviews/S_fig/r2/cases/`), the 30 answer regions on prior images (`reviews/S_fig/r2/prior/`), and whole-image overviews. I started from the corrected positions in `REVIEW_S_1_reply1.md`, not from the first review.
- **Sources.** A helper checked each field statement against the literature (`reviews/S_results/r2_lit.md`). Statements below carry [O] if the source was opened, [A] if only the abstract, [S] if only a search snippet. **[F]** marks what I hold from practice and found no source for. Two figures I had intended to use were wrong and are not used (§5).
- **Computations.** Three helper tasks, each checked: the readers' paint against the answers (`reviews/S_results/r2_paint_tables.md`), the amount of calcium between exams (`r2_amount.md`), and the signs of rods and vessels (`r2_rod.md`). All are on the 38 women, so every count is in-sample.
- **Figure paths** below are relative to `reviews/S_fig/r2/`. Positions are (row, column) in pixels, as in the organiser's tables.
- **Not done.** I did not re-run the operator. I did not read the other reviews of this round.

What the operator does well, so that it is not lost: every painted stroke of 1.5 mm or more inside a target has an answer (22 of 22; round 1: 20). Of 15 painted groups that the readers did not circle, the operator answers only three (table T4 of `r2_paint_tables.md`). Nine of the 14 false regions hold no painted stroke at all (T3).

## 2. Where the model departs from what radiology knows

### 2.1 Change is more calcium at a place, not objects with and without a counterpart

**The model.** M8′: "A target is a group that shows more new objects than lost ones, or a body of 1 mm² or more with no trace before." A group whose members all have a counterpart in the prior is "unchanged" and removed. Where the pair does not register (42 of 76 pairs), the frame rules `old` and `stable` decide.

**Radiology.** A reader comparing with a prior asks one question: is there more calcium here than before? The documented signs are an increase in number or in extent (Horvat, RadioGraphics 2019 [O]; Kim, Breast Cancer 2016: new or increased extent, PPV 54.8 % [A]; Metaxa, Br J Radiol 2019: new 24/54 malignant, progression 8/28 [O]). Growth and densification of the particles themselves count the same way for the reader [F]; the sources do not define it. The converse does not hold: calcifications present before are not thereby benign. Malignant calcifications were stable for 8 to 63 months in 24.8 % of one series, and "stability is unreliable for exclusion of a diagnosis of malignancy" (Lev-Toaff, Radiology 1994 [A]).

**On the images.**

| Case | What the image shows | What the operator does |
|---|---|---|
| w09 CC, missed (`cases/zoom_missed_w09_CC_1.png`, `amount/w09_CC_missed.png`) | Coarse heterogeneous coalescent calcifications. Against the prior: one member from a faint 0.2 mm speck to a dense body of about 1.3 × 0.6 mm; the main conglomerate larger, with new extensions; a third body larger, now two lobes. | All four members "have their counterpart": unchanged, removed. Single-image score 1.93. |
| w09 CC prior (`prior/over_01.png`, position 5) | The same lesion, smaller. | **Answered, score 1.82.** |
| w09 MLO, found | The same growth. | Kept at 0.23, the second lowest score of any found target. |
| w08 CC, missed (`cases/zoom_missed_w08_CC_1.png`, `amount/w08_CC_missed.png`) | A conglomerate of three or four coalescent coarse pieces, 1.3–1.5 mm. The prior holds no discrete calcification at that place. | Removed by the frame rule `old` (pair at NFA 1.5). Single-image score 4.23. |
| w34 CC (1767,1648), the lesion's CC view | One body on the prior, three or four now (the predecessor's standing point). | Removed by `old`; see §2.6. |

So the operator diagnoses w09 on the exam where the lesion is small and withdraws the diagnosis in CC on the exam where it has grown. The woman is still diagnosed, by her MLO view at 0.23.

The lab names this cause itself (§5.1: "*Cause named, remedy not found*") and gives the reason: the size of one body is not stable between exams (90th percentile of |ln ratio| 1.2–2.0), so "grown" fires on 5 of 34 bodies in the reversed comparison. That is true of one body's contour. It is not what a reader compares. The reader compares the place.

**What I tested** (`reviews/S_results/r2_amount.md`). Amount of calcium = the sum, over a disc of radius 3 mm, of the excess of the lab's noise-equalised image over its opening by a 3 mm disc, above a level k. The recent amount is compared with the **largest** amount in any disc within 15 mm of the predicted place in the prior. No registration and no pairing of objects is needed: the question is whether the prior holds that much calcium anywhere near. The null is the same comparison reversed (prior against recent), 83 places.

- Reversed null, k = 4: 95th percentile −0.06, maximum 0.09 (log ratio).
- w09 CC missed: +0.28 (0 of 83 null values as large). w08 CC missed: +0.18 (0 of 83). At k = 20: 1.15 and 2.11, against a null 95th percentile of 0.03.
- The lab's three "unchanged" groups outside targets stay negative: w38 MLO −1.31, w38 CC −1.02, w25 CC −0.48. The `stable` dismissal of w30 CC: −0.86.
- All 14 false regions are at or below −0.10 at k = 4.
- Not restored: w34 CC lesion (−0.81; the benign rim calcification lies inside the search zone), w01 MLO (−0.58), w09 MLO (−0.11).

Limits. At k = 4 the sum is mostly tissue texture, and the margin (0.18 against a null maximum of 0.09) is small; k = 20 measures calcium and the margin is wide, but I chose it after seeing k = 4 fail a check. Benign calcifications also appear and increase (single strong calcifications outside targets: forward 95th percentile 0.68 against reversed 0.25), so the sign says "new or more calcium", not "malignant". Its sound use is to forbid a dismissal, not to create an answer.

### 2.2 Vessels and rods are objects with their own signs, and they progress

**The model.** K17, not adopted: "nothing separates the w23 chain from w15 MLO"; "the members are not rods by their axes". Vessel calcium is answered and enters groups. "*Not built*: following the vessel itself."

**Radiology.** Vascular calcifications are "parallel tracks or linear, tubular calcifications that are clearly associated with blood vessels" (BI-RADS 5th ed. [O]). When one wall only is calcified they can simulate ductal calcification (Radiology Assistant [O]). Large rod-like calcifications are smooth solid or discontinuous rods, most 0.5 mm or more in diameter; fine linear calcifications are thin, irregular and under 0.5 mm (5th ed. [O]). Measured rods have a median widest calibre of only 0.5 mm, range 0.2–3 mm (Graf, AJR 2013 [A]), so calibre separates the two only near 0.5 mm. Arterial calcification is among the most frequent false marks of detection systems (Mordang, Med Phys 2016 [A]). It increases with the years [F], so a comparison in time finds it new.

**On the images.**

| Region | Score | What it is |
|---|---|---|
| w12 CC (3320,2846) (`rod/r2_rod_false_w12_CC_2.png`) | 0.13 | Tram-track: two thin parallel lines about 1 mm apart, the walls of a tube running more than 10 mm; a second calcified vessel crosses the same window. |
| w12 CC (1332,2607) (`rod/r2_rod_false_w12_CC_1.png`) | 0.63 | Answers on the body of a curved tube 1.5–1.8 mm wide, with a dense wall plaque continuing out of the window and a ring-like bar across the lumen. |
| w12 MLO (2566,2646) (`cases/zoom_false_w12_MLO_1.png`) | 0.63 | Two short parallel dashes 0.5–0.8 mm apart inside a tubular band. The prior shows only faint specks there: the vessel is calcifying. |
| w23 MLO (2616,951) (`rod/r2_rod_false_w23_MLO_1.png`) | 1.35 | Smooth rods 2–4 mm long and 0.5–1 mm wide, tapered, end to end on one gently curved track of at least 14 mm that continues beyond the window at both ends. |
| w23 CC (2466,1165) (`rod/r2_rod_false_w23_CC_1.png`) | 0.88 | The same chain in the other view. The readers painted it (7 of 11 answered points on paint) and did not circle it. The lab counts "9 of 11 new". |
| w36 CC and MLO, prior (`prior/over_05.png`, positions 5 and 6) | 3.76, 0.10 | Wall calcification along a tube, in a woman with no target. On the prior image the vessel is answered at 3.76. |
| w23 MLO prior (689,2231) (`prior/over_03.png`) | 0.85 | Parallel lines of a vessel. |

Woman w12 is diagnosed by her arteries alone. Woman w36 is not diagnosed on the recent exam (her best region there scores −0.29, by the lab's §4.3). I infer, and did not verify in the lab's logs, that the comparison with the prior is what keeps her vessel out. If so, a woman whose artery first calcifies between two exams will be diagnosed, as w12 MLO already shows.

**What I measured, and its failure** (`reviews/S_results/r2_rod.md`). On half-height objects I measured width, elongation, share of rods, parallel pairs, and continuation of the track, for 83 regions. None of eight signs isolates the five vessel and rod regions; the best conjunction still takes 10 of 39 targets. Three facts explain it.

- Calibre is not specific here, because many targets of this set are themselves coarse (§2.3). Eight targets have a rod share of 0.48 or more.
- The lab's sentence "not rods by their axes" was measured on cores (its log gives axes of 0.46 × 0.27 mm for a body of 2.45 mm²). On whole bodies, three of the five members of the w23 MLO chain are rods and carry 0.94 of its calcium; in CC the widths are 0.42 mm (median) and 0.58 mm (maximum), at the limit. So the lab's conclusion holds in CC and not in MLO. My own first reading by eye (0.5–1 mm in both views) was too generous for CC.
- Parallel pairs of *objects* occur in six targets by chance. The sign of a vessel is two long continuous *lines*, or a band of constant width that continues beyond the group. My line map missed the thin walls at the threshold I had to adopt and saturated on tissue at the lab's noise unit.

The lab's own unbuilt item (§7.2 iv, "the vessel as an object") is therefore the right one. Member and group statistics will not do it, as the lab found and as I confirm.

### 2.3 A conglomerate is several calcifications; the score is not suspicion

**The model.** M5′: "One calcification is one object." M7: "At least three objects in a disc of radius ≤ 8 mm". The region score grows with the number of objects in excess.

**Radiology.** Coarse heterogeneous calcifications are "irregular, conspicuous calcifications that are generally between 0.5 mm and 1 mm and tend to coalesce" (5th ed. [O]); their reported PPV runs from 7 to 33 % (Burnside 2007, Bent 2010, Park 2019, Metaxa 2019; see `r2_lit.md`). A reader sees a lobulated conglomerate as several calcifications that have merged, and counts it as a group [F]. Suspicion is ordered by form and by change, not by count: fine linear and fine-linear branching forms are the most suspicious [F], and new or increasing calcifications of any suspicious form come next (§2.1).

**On the images.**

- **w01 MLO, missed** (`cases/zoom_missed_w01_MLO_1.png`). A new conglomerate of three or four coalescent lobes, about 2.5 mm. The lab: "one lobulated body of 2.3 mm² … being one object, it is no group". In CC the same lesion separates into four members and is found at 2.07. Whether the lobes touch depends on the projection; the lesion is the same.
- **w11 MLO, missed** (`cases/zoom_missed_w11_MLO_1.png`). A tight cluster of six to eight fine granular dots within 1.2–1.5 mm. They cannot be resolved into three bodies; my measurement gives one object 0.29 mm wide. The lab's fine-detail statistic ranks it 3rd of 55 in the band of the CC finding (K13), and is not installed.
- **The lowest scores among found targets, and the highest among false regions:**

| Region | Score | Form |
|---|---|---|
| w18 CC and MLO | 0.13 | New coarse dense body of about 4 mm |
| w09 MLO | 0.23 | Coarse heterogeneous, grown (§2.1) |
| w03 CC | 0.32 | Fine linear branching, V-shaped cast: the most suspicious form in the set |
| w31 CC and MLO | 0.42 | Three new coarse elongated bodies of about 1 mm |
| w13 CC (false) | 2.05 | Fibrous texture at the chest-wall corner, no calcium (§2.4) |
| w34 CC (false) | 3.09 | Fragments of one benign rim calcification (§2.5) |

Four of the 19 women with a target are diagnosed by a score under 0.5, and both of the highest false scores are non-lesions. The error that matters most, a woman undiagnosed, is nearest for exactly the forms a reader would call first.

### 2.4 The chest-wall corner and the pectoral edge

**The model.** K14 built the fine mask and folds; the pectoral edge as a line and the chest-wall corner of the CC view are "not built" (§7.2 iii).

**Radiology.** The pectoral muscle is visible at the posterior edge of the CC view in 24.5 to 32 % of women (Bassett, Radiology 1993 [A]; Strohbach 2020 [A]). At that edge, and along the anterior border of the muscle in MLO, brightness rises steeply over striated tissue. A reader does not look for calcifications in the striation itself [F].

**On the images.**

- **w13 CC (3089,56), 2.05, false woman** (`cases/zoom_false_w13_CC_1.png`). Nine weak marks 4 mm from the image border in the posterior corner, on striated tissue that brightens toward the corner. No calcium. The prior shows the same tissue and no answer.
- **w02 MLO (225,481), 0.66.** A chain of marks along the anterior edge of the pectoral muscle, outside the prior's field.
- **w31 CC prior (3232,3269), 1.14** (`prior/over_05.png`, position 3). Marks on the bright boundary 12 mm from the border.

This is not the withdrawn inference of round 1 ("answers near the edge are almost never on calcium") and not a band. It concerns two named structures. Targets do lie near borders (w07 MLO is 7 mm from one, score 10.56).

### 2.5 A lucent-centred calcification is one benign object

**The model.** K5: the thin-shell model "recognises 0 of 509 objects ≥ 0.5 mm² (rims in the data are incomplete)". Lucent centre at half height: 11 of 325 objects, none of 40 in targets; "used only in the new-body rule".

**Radiology.** Rim calcification around a lucent centre is typically benign (BI-RADS "rim"; Majithia, Front Oncol 2023 [O]). Fat necrosis begins as a curvilinear arc and may close into a rim later (same source), so incomplete rims are the rule, as the lab measured. Early fat necrosis can also look coarse heterogeneous or pleomorphic and is then biopsied (Guirguis, Insights Imaging 2021 [O]); the sign is therefore the smooth arc around a lucent centre, never size or coarseness.

**On the images.**

- **w34 CC (2069,1566), 3.09** (`cases/zoom_false_w34_CC_1.png`). A crescent of about 200°, 3 mm across, lucent centre: the rim calcification that the predecessor showed to be one benign object in all four images. Its fragments pair with the MLO target and take its lift (alone −0.01, by the lab's account). It is the highest false score of the run.
- **w27 CC prior (2155,2930), 0.91** (`prior/over_04.png`, position 6). One oval calcification of about 3 mm with a lucent centre, counted as three objects.
- **w26 CC prior (1672,1466), 1.73** (position 5). Two dense lobulated bodies of about 2 mm, popcorn-like, answered as a group.

The lab already holds a statistic that marks 11 objects and none in a target. It is used where it matters least.

### 2.6 Identity between exams comes from form and landmarks

The predecessor's standing point is unchanged by round 2. The lab's report states it as fact: the lesion's own CC group of w34 (1767,1648; 1.20) "is removed by the frame rule `old` on a pair that registers at NFA 1.2". The frame places the lesion on the prior's rim calcification, 8–14 mm from its true prior position. A reader would not make this error: the rim calcification is unmistakable in both exams and is itself the landmark by which the two are aligned [F]. Stable benign calcifications are what readers register on. My amount test fails on this case for the same reason (§2.1): without identity, the nearby benign body answers for the lesion.

Between views the lab measured likeness (K12) and declined it, because a real pair fails the test one time in two. I accept that measurement. The narrower claim stands: a benign single object (§2.5) should not receive a lift from a pair.

### 2.7 Regions I would not design against

- **w14 MLO (2759,1058), 0.63**: four dense round calcifications, painted and not circled. An honest answer; a reader could follow it.
- **w28 CC (2184,128), 0.65** (`rod/r2_rod_false_w28_CC_1.png`): a row of small irregular specks on one line for 14–18 mm, beside a dark straight band. Still ambiguous, as the predecessor said.
- **w34 CC (1767,1648)**: the lesion. A rule that removes it removes a target.
- **w25 MLO (2599,1100), 1.25**: a second answer inside a target 31 mm long. An extent of that size is itself a finding.
- **w03 MLO**, missed: a hazy density and one speck. Not seeable; I agree with the predecessor.

## 3. Changes I would make

Each with its radiological reason, the cases aimed at, and the cases that must not be lost.

**A. Before a group is dismissed as unchanged, old or stable, ask whether the prior holds as much calcium anywhere near.**
*Reason:* §2.1. The reader compares the place, and presence before is not reassurance.
*Form:* the comparison of §2.1 at a level where the sum is calcium (k = 20 in my units), null from the reversed comparison. Use it as a veto on the three dismissals; do not let it create answers, because benign calcium also increases. If the search zone lies mostly outside the prior's breast, the comparison is void, not positive (w02 MLO: 6 % of the zone in the breast gave +0.84 at k = 20).
*Aimed at:* w09 CC (returns at 1.93), w08 CC (4.23). *Must not lose:* the dismissals of w38 CC and MLO, w25 CC (2100,1234), w30 CC; all four stayed negative. *Does not help:* w34 CC, w01 MLO.
*Status:* tested in-sample on 38 women; thresholds not to be taken from my table.

**B. Let a found target in one view lower the bar for its place in the other view, on a statistic that does not need separated objects.**
*Reason:* §2.3. A reader who finds a lesion in one view looks for it at the same distance from the nipple in the other and accepts less there [F]; coalescent and very fine clusters cannot be counted as three objects in every projection.
*Form:* the lab's own K13 fine-detail statistic and its item §7.2 ix; for coarse conglomerates, count the lobes of a body (its maxima separated by a saddle) as members when the other view shows them separate.
*Aimed at:* w01 MLO (2nd of 103 in its band), w11 MLO (3rd of 55). *Must not lose or create:* the one false region K13 produced (w23 MLO); popcorn-like benign bodies are lobulated too (w26 CC prior), so lobes must count only under a found partner.
*Status:* not tested by me.

**C. Build the vessel as an object, from its lumen and walls, and give no credit for "new" on it.**
*Reason:* §2.2. The signs are a tube, parallel walls, and continuation beyond the group; progression is expected.
*Form:* detect the band of near-constant width (1–2 mm) or the pair of continuous thin lines (0.6–2 mm apart, each several mm long) that runs through the group and on beyond it on both sides. Marks on such a structure are not members of a group. Separately, a chain of smooth bodies each 0.5 mm wide or more and at least 2 mm long, end to end over more than 10 mm, is rod-like.
*Aimed at:* w12 CC (both), w12 MLO, w23 MLO chain; w36 CC and MLO and w23 MLO on the priors as test material. *Must not lose:* w15 MLO and CC, w03 CC, w02 CC, and w17 CC (in my measurement its track of line components spans 34 mm, the longest of any target).
*Status:* my measurement of member and group signs failed (§5). I would not adopt the one rule that happened to separate (track ≥ 10 mm with width/length ≤ 0.2 takes both w23 regions and w28 CC and no target): a linear arrangement is itself a suspicious distribution, and under the stricter object rule w15 MLO becomes a 7.3 mm chain of the same thinness.

**D. Treat a lucent-centred body as one object wherever it appears: its fragments form no group and take no lift from a pair.**
*Reason:* §2.5.
*Form:* the lab's lucent-centre statistic, applied before groups are counted instead of only in the new-body rule.
*Aimed at:* w34 CC (3.09), w27 CC prior. *Must not lose:* w18 (a C-shaped coarse target in a woman with oil-cyst rims), w23 (target in a lucent zone). The lab's count, none of 40 objects in targets, says both are safe; it should be re-checked on these two by eye.

**E. Model the chest-wall corner of CC and the pectoral edge of MLO as edges.**
*Reason:* §2.4.
*Form:* as the lab plans (§7.2 iii): the structure, found in the image, not a band of fixed width.
*Aimed at:* w13 CC (a false woman), w02 MLO, w31 CC prior. *Must not lose:* w07 MLO (7 mm from the border), w07 CC, w09 CC, w03 CC.

**F. Use stable benign calcifications as landmarks between exams.**
*Reason:* §2.6. *Form:* part of the lab's item §7.2 ii (registration from anatomy): large bodies present in both exams fix the local alignment before any group is called old. *Aimed at:* w34 CC lesion. *Status:* not tested.

Order of worth, by the errors each bears on: A (two missed targets, and the margin of w09), C (five false regions, one false woman), E (one false woman), D (the highest false score), B (two missed targets, more delicate), F (one case).

## 4. What became of the findings and proposals of `REVIEW_S_1.md`

Starting from the corrected positions in `REVIEW_S_1_reply1.md`.

| Round-1 finding or proposal | What the lab did in round 2 | State now |
|---|---|---|
| §2.1, A: build calcification objects; single benign bodies as one object | Objects built (K1, K2, K4). Benign forms measured (K5), not installed except in the new-body rule | **Half done.** The test case named in the reply, the rim of w34, is still answered, at 3.09 (§2.5, change D) |
| §2.2, B: compare objects between exams; stability reassures by form; single new body | Object comparison built (K9, K11); new body built, answers w18 only; "grown" measured and not adopted (K10) | **Built, with the fault the reply warned of**: "present before" is still read as "unchanged" (w09 CC). Stability by form not built (§2.1, change A) |
| §2.3 and §2.7, C: replace the size-class shift | δ replaced by the body (K3) | **Done** |
| §2.3: "answers near the edge are almost never on calcium" | — | **Withdrawn by the predecessor; not revived.** §2.4 concerns two structures, not a band |
| G: name the places where non-lesions live | K14 built for field, mask, folds; pectoral edge and chest-wall corner not built | **Partly done.** w13 CC is a false woman for it (§2.4, change E) |
| §2.4, D: pair like with like; a pair never raises a benign form | One-to-one pairing built (K11); likeness measured, not installed (K12) | **Measured and declined with a reason I accept.** "Never raises a benign form" has no handle yet (change D gives one). "Narrower band" **withdrawn, not revived** |
| §2.5, F: reject lines only on the signs of a vessel or rods | K17 measured, not adopted | **Open.** My measurement confirms that member and group statistics fail; the vessel as an object remains (§2.2, change C) |
| §2.6, E: a test at the scale of the cluster, steered by the other view | K13 built outside the operator, not installed | **Measured, not installed** (change B) |
| §2.8 and reply §1: w34 CC (1765,1645) is the lesion; list it beside w28 CC | The report names it as "the lesion's own CC group" and gives the cause | **Accepted as fact, still removed and counted false** (§2.6, change F) |
| §2.8: no design on w28 CC; w03 MLO unseeable | Respected | **Done** |
| §2.9: nipple frame wrong on three images | K7 | **Done** |
| "Coarse is not benign in this dataset" | No size rule was introduced | **Respected**; it is also why calibre fails as a vessel sign (§2.2) |

## 5. What I tested that failed, and what I corrected

- **Amount of calcium at levels 4 and 8.** At the levels I specified the sum is mostly tissue texture (calcium-free discs: median 84 at level 4, against 0.01 at level 20). Level 20 was added after that check failed.
- **Local pairing by correlation.** The paired prior disc was the wrong object in three of eight figures. I use only the registration-free maximum over the search zone.
- **Not rescued by the amount test:** w01 MLO, w34 CC lesion, w09 MLO.
- **Rod and vessel signs.** None of eight signs separates (§2.2). The half-height object rule as I wrote it floods on weak seeds (w15 MLO became one object of 29.8 mm²) and had to be amended; the line map could not be thresholded to keep vessel walls and drop tissue.
- **My reading of calibre in w23 CC** was too high by eye; the measurement gives about 0.5 mm.
- **Literature.** "Rods often ≥ 1 mm" is the 4th-edition figure and wrong for the 5th; "sternalis in a few per cent" is wrong for mammography (0.01–0.02 %). Neither is used. No source was found for: growth of a single particle as "increase"; progression of arterial calcification as a reading rule; the order of suspicion by form; the second-look habit between views; registration on benign landmarks; skin folds or pectoral fibres as mimics of calcifications. These are marked [F] above or left out.

## 6. Files

- Figures: `reviews/S_fig/r2/cases/` (53 places, `index.csv`), `reviews/S_fig/r2/prior/` (30 prior answers, `index.csv`), `reviews/S_fig/r2/amount/`, `reviews/S_fig/r2/rod/`.
- Results: `reviews/S_results/r2_lit.md`, `r2_amount.md` (+ `r2_amount_S1..S4.csv`), `r2_rod.md` (+ CSVs), `r2_paint_tables.md` (+ `r2_paint_T1..T5` CSVs), `r2_cases.json`, `r2_figs_README.md`.
- Scripts: `reviews/S_scripts/r2_*.py`.
