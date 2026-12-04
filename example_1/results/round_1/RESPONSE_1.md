# Response to the referees, round 1

One rebuttal to the four reviews (`REVIEW_M_1.md`, `REVIEW_E_1.md`, `REVIEW_P_1.md`, `REVIEW_S_1.md`) and the organiser's run (`organiser_runs/round_1/`).

**What this document contains.** Nothing was built for it and `operators/final/` is unchanged (the organiser's hash). The only numbers of my own are three checks of facts the referees reported about my operator (`work/scripts/resp1.py` → `work/resp1.txt`); every other number is a referee's and is quoted with the referee's file. Commitments are numbered **K1–K24** in §8; each will be built and measured in round 2 and reported whether adopted or not.

**Notation.** a / b / c / d = targets missed / false regions / women missed / false women on the 38 women, in-sample.

---

## 0. Where I stand

The organiser's run gives 4 / 15 / 0 / 3, the report's counts, bit for bit (E). No referee found a number contradicted by its log; E found citations that point to the wrong file and M two measurements quoted in their mild form. Those are corrected in §3 below.

On substance I accept the common diagnosis of the four reviews, which is sharper than the one in my §5 and §7:

1. **The model has no calcification object.** It has grains (maxima) and groups of grains. A calcification wider than the top-hat is counted by fragments of its rim; one eggshell is "three calcifications"; a body that grows gives fewer points; the same unchanged body gives a different number of marks in each exam. M (§2), P (§A1), S (§2.1) and E (§3a) reach this from four sides, and it accounts for four or five false regions, two of the four misses, 11 of the 34 regions on priors (S), and the 26 unanswered strokes of 1.5 mm or more (E).
2. **Time is compared on marks and scores, not on calcium.** The step I said was the only one that separates suspicious from benign is the least derived one (M §1), and three to six false regions are objects that stand unchanged in the prior image (M: 3–4; P: 6; S: w18, w38, w12).
3. **The two-view rule matches a place, not a lesion**, many-to-one, and as built is a lower threshold inside a band (M §4, S §2.4).
4. **"Texture" is anatomy with a name and a place** (fold, retroareolar convergence, ligaments, septa: S §2.3, P §A4), and one false woman (w10) is partly a failure of my border and mask handling (E §3b).
5. **My nulls are models of chance and none of the errors is chance** (M). The NFA scale orders; it does not count. The operating point is set by underived constants (R, T₀, B, KMIN, merge radius), and "0 women missed" holds by margins of 0.08 to 0.99 (M §2, E §1).

I said in the report that form was the main thing missing and proposed remedies per class of error. The referees show that the classes share one cause upstream of form, and that several remedies I proposed (alignment, orientation signature, conditional grain null, hole filling on half-height sets) were measured by them and do not work. Round 2 is therefore a change of the model at M3, M5, M7, M8 and M9, not a list of patches. §8 says what will be built.

I do not claim any of the referees' in-sample counts as mine, and I will not adopt any constant value because it scored better in their sweeps (§6, point 3).

---

## 1. Checks made for this response

`work/resp1.txt`, delivered operator, nothing re-estimated:

- **(a) The frame (M §1a, S §2.9, P §A3): confirmed.** `temporal.nipple` puts the nipple of w21 `MLO_prior` at y = 1.4 mm of an image 285.9 mm high, against y = 178.9 mm on the recent image. Both time rules compared wrong places for that image, as M says. For w19 MLO the estimate is at y = 6.4 and 6.0 mm (top border) in *both* exams: wrong, consistently, so the time frame cancels but the two-view band of that woman does not. For w37 MLO it lies 1.2 and 9.3 mm from the image border. The frame has no validity test; that is an error of the operator.
- **(b) Border answers (E §3b): confirmed.** 31 answered calcifications in 23 images lie within 1 mm of the array border, scores 2.6 to 26.3, median 9.7: E's count exactly.
- **(c) Regions on priors (P §A2, M §1e): confirmed.** Nine women have a prior region scoring above 3 (w15 10.9, w14 6.6, w35 5.3, w26 4.7, w25 4.0, w38 3.5, w36 3.5, w21 3.3, w17 3.2). For w09 CC the operator answers a region on the prior (0.71) and none on the recent image at the target, where the calcium is larger.

---

## 2. Referee M (mathematics)

| M's point | Answer |
|---|---|
| §1a frame without validity check; wrong for w21 MLO | **Accepted, confirmed** (§1a above). K7. |
| §1b stability by score compares existence of groups; Prop. 9(a) removes 3 of 27 | **Accepted.** Prop. 9 is true and nearly empty for the reason given: the event it conditions on (a prior group is extracted) fails for 21 of 27 non-target groups. The report will state the rule's measured power, not only the proposition. K9, K23. |
| §1c "all k matched" tests "no new grain", not M8 | **Accepted.** K9. |
| §1c the z-test: centre 0 assumed, spread estimated mostly inside targets (58 of 87 pairs; 47 of 79 from three images), unchanged triples called increased about half the time | **Accepted as an error of derivation and of the report.** The selection effect was named in the report with the words "errs towards keeping"; its size (centre ≈ +4 for recent-selected pairs, so median z ≈ 1.8 for an unchanged triple) was not measured and makes the test nearly void in the direction that matters. The 11.9 of `time13.txt` (1) was not reported; it will be. See §6, point 5, for the one sentence I qualify. K9, K23. |
| §1d what follows from M8 is a question to the prior *image*; the simplest presence statistic fails because one free 15 mm shift is too free and many targets are on the prior | **Accepted, and I take the failure as a result:** registration to about 1 mm is a precondition of the time step, and "new" describes a minority of targets. K8, K9. |
| §1e group score not monotone in increase (w09 CC) | **Accepted, confirmed** (§1c above). It is the object problem. K1–K4. |
| §1 (i)–(iv) what M would do | (i) K7. (ii) the measurement of change at registered places, targets against non-target calcium: K9, built *before* any new time rule, as M asks. (iii) decision per object with null centre and spread from non-target calcium, n reported: K9. (iv) restated: K23. |
| §2 a calcification wider than B is counted by its fragments; "k ≥ 3" is not three calcifications | **Accepted.** M3 contradicts my own §1.1 (calcifications to several millimetres) and §1.2 (targets that are one or two objects). K1–K5. |
| §2 dispersion of counts quoted in its mild form (`disp1.txt`: 6.8–22.8 at r = 1–2 mm for S ≥ 0 and S ≥ 1.5; the report quotes s = −3, r ≥ 2 mm) | **Accepted; corrected** (§3 below, correction 9). The strong end is the evidence that one object gives several particles, and I had the number and did not draw the conclusion. |
| §2 radii 1 and 1.4 mm are not "the lexicon's notion" | **Accepted.** The radii were 2…10 mm in the first test and became 1…8 mm with the "finer radii" revision (`work/STATE.md` l. 29, 39, 47); the lexicon gives only the upper end. Corrected in the constants table; under K4 the question changes (objects, not maxima, within r). |
| §2 the fifth octave fails; one object or three is a contest of scores won by 0.33; a trim of 16 border rows flips two answers of w18; the 29 → 30 grain switch moves a score from 3.43 to 0.36 | **Accepted; these are the most damaging single facts in the reviews**, because they show decisions resting on things no part of the model calls a change of the image. K2 (object decided geometrically), K6 (continuous rule for b; trim test as routine). |
| §2 half-height components do not separate (leak in 12 target regions); hole filling will meet the same difficulty | **Accepted.** My proposal 2 is withdrawn in its half-height form; the body must be defined at its own scale by its border (K1). |
| §2 (i)–(vi) | (i) K1. (ii) K2. (iii) K4. (iv) K10. (v) K5. (vi) K6. |
| §3 Proposition 5 does not meet C2: a crossing gets T_L = min(a, b) | **Accepted: the sentence of §2.5 is wrong.** The proposition stands; its claimed consequence for crossings is the opposite of the truth under M1. Corrected (§3, correction 10). On the remedy see §6, point 7: P's measurement says the texture members are mostly not crossings. K15 builds T^× as a measurement on grains and strokes, as M asks. |
| §4 the pair null is not the confusion; pairing many-to-one; stage worth one false region | **Accepted.** One-to-one pairing follows from M9 and will be made (K11); the rule will be stated as what it is until M9 has content (K12, K13). |
| §5 Prop. 6's hypothesis is false inside an image; a conditional null is worse; the statistic is the limit | **Accepted.** My proposal 8 (calibration of the grain null) is withdrawn in the conditional form M measured (strokes 466 → 427 at equal cost). The second statistic of the grain (border sharpness, what lies under it) is K3 and K15. One reading I qualify: §6, point 6. |
| §6 score does not order below 4.2; allowance is an operating point; greedy passes are conditional; members of the centre disc ≠ members about the reported centroid (14 of 84 regions) | **Accepted, all four.** The report will say that the NFA scale is an ordering and that E_SINGLE/E_PAIR is a choice of operating point (K19, K23). Region and member set will be defined on the same disc (K19). |
| §7 δ: odds ratio not constant; "in paint" is not "calcium"; result turns on 0.11 at w09 MLO | **Accepted.** δ is not a derived prior. It is to be replaced by a property of the object (K3). If no replacement can be estimated without the paint's selectivity, I will say so and report the operator with and without it. |
| §8 table | Agreed line by line, including what each proposition "does not give". |
| §9 steps and constants that do not follow; rules entered after single errors (host condition, one-to-one matching, constellation rule, Fisher factor) | **Accepted.** The report declared two of the four; the next one lists all four. Sensitivity table: K20. Front-end class J sweep first: K20. Derivation of R and T₀: K21. |
| §10 errors one by one | I accept M's readings where they differ from mine (see §5 below for the list of my descriptions that were wrong). |
| §11 five hypotheses that failed | Taken as results; none will be rebuilt in the form M tried. |

---

## 3. Referee E (evidence)

| E's point | Answer |
|---|---|
| §1 the woman-level result rests on small margins; the test will not reproduce 0 / 3 | **Accepted.** The report said it of false regions and should have said it of missed women: w18 is diagnosed at 0.53, w03 at 0.99, w09 at 0.08 with a false region behind it. The next report gives the score distributions, the margin of every woman and a prediction of the four error kinds on 30 + 30 with its method. K19. |
| §2 T₀, R and B decide which women are missed; no sensitivity given; "by proof" for H₀ is not justified | **Accepted.** Prop. 4 covers the top maximum only; H₀ still changes which secondary maxima reach the particle stage. The sensitivity table goes into §3 of the report (K20); R and T₀ are to be derived by the routes E names (K21); §0 will name the women whose diagnosis depends on judgement constants. I will not move H₀ to 2.0 because it scored 3 / 14 / 0 / 2 (§6, point 3). |
| §2 the δ = 0 comparison in the report (5 / 17 / 1 / 5 against 4 / 18 / 0 / 4) was measured before the constellation rule | **Accepted; corrected** (correction 4). |
| §3a large obvious calcifications are not answered (26 strokes ≥ 1.5 mm, among them the missed target w18 CC at S = 2.07 and w09 CC at −4.4); the sentence on δ is true but misleading; objects over 2.8 mm are outside M3; vascular calcium is excluded by construction | **Accepted, all of it.** "A single object is not a group" was half the story: w18 CC is missed as a calcification. `PROBLEM.md` asks for vascular calcium in `mc` and the model has no step that puts it there. K1, K3, K17, K18. On "add an octave": declined, §6 point 1. |
| §3b border, axillary-fold and nipple artefacts; w10's false region includes a fold-apex answer (S = 19.3) and a skin-edge answer; the zone exclusion failed | **Accepted, confirmed for the border count** (§1b above). My §1.1 said the field was modelled; it was modelled for dead header rows only. The three remedies E names follow from the same argument as the skin margin and will be built (K14). |
| §3c stratified reading of answers away from paint (roughly 220–320 of 734 not calcium) | **Accepted.** I declined to estimate; E shows it can be done. K18. |
| §4 constants reproduce; several are less determined than §3 says; quantile levels and caps are choices | **Accepted.** Each E/T constant will be given with its bootstrap interval over women and the part that is a choice named (K22). SUP: no step turns 16.7 mm into 15; reclassed J unless K22 gives it a rule. The b fallback: E is right that the cited `mcmiss.txt` (14:06) is later than the constant (`work/lab/score.py`, 11:10); it was a judgement, checked afterwards. Provenance corrected (correction 7); the rule itself is replaced (K6). |
| §4 σ_S: 87 pairs are not one-to-one (43 are); 11.9 not reported | **Accepted.** K9 replaces the test; K23 reports both estimates. |
| §4 constants in the code but not in §3 (TB, SMIN, b = 0.6 at octave 0, floor 0.25, cap P_g ≤ 0.5, field constants, 24 level classes, erosion, GRID, RHO_MIN, constellation search radius) | **Accepted.** All go into the table with class and sensitivity (K22). |
| §5 tiny strokes: the null result holds, my explanation does not; 78 % lie within 1 mm of a larger stroke; the 108 isolated ones carry a small signal | **Accepted.** I wrote that the reader "had information these images do not contain"; nothing supports that, and `PROBLEM.md` (l. 16) already says what E, P (§A6) and S (§2.6) measure: dabs of the brush with nothing beneath. S's stack of 458 strokes (−0.015 ± 0.046 units, against +1.48 ± 0.36 for 0.2–0.3 mm) lifts my reservation about a joint statistic. The explanation is replaced; the 108 isolated strokes are examined separately (K18). |
| §6 the structure was selected with the region targets in view | **Accepted as a fact.** On the remedy (a frozen split) I answer in §6, point 2: K24. |
| §7 corrections | All accepted; list below. |
| §8 errors against the images: two additions (w10 is partly border and fold; w18 CC and most of w09 CC are missed as calcifications) | **Accepted.** |

**Corrections to the report (E §7 and others), to be made in the next version:**

1. The single-view "full" row 4 / 28 / 0 / 6 is in `grp7_KsigD.txt`, not `ablate7.txt`; the citation of `grp6_*.txt` in §4.2 is removed (older detector).
2. "119 of the 387 strokes inside target regions are smaller than 0.2 mm" gets a script.
3. "No change for σ_S below 13" is derived from w09's z, not read from `time13.txt` (3); stated as such, with the 11.9.
4. Each sensitivity entry states the stage at which it was measured; the ablations of `ablate7.txt` (13:18) predate later changes of `particles.py`, `groups.py` and `operator.py` and are re-run (K20).
5. `final_eval_KsigD.txt`, "14 images with a different number of regions": that run answered at log₁₀ 2 (22 false regions) while the cache lists groups from score 0 (28 false regions, `grp7_KsigD.txt`), which I believe is the whole difference, the centroids agreeing to 0.07 px. I have not verified it at equal thresholds and will (K20).
6. §4.3: 46 of 106, not 46 of 115. ρ: excess to about 2 mm. "Only 2 particles survive" (w11 MLO) gets a source. δ was estimated by a loop over all 152 images (same value on the 122).
7. b fallback: provenance as above.
8. Time and memory: the organiser's 50.5 s and 1.22 GB replace my figures from a six-fold parallel run.
9. §2.8 quotes the full range of `disp1.txt`, including the Pearson dispersions of 6.8–22.8 at r = 1–2 mm for strong particles.
10. §2.5: "this is how confusion C2 is met" is deleted; a crossing is credited with min(a, b).
11. Descriptions of errors corrected as in §5 below.

---

## 4. Referee P (the Proposer)

| P's proposal | What I will do, and why |
|---|---|
| **B1** one inventory of bodies per woman from the four images; identity by invariants (area, mass); decision on change; null from the reversed comparison | **Adopted as the plan of round 2** (K1, K8, K9, K10). Why: the invariance of the integrated excess under the direction of projection follows from M1, which I wrote and did not use; P's tables for w18 and w38 show four lists that are one list to about 10 %; the two coarse misses are a new entry and a grown one; and the reversed comparison (calcium does not disappear in two years, so apparent losses measure the error of the comparison) gives the time test a null estimated from the images with no constant searched, which is what M §1c shows the present z-test lacks. I will first reproduce P's tables with my own script, on bodies defined by their border and not by half height (P's own caution on rings and saturation; M's on leaks). Limits P states (no coarse landmarks in a woman; w11 not an increase by the paint; benign increases w23, w28) are taken as the test cases of K9 and K16. |
| **B2** answer pairs of views; a candidate opens a search in the other view's band with the tests of that band only; lone answers need far more evidence; a dilute group never alone | **Adopted in part.** The search in the band (view transfer) with its own number of tests: K13; I left it unbuilt because "the rule has to choose a place", and P shows the place is chosen by a body of equal area in two of the four cases. Pairing by invariants: K12. "Lone answers need more evidence" and "dilute never alone" are, as P says, read from the same 38 women; I will not enter them as rules on that reading. They will be adopted only as consequences of something the model states: for the first, the allowance split, which is an operating point to be chosen by `PROBLEM.md`'s order of criteria (K19); for the second, the tightness statistic of B5 (K16). |
| **B3** priors as the reference: in the woman, the same place two years earlier is the control; in the population, the prior groups' scores are the null for lone answers | **In the woman: adopted** where registration allows (K9); P's own H1 shows tissue does not register and I will not pretend otherwise for women without calcium landmarks. **In the population: reported, not used as a threshold** (§6, point 4). |
| **B4** edge width in place of δ; lucent centre as a property of the body; tracks and rods by element size and line length | **Adopted** (K3, K5, K17). Why: e separates painted from unpainted coarse particles at equal score (AUC 0.84 at widths ≥ 25 px; 18 % against 0.7 % painted by half of e, `/tmp/rp/h3/tables.md`) and says nothing for fine specks (0.48), which is exactly the range in which δ acts. It also removes the penalty for growing. |
| **B5** drop the crossing model; tightness on nearest-neighbour distances; anatomy zones; second view for dilute groups | **Adopted in part.** The orientation remedy is withdrawn (§6, point 7; §7). The nearest-neighbour statistic keeps the a-contrario form and will be built and measured (K16). Zones: K14. Second view for dilute groups: as under B2. |
| §A6 the arc of w34 CC may be the target's other projection | I will read the four images of w34 and say what I see (K13). |
| §A7 six measurements that failed | Taken as results. In particular H1 (tissue registration misplaces by 10–30 mm) withdraws my proposal 6 in its tissue-based form. |

---

## 5. Referee S (the Specialist)

The lab asked the specialist to check its reading of the false regions. Three descriptions were wrong and are corrected:

- **w34 CC, third region (2069, 1566):** I called it a weak group and a pair free-rider. It is a rim calcification about 2.3 mm across (S, M, P agree). It is both: one benign object counted as four members, *and* lifted by the pair.
- **w10 MLO:** not "weak grains beside a dense band". It is the axillary skin fold (S, P), with a fold-apex and a skin-edge answer among its members (E).
- **w14 MLO:** not simply "real calcium outside the target". It is a scatter of punctate particles immediately behind the nipple, the areola, a site of skin calcifications (S).

And the texture class has names: Cooper's ligaments in subcutaneous fat (w02 MLO), fibres converging under the skin (w09 CC), a septal net near the lower skin (w17 MLO).

| S's change | What I will do, and why |
|---|---|
| **A** objects before groups; rim and smooth round bodies are single benign objects and give no members | **Adopted** (K1, K4, K5). Designed on the 34 prior regions and the strokes, as S advises, and checked on the errors. The hard test S names is taken as the acceptance test: the rule must rest on a regular outline and a rim, never on size, and must not lose w18, w01, w09, w34 MLO, w08, w28. If form alone cannot tell the target of w18 CC from the old body of w18 MLO (S says they are two bodies of the same kind), the report will say that time on objects decides it and form does not. |
| **B** compare objects between exams; meaning of stability depends on form; a single new lobulated body is a candidate; fine numerous or linear groups are never removed for being stable | **Adopted** (K9, K10). The form-dependence of stability enters the model on S's authority (stability reassures for round and coarse forms, not for fine pleomorphic or linear ones) and is recorded as such in the provenance table; it corrects M8, whose sentence "groups of the prior exam are benign" is, as S says, a fact about the labels. Eight targets present on the priors (w15, w14, w17, w09) are the cases that must survive. S's caution that the single-new-body class rests on two women is noted: its false-alarm rate will be measured on the reversed comparison and on the women without targets before it is entered. |
| **C** contrast for calibre in place of δ, as a weight | **Adopted as a measurement to combine with P's edge width** (K3). S's own figure (AUC about 0.78; a three-compact-points rule removes 9 false and 10 found regions) says it is a weight and not a sieve; I will use it so. |
| **D** pair like with like, narrower band; a pair never makes a benign form suspicious | **Adopted** (K11, K12). The band can only narrow if the nipple estimate improves (K7). |
| **E** a test at the scale of the cluster, steered by the other view (w11 MLO) | **Adopted** (K13). Why: eight dots within 1.5 mm cannot be three particles separated at half height; a statistic of fine bright detail in a disc of 1–2 mm, tested only in the band opened by the other view, has a small number of tests and needs no particle. |
| **F** reject lines only on the signs of a vessel or of rods; do not fit on w28 CC | **Adopted** (K17). This answers my question of §7.3: my proposal 3 (reject aligned groups) is withdrawn. M's measurement agrees (alignment p ≤ 0.01 for two false regions and six targets). w28 CC will not be used to design the rule. |
| **G** name the places where non-lesions live | **Adopted for what the image defines geometrically** (skin line and its folds, nipple and retroareolar cone, pectoral edge in MLO): K14. One inference I do not take over: §6, point 8. |
| §2.8 two false regions not held against the operator (w34 CC second region, w28 CC); a missed target S cannot see (w03 MLO) | Noted with thanks. I keep counting them as the organiser does, since the target is the readers' outline; I will not design on w28 CC, and I record w03 MLO as a view on which effort is not to be spent beyond the transfer of K13. |
| "What I would not do" (discard by size; reject by alignment alone; lower thresholds for tiny strokes; relax "all members matched" while time is on scores) | **Agreed, all four.** |

---

## 6. What I contest, qualify or decline

1. **"Add an octave" (E §3a): declined, on M's measurement.** M built the fifth octave of my own construction (`reviews/M1/oct5_variant.md`): 5 / 17 / 0 / 4 / 34; no fragment group goes, neither coarse miss is found, and the one body that does absorb takes a found target (w27 MLO). E's alternative in the same sentence, a body-based detector, is what will be built (K1).

2. **"Freeze a development and evaluation split" (E §6): accepted in a weaker form, because the strong form is no longer possible.** I have read every error of all 38 women; no half of them is unread, and a split declared now would be a fiction for the existing structure. What can be done honestly, and will be (K24): (i) every new rule of round 2 is specified from the model and from material that holds no region target (the 76 priors, the paint, the women without targets), frozen in `work/STATE.md` with a time stamp, and only then run on the recent images; its effect is reported separately on odd- and even-numbered women, the even ones not having been used for any choice within that rule; (ii) every estimated constant is re-estimated leaving each woman out and the operator run on her with those values; (iii) the four rules already entered after single errors are reported with their counts on the other women. This measures the optimism of estimation and of the new rules. It cannot measure the optimism of the structure already chosen, and the report will say that.

3. **No constant will be moved to a value that scored better in the referees' sweeps.** H₀ = 2.0 gives 3 / 14 / 0 / 2 (E); TOL_V = 10 mm gives 4 / 14 / 0 / 3 (M); threshold step 1 gives 5 / 13; E_SINGLE / E_PAIR = 0.1 / 0.9 gives 6 / 9 / 1 / 1. Adopting any of these on those counts is search by the lab's own rule. The sweeps are evidence of fragility and go into the report as such. A constant changes only when a derivation gives its value (K21), and the derived value is then used whatever it scores.

4. **A threshold from the population of prior groups (P §B3): reported, not adopted as a rule.** P's own figures decide it: prior scores reach 10.9 and nine women have one above 3 (`work/resp1.txt`), while P names seven found targets that score below 3; the blunt version costs two targets. The distribution is nonetheless the honest statement of what the score does on negative exams, and replaces "one expected false region per woman under the nulls" in the report (K19).

5. **"Kept the one under which w09 MLO survives" (M §1c).** The sequence in the log is: `time13.py` printed 11.9, a spread about zero of a quantity whose median is +4.6; `time14.py`, written next, measured the spread about the median, 3.9. The first was dropped for the reason M gives in §11.3 ("3.9 is the right spread about a shifted centre"). I cannot prove a motive, and it does not matter: I did not draw the consequence that the test's centre is then wrong, and I did not report the 11.9. Both are errors and both are conceded above.

6. **"σ depends on more than the level" (M §5).** The measurement is accepted; the reading is qualified. A band-pass MAD that rises with "local texture energy" in that band is tissue structure entering the estimator, not a failure of the noise model M2, which is about quantum and electronic noise as a function of level and which M confirms (ratio 1.05 across grey level). What the measurement refutes is M4, the stationarity of the *grains of tissue* inside an image. The sentence "the same in every image, level and octave" will be restricted to the level. The consequence M draws (a conditional null does not help; a second statistic is needed) I accept.

7. **Crossings: the referees disagree, and the remedy should not rest on either reading.** M shows by algebra that a crossing of two fibres gets T_L = min(a, b). S reads the answers of w02 MLO as crossings of ligaments. P measured (H4) that the second line contributes a median of 0 at texture members, which are compact beads about 6 units above any line through them; and the "arms" proxies of M (≥ 0.5 in 8 of 15 false and 26 of 35 target regions) and of S (AUC 0.56) do not separate. So: my sentence about C2 is wrong and is withdrawn (M); the orientation signature I planned is withdrawn (P, S, M's proxy); M's additive reference T^× will be built once, as a measurement on the grains of unpainted images and on the strokes (K15), with P's AUC of 0.845 against 0.824 as the expectation that it changes little.

8. **"Answers near the edge are almost never on calcium" (S §2.3, from 2 % on paint at 2–6 mm from the edge, 16 % at 6–15 mm, 57 % deeper).** The fact is accepted; the inference is not safe. `PROBLEM.md` (l. 16) says bright objects near the skin line "were often left unpainted", so the fraction on paint by depth measures the annotators' habit as well as the calcium. Skin calcifications are calcium, and the goal asks for them in `mc` though not in regions. Place will therefore enter through the anatomy and through a null of its own per zone (K14), not through a weight estimated from the paint.

---

## 7. My own proposals of §7 after the reviews

| Proposal in the report | Status |
|---|---|
| 1. Form of particles | Kept, **after** the object (M: "form presupposes objects"): K5. |
| 2. Rim filling for absorption | Withdrawn in its half-height form (M `struct_groups.md`); becomes a property of the body: K1, K5. |
| 3. Alignment test | Withdrawn (S §2.5; M: six targets aligned at p ≤ 0.01). Replaced by signs of vessel and rod: K17. |
| 4. Group null on marks | Kept (M thinks it right): K16. |
| 5. View transfer | Kept, on objects and on a cluster-scale statistic: K13. |
| 6. Affine registration | Withdrawn for tissue (P H1); registration by calcium bodies where they exist: K8. |
| 7. Class-J sensitivity table | Kept and put first (M, E): K20. |
| 8. Calibration of the grain null | Withdrawn in conditional form (M `null_stationarity.md`); replaced by a second statistic of the grain: K3, K15. |

---

## 8. Commitments for round 2

Each is built, measured, and reported whether adopted or not. "Design material" means the 76 prior images (34 regions), the 1330 strokes, and the women without targets; the region errors on recent images are the check, not the design (S §3; §6 point 2). An item that cannot be built is reported with the evidence.

**The object (M3, M5, M7 rewritten)**

- **K1. The body.** A calcification is a compact bright set bounded by a border as sharp as the detector allows, of any width from a speck to the largest painted (about 5 mm), thin or not, with holes filled; it carries area, integrated excess (where not saturated), edge width and a rim indicator. The model states what tells it from a soft bright mass that carries calcifications (border sharpness; interior flat or rimmed against peaked). Measured: P's inventories of w18 and w38 reproduced by my script (stability of area over the four images); found fraction of the 276 strokes ≥ 1 mm and of E's 26 unanswered strokes ≥ 1.5 mm; S's 11 prior regions and the four fragment false regions (objects counted); the 12 target regions whose half-height set leaks and w27 MLO (must remain several objects).
- **K2. One object or several is decided by geometry, before any null.** The merge that keeps the highest score across octaves is removed. Measured: the w18 MLO and w18 CC flips of M §2 must not occur.
- **K3. δ replaced** by the body's edge width and contrast for calibre (P H3, S §2.3), entered as a weight estimated in closed form, with M's caution on the paint's selectivity addressed or stated. Measured on the strokes ≥ 1 mm, on the unpainted images, on w09 CC; reported with and without.
- **K4. Groups count objects**, not maxima. Measured: the triples (six targets and five false regions at k = 3, M §2) recounted in objects.
- **K5. Benign single forms**: rim or lucent centre; smooth round or oval dense body. Such an object gives no members. Acceptance test: S's must-not-lose list (w18, w01, w09, w34 MLO, w08, w28).
- **K6. Continuous rule for b** in small cells (shrinkage towards the finer octave) in place of the 30-grain switch; **stability under a trim of the border** (16 rows or columns) run on all 38 women as a routine test, with the number of answers that flip.

**Time (M8 rewritten on objects)**

- **K7. Validity test of the nipple frame** from M1 (on the skin line, near the level of the breast's centroid, the two exams of a view agreeing within the measured spread); fallback when it fails. Measured on all 152 images; w21 MLO prior, w19 MLO, w37 MLO named.
- **K8. Registration by matched bodies** (invariants first, then the common shift), where the woman has them; the nipple frame otherwise. Measured: residual of matched bodies against the 15 mm of the frame; number of women with usable landmarks.
- **K9. The measurement M names, then the test.** For painted targets and for non-target calcium (same women, priors, women without targets): the change between exams of area, contrast and number of objects at registered places. Null of "changed" from the reversed comparison (apparent losses, P §B1) and from non-target calcium, centre and spread reported with n. Then the decision per object (absent before; grown beyond the null; cluster with gained members), with stability exonerating by form as S §3 B states. Built only if the measurement shows M8 can carry it; if not, that is reported. Cases that must survive: w15, w14, w17, w09 MLO, w11.
- **K10. A single new or grown body as a target class** (w18 CC, w01 MLO), with its false-alarm rate on the reversed comparison and on women without targets measured before it is entered.

**Two views (M9 given content)**

- **K11. One-to-one pairing.** Measured end to end (M's harness: 4 / 14 / 0 / 3 / 33).
- **K12. Like with like**: bodies by area and integrated excess; clusters by number of objects and extent. A pair never raises a benign single form.
- **K13. View transfer**: a candidate of one view opens a search in the band of the other, with the tests of that band only; for bodies by invariants; for fine clusters by a statistic of bright detail in a disc of 1–2 mm without separated particles (S §3 E). Cases: w18 CC, w09 CC, w11 MLO; w03 MLO recorded as probably out of reach of it (band 43 mm off, P). I will read w34's four images and say whether the CC arc is the target's projection.

**Field, anatomy, texture**

- **K14. Field and mask**: the same margin at the field border as at the skin line; distance to air on the unfilled mask so that folds are edges; bright components touching the array border that are not the breast removed. Named zones defined from the image (nipple and retroareolar cone, axillary fold, pectoral edge in MLO), each with its own null. Measured: the 31 border answers, the fold answers of w10, w25, w22, the region of w10.
- **K15. Additive reference T^×** (M §3) built and measured on the grains of unpainted images and on the strokes. Expected to change little (P H4).
- **K16. Group null on marks, and tightness**: the local null conditioned on the surroundings' own grains (my item 4), and P's nearest-neighbour statistic in a-contrario form. Measured on the five texture regions and on the weak targets (w11 CC).
- **K17. Vessel and rod**: long thin very bright objects, two parallel walls, a track that continues outside the group, rods ≥ 0.5 mm wide: answered as calcium in `mc`, withheld from the group test. Designed on w12's painted track elsewhere, w36 CC prior, w23; not on w28 CC. Must not lose w15, w03 CC, w02 CC.

**Calcifications**

- **K18. The calcification goal judged on something**: found fraction by size including ≥ 1.5 mm; my own stratified reading of answers away from paint, with the sheets (E §3c); the 108 isolated tiny strokes examined; the explanation of the tiny strokes replaced.

**Decision, constants, evidence**

- **K19. Score and operating point**: score distributions of true and false regions and of the best region per woman; every woman's margin; the distribution of prior-group scores; a prediction of the four error kinds on 30 + 30 with its method; the allowance split stated as an operating point and chosen by `PROBLEM.md`'s order of criteria; region and members on one disc.
- **K20. Sensitivity**: the front-end class J constants swept on the delivered operator first (B, G₁, H₀, H₁, the lengths, RB, the mask, the fallback), then the table of all constants for the operator delivered in round 2, each entry with its stage; ablations re-run on the final code; the KsigD cache disagreement checked at equal thresholds.
- **K21. R and T₀ derived**: R as the range at which the K-function of tissue grains on the priors returns to Poisson; T₀ from the stability of the excess distribution. The derived values are used whatever they score. B: what its size follows from stated (the detector-limited width of a speck), or reclassed with its sensitivity.
- **K22. Constants table**: bootstrap intervals over women for every E/T constant; quantile levels and caps named as choices; SUP given a rule or reclassed J; the constants missing from §3 (E §4) added.
- **K23. The report**: the corrections of §3 above; Proposition 6 with its hypothesis stated as refuted and S as an ordering; Proposition 9 and the increase test stated for what they do; both σ_S estimates; the greedy extraction's conditional passes; all four rules entered after single errors; the error descriptions of §5.
- **K24. In-sample protocol** as in §6, point 2.

**Order.** K20 (front-end sweep) and K14, K7, K11 first: they change no model and remove known defects. Then K1–K2, on which K3–K5, K8–K10, K12–K13 and K17 depend. K9's measurement precedes any new time rule.

**What I will not do.** Add an octave. Discard by size. Reject by alignment. Lower thresholds to reach the tiny strokes. Move a constant to a better-scoring value. Enter "dilute groups never alone" or "lone answers need more" as rules read off these 38 women.

---

## 9. Files

- `work/scripts/resp1.py` → `work/resp1.txt`: the three checks of §1.
- Referees' files quoted: `reviews/M1/` (`sweep_downstream.md`, `time_exchangeability.md`, `presence_prior.md`, `struct_groups.md`, `null_stationarity.md`, `oct5_variant.md`, `variants.diff`, `nipple_check.txt`); `reviews/E_*.py`; `reviews/P1_*.py` (outputs regenerated in `/tmp/rp/`); `reviews/S_results/`, `reviews/S_fig/`.
- Lab logs quoted: `work/time13.txt`, `work/time14.txt`, `work/disp1.txt`, `work/final_eval_KsigD.txt`, `work/STATE.md`.
