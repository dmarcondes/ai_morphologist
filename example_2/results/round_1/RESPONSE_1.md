# Response to the round-1 reviews

To referees M (mathematics), E (evidence), P (proposer) and S (specialist). Reviewed: `reports/FINAL_REPORT.md`,
`operators/final/`, organiser's run `organiser_runs/round_1/` (149 AP missed / 128 AT missed / 45 answers on no box,
identical to our run `final_r1d`). The three counts are quoted as a triple and not added, except where "equal-cost
count" is written.

Before answering I re-checked the claims I could check quickly on our own stored run
(`work/scripts/rebuttal_checks.py`, `work/tables/rebuttal1_checks.txt`). Where a referee's finding is conceded
"as measured by the referee", I have not re-measured it and say so; those I will re-measure are commitments.

## 0. Where the report was wrong, in short

1. **A failure of the operator that the report does not contain** (M §1, E §1). In f0164, f0191, f0192, f0195,
   f0196 the fit ends at a_V = a_Th = 1, every candidate gets the same log-odds, the operator answers nothing:
   12 mines lost, among them the two strongest visible candidates of f0196 (u_V = 10.4 and 9.1, both at L = −3.63).
   Confirmed on our run. The report filed these mines under "dots that no statistic separates"; that is false for
   them. Recall is 0.73 in frames with 1–3 boxes against 0.90 with 6–8.
2. **A second one** (E §4): with a constant thermal image the tail scale falls to its floor and the operator gives
   15 answers with scores up to 4.6 × 10⁶. Confirmed.
3. **"k₀ = 25 is derived"** is withdrawn (M §2.1, E §5): its premise (one peak per mine, band and statistic) is false
   as measured by M, "one mine of each type" is false (E: f0048, f0102), and our own sensitivity row is monotone.
4. **"The reliability table is the main evidence that the model produces the answer"** is withdrawn (M §2.5). The
   background evidences are not Exp(1) on the population the mixture is fitted on (39% of the candidates have
   u_V = 0 exactly; mean 0.67), the report called this "conservative" and harmless, and M shows that removing this
   one error moves the triple to 123 / 89 / 122. The table shows that opposite errors roughly cancel in January.
5. **The grey-rendering stress test tests nothing** (M §3.1): the grey image was built from the operator's own
   scalar. §8.2 ("rendering does not matter") is not established.
6. **§6.3 on the hole** is wrong (M §5.2): the four answers on it have u_V = 0.00 and u_Th = 8.6–11.4. The model
   did not find a rim there. Nine of the 45 false answers have u_V < 1.
7. **§8.1 overstates Proposition 1** (S §2.3): the proposition is about recolouring the frame; the season
   recolours the ground and leaves the mine. Which bodies are camouflaged will change in May.
8. **"Out of reach"** (§6.2 b for the dots, §6.3 for the unboxed mines) was asserted, not shown (E §2, §3; P §1.3).
   Both claims are withdrawn in that form (see §2.2 and C11 below).
9. **M5 as built points the wrong way** (M §6.2, S §2.1, P §1.2): the context evidence is largest at distance zero,
   inside the hard core of the layout, and adds about 0.2 nats where the pattern expects a mine.
10. **The thermal statistic cannot read a cold metal body** (S §2.2, P §1.1, E §2): none of the 55 noon metal AP
    boxes reaches 3 nats of thermal evidence although the cold disc is plain on the tiles and written in our own
    catalogue. "The thermal image shows nothing for 81% of noon AP metal" described our statistic, not the image.

## 1. Corrections of fact (all accepted; they go into the next report)

| where | correction | source |
|---|---|---|
| §1, §4.1 | three renderings of the palette in January, not two; `work/palette_A.npy` pools two | M §3.2, E §5 |
| §1 | afternoon green channel: "not below 8–15" holds at the 1st percentile only | E §8 |
| §1 thermal table | n add up to 1,574: boxes near the border are dropped; and the unit (frame spread at random places) understates a local cold patch at noon; S's signed radial profiles are the better table | M §11, E §9, S §2.2 |
| §1 | the remark that our frames contradict the published account of January noon is withdrawn: the low noon weight is partly made by our statistic | S §2.2 |
| §2.2 M5 | "never less than 1.4 AT sizes" is the 1st percentile; the minimum is 0.81, 15 boxes are below 1.4 | E §8 |
| §4.3 | target median of A is 2.46–3.8; m is not πr and the two votes are nearly perfectly correlated, so Prop. 5 says less than the text draws from it | E §8, M §11 |
| §4.4 Prop. 6 | premise false (see §0.3); (ii) the sum runs from k₀ to k₁ − 1; β has a relative sd of about 11% that the posterior ignores; k₁ = 150 never binds (0.3 n ≤ 120), so the row "last rank ≤ 250" tests nothing | M §2, §11; E §5 |
| §4.5 | the prior on π_b is not weak (fixed point 1/20, about 150 "mines" per frame); 60 iterations is not convergence | M §1 |
| §4.8 | σ_t = 2 px is the native sample spacing, not the measured blur (0.8–1.2 px): a convention; AP/AT 0.25–0.7; about ten constants of `model.py` are missing (list of M §9, E §5) and will be tabulated; code comment on the weight cap is wrong | E §5, M §9 |
| §5.1 | time is up to 4.6 s per frame in the organiser's run; "1 in 11 morning frames" is a seam answer: 0 of the 11 objects are morning ones | E §8, M §10 |
| §5.2 | size table depends on rounding of half-sizes (up to 11 boxes per bin) | M §11 |
| §5.3 | "calibrated over five orders of magnitude" rests on about 250 objects between 0.2 and 0.8, where the table shows the bias | M §11 |
| §6.2 a | the cause is half right: a rim wholly in shadow is found (recall 0.73), the rim crossed by the shadow's edge is not (0.20) | S §2.3 |
| §6.2 b | the 12 mines of the five degenerate frames and the 8 of f0194/f0197 are not "dots lost to background" | E §1 |
| §6.2 c | the 41 missed morning plastic AT mines are dark discs in shadow with u_V ≈ 1, not only "beige squares"; they belong to (a) as well | E §6 |
| §6.2 d | non-circular bodies carry 58–85 of 254 identified misses, not "about 35" | P §1.1 |
| §7, §4.8 | `line_vt` and the 328 baseline are in `work/tables/variants_oldbase.tsv` | M §11, E §8 |
| §4.5, §4.7 | the posterior of an object is the maximum over its candidates, and a mine seen by both sensors is two candidates carrying the same pair of evidences: neither is in Prop. 8, and the text will say so | M §7 iii |
| §5.4 | the dev count is mildly optimistic: the line vote, the object rule and the plug-in context were kept because of their dev count | E §7 |

## 2. Points I contest, or accept only in part

**2.1 M §3.1: "the camera maps temperature to display by plateau histogram equalisation, so Prop. 2's premise is
not what the camera does."** S measured the display itself (review S §4, `reviews/S1_results_A.md`): flatness
0.7–0.85, no saturation, a long hot tail; "the display is close to linear, not histogram-equalised; the affine
model holds inside a frame". So the camera is not what breaks the premise. What breaks it is our scalar, whose
slope along the palette varies by a factor 3–8 (M and S agree, measured independently), and on that M is right:
K is a contrast in which a hot excursion counts two to four times a cold one. I concede the conclusion and
contest the cause; the remedy is the same (C3).

**2.2 E §3: "about 4 answers are mine-like and unboxed, not 14; an object the annotators consistently left unboxed
may be a ground marker."** P built the session layouts from the boxes (`reviews/P1_map_*.py`) and finds that 22 of
the 41 false answers in registered frames lie on a physical mine that is boxed in other frames of the same
session: the dark-green ringed disc of f0006 / f0071 / f0072 is P's morning site 16, boxed in 4 of the 49 frames
that show it; the object of f0066–f0070 is an AT mine boxed elsewhere. This answers E's own question ("the lab can
check whether this object is ever boxed in another frame") and it is not a marker. A 48 px tile read by eye (ours:
14; E's: 4 + 7 ambiguous) is the weaker instrument. I have not rebuilt the layouts myself; that is commitment C11,
and the count "on a physical mine without a box" will be reported from it. What I concede to E in full: such an
answer is an error by the count of `PROBLEM.md`, and "nothing in the images separates them from boxed mines" was
not shown; P shows the opposite, that boxing follows size and session like a detection threshold.

**2.3 M §8: "invariance under all of GL(3) is larger than the nuisance (gains and an offset)."** The whitening is
not there as an invariance: it is the metric of the frame's colour clutter (a rim along the straw–shadow axis
competes with the frame's strongest variation, a rim across it does not), and Proposition 1 is a by-product. But
M's two criticisms hold as stated: the weakest colour direction is brought to unit variance with its noise, and I
have never measured what the full matrix buys over per-channel gains. So I do not concede the principle and I
commit to the measurement (C10). (The paragraph of the review that should carry M's numbers reads
"WHITEN_PLACEHOLDER"; I answer the argument, not numbers I have not seen.) I do decline one part: using "the few
known colours of mines" as absolute colours would be a colour catalogue estimated from January targets under
January light, and S §2.3 says why it would not hold in May.

**2.4 M §7 (i): the sum of the three errors is the lab's choice of loss.** Agreed that it is a choice, and it will
be stated as one: `PROBLEM.md` lists three errors, gives no weights and sets zero as the target for each; equal
cost per error is the reading that prefers none. The threshold L = 0 is derived given equal costs and a true
posterior; (ii) the posterior is not true (§0.4), which I concede. From now on the result is reported as the
triple along the threshold with the equal-cost point marked (C12).

**2.5 P §1.5 / P5.1: read the thermal evidence within about 12 px.** Two referees measured this on our code and
it does not hold as a blanket change: S finds 145 / 113 / 78 with the window widened to 6 px (33 more answers on no
box), and E finds that pairing the two maxima creates about 1.3 new answers per frame and that the window is not
the cause of the morning misses. P's own table restricts the benefit to small mines. I will register first (C4),
read the thermal evidence at the thermal object's own extent (C3), and measure what remains for mines under 6 px.

**2.6 P5.3: the sun's direction as evidence.** Declined on S's measurement (review S §4): cast-shadow direction is
coherent only in the morning, AP mines do not show it, 15 of the 24 morning false alarms carry a shadow on the
right side too, and the common direction of the hot side is mostly the registration offset.

**2.7 E §7: "the plug-in context guards against a case the operator cannot meet."** Conceded as stated: the 842
appears only when the thermal column is removed, the refitted form gives 470 with thermal noise, and the choice
cost 6 dev errors. M §12 gives the reason I would still not go back (the refit is the same phenomenon as the
degenerate mode: a component free to redefine itself). The question is moot: the step is replaced (C5).

## 3. What I will build in round 2

Each commitment: what is built, what is measured, and how adoption is decided. Unless said otherwise a change is
adopted if it is the model's statement as accepted here **and** it lowers the equal-cost count on the dev frames
without worsening the tests of C2 (few-mine and mine-free composites, renderings, degraded thermal). Every
measurement is reported whether or not the change is adopted, as a triple, per session. Because sessions are the
only nearly independent units of the dev data (the frames of a session show the same objects), each adoption will
be reported with its effect on each of the three sessions, and the number of adopt/reject decisions taken on dev
counts will be stated (E §7).

**C1. The mixture, rebuilt as one model fitted once** (M §1, §2, §5; E §1; S §3).
- (a) The background law of each statistic and band is estimated *inside* the fit, with weights 1 − ρ_i, on the
  population the mixture uses, the atom at zero included; k₀ disappears as a constant. The tail gets an estimated
  shape (generalised Pareto) and, if the own-peaks table still fails beyond 10 nats, a second sparse background
  component (compact objects), which is what M §2.4 and §5.2 both point to.
- (b) The law of a mine's evidence is zero-inflated: a mine shows in sensor k with probability q_k; q_Th depends on
  the radius band (resolution of the thermal camera), q_V is fitted per frame (S §3). M §5.1 measured that u_Th is
  exactly 0 for 25% of the targets: this is the form the data have, and I was wrong to leave it out.
- (c) The prior on π states what the model says: a frame shows at most about 21 mines among its candidates.
- (d) Iteration to convergence; the proof of when a = 1 is a fixed point and when it is repelling (M's inequality
  will be re-derived for the new M-step); the fit is run from two starts and the mode taken is stated with the rule;
  the number of frames per mode is reported in every run, with the per-frame a, q, π (E §1 i).
- (e) Dependence of the two evidences on background: one tail-dependence parameter per frame, estimated with
  weights 1 − ρ; kept only if it changes the calibration tables.
- I do not take E's alternative of a prior on a_k estimated across the dev frames: it would put a January number
  where the frame is meant to supply its own; it is the fallback if (a)–(d) leave a degenerate frame.
- *Measured:* M's own-peaks table band by band (observed / nominal at 4–12 nats), the reliability table, the number
  of degenerate frames, the precision of answers made by one sensor alone per session (P §1.3's table), the triple.
- *Adoption:* (a), (c), (d) are corrections of errors and are adopted unless the calibration tables get worse;
  (b) and (e) by the general rule.

**C2. Tests the report lacked** (E §1 iii, §4; M §3.2).
- Few-mine composites: dev frames cropped or masked to hold 1–3 mines; recall and answers on no box.
- Mine-free composites without the seam artefact (the reflecting boundary manufactures symmetric rings, M §10).
- Thermal renderings: the same thermal frames re-rendered as (i) our scalar, (ii) arc length along the fitted
  palette, (iii) normal scores, (iv) ranks. This replaces the grey test. M's figures for the delivered operator are
  128 / 144 / 207 / 249 AT missed; the spread is the quantity to reduce.
- Degraded thermal: constant; saturated over 30% of the frame; quantised to 16 levels. β is floored at the
  statistic's change for one grey level and a band whose peaks are tied carries no evidence (E §4). Adopted outright.

**C3. Thermal statistic** (M §3; S §2.2; P §1.1 "noon 15", "morning 12"; E §2).
- The image-formation model is written: display = palette(G_f(T)), G_f increasing; assumed affine within a frame on
  S's measurement, with the rendering test of C2 as the guard for the assumption.
- The scalar becomes position along the palette curve, the curve fitted in each frame from that frame's colours (no
  January curve; a grey frame is its own curve). If the per-frame fit cannot be made reliable this is reported with
  the evidence and the present scalar stays.
- Two one-sided evidences (warmer, colder), each with its own background law: at a sunlit noon the clutter is
  one-sided and a cold disc is nearly alone among cold places.
- The thermal body is read at its own extent: surround beyond the halo (S: disc of 2r against 2.6–4r is significant
  for 45% of the missed noon metal AP mines, against 18% in our geometry) and radius not tied to the visible one
  (M §9: for 53% of the targets the strongest V and the strongest Th of the box are in different bands).
- M's alternative is built as the competitor: compact connected components of extreme level sets {τ ≥ q}, {τ ≤ q}
  with evidence from their persistence across q, which commutes with every increasing map.
- *Adoption:* between the two, the one with the smaller spread of the triple over the four renderings of C2 at an
  equal-cost dev count not above the present one.

**C4. Registration before fusion** (S §2.4, S change 4). The two-pass estimate: the objects the visible image alone
answers tell where the thermal image sits. S measured 147 / 111 / 55 on our code. Built with C3 (a better thermal
statistic read at the wrong place gains nothing); the residual need of mines under 6 px is measured after it (§2.5).

**C5. The layout as a spacing law, in place of §4.6** (P §1.2, P1; S §2.1, change 1; M §6.2).
- For a candidate, d = distance to the nearest *anchor* (an object answered on sensor evidence alone), in units of
  d₀, the median nearest-neighbour distance among the anchors. Under "mine", the law of d/d₀ is the law of
  nearest-neighbour distances among the frame's own anchors (hard core, mode, spread); under "background", the
  area law we already compute. Evidence = logarithm of the ratio of the two densities, in full, no exponent a_S.
- Estimated in the frame, as S asks: nil with fewer than four anchors or when the anchors' spacing is as irregular
  as that of random points; no "3.1 AT sizes" imported.
- Growth: a mine admitted by the pattern extends the band but does not re-estimate the law (the lesson of the
  refitted context and of the degenerate mode); the hard core replaces the link level of the object rule. This is
  P1 in a greedy form; I do not commit to a full birth-and-death sampler.
- *Measured:* one pass against growth; the triple (P's one-pass diagnostic: 124 / 83 / 73; S's gate:
  130 / 97 / 61); how many of the new answers on no box lie on a physical mine (C11); stability on the composites
  of C2 and with the thermal column removed.

**C6. The frame's scale** (S §2.5; M §6.1; P §1.4). Measure first whether it can be had: P shows that the radius
of our objects is within a factor 1.25 of the truth in 11% of frames. With the body extents of C9, estimate the
scale from the anchors and compare with the frame's AT box size. If it is within 1.25 in at least 80% of frames,
use it for a size law in place of four free proportions and to refuse over-size objects; if not, report why.

**C7. The visible statistic derived** (M §4.2, §4.3). The ring likelihood ratio is written under B1–B2 and M1–M2;
the energy term enters by the same Lehmann device; the cap is derived from it or removed; the two orders are
combined through their covariance on background instead of an unweighted sum; the report states for which radii V
tests a circle (above about 6 px) and stops presenting circularity as what separates a dot from a stone. If the
derived form is worse than the present one on the dev frames, that is a refutation of one of its assumptions and
is reported as such, with which one.

**C8. The two-phase morning frame and the dome** (S §2.3, change 6; P4; M §4.4).
- Illumination edge removed where the frame is two-phase (bimodal blue chromaticity: all 75 morning frames and
  no other, S): orientation field on log-RGB with the component along the frame's sun-to-shadow colour vector
  projected out. This is the missing half of our logarithm test.
- The dome as a second signature: P's concentricity statistic (share of the local variance explained by the radial
  mean profile; contrast-free), entered as an alternative in the mixture with its own background law, not as an
  extra factor. P measured the missed morning metal AT mine among the frame's five strongest maxima 74% of the time,
  with frosty tufts competing (34% of the top five are in a box). It needs a radius: from C6, or over the radii of
  the grid if C6 fails.

**C9. A closed outline of any convex shape** (P3; M §10 border; §0.8 squares). At each candidate, the closed curve
r(φ) of bounded slope that maximises the rim evidence aligned with its own normal (dynamic programming on the
cylinder); the frame border is an arc without evidence, replacing the reflecting boundary; the curve gives the
body's extent (C6). Its background law is estimated as for the ring. *Measured* per physical object (C11): the
six square or rectangular bodies, the border boxes, and what it costs in tufts. This is the commitment I am least
sure of; P states the risk (a freer curve fits more clutter) and I share it.

**C10. Colour coordinates** (M §8). Three runs with the dev frames and the stress tests: per-channel gains and
offset; full whitening (present); full whitening with eigenvalues floored at the estimated noise variance.

**C11. Instruments and accounting, in the lab and not in the operator** (P §1.1, §1.3, P2 a, c, P4; E §2, §3;
S §2.6, change 7).
- Session layouts rebuilt from the boxes; every box and every answer given the identity of a physical mine.
- The final operator's own errors catalogued by physical object, with the number of distinct objects per class of
  error; for the twenty objects that carry three quarters of the misses, the curve "evidence against size" next
  to the frame's strongest background object.
- Answers on no box split into "on a physical mine without a box in that frame" and the rest, with their place in
  the layout; the hole of f0160–f0163 checked against the layout (is that place boxed in other frames?).
- The law P(box | mine in view) measured against size in pixels and visible contrast in the frame's units, fitted
  on two sessions and tested on the third.
- A cause and a remedy for each of E's four groups: noon AT metal and noon AP metal (cold disc: C3), morning AP
  plastic over a cold spot (C3), afternoon AP metal (bright irregular bodies: C9).

**C12. The report.** All corrections of §1; every constant of `model.py` tabulated with its origin; the result
given as the triple along the threshold with the equal-cost point marked; the claims of §0 withdrawn in the text.

## 4. What I will not do in round 2, and why

- **An annotator law inside the operator (P2 b–d).** It would be the one part of the operator estimated from the
  boxes, with covariates (a frosty morning) that do not exist in May, as P says. C11 measures the law and whether
  it transfers from two sessions to the third; with that in hand it can be decided in round 3. The asymmetry P
  found (an answer made by the thermal image alone is right 76% of the time, 23% outside the morning) is not
  imposed but must come out of C1 (a per-sensor q and a corrected thermal far tail) and C5 (a one-sensor object
  admitted where the pattern expects a mine, S change 3); P's table is the test.
- **Five class signatures at once (M §4.4).** Ring, dome (C8), free closed outline (C9, which covers square and
  rectangle) and the cold thermal disc (C3). The "bright dot with a shadow" is not built: S found cast shadows too
  weak and absent on AP mines.
- **Brightness extremum for small or blurred frames (P5.2).** In f0191–f0197 the mines were already at the top of
  V and were lost by the fit (§0.1). After C1 I will report what is still missed there, frame by frame, the two
  motion-blurred frames f0194 and f0197 (P §1.6) apart; built only if something remains that this evidence finds.
- **A field map (P §2.1), a lattice (P §2.2), level-set regions as a general visible cue (P §2.6), a wider thermal
  window (§2.5), the sun (§2.6), absolute mine colours (§2.3).** Refuted by the referees' own measurements or
  argued above.

## 5. Order of work

C2's tests and C11's layouts first (they judge everything else); then C1; then C5; then C3 with C4; then C7, C8,
C9, C6, C10. Each is measured on the operator as it stands when its turn comes, and once more on the final one.
