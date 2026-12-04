# Review M, round 1 — reply to the rebuttal (`reports/RESPONSE_1.md`)

I have now read the rebuttal and the reviews of E, P and S. Section numbers are those of `REVIEW_M_1.md`; C-numbers
are the director's commitments. Counts are *AP missed / AT missed / false answers*.

**First, two faults of my own review.**

1. §8 went out with an unfilled placeholder: the whitening runs had not finished. They have now, and **they
   refute the concern I raised there** (table in §8 below). The director was right to answer the argument only.
2. §3.3 (ii) ended with "the noon thermal texture, not the scalar, is what drowns [the cold noon metal AP mines]".
   I had tested the scalar only, in the lab's geometry. S §2.2 shows the cause is the geometry and the two-sided
   reading. My own check agrees in direction (`reviews/m_reply_cold.py`: coldest value within 3 px of the box
   centre against the frame's field of the same quantity, lab scalar): among the 33 missed noon metal AP mines, the
   disc of 2r against 2.6–4r is on the cold side at p < 0.01 for 24% and at p < 0.05 for 58%, against 6% and 21% in
   the operator's geometry (median p 0.027 against 0.20). My null is stricter than S's, hence 24% where S has 45%.
   The sentence is withdrawn; §0.10 of the rebuttal is the right statement.

## Finding by finding

| my finding | the answer | my position |
|---|---|---|
| §1 degenerate fixed point | conceded (§0.1); C1 c, d | **accepted** |
| §2.1 premise of Prop. 6; k₀ | withdrawn by the lab (§0.3); C1 a | **accepted**; one point stands (unit of the mixture, below) |
| §2.2–2.4 anchor, population, tail | conceded; C1 a | **accepted**, with two cautions on C1 a (below) |
| §2.5 reliability table | withdrawn by the lab (§0.4) | **accepted** |
| §3.1 Prop. 2's premise | cause contested (2.1), conclusion conceded | **I accept the correction** (below) |
| §3.2 renderings; grey test | conceded (§0.5); C2, C3 | **accepted**, one caution on the per-frame palette |
| §3.3 sum against max; cold end | — | already withdrawn by me; (ii) corrected above |
| §4.1 where the misses are lost | not contested | — |
| §4.2–4.3 V not derived; circularity | C7 | **accepted** |
| §4.4 class signatures | four of five built (C3, C8, C9); dot-with-shadow declined | **accepted**, including the refusal |
| §5.1 Exp(a) does not fit | conceded; C1 b | **accepted**; see identifiability below |
| §5.2 the hole | conceded (§0.6) | **accepted** |
| §6.1 scale | C6, measured first | **accepted** |
| §6.2 layout | conceded (§0.9); C5 | **accepted**, two cautions (below) |
| §7 threshold and loss | (i), (ii) agreed; (iii) "the text will say so" | (i), (ii) **accepted**; (iii) **stands** |
| §8 whitening | principle contested (2.3); C10 | **I withdraw the cost claim on my own numbers** |
| §9 constants; §11 corrections | all accepted (§1, C12) | **accepted** |
| §10 border, squares, hole | C9, C11 | **accepted** |

## What I accept after contest

**§3.1 (rebuttal 2.1).** I took "plateau histogram equalisation" from the lab's literature file, not from the
frames. S measured the frames (flatness 0.7–0.85, no pile-up at the ends, long hot tail), which excludes a fully
equalised display. It does not prove an affine one (a plateau-limited equalisation lies in between, and nothing in
a single display separates G_f from the scene's own histogram), but the director does not claim it does: the model
says "affine within a frame", and the four renderings of C2 are the guard. That is the right structure. The
conclusion I drew, which is conceded, rested on the scalar and not on the camera.

**§4.4, the dot with a shadow, and my aside in §5.2 on the crescent's direction.** Both were read by eye on tiles;
S measured them (shadow agreement on AP mines 0.29–0.39 against 0.25 by chance; the common hot side is mostly the
registration offset). I accept the measurements and the refusals in 2.6 and §4.

**§8, absolute mine colours.** Accepted as declined: it would be a January catalogue.

## §8 with its numbers: the full whitening is worth what the lab says

`reviews/m_whiten.py`, all 217 frames, `whiten()` replaced and nothing else (log `/tmp/revM/whiten_resume.log`):

| colour coordinates | AP missed | AT missed | false answers |
|---|---|---|---|
| full whitening (delivered) | 149 | 128 | 45 |
| per-channel centring and scaling of R, G, B | 222 | 209 | 38 |
| raw RGB | 222 | 211 | 41 |
| first two principal components only | 191 | 170 | 42 |
| first component only | 222 | 216 | 43 |
| full whitening, each channel weighted by its signal share | 147 | 125 | 45 |

The third principal direction holds 0.1–0.5% of the colour variance and is worth 42 AP and 42 AT mines; the full
matrix is worth 73 AP and 81 AT over per-channel gains. By the second-difference estimator its pixel-noise share
is 0.1–2%, lower than that of the first channel (4–7%): it is not "mostly noise brought to unit variance", and a
noise floor changes nothing (last row). I was wrong about the price. The director's reading (the metric of the
frame's colour clutter; the invariance is a by-product) is the one the data support, and the next report should
give that as the reason for the step, with Prop. 1 as a corollary.

What remains of §8 is one measured fact, a risk and not a present cost: at noon and in the afternoon the second and
third whitened channels carry the JPEG chroma grid (mean squared difference across 8-px block boundaries 2.3–3.2
times that elsewhere; 1.0–1.1 in the first channel and in raw R, G, B). This is the mechanism of the lab's own
"JPEG quality 40" loss (+39 / +66 / −1). These three rows are C10's three runs; the lab may reproduce them from
my script instead of spending a line of work on them.

## What still stands, or needs care in the commitments

**(a) The unit of the mixture (§2.1, §7 iii).** The lab concedes that a mine gives several peaks per band and
statistic (three or more in a third of the boxes) and that a mine seen by both sensors is two candidates with the
same pair of evidences, and answers "the text will say so". C1 keeps the likelihood as a product over candidates.
Then one mine enters the M-steps several times; its secondary peaks, of middling evidence, receive ρ < ½ and
are fitted into the *background* law of the small bands with weight 1 − ρ; and Prop. 8 is still applied to a
maximum. A statement in the text does not repair a likelihood. I ask that C1 state its sampling unit: either
objects (candidates merged across statistics and bands before the fit), or candidates with the within-object
dependence written in. This is the one finding I hold open.

**(b) C1 a and b together are not identifiable from the two evidences alone.** A mine silent in one sensor
(zero-inflation, C1 b) and a compact non-mine strong in one sensor (the second background component, C1 a) have
the same form of law: one evidence in the tail, the other from the null. On the dev frames an object with
u_V < 1 and u_Th ≥ 6 is a target 11% of the time (my table E); nothing in (u_V, u_Th) says which. Left free, the two
components will trade mass, which is the "component free to redefine itself" of the degenerate mode and of the
refitted context. The model must say *before the fit* what separates them: the layout (C5), the size (C6), a
per-band bound on the proportion of each, or a different thermal signature. The rebuttal says this in passing
(§4, first item); it should be part of C1's derivation, with the proof of which parameters the frame identifies.

**(c) The tail shape of C1 a cannot be estimated per frame and band as it stands.** With k ≈ 100 peaks the
estimate of a generalised-Pareto shape ξ has a standard deviation near 0.1. At 12 scale units above the anchor,
ξ = 0 gives 12 nats, ξ = +0.1 gives 7.9, and ξ = −0.1 puts the point beyond the fitted end of the distribution
(infinite evidence). The 11% error of β that the lab accepted becomes unbounded. Pool the shape (one per statistic
and frame, or a stated function of the radius), bound the evidence by what n peaks can certify, and report the
spread of u under resampling of the peaks.

**(d) How many parameters one frame can carry.** After C1 a frame fits roughly 2 (a) + 5 (q) + 4 (π) mine-side
parameters from 1–16 unlabelled mines, plus the background's. E's objection, that the frame cannot supply its own
numbers when it has two mines, is not answered by removing the degenerate mode. The director keeps E's
hierarchical prior as a fallback; the few-mine composites of C2 should decide, and I expect they will call for it.
A prior whose law is estimated on the January frames is "a parameter of an explicit model estimated from the data";
it is not a search.

**(e) The gate of adoption.** For C1 a, c, d the gate is the calibration tables, not the count: good, and
necessary, since correcting the population alone gave 123 / 89 / 122, a higher equal-cost count from a more
correct model. C1 b (zero-inflation) and C1 e (tail dependence) are corrections of the same kind: both misfits are
measured (25% of targets at u_Th = 0; ratio 2.9 at (4,4)). Gated one at a time by the dev count, each can be
rejected because the error it compensated is still there. Judge C1 as one model against its own tables (own-peaks
calibration band by band, reliability, precision of one-sensor answers), and report the count as the outcome.

**(f) C3, the palette fitted in each frame.** In the morning and afternoon frames 98% of the pixels lie in the
cold half of the palette and almost none in the top quarter (`/tmp/revM/palette_fit.txt`); my helper could fit the
hot end only by pooling a session and relaxing the flatness criterion. A free curve fitted in one frame will be
least determined where the mines are. `PROBLEM.md` fixes the palette's order (black, purple, red, yellow, white): a
curve of that family with a few per-frame parameters (black level, gain) is identifiable in a frame; a free
polyline is not. The level-set competitor has no such difficulty, which is one more reason to build it fully.

**(g) C5, the spacing law.** Two points of estimation. A density of d/d₀ from four to ten nearest-neighbour
distances is noise unless its family is stated (hard core plus a one-parameter spread, say). And the anchors are a
thinned sample of the pattern: when few mines are found, nearest-neighbour distances among anchors overestimate
the unit d₀, in the very frames where the layout is to help. Either model the thinning (the retention probability
is the fit's own recall), or take the unit from a quantity that thinning does not move (the smallest spacing; the
mine size of C6). The few-mine composites of C2 are the test.

## Summary

Everything is accepted as answered, with three exceptions: one finding of mine (the cost of whitening) is withdrawn
on my own measurement; one sentence (§3.3 ii) is corrected on S's; and one point stays open, the sampling unit of
the mixture (a). Points (b)–(g) are not disagreements with the commitments. They are the places where, as I read them, C1, C3
and C5 can fail for a mathematical reason before any image is involved, and where I will look first in round 2.
