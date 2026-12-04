"""assemble reports/FINAL_REPORT.md from the parts; python3 work/r2/report/assemble.py  (V7R=... for the last rendering row)"""
import os, re
d = os.path.dirname(os.path.abspath(__file__)); parts = ['part_0_summary.md', 'part_A_model.md', 'part_B_operator.md', 'part_C_constants.md', 'part_D_evidence.md', 'part_E_commitments.md', 'part_F_errors.md']
HT = """| input | AP missed | AT missed | on no box | sum | round-1 operator |
|---|---|---|---|---|---|
| dev frames | 91 | 62 | 138 | 291 | 149 / 128 / 45 (322) |
| composites with 1–3 mines (194 frames; 93 AP, 293 AT) | 28 | 23 | 102 | | 33 / 31 / 63 |
| composites without boxed mines | – | – | 149 | | 81 |
| thermal as grey = arc length along the palette | 98 | 81 | 128 | 307 | 152 / 144 / 45 (341) |
| the same, polarity inverted | 98 | 81 | 128 | 307 | 152 / 144 / 45 |
| thermal as grey = normal scores | 98 | 117 | 117 | 332 | 157 / 204 / 43 (404) |
| thermal as grey = ranks | 102 | 188 | 111 | 401 | 153 / 250 / 32 (435) |
| thermal saturated over 30% of the frame | 105 | 189 | 102 | 396 | 158 / 258 / 25 (441) |
| thermal quantised to 16 levels | 91 | 57 | 150 | 298 | 151 / 125 / 47 (323) |
| thermal constant | 103 | 226 | 97 | 426 | 392 / 1,276 / 3,154 |
| visible: contrast halved | 104 | 67 | 136 | 307 | (323) |
| visible: gamma 0.6 | 116 | 67 | 127 | 310 | (334) |
| visible: Gaussian blur of 1 px | 109 | 66 | 139 | 314 | (369) |
| visible: logarithm log(1 + I/16) | 131 | 66 | 140 | 337 | (348) |
| visible: channels permuted, mean moved to green, contrast ×0.9 | 106 | 71 | 192 | 369 | (353) |
| visible: JPEG quality 40 | 149 | 117 | 128 | 394 | (426) |"""
HX = """- **Few mines** (boxes covered with texture of the same frame until 1–3 remain). Recall with 1 / 2 / 3 boxes
  kept: 0.78 / 0.87 / 0.89 (round 1: 0.77 / 0.83 / 0.86); 9 frames without an answer (16). Of the 102 answers on
  no box, 45 are on physical mines that never had a box in that frame and are still in the composite, 57 on no
  mine (round 1: 26 and 37; `work/r2/pipe/composites_split.py`).
- **No boxed mine.** 149 answers in 79 of 217 frames: 48 on physical mines without a box, 101 on no mine (round 1:
  21 and 60): about 0.5 false answers per mine-free frame, against 0.35 per registered dev frame. **This test got
  worse with C1**, and with the correction of the prior's unit in particular (107 answers before it). Our rule said
  "without worsening the tests of C2"; we kept the correction because it is one, and state the price.
- **Renderings of the thermal image.** Polarity changes nothing (exactly). A grey image proportional to the
  position along the palette costs 19 AT mines, normal scores 55, ranks 126, and saturation over 30% of the frame
  127: the thermal statistic depends on the rendering, as M showed; over the four renderings the AT misses range
  from 62 to 188 (round 1: 128 to 250). Quantisation to 16 levels is harmless.
- **Constant thermal image.** 103 / 226 / 97: the lists of thermal peaks are tied and certify nothing (§4.5);
  round 1 produced 3,154 answers on no box.
- **Visible image.** Halving the contrast costs 16 (round 1: 1), gamma 19, a one-pixel blur 23, the logarithm 46,
  the clipped recolouring towards green 78 (54 of them answers on no box), JPEG at quality 40 103. Proposition 1 is
  exact before rounding; the new operator is more exposed to 8-bit rounding and clipping than round 1 in the two
  recolouring rows, and we do not have the cause."""
V7R = os.environ.get('V7R')
rep = {'FINALRUN': 'final_r2', 'CALIBRUN': 'c10_P', 'SENSNAME': 'c10', 'FINALTRIPLE': '91 / 62 / 138', 'HARNESS_TABLE': HT, 'HARNESS_TEXT': HX,
       'SENS_TAILFRAC': '20%: 108/70/107; 40%: 90/57/156', 'SENS_TAILMIN': '25 or 60: no change', 'SENS_TAILKEEP': '50%: 95/64/174; 10%: 107/74/90',
       'SENS_SREF': '1.5: 91/62/144; 3: 103/66/119', 'SENS_PRIOR': 'at half weight 90/58/163, double 97/65/115, a tenth 89/56/190',
       'SENS_CBAR': '2: 98/65/123; 5: 92/58/145', 'SENS_BAND': '0.1: 92/62/138; 1: 88/62/141', 'SENS_LINK': '−1 or −3: no change',
       'SENS_ANCH': '3: 90/62/140; 6: 95/66/134', 'SENS_CV': '0.4: 92/61/144; 0.6: 90/62/131', 'SENS_GROW': 'one pass: 94/70/135',
       'RENDERCOST': '126', 'BLURCOST': '23', 'JPEGCOST': '103',
       'V2RENDER': '136 / 135 / 247 / 198 (it reads the January display exactly as its arc-length rendering and, being a function of the display, can do nothing for a non-linear re-rendering)',
       'V7RENDER': V7R or '130 / 132 / 234 / 180'}
txt = '\n\n'.join(open(os.path.join(d, p)).read().strip() for p in parts) + '\n'
for k in sorted(rep, key=len, reverse=True): txt = txt.replace(k, rep[k])
left = sorted(set(re.findall(r'\b[A-Z0-9_]{6,}\b', txt)) - {'FINAL_REPORT', 'RESPONSE_1', 'PARAMS', 'README', 'HISTORY', 'PROBLEM'})
out = os.path.join(d, '..', '..', '..', 'reports', 'FINAL_REPORT.md'); open(out, 'w').write(txt)
print('words:', len(txt.split()), ' placeholders left:', left)
