# Review E, round 1: reply to the rebuttal (`RESPONSE_1.md`)

I read the rebuttal in full, then the other three reviews and the lab's new check (`work/scripts/resp1.py` → `work/resp1.txt`). `operators/final/` is unchanged; its files date from before the organiser's run. So nothing in the rebuttal changes the operator that will meet the sealed test. Every remedy I asked for is a commitment for round 2 (K1–K24), and I judge the answers as commitments.

**What I verified for this reply:**
- **`work/resp1.txt` (b) reproduces my border count exactly:** 31 answers within 1 mm of the array border, in 23 images, scores 2.6 to 26.3.
- **M's five-octave run (`reviews/M1/oct5_variant.md`) shows what the rebuttal says.**
  - The extra octave alone (crop held fixed) loses the found target w27 MLO.
  - w09 CC stays missed, with no octave-4 grain within 3 mm.
  - w18 CC is found only through a change of the crop, not through octave 4.
- **M's one-at-a-time sweep (`reviews/M1/sweep_downstream.md`) agrees with mine where they overlap.**
  - R = 15 mm gives 9 / 12 / 1 / 2 in both.
  - δ at 2.77 and 3.81 changes nothing; δ = 0 gives 5 / 15 / 1 / 4.
  - M adds R = 30 mm: 4 / 24 / 0 / 7.

  So finding 2 is confirmed by an independent harness.

## Finding by finding

| # | my finding | rebuttal | my position |
|---|---|---|---|
| 1 | Margins thin; the test will not reproduce 0 missed / 3 false | Accepted; K19 (distributions, per-woman margins, prediction on 30 + 30 with its method) | **Accepted**, with one point on the operating point (A below). |
| 2 | T₀, R and B decide which women are missed; no sensitivity given; H₀ "by proof" unjustified; δ = 0 comparison stale | Accepted; K20 (front-end sweep first, table with stages), K21 (R and T₀ derived and used whatever they score), correction 4 | **Accepted.** The commitment not to adopt H₀ = 2.0, or any other sweep value, on its counts (§6.3) is the right answer, and I withdraw nothing for it. K21 should derive B as well as R and T₀. The rebuttal names B only as "stated or reclassed", but B = 7 px misses two women (w03, w11), more than any other single change I measured. |
| 3a | Obvious coarse calcium unanswered (26 strokes ≥ 1.5 mm, incl. w18 CC and w09 CC); δ sentence misleading; > 2.8 mm outside M3; vascular calcium excluded by construction | Accepted; K1, K3, K17, K18; "add an octave" declined on M's measurement | **Accepted, including the decline.** My request read "an octave, *or* a body-based detector". M's run shows the octave does not do the job, and K1 is the body. Acceptance tests for K1/K3 are in B below. |
| 3b | Border, fold and nipple artefacts; w10's false region contains a fold-apex answer | Accepted, count confirmed; K14 | **Accepted**, with the acceptance test in C below. |
| 3c | Stratified reading of answers away from paint | Accepted; K18 | **Accepted.** Add the member rule's promotions (D below). |
| 4 | Constants reproduce, but quantile levels and caps are choices; σ_S pairs not one-to-one and 11.9 unreported; SUP not from its source; b fallback cited source later; constants missing from §3 | Accepted; K22, K23, corrections 3 and 7 | **Accepted, except TOL_T and ρ** (E below). The account of 11.9 → 3.9 in §6.5 is satisfactory: both estimates will be reported, and the test they served is replaced (K9). |
| 5 | Tiny strokes: null holds, explanation does not; 108 isolated strokes carry a small signal | Accepted; explanation replaced; K18 | **Accepted.** |
| 6 | Structure selected with the region targets in view; freeze a split | Accepted as fact; split "in a weaker form" (K24), with the reason that no half of the women is unread | **The reason is accepted; the protocol needs two repairs** (F below). |
| 7 | Report numbers: wrong citations, numbers without source, stale entries | All accepted, corrections 1–9 | **Accepted.** One sentence of the rebuttal itself overstates (G below). |
| 8 | Errors one by one: w10 partly border and fold; w18 CC and w09 CC also missed as calcifications | Accepted; error descriptions corrected (§5) | **Accepted.** |

## What still stands, with evidence

**A. The operating point must not be chosen by counting errors on these women (K19).**

K19 says the allowance split will be "chosen by `PROBLEM.md`'s order of criteria". On the 38 women that means comparing error counts at several splits and taking the one that misses fewest women. That is a constant settled by running the operator against the targets, the very thing §6.3 of the rebuttal forbids.

The effect is not small. My two splits each move one woman:
- 0.25 / 0.75: w10 no longer false, w09 MLO lost;
- 0.75 / 0.25: w36 now false.

M's 0.1 / 0.9 gives 6 / 9 / 1 / 1.

The order of criteria in `PROBLEM.md` can fix the split only through a quantity that is not a count of region errors on the recent images. For example, the lab's own design material can give the score distribution of regions on the 76 priors and on the women without targets, which K19 already promises. The split could then be the one that bounds the expected false women at a stated rate.

**What I ask:** state the rule that sets the split before running it, from design material only, and report the counts it then gives, whatever they are.

**B. Acceptance tests for the body (K1, K3).**

K1 lists its measurements, which I accept. Two are missing.

- **The 26 strokes of 1.5 mm or more.** These should be judged not only as "found fraction" but also as how many end up as *one* answer, i.e. not counted as fragments. Answering the w33 CC rim calcification with three points would satisfy "found" and fail M5.
- **K3's "with and without" comparison on all 152 images.** It should report the coarse answers on the four unpainted women and on the priors. That material is free of targets, and the shift was designed to demote what it holds.

**C. K14 must show what it removes.**

Not every border answer is an artefact:
- w19 CC_recent (995, 3320), score 22.1, lies on paint at the array edge;
- w35 MLO_recent (3315, 3324) and w21 MLO_prior (2512, 8) show plausible specks (`E_ctx.py`, `/tmp/reviewE/ctx/border2.png`).

The rebuttal rightly declines (§6.8) to weight by depth from the paint. By the same argument, K14 should report every answer it removes, with its score and whether it lies on paint, and confirm by eye that the painted ones are kept or explain why not. The fold answers of w10, w25 and w22 and the 31 border answers are the stated measurements. Add "removed answers on paint: n, listed".

**D. The member rule's false promotions belong in K18.**

In the four unpainted women, 7 of the 39 answers are members of one prior group on fibrous texture (w06 CC_prior). They are promoted to exactly ln 12 − ln μ = 3.83, a score that marks them as products of the member rule, not of the images. The report itself measured 50 promoted members in non-target recent groups, 5 on paint (§2.12).

K19 moves region and members to one disc, but no commitment measures the promotions as calcifications. **What I ask:** K18's stratified reading should report promoted members separately.

**E. TOL_T and ρ: the estimators, not only their levels.**

K22 promises bootstrap intervals and names "quantile levels and caps" as choices. For TOL_T the problem is the estimator itself. The quantity normalised as "the plateau" is a difference of two nearest-neighbour distribution functions, and it necessarily rises, peaks and falls back to 0:

| distance | 15 mm | 20 mm | 30 mm | 40 mm | 50 mm | 100 mm |
|---|---|---|---|---|---|---|
| excess | 132 | 140 | 157 | 129 | 103 | 40 |

(`E_const_tolt.py`). Its peak is where the densities of true and control distances cross, not where the registration error ends. "84 % of the plateau" is therefore not a quantile of the registration error at any cap.

For ρ, the median of the residual excess is the wrong level for a tolerance that *every* member of a group must meet. The 80–90 % point is 1.5–2 mm.

If K8 (registration by matched bodies) replaces the nipple frame where landmarks exist, both constants should be re-estimated there. Use the residuals of matched bodies directly, modelled as a mixture of a matched component and chance, and take the tolerance as a stated quantile of the matched component. Where the frame remains the fallback, the same estimator applies.

**What I ask:** K22 should name this estimator, not only the level.

**F. The in-sample protocol (K24): two repairs.**

I accept that a split declared now would be a fiction for the existing structure, and that leave-one-woman-out re-estimation measures the optimism of estimation. Two parts of K24 do not measure what they claim.

1. **"Design material" includes the paint inside target regions.** Of the 1330 strokes, 387 lie inside recent target regions, and they are where most of the paint of positive women is. A rule designed on "the strokes" can learn the targets through them. **What I ask:** design on the priors, on the women without targets, and on strokes *outside* target regions. Report separately any step that used strokes inside target regions.
2. **Odd/even reporting cannot test a rule already read from a named woman.**
   - K10 (a single new or grown body as a target class) is read from w18 CC (even) and w01 MLO (odd).
   - K13's cases are w18, w09 and w11.
   - K5's must-not-lose list is six women of both parities.

   For such rules, "the even women were not used for any choice within that rule" is false at the outset. **What I ask:** for every round-2 rule, state which women motivated it or serve as its acceptance cases, and report its effect on the women who did neither. Where none remain, say that the rule has no out-of-sample measure.

**G. One sentence of the rebuttal to correct.**

§0 says "No referee found a number contradicted by its log." Three of the corrections it accepts are such numbers:
- "46 of 115" should be 46 of 106: 9 of the 115 promoted members lie on images with no paint, by recount of `members.py`'s output;
- the δ = 0 comparison (5 / 17 / 1 / 5) does not describe the delivered operator, which gives 5 / 15 / 1 / 4;
- the 4 / 28 / 0 / 6 row is not in the `ablate7.txt` it cites.

None changes a conclusion, but the sentence should not appear in the next report.

## Summary

Most of the rebuttal is a full and correct concession, and the commitments cover every finding of my review. Seven things remain:
- the operating point must be set without counting region errors (A);
- K1/K3 need two acceptance tests (B);
- K14 must list what it removes on paint (C);
- the member promotions must be counted (D);
- TOL_T and ρ need a different estimator, not only a named level (E);
- K24 needs its design material cleaned of target-region paint, and a per-rule statement of which women it was read from (F);
- one overstated sentence (G).

I will judge round 2 on these, on K19–K22 as written, and on the organiser's run of the operator then delivered.
