## 1. What the referees found, and what changed

The round-1 report contained errors of fact and of reasoning that four referees documented; the rebuttal
(`reports/RESPONSE_1.md`) conceded them and made twelve commitments (C1–C12). All twelve were built and measured;
§7 gives each measurement and each decision. The claims withdrawn, in one place:

1. *The fit could fail silently.* In five frames (f0164, f0191, f0192, f0195, f0196) the mixture ended at a = 1,
   every candidate had the same posterior and the operator answered nothing (M §1, E §1). Recall was 0.73 in frames
   with 1–3 boxes. The mixture is rebuilt (§4.7); the fixed point is gone (Proposition 8).
2. *A flat thermal image produced scores of 4.6 × 10⁶* (E §4). A list whose tail is tied now certifies nothing (§4.5).
3. *"k₀ = 25 is derived"* is withdrawn; the constant is gone (§4.5).
4. *"The reliability table shows that the model produces the answer"* is withdrawn (M §2.5): the background
   evidences were not Exp(1) on the fitted population, and the table showed opposite errors cancelling. §4.6 makes
   the law hold by construction on that population; §6.3 measures what remains.
5. *The grey-rendering stress test tested nothing* (M §3.1). §6.4 uses four re-renderings of the thermal frames built
   without our scalar. "Rendering does not matter" is false for our statistic.
6. *The answers on the afternoon "hole" had no visible evidence* (M §5.2): we had described a rim the model had
   not found.
7. *Proposition 1 was overstated as a guarantee about May* (S §2.3); see §4.1.
8. *"Out of reach"* for the small mines and "mines without a box" was asserted, not shown (E §2, §3; P §1.3). §8
   now accounts every error against the physical mines of the field.
9. *The spatial context pointed the wrong way* (M §6.2, S §2.1, P §1.2). Replaced by the spacing law (§4.9).
10. *"The thermal image shows nothing for 81% of noon AP metal mines"* described our statistic, not the image
    (S §2.2, P §1.1, E §2): the cold disc is plain to the eye. We built four remedies (§7, C3); none is adopted,
    and the error stands as unfinished work with its evidence (§8, §11).

Smaller corrections, all accepted (`reports/RESPONSE_1.md` §1): three renderings of the palette in January, not
two; the nearest neighbour of a box is "never less than 1.4 AT sizes" at the first percentile only (minimum 0.81);
the remark that our frames contradict the published account of January noon is withdrawn; σ_t = 2 px is the
native sample spacing, not a measured blur; up to 4.6 s per frame in the organiser's run; non-circular bodies
carry 58–85 misses, not "about 35" (P §1.1); the morning misses of plastic AT mines are dark discs in shadow,
not only "beige squares" (E §6); the line vote, the object rule and the plug-in context were kept because of
their dev count (E §7).

## 2. The images and the targets

**Sessions.** f0001–f0075 morning, f0076–f0158 noon, f0159–f0217 afternoon; each mixes heights. The frames of a
session show the same mines again and again. Referee P registered the frames of each session to one another from
the boxes and obtained the layout of the physical mines: 24 / 21 / 21 sites; we rebuilt it
(`work/r2/layout/`, 185 of 217 frames registered) and use it **as an instrument of analysis only, never in the
operator**. It shows that a registered frame has 13.5 mine sites in view on average (at most 24) and 8.1 boxes: **842
times a physical mine is in view without a box**. The targets are therefore the boxes, not the mines, and every
count of "answers on no box" below is split with the layout.

**Scale.** The AT box size runs from 7 to 59 px across frames; AP boxes are 0.25–0.7 of the AT size. Height is not
given. The operator covers all radii from 2 to 29 px in every frame.

**The visible image.** Resolution about one pixel. Straw and dormant grass; the morning frames are frosty, with
long blue shadows between sunlit tufts (two phases of very different brightness; the blue chromaticity is bimodal
in all 75 morning frames and in no other, S §2.3). Mines are discs (most), squares and small rectangles, in white,
sand, olive, grey-green; at 15–20 m an AT mine is a disc of 11–15 px with a rim one or two pixels wide and an AP
mine is a dot.

**The thermal image.** A display: a per-frame gain and a palette, in three renderings in January; native
resolution half that of the frame; registered to the visible image within a few pixels (median offset 3.2 px on
strong targets in round 1; 4.1 px against the boxes, `work/r2/tables/th2_shift_oracle.txt`). The body of a mine is
warmer than the frosty ground in the morning (plastic AT: 96% warmer), near crossover at noon (metal bodies read
*cold*, as a surface reflecting the sky), weakly warm in the afternoon. No sign and no magnitude holds across
sessions.

**The targets.** 1,763 boxes: 1,180 AT plastic, 184 AT metal, 276 AP plastic, 123 AP metal; 93 touch the frame
border. Boxes are a few pixels loose.

## 3. The model

*Background.*
- B1. The ground of a frame is a texture whose statistics can be estimated from the frame, because mines cover a
  small part of it.
- B2. The texture is isotropic at the scale of a ring.
- B3. On background, what the two sensors show at a place is independent beyond their marginal laws. (§6.3: the
  joint tail is at or below the product of the margins, except for five candidates in 217 frames.)
- B4. Background objects fall anywhere in the frame.

*Mines.*
- M1 (rim). A mine is bounded by a closed regular rim; across it the visible image changes, as an edge or as a thin
  line, in the direction of the radius.
- M2 (strong for the frame). The rim is among the stronger structures of the frame; how strong is estimated.
- M3 (thermal). The body differs from its surround in apparent temperature, with either sign, by an amount that can
  be nil: a mine may be silent in a sensor.
- M4 (size). Radii between 2 and 29 px; the mines of a frame share a height.
- M5 (pattern). Two mines do not overlap, and mines were laid in a regular pattern: the distance from a mine to the
  nearest other mine, in units of the frame's own spacing, has a narrow law.
- M6 (evidence). Under the background law, the tail probability p of a mine's statistic is small: p ~ Beta(a, 1),
  a < 1 (a Lehmann alternative), when the mine shows.

*What we believed and the data refuted* (rounds 1 and 2): "a mine top is smoother than grass"; "a mine is a
compact colour anomaly" (so are stones and holes); "evidences of several visible cues can be added"; "one rank
separates mines from background in a list of peaks"; "objects, not candidates, should be the unit of the fit"
(§7 C1); "a freer outline will find the squares and the mines cut by the border" (C9); "the ring likelihood ratio
under our own assumptions must beat the ring mean" (C7).
