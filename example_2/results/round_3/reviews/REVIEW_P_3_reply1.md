# Reviewer P — reply to the response to round 3

Read: `reports/RESPONSE_3.md`, the three other reviews of this round, and their scripts where they touch my findings. New numbers below come from `reviews/P3r_ground_control.py` → `P3r_results_ground_control.md` (a helper's control run of the delivered operator on the 75 morning frames) and `reviews/P3r_lookalike.py` (the helper's per-body colour table of round 3, re-read).

In short. I accept the response on every point, including the three proposals it declines. Two sentences that the response now rests on my review need correcting before they go into the report, and both corrections are mine to make: the dome's margin (§1.1) and "no more than three bodies look alike" (§1.2). One request stands on the wording of the "out of reach" statement (§2, on §2.2–2.3).

---

## 1. What I correct in my own review

**1.1 The dome's margin: "43 of 50" stands with a control beside it; "50 of 50" is withdrawn.** The response records "a step of 4 to 8% per channel finds it in 43 of 50 views" as the most precise statement of the dome's cause (§2.6, §2.8). That figure came from my invalid instrument, and I had not run the control it needed: the same disc of original ground with no body in it. Run now, six mine-free discs per morning frame, 450 in all:

| morning frames | empty discs answered | dome (morning:10) found, of 50 | answers on no box |
|---|---|---|---|
| untouched | 0% | 22 | 64 |
| ground recoloured at half strength (blue −8%, red +4%) | 10% | 42 | 138 |
| at full strength (blue −16%, red +8%) | **72%** (326 of 450; median score +4.0, untouched −6.4) | 46 | 485 |
| full strength, kept disc inside the body, no empty discs | — | 49 | 161 |

The second and third rows are the sets with the empty discs added, so their answers on no box include 44 and 326 answers on those discs; without them the first instrument had the dome at 43 and 50.

- At full strength the operator answers a bare closed colour step with nothing inside it nearly three times in four. "50 of 50" therefore says nothing about the dome and I withdraw it.
- At half strength a bare step is answered one time in ten and the dome goes from 22 to 42 or 43 views. That is the usable statement: a closed step of 4 to 8% per channel is enough for the dome and mostly not enough for empty ground. The report should carry the 10% with it.
- The last row does not isolate the body either: with the kept disc inside the body, the body's outer part is recoloured with the ground and a step is left there. I make no claim from it.
- A by-product the lab may want as an instrument row: a disc of the frame's own ground, same texture, no rim, differing by 16% in one channel, is answered as a mine in 72% of trials. It is the lab's visible implant read in units of a camera's white balance, and it is S's flowers without the flower.

**1.2 "No more than three bodies of this field look alike" is not my fact.** Q9 sets its group size of five on it and attributes it to me. I did not state it. S gives the caution (three pink AT bodies and two grey ones are near twins). The helper's table of mean body colours says the margin is thinner than three against five:

| largest group of bodies of one session whose mean colours all agree pairwise within *d* within-body standard deviations | d = 2 | d = 3 | d = 4 |
|---|---|---|---|
| AT-sized, morning / noon / afternoon | 2 / 3 / 3 | 3 / 3 / 3 | **4 / 4 / 4** |
| AP-sized, noon / afternoon | 3 / 4 | 4 / 4 | 4 / **5** |

The groups of four AT bodies are the olive ones (noon 7, 9, 12, 13; afternoon 3, 5, 12, 14), whose colour is the ground's. A frame's views scatter more than a session's means, and Q9's test is relative to the frame's chance groups, so I cannot say what it will do; I can say that five leaves a margin of one body, or none among the afternoon's AP bodies. Q9's own instrument (refused if any boxed mine found now is lost to a kind) is the right guard, and I would add the olive AT bodies by name to its evidence, next to the pink twins.

**1.3 "The variation is mostly in which mines were boxed" needs M's qualification.** My reading of the floor (46% of the sum against boxes, 18% against mines) stands as a comparison. But M §1.3 shows that in a frame the fit calls empty every score falls to about −10, and M §1.1 that the posterior is wrong by size. Both put part of the frame effect, and part of the order, in the fit. Nine of my 48 misses with nothing above them are in frames with at most three answers. So the floor is a property of the round-3 scores, and Q2 and Q3 will move it.

**1.4 S found the same thing independently and counted it better.** S §3.2 has 46 and 78 where I have 48 and 76: S counts the rivals that lie on no mine, I counted every unanswered object on no box. S's is the count the "out of reach" sentence needs. S also built a catalogue of the bodies per session (`reviews/S3_catalogue.py`); the cross-session identity is what my figure adds.

---

## 2. My findings and proposals against the response

**§1, the thermal body at the frame's scale was never built → Q4.** Accepted. Reading the other sensor one band up or down is not the reading I described, but it is aimed at the same defect and it has M's measurement behind it (noon:15: 14 missed views to 7 or 10). Nothing stands.

**§2.1, the same twenty-one bodies → response §2.6, into §2 and M1.** Accepted. With §1.2 above for the use Q9 makes of it.

**§2.2, the floor → §0.12, Q11, Q12.** Accepted, and the response states it more carefully than I did. Two requests on its use, neither a new commitment:
- Recompute the floor, against boxes and against mines, after Q2 and after Q3. Q2 changes the order inside frames and Q3 the scale between them; the response expects Q2 to raise the count at the threshold (M's crude trial: +33 ± 14.1). The floor is the reading that can tell a better order from a moved cut.
- The oracle chooses among thresholds after seeing the boxes. Beside it, give the floor of a calibrated score with the same number of marginal objects per frame (a simulation of the operator's own posteriors), so that the reader sees how much of 293 → 160 any honest score would show.

**§2.2–2.3, the wording of "out of reach" (Q12).** This is the one thing that stands. The lab's rule asks for a showing that "nothing in the images tells it from a right answer". For the boxes with nothing above them that is not literally so:
- In its own frame such a box is the next object and it is a box. Lowering that frame's cut to it costs nothing there. What it is exchanged with are answers in *other* frames.
- Inside a session the images do tell which marginal mines are boxed: one cut in pixel size per body is wrong in 38 of 2,034 views. What fails is transfer: the body's cut fitted at noon and applied in the afternoon is wrong in 31 of 160 views, a pooled cut in 34.
- E §4 reads the 32 misses within 0.5 of the threshold as "not out of reach"; S reads 78 as out of reach. Both are right about different things.

So the sentence I would write is: *the order is right and the bar is the annotators'; inside January the bar is a function of the session and the body, which an operator could use only by memorising January; no frame-level quantity predicts it (a cut at the gap, the frame's size, the number of answers; three fitted bars in round 2).* That is "out of reach for an operator that must also work in May", supported by failures to find, not by a demonstration. And it should be claimed only after Q2 and Q3, for the boxes still in that position (§1.3).

**§2.4, the bodies behind the order errors.** Not contested; Q4 and Q10 take two of the groups. The dome's sentence: §1.1.

**§2.5, one gain per channel → a standing row (§2.6, Q11).** Accepted. My gains were the ratio of the olive bodies to the ground, an accident of the instrument. For a standing row, fix them in advance (one channel at ±8% and ±16%) and give each in floating point and rounded to 8 bits, as E's decomposition of round 2 did, so that Proposition 1 and the rounding are read apart.

**D1, the generator → declined (§2.6).** Accepted for round 4, with the conditional the response states. On its three grounds:
- (i) "A pasted body has a closed step at the mask": after §1.1 I concede more than the response asks. The operator answers a bare step of 16% three times in four, so a mask that is wrong by a pixel can make the evidence. The control I proposed (bodies re-pasted on their own unchanged frame must reproduce the count) is the test of a mask, and the empty disc is now its companion. But the objection is not special to bodies: the lab's own disc implants and box covers are pastes with edges, and they would deserve the same two controls.
- (ii) the thermal gain of another session, and (iii) the paste entering the priors: accepted.

**D2, the frame's cut as a quantity → declined (§2.7).** Accepted. I expected the trial to fail and said so; the floor is kept, which is the part worth keeping.

**D3, a ring may leave the frame → Q10.** Accepted as written. M's mirror-image answers (F003, F122) are evidence I did not have, and the named instrument (answers within 12 px of the border) is the right one.

**D4, a local colour metric → declined (§2.8).** Accepted. After §1.1 I have less for it than I thought: the half-strength step that finds the dome is also answered on empty ground one time in ten.

**§4, the seven refusals.** Not contested in the response. Unchanged.

---

## 3. Where this leaves my review

| item of my review | status after the response |
|---|---|
| §1 trials of the round-2 proposals; thermal at the frame's scale not built | accepted; Q4 |
| §2.1 the same twenty-one bodies in all sessions | accepted by the lab; "no more than three look alike" **corrected** (groups of four olive AT bodies in every session, five AP-sized in the afternoon) |
| §2.2 the best-cut floor (54 / 48 / 58) | accepted as an instrument; ask: recomputed after Q2 and Q3, with the floor of a calibrated score beside it; **qualified** by M §1.1 and §1.3 |
| §2.3 a box is a body above a size of its own, session by session | accepted; **stands on the wording** of "out of reach": order right, bar the annotators', lawful inside a session, not transferable; to be claimed after Q2 and Q3 |
| §2.4 the dome's margin | "43 of 50 at 4 to 8% per channel" stands **with its control** (bare step answered 10%); "50 of 50" **withdrawn** (bare step answered 72%) |
| §2.5 a per-channel gain moves the count | accepted as a standing row; ask: gains fixed in advance, float and 8-bit apart |
| D1 May from January's bodies | declined for round 4; accepted, with ground (i) conceded and extended to the lab's own pastes |
| D2 the frame's cut | declined; accepted |
| D3 a ring may leave the frame | accepted as Q10 |
| D4 a local colour metric | declined; accepted |
| §4 refusals (map, profile, colour three ways, cut by body, olive ground, gap) | not contested; unchanged |

Limits of this reply. The control was run on the morning frames only, with the gains of the first instrument reused. The look-alike table is from session means of boxed views, in units of within-body spread, not from the frame-level test Q9 will use. I did not re-measure anything of the other referees.
