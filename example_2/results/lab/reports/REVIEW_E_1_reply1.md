# Reviewer E: reply to the response of round 1

Reply to `reports/RESPONSE_1.md`, finding by finding (numbering of `reports/REVIEW_E_1.md`). I have now read the
other three reviews. One check is new: I regenerated referee P's session layouts with P's own scripts, unchanged
(they had to be re-run because their outputs in `/tmp` were gone), and tested P's claim that the response uses
against my finding 3 (`reviews/E1r_layout_check.py`, `reviews/E1r_layout_check.md`; sheets
`/tmp/revE_r/site16.png`, `site5.png`, which the script regenerates).

## Finding 1: the mixture collapses in frames with few mines. **Accepted; one point on C1(c).**

The response confirms the fact on its own run, and M (§1) proves the mechanism: (a = 1, π = 1/20) is a fixed point
of the lab's EM in every frame. C1 removes its cause, and C2 adds the few-mine composites I asked for. I accept
that a prior on a_k estimated across frames is kept as the fallback only.

Two things for round 2:

- **The prior of C1(c), "a frame shows at most about 21 mines", is contradicted by the layouts.** P's session
  layouts have 24 morning, 21 noon and 21 afternoon mine sites. 55 dev frames have more than 16 sites in view, and
  20 frames, all morning, more than 21 (f0038 and f0045–f0048 show all 24) (`reviews/E1r_layout_check.md`, last
  section). 21 is the number of *types*, not of mines in view. My finding 5 already showed that "one of each type"
  fails on the boxes alone (f0048: 11 AT plastic boxes for 10 plastic AT types). The prior should be soft and its
  scale read from the layouts, which are a measurement of the field, not a January habit of the annotators.
- **The dev count cannot judge this fix; the composites must.** M shows that starting EM at π = 0.01 already
  avoids every degenerate frame on dev (149 / 124 / 45). Any of the C1 variants will therefore look equally good
  on the 217 frames. Please report, for each C1 variant, the mode reached in each frame of f0164 and f0191–f0197,
  and the recall and answers on no box on the 1–3-mine composites. Adopt on those numbers, not on the dev triple
  alone.

## Finding 2: 124 clearly visible misses, several groups without a cause. **Accepted.**

The response accepts the four groups (§0.10, §1 rows §6.2 a and c, C11 last item) and assigns each a remedy: C3
for the cold discs of noon AT and AP metal and morning AP plastic, and C9 for afternoon AP metal. The per-object
catalogue of C11 is what I asked for. What I will check in round 2: each group reported by physical object, with
its evidence before and after the remedy.

## Finding 3: false answers. **My count is withdrawn; two points stand.**

**The response is right, and so is P.** I regenerated P's layouts from P's scripts: 185 of 217 frames register,
with a median box residual of 1.71 px, as P reports. 22 of the 41 false answers in registered frames lie within
0.5 AT sizes of a mine site that has no box in that frame (morning 16 of 22, noon 3 of 7, afternoon 3 of 12).
Chance does not explain this: random points at least 20 px from any box satisfy the same rule for about 0.2 of
the 41 (`reviews/E1r_layout_check.md`). I looked at both sheets:

- **Site 5** (f0066–f0070) is an AT plastic mine, boxed as `at_plastic` in all 44 of its boxes elsewhere (I
  looked at six of them, across heights). It is unboxed in four of the five frames and answered in each, 0.9–2.4
  px from its predicted place. On my 48 px tiles I called these answers "a dark hole with a hot blob". That was
  wrong.
- **Site 16**, the dark-green ringed disc of f0006 / f0071 / f0072, is a metal AP mine. Its answers lie 2–8 px
  (0.05–0.20 AT sizes) from its predicted place, where the frame's residuals are 1.5–3.5 px, and its boxed view in
  f0016 shows the same compact hot body. It is not a ground marker. One precision on "boxed in 4 of the 49 frames
  that show it": three of the four boxes (f0001, f0002, f0073) are of the mine cut by the frame border. Where it
  lies at least half an AT size inside the frame, it is boxed in 1 of 49 frames (f0016). So the annotators almost
  never boxed it, which supports P's reading that boxing behaves like a detection threshold.

So my "about 4, not 14" is withdrawn, and the true figure is larger than the lab's 14. Against my categories, the
22 are: all 6 registered answers I called ambiguous; F001, F020 and F022, which I called confident; 6 of my 11
"holes" (F006, F014–F017, F019); 4 of my 12 "thermal mottle, nothing visible" (F005, F013, F029, F030); one of my
three "stones" (F025); and both "small dark dots" (F036, F041). The layout is the better instrument, as the
response says.

What still stands:

- **The highest-scoring false answer is not a mine, and the response does not mention it.** F008 (f0043) and F009
  lie on no site; they are equipment and a warm body at the frame edge, and F008 has L = 12.25 (posterior
  0.999995). Neither C1 nor C11 says what in the model would make a non-field object less certain than a mine. A
  tail component for compact non-mine objects (C1 a) might; please report F008's score after C1.
- **The afternoon hole is off the layout.** F032–F035 (f0160–f0163) lie on no site, consistent with a hole. C11
  commits to this check; it should appear in the round-2 count of "answers on no box and on no mine".

The concession that matters is made: "out of reach" (§6.2 b, §6.3) is withdrawn as asserted.

## Finding 4: flat thermal, β at its floor. **Accepted.**

Adopted outright in C2, with the three degraded-thermal tests. Nothing stands.

## Finding 5: constants. **Accepted.**

All my corrections are in the table of §1: k₀ no longer called derived, σ_t a convention, k₁ = 150 inert, three
renderings, the bands, the weight-cap comment, and the missing constants to be tabulated. C3 replaces the palette
scalar by a per-frame palette position, which also retires the undocumented 160 and 60. C4 replaces the r_b/3
window by registration. Nothing stands, beyond the sites-in-view count under finding 1.

## Finding 6: the offset hypothesis, refuted. **Accepted.**

§1 row §6.2 c places the 41 morning plastic AT misses under (a) as well as (c), and §2.5 quotes my measurement
accurately.

## Finding 7: rules. **Accepted, with one addition and one note.**

- The plug-in context point is conceded, and the step is replaced (C5).
- Mild optimism of the dev count: conceded. The response will report the number of adopt/reject decisions and
  their effect per session. Round 2 has twelve commitments, most adopted on the dev count, so the selection
  pressure grows. I ask for one more column: for each adoption, whether it lowers the equal-cost count in each of
  the three sessions separately. The sessions are the only nearly independent units (their mines were laid
  again, P §2.1), so a change that helps one session and hurts two should be called a dev-specific gain.
- **The literature note is not answered.** The response does not mention it. It needs no change in the operator:
  I recorded it for the organiser (the dataset papers' text was read, including detector results and May
  conditions; disclosed; no copy opened as far as I can see). It stands as recorded.

## Finding 8: reproduction and wording. **Accepted.**

All wording corrections are in §1 of the response.

## Finding 9: smaller points. **Accepted.**

The score scale under collapse goes with C1, and the thermal-sign table with S's signed radial profiles (§1 row
§1 thermal table).
