# Review P, round 1: what the images hold that the model does not

Reviewer P (the Proposer). I started from `PROBLEM.md`, the images, the targets and the organiser's run in `organiser_runs/round_1/`, and read the report afterwards. I did not re-run the operator; I re-ran only its group stage per image to see the members of each group (`reviews/P1_groups_dump.py`).

**In one paragraph.** The operator sees each image as a set of bright points and asks, image by image, whether there are more of them in a disc than the image's own grains would put there. The images say something else. A woman's calcium is a short list of *objects* that is the same in her four images: the same bodies, with the same areas, in CC and in MLO, two years ago and now. Suspicion, on these 38 women, is what the recent pair of images has that the prior pair has not, seen in both views. Read this way, the 19 region errors are not 19 separate weaknesses. Six of the 15 false regions are calcium objects that stand unchanged, or already present, in the prior image beside them. Twelve of the 15 are answers given in one view alone, and the four missed targets are exactly the missing halves of four pairs. Two of the four misses are large bodies that the point model cannot hold, one of them new and one grown. None of my proposals has been built as an operator: what follows is what the images show and what I measured on them, with the measurements that failed listed in §A7.

**How to see the figures.** I may write only this file and scripts, so the figures are regenerated, not stored: `bash reviews/P1_figs.sh` (from the lab's root, about a minute) writes them to `/tmp/rp/fig/`. In every panel: red = paint, yellow = target outline, green = the operator's answer regions (organiser's run), cyan = the operator's calcifications at or above its threshold; "raw" panels have no overlay. Coordinates are (y, x) in pixels of the named image. Region names: T = target, F = false region, numbered as in `/tmp/rp/rois.csv` (`reviews/P1_rois.py`).

---

## A. What is in the images that the model does not contain, or has wrong

### A0. The errors, one by one, as I read them in the images

"Alone" means the answer was given by the single-view rule (final score = single-view score − 0.60), "pair" that it was given with a group of the other view (`reviews/P1_pairs.py` → `/tmp/rp/pairs.txt`). k and r are the number of members and the radius (mm) of the operator's group.

| error | what is in the image | two years before, same view | answered | k, r |
|---|---|---|---|---|
| F w38 CC (1858,2891), false woman | one eggshell body of 2–3 mm with a lucent centre; the "members" are pieces of its rim | the same body, identical, at (1975,2760) | alone | 3, 1.4 |
| F w18 MLO (1597,2054) | one smooth oval body 1.7 × 1.4 mm and a second of 1 mm | both identical, at (1680,2869) | alone | 3, 1.4 |
| F w21 MLO (3061,1312) | three touching smooth round calcifications | the same triplet at (3030,1293) | alone | 3, 1.0 |
| F w31 MLO (668,2476) | one lobulated body of about 1 mm with a satellite | the same body and satellite at (918,2822) | alone | 4, 1.4 |
| F w12 CC (3320,2845), false woman | beads on the wall of a vessel (track) | the same beaded track at (3215,2745) | alone | 3, 1.0 |
| F w28 CC (2186,99) | beads along one straight line 20 mm long: a calcified vessel, unpainted | the same line, already beaded, with fewer beads, near (2105,100–250) | alone | 9, 5.6 |
| F w23 MLO (2595,940) | large sharp rods of 1.5–3 mm aligned on one line pointing to the nipple | not painted before (4 strokes now, 0 then) | alone | 8, 8 |
| F w14 MLO (2386,1297) | five or six isolated dots scattered over 11 mm | paint 2 now, 1 then | alone | 6, 5.6 |
| F w02 MLO (406,485) | bright beads on a net of fine fibres at the top of the MLO, beside the pectoral edge; nothing painted | the same fibre patch is there; the operator has no group on it | alone | 16, 5.6 |
| F w10 MLO (713,2450), false woman | beads on the axillary skin fold (§A4) | the same fold is there | alone | 11, 8 |
| F w17 MLO (2994,1626) | a knot of fibres in the lower breast | — | alone | 13, 8 |
| F w09 CC (1806,1468) | the convergence of ducts and fibres right behind the nipple | — | alone | 7, 4 |
| F w34 CC (2876,1635) | loose weak beads over dense tissue, plus one painted calcification | — | pair, with the MLO target | 16, 8 |
| F w34 CC (1768,1646) | two coarse lobulated bodies | paint 2 now, 1 then | pair, same | 3, 2 |
| F w34 CC (2069,1566) | an arc in two pieces (a rim) | — | pair, same | 4, 2 |
| miss w18 CC | one lobulated body of 7.4 mm², **new** (§A1) | absent | the MLO half was answered alone | — |
| miss w09 CC | coarse bodies that **grew** (§A1) | smaller | the MLO half was answered alone | — |
| miss w03 MLO | one soft blob of 1 mm, unmarked, and one sharp speck | — | the CC half was answered alone | — |
| miss w11 MLO | two marked specks and fainter ones | paint 3 now, 3 then | the CC half was answered alone | — |

The lab's own table (§5.2 of its report) sorts the false regions by what they are (texture, linear benign, one object, real calcium) and proposes one remedy per class, each a new piece of form analysis. The two columns it does not have, "two years before" and "answered alone", cut across its classes and are the larger facts.

### A1. A woman's calcium is a list of bodies, the same in her four images; the model has points, image by image

*Shown on w18* (`w18_body.png`). The missed target of w18 CC is one lobulated dense body about 4 mm long at (1438,2048). The operator has no mark on it: its two marks in the target are on a small neighbour and on nothing. In MLO the same body, at (1980,2207), carries four marks and is found. The prior images, aligned on the two round bodies just above it (which are identical in both exams), show **no body at that place**, in CC or in MLO. The target is a new object, and the model has no place for an object.

I measured the bodies of this woman where the radiologists painted a stroke of 1 mm or more (`reviews/P1_mass.py` → `/tmp/rp/mass.txt`: body = connected set above half the height between the local background and the top, area in mm²):

| image | areas of the painted bodies, largest first (mm²) |
|---|---|
| w18 CC recent | **7.36**, 4.60, 2.84, 2.72, 1.85, 1.78, 1.35, 1.24, 0.51 |
| w18 MLO recent | **7.38**, 4.44, 3.11, 2.73, 1.98, 1.78, 1.31, 0.96 |
| w18 CC prior | —, 4.89, 2.94, 2.59, 1.94, 1.52, 1.15, 0.53 |
| w18 MLO prior | —, 4.51, 3.33, 2.62, 2.03, 1.41, 0.96, 0.57 |

The four lists are one list, to about 10 %, except for its first entry, which exists only in the recent exam. The seven bodies of CC prior are found in CC recent under one common shift (dy 208–269 px, dx 791–826 px: a spread of ±2 mm); six bodies of MLO prior likewise (dy 43–90, dx 764–816). The sum of the grey levels above background ("mass") of the new body is 16 962 in CC and 16 685 in MLO. The same holds for w38 (three largest bodies: 8.28, 5.20, 4.94 mm² in CC recent; 8.63, 5.70, 4.95 in CC prior; 8.36, 5.04, 4.55 in MLO recent; 8.44, 5.50, 4.71 in MLO prior).

There is a physical reason, which the lab's model of image formation (its §1.1) already contains but does not use: the image is the integral of attenuation along rays, so the integral over the detector of the excess of a body is the integral of its excess attenuation over its volume, whatever the direction of projection. The "mass" of a calcification is a property of the calcification, not of the view. Two cautions from the data: many coarse bodies saturate (top near 4093), so their mass is clipped and the area is the safer invariant; and the half-height set breaks on rings with a lucent centre (the smaller bodies of w38 vary by up to 40 % between images for that reason).

*Shown on w09* (`grow_w09_w15.png`, left pair). The missed target of w09 CC is a pair of coarse bodies at (917,197) and (865,175): 2.24 and 0.91 mm² now; two years before, 1.33 mm² and a dot (in MLO: 1.92 and 0.76 now, 1.68 before). The large body grew, the small one grew from a dot to a rod of 1.4 mm, and satellites appeared. The operator's answer is the reverse of the image: it holds a group **on the prior** (4 marks, score 0.71) and none on the recent (2 marks). More calcium gave fewer points, because a body that grows merges its relief into one particle and moves to a coarser octave, where the size-class penalty δ = 3.45 waits for it. The lab names δ as the cause of this miss (§5.1); the cause is one step earlier, in counting points to measure calcium.

*The same on the false side.* Five false regions are single objects, or two, whose pieces are counted as members: w38 CC (rim), w18 MLO (relief of an oval body), w34 CC (1768,1646) and (2069,1566), w31 MLO (`same_w38_w18.png`, `same_w21_w12_w31.png`, `w34_three.png`). The number of marks on one unchanged object is not stable from one exam to the next: w31's body has 4 marks now and 1 before; w09's has 2 now and 4 before. Every rule the lab builds on the marks (the count in a disc, the comparison of scores between exams, the one-to-one matching within 1 mm) inherits this.

*What distinguishes a body from tissue of the same size* (helper H3, `reviews/P1_h3_*.py`, tables in `/tmp/rp/h3/tables.md`). For every particle of the operator I had the edge width e measured (height of the peak over its largest gradient, in pixels). Painted particles have e ≈ 3.0–3.5 px at every size: calcium has an edge as sharp as the detector allows, however large the body. Unpainted particles have an edge that widens with their size (median 4.1–4.7 px at widths of 25 px and more, depending on the score). So e does not separate fine specks from tissue (AUC 0.48 [0.44, 0.57] at widths ≤ 7 px, where everything is detector-limited), but it does separate coarse calcium from coarse tissue (AUC 0.84 [0.79, 0.86] at widths ≥ 25 px), and it does so *at equal score*: among particles of width ≥ 25 px with score in [0, 2.48), 18 % of those with e below the median are painted and 0.7 % of those above. The sharpest *unpainted* large particles are themselves calcium that nobody painted: the eggshells of w38, an oval body at w18 CC (1885,1600), rods at w23 MLO recent (2496,887) (`/tmp/rp/h3/sharp_unpainted.png`). The model treats coarse particles with a blanket penalty; the images offer a measurement.

### A2. The prior image holds the same objects, and the operator's score measures calcium, not suspicion

*Shown on five false regions* (`same_w38_w18.png`, `same_w21_w12_w31.png`). For w38 CC, w18 MLO, w21 MLO, w31 MLO and w12 CC, the prior image of the same view shows the same objects, in the same arrangement, at the places given in §A0. A sixth, w28 CC, is a vessel that was already beaded and has more beads now (`w28_line.png`). These six include two of the three false women. Nobody needs form analysis to dismiss the first five: they were there, the same, in an exam read as normal or benign.

The lab has two time rules (its §2.9) and both look through the marks. "Stable by score" needs a prior group at least as significant; the prior object is there but its marks formed no group, or a weaker one. "Old constellation" needs every member matched one-to-one within 1 mm after one shift; pieces of a rim do not reproduce to 1 mm. The lab reports that the constellation rule removed one w38 group and that at ρ = 0.75 mm it would not have: the rule works at the edge of its tolerance on exactly the objects it is meant for.

*The score is high wherever there is calcium* (`reviews/P1_ownprior.py` → `/tmp/rp/ownprior.txt`). The prior images are negative by the design of the study. The highest region score the operator gives on a woman's priors is 10.9 for w15, 6.6 for w14, 5.3 for w35, 4.7 for w26, 4.0 for w25, 3.6 for w38, 3.5 for w36, 3.3 for w21, 3.2 for w17. Many found targets score less than these: w03 0.99, w09 MLO 0.08, w18 MLO 0.53, w31 0.47, w27 2.85, w11 2.87, w08 2.97. A group "more numerous than the image would put there" is a group of calcium, benign or not; the a-contrario null answers "is this noise?", and the question asked is "is this new?".

*Targets are increases* (`reviews/P1_paint_time.py` → `/tmp/rp/paint_time.txt`; paint used as an oracle, strokes ≥ 0.2 mm, prior strokes counted at the place given by one translation fitted on the paint). In 36 of the 39 targets the recent paint has more strokes than the prior paint at the corresponding place; in 10 there was none before. The three exceptions are w18 CC (1 and 1 by count: the count hides the new body of §A1) and w11 (2 and 2 in CC, 3 and 3 in MLO), which the lab should look at: by the paint this target is not an increase, so time alone will not carry every woman. Among women without targets the painted counts are level (w10 5/5 and 3/3, w33 5/5 and 5/5, w38 7/7 and 7/7, w35 4/3 and 6/5, w36 2/2 and 2/3).

Increase is not suspicion by itself either: the rods of w23 MLO (2595,940) are new and were not circled, and the vessel of w28 gained beads. Form decides there (§A5). And many targets are partly old: w15 CC (`grow_w09_w15.png`, right pair) had its two rows of fine beads two years ago, 11 strokes then and 15 now. The lab saw this on w09 MLO and wrote the test of increase for it; the point here is that the comparison must be made on the calcium, object by object, not on the scores of two groups.

*A blunt version, as a diagnostic only.* "A recent region must score above the highest region of the woman's own priors" would remove five false regions (w10, w38, w14, w17, w21) and two false women, and lose two targets (w09 MLO 0.08 < 1.69, w15 MLO 6.86 < 10.9) with a tie on w31. I do not propose it. It shows how much of the false-alarm problem is the woman's own old calcium, and that the comparison has to be matched in place to keep the targets.

### A3. A target is in both views; every error is a broken pair

Eighteen of the 19 women with targets have the target painted in both views (w34 in MLO only). The painted counts agree between the views: 15 and 14 strokes for w15, 17 and 18 for w21, 8 and 9 for w23, 6 and 6 for w19 and w17, 4 and 4 for w02, 3 and 3 for w27, w28, w31. A cluster of n calcifications in CC is a cluster of about n in MLO, as a body of 7.4 mm² in CC is one of 7.4 mm² in MLO.

Against this, the operator's answers (`/tmp/rp/pairs.txt`):

| | answered alone | answered as a pair |
|---|---|---|
| found targets (35) | 9 | 26 |
| false regions (15) | 12 | 3 (all w34, all with her MLO target) |

Of the 9 targets answered alone, 4 are strong in both views and simply not paired by the rule (w07 with single scores 6.6 and 12.2, w15 with 11.7 and 7.5). The other 4 are w03 CC, w09 MLO, w11 CC and w18 MLO: the found halves of the four missed targets. (The ninth, w02 MLO, is a pair whose score coincides.) So outside w34, **every false region is a lone answer, and the only weak lone answers that are targets are the ones whose other half the operator missed.** Their single-view scores do not separate them (lone targets 0.68, 1.14, 1.59, 3.47; lone false regions 0.68 to 3.72). The misses and the false alarms are one problem: the correspondence between the views.

The two views also say what the dilute groups are. Every group of radius ≥ 5.6 mm that is answered alone is false (w02, w10, w14, w17, w23, w28: six regions, one false woman). Every target whose group is that dilute (w02 CC, w21 CC, w23 CC and MLO, w25 second target in both views) is answered through a pair. I read this from the same 38 women, so it is a description, not a tested rule.

What breaks the four pairs (`miss_w03_w11.png`, `w18_body.png`, `grow_w09_w15.png`): for w18 CC and w09 CC the other half is a body (§A1). For w11 MLO the operator has two marks in the target and the group needs three; for w03 MLO it has one, beside a soft blob of 1 mm that it does not mark at all. Helper H2 (`reviews/P1_h2_*.py`, `/tmp/rp/h2/partC.md`) asked whether the missing half could be found from the found one: within a band of ±5 mm of the partner's nipple distance the strongest mark lies in the target for w09 CC (rank 1) and w18 CC (rank 1 of 34); for w11 MLO the best mark in the target ranks 2 of 97 at ±10 mm; w03 fails (its nipple-distance difference between the views is 43 mm, the worst of all, and the estimated nipple of w19 MLO is wrong: the lab's nipple estimator is the weak link of both its frames).

### A4. The texture groups are not fibre crossings, and they lie in particular places

The lab's largest class of false regions (w02 MLO, w09 CC, w10 MLO, w17 MLO, w34 CC) is explained in its report as crossings of fibres, whose superposition makes a compact bump (§2.5, §5.2), and its planned remedy is an orientation signature. I tested the hypothesis and it fails (helper H4, `reviews/P1_h4_*.py`, `/tmp/rp/h4/summary.md`). If a member were the sum of two lines, the residue after removing the best *pair* of lines would be much smaller than after removing the best single line. It is not: with line openings of 15 px the second line contributes a median of 0 at texture members, and even one line barely fits under them (median 1.4 grey units of the thin top-hat, where the member stands 9.2). With robust (rank) line openings, 66 % of texture members survive against 95 % of painted target particles, every texture group keeps several members (8 of 16 for w34, 10 of 16 for w02), and at 30 px nothing changes. The members are compact bright beads sitting on short, curved fibre segments, about 6 units above any line through them. An alignment or crossing test will not remove them.

What the images do show about these groups:

- *They are dilute and weak.* The median distance from a member to its nearest member is 1.3–2.0 mm in the five texture groups; it is at most 1.2 mm in 28 of the 35 target groups (`reviews/P1_busy.py` → `/tmp/rp/busy.txt`). Their members sit at the floor of the score (w10: all ≤ −0.2; w02: one at 2.5, the rest ≤ −0.1), and the group passes on number alone, 7 to 16 points in a disc of 4 to 8 mm. A true weak group looks different: w11 CC has five members of score −1.4 to −2.6 within 1.4 mm.
- *They lie where the anatomy piles tissue up* (`w10_fold.png`, `wide_false.png`). The false region of the false woman w10 is on the **axillary skin fold**, the notch at the top of the MLO where the skin line meets the fold of the arm: a bright band of doubled skin beside a wedge of air. The same fold is in her prior image (`tex_w10_w02.png`). The lab reads it as "a dense band (muscle edge or fold)" and classes it as texture. w09 CC is right behind the nipple, where the ducts converge. w02 MLO is at the top of the MLO in the thin upper breast beside the pectoral edge. The model has a breast mask and a 6 mm skin band; it has no nipple region, no fold, no pectoral edge.
- *They are answered alone* (§A3), four of the five.

Honest limits: I found no statistic of the grains that separates these groups from targets on the single image (their grain density is that of their surroundings, ratio ≈ 1), and no temporal one (§A7). Dilution, place and the missing second view are what I can show.

### A5. Form and arrangement: what the benign objects look like here, and the targets

The lab says itself that form is the main thing missing (§5.2, §7 item 1), so I only add what the images of these 38 women show (`forms.png`, `w34_three.png`, and the pairs above).

Benign and left uncircled: rings with a lucent centre (w38; the arc of w34 CC (2069,1566)); smooth round or oval bodies, alone or touching (w18 MLO, w21 MLO); a lobulated body with a satellite (w31 MLO); beads on the two walls of a vessel or along one straight line of 2 cm (w12, w28); large sharp rods on a line toward the nipple (w23 MLO (2595,940)); isolated dots spread over a centimetre (w14 MLO (2386,1297)).

Circled: two rows of fine beads on two lines (w15 CC, casting type); a fine branching line (w19 MLO); short rods along one duct direction (w17 CC); clusters of unequal small particles with several neighbours within about 1 mm (w25, w21, w14, w07); and, against the lexicon's "coarse is benign", coarse heterogeneous clumps (w23) and the two coarse cases of §A1 (w18, w09), circled because they are new or growing.

Two consequences. First, "linear" is on both sides (vessel track and rods against casting rows), and what differs is the size and sharpness of the elements and the length and straightness of the line, not alignment as such. Second, size is on both sides too: the same radiologists left the 8 mm² eggshells of w38 and circled the 7.4 mm² body of w18. What differs is that one was there before.

### A6. Smaller things

- *w34.* The three false regions of w34 CC are answered through her MLO target (`w34_three.png`). The arc at CC (2069,1566) resembles the two-piece arc of the MLO target at (2919,1594), and an arc is painted in CC prior at (1716,1468). I could not settle by measurement whether these are one object (areas 1.67 against 0.49 mm², different surroundings). If they are, the CC "false region" is the target's other projection and the radiologists circled one view only; the lab should look.
- *Paint.* Strokes under 0.2 mm (469 of 1330) are mostly the fringe of larger brush strokes: 78 % lie within 1 mm of a stroke of 0.3 mm or more (`reviews/P1_paint.py`). This agrees with the lab's finding that nothing lies under them, and gives the reason.
- *The answer on w18 MLO.* The found target of w18 MLO is found through four marks on one body. It is a "one object" group that happens to be a target.

### A7. What I measured that did not work

- *Additive fibre residue* (§A4): no gain over the lab's length contrasts (AUC of texture members against painted particles 0.845 against 0.824).
- *Pixel-level comparison with the prior after registering the tissue* (helper H1, `reviews/P1_h1_*.py`, `/tmp/rp/h1/summary.md`): local normalised correlation of tissue patches misplaces the region by 10–30 mm in several women, including three the method itself called consistent; the contrast found in the prior under a recent calcification is the same for targets as for a control place (median ratio 0.42 against 0.39). Tissue does not register the two exams well enough. Calcium does (§A1), where there is any.
- *Edge width for fine specks* (§A1): no separation below 0.5 mm.
- *Geometry between views* (H2): the Euclidean distance to the nipple is no better than the lab's column distance (median error 5.7 against 7.0 mm, 90th percentile about 21 mm), and the pattern of member positions does not match between views above chance.
- *Grain statistics for texture* (§A4): density and "busyness" of the grains around a group do not separate texture groups from weak targets.
- *The blunt own-prior threshold* (§A2): costs two targets.

---

## B. What I would do differently, boldest first

### B1. Build one inventory of calcium per woman from the four images, and answer what is new or grown in it

Replace "points per image, tested against the image's own grains" by "bodies per woman, compared across her four images". Concretely:

1. *The primitive is a body*: a connected bright set bounded by a detector-sharp edge, at any size from a speck to several millimetres, with holes filled, carrying its area, its mass above the local background (where not saturated) and its edge width. A speck is a body of a few pixels; nothing changes for it. A body of 7 mm² is one body, not four marks or none.
2. *Identity across the four images by invariants, not by a frame.* Area and mass are the same in the two views and, for an unchanged body, in the two exams (§A1). Match the lists first; the matched bodies then give the displacement between the two exams of a view (in w18, seven bodies agree on one shift to ±2 mm, against the 15 mm tolerance of the nipple frame), and that displacement carries the fine specks, which have no usable invariant of their own.
3. *The decision is on change.* A body with no counterpart of similar area in the prior is new; one whose area or mass rose is grown; a cluster is suspicious for the members it gained. A body or group that has its counterpart, unchanged, is the woman's old calcium whatever its score.
4. *The null for "changed" comes from the images themselves.* Calcium does not disappear in two years. So the apparent *losses* (prior bodies with no recent counterpart, prior clusters with more members than now) measure the error of the comparison in that woman, and a gain is meaningful when it exceeds what the reversed comparison produces. No constant is searched.

*Why the images say it should work.* The inventory exists and is stable (the tables of w18 and w38). The two coarse misses are a new entry (w18: 7.4 mm², absent before) and a grown one (w09: 1.33 → 2.24 mm², plus a dot → 0.91 mm²). Five false regions and two of the three false women are unchanged entries. 36 of 39 targets are increases by the paint.

*Where it will not reach.* A woman with no coarse calcium has no landmarks, and the tissue does not register (§A7): for her the fine clusters must be compared within the nipple-frame tolerance, as now. Saturation clips the mass. w11 is not an increase by the paint. And the rods of w23 and the vessel of w28 are increases that are benign: B4 is needed beside B1.

### B2. Answer pairs of views, not views

Make the unit of decision the breast, seen twice. A candidate in one view opens a search in the other: within the band of its nipple distance, look for the object with the same invariants (a body of the same area; a cluster of about the same number and extent), with the number of tests of that band only. An object confirmed in both views is answered in both. A candidate with no counterpart is answered alone only on evidence far above what a pair needs, and a dilute group of weak particles never alone.

*Why the images say it should work.* 18 of 19 target women have the target in both views with nearly equal painted counts; 12 of 15 false regions are lone answers; the four misses are the missing halves of lone answers; no dilute group answered alone is a target (§A3). The lab left view transfer unbuilt because "the rule has to choose a place" (its §5.1). In two of the four cases the place is chosen by a body of the same area as the partner's (w18 CC: 7.36 against 7.38 mm², the next largest painted body of the image being 4.6 mm²; w09 CC), and the strongest mark of the band is in the target in both.

*Where it will not reach.* w03 MLO (one speck and a soft blob; the nipple estimate is 43 mm off) and w11 MLO (rank 2 of 97) are not solved by what I measured; a better nipple, or the pectoral line in MLO, is needed for the band. The three false regions of w34 are pairs and stay. A target visible in one view only would be lost unless it is strong. The one woman whose target is circled in one view only (w34) would still be answered through its CC counterparts, which count as false regions, as now.

### B3. Use the priors as the reference for what benign calcium looks like, in the woman and in the population

The study gives 76 images certified normal or benign, two of them of the very breast being judged. The lab uses them to cancel groups; I would use them as the null.

- *In the woman:* the place of a recent candidate, two years earlier, is the control for that candidate. For texture this means the count of beads at the same place before, not the 20 mm around it now. The lab tried a count test at 15 mm registration and found it too noisy (its §6); with the displacement from B1 where calcium landmarks exist it becomes a different test. Where they do not exist I have no evidence that it works (§A7), and I say so.
- *In the population:* every group the operator forms on a prior image is an example of a benign group. Their scores reach 10.9. The level at which a recent group is answered alone should be read against that distribution, not against the expected number of chance groups of grains, which the priors exceed by construction because benign calcium is not chance.

*Why the images say it should work.* The prior scores of §A2: nine women have a prior region above 3, more than most targets score. The operator's allowance of 0.5 false groups per image describes noise; the priors describe the real competitor of a target, which is old calcium.

### B4. Put form on the bodies, starting with the measurements that are already separated in the data

- *Edge width in place of the size penalty.* For particles wider than about 1 mm, test e against the detector's edge (3–3.5 px) instead of subtracting δ = 3.45 from all of them. It separates painted from unpainted coarse particles at equal score (§A1), and it would stop the model from penalising a body for growing (w09 CC).
- *Lucent centre:* a body whose filled set is larger than its half-height set (w38, w34 arc) is a rim. The lab proposes hole-filling for absorption; I would make it a property of the body, counted against suspicion.
- *Tracks and rods:* elements longer than about 1.5 mm with sharp edges on one line (w23), and beads on a straight line longer than a centimetre or on two parallel walls (w28, w12), against rows of fine beads a few millimetres long (w15, w19). The distinction is in element size and line length, both measurable on bodies.

*Why the images say it should work:* `forms.png` and §A5; and the H3 table for the edge. This is the lab's own first priority, with one measured ingredient added and one correction: size alone and linearity alone are on both sides.

### B5. For texture: drop the crossing model; use tightness, place and the second view

- Let weak particles count only among near neighbours: a group statistic on nearest-neighbour distances (or on the components of the graph linking particles closer than a distance that shrinks as their score falls), in place of counts in discs of every radius up to 8 mm at the lowest threshold. Under the lab's own null the chance of a neighbour within ρ is πρ²λ, so the test keeps its a-contrario form.
- Add the anatomy the mask lacks: the nipple and the retroareolar cone, the axillary fold and the pectoral edge in MLO, as zones with their own null (or excluded like the skin band).
- Require the second view for any dilute group (B2).

*Why the images say it should work.* Texture groups have nearest-neighbour medians of 1.3–2.0 mm and floor-level members; 28 of 35 target groups are at or below 1.2 mm, and the seven that are not are each one half of a pair (§A3, §A4). The false woman w10 is on a skin fold. The crossing hypothesis, on which the lab's planned orientation remedy rests, is refuted by H4.

---

## What I did not check

Proofs, constants and the rules of the lab are left to the other reviewers, as instructed. I did not open the sealed test or any outside copy of the data. The body areas are measured only where the radiologists painted a stroke of 1 mm or more, with a half-height definition that fails on rings and under saturation; the pairing of bodies between CC and MLO is by rank of area, not verified by position. The "same object before" judgements of §A0 are mine, by eye, on the figures named; the w28 line and the w34 arc are the least certain. The singles-and-pairs table and the radius observation of §A3 are read from the 38 women on which the lab also worked, and prove nothing about the 60. Helper results (H1–H4) were checked by me on their tables and figures, not recomputed.
