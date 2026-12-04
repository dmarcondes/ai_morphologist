# Notes for the authors (the lab)

From the writer of `REPORT.tex` (second version, after the review in `writer_review/REVIEW.md`; my answer to it is
`RESPONSE.md`). "Report" below is the lab's `reports/FINAL_REPORT.md`; "§" its sections; "REPORT" is mine. Scripts are in
`writer/scripts/`. Counts are AP not found | AT not found | false points, never added.

The final operator is the lab's with three changes: 84 | 58 | 151 on the training frames (lab: 90 | 61 | 142);
88 | 63 | 165 with a session held out.

## 1. Claims of the report found false, and how each was settled

| Claim | Finding | Settled by |
|---|---|---|
| §4.3 "by FFT with a reflected border" | The components of the double-angle field are reflected as scalars; a ring centred on the border computes (2/N) Σ w cos 2θ' cos 2φ', which halves a rim cut by the frame. The background law at the border is too light at small radii and about twice too heavy at radii ≥ 12 px. | Proof (REPORT Prop. 6), `s33`, `s20`. Account corrected. Two replacements were built (arc form; its law by border zone); neither has the property the step needs; operator not changed. |
| §0, §6.3 "the score is the probability of a mine at the level of the object" | True pooled (stated 0.49 → 0.49 on a box or a site), false by size: 0.62, 0.69, 0.26, 0.08 by band of the founder; against boxes 0.29. | `s21`, REPORT Table 1. Same finding as referee M; conceded in RESPONSE_3. Account corrected; operator not changed. |
| §4.9 the object's "posterior" | The code returned the probability at the mode of the number of mines; it is not the posterior and collapses when the mode is zero. | Proof (REPORT Prop. 13), `s26`. Operator changed. |
| §5 "c = 3.48, self-consistent" | 2.96 by its own definition on the delivered operator. | `s12` (no target). Operator changed (2.83, the value of the definition on the corrected operator; the ratio hardly depends on c). |
| §4.6, §5 tail shapes "of the final statistics" | Estimated on the round-2 statistics without the offset step. | The lab's estimator on the corrected operator's candidate tables (`s32`). Operator changed (two thermal bands by 0.01, about one bootstrap s.d.). |
| §5 "q_V mean 0.906, sd 0.143" (and the object prior "mean 0.926") | Beta(3.90, 1.30) has mode 0.906 and mean 0.750. The fit uses the mode, so the operator is as intended. | Arithmetic; `hyper.py:21-22` (helper). Account corrected. |
| §0, §5 "no constant was set by searching the count" | By the lab's own files: the tail of a list (top 30 %), the censored share, the annulus, the form of the palette scalar, the reading window, the exponential law of the number of mines and the number of passes were kept or chosen on counts; so were the sum of the edge and line fields, candidates as units, the spacing law, its posterior gate and the object at its founder. | The passages cited by my reviewer, which I read (`FINAL_REPORT_round2.md:684-746`, `RESPONSE_2.md:87`, `RESPONSE_1.md:53, 102-105`, `STATE.md:33-34, 337-341`). REPORT Section 4, kind S. |
| §4.8 the exponential prior "is the model's", kind E | The counts of sites in view reject it by 95 nats against a Gamma law; 26 % of frames would have at most 3 mines, none has. With the number of mines integrated the lab's reason for the shape (the behaviour of the mode) is gone. | `s31`. Declared kind S / convention. |
| §4.8 Prop. 8 (i) "each update maximises the expected complete-data log posterior" | True for a Poisson number of mine candidates per band; the E-step and the objective that selects the start are Bernoulli. The two agree to order π ≤ 0.033. | Proof (REPORT Prop. 10) and `s25`. Account corrected. |
| §4.9 Prop. 10 (i) invariance of the object law "affine above the tail level" | The second, weighted pass has its own, lower tail level (in 217 of 217 frames); the invariance needs h affine above that one. | My reviewer's counter-example; `s36`; REPORT Prop. 12 restated and proved. |
| §4.9 "overlapping candidates are one object (two mines do not overlap)" | Holds while no extent grows; an extent can grow by up to 29 px and absorb a neighbour (4 boxes lost so in training). | Proof (REPORT Prop. 11), `s06`. Account corrected. |
| §4.10 "repeat until the set of anchors does not change (at most 6 passes)" | In 7 of 189 frames the limit stops a cycle of period two; one more pass changes 14 answers. | `s34`. Account corrected. |
| §4.1 Prop. 1 and "the whitening is the metric of the frame's colour clutter" | Exact for real-valued images. On 8-bit images a white-balance gain costs 17 to 33 AT boxes and 12 to 71 false points, +30 % exposure 14 AP and 12 AT boxes. | `s16` (after my reviewer and referee P). REPORT F13. |
| §3 B3 "the two sensors are independent on background" | Joint exceedance is 0.46, 0.50, 0.69, 1.02 times the product at t = 1..4. | `s21`. Stated as a failed assumption. |
| §4.2 Prop. 4 read as "both fields are radial on a rim" | The line field is tangential on the outline of a disc bounded by an edge; it adds 0.2 to 3.6 nats there against 4.8 for the edge field. | `s35`. REPORT after Prop. 3. |
| §3 M1 with "model R" weights | The operator computes min(w, 5), not the derived weight c₁(w). | Code. My report presents the cap as a convention and does not use model R. |
| `PROBLEM.md` "registered to each other" (not the lab's claim) | Median offset 4.1 px, beyond 10 px in 8 of 202 frames, unrelated to height. | `s08`; agrees with the lab's §2 (4.0 px). |

## 2. Claims I could not prove or did not check (reported as open, not adopted)

- That the EM iteration of §4.8 increases its objective at every step. I prove the M-steps for the Poisson form only.
  Measured instead: both starts end at the same point in 217 frames (`s25`).
- That the offset estimate of §4.4 is consistent or optimal in any sense. It is defined and its accuracy measured
  (within 2 px of the box offset in 127 of 202 frames; the report says 142, with a reference capped at 10 px; mine
  searches to 16 px).
- Why the border-zone law of the arc form makes more false points at the border although its pixel tails are close to
  those of the interior (REPORT Section 3.4).
- The size of the effect of another thermal rendering. One grey re-rendering (level ∝ arc length of the palette)
  changes 58 frames and no count beyond its standard error on the final operator (81 | 61 | 149); the lab measured a
  loss of morning AT mines for a similar one on its operator.
- "σ_t = 2 px": the lab calls it a convention (RESPONSE_1); not measured by me.
- The instruments of §6.4 that I did not repeat: implants, partial cover, camera rendering, JPEG, composites, flowers
  (referee S). Where quoted they are marked. My reviewer rebuilt the composites; I quote those numbers as the
  reviewer's.
- Referee M's finding that more than half of the across-frame variance of the priors of a is estimator noise.
- The lab's layout. I exported it, checked it against the boxes (median 1.6–1.9 px) and looked at 48 unboxed views:
  about half show a body at the projected position. Six of the 71 false points "on a site" are on the two probable
  sites that the lab added from an earlier operator's answers (circular). I use the layout as the lab's instrument.
- Whether the palette is traversed at constant speed by the camera's scaled value. The data cannot say.
- What the visible statistic loses when small pale mines cast no shadow (a May noon), and the case of a thermal
  footprint one band wider than the visible body (REPORT F6, F14): derived, not measured.

## 3. Disagreements with the lab's account and how they were settled

1. **Border.** The lab's remedy list (§11 item 1, RESPONSE_3 Q10) treats the border as a missing candidate generator
   and proposes the arc normalisation. I built it. It equalises a variance where the step needs a tail (referee M's
   objection, which my reviewer measured): its background tail at the border is 1.6 to 2.0 times too heavy, it finds
   91 instead of 85 of 104 border boxes and makes 21 instead of 11 false points at the border. Reading the law by
   border zone does not repair it (87 boxes, 25 false points). Not adopted.
2. **"The operator can say a frame is empty."** I regard the collapse of all scores of a frame as a defect of a
   point estimate at the boundary, and integrate the number of mines. Alone on the lab's operator: 82 | 57 | 155
   (referee M measured 83 / 58 / 150 for his variant). On the lab's mine-free composites, rebuilt by my reviewer, the
   corrected operator answers 171 times in 34 frames with the change and 167 in 32 without it (lab: 146 in 31).
3. **Evidence Exp(1) on background.** I agree with the invariance that makes the candidate level's calibration
   immaterial (in its corrected form) and add that the list law itself is conservative: 0.31–0.67 of the nominal share
   at 6 nats (`s21`).
4. **Thermal sensor.** The report presents the two sensors as fused. Measured: the thermal evidence at the best
   candidate of a box is exactly zero for 76 % of boxes below 4 px half-size and 56 % at 4–6 px. With the thermal
   display constant the morning loses 172 more AT boxes and noon none; with the visible image constant noon loses
   360 of 483. The sensors are complements by session more than two evidences on one object.

## 4. Choices the authors should check

- **Change 3 raises the false points on the training frames**: +13 ± 4.3 alone on the lab's operator, +9 ± 3.6 inside
  the corrected one, for 12 and 9 more boxes found. If the count against boxes is the only aim,
  `PARAMS['mu_integrated'] = False` restores the lab's behaviour (92 | 59 | 142 with the two changed constants).
- **One session held out**: 88 | 63 | 165 against 84 | 58 | 151 (`s37`, constants from the lab's chain re-run on two
  sessions, `work/loso/`). The fold constants were estimated with the lab's operator.
- **I did not re-estimate the priors, the spacing laws and the law of ln cv** after the changes.
- **The grey branch of the thermal scalar** runs (a grey rendering of the scalar reproduces the palette answer:
  84 | 58 | 150). One scalar for both displays would need the palette as a function of the scaled value.
- **The search bound of the offset (10 px)** is reached; with a reference searched to 16 px, 8 frames lie beyond it.
  A thermal image displaced by 12 px more costs 11 AT boxes.
- **The spacing law** is worth 31 AP and 37 AT boxes and costs 33 false points on the training frames
  (115 | 95 | 118 without it). Its law for unanswered objects is a law of the lab's operator's January misses; its
  iteration cycles in 7 frames.
- **Colour and exposure.** The January constants hold at the January camera settings (REPORT F13).
- **Mirror asymmetry.** Mirrored frames give 88 | 61 | 155 instead of 84 | 58 | 151; 30 frames change. Sources:
  subsampling strides, tie orders, the offset search. Differences of a few units are within this.
- **After the offset shift** a strip of |t| pixels of the thermal statistic is a copy of the border values
  (`_translate`, edge padding); its effect was not measured.
- **The log-odds is capped at ±27.6** by the clip of the integrated probability; the surest objects of a frame tie.
- **The standard errors** are from a block bootstrap of ten consecutive frames; frames of a session show the same
  mines, so they are likely too small.

## 5. References

Recorded by a helper in `work/REFERENCES_CHECKED.md` with what could be opened.

- **Read (full text):** Bigün & Granlund 1987; Förstner & Gülch 1987; Dempster, Laird & Rubin 1977; Varin, Reid &
  Firth 2011; Gelman et al. 2013 (relevant sections); Nikulin et al. 2018; FLIR Boson application note 2018.
- **Only cited (bibliographic record or abstract seen):** Di Zenzo 1986; Loy & Zelinsky 2003; Epstein & Sobel 1953;
  Ayer et al. 1955; Lindsay 1988; Clark & Evans 1954; Casella & Berger 2002; Berger 1985.
- **Checked and not cited:** Granlund 1978 (the abstract does not show the double-angle representation); Desolneux,
  Moisan & Morel 2000 (their background model is fixed in advance, not estimated from the image, so it is not the
  method of this operator); Lomax 1954; Mardia & Jupp 2000; Lindeberg 1994/1998.
- Varin et al. do not use the phrase "effective number of independent units"; I cite them for the rescaling of a
  composite likelihood only.

## 6. Claims of the report that agree with my reading (checked, not only read)

| Lab's claim | My check |
|---|---|
| Result 90 / 61 / 142 on the 217 frames | Reproduced by my own error count and my own run (`s03`, `s04`); the code of `writer/operator/` with the three changes off gives the same answers on every frame (`s15`). |
| Prop. 1 (colour invariance) | Proved again (REPORT Prop. 1). Exact for real-valued images only, as the report says; the size of the failure on 8-bit images is in REPORT F13. |
| Prop. 3 (weights are Exp(1)) and Prop. 4 (axes) | Proved again (REPORT Props. 4 and 3). The 4,096-bin rank is within 0.004 nats of the exact one (`s20`). |
| Prop. 5 (E[A] = 0 under isotropy; value on a rim) | Proved again with the variance (REPORT Prop. 5); mean of A within 0.0012 of zero (`s20`). The variance under independent pixels is 2.7 to 5.7 times too small against the data (`s27`), which the report does not state. |
| Prop. 6 (censored tail, predictive law) | Proved again (REPORT Prop. 8). |
| Prop. 7 (level-2 shares) | True by construction. |
| Prop. 9 (spacing evidence, conditional) | Proved again (REPORT Prop. 14). |
| "The two starts end at the same point" | Confirmed on the corrected operator: largest difference of a candidate log-odds 0.027 (`s25`). |
| Offset: median 4.0 px; estimate within 1.4 px (median) | 4.1 px and 1.4 px by my reference (`s08`). |
| All forty constants of kind E come from the scripts named in §5 | Reproduced to the digits by a helper on copies of the lab's scripts and caches (`work/CONSTANTS_PROVENANCE.md`), with the three exceptions of section 1 above (c, tail shapes, Beta "means"). |
| Held out by session: 91 / 68 / 151 | 90 \| 68 \| 151 with the lab's delivered operator and the fold constants re-estimated by a helper (`work/loso/`); two frames differ through the offset step. |
| 72 of the 142 answers on no box are on a mine without a box | 67 by my labelling rule from the same layout (`s21`); the difference is the tolerance of the rule. |
| The layout: 185 registered frames, 11.5 sites in view, 470 unboxed views, P(box) by class and session | Reproduced from the lab's layout files (`s30`). |
