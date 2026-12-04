# Review P, round 2: reply to the rebuttal

Reviewer P, 22 November 2026. I have now read `reports/RESPONSE_2.md`, the three other reviews of this round where they touch my findings (M §1.1, §1.2, §4.2; E §3, §5d, §6, §7; S §2.1, §2.2, §2.7, §3), and the lab's entries on K12 in `work/STATE.md`. Three small measurements and five crops were made for this reply. `bash reviews/P2_figs.sh reply` regenerates them into `/tmp/p2/reply_*.txt` and `/tmp/p2/R_*.png` (run again after writing: the three tables come out identical).

## 0. In short

- **I accept the director's answer on every one of my findings and proposals.** On two points the director corrects me, and I accept both: my account of why K12 was not installed (§7), and the level at which my own amount was evidence (§1).
- **Three of my own statements are weaker than I wrote them**, by measurements made for this reply:
  1. My amount (the unthresholded top-hat at the matched place) does not separate the wrong dismissals from the right ones. It gives +1.6 spreads at w30 CC, where the image shows three unchanged specks, against +2.0 at w08 CC (§1).
  2. w01 MLO is flat for its size only at the edge of the director's criterion: 4 % or 8 % of like strokes outside targets are flatter, depending on whether the earlier exams of two target lesions count as design material (§3).
  3. The share of members called new does not separate targets from other groups on the registered pairs (10 of 15 against 7 of 10 are four-fifths new or more), so I expect L7 to find no factor (§2).
- **Four points still stand, each about how a commitment is specified, none against it**: the two zones of L1 need two nulls, and Δ needs a value when the prior holds nothing above κ (§1); w38 is a lucent-centred ring and belongs to L8 before L2 (§1); the pair of thin lines in L12 is a construction I already tried (§4); the amount as a likeness between views will probably fail L13's own rule (§5).

## 1. Time (§1.1, §2.2) → L1, L2, L3: accepted

The director takes the statistic in S's thresholded form and not in mine. My own table says that is the right choice, and I should have said so in the review.

**The unthresholded amount is not a test.** I wrote "about two spreads". In ranks, w08 CC is 6th of the 70 benign pairs at R = 2 mm, and the 90th percentile of the absolute benign ratio is 2.2 / 2.5 / 1.7 spreads at R = 2 / 3 / 4 mm. For this reply I measured the three right dismissals I had left out (`reply_dismissed.txt`, `reviews/P2_reply_dismissed.py`; places matched through the painted strokes and the operator's marks of the two exams):

| dismissed group | right or wrong | pair | my amount now against then, in benign spreads, R = 2 / 3 / 4 mm |
|---|---|---|---|
| w09 CC (900,194) | wrong | registered | +3.3 (+0.9 on the raw image) / +1.1 to +1.3 / +1.1 to +1.3, depending on where the window lands |
| w08 CC (2806,1210) | wrong | not registered | +2.0 / +1.7 / +0.6 |
| w34 CC (1766,1647) | wrong | not registered | within the spread |
| w30 CC (1348,839) | right | not registered | **+1.6** / +0.9 / +0.1 |
| w25 CC (2100,1234) | right | registered | +0.1 / −0.1 / −0.4 |
| w38 MLO (2302,2666) | right | registered | −0.6 / 0.0 / −0.5 |
| w38 CC (1855,2885) | right | registered | −1.1 / −0.6 / −1.0 |

At w30 CC the two crops show the same three specks in the same arrangement (`R_w30_CC_recent.png`, `R_w30_CC_prior.png`). The +1.6 comes from tissue: in the recent exam the brightest speck lies on the edge of a bright blob about 2 mm wide, which a top-hat of radius 2.3 mm passes. So a sum without a level counts tissue, as S says of k = 4, and the κ of L1 is needed. The thresholded forms in my own helper's table agree at w08 CC: +2.7 in ln at R = 2 mm (1 of 52 benign pairs larger) and +3.3 at R = 3 mm (3 of 56) (`/tmp/p2/mass/RESULT.md`).

Two points on L1 as written stand.

1. **Two zones, two nulls.** L1 takes the largest amount in a zone of RES (2 mm) where the pair registers and of the frame tolerance where it does not, and one null "at every group place of the design material". The statistic does not have the same law in the two cases. With a zone of 15 mm S finds a null whose 95th percentile is −0.06, because the zone nearly always holds the place itself and more. With a zone of 2 mm the comparison is close to the matched place, where the benign ratio is centred on zero with the heavy tails above. A quantile pooled over both lies between the two laws: too high for the unregistered pairs and too low for the registered ones. S's figures for the right dismissals on registered pairs (w25 CC −0.48, w38 −1.02 and −1.31) were measured with the 15 mm zone and will move towards zero with the zone of L1 (my matched-place values above are 0 to −0.3 in ln). I ask that the reversed null be calibrated and its false-veto rate reported by class of zone.
2. **Δ when the prior holds nothing above κ.** In my thresholded sums the amount was zero or negative in 15 to 36 of the 70 benign pairs, depending on the form. With a zone of 2 mm this will be common, and it is the case of interest (S: at w08 CC "the prior holds no discrete calcification at that place"). The entry should say what Δ is then, in both directions of the comparison, before the run.

**w34 CC** remains the one wrong dismissal without a measured remedy: within the spread on my amount, −0.81 on S's (the rim lies in the zone). L1's expectation leaves it out, rightly. It rests on L3 and L4, where the director names it.

**w38 belongs to L8 before L2.** The two dismissed groups of w38 are one lucent-centred ring calcification, about 2 mm across, seen in both views (`R_w38_CC_recent.png`, `R_w38_CC_prior.png`, `R_w38_MLO_recent.png`). The reader painted it as one stroke in each exam (CC 4.02 mm² now, 4.44 before; MLO 4.17 and 4.77). The operator marks three pieces of its arc now and one before. M shows that under the proved count she returns as a third false woman, and the director does not know whether she stays dismissed under L2. The image says she is not a group in the recent exam alone, which is the statement of L8. I would add both places to L8's positive cases (she is a woman without targets, so design material) and build L8 before judging L2 on her.

The count of strong pieces with its spread, the trace level tested in L3: accepted.

## 2. Promoted members (§1.2, §2.4) → closed as a gate, L12 as a carrier: accepted

I did not propose the gate that M §4.2 closes, and M's table confirms the fact from another count. M has 10 of 14 false regions and 8 of 34 true ones with at most one member passing by itself. I have 9 and 6. The difference is the three answers that are no group (the rim of w34 CC, and w18 CC and MLO), which M counts and I left out.

One consequence for L7, from the lab's records (`reply_new_promoted.txt`, `reviews/P2_reply_new_promoted.py`). Of the 29 recent groups that reached the registered rule, 16 are in targets and 13 outside, and 4 are all old and dismissed (w09 CC in a target, three outside). In the rest most members are called new, in targets and outside alike: four-fifths or more of the members are new in 10 of the 15 remaining groups in targets and 7 of the 10 outside. The false groups made of promoted members are called new: w09 CC (1812,1463), six promoted, five new; w17 MLO (1501,1854), six of seven promoted, seven new; w28 CC (2184,127), eleven of twelve promoted, eight of eleven new, where E sees the row in the prior. Outside targets the share of new members rises with the share of promoted ones (rank correlation +0.62, n 10; +0.23 in targets). This is 26 groups on these women (three of the 29 have no member record), not a null. It says what L7 will probably find, and that "new" should be counted apart for members that pass by themselves and for promoted ones.

## 3. The third dimension (§1.3, §2.1) → L9: accepted

The rule of L9 is the 0.05 quantile of height for width on design bodies. On the drawings (`reply_height_rank.txt`, `reviews/P2_reply_height_rank.py`), among strokes of like area outside targets:

- 5 of the 26 large target strokes (1.5 mm² or more) are below the 0.05 quantile (w11 CC, w07 CC, w08 MLO, w03 CC, w01 MLO), and 10 of 26 below the 0.10 quantile. The fifth is w01 MLO, and only with the reference of the next line.
- w01 MLO is at 0.041 when the earlier exams of the lesions of w03 and w09 are left out of the reference, and at 0.079 when they are in. Those three prior strokes (H 0.40, 0.49, 0.55) are flat because they are the same aggregates one exam earlier.

So my "0.57 against 1.3 to 2.0" compared w01 MLO with the middle of the distribution. Against the tail it is at the edge, and the director's "expected: w01 MLO, if…" should be read as uncertain on my own numbers. I ask that the law be fitted with and without the priors of women with targets, and that both be reported. The same holds for the test on the 76 priors: an aggregate answered on the prior of w09 or w03 is the lesion earlier, not a false region of L9.

## 4. The vessel (§1.4, §2.5) → L12: accepted

L12 names two constructions for the tube: the residue between openings of about 0.7 and 3 mm, and "the pair of thin lines 0.6 to 2 mm apart". The second is among what I tried and reported as failed (§4.5 of my review, `/tmp/p2/vessel/RESULT.md`): with a lumen required between the walls, the paired run is 2.9 mm (median) at the vessel sites and 3.7 mm at the targets; w28 CC has 2.9 mm of paired run against a single line of 20 mm, and w12 CC (3320,2846) has none. The second wall is too faint or not separated at this resolution. The band residue is the construction I did not try, and the one I would build first.

The continuation test against other orientations about the same group is the right form: my absolute version stood at 31 % of random discs. I accept that my "90 % on one line of 8 mm" is not installed and that w28 CC is not designed against. By the lab's record and E's reading, w28 CC is an old row of weak marks called new, so it is a case for L3 and L7 more than for L12.

## 5. The two views (§1.5) → L13: accepted, with a prediction

L13 conditions a pair on a likeness only if 0.9 of the design-same pairs pass and at most half of the exchanged ones. My measurement of the amount from the image, on the 19 target lesions: within a factor 2 between the views in 13 of 19, range 0.13 to 4.8 (`/tmp/p2/axis/RESULT.md`). A bound that passes 0.9 of true pairs is then wider than a factor 2, with the extreme pairs at 1/7.7 and 4.8. I did not measure exchanged pairs. I expect the amount to fail the rule, and I would rather that were known before the run than read as a new negative.

## 6. Evidence by degrees (§2.3) → the rule of adoption, L18: accepted

The condition the director adds (multiply only where independence under the null is measured, otherwise a weighted Bonferroni) is my own limit, and I accept it. One remark: a valid null is necessary, and under a weighted Bonferroni a step with a valid null and no power still costs the others. Entries L8 and L12 name their positive cases on design material; L1 and L9 do not. S's review gives L1 one (single strong calcifications outside targets, forward against reversed), and the priors of w09 and w03 are one for L9, counted apart.

I accept that no level is taken from my tables. My spreads come from the lab's 70 matched bodies, 10 of which E finds in target regions, so they are not design material either.

## 7. The previous Reviewer P's proposals (§3): corrected on K12

The director is right. The entries of 00:36 and 00:41 give the reason before and after the run: the bound rests on six design pairs, half of the 16 target pairs fall outside it, a real pair that fails loses its whole lift, and w31 is found only by her pair. I gave the bracketed clause ("installed only if it also FINDS something") as the whole reason and left out the rest, and my remark that the result "was better than the operator reported" read as if a better count had been refused for no cause. I withdraw both.

What stands is what the director accepts: K12 was built in eight minutes on six pairs, and "loses its whole lift" is the form of a hard gate. I also accept that the pattern does not describe K6, K21 and K15; I had not claimed it of them.

## 8. What I cannot reach (§1.6) and routes closed (§4): accepted

On the five closed routes, nothing to add. On w11 MLO and w03 MLO the director does not take my "cannot reach" and will count the places of the design material that score as they do (L17). That is a better answer than mine.

## 9. Files

- `reviews/P2_reply_dismissed.py`, `reviews/P2_reply_height_rank.py`, `reviews/P2_reply_new_promoted.py`; `reviews/P2_figs.sh reply`.
- Outputs: `/tmp/p2/reply_dismissed.txt`, `reply_height_rank.txt`, `reply_new_promoted.txt`; crops `/tmp/p2/R_w30_CC_recent.png`, `R_w30_CC_prior.png`, `R_w38_CC_recent.png`, `R_w38_CC_prior.png`, `R_w38_MLO_recent.png`.
- Not checked: the other reviews beyond the sections named above; anything of the commitments L1 to L20, which are not yet built.
