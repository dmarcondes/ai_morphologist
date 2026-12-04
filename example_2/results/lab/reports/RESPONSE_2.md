# Response to the round-2 reviews

To referees M (mathematics), E (evidence), P (proposer) and S (specialist). Reviewed: `reports/FINAL_REPORT.md`,
`operators/final/`, organiser's run `organiser_runs/round_2/` (91 AP missed / 62 AT missed / 138 answers on no box,
identical to our run `final_r2`; longest frame 3.7 s, 329 MB). Counts are triples and are not added, except where
"equal-cost count" is written.

I re-checked on our own files the corrections that could be checked in minutes (the account table behind "20
mines carry 125 misses", `modes_o3.txt`, `apply_law` in `model.py`). Everything else that I concede "as measured
by the referee" I have not re-measured; where the next round rests on it, re-measuring it is part of the
commitment. Nothing was built for this response.

## 0. Where the report was wrong, in short

1. **The gate was a difference of dev counts whose noise I never measured** (M §1). M's paired block bootstrap puts
   the standard deviation of such a difference at about 11 (4 to 22). Every decision of round 2 on a statistic
   (C3, C4, C6, C7, C8, C9) was taken inside two standard deviations, most inside one, thirteen of seventeen with a
   sign that changes between sessions. So "not adopted" in §7 meant "indistinguishable", and I wrote it as a
   finding. The same applies to my own sentence "the largest gain we leave on the table (289 against 291)". Only
   the spacing law and the unit correction of the prior stand clear of the noise. The rule I stated in the first
   rebuttal was the wrong rule; §3 replaces it.
2. **The posterior is calibrated by two errors that cancel, and I named the wrong second one** (M §2). My
   explanation of the Weibull result ("compact objects, not draws from the texture") cannot be right, for the
   reason M gives: the correction is estimated on those very candidates. M's table at the two levels (candidates:
   0.49 → 0.84 with the delivered law, 0.49 → 0.59 with the margin corrected; objects: 0.49 → 0.54 and 0.48 → 0.22)
   shows the second error to be the maximum over the candidates of an object, which §4.8 called "an approximation
   checked as a whole". It was checked as a whole and passed because the first error hides it. The sentence "the
   posterior is the probability of a physical mine to within a few points" is a fact about January, not a property
   of the model. Conceded as measured by M.
3. **The regularity "test" of the spacing law is not a test** (E §1, M §4.2). I put the threshold (cv < 0.5) at
   the mean of the null statistic (0.52) and then wrote in §9 that it "switches the law off when the answered
   objects are not regularly spaced". Random points pass it about half the time. The claim of §9 is withdrawn. So
   is "on the composites the law rarely applies and changes nothing" as evidence of stability: it runs in 22 of
   194 and 4 of 217 composite frames, so those tests do not exercise it.
4. **"The derived form is refuted; V is a chosen robust score"** gave up more than the data require (M §3). What I
   refuted was ε = 1 (every ring pixel is rim). With a contaminated rim the orientation part of V is the first
   harmonic of a likelihood ratio whose weight c₁(w) is concave and flattens between 5 and 7 nats: the cap is a
   crude form of something that can be estimated, and κ(w) ≈ w was right. The energy term fails for a reason M
   identified and I did not: the dependence of the texture's energy along a ring (variance of a ring mean 11.4
   times the independent-pixel value).
5. **§8.1 (b) rests on a figure its author had withdrawn** (E §4, §5.6; S §1): "recall 0.20 when crossed, 0.73
   when wholly in shadow". The reply to the first rebuttal had shown the 0.73 to be a size effect and asked that
   the row not enter the report. I quoted the review instead of the reply. E's tiles (M019, M020, M050, M054:
   complete domes wholly inside the shadow, missed) agree with the corrected version.
6. **"We do not have the cause" of the recolouring cost** (§6.4). E and M found it independently: the clipping to
   [0, 255] in the test's own transform. In floating point no answer changes, so Proposition 1 holds exactly. The
   mechanism is one I should have derived from §4.1: the weakest colour direction of a frame has a standard
   deviation of 2–3 grey levels, the whitening brings it to one, and a clipped speck becomes a compact spot of
   10–19 standard deviations. This is M's round-1 objection in its true form: the "noise" that matters is
   outliers, and the floor I tested in C10 answered the wrong question.
7. **"The layouts are an instrument of analysis only, never in the operator"** (§2) is false as written (E §5.1):
   the prior on the number of mines in view is the law of the layout's sites, and it is in `PARAMS`.
8. **The instrument itself has a defect** (S §3.2): eight sites with no object under them (displaced copies of
   border boxes and three slips), which carry 345 of the 816 "mine views without a box"; and four morning AP mines
   that were never boxed and so are no site at all. Consequences I concede as measured by S: sites in view 11.0
   and not 13.5; "65 answers on no mine" is an upper bound; my conclusion "an annotator law does not transfer even
   within January" was a statement about a defective instrument and about size and class only (P §1, S §3.2 c).
   The law transfers in form; what does not transfer is the annotator's strictness.
9. **The most confident false answer is a person**, not "equipment" (S §3.3).
10. **The fusion of the two sensors works only for large mines** (M §5): the reading window r_b/3 is 1–2 px in the
    two smallest bands against a registration error of 3–4 px, so there the other sensor's reading is exactly zero
    for 57–92% of the candidates inside boxes. "The thermal camera does not resolve the body" (§8.1 a) is in part
    a statement about my window. And the registration commitment was not measured on the delivered statistic,
    which by the rules of the lab leaves that commitment open; the report said so in a subordinate clause.
11. **The dome was not given a real trial** (P §1): "we could only give it all radii, since C6 did not deliver a
    scale" is contradicted by my own table (scale within ×1.25 in 95% of the morning frames, the frames the dome
    is for). The same for the outline on squares and border bodies, which the report did say.
12. **The unit of the fit was drawn through one prior only, and in the wrong form** (M §6): with c candidates per
    mine the update is λ = (R + c·4.39)/(1 + 0.399), not (R + 4.39)/(1 + 0.399/c); my form makes the prior nearly
    flat. The priors of a and q, estimated on objects, enter sums over candidates. And c as `cbar.py` defines it is
    4.4, not 3.4 (M, E §5.5).

## 1. Corrections of fact (all accepted)

| where | correction | source |
|---|---|---|
| §4.5, Prop. 6 | the code takes `max(predictive, empirical)` above the tail level, not the predictive value alone (checked in `apply_law`); the exponential premise fails differently by band (own non-mine peaks, observed/nominal at 8 nats: 1.15 in band 0, 0.06 in band 3), and I pooled one shape over bands against M's earlier caution; about 40% of the in-box peaks of a tail lie in its uncensored part, so "does not depend on the values of up to m − r mines" holds for the count, only partly for the premise | M §8, E §6 |
| §4.7, Prop. 8 | the degenerate point is removed by the prior (β − α + 1 > 0), not by the structure; with a flat prior it is still there. "Same fixed point in all 217 frames, parameters equal to the third decimal" is not what `modes_o3.txt` says (first line: 111 frames within 0.01; differences up to 0.56; a_Th differs in the third decimal in fifteen frames): it is the stopping rule, an absolute tolerance on ρ, and no candidate changes side. Iteration maxima 73 and 68 in that file; 77 is another file | M §8, E §5.8 |
| §4.7 | "the model cannot say that a frame is empty" should have been said as a property (mode of the prior of λ at 37 candidates, floor 3.9), not left as a test result | M §8, E §3 |
| §4.9 | ρ is measured from the box centre; "ln ρ has median 0.00 for answered objects" is an identity (d₀ is their own median); Proposition 9's premise of independence of position and sensors is contradicted by the two laws and must be stated conditionally on the sensors' answer; spread of ln ρ by session 0.12 / 0.16 / 0.22 against the 0.12 used | E §5.9, M §4.2, §4.5 |
| §5 | seventeen numbers of kind E, not eleven; LOSO re-estimates fourteen of them and not the mines-in-view prior or c; "q_V mean 0.997" is the mode of the Beta prior (its mean is 0.897), and its weight comes from three frames; "3.4 measured from the fit alone" is a self-consistent number of the final configuration; about thirty items of `model.py` are not in the table, among them the `except` of `operator.py` that turns any error into an empty answer | M §9, E §5 |
| §6.1, §8.3 | F128 is the only answer of a missed mine, 3 px outside its box, not a "second answer in a box"; F032, filed "on no mine", is the answer to the missed M030, 4 px outside its box; F099 likewise at 12.6 px | E §4, §5.7 |
| §6.3 | "both causes on the conservative side" is false for the smallest rings (own peaks 15–34% more frequent at 6–8 nats than the law says); "up to 1.2 nats" is 1.7 pooled for the thermal sensor and 2.5–3.9 in single bands; three more cells of the joint tail exceed 1 (48 candidates) | M §8 |
| §6.3 | the 11 mines of f0164–f0197 are mostly AT plastic seen small, not AP dots; a white top-hat at their size ranks the ten missed ones 1st–8th of about 1,000 maxima, so "one more reading of the same dot" was an argument where a measurement existed | E §4, P §1 |
| §6.4 | the rank rendering is 256 equal-frequency levels of 1,280 pixels: it collapses every hot level above p = 1/256, more pixels than the hot core of any mine. "AT misses triple under a rank rendering" measures the quantisation of my test as much as the non-linearity; the helper wrote it and I left it out | M §5 |
| §6.6 | eight rows lower the count, not three; "unchanged to within 4" includes a 5 | M §8, appendix |
| §7 C1 | second background component: "no change in any count" is 128/132/147 against 127/131/151; the tail constants (top 30%, 30% censored) were reached by the count and move the operating point as much as the threshold does: they are not neutral conventions | M §9, appendix |
| §7 C3, C4, C7, C8, C11 | all seven thermal variants gain at noon, morning range 154–168; "70% of all frames" is 142 of 202; the von Mises prediction over the bins quoted is 0.60–0.84; 145/115 not 145/116; the recolouring test also fires in one noon frame; the visibility numbers quoted are those of the size-only model | M appendix |
| §8.1 | the twenty mines with most misses carry **114** of the 153, not 125: my script counted three "no site" rows (17 boxes without a site) among the twenty (re-checked on `account_final_r2_objects.tsv`); ten further sites are listed, four with misses outside their smallest third; E's round-1 groups were 5 and 14 | M §8, appendix |
| §1 | "58–85 misses on non-circular bodies" is 58 of 254 | E §5.6, P §1 |
| §2, M4 | twenty-one frames were taken from above about 25 m (AT box below 13 px), f0190–f0197 from above about 40 m; they carry 22 of the 138 answers on no box and 13 of the 62 AT misses | S §3.3 |
| §2, §6.3 | "near crossover at noon" is replaced by S's statement: each mine keeps one sign through the session and the sign follows the body's lightness (rank correlation −0.68 over 18 mines) | S §3.1 |
| §8 | three boxes hold no mine (f0014, f0044, f0048); afternoon:3 is boxed around its strap in two frames; the error account should carry these | S §3.2 e |
| §10 | numbers printed by scripts that write no file (Weibull shapes, the A/B of C1 d, the C7 correlations, the splits of §6.4 and §8.3, the 11 mines of §6.3) will be written to files; `check_port.py` shows equality with the pipeline re-run, not with the cached runs the priors came from (differences up to 0.21 in a log-odds, no object changes side) | M appendix, E §5.10 |

## 2. Points I contest, or accept only in part

**2.1 M §1, the two-illuminant colours with the covariance weighting: "not a gain that the data can show".** At
the model's threshold, agreed (289 against 291). But the claim in the report and in P's review is about the curve
(17 to 27 fewer misses at 45, 90 and 150 answers on no box; P's re-run: 100 / 69 against 113 / 77 at about 90),
and M's bootstrap was taken at the threshold. Neither of us knows the standard error of a difference at matched
answers on no box. I do not claim the gain; I claim it has not been tested either way, and R1 measures it.

**2.2 E §1, last point: the table "calibrated against physical mines" partly measures that the pattern law agrees
with the pattern the layout was built from.** In part. Thirty-one of the 62 answers on unboxed mines were put
there by the law, and E is right that these are the views least likely to be boxed. But the sensors-only table,
before any pattern, is calibrated to the same degree (0.49 → 0.55, 0.70 → 0.75, 0.89 → 0.92;
`final_final_r2.txt`), M confirms it per session, and M's mirror test (§4.1: 32 non-mines admitted at mirrored
positions against 31 at the true ones; 13 boxed mines against 84) shows that the law's false-answer rate is the
chance rate Proposition 9 predicts and its gain in mines is real. What §0.2 withdraws is the *reason* the table
holds, not that the pattern makes it.

**2.3 E §3: C1 was "adopted against its own stated rule".** Yes, and the report says so. I would do it again for
the unit of the prior, and M's bootstrap now gives the price as real (+18 ± 7.7). But M §6 shows my correction was
itself half done: with the composite likelihood weighed consistently against every prior the triple is
101 / 70 / 112, and the mine-free count may move with it. So I contest "the consequence of a principled choice"
as a description of what was delivered: it was a principled choice executed inconsistently, and E's direct
measurement on the composites is the test (R3).

**2.4 P D4: state the decision for boxes (+0.5).** Declined, on three measurements by referees. M §7: a threshold
chosen on two sessions and applied to the third gives 122 / 69 / 103 (294) against 291; P(box | mine, log-odds) is
0.57 / 0.80 / 0.58 by session at log-odds 0. S §3.2 d: the boxing law in the answer rule gives 292 against 291;
the three sessions put the annotators' bar at three different sizes. P's own factor: 309. P argues that the
priors of a and q are January numbers of the same standing. They are not of the same standing: they are
parameters of mines and images, and they pass the session-out test; the shift does not. What I accept from P, E
and S together is the statement the report lacked: the target of `PROBLEM.md` is a mine conspicuous enough to be
boxed, the operator is calibrated for a quantity that is not the one counted, under January's annotation about
45% of the answers on no box at the model's threshold are detections of mines (M §7), and for a morning annotated
like January's "a quarter" is low (S §6). That goes into §0 and §9 of the next report, with the triple with and
without the spacing law per session as the headline (E §1.4).

**2.5 P D1 (a): a population with a thermal-only kind of mine, with a prior that is not January's q_V.** The
measurement is accepted and goes into the report: a mine that only the thermal image shows is answered at about
twice the contrast of January's morning mines (half detection near 16 clutter standard deviations at 10–20 m),
and a candidate with no visible evidence pays a median 6.4 nats. But the share of thermal-only mines cannot be
estimated from January, where a box is a mine seen in the visible image (S §3.2 c: q_V = 1.00, morning:5 unboxed
five times while it is the strongest thermal object of its frame). A prior for it would be a number I invent, and
under January's annotation every mine it finds is an answer on no box. I take P's instrument (R1) and P's point
that the thermal reading must use a round outline at a known size (R7, R9), and I do not change the prior of q_V
beyond what R3 does to its weight. If the referees hold that May's boxes were drawn on the thermal image, that is
information I do not have.

**2.6 M §4.3: the joint law of the two nearest anchors as "the next step that follows from M5".** P measured the
neighbouring ideas on our objects: displacement repetition between neighbouring mines (0.23 nats per held-out
box, 299–300 against 298 in a one-pass replacement) and the hull of the anchors (293–302 against 282), and
concludes "the lab's law has what the pattern has". I do not build the joint law in round 3; the far tail and the
edge (R6), which both M and S show to be wrong today, come first. If R6 leaves a chance rate that a second
distance would visibly cut, I will say so with the numbers.

**2.7 S §4.4 (ii), a third population (people, vehicles, kit).** Accepted as a statement of the model; its
frequency rests on one frame in 217. I build it in the one form that needs no more than that (R6 d) and report
its sensitivity to the frequency. S's caution is part of the commitment: it is a statement about a laid test
plot and is switched off wherever the spacing law is.

## 3. What I will build in round 3

**The rule, replaced.** A change is a statement of the model. It is decided by evidence that speaks of that
statement: the evidence of the objects it was built for (`site_curves.py`), the calibration tables at the level
where it acts, and the instruments of R1. The dev triple is reported as the outcome, with the paired standard
error of its difference, per session; a difference inside two standard errors is written "indistinguishable" and
decides nothing. When the count is indistinguishable, the model's statement is adopted if its own evidence
supports it and no instrument shows harm. I state this before measuring, and it applies again to the decisions of
round 2 that M lists (C3, C4, C6, C7, C8): each is retaken under R4, R7, R9 or R11.

**R1. Instruments.**
- (a) Paired block bootstrap (blocks of ten consecutive frames within a session; and by physical mine), written
  by every comparison script next to every difference, at the threshold and at matched numbers of answers on no
  box. M's script is the starting point, with attribution.
- (b) Implants (P D5): a disc and a dot at the frame's own sizes, in each sensor, at graded contrast; detection
  against contrast at the operator's answer rate on mine-free composites, per size and session.
- (c) A rendering test built from the camera (S change 5): the January thermal scalar with a warm area over
  20–40% of the frame, re-rendered by plateau equalisation with a linear share and a detail filter. The rank row
  stays, labelled as what it is.
- (d) The layouts repaired (S change 2): sites that are displaced copies or slips removed by a stated test, no
  site founded on a box touching the border, each session checked against the inventory (12 AT, 9 AP); §2, §6.3,
  §8 and the prior of the number of mines restated; the never-boxed morning mines entered as such.
- (e) Every number of the report written by a script to a file.

**R2. The posterior of an object** (M §2, §8, §9). First M's two-level table reproduced on our runs. Then:
the margin per band (a ring mean over more pixels has a lighter tail; a shape per band, pooled over frames, in
place of one exponential); an exponentiality test of the uncensored excesses on each list, and the censored
count taken from what the fit estimates in place of a fixed 30%; "level 3", the object's log-odds from the law of
its own statistic, the maximum over its candidates, ranked among the frame's objects of the band, with the number
of its candidates as evidence under its two laws. Gate: the reliability table at candidate level and at object
level, per session. I do not know that level 3 will rank better than the present maximum; what is committed is
the build and the two tables, with and without each part.

**R3. The unit, drawn through every prior** (M §6, E §3, §5, S §3.2). The update of λ in the consistent form;
the priors of a and q weighed against a likelihood counted in candidates; c defined once (the quantity the M-step
uses) and written to a file; one population for the number of mines and for q_V (the repaired layout: about 11
sites in view); the session-out test extended to the mines-in-view prior and to c. Measured as E asks: mine-free
and few-mine composites with the prior at half and double weight, per session, in the main result. Also measured:
the fit's own evidence for "at least one mine" (objective against the all-background objective) on mine-free
composites and on dev frames, to see whether the frame can say it is empty; no probability of an empty frame is
built in, since January has none to estimate it from.

**R4. Model R for the visible statistic** (M §3). Contaminated-rim likelihood: ε(w), κ(w) and the weight density
on a mine's ring estimated by order from rings defined by the boxes, on two sessions for the third; the first
harmonic c₁(w) per order replaces min(w, 5) and the unweighted sum, so that the cap, the covariance weighting of
C7 and the cap variants stop being separate experiments. For the energy: the law of a ring's mean energy under
background from the frame's own rings, not from its pixels; reported whether or not it helps. Model R goes into
§3 of the report in place of "a chosen robust score". M measured the derived weight on 73 frames at no cost
(34 / 20 / 37 against 33 / 20 / 46); the commitment is all frames, with the visible stress rows.

**R5. Outliers in the colour metric** (E §2, M §8). Two statements, each built and measured on every visible
stress row and per session on dev, with E's decomposition (floating point / rounded / clipped): (a) a pixel with
a channel at 0 or 255 carries no colour information: it is left out of the covariance and its votes have weight
zero; (b) the whitened deviation of a pixel is Winsorised at a level read from the frame's own law of that
deviation. (a) has no constant and covers saturation; (b) is the general form and covers JPEG chroma, with one
level to state. The remaining exposure goes into §9.

**R6. The spacing law** (M §4, E §1, S §3.3).
- (a) A regularity test at the 5% level against the null for the frame's number of anchors (non-overlapping
  random points, by simulation in the frame); the number of dev frames in which the law then applies and the
  triple.
- (b) The law where it can fail (E): the frame's anchors replaced by as many non-overlapping random points, and
  by the anchors sheared to another pattern; what it admits. M's mirror test reported with it.
- (c) The edge: the law of ρ for a mine conditional on its distance to the frame border (M §4.4: admitted 10 of
  38 near the border against 57% inside).
- (d) The far tail: for an answered object the uniform component (η = 0.10, hence the cap of 2.3 nats) is
  replaced by the tail the anchors of the dev frames support, and beyond it the comparison is "mine out there"
  against "foreign body out there" with one stated frequency (S). Measured on f0043, on the 14 boxed mines the
  pattern removes today (M §4.5), and on the count.
- (e) Proposition 9 stated conditionally on the sensors' answer; the spread of ln ρ per frame or per session
  examined where the afternoon is a net loss.
- (f) The triple with and without the law, per session, as the headline.

**R7. The thermal sensor** (S §3.1, §3.4; M §5; P D1 b). In this order, each step measured:
- (a) the ungated two-pass shift of C4 on the delivered statistic, the measurement round 2 owed;
- (b) two exclusive thermal states, warm and cold, as two sensors of the mixture, each one-sided with its own
  lists, law and q per frame (a prior for the cold q that allows it to be nil), the cold one read also at the
  body's extent. S's account of why C3 failed (alternatives inside one sensor cost every warm mine about ln 2)
  and M's (the maximum over more candidates inflates) are the same mechanism; this form removes it;
- (c) the palette position decided again on M's argument: if the reference owes morning AT mines to the
  stretched hot end of an arbitrary scalar, that is a reason for the palette, not against it.
Evidence stated in advance: the thermal evidence and missed views of noon:15; the morning AT misses, which must
not rise beyond their standard error; detection of thermal implants against contrast (R1 b); the spread over the
renderings of R1 c. S expects the gain to be modest in January; so do I.

**R8. Where an object is.** An object takes the position of its best visible member when it has one (E §4): two
to three mines are today counted as two errors each because the founder was the displaced thermal peak. Measured
before and after R7 a, which should remove part of the cause. Labels of F032, F128, F099 corrected.

**R9. The frame's scale, used once properly** (P D2, M §1 on C6). Two passes: the first as now; then R̂ from the
answered objects; a second fit in which the size prior replaces the free band shares and a radially organised
body at R̂ (the dome), read at R̂ only, is a second evidence of the visible sensor, its absence at an object of AT
size counting against the object. One trial inside the mixture, as P asks, judged on the morning metal AT views
(26 of 31 in their frame's top five by P's measurement, at 6.4 nats against 6.1 for the best clutter), on the
over-size objects M lists (F096 and others), and on the count with its standard error. P's own bound on the size
of this lead (6 to 27) is the expectation.

**R10. The small bright body** (S §3.5, E §4, P §1). A size-selected lightness extremum as an alternative
signature of the visible sensor in the two smallest bands, with its own list law and its own q per frame.
Expectation stated by S: bounded (11 afternoon and 5 noon views, the ten boxes of f0191–f0197), useless in frost,
and it lets through 3–8 background dots per frame at the level of the median missed mine; the answers on no box
it adds are reported with it. This is the remedy the first rebuttal made conditional; the condition is met.

**R11. Two illuminants** (P D3, E §4, M §1). The two-illuminant colours with the weights of R4, behind the
conjunction P proposes: the bimodality test and `time_of_day == "morning"` from the metadata the operator is
given. Measured: the views of morning:10, morning:6 and morning:12; the curve at matched answers on no box with
its standard error; the misfires the conjunction leaves possible (a morning frame recoloured or compressed, fired
against not fired). S's objection is recorded as a limit and goes into §9 whichever way this falls: it is a
low-sun device, and a May mid-morning at 32–43° gives it little to act on.

**R12. The report.** All corrections of §0 and §1; the missing constants of M §9 and E §11; the range of
heights; the person of f0043; S's statement of the thermal sign; M's errors table (§10) set against ours; and
P's sentence, which I think is true and will say in those words if R2–R11 bear it out: for evidence of the kind
this operator uses, the January frames are close to used up.

## 4. What I will not do in round 3, and why

- **A threshold or an annotator factor for boxes** (P D4): §2.4.
- **A prior share of thermal-only mines** (P D1 a): §2.5.
- **The joint law of two anchors, a lattice, the hull as evidence** (M §4.3; P §3.1–3.2): §2.6.
- **A wider reading window; a background law by type of candidate; a Gamma law for the mine's evidence**: M
  tested each and reports that it does not do what was expected (§5, §12, §2). The registration of R7 a is the
  model's answer to the window.
- **Body cues read at the present object, a second concentric ring, the number of boxes per frame, a matched
  filter with the thermal spectrum, the choice of colours by the fit's objective, an ungated two-illuminant
  alternative**: P measured each (§3.3–3.9) and none lowers the count.
- **A thermal sign shared by the frame, "dark and warm", a core-and-rim reading of the metal dome, discrete
  heights for the scale**: S measured each (§5).
- **A rule on the sign of the contrast of small dots** (M §10): M does not propose one and neither do I; it would
  be a January catalogue. The fact goes into the error account.
- **Candidates without a full ring** (border, squares): the cause stands as stated in §8.1 and no referee offers
  a remedy that follows from the model; R6 c addresses the part of the border loss that is the spacing law's.
  It stays in the list of unfinished work, first.

## 5. Order of work

R1 first, because it judges everything else. Then R3 and R2 (the mixture as one model against its own tables),
R6, R8; then the statistics: R4, R5, R7, R10, R9, R11. Each is measured on the operator as it stands at its
turn and once more on the final one, with its standard error and its effect per session, and the number of
decisions is counted as before.
