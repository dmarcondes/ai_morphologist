"""values of the placeholders of the report parts; each comes from the table named beside it"""
import os
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tables')
FILLS = {
    'NOLAW_MATCHED': '−47.9 ± 11.7',                 # sens_final5.txt, row "no spacing law" (sign reversed)
    'LOSO_GATE': '−13 ± 7.5 (@138 −13.1 ± 4.3)',     # loso_final4_pairs.txt (held out, the gate alone)
    'LOSO_COST': '+17 ± 8.3',                        # loso_final5.txt
    'GATE_PMEAN': '0.64', 'GATE_PRAND': '0.21',      # gate_tests_final3__final5.txt
    'GATE_ADM': '69 boxed mines, 23 mines without a box and 31 non-mines', 'GATE_REM': '6, 3 and 23',
    'LEVELSET_BORDER': '15 of the 19 missed border boxes (on 72 of the 74 found ones)',   # levelset_check_final_r3.txt
    'HARNESS_TABLE': open(os.path.join(T, 'harness_table_final_r3.md')).read().strip(),  # work/r3/final/harness_table.py
    # loso_parts_final5.txt
    'LOSO_FAM': 'One family at a time replaced by its two-session estimate (`work/r3/final/loso_parts.py` → `loso_parts_final5.txt`): '
                'spacing laws +9 ± 4.3; candidate priors and c 0 ± 5.1; mean number of mines −1 ± 0.9; tail shapes −4 ± 4.3; object priors '
                '−6 ± 3.7. Only the spacing laws, eighteen numbers with the law of the pattern, lose on their own, and the parts do not add up to the whole. '
                'Priors at half or a quarter of their weight give 314 and 318 held out: weaker priors do not transfer better. Without tail shapes: 304 '
                'held out (284 in sample).',
    # harness_pairs_final_r3.txt (set minus dev; against round 2), work/r2/runs/final_r3/therm_q16_frames.tsv, q16_check_r3_visible.txt
    'HARNESS_TEXT': '''- **Rendering of the thermal image.** A grey image proportional to the position along the palette costs 18 ± 7 AT mines
  (+7 ± 11 on the sum); inverting its polarity changes two answers, through the 8-bit rounding of the test. Normal scores
  cost 76 AT mines, 256 equal-frequency ranks 152, saturation over 30% of the frame 166, a constant thermal image 187,
  and a camera's own plateau equalisation (S) 86 to 156: **the thermal statistic depends on the rendering** (M), and
  round 3 did not change that. Against round 2 the sums are inside two standard errors, but the split moved: on the
  five most degraded renderings round 3 misses 20 to 38 more AT mines (each beyond two standard errors) and makes 6
  to 18 fewer answers on no box: the prior with its mode at zero, priced below.
- **Thermal quantised to 16 levels**: **226 answers on no box** (round 2: 150; +76 ± 43). Sixty-one of them are in three
  frames from above 40 m (f0193, f0195, f0196; round 2: 15): the plateaus of the quantised display make compact thermal
  dots, and an object that only the thermal image shows now pays 2.9 nats for visible silence where it paid 6.4.
- **Visible image.** Contrast halved +8 ± 10; gamma +19 ± 14; blur of one pixel +45 ± 15; logarithm +60 ± 15; recoloured
  and clipped +44 ± 11; JPEG at quality 40 +97 ± 24 (64 AT mines). Against round 2 every row is inside two standard
  errors on the sum; AP misses fall in every row (by 6 to 26) and answers on no box rise under gamma and the
  logarithm (+38 ± 8, +40 ± 12).''',
    # instr_final_r3_cover.md, instr_final_r2_cover.md, harness_pairs_final_r3.txt, ladder_instr_cover_100.txt
    'COVER_AP0': '0.75', 'COVER_AP25': '0.44', 'COVER_AT0': '0.96', 'COVER_AT25': '0.93',
    'CAM_COST': '156',                               # harness_pairs_final_r3.txt, cam_40_0 minus dev, AT
    'JPEG_ROW': '128 / 125 / 137',                   # tests_final_r3.md
    'IMPL_HALF': '12',                               # instr_final_r3_implants.md
}

FILLS.update({
    # instr_final_r3_implants.md, instr_final_r2_implants.md, instr_final_r3_qpred_implants.md, sens_final5.txt
    'INSTR_TEXT': """**Implants** (R1 b; `work/r3/tables/instr_final_r3_implants.md`; 73 frames, 292 discs per cell, placed at random among the
frame's real mines; contrast c in standard deviations of the local clutter; share of discs answered).

| disc | c = 4 | 8 | 16 | 32 | −8 | −16 | half found at |
|---|---|---|---|---|---|---|---|
| thermal, AT size | 0.01 | 0.25 | 0.66 | 0.77 | 0.22 | 0.66 | 12.2 (cold 12.4) |
| the same, round 2 | 0.01 | 0.18 | 0.63 | 0.76 | 0.15 | 0.58 | 13.1 (cold 14.1) |
| the same, flat predictive prior of q_V (M) | 0.02 | 0.37 | 0.72 | 0.83 | 0.33 | 0.75 | 10.3 (cold 10.6) |
| thermal, AP size | | 0.01 | 0.14 | 0.24 | | | above 32 |
| visible, AT size | 0.00 | 0.19 | 0.74 | | | | 11.8 (morning 7.6) |

A mine that only the thermal image shows is answered at half rate at 12 clutter standard deviations, and at AP
size hardly at all. The fitted q_V falls from 0.95 to 0.76 as the discs grow strong. M's predictive form of the prior of q_V (visible silence then
costs 1.6 nats) finds the discs at 10 standard deviations, and on the same 73 frames makes 76 answers on no box
where the operator makes 43; on the dev frames it gives 80 / 49 / 248 (+84 ± 17.7). Both forms are measured, as
M asked: January can price the second and cannot say what share of May's mines would need it.

**Partial cover** (P; `instr_final_r3_cover.md`; a fraction p of each box replaced by strips of the frame's own
texture, 73 frames). AP recall 0.75, 0.44, 0.28, 0.23, 0.23 and AT recall 0.96, 0.93, 0.83, 0.70, 0.61 at
p = 0, 25, 50, 75, 100% (round 2: AP 0.73, 0.44, 0.28, 0.21, 0.27; AT 0.96, 0.92, 0.83, 0.72, 0.67). Round 2's
"V degrades in proportion and not by a cliff" is true of AT mines; an AP mine loses two fifths of its recall
with the first quarter covered. With the box fully covered round 3 is worse than round 2 (+27 ± 9.6; AT
+24 ± 9.7). The ladder on that set (217 frames, `ladder_instr_cover_100.txt`) puts AT +91 ± 19.5 on the
exponential prior and AT +14 ± 4.7 on the registration, which then aligns the thermal image to visible answers
that are clutter; the probability of a pattern gives back 30 ± 12.1 and the founder's position 22 ± 6.0.

**Camera rendering** (S; rows of the table). Morning AT misses go from 42 to 124–190; noon and afternoon lose
almost nothing (AT 2–3 and 21–25 against 2 and 17): the warm plastic bodies of the frosty morning are the hot
tail that an equalised display compresses.""",
    'INSTR_SUMMARY': """A thermal image re-rendered by a camera's own plateau equalisation costs 86 to 156 AT mines of 1,364, nearly all in the
frosty morning; JPEG at quality 40 on the visible image costs 97 ± 24 errors. A mine that only the thermal image shows
is answered at half rate at 12 standard deviations of the clutter. With a quarter of each box covered AP recall falls
from 0.75 to 0.44 and AT recall from 0.96 to 0.93. A thermal display quantised to 16 levels produces 226 answers on no
box. Where round 3 and round 2 differ off the dev frames, round 3 answers less: it invents fewer mines in empty frames
and finds fewer weak ones.""",
})
