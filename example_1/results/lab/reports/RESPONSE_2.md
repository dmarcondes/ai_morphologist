# Response to the referees, round 2

Lab director, 22 November 2026. One rebuttal to `REVIEW_M_2.md` (mathematics), `REVIEW_E_2.md` (evidence), `REVIEW_P_2.md` (the Proposer) and `REVIEW_S_2.md` (the Specialist), and to the organiser's run in `organiser_runs/round_2/`.

Notation: a / b / c / d = target regions missed / false regions / women with targets missed / women without targets answered, on the 38 women. The delivered operator gives 5 / 14 / 0 / 2 in the organiser's run, as in the report. "Design material" keeps its meaning: prior images, women without targets, and paint outside target regions; and pairs of exams of different women (exchange).

No operator and no report text was changed for this response. The commitments of §5 are numbered L1–L20 (round 1 used K1–K24). Each will be built and measured in the next round and reported whether adopted or not.

## 0. Where I stand

**E found no rule broken, and the referees found the report wrong in more places than I had found myself.** By E's count, 21 of 152 numerical claims differ from their file, are not in the file cited, or cite none; by M's, 10 of 166 differ and 4 have no source. I accept almost all of what the four reviews say. The four reviews, written without sight of each other, meet at five places, and I take each as established:

1. **Time: the operator asks whether something was there before, never how much.** All four say it (M §1.1, E §6, P §1.1, S §2.1). The operator answers w09's lesion on the prior at 1.82 and withdraws it on the recent CC image, where it has grown. I had written "cause named, remedy not found" because one body's contour is not stable. Three referees measured what I did not: the amount of calcium at the place is stable where nothing changed (P: spread 0.20–0.26; S: reversed null 95th percentile −0.06) and moves at w09 CC and w08 CC. I looked at the object; the reader looks at the place.
2. **One calcification is still several objects** in a rim (w34 CC, counted as four), between exams (w38), and a conglomerate is one object where it should be several (w01 MLO). M5′ is false in these three forms (M §4.1, E §5d, P §1.3, S §2.3, §2.5).
3. **Two things that live in the image are not in the model**: the edge of the muscle and of the field (w13, w02), and the carrier, a vessel or strand, under the marks (w12, w23, w28). M, P and S each tried to measure the carrier this round and failed, as I had. The object stands unbuilt.
4. **"0 women missed" is not a prediction.** Four women are found by less than 0.5 (w18 0.13, w09 0.23, w03 0.32, w31 0.42), two of them by rules entered after reading those women, and my bootstrap cannot produce a missed woman. E computes a probability of at least one missed woman in 30 of 0.22 to 0.375; M expects one to three. I accept that at least one should be expected.
5. **Several constants are choices presented as estimates, and the sensitivities of the front end were measured on the wrong operator** (M §6, §10; E §3, §4).

**Three statements of the report are false in substance, beyond single numbers**, and I withdraw them:
- "K14: one margin at the field border as at the skin line" (§2.1, §6). The margin at the field border is one structuring element. The committed margin was not built, and I reported it as built (E §2).
- "Matching is one to one in both exams" (§2.10). The extent clause of `temporal.matched` is not one to one, so the code is not the rule that Proposition 10(a) proves, and w38 is dismissed for a reason that is not proved (M §1.2).
- "The recalibrations moved regions of score below 1.5" (§0, §4.2, §6). Ten of the 26 regions moved by K21 and K15 score 1.5 or more, among them a true region at 2.12 and the false woman w13 at 2.05.

**What changes in the model** (the operator follows in §5):
- M8′ becomes: a place is unchanged when each calcification has its counterpart, counted once, *and the place holds no more calcium than before*. Presence before is not reassurance.
- M5′ is extended to the three forms where it failed: fragments on one pedestal around a lucent centre are one calcification; fragments inside the extent of one prior body are one object for the comparison in time; a body much flatter than a solid body of its width is an aggregate of several.
- M3′ is restated as what the operator reads, the rarity of the gradient on a level line. The edge width, which no decision reads and the data contradict, leaves the statement.
- A new statement for the carrier, and the muscle as an edge of the field.

**How I will decide adoption** changes too, after P §2.3 and E §1. In round 2 several steps were tested as hard gates against "loses nothing and finds something on the 38 women". That test is a selection on the targets. From now on a step is installed when its statement was written first, its null is measured and holds on design material, and its direction is argued from the images. The count on the 38 women is reported and does not decide (L18).

## 1. Checks made for this response

`work/scripts/resp2_checks.py` → `work/r3/resp2_checks.txt` reads the lab's own records; nothing was run on the images.

1. **w19 CC (992,3320)**, the painted calcification at the array border that K14's entry required to be "kept or explained" (E §2). It is answered at 22.1–22.4 in every run of stage A, and has no answer within 19 px from run B1 on, to the final operator. So it was lost when the body was installed, not by a margin and not by the later re-gridding. I did not notice, and the report does not say it.
2. **The four sharp dense bodies of E §5c** (w03 MLO prior (1968,958), w26 MLO prior (1871,1766), w35 CC prior (2584,3199), w35 MLO prior (3483,3043)). At stage A each has a grain within 2 to 7 px, with a score of −2.8 to −6.3. From B1 on, the nearest row is 38 to 142 px away. So they do produce a grain; its length-contrast score is very low, and the row disappears with the body test. E's finding stands (four evident bodies of M3′ without an answer); the diagnosis moves from the grain to the body (§4, point 3).
3. **`k21_R_x1.txt`**: the list holds 11 groups with m = k: 8 are answers, 6 of them in target regions. The summary line's second "8" is a printing error of the script; the report's "8 of the 46, 6 in targets" is the list.
4. **w36** has no line in the logs of the time rules (`k9_log_X1d.txt`, `k9_frame_X1d.txt`); her best recent region is −0.29 (§4, point 4).
5. **w08 CC**: single-image score 1.62, dismissed by `old` (`k9_frame_X1d.txt`, line 1). The 4.23 is its score with its pair when it is not dismissed.
6. **w10** (`k24_rules.txt`): still false after K14 (0.25), removed by K6, back with K21 (0.16), removed again by K15. E's account is the record.

## 2. Errors of the report, corrected

Each line is accepted. The corrected value is the referee's unless a lab file is named. The text of the report is corrected in the next round (L20).

| where | the report says | correct |
|---|---|---|
| §0, §4.2, §6 | recalibrations moved 5, 9, 17 regions "of score below 1.5" | 5, 9, 17 are all regions moved; below 1.5: 5, 4, 12 (E); ten of the 26 moved by K21 and K15 score ≥ 1.5 (M) |
| §0 | w10 gone "for reasons stated in advance (a fold and the clipped border)" | w10 left with the front-end turnover (K6, K21, K15), as w13 came in (`k24_rules.txt`) |
| §0 | rules "were designed on material that holds no region target" | four adopted steps were drawn from target errors: K10 (w18), the one-to-one clause (w03, w15, w17), frame rules only where unregistered (w08 CC, w09 CC), EXTENT = 1. §7.3 says so; §0 must |
| §2.1, §6 K14 | 2 mm plus one element "at the field border as at the skin line" | one element at the field border (`detect.py` l. 173, edge padding); the committed margin was not built |
| §1.2 | "20 target groups reach a time rule" | no source; the log shows 16 reaching the registered rule |
| §1.2, §2.9, §3, §6 | RES 2 mm "estimated": σ 0.83, 95 % (painted) in one place, σ 0.84, 0.94 quantile (all answers) in another | 2.0 was set at 20:00 and the fit made at 00:12; the fit follows the registration's own tolerance (E: σ 0.64 / 0.84 / 1.18 for 1.5 / 2 / 3 mm). RES is a prior value checked afterwards: class J until L4 |
| §2.5 | "most crossings keep their score" | 3 of 7 |
| §2.9, §3 | "shifts 1.6–18 mm, rotations to 15° (w14 CC)" | not in `k9_measure_b2.txt`; the search was capped at 15 mm and 20°, so the bound censors its own evidence. T_MAX, A_MAX: class J until L4 |
| §2.10 | "matching is one to one in both exams" | false for the extent clause (M §1.2) |
| §2.11 | "on the final cache 0 of 37" false new | 2 of 37 under the rule as built; 0 of 35 without the two ring pieces of w18 |
| §2.11 | Q_NEW = 1.5/65 | counted as the installed rule counts (ring pieces tested, not new): 1.5/67, w18 at 0.15; clause (iii) was drawn from w18's own rings |
| §2.12 | "f ≤ 0.45" | up to 0.48 on own pairs, 0.61 on exchanged pairs; no file was cited. Every candidate pair passes (32 of 32; 321 of 321 exchanged), so the step is an allowance, not a test |
| §3 | T₀ = 4 "start of the plateau"; "within 8 % to 6" | from the superseded cache; on the final cache there is no plateau (E §3). Class J until L14 |
| §3 | A_NEW (E), FAC (J: "twice the spread 0.60") | A_NEW is a pre-set bin edge (J). FAC's 70 pairs include 10 bodies in target regions; without them the spread is 0.385 (E); `k9_size.py` no longer runs |
| §3 | "six rows score better", each "one or two regions of score below 1.5" | nine rows: add TOL_T 20 and frame rules `always` (5 / 13 / 0 / 2), and the round-1 nipple (4 / 14 / 0 / 2). Three of them (EPS_GROUP 10, TOL_T 10, RHO 0.5) recover the target w08 CC at 4.23 |
| §3 | H₀ flat "within ±1" | only ±0.5 was run; H₀ = 2.0 gives 3 / 14 / 0 / 2 |
| §3 | front-end sensitivities | measured on a copy of the round-1 operator; they say nothing of the final one |
| §4.2 | w08 CC registration NFA "0.60 to 2.31" | from superseded caches; final 1.47 |
| §4.3 | prediction of missed women headed "0" | cannot produce a miss; see L17 |
| §4.4 | "finds fewer small strokes than round 1" (0.33 against 0.57) | unlike quantities (objects without promoted members against answers with them). Like with like, 0.57 → 0.57 at 0.3–0.5 mm (E §5a). My reading of answers away from paint predates the final operator |
| §4.5 | trim count 4 / 14 / 0 / 2; run times cited to `cmp_Fscratch_X1d.txt` | the count is only in `STATE.md`; the times are in `cmp_FINAL_X1d.txt` and were run four at a time. The organiser's figures stand: median 47.5 s, longest 85.3 s, 1319 MB |
| §5.1 | w08 CC "single-image score 4.23" | 1.62 single; 4.23 with its pair (§1, check 5) |
| §5.1 | w09 CC prior trace "score 4.6", prior area 0.08 mm² | score 3.0; the area has no source in the logs (M recomputes 0.083) |
| §5.2 | — | w28 CC belongs here: the row is in the prior, the pair registers at NFA 0.005, yet 8 of 12 members are called new (E §6) |
| §5.3 | strokes without a grain are "broad soft strokes or paint off the object" | wrong for four sharp bodies (§1, check 2) |
| §6 K14 | — | w19 CC (992,3320) lost at B1, unreported (§1, check 1) |
| §2.7 | 0.9 bodies per image off paint on 16 images | M counts 1.69 ± 0.47 accepted bodies on the same images and 2.70 ± 0.44 on the 30 images without paint, against a bound of 1. I cannot yet say what my 0.9 counted; one script will print both (L10). The level of the body test is nominal either way |
| (E §8, item 9) | "at most about ten specks" | the file implies about seven |

## 3. Answers, referee by referee

"L" refers to §5. "Accepted" means the finding is taken as a fact of the lab from now on.

### 3.1 Referee M

| finding or proposal | answer |
|---|---|
| §1.1 The three lesions removed in time were present and grew; M8′ cannot say "grown". Proposal: a growth law; rank of the ln area ratio in the forward design distribution | Accepted. M8′ is amended. I build M's member test and the amount at the place of P and S, and install by a rule stated now (L1) |
| §1.2 Code is not Proposition 10(a); with each trace counted once, P_e of w38 CC is 0.34 and she would be a third false woman at 0.36; P_c is idle; the proof needs BK | Accepted in full. The proved count is built; several members inside one prior body are treated by the model (one object), not by a loose count; P_c leaves the rule (L2) |
| §1.3 The switch at NFA_reg = 1: 9.1 % of foreign pairs register, w08 MLO registers wrongly at 0.74, 14 of 76 images changed state between calibrations. Proposal: one test at level P_e + chance of registration | Accepted (L3). I keep a comparison at the scale of the place where the members cannot be compared (L1), and say why in §4, point 6 |
| §2 New body: the score does not depend on the body; one event in 64 sets it; nothing answerable beyond n = 10. Proposal: weights by size, miss term by the body | Accepted (L6) |
| §3 Two views: every pair passes; the step makes 4 of 14 false regions and holds w31; f reaches 0.48 and 0.61. Proposal: a pair lifts only if both groups hold a body or neither | Accepted as fact; Proposition 12 is restated as it acts. The proposal is measured on exchange pairs and priors under a rule stated now (L13). I do not install it on its predicted count (5 / 11 / 0 / 2) |
| §4.1 M5′ fails between exams, between views, for rims. Proposal: extent as the unit; measure the pedestal | Accepted (L2, L8, L9) |
| §4.2 M's own failed hypothesis (a member with its own score ≥ ln 7: 7 / 10 / 2 / 1) | Taken as closing that route (§6) |
| §4.3 Edges: chest-side border and pectoral line as edges with the same margin; vessels: a pair of lines, a strip null | Edges: accepted, with E's distinction between the grain margin and the group zone (L11). Vessels: L12 |
| §4.4 R = 20 mm is the steepest constant; 6 against 8 | Accepted; the number is reconciled (§1, check 3). R stays J and is named in §0 of the report |
| §5 M3′ names an edge width that no decision reads and the data contradict (AUC 0.39); S_G's tail unchecked; G₀ unswept | Accepted (L10) |
| §6 Front-end sensitivities from the wrong operator; constants never swept; T₀ 4.5 with tables re-estimated gives 4 / 11 / 0 / 2 | Accepted (L14–L16). T₀ is not moved to 4.5 for that count (§6) |
| §7 Print each region's score with its range over leave-one-woman-out tables and indifferent choices; predict from the range; derive U₁ as a second test | Ranges and prediction: accepted (L17). U₁: declined, with evidence (§4, point 7) |
| §8 Report errors | All accepted (§2) |
| §10 Steps and constants that do not follow | Accepted; each is either estimated by a stated estimator or classed J (L14–L16) |

### 3.2 Referee E

| finding or proposal | answer |
|---|---|
| 1. "0 women missed" rests on rules settled on the women concerned and on margins below the operator's own turnover (s.d. 0.54); Q_NEW's counting decides w18; §0 overstates the protocol | Accepted, all four requests (L6, L17, L18). One qualification in §4, point 5 |
| 2. K14 not built as committed; w13 is this case; w19 CC lost; w10 misattributed; the merged margin gives 6 / 14 / 0 / 1 and removes painted calcium | Accepted. I agree the run must not be adopted on its count, and that the grain margin and the group zone are two things at a cut (L11). The loss of w19 is traced to the body (§1, check 1; L10) |
| 3. Constants: RES, T_MAX, A_MAX chosen first; FAC, A_NEW not what their sources give; T₀ not a plateau; TOL_T, ρ not re-fitted though committed; constants missing | Accepted. The round-1 commitment to fit TOL_T and ρ by a mixture was met for RES only; that is a commitment unmet, not reported as such (L4, L5, L14, L16) |
| 4. The reading under the sweep is wrong; front end never swept on the final operator: ±1 px of W_SE or H₁ = 1.0 misses two women; G₀ decides w01 MLO and w08 CC; w08 CC is a strong group, not a knife edge | Accepted, with one point of method contested (§4, point 1). w08 CC is a group of 1.62 alone and 4.23 with its pair, removed by a coarse rule: L1, L5 |
| 5a–b. Recall like with like; answers away from paint are mostly calcium (38 of 48) | Accepted with thanks: both are more favourable than my report and I had them wrong (L19) |
| 5c. Evident coarse bodies unanswered, four sharp ones without a row | Accepted; diagnosis corrected (§4, point 3; L10) |
| 5d. Rims fail K2 | Accepted (L8) |
| 6. Four additions to the errors (w28 CC, w09 CC, w34 CC, w11 MLO) | Accepted |
| 7. Late entries cannot be dated; FAC and `k10_new.py` touched target material; ledger not in the report | Accepted (L18) |
| 8. Numbers | Accepted (§2) |

### 3.3 Referee P

| finding or proposal | answer |
|---|---|
| §1.1, §2.2 Compare the place between exams: amount in a fixed window, number of strong pieces; no switch at NFA_reg = 1 | Accepted (L1, L3). The count of strong pieces is measured with its spread and reported; P shows it moves at a right dismissal too (w25 CC 2 → 3). P's point that a weak trace stands for a strong body is met by the amount: a trace that holds little calcium no longer makes a place unchanged. The trace level itself stays in the member-level rule and is tested in L3 |
| §1.2, §2.4 In 9 of 14 false regions at most one member passes by itself; marks on a carrier; do not promote a bead on a line | The fact is accepted. As a gate on the members it is closed by M §4.2. As a carrier it is L12 |
| §1.3, §2.1 The third dimension: an aggregate is flatter than a solid body of its width | Accepted as a statement of the model, to be measured on the operator's own bodies first, as P asks (L9) |
| §1.4, §2.5 The vessel at w12 is a tube, not a line; the thin-line construction fails | Accepted, and it spares me the thin line. The tube at its own scale is L12 |
| §1.5 What the two views conserve | Taken into L13: the likeness is measured on the amount, not on member areas |
| §2.3 One score from evidence by degrees, in place of gates tried one at a time | Accepted as the rule of adoption, with P's own limit made a condition (L18) |
| §3 Were round-1 proposals given a real trial | "Grown": no, accepted. K12: accepted that it was built late and on six pairs; the account of why it was not installed is contested (§4, point 2) |
| §4 Five routes closed by P's measurements | Accepted as closed (§6) |

### 3.4 Referee S

| finding or proposal | answer |
|---|---|
| §2.1, A. Before a dismissal, ask whether the prior holds as much calcium anywhere near; a veto, never an answer | Accepted, in S's form (the largest amount in the zone, no pairing), with the level set on design material, not S's k = 20 (L1) |
| §2.2, C. The vessel as an object from lumen and walls; no credit for "new" on it | Accepted as the object to build (L12). One inference corrected (§4, point 4) |
| §2.3 A conglomerate is several calcifications; the score counts objects and does not rank suspicion | Accepted. The four women found by the smallest scores carry the forms a reader calls first. L1, L6, L7, L9 and L12 each give one of those forms its evidence; I do not promise that they order suspicion |
| B. Lower the bar in the other view on a statistic that needs no separated objects | The fine-detail statistic is declined (§4, point 7). The lobes of a body under a found partner are taken with L9 |
| §2.4, E. The chest-wall corner and the pectoral edge as structures, not bands | Accepted (L11) |
| §2.5, D. A lucent-centred body is one object wherever it appears | Accepted (L8) |
| §2.6, F. Identity between exams from form and landmarks; w34 CC | Accepted (L4) |
| §2.7 Regions not to design against (w14 MLO, w28 CC, w34 CC lesion, w25 MLO, w03 MLO) | Respected (§6) |

## 4. What I contest, qualify or decline

**1. E §4: the front-end sweep of the final operator was run "with the tables left as delivered".** The tables b₀, τ and G are estimated from the grains of the front end. Changing W_SE, H₁ or T₀ and keeping the tables scores the new grains against the null of the old ones. The two referees' own runs show the size of this: at T₀ = 4.5, E finds 5 / 15 / 0 / 3 with the delivered tables, and M finds 4 / 11 / 0 / 2 with the tables re-estimated (`reviews/M2/t0_final.md`). So E's rows measure the constant and the mismatch together, and are an upper bound of the fragility. I do not contest the conclusion: my own round-1 sweep re-estimated the tables and was steep, the final operator has not been swept at all, and w03, w08 and w11 hang on W_SE and H₁ until shown otherwise. L15 and L16 run every row with its tables.

**2. P §3: K12 "was not installed because it found nothing", "and the result was better than the operator reported".** The reason written before and after the run is another (`STATE.md`, entries of 00:36 and 00:41): the bound came from six design pairs; of the 16 pairs of target groups only half pass it; a real pair that fails loses its whole lift; and one woman in 19 (w31) is found only by her pair. I estimated the cost at about 0.8 missed women in 30 for two or three false regions fewer. S accepts that reason. What I accept from P: K12 was built in the last hour because I had overlooked it, six pairs are not a measurement, and the acceptance clause "finds something" was a gate of the kind P describes. L13 redoes it. P's wider pattern is true of K12, K16, K17 and "grown". It is not true of K6, K21 and K15, which were adopted by rules on design material and found nothing (K15 exchanged seven false regions for seven).

**3. E §5c: "four sharp 2 mm bodies produce no grain at any octave".** They produce a grain (§1, check 2). Two things then fail, and both are mine to explain. The grain's score is −2.8 to −6.3: the length contrasts give a dense body of 2 mm almost nothing. And from the stage where coarse grains became seeds of bodies only, the body test refuses them, so no row is left. I do not know the cause. Two candidates are named in L10 with their tests: the scale of the body test is estimated from the image's own chains, and these are images rich in benign calcium; and w19's body touches the array border, where no ring closes.

**4. S §2.2: "I infer that the comparison with the prior is what keeps w36's vessel out".** The logs of the time rules hold no line for w36 (§1, check 4). Her vessel is answered on the prior CC image at 3.76 and stays below the allowance on the recent exam by its single-image score; her best recent region is −0.29. So nothing in the model keeps her vessel out. It is 0.29 below the threshold, and the same vessel passes it on the other exam. This makes S's point stronger than S put it.

**5. E §1: rules entered after reading the women concerned.** The facts are accepted and will be stated in §0 of the report for each of the four women. One qualification. What a target is can only be learned from the targets; the problem asks for "what is sought as the targets mark it". The single new body (w18) and the one-to-one count (w03) are statements about targets, and M now shows that the second did not go far enough. What must not come from the targets is a constant or a level. So the remedy is the one E asks for and no more: name the rule and the woman, count those women apart, and take every level from design material. Where a level did come from the woman it decides (Q_NEW's counting, clause (iii) from w18's rings), I say so and L6 replaces it.

**6. M §1.3: "where the level is not small, the prior carries no information".** For the members, yes. For the place, P and S show otherwise: a comparison at the scale of the cluster needs the place to a few millimetres, or only a zone, and not the members to one. S's statistic takes the largest amount anywhere in the zone and separates w08 CC on a pair that does not register. So I keep a comparison in time on unregistered pairs, at the scale of the place only (L1), and remove the member-level claim there by degrees (L3). Frame rules `never` (4 / 15 / 0 / 3) is reported beside it.

**7. M §7 and S, change B: the fine-detail statistic U₁ as a second test in the partner's band.** Declined, on three measurements. Mine (`work/r2/k13_transfer.txt`): on the priors, of 11 answers facing an empty band, 6 transfer and only 2 land on paint; on the recent images 2 of 18 transfer and none in a target region. P §4.2: the false group of w13 ranks first of 197 and the true group of w31 CC ranks 196th of 254. P §4.3: a profile shared along the nipple axis puts the true partner above its mirror in 9 or 10 of 19 lesions. A statistic that fires on one band in seven of unrelated women cannot be made a test by derivation. w11 MLO stays unreached. I do not call it out of reach: its rank is 3rd of 55 in its band, so something in the image tells it. L17 measures how many places of the design material look as it does.

**8. Predictions made by the referees for their own proposals** (M: the growth test restores exactly w09 CC, 4 / 14 / 0 / 2; S: the amount restores w09 CC and w08 CC; M: the pair condition gives 5 / 11 / 0 / 2; P: the line rule touches 0 of 39 targets). Each was computed on these 38 women, as each referee says. I record them as their predictions and adopt nothing on them.

## 5. Commitments for round 3

Common terms. Each step has an entry written before its run: the statement of the model, the statistic, where each constant comes from, the test on design material that decides adoption, and what I expect. A step is installed when that test holds. Its effect on the 38 women is then reported whatever it is. A step that removes a target region shows its statement about targets to be false there: it is revised from the image, the revision is declared with the women concerned, and they are counted apart. A commitment that cannot be built is reported with the evidence.

### Time

**L1. The amount at the place (M8″).** *Statement:* a place is unchanged when it holds no more calcium than before; more calcium is change whether it comes as new objects, as growth, or as fusion.
- *Statistic:* A = the sum, over the group's disc dilated by the position uncertainty, of the residue of an opening of the noise-equalised image by a disc of 3 mm, above a level κ. Δ = ln A now − ln of the largest A in the zone of the prior where the place can lie (S's form). The zone is RES where the pair registers and the frame tolerance where it does not. Δ is centred by the pair's own median over its matched places when it has three or more (P's exam whose contrast differs throughout).
- *Constants:* κ is the level below which the sum is tissue: the 0.99 quantile of the largest residue in discs of the design material that hold no object and no paint. The 3 mm is the largest calcification of the data (class J). No constant is taken from S's or P's tables.
- *Null and level:* the same comparison reversed (prior against recent) at every group place of the design material. A group is dismissed as unchanged, old or stable only if Δ is below the 0.95 quantile of that null.
- *Use:* it forbids a dismissal. It never creates an answer (S: benign calcium also increases).
- *Adoption:* the reversed null is calibrated on design pairs not used to set κ (false-veto rate within the binomial interval of 0.05). If it is not, M's member test is installed instead: the rank of the ln area ratio of each matched member in the forward design distribution, Bonferroni over the members. Both are measured and reported, with P's count of strong pieces and its spread.
- *Expected:* w09 CC and w08 CC return (the referees' in-sample measures), w09's margin goes from 0.23 to between 1.26 and 1.93 (M's and S's figures), and the dismissals of w38, w25 CC and w30 CC stand. If a right dismissal is vetoed it is reported as an error of M8″.

**L2. Each trace counted once; the extent as the unit; Proposition 10 for the rule as it acts.**
- `temporal.matched` assigns each prior object to at most one recent member, the extent clause included. P_e is computed on distinct prior objects.
- Recent members inside the extent of one prior body are one object for the comparison in time (M5′ between exams). A group left with fewer than three objects is one old calcification seen as several, and that is what the rule says of it.
- P_c, idle on every dismissal, leaves the rule. The proof is redone for the rule as coded, by a union bound, or by the BK inequality with its hypotheses checked. That λ counts the group's own traces is stated as conservative.
- *Expected:* I do not know whether w38 stays dismissed. Under the proved count alone M computes that she returns at 0.36. The unproved clause goes either way, and if she returns she is an error with a named cause.

**L3. One test in place of the switch at NFA_reg = 1.** The level of every member-level statement (old, new, the new body) is P_e + π, where π is the probability that a pair registering at that NFA is a chance registration, estimated from exchanged pairs as a monotone function of the NFA. It replaces ε = 1 and EPS_NEW. Where the level is not small, no member-level statement is made and only L1 speaks. *Test on design material:* the rate of members called new on prior-against-recent comparisons, by class of π, stays within the level. The cases w08 MLO (wrong registration at 0.74) and w34 CC (1.2) are reported.

**L4. Registration: bounds, residual, landmarks.**
- T_MAX and A_MAX from a search that does not censor: the bound is doubled until the largest shift and rotation among pairs registered at NFA ≤ 0.01 no longer change.
- RES at the 0.95 quantile of the matched component, with the registration's tolerance iterated to a fixed point.
- Local alignment on the nearest matched bodies (S, change F), measured by the residual of each matched body when it is left out, against the global alignment. Installed if that residual is smaller on design pairs. w34 CC, where the rim calcification is the landmark, is the reading case.
- Each value is installed as estimated.

**L5. TOL_T and ρ by the mixture of a matched and a chance component**, on the unregistered pairs of the design material, as committed in round 1 and not done. Installed as estimated, whatever E's rows say of 10 and 20 mm.

**L6. The new body.**
- The false-new rate becomes a function q of the body's size, estimated on design material in both directions, with w18's ring pieces counted as the rule counts them. A_NEW as a bin edge goes.
- Weighted Bonferroni by rank of size, largest first, with weights 1/(i(i + 1)) fixed now; they sum to one for any number of bodies, so a body remains answerable beyond n = 10. Why by size: q falls with size in my own table, and a large body with no trace is what M8′ names.
- w18 is reported under the old and the new score. I say plainly that 64 to 67 design bodies cannot give a margin, and I extend the count with the reversed comparisons.

**L7. New members as evidence by degree.** On registered pairs, the distribution of the share of new members in groups of the design material. If "all new" is rare there, it enters the group's score as a factor at its measured rate; if benign groups are as often new, it does not, and that is reported. No credit on a carrier (L12). This is the measurement behind S §2.3 for w31.

### Objects

**L8. One calcification, one object: pedestal and lucent centre.** For every group of three or four objects, whether one connected component of the level set at a lower level joins its members, and whether the joined set surrounds a lucent centre (the half-height statistic of K5 on the joined set, arcs included). Fragments joined around a lucent centre are one object, before groups and so before pairs.
- *Test on design material:* groups of the priors whose members are separate painted strokes must not be joined (false-join rate at most 0.05); the rims on prior images that S and S's predecessor named (w27 CC prior, w34 CC and MLO prior) are the positive cases.
- *Reported:* w34 CC (2069,1566), and w18 and w23 read by eye, as S asks.

**L9. Depth: solid body or aggregate.** *Statement:* a solid calcification is about as thick as it is wide, so its height over its surround grows with its width; an aggregate is as thick as its grains.
- First, P's measurement repeated on the operator's own bodies. The law of height given width is fitted on bodies of the design material only.
- A body below the law's 0.05 quantile for its width is an aggregate and counts in the group test as the number of solid grains its area and height imply. Lobes separated by a saddle are counted the same way under a found partner in the other view (S, change B).
- *Test on design material:* the regions it creates on the 76 priors and on women without targets stay within the allowance. P counts eleven flat large strokes outside targets on recent images, so I expect it to pass only together with L1 and L2, and I will report it either way.
- *Expected:* w01 MLO, if its body is as flat on the operator's support as on the drawing (0.57 against 1.3–2.0).

**L10. The body.**
- M3′ and Proposition 7′(b) are rewritten for what is read: the gradient on some level line is rare among the level lines of the image. The edge width leaves the statement. The claim that the body test meets confusion C4 is withdrawn until the soft mass answered at 3.21 in w13 MLO (2311,1292) is measured.
- One script prints, per image set, chains with S_G ≥ 0 and accepted bodies, on and off paint, to reconcile my 0.9 with M's 1.69 and 2.70. The report will call the level nominal.
- G₀ is swept on the final operator, and estimated by the estimator of L14 or classed J.
- The five bodies lost at B1 (§1, checks 1 and 2). Two causes are tested: the scale b_G of the image against the pooled scale, in images rich in calcium; and the body cut by the array border. The remedy follows the cause: a pooled, shrunk scale as K6 did for b; a test on the visible arc. Four of the five are on prior images, so they are design material; w19's is reported.
- The ten unanswered strokes of 1.5 mm or more are read one by one.

### Places

**L11. Edges: the muscle and the cut.**
- The pectoral muscle as an object found in the image: its edge in MLO, and the bright posterior band in CC where present. It is taken out of the field, with the grain margin measured from its edge.
- At a cut through the breast without muscle, the censoring of one element only. The 6 mm group zone was justified by skin calcium and does not apply to a cut (E §2).
- Every removed answer is listed with its paint status. *Test on design material:* the share of removed answers that lie on paint is below that of all answers, on priors and on women without targets.
- *Reported:* w13 CC, w02 MLO, w31 CC prior, w19 CC, and S's list not to lose (w07 MLO and CC, w09 CC, w03 CC).
- w13 is design material by the protocol and is also one of the two errors that weigh most. Her count is given apart, and the null comes from the other women.

**L12. The carrier.** *Statement:* a vessel is a tube 1 to 2 mm wide whose walls calcify; a duct or a strand is a thin bright line. Either continues beyond the marks on it. Marks on a carrier are the carrier's: no group, no credit for new.
- The tube at its own scale: the residue between openings of about 0.7 and 3 mm, followed along its length; and the pair of thin lines 0.6 to 2 mm apart (S, change C; P §2.5).
- For an aligned group, continuation: the line residue in the prolongation of the group's axis beyond its members on both sides, against prolongations at other orientations about the same group.
- A strip family for aligned groups, with its tests counted (M §4.3), installed only together with the continuation test: a line of marks without a carrier is a suspicious distribution, and with one it is a vessel.
- *Design material:* w12 (a woman without targets), the vessels of w36 and w23 on prior images, the false regions of w23 and w28 outside targets. *Test:* at most 0.05 of random 6 mm discs of the design material hold a carrier. P's thin line stood at 0.31, and three referees and I have failed here.
- *Expected:* the tube is found at w12 CC (1332,2607), not at w12 MLO; w12 stays a false woman. If the construction does not pass its test it is reported with its rates and not installed.

### Views

**L13. The pair step.** Proposition 12 is restated as it acts: an allowance for a partner in the band, since every candidate passes. Its balance is stated (off: 7 / 10 / 1 / 2). Three likenesses are measured on exchanged pairs and on prior pairs: M's (both groups hold a body, or neither), the amount of L1 between the views, and the bodies both views find. *Rule, stated now:* a likeness conditions the pair only if at least 0.9 of the design-same pairs pass and at most half of the exchanged pairs do, on at least 20 design-same pairs. With fewer it is not installed.

### Front end and constants

**L14. T₀ by an estimator.** The smallest threshold at which the exponential law of the excess is not rejected at 0.05 in any cell, on the final cache, with the tables re-estimated. Installed as estimated.

**L15. W_SE, H₁, H₀.**
- First the cause of the steepness, on the women concerned: which members of w03, w08 and w11 lose their score at one pixel of W_SE or at H₁ = 1.0, and why.
- Then the admissible interval of each from the detector: W_SE from the point spread measured on the sharpest edges and the tiling of sizes by the octaves; H₁ and H₀ from the dynamics of noise passed through the front end.
- If the installed value lies in the interval it stays, classed as such. If not, the derived value is installed with its tables. If no derivation holds they are J, named in §0 as the constants on which those three women depend.

**L16. Sensitivity on the final operator**, each row with its tables re-estimated, for every constant, the never-swept ones included (G₀, the ring of T^×, the seed level, the mask and dead-row constants, the landmark levels, the group radii). The constants missing from §3 are added (TB, RB, GRID, SMIN, the ring thickness, the 8 px paint exclusion). FAC is recomputed without bodies in target regions and `k9_size.py` repaired. RES, T_MAX, A_MAX, A_NEW, FAC and T₀ are J wherever L4, L6 and L14 do not estimate them.

### Decision and protocol

**L17. Scores with their ranges, and a prediction that can miss.**
- For every region: its score, and its range over the tables with its own woman left out, the trim variants, T₀ one step either way with its tables, and G₀ ± 0.5.
- §0 names, for each woman found by less than 0.5, what holds her and whether it was entered after reading her.
- The prediction of missed women on the 30 is computed from the perturbed margins and from the binomial on the in-sample count, both printed.
- For w11 MLO and w03 MLO: how many places of the design material score as they do on every statistic the lab holds. That count is the evidence for or against "out of reach".

**L18. Protocol.**
- Adoption by calibration, as stated at the head of this section. P's limit is a condition: factors are multiplied only where their independence under the null is measured on exchanged material; otherwise a weighted Bonferroni.
- Each entry is a file written before its run, carrying the output of `date` and the hash of the operator code. No entry is stamped from memory.
- The per-rule ledger (`k24_rules.txt`: the women named in each entry, the changes on all others) goes into §4.2. Steps with no measure outside the women that motivated them are named as such.
- No estimator reads material inside target regions. Columns on targets are printed apart, after the constants are entered.

**L19. The calcification goal.** Recall like with like, inside and outside target regions; the reading away from paint redone on the final operator.

**L20. The report.** Every correction of §2, and the three withdrawn statements of §0.

## 6. What I will not do

- **Move a constant to a value because it scores better.** Not G₀ = 3.5 (3 / 15 / 0 / 2), H₀ = 2.0 (3 / 14 / 0 / 2), T₀ = 4.5 (4 / 11 / 0 / 2), TOL_T = 10 or ρ = 0.5 (w08 CC back), EPS_GROUP = 10, or the field border padded as an edge (6 / 14 / 0 / 1). Each of these constants gets an estimator or stays J.
- **Install a rule chosen after seeing these regions.** Not P's "90 % of the marks on one line of 8 mm" (one of about 120, by P's account), not the track rule S declines, not K12 on its 5 / 11 / 0 / 2, not M's pair condition on its predicted count.
- **Take a level from a referee's in-sample table** (S's k = 20, P's spreads, M's quantiles). The statistics are theirs; the levels come from design material.
- **Require a member that passes by itself** (M: 7 / 10 / 2 / 1), or discard by size or calibre (S: coarse is not benign here, and calibre does not tell a rod).
- **Let the amount create an answer**, or let "new" count on a carrier.
- **Rebuild what is refuted**: the fine-detail transfer, a noise map by position, a profile shared between the views, matching a place by correlation, the vessel as a long thin line.
- **Design against** w28 CC, w14 MLO, w25 MLO, the lesion's own group of w34 CC, or w03 MLO.

## 7. Order of work, and files

Order: first the defects that make the report false (L2, L11, L16, L20) and the protocol (L18); then time (L1, L3–L6), where three missed regions and the thinnest margin lie; then objects (L8–L10); then the carrier (L12), the hardest and the least likely to succeed; views, T₀ and the front end (L13–L15); L7 after L1–L3 and L12; last the ranges and the prediction on the operator as it then stands (L17, L19).

- This response: `reports/RESPONSE_2.md`. Checks: `work/scripts/resp2_checks.py` → `work/r3/resp2_checks.txt`.
- Lab records cited: `work/STATE.md`; `work/r2/k9_frame_X1d.txt`, `k9_log_X1d.txt`, `k19_score_F.txt`, `k21_R_x1.txt`, `k24_rules.txt`, `k13_transfer.txt`, `cmp_FINAL_X1d.txt`, `out_*`.
- Referees' material cited: `reviews/M2/`, `reviews/E2_*`, `reviews/P2_*`, `reviews/S_results/r2_*`; the organiser's run `organiser_runs/round_2/`.
