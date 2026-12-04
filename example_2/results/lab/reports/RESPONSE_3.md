# Response to the round-3 reviews

To referees M (mathematics), E (evidence), P (proposer) and S (specialist). Reviewed: `reports/FINAL_REPORT.md`,
`operators/final/`, organiser's run `organiser_runs/round_3/` (90 AP missed / 61 AT missed / 142 answers on no box,
identical to our run `final_r3`; longest frame 4.6 s, 363 MB). Counts are triples and are not added, except where
"sum" is written; "±" is the paired block-bootstrap standard error of a difference.

Nothing was built for this response. Four claims of the referees were checked on our own files, because the rest
of this response leans on them: M's reliability table by band, S's "best object in a box", the parametrisation of
the Beta priors, and E's mine-free composites by session (`work/r4/checks/response3_checks.py` →
`response3_checks.txt`). All four come out as the referees say. Everything else that I concede "as measured by the
referee" I have not re-measured; where round 4 rests on it, re-measuring it is part of the commitment.

## 0. Where the report was wrong, in short

1. **"The score is the probability of a mine at the level of the object" is true on average over the objects of
   a frame and false by size** (M §1.1). On our run, objects with a stated posterior of 0.4–0.6 are mines 69% and
   70% of the time when their founder is in the two smallest bands, and 21% and 10% in the two largest; the pooled
   0.49 → 0.50 is the mean of these (check 1). Round 2 was calibrated by two errors that cancelled inside each
   object; round 3 is calibrated by two populations that cancel across objects. I checked the null of the object
   statistic on the pooled objects only, which is the one place where Proposition 10 (ii) makes it hold. The
   sentence of §0 and item 2 of §6.3 are withdrawn in their generality; "the measurable gain of round 3" is a fact
   about the mix of sizes in January.
2. **The decision rule was applied in one direction** (M §3, E §3). An instrument beyond two standard errors
   refused model R and counted against the two illuminants. Instruments beyond three and four standard errors
   (the covered set for the registration; the covered set, the few-mine composites and the camera rendering for
   the exponential prior) did not refuse what I adopted. And the rule as I ran it let any one of some twenty
   transformed sets veto a statement: with that many readings, nearly everything is refused, and what was refused
   was every statement about the two statistics. The rule is amended in §3 (Q1).
3. **The summary leaned towards the round** (E §1). "The operator can say that a frame is empty: 146 answers in
   31 frames where round 2 answered in 79" counts frames. In the count of `PROBLEM.md` the mine-free composites
   did not move (146 against 149, −3 ± 34), and by session they went from 79 / 33 / 37 to **123** / 2 / 21 (check
   4): the morning rose by 56%, on no mine, and I gave round 3's rates without round 2's beside them. Held out
   against held out, round 3 is +10 ± 13; on five degraded thermal renderings it misses 20 to 38 more AT mines.
   §0 should have said: indistinguishable on dev, no better held out, mixed off dev.
4. **The exponential prior on the number of mines is a convention, and I filed it as an estimate** (E §2, M §1.3,
   S §3.3). §5 lists it as kind E with "the exponential form is the model's". The January counts that give its
   mean reject its shape by 96 nats against the Gamma law (43 after allowing for the selection of registered
   frames; as measured by E). "Its mode is zero" is a property of the parametrisation in which the maximum is
   taken (M). The comparison that chose it was made on the configuration `ref3`, not on the delivered operator,
   where E measures 332 answers in 93 frames and 28 / 22 / 158 for the Gamma law. And the set itself says what I
   did not: every one of the 217 frames holds a box, and the operator's best object lies in a box in 215 (S;
   check 2).
5. **The number of passes of the object law was set by the count** (M §1.2). The +19 ± 5.5 that justified stopping
   at one pass was measured on the superseded assembly; on the delivered operator our own table has +14 ± 7.8,
   which the rule calls indistinguishable. Zero, one, two and all passes give 92, 142, 164 and 170 answers on no
   box along one ranking: the pass count is a threshold in another place, and "no constant was set by searching
   the error count" (§0) is not true of it. M ran the iteration to convergence: it exists, it is stable from the
   seventh pass, and it is as well calibrated on the pooled table.
6. **"q_V mean 0.906" is a mode, again** (M §5, E §6.1). `hyper._moments` returns Beta(1 + mk, 1 + (1 − m)k),
   which puts the across-frame mean at the mode. The delivered Beta(3.90, 1.30) has mean 0.750 and sd 0.174; the
   object prior has mean 0.750 where §5 writes 0.926 (check 3). This is the error I conceded in round 2, repeated
   in the prior that replaced it. "9% of the mines in view do not show" (§4.8) is one minus that mode; the price
   of −2.9 nats corresponds to 5.5%.
7. **The priors of a are mostly the estimator's noise and three sessions** (M §5). Of the variance of the
   per-frame a, 56% (visible) and 74% (objects) is sampling noise; what remains is the session (0.112 / 0.063 /
   0.079). "The law across the 185 registered frames" has three independent units, and "the weight of each sensor
   is estimated in each frame" overstates, for a, what a frame can estimate.
8. **For small mines the sensors are still not fused, and the report stopped at saying so** (M §2). The thermal
   evidence is exactly zero at the deciding object of 95 of the 151 missed boxes. For noon:15 the visible rim is
   at 4.9 px and the thermal extremum one band up, and a candidate reads the other statistic in its own band
   only. I wrote "thermal zero" in §8.1 (b) of a mine that the thermal image shows at two or three nats.
9. **The model states one visible statistic and the operator computes another** (M §3). M1 and §4.2 derive
   c₁(w); the operator uses min(w, 5). And model R was refused on a stress row run on 73 frames, where the
   commitment was all frames (E §3, §11).
10. **Several numbers of §7 and §4 compare superseded assemblies without saying so**: the instrument figures of
    the prior and of the registration, the held-out −13 ± 7.5 of the gate, the −17.2 of the person under the test
    (−10.6 with the delivered laws), the 117 frames passing the test (115). The camera and rank rows that showed
    the cost of the test are quoted as evidence for its replacement, which they motivated: the independent
    evidence is dev (−6 ± 6.9) and the held-out comparison, favourable and not decisive (E §3).
11. **Four pieces of the round-2 commitments were left undone and not reported as such** (E §11): the spread of
    ln ρ where the afternoon loses (R6 e); the over-size answers named in advance for R9; model R's stress rows on
    all frames; the dot implant and the per-session cells of R1 b. By the rules of the lab the round was not
    closed on these. They come first in round 4 (Q0).
12. **Half of the missed boxes are lost at the cut, not in the order, and I listed them under physical causes**
    (S §3.2, P §2.2). 46 of the 151 missed boxes outrank every object of their frame that is on no mine, and 78
    have at most two above them; with our scores and the best cut per frame the triple would be 54 / 48 / 58. For
    these the lab's own rule asks for the statement "nothing in the images tells them from a right answer", with
    its evidence, and §8 and §11 file them as unfinished statistics.

## 1. Corrections of fact (all accepted)

| where | correction | source |
|---|---|---|
| §0, §7 | misses at 138 answers on no box, read exactly: 152 against 153 (−1); the +0.8 is an interpolation on a grid of 0.2 | E §1 |
| §0, §6.1 | time and memory are the organiser's: median 3.0 s, at most 4.6 s, 363 MB | E §6.10 |
| §2, §5 | twenty-one of the forty numbers of kind E are estimated through the layout (the priors of a and q, the object priors, the tail shapes, the mean number of mines), not one | M §8 |
| §2 | the sign of the thermal contrast follows the body's lightness *at noon*; the display used about 110 of 256 levels in the morning and afternoon and its full range in 17 noon frames | S §1, §3.4 |
| §2, §6.4, §8.1 | "frames from above about 25 m" has three definitions (14, 20, 21 frames); one will be kept | E §6.11 |
| §4.1 | no January frame passes the grey test of the thermal scalar: that branch has never met a frame, and on a grey display the operator is the palette-position variant that R7 c refused | M §6 |
| §4.1, B2, B4 | the frames are decoded JPEG: the visible peaks are not uniform modulo 8 | M §3 |
| §4.4 | "one offset vector per frame" is only roughly true (3.0 px left per box); the search bound of 10 px is reached in six frames; at most nine AP mines are left in the registration | M §2, S §3.6 |
| §4.6 | the tail shapes were estimated on the round-2 statistics, without the registration (two thermal bands are 1.08 and 1.09 on the delivered ones); they are known to ±0.06 and all at 1.00 or all at 1.10 give 129 or 227 answers on no box: a lever on the operating point out of proportion to their precision | E §6.3, M §8 |
| §4.8, §5 | c = 3.48 is the fixed point of the round-2 objects; on the delivered objects the ratio is 2.96 (92 / 59 / 142, 0 ± 2.9) | E §6.2 |
| §4.8 | the plug-in at the mode of μ makes every score of a frame called empty fall to about −10 whatever the object: the score is then not on one scale across frames | M §1.3 |
| §4.9, §0 | Proposition 10 (i) holds for one map applied to all candidates; the candidate log-odds carries the band's prior share, so "the first error no longer reaches the answer" should read "reaches it through the order between bands and the shape above the tail level" | M §8 |
| §4.10 | the spacing laws are not the maximum-likelihood fit of the law they enter (a joint fit gains 6.0 nats); the second component of the law of unanswered objects does nothing (88 / 61 / 142 without it) and was in `PARAMS` unreported; in 7 frames the growth is stopped by its limit of six passes; P₁ is computed once and, recomputed from the last anchors, crosses ½ in seven frames | E §6.4, M §4 |
| §4.10, §9 | the law of the unanswered objects is a law of this operator's January misses; 25 of the 69 boxed mines the law admits depend on it; "the laws are dimensionless" leaves that out | M §4 |
| §4.10 | P₁ mean 0.64 on dev counts frames without a main group as zero; over the 189 with one it is 0.73, and P₁ is below ½ in 50 of them | E §5, M §4 |
| §6.3 | "within 1.5 binomial errors from 0.05 to 0.95" fails in the bin 0.05–0.20 (3.4 errors) | E §6.5, M §8 |
| §6.4 | the camera instrument re-renders a rendered image and filters detail after the equalisation, where the camera does it before: 86 to 156 AT mines is an upper bound, and its worst row is no forecast for a morning of small thermal span | S §3.4 |
| §6.4 | the half and double weight rows of the few-mine composites (32 / 30 / 110, 33 / 31 / 83) were measured and left out | E §6.14 |
| §6.6 | three more rows, not four; two rows beyond two standard errors omitted (+84 ± 17.7, +35 ± 15.4) | M §8 |
| §7 R2 | the reproduction of M's table gives objects 0.49 → 0.56 (`calib_base_r2.txt`); the 0.59 is ladder step 0 | E §6.7 |
| §7 R6 b | "+16 ± 4.5" is one draw of random anchors, the largest of twenty; the mean over draws is +4.8 ± 4.5. "With the test +6 ± 2.4" and "112 / 100 / 125" come from an uncited file; the cited ones give +5 ± 2.6 and 112 / 100 / 121 | E §5, §6.6 |
| §7 R8 | the file is `instr_r3_visible_founder_implants.md` | E §6.12, M §8 |
| §7 R11 | the misfire under JPEG (the test fires in 74 of 75 morning frames) and S's limit are not in the report | E §11 |
| §8.3 | "2.6 nats more" for the foreign body is in no file | E §6.8 |
| §9 | "weaker and of mixed sign" is not S's forecast, which is by session: warm bodies on a cool canopy by day, the analogue of the January morning after sunrise; no shadows at a May noon; cover acts by the body's height against the sward | S §3.5, §3.7 |
| §10 | tables with no script that writes them (`op_check`, `passes`, `r4_stress`, `r11_misfire`, `r9_runs`, `offsite_origin`, `modelR_results`) and numbers that live only in `STATE.md` (245 / 201, 215–220, 1,064, 14 → 20, 197); "final5 = final_r3" holds at the threshold, scores differ by up to 0.034; `HISTORY.md` rows 37, 44, 53 carry superseded values | E §6.13–14, M §8 |
| P's round-2 statement | "the cut is not the problem; the ranking is" is corrected by P: nearly half of the count is the cut | P §2.2 |

## 2. Points I contest, or accept only in part

**2.1 M §2: the offset as a similarity.** M's slopes of the best shift on the position are real (at noon 1.0 to
1.6% in scale). S measured the same refinement on the offsets of single boxes and finds that the scale term
changes sign between sessions and leaves the scatter of the boxes of one frame where it was (2.94 → 2.92 px), and
that with the offset the boxes themselves give the operator makes 81 / 62 / 144: nine AP mines at most, with a
reference fitted on the boxes. Two referees measured this and one of them asks me to spend nothing more. I take
S's bound and do not build the similarity. What I take from M: the search bound is a convention that binds, and it
will be widened until it does not.

**2.2 M §3, E §3: the registration against the covered set.** I accept that I applied the rule unevenly, and I
state the exception E allows me to argue. The registration rests on the premise that the objects the visible
image answers are mines. The covered set removes the visible evidence at every mine, so the visible answers that
remain are clutter and the offset is fitted to clutter: AT +14 ± 4.7. That is a true exposure (a frame whose
mines all hide from the visible camera) and goes into §9; it is not evidence that the statement is false where
its premise holds, and M's own measurements find the step sound there. Under the amended rule (Q1) the
registration's named instrument is its accuracy against the box offsets and its count, and the covered set is
reported without a veto. The same reasoning does not rescue the exponential prior: its harms are on populations
January shows.

**2.3 E §2: "chosen because of its effect on a test set".** In part. The composites are instruments built from
the dev frames, and the rebuttal of round 2 named them in advance as the place where the prior would be measured,
at E's request. Choosing on them is the evidence I committed to, not a search of the error count. What I concede
is what E measures: I called the result an estimate, the data reject its shape, the alternative was measured on
another configuration, and I let the mine-free composites decide against the populations that January shows. S's
remark stands against my own instrument: the mine-free composite is a population the set does not contain.

**2.4 S §3.3, E §2, M §1.3: three forms for the number of mines.** S proposes "at least one"; E a field law with
a point mass for the empty frame; M the posterior of μ in place of its mode. They are one statement and I take
them together (Q3). I do not take S's rule as written, the operator's posteriors divided by 1 − Π(1 − p_j),
because it treats as independent the posteriors that one μ ties together; the same condition belongs inside the
object mixture. And S's "about one answer per empty frame" is a price I will measure, not assume.

**2.5 M §1.1: what calibration by size will cost.** I accept the finding and the request. I do not promise a
lower count: M's own crude trial gives 64 / 61 / 201 (+33 ± 14.1 on the sum; 26 more AP boxes for 59 more answers
on no box, 32 of them on mines without a box), and at equal answers it is "no worse". A posterior that is true by
size will answer the small objects it now under-rates, and the boxes will charge for the ones nobody boxed. I
build it because the score is otherwise not what the report says it is, and the decision is stated in advance in
Q2.

**2.6 P D1: build May out of January's bodies.** The fact is accepted and is new to us: the mines are twenty-one
bodies, the same in the three sessions, laid again each time. It goes into §2 and M1, and Q9 uses it. The
generator I decline for round 4, on three grounds. (i) M1 says a mine is bounded by a closed rim, and V reads
closed rims. A body pasted with a mask has a closed step at the mask whatever the ground: the instrument makes
the evidence it is meant to measure. P's own trial shows it (a disc 10% larger than the body left a ring the
operator answered), and the body for which it matters most is the dome, whose defect is exactly that its rim does
not close against its own ground (P §2.4: a step of 4 to 8% per channel finds it in 43 of 50 views). (ii) The
thermal half needs the display's gain of another frame and session; S shows that January's display sat in a
regime a May noon will leave. (iii) Estimating the mine-side numbers on pasted bodies would put the paste into the
priors. What I take instead: P's control with one gain per channel (86 / 73 / 144, morning AT 42 → 54) as a
standing row, and the catalogue as the source of "how many mines of a field look alike". If round 4 leaves
statements about the statistics that the discs, the cover, the flowers and the renderings cannot judge, the
generator is the next instrument and I will say so.

**2.7 P D2: the cut of each frame as a quantity of its own.** The floor is accepted as an instrument and will
stand beside every triple, against boxes and against mines (160 against 293; 46% of the sum against boxes, 18%
against mines). The trial I decline on P's own evidence: no predictor found (a cut at the largest gap gives 267
to 327 against 293; rank correlation −0.03 with the frame's size), the body's cut does not transfer between
sessions, and three referees measured in round 2 that a fitted bar is worth nothing. P expects the trial to fail;
so do I, and the floor already supports the sentence P wants written.

**2.8 P D4: a local colour metric.** Declined. Local contrast normalisation was tried on the round-1 operator
without gain; R11 reached the same views by another route and paid 36 answers on no box; S proposes nothing for
the visible statistic and P ranks this last. The dome's margin under a small per-channel step is recorded in
§8.1 (a) as the most precise statement of its cause we have.

**2.9 S §3.1: the flowers.** Accepted as measured, with S's own limits (ideal discs of one colour on a
colourless ground; whether May has them nobody knows). One reading is S's assumption and unverified: that the
answers not on a flower double because the flowers serve as anchors. I will measure it. I note also what S's
table says about the remedy: the direction cannot be given up (per-channel scaling cost 122 errors in round 2,
because the mines of this field are vivid), so the response must be about number and likeness, not about colour
(Q9).

## 3. What I will build in round 4

**Q1. The rule, amended** (M §3, E §3). For each statement, before it is run, I name: its own evidence; **one**
instrument that speaks of it, with the size of harm that refuses it; and the count, at the threshold and at the
matched point, which is now misses at 142 answers on no box. Other instruments are reported without a veto. The
same rule applies to adoptions and to refusals, and it is applied once to the adoptions of round 3 in a table of
the next report (registration, exponential prior, tail shapes, population of the priors, probability of a
pattern, founder's position), each either confirmed under it or re-decided below. The named instruments for
Q2–Q10 are given with each.

**Q0. The debts of round 3** (E §11), first: the spread of ln ρ by session and its part in the afternoon's loss;
the over-size answers named for R9 (with M's eleven at r ≥ 15 px); the dot implant and the per-session cells of
R1 b; a script for every table that has none; one definition of "above 25 m".

**Q2. The posterior of an object, by size** (M §1). (a) The reliability table by band of the founder and by
number of owned candidates, beside the pooled one, and §0 reworded. (b) A null of the object statistic that is a
statement about size: the bands share the shape of one tail and differ by the location of their bulk, which the
many background objects of a band give without its tail; M's centring is its crudest form and overshoots in the
smallest band, so the location and the scale are to be estimated, not the 70% quantile assumed. (c) The fixed
point of the object law in place of one pass. (d) μ integrated in place of its mode, so that the score has one
scale. *Own evidence, named:* the by-band table at 0.2–0.95 (now 0.69 / 0.70 / 0.21 / 0.10 at a stated 0.5);
the eleven over-size answers on no site and the person of f0043; the small missed views with 10 nats or more
(M115, M117, M118, M142). *Named instrument:* the mine-free composites, answers on no mine; refused if they rise
beyond two standard errors. *Count:* reported; the statement is adopted if the by-band table holds within two
binomial errors in every band with thirty objects or more and the misses at 142 are not worse beyond two standard
errors. If the pass stays at one after this, it is filed with the tail constants as reached by the count.

**Q3. The number of mines** (E §2, S §3.3, M §1.3). One statement in three nested forms, each on the delivered
operator: the exponential law (delivered, a convention); a field law with January's fitted shape, conditioned on
at least one mine; the same with a share ε for the empty frame, ε by the rule of succession from January (no
empty frame in 217) and at 0.1 and 0.5 for its price; μ integrated in all. *Own evidence:* the fit to the counts
of sites in view (E's 96 nats); the three dev frames without an answer and the 21 from above 25 m; E's mechanism
(f0058: 39.9 mines fitted on the composite against 12.8 on the frame), measured with one, three and ten strong
discs implanted in mine-free composites. *Named instrument:* the few-mine composites and the dev frames with at
most three boxes, a population January shows (23 frames); refused if misses there rise beyond two standard
errors. *Reported without a veto:* the mine-free composites by session, with round 2's beside them. Whatever is
adopted, §5 files the shape as what it is.

**Q4. The other sensor read across two bands** (M §2). A visible peak reads the thermal statistic in its band
and the next one up; a thermal peak the visible statistic in its band and the next one down; both of M's
variants, with every prior re-estimated. *Own evidence:* the missed views of noon:15 (14 of 27; M: 7 and 10),
the noon AP misses (50), the share of missed boxes with a thermal reading of exactly zero (95 of 151). *Named
instrument:* the thermal display quantised to 16 levels, answers on no box (226); refused if worse beyond two
standard errors, since the change adds weak thermal readings and that row is where they turn into answers.
This is also the trial P says was never made of "the thermal body read at another scale than the visible one".

**Q5. One thermal scalar for both displays** (M §6). The scaled value read through one function whatever the
display, so that a grey frame and a palette frame of the same scene give the same statistic. *Own evidence:* the
row "thermal as grey = arc length" must return the dev answers up to rounding (now AT +18 ± 7). *Named
instrument:* the camera rendering in the camera's order (Q11). The display's regime of each frame (levels
occupied) goes into §2 and into every thermal row.

**Q6. The spacing law** (M §4, E §5, §6.4). (a) P₁ from the spacing law itself: the anchors' own spacing
evidence against its simulated null, in place of the separate law of ln cv and its step at n = 6 (four numbers
fewer). (b) The laws fitted jointly by maximum likelihood; the second component of the unanswered law removed
(five numbers fewer). (c) P₁ and the anchors iterated to a common fixed point; the growth limit raised until it
does not bind. (d) Anchor tests as means over twenty draws, with E's clustered clutter (now P₁ > ½ in 62–69% of
such sets) and S's flowers as anchors. (e) The second distance: I owe M the trial whose condition is met (31 of
the 66 answers on no site are chance admissions). I will first measure, held out by session, how far the distance
and direction to the second nearest anchor separate the mines the law admits from the non-mines it admits; the
joint law is built if that separation reaches an area under the curve of 0.7, and reported as closed with the
number if not. *Own evidence:* P₁ on the dev frames (below ½ in 50 of 189 patterns) and on patternless anchors.
*Named instrument:* the clustered anchors; refused if the law's cost there rises beyond two standard errors.
§9 will say what the unanswered law is.

**Q7. The January numbers as what they are** (M §5, E §6, §7). The priors of a and q re-estimated as laws over
sessions with the estimator's noise taken out (the marginal likelihood of frames within sessions), stated with
their three units, their session values and both mode and mean; c from the delivered objects; the tail shapes
re-estimated on the delivered statistics and re-judged under Q1 (own evidence: the level-2 margin on candidates
on no mine at 6 and 8 nats; named instrument: the held-out count), and removed if they do not pass, which takes
eight numbers out. The count of kind E is restated with what each number needs (E's table).

**Q8. Model R, decided** (M §3, E §3). The five visible stress rows on all 217 frames, as committed in round 2;
ε and κ re-estimated on the compressed frames, as a measurement of whether the row speaks of the statement or of
January's image chain (M). *Named instrument:* the held-out count by session (round 3: −21 ± 13.2 in its favour)
and the five rows pooled, not one of them; refused if either is worse beyond two standard errors. If adopted, its
exposure under compression is stated in §9 as the others are; if refused, model R leaves M1 and §3 presents V as
the chosen score it then is. One of the two; the present state, a model that states one statistic and an operator
that computes another, ends.

**Q9. Many alike: natural clutter that the frame reveals** (S §3.1). (a) S's implants (10, 30, 100 per frame;
yellow at full and 40% chroma; white) join the harness and every change of round 4 is reported on them. (b) One
trial of the population S describes, in this form: among a frame's strongest objects, a *kind* is a group of at
least five of one band whose mean colours agree, in the frame's own whitened coordinates, more closely than
chance groups of that frame do; the share of mines in a kind is a parameter of the frame, read from where its
members lie against the pattern; and the members of a kind judged not to be mines are weighted out of the list
laws, as §4.9 (4) weights out the mines. The number five is P's fact, not a January fit: no more than three
bodies of this field look alike. *Own evidence, named:* flowers answered at 10 per frame (730 of 730) and mines
lost at 100 (AP 113 of 124); the dev answers unchanged, since no January frame has such a group; the twins among
the mines (three pink AT bodies) not removed. *Named instrument:* the dev frames themselves; refused if any
boxed mine found now is lost to a kind. *Stated in advance:* where there is no pattern the share has nothing to
read and sparse flowers will still be answered; the person of f0043 is two objects and will not be helped. If the
trial fails, the instrument stays and the exposure is written in §9 with S's table.

**Q10. A ring may leave the frame** (P D3). The ring statistic as a mean over the part of the ring inside the
frame, normalised for the length of the arc so that its null spread is that of a full ring, with centres up to
one radius outside and a stated minimum arc; no reflected border. *Own evidence:* the 19 missed border boxes (13
AT; M150, M002, M012) and the mirror-image answers M found (F003, F122). *Named instrument:* answers on no box
within 12 px of the border (11); refused if they rise beyond two standard errors. This replaces item 1 of the
unfinished list as the first remedy for the border; the level-set law stays a lead.

**Q11. Instruments** (S §3.4, P §2.2, §2.5, E §1). The camera rendering in the camera's order (base equalised,
detail added back), with every thermal row split by the display's regime; one gain per channel; strong discs in
empty frames (Q3); the best-cut floor against boxes and against mines beside every triple.

**Q12. The report.** §0 row by row as E's table, dev, held out and off dev, with round 2 beside round 3. The
"out of reach" statement where it holds (S change 4): the 78 boxes with at most two non-mine objects above them
and the 72 answers on mines without a box, with S's table, P's floor and the three measurements of a fitted bar;
morning:10, the border and the heights stay unfinished. For each of the 32 misses within 0.5 of the threshold,
what the images show and what in the fit keeps it below (E §4). M3 with what sets the thermal form (the sunward
flank and the thermal shadow at a low sun, the top at a high one); §9 with S's forecast by session, cover by the
body's height, the display's regime, and the price of every adopted convention against boxes. The corrections of
§0 and §1 above.

## 4. What I will not do in round 4, and why

- **The offset as a similarity** (M): §2.1.
- **A generator of May from January's bodies; mine-side numbers estimated on it** (P D1): §2.6.
- **A frame-level cut; a local colour metric** (P D2, D4): §2.7, §2.8.
- **Another build for the cold body, a law of footprints, a cold reading on another scalar** (M withdrew them
  after measuring; S asks for none). Q4 is the one reading that M shows to halve those misses.
- **A list of objects per band; the number of candidates as independent evidence; the band-centred law as M ran
  it**: the first two were built and refuted in round 3, the third M does not ask for; Q2 (b) is the statement
  between them.
- **A thermal statistic shaped by the sun's height; the sun's direction as evidence; a halo of the opposite
  sign** (S): S gives the first as a statement for M3, not a build, and measured that the other two are not
  there.
- **A lattice term for JPEG** (M): M tested it and it is not the cause of the row.
- **The mean number of mines tied to the height** (S): true of the field and worth nothing by our own
  sensitivity row; it is noted in §5.
- **A shifted threshold for boxes.** Unchanged from round 2, with one addition: after Q2 and Q3 the report
  states, for each convention that moves the operating point (the pass, the censored share, the tail shapes, the
  prior of a pattern), where it sits on the curve of §6.2.

## 5. Order of work

Q0 and Q1 first: the debts, and the rule that judges the rest. Then Q11, because the instruments must exist
before the statements they judge. Then the inference, in the order in which each changes what the next is judged
on: Q3 (the number of mines), Q2 (the object posterior), Q7 (the January numbers), Q6 (the spacing law). Then the
statistics: Q5, Q4, Q10, Q8, Q9. The harness and the instruments are run on a candidate final operator before
the report is written, not after. Each statement is measured at its turn and once more on the final operator,
with its standard error and its effect by session; where the second measurement cannot be made on the final
statistics, the report says which assembly it was made on.
