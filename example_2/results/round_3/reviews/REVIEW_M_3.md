# Review M (mathematics), round 3

Scope: is the theory correct; is the model a model of the images, of what is sought and of what it is confused
with; is the operator what follows from it; which steps, constants and choices do not follow; where is the model too
weak to explain an error or to remove it.

**What I read and ran.** `operators/final/model.py` and `operator.py` in full; `LAB_PROMPT.md`, `PROBLEM.md`; my
predecessor's review and its reply to the rebuttal (I start from the corrected version), the replies of E, P and S,
and `RESPONSE_2.md`; `work/STATE.md`, `work/r3/README.md`, the scripts behind the constants (`work/r3/hyper.py`,
`calib.py`, `labels.py`) and the round's result files (`modelR_results.md`, `thermal3_results.md`, `r4_stress.txt`,
`passes_final3.txt`, `calib_final5.txt`, `loso_final5.txt`, `loso_parts_final5.txt`, `registration_final_r3.txt`,
`r3_composites_final5.txt`); the organiser's run `organiser_runs/round_3/`; then the report in full. I looked at
every one of the 151 missed boxes and 142 answers on no box, visible and thermal crop side by side with the
operator's own numbers (`reviews/m3_sheets.py`; sheets and table in `/tmp/revM3/`). I split the delivered operator
at its candidate table (`reviews/m3_lib.py`): the inference from the cached tables gives the organiser's answers in
all 217 frames (90 / 61 / 142, no score differs), so the variants of steps 4.6–4.10 below are measured on the
delivered operator itself, in under a minute each. Helper agents did the computing, one bounded task each (object
law, spacing law, registration, priors, candidate level, number of mines, footprints, JPEG lattice, the check of
the report's numbers, the sheets); scripts are `reviews/m3_*.py`, outputs are under `/tmp/revM3/` (scratch: the
scripts regenerate them, and every number used is in this text). I checked the helpers' reproductions against the
organiser's run or the lab's files (each reproduces the number it starts from exactly) and read their tables; I
did not recompute their bootstraps. Counts are *AP missed / AT missed / answers on no box* and are added only
where "sum" is written; "±" is the paired block-bootstrap standard deviation of a difference, as the lab's.

**Verdict.** Round 3 built its twelve commitments, put a standard error beside every difference, and says without
softening that the count did not move (+2 ± 12.8). What was wrong in the mathematics of round 2 is repaired where
my predecessor asked: the unit goes through every prior, Proposition 9 is conditional, the degenerate points are
named, the gate that was no test is replaced by a probability. I confirm a good part of it independently (§10).
Four things stand against the report's own reading of the round.

1. The claim the round rests on, "the score is the probability of a mine at the level of the object", is true of
   the average over the objects of a frame and does not hold by size: at a stated 0.5, objects of 2–6 px are
   mines 70% of the time and objects of 8–29 px 10–20%. Round 2 was calibrated by two errors that cancelled
   in every object; round 3 is calibrated by two populations that cancel across objects (§1).
2. For small mines the two sensors are still two operators side by side: 95 of the 151 missed boxes have a
   thermal evidence of exactly zero at the object that decides them; the cold mine of noon is read as silent where
   the thermal image has two or three nats one band up, and a reading across two bands halves its misses (§2).
3. The two statistics are those of round 1, for the third time. Seven statements about them were built with
   their evidence named in advance; the rule that judged them has become a veto by any one of some twenty
   instruments, and it was not applied to the changes of the inference that were adopted (§3). The model (M1)
   now states one visible statistic and the operator computes another.
4. Of the forty January numbers, the eighteen of the spacing law include a law of *this operator's own misses*,
   on which a third of the boxed mines it admits depend, and more than half of the variance of the "hierarchical"
   priors of a is the sampling noise of the estimator and the rest is three sessions, not frames (§4, §5).

---

## 1. The object posterior: calibrated on average, not by size; and the fixed point the model states is not what runs

**1.1 One null for all objects.** §4.9: "the object is one thing with one statistic, and that statistic has its own
background law, which the frame supplies": one list law for the 600–800 objects of a frame, whatever their size.
The statistic is a maximum over the object's candidates, and an object on no mine owns 1.8 / 3.4 / 5.4 / 10.7
candidates on average by band of its founder (a mine: 2.4 / 8.7 / 24 / 48). On the objects on no mine of the
registered frames (`reviews/m3_obj_tables.py`, `/tmp/revM3/obj/result.md`), the share with z > t divided by e^{−t}:

| objects on no mine | t = 1 | 2 | 3 | 4 | 6 |
|---|---|---|---|---|---|
| all (131,455) | 1.00 | 1.03 | 0.98 | 0.95 | 0.78 |
| owning 1–2 candidates | 0.23 | 0.08 | 0.05 | 0.04 | 0.03 |
| owning 3–5 | 1.18 | 0.88 | 0.65 | 0.52 | 0.33 |
| owning 6–10 | 2.24 | 2.76 | 2.64 | 2.41 | 1.44 |
| owning more than 10 | 2.62 | 4.72 | 5.89 | 6.74 | 7.69 |
| founder in band 0 / 1 / 2 / 3 | | | 0.38 / 0.80 / 1.56 / 2.39 | | |

"Background z ~ Exp(1)" holds within 5% up to 4 nats for the pooled objects, which is what Proposition 10 (ii)
promises and what the lab checked; inside a stratum it is wrong by factors from 0.04 to 7. This is the second of
the two errors my predecessor found (the maximum over the candidates of an object), repaired on the margin and
left in the conditional law. The reliability table follows it (final posterior; mean → share on a physical mine,
n; my labels reproduce the lab's row exactly; `reviews/m3_bandnull.py`):

| | 0.2–0.4 | 0.4–0.6 | 0.6–0.8 | 0.8–0.95 |
|---|---|---|---|---|
| all objects (the report's row) | 0.28 → 0.28 (358) | 0.49 → 0.51 (154) | 0.70 → 0.77 (98) | 0.88 → 0.92 (106) |
| founder in band 0 (2–3 px) | 0.28 → 0.43 (76) | 0.49 → 0.69 (29) | 0.69 → 0.82 (17) | 0.89 → 1.00 (21) |
| band 1 (4–6 px) | 0.28 → 0.40 (139) | 0.49 → 0.72 (67) | 0.70 → 0.84 (45) | 0.87 → 0.98 (45) |
| band 2 (8–12 px) | 0.27 → 0.14 (93) | 0.50 → 0.21 (38) | 0.69 → 0.69 (29) | 0.89 → 0.83 (36) |
| band 3 (15–29 px) | 0.28 → 0.02 (50) | 0.47 → 0.10 (20) | 0.71 → 0.43 (7) | 0.88 → 0.75 (4) |
| owning more than 10 candidates | 0.28 → 0.16 (116) | 0.50 → 0.31 (62) | | |
| owning 6–10 | | 0.48 → 0.63 (63) | 0.70 → 0.87 (39) | |
| the 21 frames from above 25 m | | 0.49 → 0.75 (16) | | |

"0.49 → 0.51" is the mean of 0.70 for the small objects and 0.17 for the large ones. Round 2 was calibrated by two
errors that cancelled inside each object; round 3 is calibrated by two populations that cancel across objects. It
is the report's "measurable gain of round 3", and it is a fact about the mix of sizes in January's frames. Both
halves are visible in the errors. *Small objects, under-confident by about a nat:* 29 missed boxes carry at least
7 nats of visible evidence with no thermal reading (15 at least 8, four at least 10), and the strongest end just
below the threshold: M115 12.5 nats → −0.6, M117 10.9 → −0.1, M118 10.5 → −0.3, M142 10.1 → −0.2 (three of them
in frames with two to five mines, where §1.3 adds to it). *Large objects, over-confident by one to three nats:* 11 of the
66 answers on no site
have a radius of 15 px or more and 7 own more than 40 candidates (F004, F046, F067, F093: thermal patches and
tufts at r = 23 px with 46–72 candidates; the person of f0043 has 81). These are the "over-size objects" of my
predecessor's table; the size law that was to refuse them (R9) "breaks the list law", and the list law is the
reason they are answered.

The lab tried a list per band (245 misses @138 against 201: the list of a band is too short for its tail) and the
number of candidates as an independent evidence (1,064 answers), and kept the pooled law without looking at it by
stratum. Between one list and four there is a statement that keeps one tail: *the bands differ by the location of
their bulk*, which the many background objects of a band give without its tail. I tried its crudest form, as a
test and not as a proposal (M centred in each band on that band's 70% quantile, then the delivered law on the
pooled values; nothing re-estimated; `reviews/m3_bandnull.py`, `m3_bandnull2.py`): reliability at 0.4–0.6 becomes
0.40 / 0.63 / 0.41 / 0.43 by band and 0.50 → 0.49 pooled; the triple is **64 / 61 / 201** (sum +33 ± 14.1), that
is 26 more AP boxes found at the same AT misses for 59 more answers on no box, of which 32 on mines without a box. At the delivered 142 answers on no box it misses
71 / 72 against 89 / 61 (143 against 150; at 100 answers, 165 against 173; not bootstrapped, and I read it as "no
worse"): the ranking is kept and AT misses are exchanged for AP finds; band 0 overshoots in this crude form
(0.50 → 0.40). So the delivered
count at the threshold is also a product of the miscalibration: answering the small objects at their true
probability costs more answers on no box than the boxes reward (the fact of §6.2, once more). I do not ask for
this variant. I ask that the table by band stand beside the pooled one in §6.3, that §0 say "on average over the
objects of a frame", and that the null of the object statistic be made a statement about size before it is called
the probability of a mine.

**1.2 The fixed point.** §4.9: "one pass of (4) is used, and that is a convention: the statement of the model is
the fixed point … we stop at one because the count, here, is distinguishable" (+19 ± 5.5 for two passes). I ran
the passes to convergence on the delivered operator (`reviews/m3_obj.py`):

| passes | final triple | answers on no box | sum minus one pass | misses @138 | reliability 0.4–0.6 / 0.6–0.8 |
|---|---|---|---|---|---|
| 0 | 104 / 76 / 92 | 92 | −21 ± 10.2 | 146 | 0.49 → 0.68 / 0.71 → 0.91 |
| 1 (delivered) | 90 / 61 / 142 | 142 | | 152 | 0.49 → 0.51 / 0.70 → 0.77 |
| 2 | 85 / 58 / 164 | 164 | +14 ± 8.2 | 156 | 0.49 → 0.46 / 0.69 → 0.73 |
| 4 | 82 / 55 / 171 | 171 | +15 ± 7.2 | 156 | 0.48 → 0.46 / 0.70 → 0.70 |
| 12 | 82 / 55 / 170 | 170 | +14 ± 6.6 | 156 | 0.46 / 0.71 |

The iteration converges: no frame changes its answers after the seventh pass, none collapses, 25 frames gain one
to three answers, one (f0068) keeps a cycle of 0.1 nat without changing an answer. So the fixed point exists, it
is as well calibrated as one pass (0.70 → 0.70 where one pass has 0.77, and 0.88 → 0.90 against 0.94 in the lab's
own table; 0.46 at a stated 0.48 below), it ranks the same (152 against 156 misses @138), and it answers 28 more
times on no box to find 14 more boxes. Three remarks. (i) The figure that justifies the
stop, +19 ± 5.5, was measured on the superseded assembly (`sens_final3.txt`); on the delivered one the lab's own
table has +14 ± 7.8, which its rule calls indistinguishable, and under that rule "the statement is then adopted if
its own evidence supports it". (ii) The number of passes is a threshold in another place: 0, 1, 2, ∞ passes give
92, 142, 164, 170 answers on no box along one ranking. §6.2 says "we do not shift the threshold"; the pass count
shifts it, and it was set where the count against boxes is lowest. (iii) §0, "no constant was set by searching
the error count", is therefore not true of this constant, and the report says so itself in §4.9. Either the
fixed point runs and §9 states its cost against boxes, or the pass is filed with the tail constants as "reached
by the count".

**1.3 The number of mines is plugged in at its mode.** The object mixture takes the maximum a posteriori μ and
returns ln(π/(1 − π)) + ln LR at that value. The model says μ has a posterior, and with a prior whose mode is at
zero the two differ exactly where the report's new claim is ("the operator can say that a frame is empty"). With
m = 700 objects and the fitted a and q, one strong object crosses ½ at z = 10.3 with the plug-in and at 9.6 with
μ integrated (a one-dimensional integral; `reviews/m3_mu.py`); three strong objects 9.2 against 9.0; ten, the
same. Below its crossing the plug-in falls to the floor: one object goes from −7.9 at z = 9 to −0.7 at z = 10,
where the integrated log-odds moves from −3.3 to −0.5. So in a frame that the fit calls empty every score is near
−10 whatever the object (f0191: best object, a boxed mine with 10.8 nats of visible evidence, −7.7; integrated
−0.3), and the score is not "on the same scale on every frame" as `PROBLEM.md` asks. On the counts the difference
is small and I do not claim more: dev 83 / 58 / 150 (−2 ± 4.3; 18 frames change; f0164 is answered), composites
with 1–3 boxes 31 / 30 / 110 against 32 / 31 / 99 (+9 ± 3.1), mine-free composites 150 answers against 146. What
I ask is the statement: "the operator can say a frame is empty" is a property of a point estimate at the boundary
of its domain; under the stated prior and a frame without a strong object the posterior of μ is spread over the
order of one mine, not a point at zero, and "its mode is zero" is a property of the parametrisation in which the
maximum is taken (the same exponential law has its mode at μ = 11.5 as a law of ln μ). The exponential law removes the floor of the Gamma law; it is, in effect, no prior on
μ (λ = R/1.087), and I would call it that.

**1.4 What holds.** The object fit does not depend on its start: from 48 starts every frame ends with the same
answers (spread of the objective below 0.01), including the three frames without an answer. The pooled
reliability holds with a session left out (0.28 → 0.27, 0.49 → 0.52, 0.70 → 0.78, 0.88 → 0.89 on the lab's
held-out run), so the four object priors are not what makes the pooled table. And the candidate level earns its
place under Proposition 10: with no mixture at the candidate level (sum of the two evidences) the object law
gives 191 misses @138 against 152 (+39 ± 11.6); with a and q fixed at the means of their
priors and no per-frame fit, 169 (+17 ± 9.1; 71 / 66 / 228 at the threshold; with the caveat of §5 on that
variant) (`reviews/m3_cand_*.py`).

## 2. For small mines the sensors are not fused: the reading is exactly zero, and one cause is the band

**Fact.** At the object that decides a box, the thermal evidence is exactly zero in 95 of the 151 missed boxes
(morning 35 of 61, noon 35 of 52, afternoon 25 of 38), and in 64% / 46% / 24% / 8% / 2% of the *found* boxes of
half-size below 4 / 4–6 / 6–9 / 9–14 / above 14 px (`reviews/m3_zero_th.py`). The report says it (§4.4: the
registration lowers the share of zero readings by 2–3 points; "for small mines the sensors are fused weakly") and
stops there.

**On the images.** The mine noon:15 (metal AP, half-size about 5 px; 14 of its 27 views missed) is, in most of its
missed views, the darkest compact blob of its thermal tile (M062, M063, M066, M067, M068, M070, M075, M076, M097,
M113 of my sheets), about twice as wide as the visible body. The operator reads a thermal evidence of exactly 0 in
ten of the fourteen. I had the causes measured (`reviews/m3_foot_run.py`, `m3_foot_analyse.py`,
`/tmp/revM3/foot/`), and one of my own expectations failed.

*The band.* A candidate reads the other statistic in its own band only. For noon:15 the visible rim is found at
4.9 px (median) and the thermal extremum at 9.5 px, one band up, cold in 23 of the 27 views: the visible candidate
looks for the body where the thermal camera's blur has not left it. I expected this to be a law of footprints and
it is not: over all boxes the thermal maximum lies in a higher band than the visible one in 15% (49% below 4 px
half-size) and in a lower band in 46%; and where the operator reads zero, the next band holds 4 nats or more in
0.2% of the boxes, as at control places (0.1%). Yet the statement, built as a reading (a visible peak reads the
thermal statistic in its band and the next one up, a thermal peak the visible statistic in its band and the next
one down; nothing re-estimated), does this:

| | triple | sum minus delivered | at 142 answers on no box | noon:15 missed, of 27 | noon AP missed |
|---|---|---|---|---|---|
| delivered | 90 / 61 / 142 | | 89 / 61 | 14 | 50 |
| both readings across two bands | 73 / 64 / 167 | +11 ± 7.5 | 78 / 68 | 7 | 37 |
| visible peaks only | 82 / 64 / 147 | 0 ± 7.0 | 82 / 64 | 10 | 44 |

Of the 51 answers on no box that the first variant adds, 18 are on mines without a box. Under the lab's rule this
is a statement whose own evidence is for it (the views it was built for halve) and whose count is
indistinguishable; the gain comes from many weak readings (2–3 nats in place of "silent"), not from a few strong
ones.

*What the blob is worth.* "The darkest blob of its tile" says less than it seems to: a tile is one thirty-fifth of
the frame. Under the law of the frame's thermal peaks of its own band the blob is worth 2–4 nats (median 2.3,
never 4), and the lab's cold state, one-sided and read also at twice the radius, gives the same (median 2.1 nats
on τ, 2.2 in palette position; `thermal3_results.md` §4). So I withdraw the thought I started from, that the
scalar or the two-sided contrast hides this mine: no reading tried shows it strongly. The thermal image shows it
weakly, and the operator reads "silent" where there are two or three nats. That difference, between a weak
reading and none, is what the variant above recovers, and it is the same for the small white dots of noon (AP
misses 50 → 37).

**A second term in M7.** "The two images differ by one offset vector per frame." Within a frame the best shift of
a box (the shift that maximises the box's own thermal reading; the definition is my helper's) depends on where
the box is (`reviews/m3_reg_frames.py`, `m3_reg_analysis.py`; 151 frames, 1,406 boxes with a thermal response;
slope of the shift on the position, px per 100 px, standard error in brackets):

| session | dy on y | dx on x |
|---|---|---|
| morning | +0.44 (0.12) | −0.24 (0.19) |
| noon | −0.98 (0.16) | −1.61 (0.23) |
| afternoon | −0.63 (0.18) | +0.26 (0.26) |

At noon the two images differ in scale by 1.0–1.6%: ±5 px in x between the centre and the edge of a frame, against
a reading window of 1–2 px in the two smallest bands. One vector leaves a median 1.4 px for the frame and 3.0 px
for a box. The offset is a similarity, not a translation; the same device (maximise the thermal evidence of the
visible answers) estimates three or four numbers as it estimates two, in the frames with enough answers. Apart
from that the registration step is sound, and better founded than I expected: it is within 2 px of the offset the
boxes give in 69–83% of frames whatever the number of answers it uses (3–5, 6–10, 11–20), there is no class of
sharpness of E(t) in which t = 0 would be better, and it manufactures no measurable thermal evidence for the
visible answers that are no mines (their mean reading at the estimated shift 4.2, at the true one 3.5, at zero
shift 3.6; 47 objects). Two smaller facts: the search bound of 10 px is reached (six frames at |t| > 9; in four of
them, all at noon, the offset the boxes give is 9.4–10.0, and that reference is itself capped at 10), and the
offset of the previous frame is no substitute (median error 3.2 px against 1.4).

## 3. The rule has become a veto, and it was not applied to what was adopted

**Fact.** The rule of the rebuttal: a statement is adopted "if its own evidence supports it and no instrument
shows harm"; the count decides only outside two standard errors. Set against that rule, with the report's own
numbers:

| change | its own evidence | count | an instrument beyond two standard errors | decision |
|---|---|---|---|---|
| exponential prior on μ | mine-free composites: 146 answers against 388 with the Gamma law | −2 ± 8.6 | few-mine composites 32 / 31 / 99 against 26 / 20 / 168; visible image covered AT +91 ± 19.5; camera rendering AT +27 ± 7.3 | adopted |
| registration | offset found (§2) | +8 ± 10.4; answers on no box +14 ± 6.9 | visible image covered AT +14 ± 4.7 | adopted |
| tail shapes (8 numbers) | margin less wrong (below) | +26 ± 6.8 at its step; −9 ± 5.8 in the final operator without them; held out 304 without against 310 with | — | adopted |
| priors on the mines in view (q_V) | an estimate in place of a clip | −1 ± 7.4 | 16-level thermal: answers on no box +76 ± 43 (1.8) | adopted |
| model R weights (R4) | held-out likelihood 6 of 6; noon:15 17 → 10 missed views, morning:10 28 → 24 | −11 ± 12.1; held out −21 ± 13.2 | JPEG at quality 40: +25 ± 8.5 on 73 frames (one row of five) | refused |
| two illuminants (R11) | morning:12 11 → 1, morning:6 5 → 2, morning:10 31 → 27; objects stay calibrated | +29 ± 12.7 through +36 answers on no box, 12 of them on mines without a box; @138 +3.2 ± 11.1 | misfire on recoloured frames +8 answers | refused |

(The instrument figures of the first two rows were measured on the assembly with the test at 5% and R8 in place,
which the report does not say; `ladder_instr_*.txt`.) I do not say the adoptions are wrong; the exponential prior
is argued openly as a choice between two harms. I say the rule that refused R4 and R11 would have refused three
of the four adopted changes, and that a rule which lets any one of some twenty transformed sets veto a statement
will refuse nearly everything: my predecessor's caution (reply, b) was that with a dozen items one crosses two
standard errors by chance, and here each item meets a score of instruments. The result is the one the report
gives in other words: thirty-seven decisions, eleven adoptions, none of them in the two statistics; V and Th are
those of round 1.

**What it does to the model.** M1 now reads "on a mine's ring a share of the pixels is rim and the rest is
contaminated (M's model R)", §4.2 derives c₁(w) from it, and the operator computes min(w, 5). The operator is not
what follows from the model at its first step; a reader of §3 would think otherwise.

**What the JPEG row says, as far as I could find out.** I expected the 8 × 8 block lattice to be the cause (block
edges are weak aligned pixels, which c₁ keeps and min(w, 5) suppresses) and had it tested
(`reviews/m3_jpeg_*.py`). The lattice is real: in the frames as given the visible peaks of bands 1 and 2 are not
uniform modulo 8 (chi-square 1,474 and 1,444 on 63 degrees of freedom, cells up to 1.4 times their share), the
horizontal and vertical normals are 1.1–1.2 times too frequent, and after JPEG at quality 40 three times more; B2
and B4 fail there, mildly, in the data as given, and the report should say that the frames are decoded JPEG. But
it is *not* the cause of the row: the answers on no box of either variant are uniform modulo 8 (p above 0.3), and
of the 30 answers on no box that only model R makes three sit on block centres. What model R loses under
compression is 13 AT boxes, 12 of them plastic bodies of 10–25 px, whose best visible reading falls (16.5 → 10.5,
15.6 → 10.3 nats). My reading, not a measurement: the derived weight flattens at 2.9 where min(w, 5) reaches 5,
so a strong rim pixel weighs 2.6 times a pixel of one nat instead of five times, and under compression that lead
is not enough. If so, it is a statement about ε and κ under another compression than the one they were estimated
on: it bounds what the weights are (parameters of January's image chain, kind E), and it could have been measured
on the instrument (ε, κ re-estimated on the compressed frames) instead of ending the matter.

**What I would do.** (i) Name for each statement, before it is run, one instrument that speaks of *it* and the
size of harm that refuses it; report the others without a veto. (ii) Apply the rule to adoptions as to refusals,
or say that the inference and the statistics are judged differently and why. (iii) Either adopt model R with its
exposure stated in §9 as the other exposures are, or take it out of M1 and present V as the chosen score it is.

## 4. The spacing law: what its probability is, and whose misses it has learnt

Replacing a gate by P₁ = P(pattern | cv, n) is the right form, and Proposition 9 is correct as stated. What I
measured (`reviews/m3_spacing_*.py`, `m3_pattern_lr.py`):

- **P₁ under no pattern.** For n = 4 … 25 points thrown without overlap and passed through the operator's own
  chain, P₁ averages 0.35 … 0.17 and exceeds ½ in 15%, 12%, 20%, 15%, 11%, 12%, 9%, 7%, 6% of the draws
  (n = 4, 5, 6, 8, 10, 12, 16, 20, 25). It is no longer a coin (round 2: 34–68%), and it is not small: with
  P₁ = 0.3 an object with a spacing evidence of 2 nats still gains 1.1. The step at n = 6, where the pattern law changes
  from N(−2.46, 1.16) to N(−1.71, 0.60), is visible (0.27 at n = 5, 0.34 at n = 6). On the dev frames, which all
  show the pattern, P₁ is below ½ in 50 of the 189 with a main group (29 of 71 at noon).
- **Two models of one pattern.** The operator has a law of ρ on a pattern (the spacing laws) and, beside it, a
  separately fitted law of ln cv on a pattern (four numbers) against a simulation. The first answers the question
  of the second: S = Σ over the anchors of their own spacing evidence separates the dev frames from random
  anchors as well as P₁ does (area under the curve 0.905 against 0.890; 0.945 against 0.918 for ten anchors or
  more; 0.865 against 0.827 at noon). S is a composite, not a likelihood ratio (its exponential has mean 4·10⁵ on
  random sets), so it needs its null from the same simulation; but the four numbers and the step at n = 6 are not
  needed, and M5 would then be one law.
- **The law of the unanswered objects is a law of this operator's misses.** An object below the sensors'
  threshold gets its own law of ρ, LN(−0.116, 0.277), estimated on the 188 boxes this operator misses in January
  ("the anchors are thinned by the misses, and the missed mines are the AP mines, laid closer"). Of the 69 boxed
  mines the law admits, 25 are admitted only because of that law (they would not be under the law of the answered
  objects), with 10 mines without a box and 9 non-mines; "one law for all objects" costs +34 ± 9.3, the whole
  gain. It is conditional, as I asked, and it is the most January of the forty numbers: it changes when the
  operator's misses change, it describes how AP mines were laid among AT mines on this field, and held out the
  spacing laws are the one family that loses on its own (+9 ± 4.3). §9 should say that this is what "the spacing laws are
  dimensionless" leaves out. Its second component (five numbers; weights 0.0005–0.007) does nothing: without it
  the triple is 88 / 61 / 142.
- **The growth.** "Repeat until the set of anchors does not change (at most 6 passes)": in 7 of the 189 frames it
  is the limit that stops it. P₁ is computed once, from the first anchors; recomputed from the last, it crosses ½
  in seven frames (f0031: 1.00 → 0.43; f0034, f0146: 0.37 → 1.00). In f0031 the law admits, on a pattern it holds
  certain, objects that make the pattern improbable.
- **Its chance rate is half of the answers on no site.** 31 of the 66 are objects the sensors refuse and the law
  admits (19 of them at P₁ ≥ 0.9); on my sheets most show nothing in either image (F005, F008, F021, F032, F047,
  F085, F086, F090, F091, F100–F102, F106, F117). The report says, rightly, that this is the rate Proposition 9
  predicts. It is then the floor of a law that reads one distance, and the joint law of two anchors, which the
  rebuttal deferred "if R6 leaves a chance rate that a second distance would visibly cut", is due: R6 left it
  where it was (31 against 31–34).

## 5. The priors of a are mostly the estimator's noise and three sessions

§5: "the law across the 185 registered frames of the per-frame maximum-likelihood value". A maximum-likelihood
rate from about ten mines has a coefficient of variation near 0.3 by itself. I had the spread of the per-frame a
set against what sampling alone gives, in two ways: under one value of (a, q) for all frames with the model's own
exponential law (parametric bootstrap, each frame with its number of mines and its u_min, the lab's estimator),
and by resampling the mines inside each frame (`reviews/m3_priors_data.py`, `m3_priors_boot.py`,
`m3_priors_npboot.py`, `m3_priors_marg.py`, `/tmp/revM3/priors/result.md`; the helper's re-estimate gives the six
priors of `PARAMS` to four digits):

| sd of the per-frame a | observed (the prior's) | noise, exponential law | noise, mines resampled | left between frames |
|---|---|---|---|---|
| visible | 0.032 | 0.029–0.033 | 0.024 | 0.021 |
| object level | 0.023 | 0.023 | 0.020 | 0.012 |
| thermal | 0.147 | 0.076–0.109 | 0.076 | 0.125 |

Under the model's own law the whole spread of the visible and object a is noise. That law overstates the noise,
because a mine's positive evidence is less dispersed than an exponential (coefficient of variation 0.56–0.80
within a session, where M6 says 1; round 1's finding, still true); by resampling, 56% of the variance of the
visible prior and 74% of the object prior are the estimator's noise. What is left is mostly the session: the
pooled values are a = 0.112 / 0.063 / 0.079 (visible; morning / noon / afternoon) and 0.081 / 0.057 / 0.068
(objects), one a per session gains 60 and 23.5 nats of likelihood over one a for all, and within a session the
part left between frames is 0.000 / 0.008 / 0.026 for the visible sensor (zero in all three by the marginal
likelihood of the hierarchical model under the exponential law). The thermal a does vary between frames, at noon
and in the afternoon; q varies beyond its noise in every sensor (visible 0.12 left of 0.14; q is 0.83 / 0.99 /
0.91 by session, thermal 0.76 / 0.39 / 0.48). Four consequences. (i) The prior's mean is biased upward by the
estimator (per-frame mean 0.092, pooled value 0.080). (ii) The priors of a are two to four times too wide in variance
for January's frames (a frame's own a is close to its session's a, known far better than a frame can estimate it)
and their width is no measure of what May may bring: they have three independent units, not 185, and the fourth
is another season. (iii) "The weight of each sensor is estimated in each frame" (§9) is, for a, an estimate that
a frame makes with an error of a third and that, within a session, January did not need. I measured what the
per-frame fit of a and q is worth: with both fixed at their prior means and the rest fitted, 164 misses @138
against 152 (+11 ± 7.4; 83 / 46 / 272 at the threshold). The fit may follow something, the session differences
above being the likely thing; but my variant put q at the mean of its Beta (0.75 for the visible sensor), which
by (iv) is not the value January gives, so it overstates what the fit is worth and I draw nothing from it. (iv) The Beta priors are not the laws §5 describes:
`hyper._moments` returns Beta(1 + m·k, 1 + (1 − m)·k), which puts the moment mean m of the per-frame q at the
*mode*. The delivered Beta(3.90, 1.30) has mean 0.750 and sd 0.174 where §5 writes "mean 0.906, sd 0.143"
(thermal 0.541 / 0.203 for 0.568 / 0.247; objects 0.750 / 0.179 for 0.926 / 0.134). The fit takes a maximum, so it
is drawn to 0.906 as intended; the statement is round 2's "mean 0.997 was a mode" again, and "9% of the mines in
view do not show" (§4.8) is one minus that mode, where the fitted median q_V is 0.945. The honest statement for
§5 is "a and q differ by session; the priors are January's values with a spread that is partly the estimator's",
with the session-out table as their test, which they pass.

## 6. The thermal scalar: two operators, and a cold end ten to twenty times flatter than the hot one

No January frame passes the grey test of `thermal_scalar` (0 of 217): the grey branch, τ = mean of the channels,
has never met a frame. On a grey May display it makes the operator the "palette position" variant that R7 c
refused (the row "thermal as grey = arc length": 85 / 79 / 136, AT +18 ± 7), while on a palette display it keeps
the scalar whose rise along the lab's fitted curves is 27 / 16 / 25 per tenth of the curve at the cold end and
389 / 369 / 276 in the last tenth (morning / noon / afternoon; `work/r2/tests/palette_curves.npz`,
`reviews/m3_palette_slope.py`). R7 c confirmed my predecessor's
reading ("the reference owes morning mines to the stretched hot end of an arbitrary scalar") and kept the scalar
because the count prefers it. Two things follow that the report does not draw. The stretch is then a statement,
"a mine shows in the hot tail of the frame", and as a statement it belongs to both branches or to neither: g(s)
applied to the scaled value s whatever the display. And the same scalar compresses the cold end: the two-sided contrast is two-sided in τ, not in
temperature. I can show no January error from that (for noon:15 the lab's palette-position reading gives no more
than τ, §2); it is an exposure for a session whose mines are cold.

## 7. The errors against the model

From the sheets and `reviews/m3_errtab.py`. Of the 151 missed boxes: 51 end within one nat of the threshold;
29 carry at least 7 nats of visible evidence with a thermal reading of exactly 0; 19 touch the border; 26 are in
frames without a main group; 6 were answered by the sensors and removed by the pattern (M009, M062, M066, M099,
M113, M142).

| errors | the report | what I find |
|---|---|---|
| morning:10, metal dome (28 views) | rim not closed in the colour metric; three remedies refused | in 15 of the 28 the object sits on the specular highlight at the centre (radius 2.5–3.9 px for a half-size of 8) and is judged as a dot of band 0–1 among several hundred; the rim at 7–9 px is another, weaker candidate of the same object. The body gives two concentric weak structures and the object takes the larger of them. The dome is plain on every tile: a smooth disc inside a rough texture; "less texture than the frame" is a statement about B1 that no statistic reads |
| noon:15, cold metal AP (14) | visible 7.7 nats, thermal zero | the darkest blob of its thermal tile, worth 2–3 nats in the frame and read as zero because of the band (§2); three of the fourteen were answered by the sensors and removed by the pattern (M062, M066, M113) |
| small AP at noon and in the afternoon | "a compact strong dot, and a frame has hundreds" | agreed for 2–3 px. But M072, M078, M084, M083, M080, M098, M090 carry 7.6–8.5 nats and M115, M117, M118, M142 10–12.5: they are lost to the under-confidence of small objects (§1.1) and to the plug-in in frames with few mines (§1.3), not to the statistic |
| frames above 25 m (21) | the prior with its mode at zero | agreed, with §1.3; in f0194 and f0197 the mines are three to five identical white dashes in a row, and "the mines of a frame look alike" is a statement the model does not have |
| border (19) | level-set generator exists | agreed. M002, M012, M150: a body of 15–23 px cut by the frame, plain in both images (thermal ring, 16–47 candidates), at −0.2 to −1.7 |
| morning:6, displaced hot blob (4) | — | visible evidence 0–2 nats, thermal 5.2–6.5: thermal-only mines, priced at 2.9 nats of visible silence; M006 has 9.0 nats of thermal evidence and ends at −0.0 |
| answers on mines without a box (72) | detections that count as errors | agreed; in the morning they are the hot spots with a faint dark dot (thermal 7–14 nats, visible 0–3), which January's annotators did not box |
| answers on no site admitted by the pattern (31) | chance rate | agreed (§4) |
| persistent places (35 answers on 11 places) | "we cannot say that these places are mines" | on the sheets: a pale flat object, a stone by its look, answered in seven noon frames (F070–F073, F076, F077, F079); two dark holes beside the square body in f0072–f0075 and f0007; a warm hole in f0160–f0163 (thermal 10–14 nats, nothing in the visible tile but the hole: F094–F097). Real objects, not mines: B1 has no place for them |
| seam | not in the report | F003 (visible 14.8 nats, 5 px from the border) and F122 are mirror images made by the reflected padding |
| over-size objects | — | 11 answers on no site at r ≥ 15 px (§1.1) |

## 8. Propositions, statements and constants

- **Proposition 10 (i)** is correct for one increasing map applied to all candidate log-odds. The maps that occur
  are not common to the candidates: the log-odds carries the band's prior share, so the order of objects across
  bands is set by the candidate fit, and §1.1 shows where that goes. "The first error no longer reaches the
  answer" (§0) should read "reaches it through the order between bands and the shape above the tail level".
- **Proposition 8 (iii)** and the sentence after it: see §1.3; "9% of the mines in view do not show": see §5 (iv).
- **§4.6.** The eight tail shapes do what they were adopted for, in part: on candidates on no mine the level-2
  margin at 6 and 8 nats moves from 0.42 / 0.27 to 0.53 / 0.43 of nominal (visible) and from 0.38 / 0.16 to
  0.51 / 0.34 (thermal) (`reviews/m3_cand_margin.py`); it is still wrong by a factor two to three, they do not
  change the ranking (150 against 152 misses @138), and they are a lever on the operating point out of proportion
  to their precision: all shapes at 1.00 give 129 answers on no box, all at 1.10 give 227, and they are known to
  ±0.06.
- **Kind E.** Forty is the right count. Twenty-one of them are estimated through the layout (the eight priors of
  a and q, the four object priors, the eight shapes "on peaks on no mine of registered frames", the mean number
  of mines), so "the mean number of mines is the one place where the layout enters the operator" (§2, §5) is not
  so.
- **Numbers.** A helper compared some 1,150 numbers with the cited files (`/tmp/revM3/numbers/result.md`); about
  1,100 match, including every row of §5, §6.3, §6.5 and §8.1. What does not: the +19 ± 5.5 of §4.9 (§1.2);
  §6.6 lists "four more rows" where there are three and omits two rows beyond two standard errors (+84 ± 17.7,
  +35 ± 15.4); "within 1.5 binomial errors" fails in the bin 0.05–0.20; the 61 answers in three frames under the
  16-level display and the 197 misses of R9 are in no file; the held-out −13 ± 7.5 of R6 a and the instrument
  figures of the prior and of the registration compare superseded assemblies; `instr_final_r3_founder_implants.md`
  does not exist (the figures are in `instr_r3_visible_*`).
- **Conventions not neutral:** the pass (§1.2); the censored share (10%: 114 answers on no box, 50%: 177); the
  prior ½ of a pattern and the cap of 400, which bound what the law may take from an answered object at 6.0 nats;
  the search bound of the offset (§2); the limit of six passes of the growth (§4).

## 9. What became of the findings of round 2 (from the corrected version, `REVIEW_M_2_reply1.md`)

| finding | now |
|---|---|
| §1 decisions inside the noise of the count | **resolved**: paired standard error beside every difference, one pre-stated comparison (+2 ± 12.8), a pre-stated matched point. The rule that replaced the count has its own defect (§3) |
| §2 calibration by two errors; the maximum over candidates | **resolved on the margin**: the object law makes the pooled posterior calibrated, also with a session left out. **Stands in the conditional law**: by size the posterior is wrong by one to three nats in both directions (§1.1). "Level 3" per band, as I proposed it, was built and is worse; the number of candidates as evidence, as I proposed it, is far worse. The margin per band was built (eight shapes) and repairs a third of it (§8) |
| §3 model R; the energy term | **confirmed by the lab** (c₁ concave, flat from 7 nats; held-out likelihood) and **not adopted** (§3). The energy term with the law of ring means: built, worse (+27 ± 10), as my measurement said |
| §4.1 the null of the spacing law holds | reported, with the mirror test repeated (30 against 31) |
| §4.2 the gate is not a test | **resolved** by another route than the one committed: a test at 5% was built, priced on the instruments, and replaced by P₁; I agree with the replacement and qualify P₁ (§4) |
| §4.3 the joint law of two anchors | deferred as agreed; its condition is now met (§4) |
| §4.4 the edge | built (border classes); the loss at the border is in the candidates, not in the prior: accepted |
| §4.5 removals; Proposition 9 conditional; the spread by session | conditional: **resolved**; removals 14 → 6; the afternoon is still a net loss (+7 ± 2.2) and its spread was not examined |
| §5 fusion only for large mines; registration not measured | registration **measured and adopted**, sound (§2). The fusion **stands**: zero readings 0.82 → 0.79; §2 gives one cause (the band) and a second term of the offset |
| §6 the unit through every prior; c; one population | **resolved** |
| §7 boxes and mines; no shifted threshold | stated in §0, §2, §6.2, §9 as asked; the pass count is a shifted threshold (§1.2) |
| §8 propositions | corrected as asked; "same point from both starts" is now true (checked) |
| §8 recolouring | the cause is in the report; no remedy removes the exposure (R5), reported as such |
| §9 constants | table complete; tail constants marked "not neutral"; the pass belongs with them |
| reply (b) one deciding comparison; evidence named in advance | done for the comparison and for each statement; the instruments were not limited to the one named (§3) |
| reply (c) cautions on R2 | (i) one change: followed; (ii) grouping by geometry: built, worse, so the objects depend on the fit and one pass is taken; (iii) number of candidates per band: built as independent evidence only; (iv) session-out for the shapes: done |
| reply (e) two thermal states are one three-way variable | built in that form; worse (+44 ± 18.1), with a diagnosis I accept (the shared rim term) |
| reply (f) the price of visible silence is a clip | **resolved**: 2.9 nats, an estimate; both forms run on the implants |
| reply (g) say that the 31 non-mines are the chance rate | said |
| reply (h) R5 a passes its test by construction | followed (rounding-only row; frames as given); R5 a is harmful as E foresaw |

## 10. What I checked and found sound

- The organiser's 90 / 61 / 142 from the cached candidate tables, frame by frame, and from a fresh run of
  `detect` on the images.
- Propositions 1, 3–9 as mathematics; Proposition 10 with the remark of §8. The M-steps of §4.8 against the code,
  term by term; the density of "shows" (normalised at u_min); the composite weight c in every prior.
- The two starts of the candidate fit and 48 starts of the object fit: one answer per frame (§1.4).
- The pooled object reliability, in sample and with a session left out (§1.4).
- That the candidate mixture moves the ranking measurably under Proposition 10 (§1.4).
- The registration (§2): no confidence measure is needed on the January frames.
- The spacing law's chance rate and the conditional form of Proposition 9 (§4).
- The thermal scalar is increasing along the lab's three fitted palette curves (no decreasing step; a weak check,
  since the curves were ordered with the help of that scalar).
- The report's numbers, apart from §8.

## 11. In order, what I would ask for

1. The reliability table by band beside the pooled one; a null of the object statistic that is a statement about
   size (the location of each band's bulk is the smallest one), judged on that table; the fixed point of the
   object law, or the pass filed as reached by the count; μ integrated, so that the score has one scale (§1).
2. The reading of the other sensor across two bands, judged on noon:15 and on the small mines of noon, and the
   offset as a similarity (§2); one thermal scalar for both displays (§6).
3. The rule applied to adoptions as to refusals, one named instrument per statement; model R in the operator or
   out of M1 (§3).
4. P₁ from the spacing law itself; the law of the unanswered objects named in §9 as what it is; the joint law of
   two anchors (§4).
5. The priors of a and q stated as pooled January values by session (§5).
6. The corrections of §8.

What I do not ask for: other starts for the object fit (the answers do not depend on the start), a gate on the
registration, a law of footprints or a cold reading on another scalar for noon:15 (§2), a lattice term for JPEG
(§3), the band-centred law as I ran it (§1.1). I tested each, or had it tested, and it does not do what I
expected.
