# Reviewer P — reply to the response to round 2

Read: `reports/RESPONSE_2.md`, the three other reviews of this round, and the scripts they cite where their findings touch mine. New numbers below come from `reviews/P2r_boot.py`, `P2r_boot2.py` (the paired block bootstrap of `reviews/m2_boot.py`: blocks of ten consecutive frames within a session, 2,000 draws, applied to my own what-ifs) and `reviews/P2r_annot_clean.py` (my annotator measurements without the eight sites referee S shows to be empty).

In short. The response takes up almost everything I raised and I accept it. Two of the other referees' findings apply to my own review as much as to the report, and I apply them here before anything else (§1): M's noise of a count difference, and S's defective sites. They cost me one claim (the two-illuminant gain) and my proposal D4, and they strengthen one (the dome at the frame's scale as evidence *against* an object). One request stands against the wording of §4 of the response (§2, last item).

---

## 1. What I withdraw or correct in my own review

**1. I reported differences of counts without their noise; with it, one of my claims falls and one is the only clear difference of the review.** M §1 puts the standard deviation of a count difference at about 11. My own what-ifs, on the same bootstrap (difference from the lab's final score; "matched" = misses at the lab's number of answers on no box, the lab taken at +0.5, thresholds re-chosen in each draw):

| what-if of my review | point values | best totals, difference ± sd | matched misses, difference ± sd |
|---|---|---|---|
| covariance weighting + two-illuminant colours, morning by session label (D3) | 75/56/149; best 261 against 282 | −19 ± 14 | **−18 ± 14** |
| two-illuminant colours alone, morning by label | best 274 | −6 ± 13 | −4 ± 14 |
| covariance weighting alone | best 279 | −4 ± 9 | −3 ± 9 |
| threshold +0.5 against 0 on the lab's own score (D4) | 282 against 291 | −9.0 ± 9.5 | — |
| dome at the frame's scale, additive, weights from the other two sessions (§2.1, D2) | best 257 here (255 in the helper's run) | −23 ± 8 | **−22.6 ± 7.3** |
| dome as an alternative to the ring, morning only | best 276 | −5 ± 3 | −5.7 ± 3.5 |
| body cue (colour blob), weights for boxed mines | best 296 | +15 ± 10 | +18 ± 11 |
| hull of the anchors | best 293 | +9 ± 10 | +12 ± 11 |
| annotator factor in visible evidence and radius | best 308 | +24 ± 14 | +25 ± 15 |
| two-illuminant colours as an ungated alternative (sum / covariance) | best 288 / 284 | +7 ± 13 / +5 ± 10 | +9 ± 12 / +6 ± 11 |

Consequences, each stated against what I wrote:

- **"The largest gain actually on the table is still the lab's own (21 fewer misses at equal answers on no box)" is withdrawn.** It is −18 with a standard deviation of 14. This also settles §2.1 of the response, where the director rightly says that neither he nor M knew the standard error at matched answers on no box: it is 14, and M's verdict ("not a gain that the data can show") holds on the curve as it does at the threshold.
- **D4 is withdrawn as a change** (see §2).
- **§3 of my review, "none lowers the count", should read "none is distinguishable from the lab's operator, and none points the right way"** (+0.4 to +1.7 standard deviations). Where those refusals rest on more than the count I say so in §2; where they rest on the count alone (the hull, the ungated alternative, the annotator factor) they are "indistinguishable", no more.
- **The dome term is three standard deviations from zero**, the only what-if of my review that is. My "6 to 27" becomes −6 ± 3.5 for the dome as an alternative signature and −23 ± 7 for the additive term, whose effect is to remove answers on no box. The bootstrap does not contain the selection I disclosed (the field was chosen after seeing its ranks at the morning metal mine; chosen on the training sessions, the fields lose), so this is a lead with a measured sampling error and an unmeasured selection error, not a result.

**2. Part of my "unboxed mine" class was not mines.** S §3.2 shows eight layout sites with no object under them. In my near-threshold populations (sensor log-odds −6 to +3) labelled "boxed or unboxed", 67 of the 434 objects on unboxed sites sit on those eight sites. So every "boxed or unboxed" column of my body, concentric and scale tests is contaminated by 15% of clutter counted as mines; the "boxed only" columns are not, and they give the same or a smaller effect (body cue: at most +1.1 milli-nats of held-out log-loss, with a sign that changes by session). The refusals stand, on the clean columns. None of the 62 answered unboxed mines is on those sites (S says so; I confirm), and my annotator numbers do not move: AUC of boxed against unboxed by visible evidence 0.79 / 0.95 / 0.91, held-out log-loss 0.282 / 0.117 / 0.182 against 0.368 / 0.258 / 0.398.

**3. "Nearly every rival is not an object" needs S's qualification for the morning.** S §3.2 b finds four morning AP mines that were never boxed and are therefore "non-mines" in the lab's labels and in my rival sheets; the round object in my morning sheet for f0041 (log-odds 2.8) is, I now think, one of them. The sheets still show what I said of the unanswered rivals; the answered "non-mines" of the morning are in part mines.

---

## 2. My findings and proposals against the response

**§1, were my predecessor's proposals given a real trial.** Conceded in §0.8 and §0.11 of the response, and built on in R9 and R10. Nothing stands.

**§2.1, the misses are next in line; body evidence at the lab's object does not help; the frame's scale is the one lead (D2) → R9.** Accepted as written, including the judgement "on the morning metal AT views … and on the count with its standard error". One request that follows from §1 above: report the two halves of R9 apart. Present dome *raising* an object is worth −6 ± 3.5 and, used outside the morning, added 24 answers on no box in the afternoon; absent dome *lowering* an object of AT size is where the −23 ± 7 comes from. If they are entered as one evidence with one law the second may hide the harm of the first.

**§2.2 and D4, a box is a mine conspicuous in the visible image; state the decision for boxes.** The statement is accepted (response §2.4, to go into §0 and §9 of the report). The change is declined, and I accept that: on the same predictions +0.5 against 0 is −9.0 ± 9.5; M's threshold chosen on two sessions gives 294 against 291 on the third; S's rule in radius gives 292; S shows why (three sessions, three bars of the same ladder). My argument that the shift had "the same standing" as the priors of a and q was wrong on the one test available: they pass the session-out test and it does not. Nothing stands.

**§2.3 and D1, the mine that only the thermal image shows.**
- *(a) a thermal-only kind of mine with its own prior share:* declined (response §2.5), and I accept the reason. S gives two facts I did not have that say January's boxes were drawn on the visible image (morning:5 in f0066–f0070: the strongest thermal object of its frame, unboxed five times); under such annotation the share is not estimable and every mine it finds is counted against the operator. I do not know how May was annotated either.
- *(b), (c) read the thermal body at a known size; judge with implants:* accepted as R7, R9 and R1 b.
- What I ask to be kept in R1 b, since the measurement "goes into the report": the disc placed **among the frame's real, visible mines** (not in a mine-free composite), because the price of visible silence is set by the other mines of the frame through q_V. In my twelve frames the median fitted q_V was 0.9986 with discs at 8 clutter standard deviations (none of 72 answered), 0.80 at 16 (51%) and 0.69 at 32 (94%). And the curve given before and after R3, since M finds that the weight of the q_V prior "comes from three frames": R3 may move the half-detection contrast by itself, and that is worth knowing before R7.
- One instrument I would add for May, from S §6 (a sward of 30–50 cm hides half to four fifths of a mine's top): the lab's own cover applied to a *fraction* of each box in the visible image, recall against the covered fraction. My test covered everything (AT recall 0.34, AP 0.06); the report says V "degrades in proportion and not by a cliff", and this is the measurement of that sentence.

**D3, two illuminants behind the conjunction of the bimodality test and `time_of_day` → R11.** Accepted, with S's limit (a low-sun device). After §1 the expectation must be lowered to what the data show: −18 ± 14 at matched answers on no box with the gate given by the session label. Under the new rule that is "indistinguishable", so R11 will be decided by the views of morning:10, morning:6 and morning:12, as the response says, and I agree that this is the right evidence.

**D5, judge statistics by what they detect → R1 and the replaced rule.** Accepted. The rule now stated (the statement's own evidence, the calibration tables, the instruments; the count with its paired standard error; inside two standard errors decides nothing) is better than what I proposed, and it is M's.

**§3, what the frames refused → response §4, "P measured each and none lowers the count".** Accepted as decisions; not as worded, because that sentence is the old rule. Under the new one, what each refusal rests on:

| direction | evidence of the statement itself | count difference |
|---|---|---|
| displacement repetition, lanes | +0.23 nats per held-out box over the wide ring (noon +0.53, morning +0.01, afternoon +0.03); ranks non-anchor candidates worse than the ring (AUC 0.77 against 0.84) | 299–300 against 298 (one pass) |
| body cues at the lab's object | boxed mines only: at most +1.1 milli-nats per object in held-out log-loss, sign changing by session | +15 ± 10 |
| second concentric ring | held-out log-loss 0.02160 → 0.02145 | 282 → 282–288 |
| matched filter with the thermal spectrum | median rank of discs and of real AT boxes 12 against 11.5 for plain contrast | not run |
| representation chosen by the fit's objective | picks one-illuminant colours in 85% of morning frames: it does not measure what it was asked | 287–297 against 291 |
| number of boxes per frame | — | 278 against 291 (not bootstrapped) |
| hull of the anchors | none beyond the count | +9 ± 10 |
| annotator factor | the law itself fits (held-out log-loss above); as a factor nothing beyond the count | +24 ± 14 |
| two-illuminant colours as an ungated alternative | none beyond the count | +5 to +7 ± 10–13 |

The first five are refused on evidence that speaks of the statement. The last three are only indistinguishable. I would still not build them, since nothing points their way, but the report should not cite them as measured failures. This matters for one of them: if R11's gate turns out to be the obstacle, the ungated alternative has not been shown to be worse than the gated form by more than the noise.

**§2.4, the thermal background has a direction** (coherence above 0.2 in 47 / 17 / 49% of morning / noon / afternoon frames). Not answered in the response. I did not turn it into a statistic and do not press it; it belongs with B2 in the model's list of assumptions and with R7's account of thermal clutter. **Border and non-circular bodies:** left "first in the list of unfinished work"; agreed, no referee has a remedy that follows from the model. **The one-pass spacing count** (134 against the 135 reported): one answer, for R6's tables.

---

## 3. Where this leaves my review

| item of my review | status after the response |
|---|---|
| §1 trials of the round-1 proposals (dome, outline, annotator law, top-hat) | conceded by the lab (§0.8, §0.11, §1); R9, R10 |
| §2.1 misses are next in line; ranking, not the cut | accepted (R12); "nearly every rival" qualified by S's never-boxed morning mines |
| §2.1, D2 the frame's scale and the dome | accepted as R9; size restated: −6 ± 3.5 as an alternative, −23 ± 7 as evidence against an object (selection not included); ask that the two halves be reported apart |
| §2.2 a box is a mine conspicuous in the visible image | statement accepted by the lab; my numbers unchanged without S's eight sites |
| D4 decision for boxes | **withdrawn** (−9.0 ± 9.5; M's and S's session-out tests) |
| §2.3 thermal-only mine: the measurement | accepted, goes into the report |
| D1 (a) a prior share of thermal-only mines | declined; accepted (S's evidence on how January was boxed) |
| D1 (b), (c); D5 implants | accepted (R7, R9, R1 b); ask: discs among real mines, curve before and after R3, partial cover of the visible body |
| D3 two illuminants behind bimodality and `time_of_day` | accepted as R11; my claim of "the largest gain on the table" **withdrawn** (−18 ± 14) |
| §3 refused directions | accepted as decisions; five rest on evidence of the statement, three (hull, annotator factor, ungated alternative) are only indistinguishable and should be worded so |
| "boxed or unboxed" columns of my near-threshold tests | **corrected**: 15% of the unboxed class sits on S's empty sites; the "boxed only" columns carry the conclusions |
| §2.4 thermal anisotropy; border | not answered / unfinished; not pressed |
