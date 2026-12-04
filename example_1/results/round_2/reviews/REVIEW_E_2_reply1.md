# Review E, round 2: reply to the rebuttal (`RESPONSE_2.md`)

I read the rebuttal in full, the lab's new checks (`work/scripts/resp2_checks.py` → `work/r3/resp2_checks.txt`), and the other three reviews of this round with the material they cite where it bears on my findings (`reviews/M2/t0_final.md` in particular). `operators/final/` is unchanged. Every remedy I asked for is answered by a commitment for round 3 (L1–L20), and I judge the answers as commitments.

**What I verified for this reply:**
- I checked `resp2_checks.txt` against the lab's run files on three points, and it agrees on all three:
  - w19 CC (992,3320) is answered at 22.1–22.4 in every stage-A run and has no answer within 19 px from B1 on.
  - w08 CC is dismissed by `old` at a single-image score of 1.62 (`k9_frame_X1d.txt`, line 1).
  - w36 has no line in either time-rule log.
- I take the stage-A grains of the four sharp bodies of my §5c from the same file without re-checking them: each has a grain within 2–7 px at stage A (scores −2.8 to −6.3), and none within 38–142 px from B1 on.
- I traced the answers of my §2 that the final outputs no longer hold: the censoring-line answers at x = 3316 (w10 MLO, w27 MLO prior, w38 MLO prior) and the nipple answer of w36 MLO. Each is answered, within 1 px, in runs A3, A5 and A6. Each has no answer within 398–946 px from B1 on, through B3, C3, K6, K21 and X1d (my own read of `work/r2/out_*`). They disappeared at the body stage, like w19's painted calcification and the four sharp bodies. This corrects a sentence of my review (point C below).

## Finding by finding

| # | my finding | rebuttal | my position |
|---|---|---|---|
| 1 | "0 women missed" rests on rules and a count settled on the women concerned; margins below the turnover; prediction cannot miss; §0 overstates the protocol | Accepted; L6, L17, L18; §0 corrected (§2 of the rebuttal); qualification §4.5 | **Accepted, including the qualification** (A below). |
| 2 | K14 not built as committed; w13; w19 CC lost; w10 misattributed; the merged margin costs w19 CC | Accepted; withdrawn as a false statement; L11; w19 traced to the body | **Accepted.** L11 has one gap (B below). |
| 3 | Constants: RES, T_MAX, A_MAX chosen first; FAC, A_NEW not what their sources give; T₀ no plateau; TOL_T, ρ not re-fitted; constants missing | Accepted; stated as a commitment unmet; L4, L5, L14, L16 | **Accepted.** The estimators named in L4, L5 and L14 are the ones I asked for, and "installed as estimated, whatever the rows say" is the right condition. |
| 4 | Sweep reading wrong; front end never swept on the final operator; w08 CC | Accepted, with one point of method contested (§4.1); w08 CC is 1.62 alone | **The correction on w08 CC is accepted. The point of method is half right** (D below). |
| 5a–b | Recall like with like; answers away from paint mostly calcium | Accepted; L19 | **Accepted.** |
| 5c | Evident coarse bodies unanswered; four sharp ones "produce no grain at any octave" | Accepted; diagnosis corrected: they have a grain, the body stage removes the row; L10 | **I withdraw "no grain at any octave"**: they produce grains at stage A. The finding stands as corrected, and L10's two candidate causes are the right tests (C below). |
| 5d | Rims fail K2 | Accepted; L8 | **Accepted.** |
| 6 | Four additions to the errors | Accepted | **Accepted.** |
| 7 | Late entries undatable; FAC and `k10_new.py` touched target material; ledger missing | Accepted; L18 (entries carry `date` and the code hash) | **Accepted.** L18's entry files with `date` and hash settle the dating for round 3. |
| 8 | Report numbers | Accepted; corrections table in §2 of the rebuttal | **Accepted.** The rebuttal's table also adds errors I had missed (H₀ swept only at ±0.5; the w09 CC prior score of 3.0, not 4.6). |
| — | Round-1 point A (operating point by a rule from design material), "not addressed" in my status table | Not answered in the rebuttal | **Still stands** (E below). |

## What still stands, with evidence

**A. Rules learned from the targets (rebuttal §4.5).** I accept the distinction the director draws. A statement about what a target is may be read from the targets; a constant or a level may not. The two rules concerned (K10 for w18, the one-to-one count for w03) are statements of that kind, and what came from w18 as a level (Q_NEW's counting, clause (iii)) is to be replaced (L6). One consequence must be carried through: such a rule has no out-of-sample measure on these 38 women.

**What I ask.** In L17, w18 and w03 should be counted apart in the prediction of missed women as well as in the ledger. Each should be given as found in-sample, with the probability of being found if the rule that holds her is not credited. Otherwise the prediction again rests on the two women whose rules were written for them.

**B. L11 and the false woman w13.** L11 takes the position I argued: at a cut, the grain margin is the censoring of one element, and the 6 mm group zone, justified by skin calcium, does not apply. That is the current code. So under L11 nothing removes w13's region unless the muscle construction finds the bright posterior band of her CC view and takes it out of the field.
- Her nine members lie 1.1–6.2 mm from the array column (my review, §2).
- In my crop (`/tmp/reviewE2/mine/w13_corner.png`) the band brighter than the tissue at that corner is about 2 mm wide (x < 30 px at row 3089). So most members would lie outside a muscle of that width.

**What I ask.** The L11 entry should state, before its run, whether the band at w13 CC (3089, 0–30) is muscle by its construction. If it is not, it should say that w13 stays a false woman with a named cause.

L11's test (removed answers lie on paint less often than all answers) is easily met near an edge, where paint is sparse for any reason (`PROBLEM.md`: bright objects near the skin line were often left unpainted). It should be paired with the rate of group answers within the removed band on the design material, against the rate elsewhere.

**C. What the body stage removes (rebuttal §4.3, L10).** My review said the censoring-line answers and the w36 nipple answer "went with the later re-gridding and recalibration". **That is wrong, and I withdraw it.** They went at B1, when coarse grains became seeds of bodies only (verification above). The same step removed three things at once:
- the round-1 border artefacts (x = 3316) and the nipple answer;
- w19 CC's painted calcification at the array border (22.1 before, nothing after);
- the four sharp dense bodies of my §5c.

So the step removed artefacts and evident calcifications alike, and neither removal follows from a statement of the model; K14 was credited with work the body stage did. This strengthens L10. Its two candidate causes should be tested on both kinds:
- the image's own scale b_G in calcium-rich images;
- a body cut by the array border.

**What I ask.** L10 should report the border artefacts that come back if a remedy restores the bodies, and §2.1 of the report should not credit K14 with removing them.

**D. The front-end sweep with the tables left as delivered (rebuttal §4.1).** I accept the point of method. My rows move one constant and score the new grains against tables estimated on the old ones. They measure the delivered operator under a perturbation, not the model re-fitted, and I said so in the review ("the tables left as delivered"). L16, with every row re-estimated, is the right experiment.

I do not accept that my rows are "an upper bound of the fragility". The one constant both experiments moved says otherwise:
- At T₀ = 4.5 with the delivered tables, my run changes 5 regions and moves 2 (false +3, −2; `/tmp/reviewE2/sens/RESULT.md`).
- With the tables re-estimated, M's run changes 9 (`reviews/M2/t0_final.md` §0).
- M's run also shows the change is not table noise. w08 CC flips because the CC pair's registration NFA goes 1.47 → 0.84 → 11.4 at T₀ = 4, 4.5, 5 against ε = 1.

Re-estimating the tables moved the counts in a different direction but did not reduce the turnover.

**What I ask.** L16 should report, per row, the number of regions changed and the women whose diagnosis changes, not only the four counts. A row that improves the counts while turning over as many regions is as fragile as one that worsens them.

**On w08 CC (the correction accepted).** My review called it "a strong target group (4.23)". Its single-image score is 1.62, and 4.23 is its score with its pair. What stands is how many unrelated constants decide it:
- in the lab's sweep: TOL_T 10, RHO 0.5, EPS_GROUP 10 and frame rules `never`;
- in my sweep: G₀ 2.5 and 3.5;
- in M's run: T₀ 4.5 with re-estimated tables;
- in the lab's own check: the 16-row trim.

All of them act through one threshold, ε = 1 on the registration NFA, and one coarse rule, `old`. That is what L1, L3 and L5 address. I agree with that order.

**E. The operating point (round-1 point A).** My predecessor asked that the allowances (E_SINGLE, E_PAIR, now E_NEW) be set by a rule stated in advance from design material. The round-2 report says it was not done (§0 item 3, §4.3). The rebuttal does not mention it. L18 sets how steps are adopted, not where the threshold sits, and L13 restates the pair step as an allowance without fixing its size. The allowances decide w18 (E_NEW ¼: 7 / 14 / 1 / 2) and trade the two women errors along one curve (`sweep3/K20_round2.txt`).

**What I ask.** Either a stated rule from design material (for example, the allowance at which the regions answered on the 76 priors and on the recent exams of women without targets stay within a stated rate), or the three allowances classed J and named in §0 as constants on which w18 depends.

**F. Corrections to my own review.** Besides C and the two corrections the rebuttal makes (the four bodies have a grain; w08 CC is 1.62 alone), I note that the rebuttal's own check 1 locates the loss of w19 CC at B1. My review did not state a cause for it, so nothing else changes.

## Summary

The rebuttal accepts every finding of my review. Its withdrawals of three statements of the report (the K14 margin, one-to-one matching, the "below 1.5" turnover) are the right ones. L1–L20 cover all my requests: L6, L17, L18 for finding 1; L11 for 2; L4, L5, L14, L16 for 3; L15, L16 for 4; L8, L10, L19 for 5; L18 for 7; L20 for 8. What remains:
- w18 and w03 counted apart in the prediction as well as in the ledger (A);
- L11's entry to say in advance what happens at w13 if no muscle is found there, with a test that paint sparsity cannot pass by itself (B);
- the body stage, not K14, removed the round-1 border artefacts, together with w19's calcification and four evident bodies; L10 should test both (C, which also corrects my review);
- L16 to report turnover per row; my fixed-table rows are not an upper bound (D);
- the allowances: a rule from design material, or classed J and named (E).

I will judge round 3 on these, on L1–L20 as written, and on the organiser's run of the operator then delivered.
