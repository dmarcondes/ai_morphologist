# Review M (mathematics), round 2

Reviewer M, external. Written on 2026-11-22 from the code (`operators/final/`), the notes (`work/STATE.md`), the logs (`work/r2/`), the organiser's run (`organiser_runs/round_2/`), the previous round's reviews and replies, and then the report (`reports/FINAL_REPORT.md`). I did not open the sealed test, any outside copy of the data, or the other reviewers' reviews of this round. My scripts, tables and picture sheets are in `reviews/M2/` (list in §14).

Counts are always in the order of `PROBLEM.md`: target regions missed / false regions / women with a region undiagnosed / women without one diagnosed.

## 0. What this review rests on, and the verdict

**What I checked.**

- The organiser's run and the lab's final run are the same run: all 152 images give the same 78 regions with the same centroids and scores and the same 1306 calcification answers, and the errors agree woman by woman, 5 / 14 / 0 / 2 (false women w12 and w13) [`reviews/M2/number_check.md` §1].
- Three independent re-runs of the final operator from the lab's front-end cache reproduce 5 / 14 / 0 / 2 with no difference in any region [`pair_stage.md`, `group_anatomy.md`, `time_rule.md`].
- 166 numbers of the report were compared with the logs: 152 agree, 10 differ, 4 have no source (§8 below).
- I looked at all 19 region errors and at four further places, each as a sheet with the recent image, the prior at the mapped place and the other view [`reviews/M2/crops_index.md`, `reviews/M2/fig/`].
- The measurements below were computed by helper agents under my specification, each to a file; I checked each against the lab's logs or by a second computation, and say where I could not.

**Verdict.**

1. *Is the theory correct?* Mostly. The propositions are true under their hypotheses, with four exceptions that matter: Proposition 10(a) is not the test the code runs (§1.2); Proposition 7′(b) describes a quantity, the edge width, that the operator does not use and that the data contradict (§5); Proposition 9 does not bound what it is used to bound (the lab says so and measures it); and the remark after Proposition 12 ("f ≤ 0.45") is false, though its conclusion holds in the data (§3).
2. *Is the model a model of what is sought?* Of the calcification, far better than in round 1: the body and the object are real gains, and w18 is now found for the right reason. Of the suspicious *change*, no. M8′ defines the target in time as "more new objects than lost ones, or a new body of 1 mm²". The three lesions that the time rules remove were all present before and are larger now. The model has no word for that, and the lab's reason for leaving it out ("the size of a body is not stable") holds for the centre of the distribution and not for its tail, where these cases lie (§1.1).
3. *Is it a model of what the target is confused with?* No more than in round 1. Of the 14 false regions, by my reading of the pictures (§11), 6 lie along a calcified vessel or duct (w12 three times, w23 twice, w28), 2 on the pectoral edge or the chest-wall corner (w02, w13), 3 are groups of weak marks on texture, one of them around a single real calcification (w09 CC, w23 CC (1987,1229), w17), 1 is a single rim calcification counted as four objects (w34), and 2 are real calcium outside an outline (w14, w25). M7 has no statement for a vessel, for an edge that is not skin, or for an object seen as fragments. The lab says this itself (§5.2, §7.2 of the report). What I add is the measurement that the front end and the pair step only exchange these regions for one another (§4, §6).
4. *Is the operator what follows from the model?* The front end and the object stage, largely yes. The decisions that fix the count do not follow: the switch between two time rules at NFA_reg = 1, the rate Q_NEW, the three allowances E = ½, the radius R = 20 mm, and the level G₀ = 3. The lab classes all of these honestly as J or E. The result of this is that four of the nineteen women with a target are found at margins of 0.13 to 0.42, each margin resting on one of these constants (§2, §3, §7).

The findings follow, the most important first. "Most important" is judged by the error the problem ranks first, women with a suspicious region left undiagnosed: it is 0 now, and findings 1, 2, 3 and 7 are about why it is not safely 0.

## 1. Time: "it was there" is used as "it has not changed"

### 1.1 The three lesions removed by the time rules were present and have grown; the model cannot say so

**What happens.** The time rules dismiss seven recent groups [`group_anatomy.md` table (b)]. Three of them are the lesion:

| group | rule | what the prior shows at its place (my reading and the numbers) |
|---|---|---|
| w09 CC (900,194), target | registered rule, UNCHANGED: 4 members, all old, P_e = 7·10⁻⁵ | One member is 0.083 mm² before and 1.294 mm² now (×15.5); its score goes from 3.0 to 10.5. On the sheet the growth is plain: a faint dot before, a dense body of about 2 × 1 mm now [`fig/extra_w09_growth.png`]. |
| w08 CC (2806,1210), target | frame rule `old` (the pair is at NFA_reg 1.5) | The prior has two small round bodies (0.3–0.4 mm, total body area 0.21 mm²) about 14 mm from the place the nipple frame gives; the recent image has a conglomerate of about 1.2 mm with two satellites (0.97 mm²) [`fig/extra_w08_CC.png`, `m_w08_prior.py`]. If they are the same lesion, it was present and is several times larger. I cannot prove they are the same. |
| w34 CC (1767,1648), the CC view of the lesion, outside the outline | frame rule `old` (NFA_reg 1.2) | One body before, three now (0.45 → 1.14 mm² in total) [`fig/extra_w34_lesionCC.png`]. Reviewer S said in round 1 that this one should not be designed against, and its dismissal happens to remove a region the count would call false. |

Woman w09 is found only by her MLO region at 0.23, and woman w08 by her MLO region at 2.79. So the first error kind is protected here by the other view, not by the time rule.

**Why the model cannot remove it.** M8′ says: "A target is a group that shows more new objects than lost ones, or a body of 1 mm² or more with no trace before." A lesion that keeps its number of objects and grows is, by this sentence, not a target. The rule built on it is then correct in dismissing w09 CC. The error is in the model, not in the test.

The lab considered growth and set it aside: "the size of a body is not stable between two exams (spread of ln area ratio 0.60) … 'this body has grown' cannot be tested" (§2.7), and "the reversed comparison fires on 5 of 34 bodies" (§6 K10). I measured the same quantity on the final cache, for objects matched one to one between registered exams, away from target regions [`time_rule.md` Part B]:

| ln(area recent / area prior), both with a body | n | median | quartiles | 5–95 % | growth ≥ ×3 | ≥ ×5 | ≥ ×10 |
|---|---|---|---|---|---|---|---|
| forward (recent objects and their prior trace) | 77 | 0.00 | −0.27, 0.11 | −2.07, 0.60 | 3 | 1 | 1 |
| reversed (prior objects and their recent trace) | 77 | 0.01 | −0.17, 0.13 | −1.31, 1.01 | 4 | 0 | 0 |

The spread is real at the scale of a factor 2 to 3. It does not reach a factor 10. The grown member of w09 CC has ln ratio 2.74. One forward pair of 77 grows as much (w33 MLO, ×19.7, matched at 1.9 mm, near the limit of the matching), and at NFA_reg ≤ 0.01 none of 48. The two reversed pairs that "shrink" as much are both in w38 and are small pieces matched to the large body that contains them, which is a matching artefact, not a change of size. So a threshold at "grown by a factor 3" fires on about one unchanged body in twenty, which is what the lab found and rejected, and a threshold in the tail fires on about one in eighty (90 % interval 0.07 %–6 % for 1 of 77).

The score cannot carry this. The change of score of the same w09 member, 7.5, is exceeded by 19 of 107 forward pairs. In w08 CC the scores *fell* while the lesion grew (largest member score 12.0 in the prior group, 3.4 in the recent one): the body score measures the sharpness of a border, and a conglomerate has a less sharp border than a dot. The frame rule `old` tests "the scores have not increased" with SD_S = 3.9, so it cannot see growth of this kind at all.

**Limits of this evidence.** It is one target, and I measured the tail after seeing the error. Reviewer P showed in round 1 that a benign body can double (w38); a factor 2 is inside the measured spread, so a tail test would not answer it, but the benign growth rate at a factor 10 rests on 77 pairs from 21 women. For w34 CC the change (×2.5 in total area, one body to three) is not outside the benign range by area; only the count of bodies changed, and that the rule already uses.

**What I would do.**

1. Add to M8′ what the pictures show: an unchanged calcification keeps its area up to a factor whose law F is measured on matched objects away from targets; a target may be an old group one of whose members has grown beyond F.
2. Derive the test from it. For each old member matched one to one to a prior object with a body, the p-value is the rank of its ln area ratio in the forward distribution of the design material; Bonferroni over the members of the group; the group is *unchanged* only if P_e ≤ α and no member is beyond the level. With the present material the level cannot be set below about 1/78, which is the level of the existing α = 0.01, so no new constant is needed.
3. State the prediction before running it: in women without targets the rule should restore no group, and on the present data it restores exactly w09 CC (of the four registered dismissals, the other three contain no member that grew: in w25 CC the two members with a body on both sides go from 0.22 to 0.02 mm² and from 0.05 to 0.06 mm², and in w38 every ln ratio is negative). The count would be 4 / 14 / 0 / 2 with w09's margin rising from 0.23 to at least 1.26 (the group's score alone). I did not run this; it is arithmetic on `time_rule.md` A.3 and should be run by the lab.
4. For the unregistered pairs there is no remedy in the present rules. See 1.3.

### 1.2 The registered rule as coded is not the test of Proposition 10, and one false woman is avoided by the difference

**The proposition.** P_e is the tail of a Poisson-binomial count of members that fall on a prior trace, and "the one-to-one matching can only lower n_old".

**The code** (`temporal.matched`). A member is also old when its place lies inside the extent of a prior body, with no one-to-one constraint. One prior body can then make several members old, and each is counted as an independent coincidence.

**Measured** [`time_rule.md` A.1–A.5; all 29 lines of `k9_log_X1d.txt` reproduced to the printed digits]:

| dismissed group | members | distinct prior traces behind them | P_e as coded | P_e with each prior trace counted once |
|---|---|---|---|---|
| w09 CC (900,194) | 4 | 3 | 7.1·10⁻⁵ | 3.0·10⁻³ |
| w25 CC (2100,1234) | 5 | 5 | 3.6·10⁻⁴ | 3.6·10⁻⁴ |
| w38 CC (1855,2885) | 3 | 1 (a body of 4.48 mm²) | 2.1·10⁻³ | 0.34 |
| w38 MLO (2302,2666) | 3 | 1 (a body of 4.41 mm²) | 8.7·10⁻⁴ | 0.26 |

(I checked the last column by hand: 0.0021^(1/3) = 0.128 per member, and 1 − (1 − 0.128)³ = 0.34.)

Under the null of Proposition 10(a), three members within 1 mm of one another that all fall inside one body of radius 1.2 mm are one event, not three. With the count the proposition allows, the two groups of w38 are not dismissed; w38 CC then answers at 0.36 alone, and more with its MLO partner. w38 has no target. So the count "2 women without a region diagnosed" is 3 under the rule as proved.

The dismissal of w38 is right; the lab's notes and reviewer P describe the object, a ring calcification that is one body in one exam and three pieces in the other. The reason given for it is not valid. What makes the coincidence rare is the *size* of the prior body: a trace of any kind within 2 mm is common where traces are dense (p ≈ 0.13 here), a body of 4 mm² under the group is not.

**Three further points on the same rule.**

- *The second condition is idle.* Every dismissed group has n_new = 0, so P_c = 1; every kept group has P_c ≤ 0.41. Any threshold between 0.41 and 1 gives the same run. The rule that acts is "all members old and none new". The report's sentence "an even-odds decision, not a test" describes a condition that never decides.
- *The proof of (a) needs another argument.* The discs of radius RES + r_i around members 1 mm apart overlap, so the events are not independent. For the case that occurs (all k members matched to distinct traces) the product bound still holds, by the disjoint-occurrence (BK) inequality for Poisson processes. For n_old < k the Poisson-binomial tail is smaller than what that inequality gives, and is not proved to be a bound. No decision of the run depends on this.
- *The density λ includes the group's own traces* (6 of the 7 local traces of w09 CC are its own). This only raises P_e (by up to a factor 14), so it is conservative; without it two more groups pass P_e ≤ 0.01, both targets of w25 with new members, and no decision changes.

**What I would do.** Count prior objects, not members: the statistic is the number of distinct prior objects matched. Treat "several members inside one prior body" as the object question it is (one body is not three, the clause the lab already wrote for the new-body rule), and give that event the probability of a prior body of at least that size at that place, from the density of bodies by size class. Remove the P_c condition or state the rule as it acts.

### 1.3 Two rules behind a switch that a third of the pairs sit on

**The facts, all from the lab's own logs.**

- 34 of 76 pairs register at NFA_reg ≤ 1; the other 42 use the frame rules of round 1, which the previous round showed to be unable to see change and which the report now says "are not sensitive to change".
- At the level used, 9.1 % of pairs of different women register. The lab's notes record that w08 MLO is registered wrongly at NFA 0.74 with two landmarks (`work/STATE.md` l. 681).
- 14 of 76 images changed their registration state between two calibrations of the tail shape (`work/STATE.md` l. 520).
- For w08 CC the two rules give opposite answers: registered (NFA 0.60 under one calibration), the group is new, n_old = 0; unregistered (NFA 1.5 under the next), `old` dismisses it. The report calls this a knife edge and lists six settings under which the target returns.

**Judgement.** This is a free choice with a discontinuity in it, and the target w08 CC is lost on the wrong side of it. The lab names the remedy in §7.2 (a graded test; registration from anatomy) and did not build it. I agree with both and add one derivation: the probability that a dismissal is wrong is at most P_e plus the probability that the registration is a chance one, and the second term is measured (the foreign-pair rate at the pair's NFA). A single test with that sum as its level replaces the switch at ε = 1 and the separate constant EPS_NEW = 0.01. Where the sum cannot be made small, the honest answer is that the prior carries no information and the group stands on its single-image score. For the present run that means the frame rules `never` row of the lab's own table (4 / 15 / 0 / 3): the target w08 CC back at 4.23, w30 a third false woman at 0.14, and the lesion's CC view of w34 at 3.63 in place of the rim arc. That is a worse count and a rule that can be defended. The T₀ run of §6 shows the same switch from the other side: with T₀ = 4.5 the pair of w08 CC registers (NFA 0.84) and the target is found at 4.21; with T₀ = 5 it is at NFA 11 and lost again.

## 2. The single new body: the answer for w18 is decided by the size of the design sample

**What happens.** The rule answers w18 CC and MLO at 0.13. The body is about 4 mm across, 8 and 9 mm², the most conspicuous object of the 38 women; its place in the prior is empty in both views and the pairs register at NFA 1.3·10⁻⁴ and 2.2·10⁻⁸ [`fig/extra_w18.png`]. The score is −log₁₀(n·Q_NEW/(E_NEW/2)) with n = 8 bodies tested in the image and Q_NEW = 1.5/65.

**What does not follow.**

- The score does not depend on the body. A body of 1.0 mm² at NFA_reg 0.009 and this one get the same score. Proposition 11 is true and says nothing about which body is new.
- Q_NEW is one event in 64. Its 90 % interval moves w18 from 1.59 to −0.36 (the lab's own figure). The score has a ceiling of 1.03 at n = 1 whatever the image shows. With n > 10 bodies tested, no body of the image can be answered: a woman with many benign calcifications and one large new one is missed by construction.
- The rate mixes three causes that the model could separate: the registration is wrong at that place (bounded by NFA_reg); the detection missed a body that was there (which should fall with the body's score and size: in the lab's table the reversed "gone" rate is 7 of 37 under 0.3 mm² and 0 of 21 above 3 mm² at NFA ≤ 0.01, `work/r2/k10_new_x1.txt`); and a benign body truly appeared or went (the one event of the 64, w10 CC prior, a painted body of 2.1 mm² with S = 19, looks like this third kind).

**What I would do.** Say that with 64 bodies nothing below about 1/64 can be claimed, so the rule cannot give a margin, and w18 will stay at the threshold until there is more design material. Within that limit: order the n tested bodies by size and spend the allowance on the largest first (a weighted Bonferroni, weights fixed before the run), so that the largest new body of an image is not penalised for the small ones beside it; and make the miss term a function of the body's own score, from the measured law of score change between exams. Report w18's score under both. On the sealed set, expect women of this kind to be found or missed by n.

## 3. Two views: the step is not a test, it couples unlike things, and its null is not the confusion

**Measured on the final operator** [`pair_stage.md`].

| run | count | regions on priors |
|---|---|---|
| final | 5 / 14 / 0 / 2 | 30 |
| pair step off | 7 / 10 / 1 (w31) / 2 | 25 |
| many-to-one (round-1 form) | 5 / 16 / 0 / 2 | 32 |

- The step finds the two regions of w31 (0.42, and with them the woman) and creates 4 of the 14 false regions (w12 MLO, w23 CC, w23 MLO, w34 CC at 3.09) and 5 regions on priors, 3 of them with no paint in either disc.
- *Every* candidate pair passes: 32 of 32 own pairs and 321 of 321 pairs formed with another woman's view. The remark "since f ≤ 0.45 every pair … passes" is wrong on f (it reaches 0.48 in own pairs and 0.61 in exchanged ones) and right on the outcome. The step is "two groups, each at NFA ≤ 1, within 20 mm of nipple distance", and the one-to-one assignment decides which.
- Under the null of Proposition 12, simulated by pairing each CC with the MLO of the 37 other women, the step creates 0.04 to 0.06 pair-only regions per exam. The allowance E_PAIR = ½ is ten times that; the proposition holds with room.
- The own exams create more than the exchange: 0.16 against 0.04 outside targets on recent exams of women with regions (2 of 37 shifts reach it), 0.26 against 0.05 on their priors (0 of 37). So the pair-only regions outside targets are not chance pairs. They are real structures seen in both views: a vessel (w12), a rim calcification (w34), old calcium.

**Judgement.** Proposition 12 is correct and beside the point, as in round 1: the null is independence of chance groups, and what the step is confused by is not chance. A vessel projects into both views exactly as a lesion does. M9 gives the step no way to tell them apart, because it asks only for nipple distance.

**Two cases from the pictures.**

- w23 MLO (2616,951) is a chain of dense rods along a duct or vessel (six members, each with a body, largest score 16.7). Its partner is w23 CC (1987,1229): ten members of which nine are marks with negative score and none has a body, on texture. The CC image has a chain of the same kind at (2466,1165), at nipple distance 37.1 mm against 15.8 mm for the MLO chain, 1.3 mm outside the band [`fig/err_w23_*.png`; distances recomputed from the dumped pair inputs]. Whether or not those two chains are the same structure, the pair that was formed joins a group of bodies to a group of marks.
- w34 CC (2069,1566) is one rim arc, counted as four objects at the lowest level; its single score, 0.59, is 0.01 below the answer level after the allowance. It is lifted to 3.09 by the lesion in MLO (four members, each with a body).

**What I would do.** The lab measured likeness on total area (K12: 5 / 11 / 0 / 2, three false regions removed and nothing true) and did not install it because a real pair fails the likeness one time in two on six design pairs. I think the refusal was right as an act of discipline and wrong as a conclusion: a statistic that fails half the true pairs is the wrong statistic, not evidence that likeness cannot be used. The composition table of §4 suggests a coarser one that the model already contains: whether the group has members with a body. I would measure, on the design side and the exchange null, the rule "a pair lifts a group only if both groups have a member with a body, or neither has". I have not run it. From `group_anatomy.md` it would refuse the w23 pair (six bodies against none) and the w12 pair (one against none), keep w31 (three bodies in each view), and not refuse the w34 pair (one body in the arc, four in the lesion). If nothing else moved, that is 5 / 11 / 0 / 2, the count of K12, by a statement the model already makes. It is a rule suggested by four pairs seen after their errors, so it needs the exchange null and the priors before it is believed.

## 4. Objects and groups: one calcification is still several objects, and the confusions are not in M7

### 4.1 M5′ does not hold between exams, between views, or for rims

M5′ says one calcification is one object. Three kinds of counter-example carry errors:

- *Between exams.* The ring of w38 is one body of 4.5 mm² in the prior and three objects in the recent image (§1.2). The lab's own remark, "which contour is the sharpest changes with the exposure", is the cause.
- *Between views.* The target of w01 is one lobulated body of about 2.3 mm² in MLO (missed: one object is not a group) and four or more objects in CC (found at 2.07) [`fig/err_w01_MLO_1447_2738.png`].
- *Rims.* The arc of w34 CC is four members of a group. The report says of w38 that eggshells "are not unified".

M7 then counts objects, so the count k ≥ 3 is a count of fragments in some groups and of lesions in others.

**What I would do.** The lab has the right tool and stopped one step short: the *extent* (the outermost contour that is itself a body) unifies a ring split in five. For the rule of §1.2 and for the new-body rule it should be the unit on both sides of every comparison between exams. For the arc of w34, where no outer contour closes, the model needs a statement about fragments that share a level line at a lower level; this is the pedestal the report mentions. I would measure how many of the k = 3 and k = 4 groups at the lowest levels are joined by one component of {J ≥ t} at a level between the fragments' half heights and the ground.

### 4.2 The composition of a group does not separate the false regions from the targets (a hypothesis of mine that failed)

From the pictures I expected that the false regions on texture and edges (w13 CC, w02 MLO, w09 CC, w17 MLO, w23 CC (1987,1229), w12 MLO) would be groups of weak marks with nothing a reader sees, and the targets groups with at least one calcification answered on its own. Measured on the 48 answered recent groups [`group_anatomy.md`]:

| members with own score ≥ ln 7 | 0 | 1 | 2 | ≥ 3 |
|---|---|---|---|---|
| target regions | 2 | 6 | 5 | 21 |
| false regions | 4 | 6 | 0 | 4 |

Requiring one such member gives 7 / 10 / 2 / 1: the targets w08 MLO and w11 CC are made only of marks with negative score (four of four and five of six of them on paint), and these two women would be missed. The hypothesis is refuted as a rule. What the table does show is that ten of the fourteen false regions are found at the lowest level (s = −3) against 14 of 34 targets, and that the four false regions with three or more strong members are all real, painted calcium outside an outline (w14 MLO, w23 CC (2466,1165), w23 MLO, w25 MLO).

### 4.3 Edges and vessels

- *Edges.* w13 CC (3089,56) at 2.05 is nine marks at the chest-wall corner of the image, where I see striated tissue and no object [`fig/err_w13_CC_3089_56.png`]; it makes w13 a false woman at a score above the best region of four women with targets. w02 MLO (225,481) is seven marks along the dark band beside the pectoral edge. M7 says "away from the breast edge", and the operator's zone keeps 6 mm from the skin line only. The lab lists "pectoral edge as a line, chest-wall corner" as not built. I would build exactly that, from M1: the field border on the chest side and the pectoral line are edges of the zone, with the same margin, and the local null of a disc is computed on the part of the disc inside the zone (it already is for the skin side). A zone with its own density is not the remedy, and the lab is right about that: it measured marks to be half as dense under the pectoral muscle (0.56), so a zone null there would make these groups more significant, not less. The remedy is the edge.
- *Vessels.* The three regions of w12 lie on one calcified vessel that I can follow for several centimetres, with two parallel walls [`fig/err_w12_*.png`]; w12 is the other false woman. The lab's line statistic (K17) could not separate the w23 chain from the target of w15 MLO, and I accept that: a single line of calcifications is also what a duct filled by a lesion looks like. Two things were not tried and follow from what a vessel is: the pair of parallel lines one vessel width apart, and the continuation of the line beyond the disc (a vessel goes on for centimetres, a lesion does not). For the second, the local null already holds the idea, in two dimensions: with R = 20 mm a line of points across the disc D(c, R) is diluted over its area. A third null, the points of D(c, R) uniform on the strip of width 2 mm around their principal axis when they are themselves aligned, gives P = (r/R)^(k−1) in place of (r/R)^(2(k−1)). I would measure it on w12, w23 and w15 before believing it.

### 4.4 R = 20 mm

It stays J, as the reply to the rebuttal accepted, and the report gives what my predecessor asked for (the groups with m = k: 8 of the 46, 6 in targets; `k21_R_x1.txt` gives 6 in its list and 8 in its summary line, which should be made one number). Its sensitivity is the steepest of the table on the final operator: R = 15 gives 10 / 6 / 2 / 2, R = 30 gives 5 / 18 / 0 / 3. The pair correlation the lab measured (1.45 at 10–15 mm, 1.25 at 20–25 mm) says tissue marks are clustered at every range, so neither null of Proposition 8 is true of tissue. The bound holds in gross only because the allowance is loose: 14 false regions on the 76 recent images, 0.18 per image and part of them real calcium, against 0.75 allowed (three allowances of ¼ per image).

## 5. The body: the model names the edge width, the operator tests the gradient, and the data side with the operator

**The model.** M3′: the border of a calcification has the width of the point spread "whatever the size of the set", and "tissue bumps have borders as wide as themselves". Proposition 7′(b) derives the edge width e = h/G* = s√(2π), independent of size.

**The operator.** It tests G*, the largest mean gradient along a level line, for rarity among the chains of the image. The column `e` is written (`body.py:436`) and read by no decision.

**Measured** [`body_stat.md`, on the design material: priors and the recent images of women without targets].

| | on paint | off paint |
|---|---|---|
| bodies, e in px: quartiles | 1.88 / 2.60 / 3.13 (n = 276) | 1.25 / 2.13 / 2.91 (n = 439) |
| all chains with G* ≥ 3, e in px: quartiles (50 images) | 2.33 / 2.91 / 3.42 (n = 277) | 0.82 / 1.56 / 2.51 (n = 40 214) |

| equivalent diameter | AUC of −e, paint over no paint | AUC of G* |
|---|---|---|
| all bodies | 0.39 | 0.77 |
| < 8 px | 0.38 | 0.64 |
| 8–16 px | 0.65 | 0.88 |
| 16–24 px | 0.62 | 0.70 |
| ≥ 24 px | 0.67 | 0.84 |
| all chains | 0.25 | 0.96 |

- Painted calcifications have *wider* edges than what is not painted, over all bodies and over all chains. The edge width of painted bodies grows with their size (Spearman 0.34), against (b).
- In the size classes my predecessor asked for (8–24 px), e points the way the model says, weakly (0.62–0.65). Below 8 px, which is half the painted bodies and four fifths of the others, the sharpest ring is among the first rings of the chain and e is not a border width at all.
- What separates is G*, and mostly through the height h (AUC of h over all chains 0.92).

**Judgement.** The operator is a sound one: a calcification has, on some level line, a gradient that is rare among the level lines of the image. That is a statement about contrast per pixel, not about the point spread, and it is what M3′ should say. As written, M3′ is contradicted by the lab's own column. "Off paint" is not "tissue" (the lab reads most off-paint bodies as calcium), so these AUCs understate what G* does and do not rescue e: unpainted calcium should have narrow edges too.

**The existence null.** S_G assumes an exponential tail of G* − G₀, the kind of hypothesis that failed for the grains, and the report checks it "in gross" on 16 images (0.9 bodies per image off paint). I find, with the image's own N and b and no fallback or floor in use on any of the 152 images:

| | chains with S_G ≥ 0 per image | accepted bodies per image | bound |
|---|---|---|---|
| the 30 images without paint | 3.73 ± 0.66 | 2.70 ± 0.44 | 1 |
| the 16 images of the four women without paint (the lab's set) | 1.88 ± 0.50 | 1.69 ± 0.47 | 1 |
| design material, off paint (114 images) | 5.09 ± 0.40 | 3.85 ± 0.27 | 1 |

The pooled tail is exp(−t) to t = 3 and then heavier: 1.6 times at 4, 6 times at 7, 48 times at 10. I do not conclude that the bound is broken, because the excess may be unpainted calcium: with the lab's reading (0.68 to 0.91 of off-paint bodies are calcium) the tissue bodies come to 0.25–0.9 per image without paint. I conclude that the hypothesis cannot be checked on this material, that the lab's 0.9 and my 1.69 on the same 16 images count different things and should be reconciled, and that the body is by the lab's own reading a detector of calcium, not of tissue-rare events, so its level is not the level the proposition states. G₀ = 3 is J and not swept; moving it to 2.5 or 3.5 changes the sign of S_G for 122 and 169 off-paint chains of the design material, three times what sampling alone gives under an exact exponential (40 and 55 by simulation). The effect on the count was not run by the lab or by me.

**What I would do.** Rewrite M3′ and Proposition 7′(b) for what is tested. Keep e as a measured quantity and report it, as now. Sweep G₀ on the final operator. For the null, do what was done for the grains in round 2 only if a tissue sample can be had (bodies read as tissue); otherwise say that the level is nominal.

## 6. Front end: its sensitivities are those of another operator, and T^× exchanged half of the false regions

- **Provenance of §3 of the report.** W_SE, G₁, H₀, H₁, the lengths, T₀, the skin margin and the mask window were moved only on a copy of the round-1 operator (base 4 / 15 / 0 / 3). The final operator has a different score (shrunk b, pooled tail, T^×), bodies in place of coarse grains, and a different mask; its mask constants, the seed level, the ring and angles of T^×, G₀, the landmark levels, and the group radii and thresholds (only k ≥ 3 was moved) were never swept [`number_check.md` §3]. The table marks the rows "(r1)" and is honest about it. The consequence is that the largest sensitivity of round 1 (the size B of the top-hat) is unknown for the operator that will be run on the sealed set. For H₀ the report says "within ±1" and only ±0.5 was run, where H₀ = 2.0 changes the count (3 / 14 / 0 / 2).
- **T₀.** Measured on the final operator; see the table at the end of this section.
- **T^× (K15).** Proposition 5′ is correct for thin straight fibres crossing at more than 30°. The hypothesis that motivated it, that texture answers are crossings, was withdrawn in the round-1 reply and is again not supported: of the 7 crossings the lab had labelled by eye, 3 keep their score and 2 fall below the answer level (the report's "most keep their score" is 3 of 7). The adoption rule was met on 50 tissue and 14 calcium answers (19 removed against 1; one-sided Fisher p = 0.024; the calcium rate has a 90 % interval up to 0.30). What it did to the regions [`work/r2/k24_rules.txt`]: 7 false regions left and 7 entered, 5 / 13 → 5 / 14, with w13 CC entering at 2.05 as a new false woman, both regions of w12 returning, and the w23 pair appearing. A change that removes 38 % of the fine tissue answers and leaves the number of false regions where it was shows where the false regions are made: in the group stage, from whatever weak marks the front end leaves. I would not have adopted it, and said so in the reply; having been adopted by a rule written before the run, it should stay, and the lesson should be drawn that the front end is no longer where the errors are.

**T₀ on the final operator** [`reviews/M2/t0_final.md`]. The round-1 sensitivity does not apply to a score with a pooled tail, so I had the final operator re-run from the lab's cache at T₀ = 4.5 and 5 with the tables b₀, τ and G re-estimated by copies of the lab's own scripts. Nothing else was changed. At T₀ = 4 the copies reproduce the lab's tables, its calibration file and its run exactly.

| T₀ | count | regions on priors | fine tissue objects per image at S ≥ ln 7 (bound 0.86) |
|---|---|---|---|
| 4 (the lab's) | 5 / 14 / 0 / 2 | 30 | 0.37 ± 0.10 |
| 4.5 | 4 / 11 / 0 / 2 | 27 | 0.42 ± 0.10 |
| 5 | 5 / 13 / 0 / 3 (w32 at 0.07) | 26 | 0.42 ± 0.10 |

- *What holds.* The calibration of Proposition 6′ holds at all three values, and with an exponential tail and the same shrunk b it would not (1.39, 1.95, 1.97 per image). The pooled tail does what it was built for. No woman with a target is lost at either value.
- *What moves.* The score of an answered object without a body moves by ±0.6 (5–95 %) and by at most 1.2. Region scores move by up to 1.4 and 2.5: w13 CC (3089,56) is 2.05, 2.07 and 0.60 at the three values; the false region w34 CC (2069,1566) at 3.09 is absent at 4.5, where another one at (2881,1642) answers at 3.14, and is back at 5. Nine and eleven regions enter or leave.
- *The one target that moves* is w08 CC: found at T₀ = 4.5 with 4.21, missed at 4 and at 5. The registration NFA of that pair is 1.47, 0.84 and 11.4 at the three values, against the switch at 1. The object scores set the landmarks, the landmarks set the registration, and the registration chooses the time rule (§1.3).
- *Limits.* T₀ below 4 needs the front end recomputed (the cache carries the second-fibre correction and bodies only for grains with W ≥ 4), and at T₀ = 6 the lab's estimator has no value for a scoring cell; neither was run. At 4.5 and 5 the lab's table writer stops on a coarse cell that cannot be estimated; the helper kept the T₀ = 4 value there and checked that those cells score nothing.

So T₀ is a point in an interval over which the level of the grain test is stable and the count is not: 4 to 5 targets missed, 11 to 14 false regions, 2 to 3 false women, by a constant the model calls indifferent. The count moves through the marginal groups and the registration switch, not through the tail.

## 7. The decision: four women at the threshold, and scores that calibration moves by more than their margins

**The facts** [`work/r2/k19_score_F.txt`, `k24_rules.txt`, report §3–§4].

- Best region of the women with targets, lowest first: w18 0.13, w09 0.23, w03 0.32, w31 0.42; then w01 2.07. Women without targets: w13 2.05, w12 0.63.
- A threshold of 0.2 loses w18; 0.5 loses w03, w18 and w31 (w09 stays "diagnosed" only by a false region at 0.90).
- Each of the four margins rests on one constant classed J or E: w18 on Q_NEW and E_NEW (§2); w31 on the pair step (§3); w09 on the time rule having removed her CC region (§1); w03 on E_SINGLE.
- The three recalibrations of round 2 (K6, K21, K15) moved 5, 9 and 17 regions. The report says these were regions "of score below 1.5". They were not: ten of the 26 moved by K21 and K15 score 1.5 or more, among them the target w08 CC at 2.12 (lost) and w13 CC at 2.05 (entered) [`number_check.md` D1].
- The allowances E = ½ are the round-1 convention. Reviewer E's request for a rule from design material was not met, and the report says so.

**Judgement.** A score in this operator is known to about ±1, perhaps ±2, under changes of calibration that the model regards as indifferent: the three recalibrations above, and T₀ moved along its plateau with the tables re-estimated (§6: region scores move by up to 2.5, a third false woman enters at T₀ = 5, a target returns at 4.5). Four of nineteen women with a target lie within 0.5 of the threshold. "0 women missed" is therefore a draw, not a property, and the prediction for the sealed set (0, with an interval up to 4.4 of 30) is centred too low: with a fifth of the women within the calibration noise of the threshold I would expect one to three of thirty. The same holds on the other side: w13 at 2.05 is not a marginal false woman.

**What I would do.** There is no derivation of E from the model, and I do not ask for one. I ask for the uncertainty of the score to be carried: for each region, the range of its final score over the leave-one-woman-out tables and over the indifferent choices (trim, T₀ on its plateau, G₀), printed beside the score; and for the sealed-set prediction to be made from that range, not from the binomial interval of a count of 0. The fine-detail statistic U₁ of K13, which ranks 26 of 34 found targets first in their band and w01 MLO second, is the one unused measurement that bears on the three marginal women found through one view; it deserves a derivation as a second, independent test of a region in the partner view's band.

## 8. The report against its files

166 claims checked, 152 confirmed [`number_check.md`]. Those that change a statement:

- §0 and §6 K15: "regions of score below 1.5" (see §7 above).
- §5.1, w08 CC: "single-image score 4.23" is the final score with its pair; the single-image score is 1.62.
- §5.1, w09 CC: the prior trace of the grown member has score 3.0 on the final cache, not 4.6, and its prior area 0.08 mm² has no source in the logs (my recomputation gives 0.083).
- §3: "six rows score better" leaves out TOL_T = 20 (5 / 13 / 0 / 2), the frame rules `always` (5 / 13 / 0 / 2) and the round-1 nipple (4 / 14 / 0 / 2).
- §3: H₀ "within ±1" (±0.5 run; 2.0 changes the count).
- §2.5: "most [crossings] keep their score": 3 of 7.
- §2.12: "f ≤ 0.45": up to 0.48.
- §4.5: the count under the 16-row trim, 4 / 14 / 0 / 2, has no source; the run times quoted are from four processes at a time, not one.
- §2.10: "the matching is one to one in both exams" is not true of the extent clause (§1.2).

None of these is in the lab's favour by more than a word, and the four error counts and every stage of §4.2 are confirmed.

## 9. Proposition by proposition

| | verdict |
|---|---|
| 1–5 | Correct; unchanged from round 1. |
| 5′ | Correct under its hypotheses (thin, straight, crossing angle ≥ 30°, nothing else within 6 px). The measured cases mostly fall outside them. |
| 6 | Correct. The relative standard error 1.44/√N of the median of an exponential is right. |
| 6′ | Correct given one tail G per cell. It is an estimate, and the lab checks it on material that did not enter it (0.37 per image against 0.86): the right way to hold such a bound. It also holds with T₀ moved to 4.5 and 5 and the tables re-estimated (0.42, §6). |
| 7′ | (a) correct. (b) correct as mathematics for sets larger than a few s; not what is tested, and contradicted for e by the data (§5). The existence test rests on an exponential tail that cannot be checked on this material. |
| 7 | Correct. |
| 8 | Correct for the first pass under uniform nulls; the lab states that it does not cover the later passes. Tissue marks are not uniform at any range (§4.4). |
| 9 | Correct for a fixed displacement. N_T does not bound the continuum of displacements; the lab says so and measures the rate (9.1 % at NFA ≤ 1). I accept the measurement in place of the proof. |
| 10 | (a) holds for distinct prior traces, by the BK inequality and not by independence; the code's extent clause is outside it (§1.2). (b) is exchangeability and correct; the condition built on it never decides. |
| 10′ | Correct and correctly modest. |
| 11 | Correct; the constant in it decides (§2). |
| 12 | Correct; the null is not the confusion (§3). The remark on f is wrong. |
| 13 | Correct as a bound on an expected count. Outside targets, 65 of 69 promoted members on recent images are off paint (the lab's figure), which is what "at most one background object per group" allows when most groups promote one or two. |

## 10. Steps, constants and free choices that do not follow

In the order of the operator. (J) and (E) are the lab's own classes where it gives one.

1. The mask constants of the final operator (window 5 px, hole 1 mm², saturation level, clipped set 5 mm): not swept on any operator.
2. B (disc of 5 px), G₁, H₀, H₁, the lengths 8/15/30: (J) or (E), sensitivities from the round-1 operator only.
3. T₀ = 4: (E) "start of the plateau"; b(5)/b(4) = 0.91 and b(6)/b(4) = 1.37 in `k21_front_x1.txt` against "within 8 %" in the report. On the final operator, T₀ = 4.5 gives 4 / 11 / 0 / 2 and T₀ = 5 gives 5 / 13 / 0 / 3 (§6).
4. The ring 4–6 px, 24 directions, and the angles 60° and 30° of T^×: not swept.
5. The seed level W ≥ 4 of the chains and G₀ = 3: not swept; G₀ moves the body decision of a few chains per image (§5).
6. The exponential tail of S_G, with a fallback b = 0.5 and floor 0.25 that no image of the 152 reaches (dead code on this data; on the sealed set unknown).
7. The seventh family and the level ln 7: a count, accepted.
8. Group radii 1–8 mm and levels −3…12: only k ≥ 3 moved. R = 20 mm (J), the steepest constant. D_ZONE = 6 mm from the skin only (§4.3). SUP = 15 mm and CLEAR = 10 mm (J).
9. EPS_GROUP = 1: the switch between two time rules (§1.3). EPS_NEW = 0.01. The three landmark levels and the hard core 2·RES.
10. The extent clause of the matching (§1.2). The threshold ½ on P_c (idle).
11. The frame rules on 42 of 76 pairs with TOL_T = 15 mm, RHO = 1 mm, SD_S = 3.9, z = 1.645: round-1 constants; the lab's second estimate of SD_S (11.9) would silence the increase test.
12. A_NEW = 1 mm², FAC = 3, the 15 mm of "like body", Q_NEW = 1.5/65 (§2).
13. TOL_V = 20 mm (measured on targets); the pair criterion without likeness (§3).
14. E_SINGLE = E_PAIR = E_NEW = ½ (§7).
15. Rules that came from single errors, as the report lists them in §7.3: the one-to-one clause after three targets were dismissed; EXTENT = 1; the frame rules only where unregistered. I add: the adoption of "unregistered" over "never" (4 / 14 at that stage against 4 / 15) was a choice between two counts.

## 11. The errors one by one

"Removable" means: by a statement that could be added to the model and tested on design material, in my judgement.

**Missed targets.**

| target | what I see | where the model is weak | removable |
|---|---|---|---|
| w01 MLO | One bright lobulated body, 2.3 mm², two weak answers on it. Nothing like it at the prior's mapped place. CC view found at 2.07 with four objects. | One object is not a group (M7), and the pair does not register (NFA 21), so the new-body rule is never asked. | Only with a registration that does not need landmarks (the lab's §7.2), or a transfer from the other view. |
| w03 MLO | One bright speck, answered, and a painted soft blob inside a round mass. No speck in the registered prior. | A lone new speck below 1 mm² has no rule. | Not on this material: the false-new rate of small bodies is 20–30 %. |
| w08 CC | A conglomerate with two satellites, clearly visible. | §1.1, §1.3. | Yes, by the frame rules `never` or a graded test; at a price in false regions. |
| w09 CC | A group whose largest member is 15 times its prior area. | §1.1. | Yes. |
| w11 MLO | Six to eight faint specks, one weak answer. CC found at 4.36. | The specks are below the mark level; the fine-detail statistic ranks the place third of 55. | Perhaps, by the transfer statistic; not by the grain. |

**False regions.**

| region (score) | what I see | where the model is weak | removable |
|---|---|---|---|
| w12 CC (1332,2607) 0.63, w12 CC (3320,2846) 0.13, w12 MLO (2566,2646) 0.63 | One calcified vessel with two walls, present in the prior. | No vessel in M7. In CC the pair registers and the members are mostly called new (2 old of 5, 2 old of 3). | Not shown. §4.3. |
| w13 CC (3089,56) 2.05 | Nine weak marks at the chest-wall corner; nothing visible. | The chest side is not an edge of the zone. | Yes. §4.3. |
| w02 MLO (225,481) 0.66 | Seven weak marks along the band beside the pectoral edge. | The pectoral line is not an edge. | Yes. |
| w23 CC (2466,1165) 0.88, w23 MLO (2616,951) 1.35 | Chains of dense rods along a duct or vessel, painted. | Real calcium in a benign arrangement; no form in the model. | No (K17 measured). |
| w23 CC (1987,1229) 1.35 | Ten scattered weak marks on texture. | Exists only through its pair with the MLO chain. | Yes, by likeness. §3. |
| w34 CC (2069,1566) 3.09 | One rim arc, in all four images by reviewer S's reading. | One object counted as four; lifted by the pair; the pair is unregistered, so "it was there" is not asked. | Partly. §4.1, §3. |
| w09 CC (1812,1464) 0.90 | Weak marks where fibres converge. | Texture is clustered; the nulls are uniform. | No. |
| w17 MLO (1501,1854) 0.18 | One dense calcification and six weak marks. | The same. | No. |
| w14 MLO (2759,1058) 0.63 | Four real punctate calcifications, painted. | Unregistered; the frame mapping is visibly wrong. | Only with registration. |
| w28 CC (2184,128) 0.65 | A line of specks along a duct to the chest wall, faintly present before. | 3 old of 12 members: weak objects are not found again in the prior. | No. |
| w25 MLO (2599,1100) 1.25 | A second answer inside a target 31 mm long. | The region is a disc; the evaluation counts one answer per target. | Not a fault of the model. |

## 12. What became of the findings of the previous round's Reviewer M

I start from the corrected positions of `REVIEW_M_1_reply1.md`.

| finding of round 1 (as corrected in the reply) | what the lab did | where it stands |
|---|---|---|
| 1. Time: the rules do not follow from M8 and fail on old calcium; the nipple frame is off by up to 24 mm under rotation; register with a rotation about the nipple; report forward and reversed comparisons with intervals; take the null of benign change from non-target calcium. | Nipple by prominence (K7). Registration with rotation, a-contrario, false rate measured on foreign pairs (K8). A test on objects with a level (K9). Forward and reversed rates measured before the rule. | Met in method. Open in substance: fewer than half the pairs register, the round-1 rules remain on the others, and the rule tests presence, not change (§1). The rule as coded departs from its proposition (§1.2). |
| 2. A calcification wider than the top-hat is counted by its fragments (w18 flips; w09 CC). | The body, the extent, one object per calcification (K1, K2, K4). | Met for w18, which is one object in each view and found for the right reason. Not met for rims and across exams and views (§4.1). w09 CC is still missed, now for the reason of §1.1. |
| 3. Crossings: Proposition 5 defines the confusion. In the reply: texture false regions are not crossings; "I would not object to dropping K15". | Built T^× (K15) and adopted it by a rule written before the run. | The proposition is corrected and right. The stage exchanged seven false regions for seven (§6). |
| 4. Two views: the null is not the confusion; the stage is worth one false region. | One-to-one pairs (K11); likeness measured and not installed (K12); transfer measured (K13). | The null is unchanged. The stage is now worth two targets (one woman) and four false regions (§3). |
| 5. The grain null: the exponential is false; shrink b; estimate one pooled tail from the priors. | Both adopted as proposed (Propositions 6 and 6′), calibrated on material that did not enter the estimate. | Met. This is the best-held bound of the report. The same hypothesis was then reintroduced for the body without the same check (§5). |
| 6. The score does not order what it ranks; the allowance is a free operating point. | Scores and margins tabulated (K19); allowance unchanged. | Reported, not resolved (§7). |
| 7. The size-class shift δ. | Withdrawn; coarse grains are seeds of bodies (K3). | Met. The AUC of the edge width by size class, which the reply asked for, was not reported; I give it in §5, and it does not support M3′. |
| R not derivable; keep it J with the list of m = k groups. | Done (K21). | Met, with a count to reconcile (6 or 8). |
| T₀: a point in a plateau. | Kept at 4, classed E. Not moved on the final operator. | Measured here (§6): the level of the grain test is stable from 4 to 5, the count is not (4–5 / 11–14 / 0 / 2–3). |
| K13: count every band, and bands opened by non-targets. | Done; the transfer answers nothing at the allowance. | Met; the statistic U₁ is unused (§7). |

## 13. What I did not check

- The front end was not recomputed by my helpers; everything is downstream of the lab's cache `work/r2/gr_x1`, which reproduces the final run exactly. For that reason T₀ below 4 was not run, and T₀ = 6 could not be built with the lab's estimator (§6).
- I did not run the rules I propose in §1.1, §1.3, §3 and §4.3. Each is stated with the prediction it should meet.
- The identity of the prior dots of w08 CC with the recent lesion, and of the two rod chains of w23, rests on my eye.
- The reading of bodies off paint as calcium is the lab's; I did not repeat it.
- I did not read `reports/literature.md`.

## 14. Files

All in `reviews/M2/`.

| file | content |
|---|---|
| `crops_index.md`, `fig/err_*.png` (19), `fig/extra_*.png` (4), `crops2.py` | picture sheets of every region error and of w09, w34, w08, w18 |
| `m_w08_prior.py` | the prior of w08 CC at the frame place and at the rejected registration's place |
| `time_rule.md`, `tr_*.py`, `tr_A.txt`, `tr_B.txt` | the registered rule reproduced; λ, shared partners, distances; size change of matched objects |
| `pair_stage.md`, `pair_dump.py`, `pair_null*.py`, `partA_compare.py`, `r2_run_M2.py`, `run_partA.sh` | the pair step off and many-to-one; the exchange null; the factor f |
| `group_anatomy.md`, `ga_run.py`, `ga_tab.py` | composition of every answered and dismissed group |
| `body_stat.md`, `bs_*.py` | the tail of the sharpness; G₀; the edge width |
| `number_check.md`, `cmp_organiser.py`, `derived_checks.py`, `ast_compare.py` | the organiser's run against the lab's; 166 report numbers against the logs |
| `t0_final.md`, `t0_*.py`, `t0_*.sh` | T₀ = 4.5 and 5 on the final operator with its tables re-estimated |
