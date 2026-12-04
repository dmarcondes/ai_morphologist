## 6. Evidence

All numbers are from the 217 dev frames. Run of the final operator: `work/r2/pipe/final_run.py` →
`work/r2/runs/FINALRUN/`; tables `work/r2/pipe/final_tables.py` → `work/r2/tables/final_FINALRUN.txt`. A result is a
triple **AP missed / AT missed / answers on no box**; "sum" is the equal-cost count, our reading of `PROBLEM.md`.

### 6.1 Result

| | AP missed (of 399) | AT missed (of 1,364) | answers on no box | sum | morning | noon | afternoon |
|---|---|---|---|---|---|---|---|
| round-1 operator | 149 | 128 | 45 | 322 | 23/91/24 | 82/9/7 | 44/28/14 |
| final, sensors only (before the spacing law) | 118 | 107 | 101 | 326 | 21/85/49 | 70/4/23 | 27/18/29 |
| **final operator** | **91** | **62** | **138** | 291 | 21/44/67 | 48/3/18 | 22/15/53 |

Of the 138 answers on no box, the layout places **62 on a physical mine that has no box in that frame** (40 on
mines boxed in at least five other frames of the session), 65 on no mine, 2 are second answers in a box, and 9
are in frames the layout does not register. For the round-1 operator the same split was 22 / 18 / 1 / 4.
No frame is left without an answer (5 in round 1). Time: 5 s per frame in one process (at most 6.7 s on seven
frames; up to 10.4 s with four processes on a loaded machine); memory 0.34 GB (`work/r2/pipe/op_check.py`).

Recall (final operator): AT plastic 0.97, AT metal 0.83 (morning 0.69), AP plastic 0.82, AP metal 0.67. By box
half-size: 0.51 below 4 px (85 boxes), 0.85 at 4–6, 0.89 at 6–8, 0.94 at 8–11, 0.98–1.00 above 11 px. Boxes
touching the border: 0.78 against 0.92.

### 6.2 The triple along the threshold

| log-odds | posterior | AP missed | AT missed | on no box | of which: mine without box / no mine / unregistered / second in box | sum |
|---|---|---|---|---|---|---|
| +3 | 0.95 | 172 | 156 | 20 | 12 / 4 / 3 / 1 | 348 |
| +2 | 0.88 | 157 | 129 | 35 | 20 / 11 / 3 / 1 | 321 |
| +1.5 | 0.82 | 141 | 109 | 50 | 29 / 16 / 4 / 1 | 300 |
| +1 | 0.73 | 130 | 94 | 63 | 35 / 22 / 4 / 2 | 287 |
| +0.5 | 0.62 | 113 | 77 | 92 | 48 / 37 / 5 / 2 | 282 |
| **0** | **0.50** | **91** | **62** | **138** | 62 / 65 / 9 / 2 | **291** |
| −0.5 | 0.38 | 77 | 53 | 212 | 83 / 113 / 14 / 2 | 342 |
| −1 | 0.27 | 60 | 49 | 322 | 94 / 208 / 18 / 2 | 431 |

The equal-cost count is lowest at +0.5 (282); the model's threshold is 9 above it. (i) At the number of answers
on no box of round 1 (45–50) the operator misses 141 / 109 where round 1 missed 149 / 128: at a strict threshold
the gain of round 2 is small; it lies further along the curve. (ii) Counted against physical mines, the "no mine"
column is the count of false answers: 65 at the model's threshold, 0.3 per frame.

### 6.3 Are the probabilistic claims true?

**The posterior against physical mines** (objects of the 185 registered frames; a "mine" is a boxed target or a
site of the layout without a box in that frame):

| posterior | objects | mean posterior | boxed target | mine without box | no mine | mines in all |
|---|---|---|---|---|---|---|
| 0.05–0.20 | 1,874 | 0.09 | 0.02 | 0.04 | 0.93 | 0.07 |
| 0.20–0.40 | 297 | 0.28 | 0.14 | 0.08 | 0.77 | 0.23 |
| 0.40–0.60 | 140 | 0.50 | 0.34 | 0.22 | 0.44 | 0.56 |
| 0.60–0.80 | 106 | 0.69 | 0.58 | 0.19 | 0.23 | 0.77 |
| 0.80–0.95 | 114 | 0.88 | 0.73 | 0.16 | 0.11 | 0.89 |
| 0.95–0.99 | 119 | 0.98 | 0.97 | 0.01 | 0.02 | 0.98 |
| ≥ 0.99 | 1,335 | 1.00 | 0.99 | 0.01 | 0.00 | 1.00 |

The posterior is the probability of a physical mine to within a few points in every bin. It is *not* the
probability of a box: between 0.4 and 0.95, one mine in four or five has no box. This table is the outcome of the
correction of §7 (C1 f): with the prior of λ in the wrong unit the middle bins of the sensors-only table read 0.49 → 0.67 and
0.72 → 0.85 (under-confident), and the count against boxes was 16 lower. We take the model's statement and report the cost.
It is a January table, it pools three sessions, and its middle bins hold 100–300 objects: each proportion is
known to ±0.05–0.08.

**The background evidences on the population that is fitted** (`work/r2/pipe/calib3.py`,
`work/r2/tables/calib_CALIBRUN.txt`; candidates that are neither in a box nor on an unboxed site; ratio of the
observed share with v > t to e^{−t}):

| sensor | t = 2 | 4 | 6 | 8 | share with v = 0 |
|---|---|---|---|---|---|
| visible | 0.87 | 0.59 | 0.41 | 0.29 | 0.39 |
| thermal | 0.88 | 0.69 | 0.38 | 0.18 | 0.35 |

At t = 2 the ratio is the share of non-mines among the candidates above s_ref, as Proposition 7 says. Beyond, it
falls: the evidence of a far background candidate is *understated*, by up to 1.2 nats at 8 nats. Two causes, both
on the conservative side: the predictive tail of §4.5 is wider than a plug-in exponential, and the tail of the
peaks is somewhat lighter than exponential. We measured the second as a pooled Weibull shape (1.11 visible, 1.17
thermal) and built it: the margins then calibrate, and the posterior becomes badly over-confident (posterior 0.70 →
45% mines; 83 / 67 / 311; `work/r2/tables/weibull_c10.txt`), because the candidates beyond 8 nats that are not
mines are compact objects, not draws from the texture. The exponential law stays, with this table as its known
error.

**Independence of the sensors on background.** P(v_V > s, v_Th > t)/(P·P) on non-mine candidates is 0.49–0.89 for
s, t ≤ 4 (weak negative dependence: conservative) and 10 at s = t = 6, on five candidates in 217 frames: compact
non-mine objects strong in both images. We committed to a dependence parameter "kept only if it changes the
calibration tables" (C1 g); with five candidates there is nothing to estimate it from, and it is not built into
the operator. One of the five is the equipment of f0043 that E singled out (F008): **its log-odds was 12.2 in
round 1, is 13.3 after the new mixture and 11.1 after the spacing law**, which can take away at most
ln(1/η) = 2.3 nats. The model has no statement that makes a compact, rimmed, warm object off the field less
certain than a mine; this remains (§11).

**Answers by the sensor that made them** (P's table; boxed target / mine without box / no mine):

| | morning | noon | afternoon |
|---|---|---|---|
| visible alone (v_V ≥ 6, v_Th < 2) | 39 / 7 / 12 | 360 / 5 / 7 | 189 / 11 / 12 |
| thermal alone (v_V < 2, v_Th ≥ 6) | 18 / 8 / 0 | 0 / 0 / 1 | 0 / 0 / 5 |
| both (≥ 4 each) | 399 / 9 / 4 | 198 / 0 / 2 | 145 / 0 / 0 |

P found that an answer made by the thermal image alone was right 76% of the time in the morning and 23%
elsewhere, and asked that the asymmetry come out of the model rather than be imposed. It does in the morning
(26 of 26 on mines). At noon the fit now gives a thermal-alone object almost no chance (q_Th by band 0.33–0.69,
a_Th 0.23). In the afternoon five such answers remain, all on no mine: two on the "hole" of f0160–f0163 (§7, C5), one
warm object off the field in f0197, two in f0213.

**Fitted parameters** (median per session): a_V 0.12 / 0.09 / 0.10; a_Th 0.15 / 0.23 / 0.17; q_V 1.00; q_Th by
band 0.39–0.92, 0.33–0.69, 0.27–0.87; λ 38 / 38 / 29 mine candidates. The frame says the thermal image is worth
least at noon, as crossover predicts.

**The frames the referees named.** f0164, f0191–f0197 (few and small mines; five of them answered nothing in
round 1): boxes / targets answered are 2/1, 2/1, 1/1, 4/4, 5/2, 3/1, 4/4, 4/0, with 9 other answers in the eight
frames. f0194 and f0197 are the two motion-blurred frames (P §1.6); in f0197 nothing boxed is found. We had
committed to build a brightness-extremum evidence for such frames only if, after C1, something remained that it
would find: what remains is 11 mines in five frames, of half-size 3.0–4.7 px, with visible evidence of 4.3–7.1
nats (the strongest of the 800 background candidates of a band is expected at ln 800 = 6.7) and no thermal
evidence for seven of the ten that have a candidate at all. A brightness extremum would be one more reading of the
same dot; not built.

### 6.4 Tests on altered inputs (C2)

Harness: `work/r2/tests/` (`testsets.py`, `run_tests.py`; `work/r2/tables/tests_FINALRUN.md`, round-1 operator in
`tests_delivered.md`). Each row is the whole operator on a transformed copy of the dev frames.

HARNESS_TABLE

HARNESS_TEXT

### 6.5 What the dev-estimated parameters owe to the frames they are tested on

Eleven numbers of the operator are estimated from dev boxes (§5). `work/r2/pipe/loso.py` re-estimates the priors
of a and q and the two spacing laws on two sessions and answers the third with them:

| held-out session | sensors only | with the spacing law | same, all-frames estimates |
|---|---|---|---|
| morning | 22 / 88 / 42 | 20 / 52 / 58 | 21 / 44 / 67 |
| noon | 70 / 4 / 22 | 56 / 3 / 17 | 48 / 3 / 18 |
| afternoon | 27 / 17 / 29 | 27 / 15 / 52 | 22 / 15 / 53 |
| all | 119 / 109 / 93 | 103 / 70 / 127 (300) | 91 / 62 / 138 (291) |

The held-out count is 9 higher: the measured optimism of the dev count from these estimates. The estimates move
between sessions (the prior of a_V has mean 0.068 without the morning and 0.098 without the noon; the missed-mine
spacing law has median ρ 0.82 to 0.91) and the answer is stable to it. Not covered: the conventions of §5, and
the fact that all three sessions are one field in one month.

### 6.6 Sensitivity

`work/r2/pipe/sens.py`, `work/r2/tables/sens_SENSNAME.txt`: 26 changes of one constant each, refitted on all frames.
The final operator has 91 / 62 / 138 (291). Unchanged to within 4: the minimum length of a tail, the link level,
the band pseudo-count, the number of anchors (3 or 6), 2 or 5 candidates per mine in the prior of λ (286, 295).
Those that move it:

| change | triple | sum |
|---|---|---|
| tail = top 20% / 40% of the list | 108/70/107, 90/57/156 | 285, 303 |
| largest 50% / 10% of the tail censored | 95/64/174, 107/74/90 | 333, 271 |
| s_ref = 1.5 / 3 | 91/62/144, 103/66/119 | 297, 288 |
| priors of a, q at a tenth / half / double weight | 89/56/190, 90/58/163, 97/65/115 | 335, 311, 277 |
| prior of λ counted in mines (the unit error) | 111/74/90 | 275 |
| thermal q without the order constraint | 105/68/108 | 281 |
| spacing: regularity cv < 0.4 / 0.6 | 92/61/144, 90/62/131 | 297, 283 |
| spacing: one pass; growth without removal | 94/70/135, 82/58/163 | 299, 303 |
| spacing: one law for all objects | 113/74/138 | 325 |

Most of these move the operating point along the curve of §6.2 rather than the curve. Three rows would lower the
count against boxes (less censoring, heavier priors, the unit error); none was taken: two are conventions we did
not search, the third is an error.
