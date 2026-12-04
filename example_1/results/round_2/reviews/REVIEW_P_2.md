# Review P, round 2 (the Proposer)

Reviewer P, 22 November 2026. Read in this order: `PROBLEM.md`; the images, the targets and the operator's output in `organiser_runs/round_2/`; then the lab's notes and `reports/FINAL_REPORT.md`; `reports/REVIEW_P_1.md`, the four replies to the rebuttal (corrected versions taken as the starting point) and `RESPONSE_1`. I have not read the other reviews of this round, and I have not checked proofs, numbers or rules.

Every figure and table cited is regenerated into `/tmp/p2` by `bash reviews/P2_figs.sh` (crops, tables; a few minutes) or `bash reviews/P2_figs.sh all` (the long measurements). Coordinates are (row, col) in the named image. A crop named `X.png` means `/tmp/p2/X.png`.

## 0. In short

- **The operator's errors on these 38 women are of four kinds, and the model lacks an object for each.** Two missed targets and one lost view are *places where one old body has gained companions*, dismissed by rules that ask whether something was there before and never how much. One missed target is *an aggregate of grains fused in projection*, counted as one object. Ten or eleven of the fourteen false regions are *marks on a carrier* (a vessel wall, a strand), and in nine of the fourteen, including every region of both false women, at most one member passes the grain threshold by itself. Two missed targets (w11 MLO, w03 MLO) I cannot reach with anything I found.
- **I found no single change that would make the operator much better.** I found two things that are in the images and not in the model (§1.1, §1.3), the first bearing on two of the five missed regions and one lost view, the second on one missed region and on the large bodies of the women answered by a thin margin (w09, w03). Each is partial evidence: about two benign spreads, or a separation of 0.8.
- **Five routes I thought promising are closed by my own measurements** (§4): a noise map by position, the fine-detail statistic, a profile shared between the views, automatic matching of a place in the prior, and the vessel built as a long thin line. The last one matters: it is what I would have proposed for the false women, and it does not work.
- **The previous Reviewer P's proposals: two were given a real trial, the others were not** (§3). The lab tested each remaining idea alone, as a hard gate, in minutes, against an acceptance test that a partial piece of evidence cannot pass. My boldest proposal that is not about an object is to stop doing that (§2.3).

## 1. What is in the images that the model does not contain, or has wrong

### 1.1 A suspicious place is an old body that has gained companions; the time rules compare presence, not amount

The time rules dismiss seven groups (report §2.10): four rightly, and three that are the same picture.

| place | then (prior) | now (recent) | rule that dismissed it |
|---|---|---|---|
| w34 CC (1766,1642), the lesion's CC view | one body at (1669,1688); the operator's own output there is one mark, score 11.7 | three answered marks, two of which pass the grain threshold by themselves; two painted strokes | `old`, because NFA_reg = 1.2 > 1 |
| w34 MLO (2173,1458), same lesion | one mark, 12.6, at (1803,1419) | four marks, all passing by themselves | none: registered, "k 4, old 0, new 4", kept and found |
| w08 CC (2801,1218), missed target | one body with a small satellite at (2630,1137), one painted stroke of 0.36 mm²; the operator answers four marks there, two of them promoted | three answered marks, one promoted; five painted strokes, 2.80 mm² | `old`, because NFA_reg = 1.5 > 1 |
| w09 CC (895,190), missed target | one lobulated body, small pieces and a haze at (1095,282); three strokes, 3.42 mm²; five answered marks, two promoted | an elongated body, small pieces and a dense two-lobed conglomerate where the haze was; four strokes, 5.00 mm²; four answered marks, two promoted | registered rule: "k 4, old 4, P_e 7·10⁻⁵, none new, none gone" |

Images: `/tmp/p2/time/w34_CC_1767.png`, `/tmp/p2/time/w08_CC_2801.png`, `/tmp/p2/time/w09_CC_888.png`, `/tmp/p2/mass/named_1.png`, `W_w08_CC_recent.png` and `W_w08_CC_prior.png`. Numbers: `then_now.txt` (`reviews/P2_then_now.py`); the lab's `work/r2/k9_log_X1d.txt`, `k9_frame_X1d.txt` and its record of the final run `work/r2/out_FINAL/` for the promoted members.

What the model has wrong, as I read it:

1. **The tolerance of "old" is the size of the cluster it judges.** A member is old if it lies in the extent of a prior body, or within RES plus a radius (2 to 2.7 mm) of a prior object with S ≥ −3. The groups in question have radius 1 to 1.4 mm. Inside a tight cluster, once anything was there, every member is old. P_e = 7·10⁻⁵ at w09 CC says the place was occupied. It does not say the four members were there.
2. **A weak trace stands for a strong body, and the operator's marks do not carry the change.** Any prior object with S ≥ −3 counts as a trace. At w08 CC the reader painted one stroke then and five now, and the operator answers four marks then (two of them promotions of the member rule) and three now. Counting answers, the place has lost one. The change is in how much calcium each piece holds, which no rule reads.
3. **The decision turns on a switch at NFA_reg = 1.** The same lesion with the same change is kept in w34 MLO (registered) and dismissed in w34 CC (NFA_reg 1.2). The lab says this itself and names the remedy it did not build.
4. **The lab concluded that no size of a body is stable between exams, and dropped "grown".** That is true of a body's contour (its own table: spread of the ln ratio 0.35 to 0.60, 90th percentile 0.9 to 1.8). It is not true of the amount of calcium in a fixed window at group scale. A white top-hat of ln(raw+1) by a disc, summed over a disc of fixed radius R at the matched place, has spread 0.26 / 0.21 / 0.20 and 90th percentile 0.56 / 0.52 / 0.34 at R = 2 / 3 / 4 mm, over the lab's own 70 matched bodies (`/tmp/p2/mass/RESULT.md`, `reviews/P2_mass_*.py`). It needs no contour and no member matching.

What that amount says at the named places, in benign spreads at R = 2 / 3 / 4 mm:

| place | amount now against then | marks that pass by themselves, then → now | painted strokes, then → now |
|---|---|---|---|
| w08 CC, missed | +2.0 / +1.7 / +0.6 | 2 → 2 | 1 → 5 |
| w34 MLO, found | +1.9 / +2.0 / +1.2 | 1 → 4 | 1 → 2 |
| w34 CC, dismissed | within the spread | 1 → 2 | 1 → 2 |
| w09 CC, missed | +3.3 at R = 2 on ln, +0.9 on raw, +1.1 to +1.3 at R = 3 and 4: depends on where the window lands | 3 → 2 | 3 → 4 |
| w25 CC (2100,1234), dismissed rightly | +0.1 / −0.1 / −0.4 (`dismissed_amount.txt`) | 2 → 3 | |
| w34 rim, benign control | within 1.1 | 2 → 1 | |
| w38 CC body the lab reported as grown, benign | +0.8 / −0.3 / −0.9 | 1 → 1 | |

Limits, plainly. The gain at the dismissed targets is about two spreads, not ten. No single quantity shows the change at all three places: the amount shows it at w08 CC and not at w34 CC, where one dense body's worth of calcium has become several fainter pieces; the count of strong marks shows it at w34 and not at w08 CC; and the rightly dismissed w25 CC also goes from 2 to 3. At w09 CC I see the new conglomerate with my eye and the paint grows by 46 %, but neither of my measurements settles it. I did not measure the other three rightly dismissed groups (w38 CC, w38 MLO, w30 CC). The lab's "growth" at w17 (11.8 against 2.0 mm²) is a comparison of two different members of a group, not a growth.

### 1.2 In nine of the fourteen false regions at most one member is calcium by itself, and they are beads on a carrier

The lab's record of its final run (`work/r2/out_FINAL/`) tells, for each group, how many answered members pass the grain threshold ln 7 by themselves and how many were promoted by the member rule. Among the regions answered on recent images, at most one member passes by itself in 9 of the 14 false regions and in 6 of the 34 true ones (`promoted_lines.txt`, `reviews/P2_promoted_lines.py`). The nine include all three regions of w12 and the region of w13, the two false women.

In the image eight of the nine are marks on a carrier (the ninth, w17 MLO, is one dense calcification beside bits of strand), and five of the six true ones are grains standing free in the tissue. Fraction of the region's marks within 0.5 mm of a thin bright line at least 5 mm long (the lines are those of §4.5, construction A and the stricter B):

| | region | pass by themselves, promoted | on a line, A | on a line, B | what the image shows |
|---|---|---|---|---|---|
| F | w12 CC (3320,2846) | 1, 2 | 1.00 | 0.00 | dashes of a faint track between strands |
| F | w23 CC (1987,1229) | 1, 1 | 1.00 | 0.00 | a rod of the vessel chain |
| F | w28 CC (2184,128) | 1, 11 | 0.92 | 0.92 | twelve marks on one straight line of 15 mm, the wall of a tube |
| F | w02 MLO (225,481) | 0, 7 | 0.83 | 0.67 | marks along one thin curved strand at the pectoral edge |
| F | w09 CC (1812,1464) | 0, 6 | 0.80 | 0.60 | fibres that converge |
| F | w12 CC (1332,2607) | 1, 4 | 0.75 | 0.25 | the gap in the wall of a looping tube 1.5 mm wide |
| F | w17 MLO (1501,1854) | 1, 6 | 0.17 | 0.17 | one dense calcification and bits of strand |
| F | w13 CC (3089,56) | 0, 9 | 0.11 | 0.00 | a lattice of oblique strands in the chest-wall corner |
| F | w12 MLO (2566,2646) | 0, 3 | 0.00 | 0.00 | dashes along a tube; no line longer than 3.2 mm |
| T | w14 MLO (2675,360) | 1, 15 | 0.88 | 0.06 | a dense cluster of fine grains, which construction A chains into lines |
| T | w03 CC (1209,288) | 1, 5 | 0.17 | 0.00 | |
| T | w08 MLO (2623,1320) | 0, 4 | 0.00 | 0.00 | |
| T | w11 CC (2514,833) | 0, 6 | 0.00 | 0.00 | |
| T | w02 MLO (1956,524) | 1, 8 | 0.00 | 0.00 | |
| T | w17 MLO (2523,1456) | 1, 6 | 0.00 | 0.00 | |

Images: `F_w12_CC_recent_3320.png`, `F_w12_CC_recent_1332.png`, `F_w12_MLO_recent_2566.png`, `F_w13_CC_recent_3089.png`, `F_w02_MLO_recent_225.png`, `F_w09_CC_recent_1812.png`, `F_w28_CC_recent_2184.png`; `/tmp/p2/vessel/site_w12_CC_recent_1332.png`, `/tmp/p2/vessel/site_w28_CC_recent_2184.png`.

What the model has wrong: a promoted member receives a score from the group (Prop. 13) whatever it is, and the group's null is independent positions. A strand or a wall yields several sub-threshold maxima in a row, which are neither independent nor calcium. The lab looked for a line among the members (K17). The line is in the image under the members.

Limits. I formed this reading after seeing the regions, and the split depends on the construction. Among regions with at most one member passing by itself, "three quarters of the marks on a line" under A holds for six of the nine false and one of the six true; "six tenths" under B for three and none. Neither reaches w12 MLO or w13 CC, so on my evidence **both false women stay false**. The marks of the texture regions are not noise: 25 of the 26 I had measured have a contrast-to-noise of at least 5.9 (`/tmp/p2/noise/`).

A correction to my own table: `members.txt` counts the marks that carry a group's shared score. The operator writes the larger of a member's own score and the shared one, so that count is an upper bound of the promoted members, not their number. The numbers above are the lab's.

### 1.3 A large suspicious body is an aggregate: it is not as thick as it is wide

w01 MLO (1447,2738) is missed because a conglomerate of coarse grains projects, in that view, as one lobulated body (2.3 mm² as the operator's body in the lab's report, 3.4 mm² as painted), and a body is one object. The CC view shows the same lesion as four or five separate grains and it is found (`w01_MLO_T.png`, `w01_CC_T.png`). The number of separate objects is not conserved by projection. The attenuation is.

The image holds a third dimension the model does not read. A solid calcification is about as thick as it is wide, so its height above the surrounding tissue grows with its size. An aggregate of fine grains is only as thick as its grains. I measured H, the maximum of ln(raw+1) inside a painted stroke minus the median on a ring 2 to 5 px outside it (`height.txt`, `reviews/P2_height.py`):

| stroke area | target strokes, median H | other strokes, median H | P(H target < H other) |
|---|---|---|---|
| 0.3 to 0.7 mm² | 0.59 (n 77) | 0.61 (n 153) | 0.54 |
| 0.7 to 1.5 mm² | 0.75 (n 32) | 0.93 (n 81) | 0.64 |
| ≥ 1.5 mm² | 0.81 (n 26) | 1.38 (n 155) | 0.79 (0.79 against other strokes of the same women) |

Small grains do not differ. Large ones do: w01 MLO 0.57; w09 CC 0.76 and 0.61; w09 MLO 0.75 and 0.50; w08 MLO 0.38; w07 CC 0.34; w11 CC 0.26; w03 CC 0.31. The large strokes of w18 outside its targets have 1.26 to 1.96 (one has 0.66), the benign rim of w34 in the prior 1.40 and 1.19, and the w38 body 1.40 and 1.32. The lesion of w34 shows it in time: its single prior body has H 1.69 (CC) and 1.85 (MLO); the pieces now have 1.08 and 0.93 (CC), 1.30 and 1.39 (MLO).

Limits. The support is the reader's drawing, not the operator's body, and I did not repeat the measurement on the operator's bodies. It is evidence, not a rule: 25 of the 155 other large strokes also have H < 0.8. Three of those are the prior counterparts of targets (w03 MLO, w09 CC, w09 MLO); eleven are on recent images of nine women. I also looked for lobulation directly (several maxima inside a stroke): 31 to 46 % of large target strokes against 5 to 11 % of the others, weaker than the height (`lobes_img.txt`).

### 1.4 A calcified vessel is real calcium on a line, and at w12 it is a tube, not a line

Three false regions lie on a vessel wall. Two are true calcium, mostly marks that pass the threshold by themselves: w23 CC (2466,1165), a chain of rods along a curve of about 16 mm (seven of eleven marks pass by themselves), and w23 MLO (2616,951) (five of six). The third, w28 CC (2184,128), is twelve marks on one straight line of 15 mm, eleven of them promoted (`/tmp/p2/vessel/site_w28_CC_recent_2184.png`, `site_w23_CC_recent_2466.png`). The model has no object for the carrier, and the lab wrote that "the images give no sign that tells them".

I had the vessel built as a long thin line (§4.5). The result is negative. Thin lines long enough to hold the w28 track together exist everywhere in ordinary tissue, and dense clusters of true calcifications chain into "lines" (w14 CC). One rule costs no target: at least 90 % of the region's marks lie on one line of at least 8 mm (construction B). It removes w23 CC, w23 MLO and w28 CC, touches 0 of 39 targets, and also removes the benign rim at w34 CC (2069,1566). It was chosen after seeing the sites, among about 120 rule and construction pairs, so it is a hypothesis.

At w12 the vessel is plain to the eye as a looping band about 1.5 mm wide with two faint walls (`site_w12_CC_recent_1332.png`). A construction made for thin lines sees fragments of 2 to 5 mm there. Nothing I built reaches w12.

### 1.5 The two views: what is conserved and what is not

- The painted amount of calcium agrees between CC and MLO within a factor 2 in 18 of 19 lesions (median ratio 1.03). An amount measured from the image agrees in 13 of 19 (0.13 to 4.8), and w01 MLO carries 1/4.8 of its CC view (`/tmp/p2/axis/RESULT.md`). The lab's K12 compared the operator's member areas, which agree less.
- Distance from the nipple along the columns differs between the views by a median of 8.8 mm; 16 of 19 lesions lie within the 20 mm band. w03 is out by 43 mm: its MLO target at (1826,1086) cannot be the projection of the CC lesion (`whole_w03.png`). It is one speck and a faint blob, alone in its view.

### 1.6 What I cannot reach

w11 MLO (2024,972), five or six faint grains, and w03 MLO. The lab's own transfer test found one band in seven of unrelated women as significant as w11's. My attempt at a sharper statistic for the pair failed (§4.3). w14 MLO (2759,1058) is round punctate calcium that the reader painted and did not outline; I see no image reason to dismiss it.

## 2. What I would do differently, the boldest first

### 2.1 Read the third dimension: give each body a depth, and treat an aggregate as many

**What.** For every body, measure its height H over its surround and its width, and compare H with the height a solid body of that width has in the same image (the lab's anamorphosis gives the scale; the solid bodies of the image give the slope). A body much flatter than solid for its size is an aggregate. An aggregate counts in the group test as the number of grains its area and height imply, not as one object, and its flatness enters the score of the single-body family.

**Why in the images.** w01 MLO: 3.4 mm² as painted, H 0.57, where solid bodies of that size have 1.3 to 2.0; the same lesion is four or five grains in CC. Large target strokes against other large strokes: 0.81 against 1.38, separation 0.79, the same within women. The w34 lesion went from a solid body (1.69, 1.85) to flatter pieces (0.93 to 1.39) as it became suspicious.

**What it should change.** w01 MLO directly. It also gives the time rules a second question for the bodies of w09 and w08: not only "was it there" but "what kind of thing is it".

**Limits.** Measured on drawings. Flat large strokes exist outside the targets (eleven on recent images, of nine women), so it cannot stand alone; it needs §2.2 beside it, since several of those are old and unchanged. First test: repeat `P2_height.py` on the operator's own bodies.

### 2.2 Compare the place between exams, not the members: how much calcium, and how many strong pieces

**What.** For a group, take the place it occupies (a fixed disc of 2 to 4 mm) and its counterpart in the prior. Compare two quantities, each against a null spread measured on the other matched places of the same pair: the fixed-window amount of §1.1, and the number of members that pass the grain threshold by themselves. A group is unchanged only when both are within their spread. Promoted members and traces of S ≥ −3 never count as "was there". Where the registration is uncertain, widen the window and the spread by that uncertainty instead of switching to another rule at NFA_reg = 1: a comparison at the scale of the cluster needs the place to a few millimetres, not the members to one.

**Why in the images.** The three wrong dismissals are one picture, one old body with new companions (table of §1.1). The amount is stable where nothing changed (spread 0.20 to 0.26; w25 CC at +0.1) and moves by about two spreads at w08 CC and w34 MLO. The members that pass by themselves go 1 → 4 at w34 MLO and 1 → 2 at w34 CC. At w34 CC the pieces are also of another kind: one body of height 1.69 then, two of 1.08 and 0.93 now (§1.3).

**What it should change.** w08 CC kept, by the amount. w25 CC still dismissed, by the amount. w34 CC I cannot promise: its amount does not move, and its count rises by one, as the count of w25 CC does (2 → 3). The count needs its own spread before it decides anything, and I did not measure that spread. What differs at w34 CC is the height of the pieces, in one case. The woman is found through her other view either way. w09 CC I cannot promise: the members that pass by themselves go 3 → 2 and my amount there is unsettled. But w09 is the woman answered at 0.23 through her other view, and the rule that dismissed her CC view rests on a tolerance as large as her cluster.

**Limits.** About two spreads, on three places. The spread of the count is unmeasured. Three of the four right dismissals unmeasured. One exam (w21 MLO prior, lower contrast throughout) breaks the amount and needs a correction at exam level. Finding the place in the prior must come from the lab's landmarks: my attempt by correlation failed (§4.4).

### 2.3 One score from evidence by degrees, in place of gates tried one at a time

**What.** Enter each partial piece of evidence as a factor of the group's NFA with its own null distribution, as the lab already did with the Fisher factor for pairs: flatness for size, change of amount, change in the number of strong pieces, fraction of members on a line, agreement of amount between views. Adopt a factor because its null is valid and its direction is argued from the images, not because it finds a target by itself.

**Why.** Everything measured so far, by the lab or by me, is partial: a separation of 0.8, two spreads, a rule that removes three false regions. On 38 women no such thing passes an acceptance test of the form "loses nothing and finds something". K12 removed three false regions and lost nothing, and was not installed because it found nothing. The nine false regions and the six true ones of §1.2 differ by degrees on several measures at once, not by a threshold on one.

**Limits.** The factors are not independent, and a product of five fitted on 38 women is a way to fit. Each null must be measured on unrelated material (other women's exams, as the lab does), and the direction of each factor stated before the run.

### 2.4 A promoted member must not be explained by a carrier

**What.** Before promoting a member, ask whether the thin bright structure it sits on continues beyond it. A mark that is a bead on a line of 5 mm or more is not promoted, or the group's null is taken along that line and not over the disc.

**Why in the images.** Table of §1.2. Among the regions where at most one member passes by itself, three quarters of the marks lie on a line in six of nine false regions and one of six true ones (construction A).

**Limits.** Chosen after seeing; three of nine and none of six under the stricter construction; the one true region it touches under A (w14 MLO) is a dense cluster of fine grains, which is what a line construction chains; w12 MLO and w13 CC not reached. I would not expect it to clear a false woman by itself.

### 2.5 The vessel at its own scale

**What.** For w12, a tube: a band 1 to 2 mm wide, longer than about 10 mm, with two faint parallel walls, sought at that scale (an opening residue between about 0.7 and 3 mm followed along its length), and marks on its walls or in its gaps read as the tube's. For w23 and w28, the hypothesis of §1.4.

**Why in the images.** The loop at w12 CC (1332,2607) is seen at once as a tube; the thin-line construction misses it because the tube is as wide as its top-hat.

**Limits.** Not built. The breast is full of bands of that width (ligaments), and my thin-line attempt failed for exactly that kind of reason. I rank it last because I can show the object and cannot show the operator.

## 3. Were the previous Reviewer P's proposals given a real trial?

Two were. The others were not. I judge from the order and timing of the entries in `work/STATE.md` (round 2 ran from 18:51 to 01:21), the files in `work/r2/` and `RESPONSE_1`.

| proposal of P1 | what the lab did | a real trial? |
|---|---|---|
| Bodies as objects (K1, K2) | built over 90 minutes, measured before use, adopted | **Yes.** It cost w01 MLO and w08 CC and made the operator right about w18 |
| Registration of the exams, the registered rule, the single new body (K8, K9, K10) | built, measured, failed its first acceptance test, revised from a reading of why (one-to-one), adopted | **Yes** |
| "Grown" | measured on the contour sizes of matched bodies; reversed comparison "shrunk" 5 of 34; dropped, "remedy not found" | **No.** Tried only on a body's contour. A contour-free amount at group scale is twice as stable (§1.1) |
| Likeness between views (K12) | "had not been built", found while listing commitments; entered 00:33, measured 00:36, run 00:41 with a bound from six design pairs on the operator's member areas; it gave 5 / 11 / 0 / 2 against 5 / 14 / 0 / 2 and was not installed because it found nothing | **No.** Eight minutes, and the result was better than the operator reported |
| Transfer between views (K13) | a count statistic in the band; the fine-detail variant entered after the report was written | **In part.** The count version was measured honestly; my own sharper statistics also failed (§4.2, §4.3), so I do not think a longer trial would have changed it |
| Form: round or oval, vessels and rods (K5, K17) | K17 entered four minutes after the previous entry: elongation of member bodies and a line statistic at the members. "Not built: following the vessel itself" | **No**, as a trial. But I built the vessel as a line and it failed too (§4.5), so the lab's conclusion stands for now |
| Tightness of the group (K16) | measured in about eleven minutes as a hard condition; seven targets are not tight | **A fair measurement of a hard gate**; not tried as a degree |

The pattern is the same in each "no": an idea is tested alone, as a hard gate, late in the round, against "loses nothing and finds something". The net count moved from 4 / 15 / 0 / 3 to 5 / 14 / 0 / 2.

## 4. What I tried that failed, and what I did not check

**4.1 Noise that depends on position.** Refuted: 25 of 26 marks of the texture regions have contrast-to-noise ≥ 5.9 (`/tmp/p2/noise/`).

**4.2 The fine-detail statistic U1 as a separator.** Refuted: the false group of w13 ranks 1 of 197, the true group of w31 CC ranks 196 of 254 (`reviews/P2_u1_false.py`).

**4.3 A profile shared between the views along the nipple axis.** Not supported: the true partner beats its mirror in 9 or 10 of 19 lesions; the transferred candidate is the top one in 5 to 10 of 38, against 6.6 to 7.7 by chance (`/tmp/p2/axis/RESULT.md`).

**4.4 Automatic matching of a place in the prior by correlation of the calcium.** Unreliable in 26 of 27 sites: the two best candidates are within 0.00 to 0.07 of each other (`/tmp/p2/time/RESULT.md`). The time readings of §1.1 rest on places matched by my eye on the sheets.

**4.5 The vessel as a long thin line** (`/tmp/p2/vessel/RESULT.md`, `reviews/P2_vessel_*.py`). Gap-tolerant path openings with 1.5 mm bridges make the w28 track one line of 20.2 mm; with the same settings 70 % of the thin bright set lies on lines ≥ 5 mm and 31 % of random 6 mm discs hold a line ≥ 12 mm. Stricter settings lose the track (9.2 mm, then 1.7 mm). Tram-track pairs are hardly built (paired run 2.9 mm at the vessel sites, 3.7 mm at targets). Every simple rule that removes three or four of the seven vessel regions also hits four to eight of 39 targets.

**4.6 Amounts as sums over a disc with a background subtracted.** No more stable than the lab's sizes (spread 0.46 to 1.4). Only the fixed-radius top-hat at group scale works, and at body scale (0.5 to 1 mm) it does not (0.49 to 0.60).

**4.7 Lobulation of the drawing.** Weak (§1.3).

Not checked: the proofs, the constants and the counts of the report; the sealed test; anything on the operator's own bodies for §1.3; the w38 and w30 dismissals for §1.1. The helpers' computations I checked by reading their tables against my own crops and by viewing their figures at the named sites; I did not re-derive their code line by line. Everything in §1.2, §1.4 and the rule counts of §4.5 was chosen after seeing these 38 women.

## 5. Files

- Mine: `reviews/P2_*.py`, `reviews/P2_figs.sh`. Nothing else in the lab was written.
- Outputs: `/tmp/p2/` (crops `w*_T.png`, `F_*.png`, `W_*.png`, `D_*.png`, `whole_*.png`; tables `table.txt`, `members.txt` (its "promoted" column is an upper bound, see §1.2), `then_now.txt`, `height.txt`, `lobes*.txt`, `promoted_lines.txt`, `dismissed_amount.txt`; directories `noise/`, `axis/`, `time/`, `mass/`, `vessel/`, each with a `RESULT.md`).
