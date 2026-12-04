### 6.4 Off the dev frames: composites, altered inputs, instruments

Each row is the final operator on a transformed copy of the dev frames, with the paired difference from round 2
on the same frames (`work/r3/final/harness_pairs.py`; its blocks give ± 13.1 where `lab.py` gives ± 12.8).

HARNESS_TABLE

HARNESS_TEXT

**Composites without boxed mines** (every box covered with texture of its own frame;
`work/r3/tables/r3_composites_final5.txt`). 146 answers in 31 of 217 frames, 0.67 per frame (round 2: 149 in 79
frames); by session 1.64 / 0.02 / 0.36; from above 25 m 0.15. Of the 146, 42 are on mines that never had a box
in that frame and are still there, 5 on a covered box, 83 on no mine, 16 in unregistered frames: **0.38 answers
on no mine per mine-free frame**. The morning carries them: an AP mine in view there has a box 13% of the time,
so a "mine-free" morning composite is not mine-free. Prior at half weight 155 answers, at double weight 129.

**Composites with 1–3 boxes kept** (194 frames; 93 AP, 293 AT). 32 / 31 / 99; round 2 28 / 23 / 102: AP
+4 ± 1.7, AT +8 ± 3.7. **Worse in misses, outside two standard errors**: recall with 1 / 2 / 3 boxes kept is
0.75 / 0.83 / 0.87 (round 2: 0.78 / 0.87 / 0.89) and 17 frames get no answer (9).

**The prior on the number of mines is a trade, and the instruments price both sides.** With the Gamma law of
January's sites in the consistent unit (mode 9.7 mines) the operator gives 26 / 20 / 168 on the few-mine
composites and 388 answers on the mine-free ones (`r3_composites_ref3.txt`). With the exponential law: 32 / 31 /
99 and 146. On the transformed sets (`ladder_instr_*.txt`, the step from one prior to the other): camera
rendering AT +27 ± 7.3, answers on no box −23 (sum +7 ± 11.4); rank rendering AT +23 ± 6.8 (sum +3 ± 10.8);
visible image fully covered at the mines, **AT +91 ± 19.5**. A prior with its mode at zero does not invent
mines where there are none, and does not find weak ones where there are some. We chose not to invent; a reader
who is sure that every May frame is over the mines should prefer the Gamma law.

INSTR_TEXT

### 6.5 What the dev-estimated numbers owe to the frames they are tested on

`work/r3/loso.py` estimates all forty numbers of kind E on two sessions and answers the third.

| held-out session | sensors only | final | same, all-frames estimates |
|---|---|---|---|
| morning | 22 / 82 / 57 | 20 / 49 / 67 | 19 / 42 / 64 |
| noon | 64 / 2 / 36 | 51 / 2 / 34 | 50 / 2 / 29 |
| afternoon | 32 / 19 / 30 | 20 / 17 / 50 | 21 / 17 / 49 |
| all | 118 / 103 / 123 | 91 / 68 / 151 (310) | 90 / 61 / 142 (293) |

**The held-out count is higher by 17 ± 8.3** (@138 +12.6 ± 5.6): the dev count of this operator is optimistic
by about that much; round 2's was by 9, with seventeen numbers. LOSO_FAM

Held out against held out (`loso_final5_pairs.txt`; round 2 by a re-run of its script that gives 108 / 76 / 116
where the round-2 report had 103 / 70 / 127, same sum, from a configuration whose cache is gone): **round 3
minus round 2, +10 ± 13.3 at the threshold** (AP −17 ± 9.5, AT −8 ± 4.9, answers on no box +35 ± 13.3); @138
−4.6 ± 11.1. Held out, round 3 finds 25 more boxes and answers 35 more times on no box; ranked at equal answers the two are
indistinguishable. Not covered: the conventions of §5, and that all three sessions are one field in one month.

### 6.6 Sensitivity

The table of §5 gives every row. Beyond two standard errors against the final operator, upward: the censored
share at 50% (+37), one spacing law for all objects (+34), a main group of at least 6 (+5); downward: no pass of
the object law (−21 ± 10.1). Four more rows lower the count by 1.5 to 1.9 standard errors; each says "answer
less", which is §6.2 again. We move none: each is a January number, and choosing among forty-three rows by the
count is the search the rules exclude.
