# Review M (mathematics), round 2: reply to the rebuttal

I read `reports/RESPONSE_2.md` in full, then the three other reviews of this round (`REVIEW_P_2.md`, `REVIEW_S_2.md`, `REVIEW_E_2.md`), and the files the rebuttal cites against my proposals (`work/r3/resp2_checks.txt`, `work/r2/k13_transfer.txt`, `work/r2/k9_chance_x1.txt`, `work/r2/k10_new_x1.txt`, `work/r2/k9_log_X1d.txt`, `work/r2/k9_frame_X1d.txt`). Two computations are new, both on the lab's own files: `reviews/M2/reply_pi.py` (the share of chance registrations as a function of the registration NFA) and `reviews/M2/reply_t0_exptest.py` with its result `reviews/M2/reply_t0_exptest.md` (what the estimator of L14 returns). The second was run by a helper; its pooled counts per cell agree with those of my earlier T₀ run (102k / 270k / 369k grains in octave 0 at T₀ = 4), and I read its tables in full. I ran no operator and adopted no count.

Notation as before: a / b / c / d = target regions missed / false regions / women with targets missed / women without targets answered.

## 0. Summary

The rebuttal accepts nearly all of my findings, and I accept nearly all of its answers. The new rule of adoption (a statement first, a null that is measured on design material, the count reported and not deciding) is the right one, and the refusal to install anything on a count predicted by a referee, mine included, is what I asked for.

**I concede two points.**

- *§1.3, my sentence "where the level is not small, the prior carries no information".* It is wrong for the rule `old` and for the place. The director's §4 point 6 is right, and the lab's own table says more than he claims (§2 below).
- *§7, the statistic U₁ as a second test.* Withdrawn. The three measurements hold (§8 below).

**Seven points still stand.** None disputes an acceptance; each says that a commitment, as written, will not deliver what it promises. In order of weight:

1. **L14 does not define T₀.** The exponential is rejected in every cell of octave 0 at every threshold at which the tables can be estimated (4 to 5.5); it stops being rejected only where a few hundred grains are left. The estimator returns a sample size, not a property of the tail (§6).
2. **L3: π is a ratio of two rates, not the exchanged rate, and it is not small where the rule is used.** Near NFA = 1 between 0.2 and 0.4 of registered pairs are chance or wrong; the level 0.01 is reachable on 4 or 5 of 76 pairs. "Small" must be given a value before the run (§2).
3. **L13: the criterion cannot be met by a perfect likeness**, and a likeness cannot remove the pair that M9 is confused by (§4).
4. **L1: the null is not taken where the veto acts, and its adoption test has no power** (§1).
5. **L9: the grains implied by a flat body are not independent points**, so they cannot enter the count k of Proposition 8 (§5).
6. **L2: the clause "members inside one prior body are one object" still has no level** (§1).
7. **L6: the gain for w18 is the weight, not evidence**, and the score keeps a ceiling near 1 (§3).

## 1. Time: §1.1 and §1.2 (L1, L2)

**§1.1 → L1. Accepted**, with the order the lab chose: the amount at the place first, my member test as the stated fallback. The statement M8″ ("no more calcium than before") is the right one and it is better than what I proposed, because it does not need the members matched. The use as a veto only is right: S measured that benign calcium also increases (forward 95th percentile 0.68 against 0.25 reversed).

What still stands is about the null and the adoption test.

- *The null is not conditioned as the veto is applied.* The veto acts only on a group about to be dismissed. In the final run that is 7 groups on 76 recent images: 4 by the registered rule (w09 CC, w25 CC, w38 CC, w38 MLO; `k9_log_X1d.txt`) and 3 by the frame rules (w08 CC, w30 CC, w34 CC; `k9_frame_X1d.txt`). A group about to be dismissed has, by that selection, calcium at its place in the prior. The null "at every group place of the design material" is mostly places with no counterpart, where Δ is set by κ and by tissue. Its 0.95 quantile says nothing about the false-veto rate among right dismissals, which is the error L1 can make. The null should be the reversed comparison at the places the reversed rule would dismiss.
- *That sample is small, so the adoption test cannot fail.* With about 5 to 10 such places, 0, 1 or 2 false vetoes are all "within the binomial interval of 0.05" (at n = 10 and rate 0.05, two or more occur with probability 0.09). I would enlarge it with the matched bodies of registered design pairs (the lab has about 60 outside target regions), each a place where calcium is known to be present in both exams, and say now which rate is required of which sample.
- *The maximum over the zone costs power in proportion to the zone.* On an unregistered pair the zone is the frame tolerance, 15 mm, against 2 mm when registered: fifty times the area. Any benign body in it that holds more calcium than the lesion hides the growth. S's own table shows it: the lesion of w34 CC is not restored (−0.81) because a rim calcification lies in the search zone. So L1 will speak least where it is the only rule left (L3). The report should give, for the targets found on registered pairs, the veto's outcome with the zone of a registered pair and with that of an unregistered one. That measures the loss directly.
- *The two referees' statistics do not yet agree on w09 CC.* P's fixed window gives +3.3, +1.1, +1.3 at three radii on one transform and +0.9 on another, against a spread of 0.2 to 0.26, and P calls the case unsettled. S's k = 20 was chosen after k = 4 failed a check. The lab takes neither constant, which is right. The expected return of w09 CC is therefore a prediction of L1, not a known fact, and should be reported as one.

**§1.2 → L2. Accepted.** The proved count, P_c out, the proof by a union bound or BK with its hypotheses: all as asked.

One thing stands. "Recent members inside the extent of one prior body are one object" is a dismissal ("one old calcification seen as several") and has no level in L2; the director says the clause "goes either way" for w38. It can be given one. Under the null that the group is new and independent of the prior, the probability that its place falls within the extent of a prior body of radius at least a is at most the number of such bodies in the prior zone times π(a + RES)² over the zone's area, plus the chance-registration term of L3. That is one event with a computable probability, and for w38 (a body of radius 1.2 mm, a pair registered at NFA 3.6·10⁻¹⁰) I have not computed it; from the number of bodies of that size in a breast I expect an order of 0.01 to 0.05. Then her dismissal is proved or it is not, and the answer does not depend on which count the code happens to make. L1 remains the guard for the opposite error, a new cluster at an old calcification.

## 2. §1.3: the switch (L3), and what I concede

**Conceded.** I wrote that where the level is not small "the prior carries no information". The lab's own chance table refutes that for `old` (`k9_chance_x1.txt`): against the priors of the 37 other women `old` fires on 6 of 2331 groups (0.26 %), against the own prior on 5 of 63 (7.9 %). So about 3 % of its dismissals are chance. `old` is a registration of the group itself, and it is informative about presence. For `stable` the same ratio is 23 of 2331 against 2 of 63, about 0.3, on two events: that rule is weak, and it is the one that holds w30 out. And S's amount separates w08 CC on a pair that does not register (0 of 83 null places above it). So a comparison at the scale of the place is justified on unregistered pairs, as §4 point 6 says. What was wrong with `old` at w08 CC was §1.1 (present is not unchanged), not the lack of a registration. The consequence I drew, frame rules `never`, was too strong for `old`.

**L3 accepted, with three things that stand.**

*(a) π is a ratio.* L3 defines π correctly ("the probability that a pair registering at that NFA is a chance registration") and then estimates it "from exchanged pairs". The exchanged pairs give only the numerator. By Bayes, π(x) = p₀·F_exch(x) / F_own(x), where F is the share of pairs registering at NFA ≤ x and p₀ ≤ 1 is the share of own pairs that behave as exchanged ones. My own wording in §1.3 ("the foreign-pair rate at the pair's NFA") was loose in the same way. From the lab's file `k10_reg_x1.pkl` (76 own pairs, 2812 exchanged; `reviews/M2/reply_pi.py`):

| NFA ≤ x | own pairs | exchanged pairs | π, with p₀ = 0.61 (estimated at x = 1) to p₀ = 1 |
|---|---|---|---|
| 1 | 34 | 256 (9.1 %) | 0.12 – 0.20 |
| 0.1 | 19 | 52 | 0.045 – 0.074 |
| 0.01 | 11 | 7 | 0.010 – 0.017 |
| 0.001 | 5 | 1 | 0.003 – 0.005 |
| 10⁻⁴ | 4 | 0 | not measurable: 0 of 2812 bounds it by about 0.02 |

These are cumulative. A pair "registering at that NFA" needs the local value, which is larger: in the decade (0.1, 1] there are 15 own pairs and 3.4 to 5.5 expected chance ones (π = 0.22 to 0.37); in (0.01, 0.1], 8 own pairs and π = 0.09 to 0.15; in (0.001, 0.01], π ≈ 0.02 to 0.03.

*(b) The exchanged pairs under-estimate the error, by the lab's own table.* A pair can register rightly as a whole and wrongly at the place. In `k10_new_x1.txt`, bodies of 1 mm² or more, which the detector rarely loses, are called new (rule NEW, outside target regions) on 9 of 21 comparisons at NFA in (0.01, 1], and gone on 5 of 16; at NFA ≤ 0.01 the figures are 0 of 37 and 1 of 40. So above 0.01 between 0.3 and 0.4 of the member-level statements about large bodies are false, more than π from exchange. The level of a member-level statement should be measured this way, on what the rule says about design bodies, with π from exchange as its lower bound.

*(c) "Where the level is not small" needs its number now.* With the present level 0.01, P_e + π admits pairs with NFA below about 10⁻³: 4 or 5 of 76. The four registered dismissals then stand at about 0.1 (w09 CC, NFA 0.042, the wrong one), about 0.02 to 0.03 (w25 CC, NFA 0.0084, a right one), and below what can be measured (w38, twice). Any threshold between 0.03 and 0.09 separates the wrong dismissal from the right ones on these women. That is exactly the kind of choice that must be written before the run, with its reason, and I would not take it from this table. Below 10⁻⁴, where w18 and w38 lie, π rests on a model of the tail of the exchanged NFA (it falls about as x^0.8 over three decades) and not on a count; the report should say so.

## 3. §2: the new body (L6)

**Accepted.** The weights 1/(i(i+1)) are valid: they depend only on the recent image and sum to less than one. q as a function of size is what I asked.

What stands is arithmetic, so that the new score of w18 is not read as a margin. Her body is the largest of 8, so its weight goes from 1/8 to 1/2: +0.60. For bodies of 3 mm² or more at NFA ≤ 0.01 the lab's table has 0 of 20 forward outside targets and 0 of 21 reversed. With the lab's estimator (k + ½)/(n + 1):

| how q is counted for ≥ 3 mm² | q | w18's score at weight ½ |
|---|---|---|
| forward only, 0 of 20 | 0.024 | 0.72 |
| both directions, 0 of 41 | 0.012 | 1.02 |
| both, the ring piece of w18 (3.16 mm²) counted as false new, 1 of 41 | 0.036 | 0.54 |

The score has a ceiling of log₁₀(0.25·(m + 1)) for m design bodies in the size class and none new: 1.0 at m = 41, and 2 only at m ≈ 400. So w18 moves from 0.13 to between 0.5 and 1.0, of which 0.6 is the weight, and stays within the turnover E measured (s.d. 0.54). The director says the design bodies cannot give a margin; these are the numbers. Stratifying by size also divides the sample: counted forward only, q for a large body with none new (0.024) is the pooled 1.5/65 again.

One caution on "both directions". The reversed rate estimates registration error, detection loss and real disappearance; the forward rate adds real benign appearance. They need not be equal, and S measured that benign calcium increases more than it decreases. Pool them only if the two rates agree within their intervals in each size class; otherwise use the forward one.

## 4. §3: two views (L13)

**The facts are accepted by the lab, and I accept that my pair condition is not installed on its predicted count.** Two things stand.

*(a) The criterion of L13 cannot be met by a perfect likeness.* It asks that at least 0.9 of design-same pairs pass and at most half of exchanged pairs. But the "design-same" pairs are not all the same structure: some are chance pairs within the woman's own exam. Their share c is the exchanged rate over the own rate. On priors there are 12 own candidate pairs in 38 exams (0.32 per exam) and 111 exchanged in 1406 (0.079): c ≈ 0.25. On recent exams, 20 in 38 against 210 in 1406: c ≈ 0.28 (`reviews/M2/pair_stage.md`). A likeness that passes every same structure and half of the chance pairs passes 1 − c/2 ≈ 0.875 of the own pairs. So the rule rejects the ideal statistic, or passes one by the luck of 12 pairs. The criterion should be on the estimated rate for same structures, (p_own − c·p_exch)/(1 − c), with its interval.

*The sample.* The rule needs 20 design-same pairs. There are 12 on the priors. Of the 20 on recent exams, those that join target groups are not design material; I did not count the rest. I expect the count to fall short, and "not installed" to follow from the sample and not from the likeness. If so, the lab should say now what becomes of M9.

*(b) A likeness removes a wrong partner; it cannot remove a right one.* Of the four false regions the step makes, three are a group joined to another structure (w23 CC and MLO; w34 CC, a rim arc joined to the lesion), and a likeness can refuse those. The fourth, w12 MLO, is one vessel truly seen in both views, and it passes any likeness, as a lesion does. For that kind, "seen in both views" is evidence that the group is real calcium and no evidence that it is a target. M9 should say which of the two the pair is evidence of, and the restated Proposition 12 should take its rate from the own design pairs, not from the exchange: on priors the step creates 5 pair-only regions in 38 exams (0.13 per exam, interval about 0.05 to 0.26) against 0.04 by exchange. That is still within E_PAIR = ½, by a factor of 4 and not 10. What decides w12 is then L12, which the director expects to fail there; so w12 stays a false woman by a cause the model names, and that is an honest state.

## 5. §4 and §5: objects, groups, body (L8–L12)

**§4.1 → L2, L8, L9.** L8 (fragments around a lucent centre are one object) accepted as written, with its false-join test.

L9 stands as the weakest derivation of the list. A body below the 0.05 quantile of height for its width "counts in the group test as the number of solid grains its area and height imply". Proposition 8 computes the probability that k independent points of the local null fall in a disc; each added point multiplies it by (r/R)², about 1/25 for a 4 mm group, or 1.4 units of score. The grains implied by one body are not k independent events of that null: under it a flat bright patch is one event, with the probability its body test gives. Counted as k points it becomes a significant group by itself, and P counts 25 of 155 large strokes outside targets as flat (11 on recent images), which the director already expects to strain the allowance. The statement of the model can be kept and the count left alone: flatness is evidence by degree, with the rate measured on design bodies (25 of 155 = 0.16, a factor of about 6, or 0.8 units), entered as a weighted test under L18. Then w01 MLO is reported with what that gives, and the error of an implied count is not carried into an exponent.

**§4.2. Accepted**: my failed hypothesis closes the gate on single members.

**§4.3 → L11, L12. Accepted**, and E's distinction at the cut (censoring for grains, no skin zone for groups) is better than my "same margin". On the strip, one clarification of direction. I proposed a third *null* under which aligned points are less surprising, P = (r/R)^(k−1). L12 calls it "a strip family … with its tests counted". The lab's condition is the right one and improves on mine: a line of marks with no carrier is suspicious (the target of w15 MLO is such a line), so the strip null should apply only when the continuation test finds a carrier. As a null it then needs no counting; as an extra family of tests it would add answers, which is not what I meant.

**§4.4. Accepted.** The check reads `k21_R_x1.txt` as 11 groups with m = k, 8 answered, 6 answered in targets. By the same list 8 of the 11 lie in targets (6 answered, 2 not), so the summary line's second "8" may be that count and not a printing error. Either way one sentence in the report settles it.

**§5 → L10. Accepted.** One link to §6: "G₀ … estimated by the estimator of L14" inherits the defect of L14. The pooled tail of S_G follows exp(−t) up to t = 3 and is heavier beyond (1.6 times at 4, 48 times at 10; my §5), so the fit to the exponential gets worse as the threshold rises, not better.

## 6. §6: front end (L14–L16)

**L15 and L16 accepted.** On §4 point 1 of the rebuttal: my T₀ rows were run with b₀, τ and G re-estimated by copies of the lab's scripts, and I agree that E's rows with the delivered tables are an upper bound of the fragility. With re-estimation the count still moved (4 / 11 / 0 / 2 at 4.5, 5 / 13 / 0 / 3 at 5), through marginal groups and the registration switch.

**L14 stands as a defect.** "The smallest threshold at which the exponential law of the excess is not rejected at 0.05 in any cell."

I had the test run on the final cache, on exactly the tissue grains the lab's `k21_shape.py` uses (76 prior images, more than 8 px from paint), for T₀ from 4 to 8 (`reviews/M2/reply_t0_exptest.md`). The excess of each image is divided by its own mean and pooled per cell; the test is Kolmogorov–Smirnov with the p-value by simulation of the same procedure.

| | T₀ = 4 | 4.5 | 5 | 5.5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| cells rejected at 0.05, of those that can be tested | 6 of 6 | 6 of 6 | 6 of 6 | 5 of 6 | 5 of 6 | 1 of 4 | 1 of 2 |
| pooled grains in cell (0, T15), images with N ≥ 30 | 270 291 | 122 801 | 52 215 | 21 693 | 8 878 | 874 | 0 |
| KS distance D in cell (0, T15) | 0.016 | 0.004 | 0.008 | 0.017 | 0.020 | 0.037 | – |
| grains with normalised excess ≥ 8 in cell (0, T8), observed / expected | 84 / 33 | 52 / 12 | 29 / 3.9 | 12 / 1.0 | 1 / 0.1 | – | – |

- *Where the tables can be estimated, the exponential is rejected.* The lab's estimator of b₀ needs 10 prior images with N ≥ 30 in each scoring cell; cell (1, T8) has 17 at T₀ = 5.5 and one at 6. From 4 to 5.5 every cell of octave 0 is rejected (p < 0.002 to 0.02), and in octave 0 the count of excesses beyond 8 scales is 1.7 to 12 times the exponential one at every T₀.
- *The misfit does not shrink with T₀.* D, which does not depend on the sample size, is smallest at 4.5 in octave 0 and grows again above it; the ratio of observed to expected large excesses in (0, T8) rises from 2.5 to 12. The tail is heavier than exponential at every threshold, which is why the lab pooled a shape G in the first place.
- *Non-rejection, where it occurs, is the sample size.* The first cell to pass is (1, T8) at 5.5, with 379 grains from 11 images. The law at T₀ = 4, rejected in all six cells at full size, is rejected in only 6 to 9 % of subsamples of 379, and in 4 to 25 % at the size at which each cell first passes. The cells that "pass" at 7 and 8 are those left with a few hundred grains, and two to four cells have no image to test.

So the estimator returns no value in the range where the operator can be built, or a value set by how many grains are left. This is the plateau argument again in another form: E showed there is no plateau, and there is no exponential regime either.

**What I would do.** The operator does not assume an exponential excess; it assumes one shape G per cell and one scale per image. T₀ should be judged by that hypothesis and by what it is for.

- The test that matters is the calibration of Proposition 6′ on material outside the fit. It holds at all three thresholds I ran (0.37, 0.42 and 0.42 fine tissue objects per image against the bound 0.86).
- Stability is measurable: the score of the same grain under T₀ and T₀ + ½ with re-estimated tables (median shift −0.01 at 4.5 and −0.11 at 5; 5 to 95 % within ±0.6).
- Within [4, 5.5] nothing in the model prefers a value. T₀ is then class J, and its effect is carried in the ranges of L17. I do not ask for 4.5; the director is right not to move it for its count.

Two facts the lab needs for L14, L16 and L17 ("T₀ one step either way with its tables"), from `reviews/M2/t0_final.md`:

- *No step below 4 can be taken from the cache.* The second-fibre correction and the bodies exist only for grains with W ≥ TB = 4. The values of b at T₀ = 3 and 3.5 in the lab's `k21_front` mix corrected and uncorrected T, and E's row at 3.5 changes T₀ alone (`reviews/E2_sens_setup.py`), so it has the same mixture besides the delivered tables. A downward step needs TB lowered with T₀ and the front end rerun.
- *`r2_tables.py` stops above 4* on a coarse cell that cannot be estimated (KeyError). At T₀ = 6 the scoring cell (1, T8) has one prior image with N ≥ 30.

## 7. §7: the decision (L17, L18)

**L17 accepted.** E's two estimates of the probability of at least one missed woman in 30 (0.22 from perturbed margins, 0.375 from 0 of 19) bracket my "one to three of thirty" from below; all three say the same thing about "0".

**L18 accepted**, with one request. About twenty commitments will each be tested on design material at its own 0.05, and several of them add or restore answers (the veto of L1, the share of new members of L7, the count of L9, the likeness of L13). A null that holds on design material controls each step alone. The three allowances E = ½ already sum to 1.5 false regions per exam. I ask that every step that can create or restore an answer take a stated share of a total fixed now, by the same weighted Bonferroni that L18 prescribes for factors.

## 8. U₁: withdrawn

I proposed deriving the fine-detail statistic U₁ as a second test in the partner's band, because it ranks 26 of 34 found targets first in their band. The evidence against it holds.

- `k13_transfer.txt`, read line by line: on priors, 11 answers face an empty band, 6 transfer, 2 on paint; on recent exams, 18, 2 and none in a target region. The two cases the test was meant for do not respond: the answer of w11 CC gives 1.54 in the MLO band, and the transfer from w08 MLO lands away from the CC target.
- P §4.2: the false group of w13 ranks first of 197 and the true group of w31 CC 196th of 254.
- My figure was circular. The 34 targets were found by the same fine detail that U₁ measures, so their rank in their own band is not evidence about targets that were not found.

I agree with the director's wording for w11 MLO: unreached, not out of reach.

## 9. The remaining items

| my finding | the answer | my position |
|---|---|---|
| §8, the report against its files | all accepted (§2 of the rebuttal) | nothing stands |
| §9, §10, propositions and constants that do not follow | accepted; estimated or classed J | nothing stands beyond L14 (§6) |
| predictions I made in-sample (§4 point 8) | recorded, nothing adopted on them | agreed; that is their status |
| the three withdrawn statements of the report | withdrawn | agreed |

## 10. Corrections to my own review

- §1.3: "the foreign-pair rate at the pair's NFA" should read "the share of chance registrations among own pairs at that NFA" (§2 (a) above).
- §1.3: "the prior carries no information" is wrong for `old` and for the amount at the place (§2).
- §7: the proposal on U₁ is withdrawn (§8).
- §4.3: the strip is a null, to be applied only where a carrier is found (§5).
- §4.4: both figures, 6 and 8, are in the lab's list (§5).

## 11. Files

- `reviews/M2/reply_pi.py`: π by NFA from `work/r2/k10_reg_x1.pkl`.
- `reviews/M2/reply_t0_exptest.py`, `reviews/M2/reply_t0_exptest.md`: the test of L14 on the final cache.
- Earlier files cited: `reviews/M2/t0_final.md`, `reviews/M2/pair_stage.md`.
