# Review M (mathematics), round 1

Scope: is the theory correct; is the model a model of the images, of what is sought and of what it is confused
with; is the operator what follows from it; which steps, constants and choices do not follow; where is the model too
weak to explain an error or to remove it.

**What I read and ran.** `operators/final/model.py` and `operator.py` in full; `work/STATE.md`, `reports/HISTORY.md`,
the lab's scripts behind the tables I use; `work/tables/errors_final3.tsv` and the fourteen error sheets
`work/fig/errors3/`, tile by tile; then the report in full. This is round 1: there are no earlier replies. The
organiser's run (`organiser_runs/round_1/`) is bit-identical to the lab's run `final_r1d` on all 217 frames, and every
table of §5.1–§5.5, §6.1 and §6.3 matches its source file (`reviews/m_numbers.py`, `/tmp/revM/numbers_result.md`).
I did not find a wrong number in the report. My scripts are `reviews/m_*.py`; their outputs are in `/tmp/revM/` and
are named beside each number. Helper agents did the recomputations over all frames; I checked each against the lab's
tables or the code before using it. Errors are quoted as *AP missed / AT missed / false answers* and are not added.

**Verdict in five lines.** The propositions are true as written, with two exceptions (Prop. 6's premise; Prop. 2's
premise is not what the camera does). But several are true of something other than what the operator uses them for,
and the two parts that carry the result are the least derived: the per-frame mixture, whose "calibration" turns out
to be the net of two opposite errors and which has a degenerate state the report does not know of; and the two
statistics V and Th, which are designed, not derived, and which are where four misses in five are actually lost.
The model has one signature (a ring) for 21 kinds of mine and none for what mines are confused with.

---

## 1. The mixture has a degenerate fixed point, and five frames fall into it (not in the report)

**Fact.** In f0164, f0191, f0192, f0195, f0196 the fit ends at a_V = a_Th = 1. Then Λ ≡ 0, every candidate has
L = logit π_b ≈ −3.5 whatever its evidence, and the operator answers nothing: 12 mines missed (10 AT, 2 AP). In f0196
four AT mines with u_V = 10.4, 9.1, 6.8, 6.4 all receive L = −3.63 (`errors_final3.tsv`, M241–M244). Four of them are among the seven
frames flown highest (f0191–f0197, AT boxes 7–10 px, 1–4 mines); f0164 holds two AP mines of 3.5 px. `organiser_runs/round_1/errors_by_frame.csv` shows the same
five frames with zero answers.

**Why (a statement the report should contain).** With the M-step of the code,
a_k ← min{(Σρ + 2)/(Σρ u_k + 2/0.3), 1} and π_b ← (Σ_bρ + 0.5)/(n_b + 10):
at a = (1,1) all responsibilities equal π_b; π_b then tends to 0.5/10 = 0.05 for any n_b; and a_k stays at 1 iff
Σρ·(1 − ū_k) ≥ 2(1/0.3 − 1) = 4.67, ū_k the mean of u_k over the candidates. Under the model's own null (u ~ Exp(1),
ū = 1) this never holds: the two pseudo-mines would pull a below 1 and the point would not be a fixed point. On
the data ū_V, ū_Th lie in 0.57–0.81 in every frame, with 32–42% of the candidates at u = 0 exactly (§2 below), and
Σρ ≈ 0.03–0.05 × 3,080: the inequality holds with a wide margin. **So (a = 1, π = 1/20) is a fixed point of the
lab's EM in every one of the 217 frames** (started at a = 0.999 it stays there in 217/217,
`reviews/m_collapse.py`), and it is attracting from the lab's start whenever the frame's mines are few and weak: the
start π = 0.03 spreads Σρ ≈ 30–36 over the bulk in the first iteration, against 2–4 mines.

Two side facts. (i) The prior on π is not weak: its fixed point 1/20 is about 150 "mines" per frame against 8.1 boxes;
the start 0.03 is 90. (ii) 60 iterations is not convergence in these frames (π is still drifting from 0.03
towards 0.05: 0.025–0.036 at stop); the iteration count is a constant missing from §4.8.

**Check.** Same candidates, EM started at π = 0.01, 0.003 or 0.001: no frame degenerates, 149 / 124 / 45, no new
false answer (`reviews/m_mixture.py A`, `/tmp/revM/mixture_A.txt`; the lab's own row "EM start π = 0.01: 318" is
this effect, unnoticed). In the five frames the other fixed point finds 4 of the 12.

**Why it matters more than 4 mines.** The failure is total for the frame, is independent of the evidence, and is
triggered by "few, small mines", i.e. the highest flights: one of the four heights of the test, and only 7 of the
217 dev frames (5 of those 7 are affected in some way: 4 degenerate, f0197 ends at a_V = 0.76 with 4 missed, 2 false). The report's §8.3 ("if the thermal image is uninformative a_Th → 1 and the operator becomes the
visible operator") describes one half of this mechanism as a virtue and misses the other.

**What I would do.** Not "start lower": the degenerate point remains attracting. Remove its cause: (a) make the
background evidence Exp(1) on the population the mixture is fitted on, atoms included (§2), then a = 1 is repelling
by the argument above; (b) take the prior on π from what the model says, a frame shows at most ~16–21 mines among
~3,000 candidates; (c) iterate to convergence and, since the likelihood is multimodal, state which mode is taken and
why (e.g. the non-degenerate one whenever it exists). Report the number of frames per mode.

## 2. The background law: Proposition 6's premise is false, its conclusion is used on another population, and the tail is wrong in both directions

**2.1 "A mine gives at most one peak per band and statistic, so ranks from 25 on are background" is false.**
Counting the operator's own peaks inside the boxes (`reviews/m_potcheck.py`, `/tmp/revM/potcheck_result.md`, A):
a third of the boxes hold three or more peaks of the same statistic and band (V band 1: 32%; Th band 0: 38%; up to 13
for V and 70 for Th in one box; for boxes of half-size ≥ 18 px, 91% have ≥ 3 V-peaks in band 1). The exclusion
radius is the ring radius, so a 20 px mine with ribs, a fuze well and a hot crescent gives many 2–6 px peaks. Peaks
in boxes sit beyond rank 25 in 164–213 of the 217 frames (per statistic and band), and inside the fitting ranks
25..k₁ in 118–202 frames. In the top 25: median 5–8 box peaks for V bands 1–2, ≥ 15 in 19 frames (V band 1), all 25
in some frames (Th band 0). In 74 frames (V band 1) there are more box peaks in the top 25 than there are mines.
So k₀ = 25 is not "derived: more than the 21 mines". It is a convention, and the sensitivity table says so
itself (k₀ = 15 / 25 / 40: 355 / 322 / 318 errors, monotone, no plateau at 25).

**2.2 The anchor counts the mines as background.** N(z₍₂₅₎) = 25 is "expected number of *background* peaks ≥ z₍₂₅₎"
only if none of the 25 is a mine. With m of them on mines the count is 25 − m, and the evidence of every mine of that
band is understated by ln(25/(25 − m)): 0.2–0.4 nat at the median, 0.9 nat and more where m ≥ 15, nothing in a band
without mines. The frame's mines are the population a mine is measured against. This is not
a second-order effect: a mine that outranks every background peak of its band can still be near z₍₂₅₎. Example:
M011 (f0018, metal AT): V = 11.5 in band 2; no background peak of that band is as strong; its overall rank is 6, the
five above are peaks on other mines; z₍₂₅₎ = 8.0, so u_V = 6.2 and L = −0.03 (`reviews/m_probe.py f0018 435 445`,
`/tmp/revM/bgrank_full.npz`). M022 (f0026) is the same case.

**2.3 Proposition 6(iii) is proved for one population and used on another.** u = ln n − ln N(z) is Exp(1) (given
the tail) on the peaks *of that statistic*. The mixture of §4.5 is fitted on the union of the peaks of both
statistics; a V-peak carries a thermal evidence read at a place the thermal statistic did not select, and
conversely. On that population u is not Exp(1): mean 0.67 / 0.68 (V / Th; range over frames 0.57–0.81), and an atom
at exactly 0 holding 37–42% (V) and 32–38% (Th) of the candidates (potcheck D). The report sees this ("conservative
by a factor 2–3", §5.3) and files it as harmless. It is the cause of §1, and see 2.5.

**2.4 The exponential tail is wrong in both directions.** The lab's check (§5.3, table 1) pools both statistics'
peaks and is, below rank 25, a rank transform: partly tautological, partly diluted. On each statistic's *own* peaks
outside the boxes (potcheck B1; nominal n·e^{−t} summed over frames):

| t (nats) | 4 | 5 | 6 | 8 | 10 | 12 |
|---|---|---|---|---|---|---|
| observed / nominal, pooled | 0.60 | 0.50 | 0.44 | 0.45 | 0.96 (29 / 30.3) | 2.4 (10 / 4.1) |
| Th, band 0 | 0.47 | 0.27 | 0.15 | 0 (0 / 29) | 0 | 0 |
| Th, band 2 | 0.71 | 0.67 | 0.59 | 1.00 | 4.1 (16 / 3.9) | 9.4 (5 / 0.5) |
| V, band 2 | 0.54 | 0.45 | 0.34 | 0.21 | 0.5 | 1.9 |

In the 31 frame-bands where no peak falls in any box (no confounding by mines; they are thermal bands and V band 3
only) the ratios are 0.62, 0.41, 0.32 at t = 4, 5, 6 (B3). So between 4 and 8 nats, where the decisions are made, the law credits a peak with half the surprise
it has, or less (thermal at small radii: a value that no background peak of 217 frames reaches is still charged a tail
probability). Beyond 10 nats it is anti-conservative: there is a second, sparse population of real compact objects.
The argument "Gumbel domain, hence exponential" gives the limit, not the rate; the statistics are means of bounded
terms (Weibull-type tail at any finite level), plus clutter objects (heavy component). Pickands' theorem gives a
generalised Pareto tail with a shape parameter; the report sets it to zero by assertion.

**2.5 The reliability table is the net of two opposite errors, and the answer moves a lot within them.** As a
diagnostic I re-ranked each evidence on the population the mixture uses (so that the bulk *is* Exp(1), no atom),
keeping the lab's extrapolated slope above rank 50 (`reviews/m_mixture.py`, function `rerank`). This removes
error 2.3 alone. It shifts a frame's top evidences by +0.47 nat (quartiles 0.43–0.53) per sensor, removes every
degenerate frame, and gives **123 / 89 / 122**: 65 more mines, 77 more false answers. So (i) the conservative null
was compensating the errors that go the other way (tail dependence between the sensors, which the lab measured at
×2.9, §5.3; the heavy far tail of 2.4; the misfit of §5); the posterior is "close to calibrated" because they
roughly cancel in January, not because each assumption holds; nothing ties the two to each other in May. (ii) Half
a nat per evidence moves about 140 decisions. The measured errors of the law are that size or larger. The sentence
"this table is the main evidence that the model, not a tuned threshold, produces the answer" does not survive this:
the operating point on the miss / false-answer trade-off is set by which miscalibrations happen to be present.
The remaining under-confidence is visible in the lab's own table (posterior 0.2–0.4: 40% are targets; 0.4–0.6: 74%).

**What I would do.** One model, fitted once: the background law of each statistic and band estimated *inside* the
mixture, with weights 1 − ρ_i, on the candidates the mixture uses (this handles 2.1–2.3 together and makes k₀
disappear as a constant); a tail with an estimated shape, or better a two-component background (texture + sparse
compact objects) since 2.4 shows both; the dependence of the two evidences on background estimated from the frame
(the candidates give ~3,000 pairs per frame) instead of assumed away. Then redo the reliability table and the
own-peaks table above; both must hold, the second one band by band.

## 3. Thermal: Proposition 2 is about affine changes; the camera, the palette and the operator's own gain are not affine

**3.1 The premise.** Prop. 2 proves invariance under τ → ατ + β. The lab's literature file says the camera maps
temperature to display value by plateau histogram equalisation (`work/literature.md` §5), a per-frame monotone
*non-affine* map; and the operator's scalar is a second non-affine map of the display value. A helper re-fitted the
palette curve per session and evaluated the scalar along it (`reviews/m_palette*.py`, `/tmp/revM/palette_fit.txt`):
the scalar is monotone (no reversal, good), but its slope against arc length along the palette varies by a factor
4.4 (morning), 8.2 (noon), 2.9 (afternoon): the cold end is compressed (0.3–0.7 of the mean slope), the hot end
stretched (1.4–2.3). Background pixels sit at t < 0.5 of the palette in the morning and afternoon; the hot mines sit
in the stretched part. So K is not "the contrast up to gain": it is a contrast in which hot excursions count two to
three times more than cold ones of the same size on the display. §8.2 ("rendering, gain, polarity: none matters")
is therefore not established, and the "thermal shown in grey" stress test cannot establish it: `run_variant.py`
builds the grey image *from the operator's own scalar*, so the test compares the scalar with an affine copy of
itself (321 vs 322 is an identity, not a result).

**3.2 How much the result depends on that stretch.** I replaced τ by its rank in the frame, the one choice that
makes every thermal quantity exactly invariant under all increasing maps (`reviews/m_run.py trank`):
**152 / 249 / 34**. AT misses double; morning AT misses go from 91 to 211 (AT plastic 339/480 found instead of 439),
while noon improves (AT missed 3 instead of 9; metal AT 58/58 instead of 53/58). So: the morning result, which is
where the thermal statistic earns its 162 errors (§5.4), rests on the mines being *outliers of a stretched scale*;
and full monotone invariance is too large a group (it discards exactly that). Neither extreme is a model.
Two more re-renderings of the same thermal frames, both increasing maps of the display value. Normal scores
instead of ranks (`m_run.py tgauss`): 154 / 207 / 44 (morning AT missed 171). A grey image proportional to arc
length along the palette, i.e. what a grey display of the same camera values would look like if the palette is
traversed at even speed (`reviews/m_palette_runs.py`, `/tmp/revM/palette_eval.txt`): **152 / 144 / 45**; the loss is
morning AT (plastic 439 → 424 of 480 found, metal 49 → 46 of 99), noon is unchanged. So over four increasing
renderings of one and the same thermal signal the AT misses are 128 (the lab's scalar), 144 (arc length), 207
(normal scores), 249 (ranks). The January figure is the favourable end of that range, and which rendering a grey
May frame resembles is not known. This is the test §5.5 should have contained.

A fact for §1 of the report: January has **three** renderings, not two. Morning and noon differ as well (at R = 200
the flat pixels have B = 191 in the morning and 142 at noon; only noon reaches black), and `work/palette_A.npy`,
fitted on both together, zig-zags between them (`/tmp/revM/palette_fit.txt`). Three renderings in three sessions
make a fourth in May likely, which is the lab's own argument for a palette-free scalar, and it cuts against the
claim that the scalar's shape does not matter.

**3.3 Two smaller points, tested.** (i) M3 says "a level difference *or* a rim"; the statistic is the *sum*
ℓ(K) + ℓ(A_τ), which is the statistic for "and". I ran the maximum instead: 151 / 135 / 39; the rim term alone:
155 / 143 / 37 (`m_run.py thmax`, `thA`). The choice is free but nearly neutral; I withdraw it as a concern.
(ii) By eye the noon AP metal mines sit on dark, compact cold patches (sheets miss_04–07: M114–M126, M138–M140,
M171, M173, M185). I expected the compressed cold end to hide them. Re-measuring the lab's table of §1 with arc
length instead of the scalar moves "colder" from 15% to 23% for that class and little else
(`/tmp/revM/thermal_signs_t.txt`): a small effect. The noon thermal texture, not the scalar, is what drowns them.

**What I would do.** Write the image-formation model down: display value = G_f(temperature), G_f increasing and
unknown per frame; palette = known curve (it can be fitted, the lab did and dropped it); and decide *in the model*
what is assumed about G_f. If nothing, the statistic must be built on level sets (flat operators commute with every
increasing map; this is the lab's own tradition) and the model must say that a mine is an *extreme* level set, e.g.
a compact connected component of {τ ≥ quantile q} or {τ ≤ q} with q in the far tails, whose evidence is its
persistence across q. That keeps what the rank version loses and assumes nothing about the stretch. Then test with a
grey rendering made from arc length, not from the scalar.

## 4. The visible statistic is designed, not derived, and it is where most misses are lost

**4.1 Where the misses are lost.** For every target I compared its strongest own peak with the strongest
*background* peak (outside all boxes) of the same frame, statistic and band, in units of the band's fitted β
(`reviews/m_bgrank.py`, `m_bgrank2.py`, `/tmp/revM/bgrank2.txt`). In the band of the box's own size, the V margin
has median +7.8 nats for found targets and −0.9 for missed ones; 13% of the missed exceed +2 nats (21% when any band
and either statistic is allowed). So about one miss in five stands clear of all background and is lost by the law
and the mixture (§1, §2): chiefly AP metal at noon and in the afternoon (39–47% of those misses) and afternoon AP
plastic (41%). **The other four in five are not above the frame's strongest background ring: no reading of these two
statistics finds them.** That includes 96% of the missed morning metal AT mines and all the missed morning plastic AT
in V (their thermal margin is positive for 68%, above 2 nats for 17%). The report's diagnosis of the dots and of the
metal AT mine ("weak for the frame") is right; my first reading of the sheets, that the mixture was throwing away
clear mines, was wrong for most of them. Consistently, over the (u_V, u_Th) plane the frequency of targets among
objects is close to additive in the two evidences and the operator does about as well as these two numbers allow
(`/tmp/revM/mixture_CDE.txt`, E). The room is in V and Th.

**4.2 What does not follow.** Under B1–B2 and M1–M2 the step from model to statistic is a likelihood ratio on the
ring, and it is not written. With f₀(e, θ) = f₀(e)/π on background (B2) and, on a rim, an energy law f₁(e) and an
orientation concentrated on the radius with concentration κ(e), the log-ratio is
Σ_ring [ ln f₁(e)/f₀(e) + κ(e) cos 2(θ − φ) − ln I₀(κ(e)) ].
Compare with A = mean of w cos 2(θ − φ): (a) the weight w = −ln(1 − F(e)) stands in for κ(e); it is the right order
if background gradients are Gaussian (then w = e/2σ², an energy signal-to-noise ratio), which should be said and
checked; (b) the energy term is absent (with the lab's own Lehmann device it would be (1 − a)·Σw, the same w, no new
constant); (c) the cap at 5 nats has no counterpart: in the ratio a very strong edge counts *more* when aligned and
costs more when misaligned. The cap is the constant that moves the result most (3 / 5 / 8: 351 / 322 / 303) and the
report calls it "a convention, not a neutral one". It should be derived or gone. (d) First- and second-order votes
are added with weight 1 each although they are two measurements of the same rim (strongly dependent) and the
"second order at scale 0.7 or weight 2" variants move the result by 18–23; the sum is another free choice.
Proposition 3 does not help here: −ln(1 − F(e)) is Exp(1) over the *frame* by construction for any image; it is a
tautology about a rank transform, not a property of the background, and it proves nothing about why this weight.

**4.3 What V measures.** The ring has half-width 0.75 px at every radius. At r = 23 px that is a 3% tolerance: V
tests a circle. At r ≤ 5 px it is 15–40%: every compact blob passes. So M1 ("closed circular rim") is a property
the statistic can only check for the mines that are found anyway (recall 0.99 above 14 px), and in the range where
the errors are (AP mines, stones: F024–F026 with u_V = 7.1–8.7 for a visibly polygonal stone) V is a blob detector
weighted by edge strength. "Mines are discs, stones are not" is not available to the operator below ~6 px, and the
report should not list circularity as what separates a dot from a stone. What the eye uses on the sheets is not in
the model: for the metal AT mine a smooth, homogeneous dome with one highlight inside a rough texture (M011, M015,
M018, M022, M026, M090, M092, M095…); for many AP dots a bright body with an adjacent dark shadow or halo
(M129–M148, M250–M260).

**4.4 One signature for 21 kinds of mine.** "The smooth interior was refuted" (§2.3) was tested pooled over all
targets. It is plainly true of one class (the metal dome) and false of others (ribbed plastic tops). A model of
"what is sought" with 21 known types is a mixture over a few signatures (ring; smooth dome; bright dot with shadow;
square; small rectangle), each with its own statistic and its own null law, with the type proportions fitted per
frame as π_b is now. The lab's objection to adding visible cues (dependence broke the product null, HISTORY 8, 11) is
an objection to the product null (§2), not to the cues.

**What I would do.** Write the ring likelihood ratio and use it (or show that A is its leading term and what is
dropped); let the cap and the relative weight of the two orders come out of it; state for which radii V tests
circularity; add the class signatures as alternatives in the mixture rather than as extra factors.

## 5. The law of a mine's evidence is not Exp(a); the report's explanation of the hole is contradicted by its own table

**5.1** M6 (p ~ Beta(a,1), i.e. u ~ Exp(a)) at the best candidate of each of the 1,763 boxes
(`reviews/m_mixture.py`, C): u_V has mean 13.9 and sd 8.4 (an exponential has sd = mean), 10% quantile 3.9 against
1.5: the density is not decreasing from 0. u_Th is **exactly 0 for 25% of the targets** (8% in the morning, 36% at
noon, 32% in the afternoon; 71% of the targets under 6 px half-size) and, for large mines, has median 7.3. So the
thermal evidence of a mine is zero-inflated, as §6.2(c) of the report suspects; the "zero-inflated mixture" of §7 is
not an optional variant, it is the form the data have, and the one-population Exp(a_Th) fit is what charges
ln a_Th ≈ −1.1 to −1.9 to every mine the thermal image does not show. Given "mine", u_V and u_Th are close to
independent (Spearman −0.09 overall, median +0.10 within a frame): that assumption holds.
The fitted a_V is 1.36 times (quartiles 1.19–1.50) what the frame's targets would give (0.103 against 0.073): the
mine component absorbs bulk candidates. The effect on L is small (< 0.3 nat); I report it as checked.

**5.2 The hole.** §6.3: "the hole has a dark round outline *and* a hot spot, i.e. it satisfies M1 and M3". In
`errors_final3.tsv` the four answers on that hole (F031–F034, f0160–f0163) have **u_V = 0.00** and
u_Th = 8.6–11.4. The model did not find a rim there; it answered a thermal blob alone. Of the 45 false answers, 9
have u_V < 1 and 12 have u_Th < 1: nearly half rest on one sensor. Among all objects with u_V < 1 and u_Th ≥ 6,
11% are targets (15 of 133; table E of `mixture_CDE.txt`); with u_V in 9–12 and u_Th < 1, 90% (88 of 98). The linear
Λ of Prop. 7 has no ceiling on what one evidence can buy, and by §2.4 the thermal far tail in band 2 holds 4–9 times
more background than the law says. So the hole is explained by the model's errors, not by the hole resembling a
mine; and the remedy the report proposes ("a top surface, which we do not measure") is not needed to remove it:
a background law with the sparse-object component (§2) does, as does requiring, for a thermal-only answer, what the
physics gives a body lying on the ground and not a hole (a crescent on the sunlit side; I have not tested whether its direction
is common to the mines of a frame, the lab's `reg_offset.txt` suggests a per-frame common offset).

## 6. Scale and layout are in the model (M4, M5) and nearly absent from the operator

**6.1 Scale.** "The drone's height is not given and we do not estimate it." It is estimable from the frame, and the
model says so: within a frame AT half-sizes have a log-sd of 0.14, and the radius the operator answers on found
mines is 0.79 (AT; 2–98%: 0.51–1.12) and 0.37 (AP; 0.17–0.92) of the frame's AT half-size. The operator uses M4
only through four fixed bands and π_b. What a per-frame scale would buy against false answers is modest: 7 of the
45 lie outside the 1–99% window of the found targets (the large-radius "tufts" among them). Its value for the
small mines (one admissible radius window per frame instead of three bands of clutter) is not measured and should
be; it is the model's own statement.

**6.2 Layout.** Prop. 9 is correct. The alternative is not M5. M5 has two halves: mines are grouped, and never
closer than 1.4 AT sizes. p ~ Beta(a_S, 1) says "the closer the better": the likelihood ratio is largest at
distance zero, where M5 says there is no mine. On the data the share of targets among borderline objects rises with
u_S from 1% to 26% (u_S in 2–3) and then *falls* to 10% for u_S ≥ 3 (104 objects; `mixture_CDE.txt`, context
table). The measured gain (12 errors; 14 objects lifted above 0, 13 of them targets) is real and small because the
distance unit is the frame, not the mine: in units of the frame's own mine size the nearest-neighbour distance has a
narrow law (10–90%: 2.2–4.1 AT sizes, `data_facts.txt`), which holds at every height.

## 7. The threshold: Proposition 8 is right about a loss the problem does not state

P ≥ ½ minimises the *sum* of misses and false answers when P is the true posterior. (i) `PROBLEM.md` and the
organiser count three errors and never add them; the sum is the lab's choice of loss, and under any other weighting
of a missed mine against a false answer the "derived" threshold is another number. Say that the threshold is derived
*given* equal costs, and give the three counts along the threshold as the result (the sweep is in the outputs: at
L ≥ −1, 130 / 96 / 86). (ii) P is not the true posterior (§2.5): by the lab's reliability table the frequency ½ is
reached near L ≈ −0.7. (iii) The posterior of an object is the maximum over its candidates, and a mine seen by both
sensors is two candidates carrying the same pair (u_V, u_Th): neither is in the proposition.

## 8. Whitening: Proposition 1 holds; its group is larger than what the scene does, and the price is not counted

Prop. 1 is correct. It holds for the image *before* noise, quantisation and JPEG; after them, the weakest colour
direction of the frame is brought to unit variance with its noise. The lab's own stress tests show the limit of the
claim: an affine recolouring costs +16 / −1 / +16, JPEG at quality 40 costs +39 / +66 / −1.
WHITEN_PLACEHOLDER
The mathematical point stands apart from the numbers: invariance under all of GL(3) is bought by discarding every
absolute colour relation, among them the one fact §1 of the report lists about mines (their colours are few and
known). An invariance should be as large as the nuisance and no larger: the nuisance here is illumination and
exposure (diagonal gains, an offset), not arbitrary mixing of channels.

## 9. Constants and choices that do not follow

Stated as conventions in §4.8, and I agree they are: radius ratio 1.25; ring half-widths; annulus 1.3–2 r; quantiles
of ℓ_r; bands; k₁; 400 peaks; evidence window r_b/3; link level; EM start. Of these the cap (48 errors across 3–8),
the derivative scale and the sum of the two orders (18–45) are not neutral and should be derived (§4.2).

Called "derived" and not derived: **k₀ = 25** (§2.1); **the threshold 0** (derived only given equal costs and a
true posterior, §7); **"null law Exp(1)"** (false on the population used, §2.3–2.4).

Not in §4.8 at all, from the code:
- the prior on π_b, (Σρ + 0.5)/(n_b + 10), fixed point 1/20, and its clip [10⁻⁴, 0.3] — not weak (§1);
- 60 EM iterations, not convergence (§1);
- equal weights in **t** = J-vote + S-vote and in Th = ℓ(K) + ℓ(A_τ);
- k₁ ≥ k₀ + 15; the tail anchored at the 26th value while N = 25 (0-based index; 0.04 nat, harmless);
- 5×5 local maxima and the pre-selection of 6×400 strongest; the exclusion radius = ring radius (source of 2.1);
- the band of a candidate = the band of the radius at which *its own* statistic peaks, both evidences being read in
  that band: for 53% of the targets the strongest V and the strongest Th in the box are in different bands (70% of
  the missed), so the pair (u_V, u_Th) of a mine is often not the pair of its two best responses;
- the grey test (4 levels) and the constants 160 and 60 of the palette scalar;
- the context grid step 4 and "at least two confident objects".

## 10. The errors against the model

| errors | what the report says | what I find |
|---|---|---|
| 5 frames with no answer, 12 mines | not mentioned | degenerate fixed point (§1); cause proven; remedy in the model |
| morning metal AT, 50 | rim weak for a two-phase frame; log-image helps the morning, hurts the afternoon | diagnosis right for V (margin > 0 over background for 14%); the thermal *ring* is there (cold centre, warm rim: M011, M015, M018, M026, M029, M090, M092); for M011 it gives ℓ(A_τ) = 9.0 at the right radius, yet Th sits at rank 22 of its band, below 13 background peaks: a ring without a level difference is weak for Th. Line votes in the thermal field do not help the class (49/99 unchanged; 150 / 124 / 57, twelve more false answers in the morning). The class has its own signature in both images (dome; ring) and the model has none for it (§4.4) |
| AP dots, 78 | "the rim statistic cannot reach them" | agreed for 4 in 5; V is not a circularity test there (§4.3). 21–24% stand > 2 nats above all background and are lost to §1–§2. Unused: the body + shadow pair, the frame's scale (§6.1), the layout in mine-size units (§6.2) |
| faint AT with hot blob, 46 | one-sensor mines; zero-inflated mixture not adopted | the data are zero-inflated (§5.1); adopt it together with the corrected background law, not instead of it: alone it lowers the price of exactly the answers of the next line |
| thermal-only false answers (hole 6, "thermal spot" 8) | "satisfies M1 and M3" | u_V = 0 (§5.2). Heavy far tail of Th in band 2 (§2.4) and no ceiling on one-sensor evidence |
| stones, 5 | compact objects; "colour contrast tells object, not mine" | V cannot tell a polygon from a disc at 5–8 px (§4.3) |
| border, 23 | partial ring, not built | agreed; it is a derivation, not an experiment: mean over the visible arc, null law of the arc length (the reflecting boundary manufactures symmetric rings, as the 5 seam answers of the lab's own mirror test show; my helper finds that the one morning answer of that test, f0027, is itself a seam answer) |
| squares, rectangles, ~35 | square statistic worse | it was added as a maximum over 4–6 orientations onto the same null: more hypotheses, same law. As an alternative signature with its own law (§4.4) it has not been tried |
| mines without a box, 14 | out of reach | agreed, and they also sit in the "background" of every law fitted here (§2.4, far tail) |

## 11. Smaller corrections

- Prop. 5: the bound 2/√m with m = πr is met almost with equality at r = 29 (0.200 against 0.21) and the measured
  spread is flat from 2 to 6 px where the bound falls by 1.7: m is not πr, and the two votes are close to perfectly
  correlated. The proposition is true and tells less than the text draws from it.
- Prop. 6(ii): the sum runs from k₀ to k₁ − 1, not k₀ + 1 to k₁; both are within 1–2%. The estimate of β from ~100
  spacings has a relative sd of about 11%: a mine 12 nats above the anchor carries ±1.3 nats from β alone, which the
  posterior ignores.
- §0, §5.3 "calibrated over five orders of magnitude": 138,138 of the 147,718 objects are in the first bin; the
  claim rests on about 250 objects between 0.2 and 0.8, and there the table shows the bias.
- §1 thermal table: the n add up to 1,574, not 1,763 (boxes near the border are dropped); say so.
- §5.2 size table: reproduced only after rounding half-sizes to 0.1 px; with exact sizes every bin changes by up to
  11 boxes (no conclusion changes).
- §5.1 "1.6–1.9 s per frame" is from 6 frames; the organiser measured 2.2–4.6 s.
- §7: `line_vt` is in `variants_oldbase.tsv`, not `variants_explore.tsv`.
- §1, §4.1: "two renderings of the same palette" should read three (§3.2 above); `palette_A.npy` mixes two of them.

## 12. What I checked and found sound

Propositions 1, 4, 7, 8, 9 as mathematics. The colour and structure-tensor algebra in the code matches §4.2. The
scalar is monotone along the January palettes. Conditional independence of the two evidences given "mine". The
additive form of Λ over the evidence plane. The object rule. The plug-in context against the refitted one (the
instability the lab found is the same phenomenon as §1: a component free to redefine itself). Every reported number.
And the report's candour about what was measured and not adopted, which made this review possible.

## 13. In order, what I would ask for in round 2

1. The degenerate mode removed in the model, with the proof of when a = 1 is repelling, and the count of frames per mode (§1).
2. One background law fitted inside the mixture on the mixture's population, with an estimated tail shape or a
   second background component; the own-peaks calibration table band by band; the reliability table again (§2).
3. A thermal image-formation model that states what is assumed of the display map, a statistic built for it, and a
   grey-rendering test not made from the scalar (§3).
4. The ring likelihood ratio written and used; the cap derived or removed (§4.2).
5. Class signatures as alternatives in the mixture: at least the dome and the dot-with-shadow (§4.4), zero-inflated
   thermal evidence (§5.1).
6. Scale and layout in mine-size units (§6).
7. The three error counts along the threshold reported as the result, the equal-cost point marked (§7).
