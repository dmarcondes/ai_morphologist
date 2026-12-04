# Review S, round 1 — reply to the director's response

Reviewer S (the Specialist, breast radiology). Coordinates are (row, column) in pixels. [F] marks what I state from my field without a source checked here.

## Summary

I accept the response on every finding and proposal. One of my inferences was wrong and I withdraw it: the director's point 8 is right, and my own reading of a sample now shows it. One of my recommendations (a narrower band between views) I withdraw as I stated it. One thing still stands, and it is a matter of record, not of counting: the false region w34 CC (1765, 1645) is the readers' lesion seen in the other view, with the same increase since the prior exam.

I also did the reading the director set for himself in K13 (the four images of w34), because P's question about the arc was open and it bears on my findings 2.1, 2.4 and 2.8. The answer is in §1.

## Finding by finding

| My finding or proposal | The director's answer | My reply |
|---|---|---|
| §2.1, A: no calcification object; single benign bodies counted as groups | Adopted: K1, K2, K4, K5, with my must-not-lose list as the acceptance test | **Accepted.** The rim calcification of w34 is a ready test case: one benign object in all four images (§1). |
| §2.2, B: time compared on objects; stability reassures by form; a single new body is a candidate | Adopted: K9, K10; the false-alarm rate of the single-new-body class measured before it is entered | **Accepted**, including the caution on K10. One case for K9 in §1: "present before" is not "unchanged". |
| §2.3, C: contrast for calibre in place of δ, as a weight | Adopted with P's edge width: K3 | **Accepted.** |
| §2.3: "answers near the edge are almost never on calcium" | Fact accepted, inference refused (§6, point 8) | **I withdraw the inference** (§2). |
| §2.3: the answers of w02 MLO read as crossings of ligaments | The remedy rests on neither reading; T^× built once as a measurement (§6, point 7; K15) | **Accepted** (§3). |
| G: name the places where non-lesions live | Adopted for what the image defines: K14 | **Accepted.** My sample supports K14 as designed (§2). |
| §2.4, D: pair like with like, narrower band, a pair never raises a benign form | Adopted: K11, K12; the band narrows only if the nipple estimate improves (K7) | **Accepted. I withdraw "narrower band"** as a recommendation of its own (§1). |
| §2.5, F: reject lines only on the signs of a vessel or of rods | Adopted: K17; alignment test withdrawn; no design on w28 CC | **Accepted.** |
| §2.6, E: a test at the scale of the cluster, steered by the other view | Adopted: K13 | **Accepted.** |
| §2.6: tiny strokes; "What I would not do" | Agreed, all four | Nothing to add. |
| §2.7: the size-class shift penalises the wrong property | δ replaced: K3 | **Accepted.** |
| §2.8: w34 CC second region and w28 CC not held against the operator; w03 MLO unseeable | Counted as the organiser counts; no design on w28 CC; w03 MLO recorded | **Accepted for the counting. One point stands** for w34 CC (§1). |
| §2.9: nipple frame wrong on w21 MLO prior, w19 MLO, w37 | Confirmed: K7 | **Accepted.** |
| The three corrected descriptions (w34 CC third region, w10 MLO, w14 MLO) | — | Correct as rewritten. "Both one benign object and lifted by the pair" is the right statement for the arc. |

## 1. The four images of w34

Figures: `reviews/S_fig/w34/` (`w34_a1`, `a2`, `b1`, `b2`, `w34_solid`, and context windows `ctx_*`). Positions in the lab's nipple frame: `reviews/S_results/w34_frame.txt`.

**The CC region at (1765, 1645) is the target's other projection.**
- MLO recent, the target at (2178, 1455): three coarse irregular bodies and a dot within 3 mm (one lobulated of about 0.8 mm, one round of 0.5 mm, one comma-shaped of 0.9 mm).
- CC recent at (1765, 1645): the same kind and number: one lobulated body of 0.6 mm, a conglomerate of two or three lobulated pieces of 1.2 mm, a dot, within 3 mm.
- Distance from the nipple: 44.0 mm in MLO, 44.5 mm in CC.
- In the prior exam each view shows **one** lobulated body of about 0.9 mm there (MLO (1804, 1418), CC (1676, 1699)), both painted. So the number went from one to three or four, in both views. The readers outlined it in MLO only.

**The CC arc at (2069, 1566) is not the target.** P's suggestion (§A6) does not hold. The painted arc of MLO recent at (2918, 1594) is not the MLO target: the target region's centroid is 52 mm from it. The arc is one rim calcification of about 3 mm with a lucent centre, and it is in all four images:

| image | place | painted |
|---|---|---|
| CC recent | (2069, 1566) | no; answered as a region |
| MLO recent | (2918, 1594) | yes, three strokes, outside the target region |
| CC prior | (1712, 1472) | yes |
| MLO prior | about (2595, 1508) | no |

In each image it is the only object of that form in a window of 35 to 50 mm, and in both MLO images it lies beside the same X-shaped fibre knot. It is benign by form and unchanged over two years [F]. M did not find it on the CC prior "near the registered place" because it is not near it: see below.

**What this says about the frames**, by the lab's nipple estimates as I reconstructed them (`S_results/nipples.txt`). Three bodies of this woman can be identified by form in all four images: the rim, the target body, and a solid coarse body of 1.4 × 0.8 mm (`w34_solid.png`).

| body | nipple distance CC / MLO, recent | CC / MLO, prior | shift between exams in the frame, CC / MLO |
|---|---|---|---|
| target cluster (prior: single body) | 44.5 / 44.0 mm | 57.2 / 58.0 mm | 13 / 14 mm |
| rim calcification | 26.9 / 36.7 mm | 45.0 / 34.5 mm | 25 / 10 mm |
| solid coarse body | 50.3 / 69.9 mm | 40.6 / 62.8 mm | 19 / 8 mm |

- *Between views:* the nipple distance of one object agrees to 0.5 mm, 10 mm and 20 mm. M's sweep at TOL_V = 10 mm drops the arc because it lies 17 mm nearer the nipple than the MLO target. But the same band would be at its limit for pairing the rim with itself and would refuse the solid body. So I withdraw "narrower band": the director's condition on K7 is correct. What keeps the arc from being raised is K5 and K12 (a benign single form is never raised by a pair), and like with like carries the identification.
- *Between exams:* the rim moves 25 mm in the CC frame, beyond the 15 mm tolerance. After the best common shift of the three bodies the residuals are 8 to 14 mm in CC and under 6 mm in MLO; the breast was rolled differently in CC. K8 should expect residuals of this size even with bodies as landmarks, and identity must then come from form.

**What still stands.**
1. The region w34 CC (1765, 1645) will be counted false, and I accept that. But it should be on the list of regions not designed against, beside w28 CC, and the report should name it as the lesion's CC view. A rule that removes it removes the lesion.
2. It is the positive case for K12, as the rim is the negative one: same kind, same number, same extent in both views.
3. For K9: M's presence statistic calls this CC region "probably old" (F = 1.00). Something was there; it was one body and is now three or four. The test must count objects, as K9 says.

One reading I offer without weight: in both recent views the cluster sits at the wall of a round fat lucency, which with coarse irregular forms suggests evolving fat necrosis [F]. If so, the readers outlined it for the increase, not for the form. That agrees with §1 of my review.

## 2. Point 8: I withdraw the inference

I wrote that the operator's answers near the edge "are almost never on calcium", from the fraction on paint (2 % at 2–6 mm, 16 % at 6–15 mm, 57 % deeper). The director objected that near the skin the paint measures the annotators' habit. I tested this by reading answers away from paint, 48 at random per band (`reviews/S_scripts/periph_sample.py`; sheets in `reviews/S_fig/periph/`; tile-by-tile reading in `reviews/S_results/periph_reading.md`).

| distance to the edge | calcium | uncertain | not calcium |
|---|---|---|---|
| 2–6 mm | 21 | 4 | 23 |
| 6–15 mm | 23 | 7 | 18 |
| ≥ 15 mm | 29 | 8 | 11 |

- Nearly half of the unpainted answers near the edge are calcium: mostly round dense or lucent-centred bodies of the skin type, and some real lesions. Three of the sampled answers at 6–15 mm lie inside outlined target regions (w17 CC and MLO), unpainted.
- So the paint fraction misled me by a large factor, and a weight estimated from it would have removed calcium the goal asks for. The director's decision is right.
- What remains is smaller: the share that is not calcium falls from about half near the edge to about a quarter deep (one reader, one reading, 48 per band; the interval on each share is about ± 14 points). The non-calcium near the edge has names: the skin line and its folds, bright bands and wedges where the field or the mask ends, crossings of fine ligaments. That is the list K14 already addresses, by zone and by its own null.
- Scaled to the bands, about 225 of the 747 answers away from paint are not calcium. E's reading (§3c) gives 220 to 320 of 734; two readers and two samplings agree at the low end.

## 3. Point 7: crossings

Accepted. My reading of w02 MLO was of the place (nodes of the ligament net in subcutaneous fat), not of the mechanism. My own arms test failed (AUC 0.56), which agrees with P's H4: the answers are compact beads, not sums of two lines. A compact bright bead on a ligament can be a strand seen end-on as well as a crossing [F], and neither gives arms. Building T^× once as a measurement, with little expected of it, is the proportionate course.

## Files

- `reviews/S_fig/w34/`: crops and context windows of the four images of w34.
- `reviews/S_fig/periph/`: the six sheets of sampled answers and `sample.csv`.
- `reviews/S_results/w34_frame.txt`, `periph_reading.md`.
- `reviews/S_scripts/w34_four.py`, `w34_ctx.py`, `w34_solid.py`, `w34_frame.py`, `periph_sample.py`.
