# A classical operator for surface-laid mines in paired visible and thermal drone frames

*Final report, round 3. Operator: `operators/final/` (`operator.py`, `model.py`; numpy and scipy only). Earlier
rounds: `reports/FINAL_REPORT_round1.md`, `reports/FINAL_REPORT_round2.md`, `reports/HISTORY.md`,
`operators/round1/`, `operators/round2/`. The reviews of round 2 are answered in `reports/RESPONSE_2.md`; §7
reports each of its twelve commitments.*

## 0. Summary

**The operator.** No trained model. In each frame: (1) colours are whitened by the frame's own covariance; (2)
every pixel votes for the orientation of its local edge or line with a weight equal to the surprise of its
contrast in that frame; (3) a visible statistic V measures how far the votes on a ring agree with the ring's
radius, and a thermal statistic Th adds a two-sided disc contrast and the same ring agreement on the thermal
display, both over 13 radii; (4) the thermal image is shifted by the one offset that best aligns it with the
objects the visible image answers; (5) the peaks of both statistics are candidates, and each reading becomes an
evidence, −ln of its tail probability under the law of the frame's own peaks; (6) the candidates are a mixture
of background and mines, fitted per frame with priors estimated across the January frames; (7) overlapping
candidates are one object, whose statistic is given its own law among the frame's objects, and a second mixture
gives the object the probability of being a mine; (8) the answered objects that hang together give the
probability that the mines were laid in a regular pattern, and with that probability the distance of an object
to the nearest of them, in units of their spacing, is one more evidence. The answer is every object with
probability at least ½.

**Result on the 217 January frames** (AP missed / AT missed / answers on no box): **90 / 61 / 142** (round 2:
91 / 62 / 138; sensors alone 116 / 98 / 114). The comparison fixed in advance to decide the count: +2 ± 12.8 at
the threshold, +0.8 ± 10.0 misses at equal answers on no box. **Round 3 did not lower the January count; the two
operators are indistinguishable on it.** Of the 142 answers on no box, 72 are on physical mines that have no box
in that frame.

**What round 3 changed is what the score means and what the operator does off the dev frames.**
- *The score is the probability of a mine at the level of the object*: objects at 0.49 are mines 51% of the
  time and at 0.70, 77% (round 2: 59% and 81%; §6.3). M had shown that round 2 owed its calibration to two errors
  that cancelled; the second is repaired by a law for objects (§4.9), the first no longer reaches the answer.
- *The spacing law is applied as far as a pattern is probable.* The test at the 5% level that we had committed
  to was built and measured; our own instruments showed that it switches the law off when evidence is weak
  (53 ± 16 more errors under a re-rendered thermal image), and it is replaced by the posterior probability of a
  pattern (§4.10, §7 R6).
- *The operator can say that a frame is empty*: 146 answers on composites without boxed mines, in 31 frames
  where round 2 answered in 79. The price: in frames with one to three mines it misses 12 more boxes of 386, three
  high-altitude dev frames get no answer, and where mines show weakly it finds fewer of them (§6.4).
- *Two of our own commitments were built, measured and withdrawn on the evidence of the instruments*: the test,
  and the position of an object at its best visible member (R8), which moved thermal-only objects off their
  place.

**What round 3 did not achieve.** Seven statements about the two statistics were built, each with its evidence
named in advance (model R weights, colour outliers, exclusive warm and cold states, palette position, the dome
at the frame's scale, a lightness extremum for small mines, two-illuminant colours). Four moved the views they
were built for; none is adopted (§7). The misses are where they were: one metal dome in morning shadow, one cold
metal AP mine at noon, plastic AP mines of 2–5 px, mines cut by the border, mines seen from above 25 m (§8). The
person of f0043, the most confident false answer of round 2, is still answered.

**What the instruments say for May** (§6.4, §9). INSTR_SUMMARY

**How far to trust the January count.** With all forty January-estimated numbers taken from two sessions and
applied to the third the count is 91 / 68 / 151: 17 ± 8.3 worse (§6.5). Held out against held out, round 3
answers more than round 2 and ranks the same.

**Rules.** Every constant is in §5 with its kind and origin; none was set by searching the error count. Every
number is produced by a script named in §10. No public copy of the data or of its annotations was sought.
