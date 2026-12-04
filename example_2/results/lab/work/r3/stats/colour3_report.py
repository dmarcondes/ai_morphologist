"""R5: assemble work/r3/tables/colour3_results.md from colour3_runs.tsv, colour3_perframe/, the dev runs c3_<V> (prior
configuration of ref3) and c3q_<V> (priors re-estimated by quick.py), the site rows and the diagnostic tables.
Paired sd: lab.boot / lab.boot_matched (blocks of ten consecutive frames within a session). For stress sets the
comparison is variant - delivered on the same frames (rows of frames not computed are 0 in both)."""
import os, sys, re, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..')); import lab
TB = os.path.join(lab.ROOT, 'work', 'r3', 'tables'); LG = os.path.join(HERE, 'logs')
VARS = ['D', 'A1', 'A2', 'B1', 'B2', 'B3']; SETS = ['green_float', 'green_round', 'green_clip', 'green_both', 'jpeg40', 'lowc']
NAME = dict(D='delivered', A1='A1 rails out of moments', A2='A2 A1 + zero votes near rails', B1='B1 cap at 13-pixel level', B2='B2 cap at 99.9% quantile', B3='B3 robust covariance')
def word(d, sd): return 'indistinguishable' if abs(d) <= 2 * sd else ('fewer, beyond 2 sd' if d < 0 else 'MORE, beyond 2 sd')
rows = {}
for l in open(os.path.join(TB, 'colour3_runs.tsv')).read().splitlines()[1:]:
    c = l.split('\t'); rows[(c[0], c[1], c[2])] = c          # later rows (reruns) overwrite identical earlier ones
for v in VARS:   # dev rows on FIDS[::3] from the saved dev runs
    e = lab.errors(lab.load('c3_%s' % v))[::3].sum(0); rows[('dev', v, '73')] = ['dev', v, '73'] + [str(int(x)) for x in e]
def cell(s, v, n): c = rows.get((s, v, n)); return '%s/%s/%s' % tuple(c[3:6]) if c else 'n/a'
def perframe(s, v):
    p = os.path.join(TB, 'colour3_perframe', '%s_%s.npy' % (s, v)); return np.load(p) if os.path.exists(p) else None
out = []; W = out.append
W('# R5: colour coordinates of the visible statistic (commitment R5)\n')
W('Written by `work/r3/stats/colour3_report.py`. Code: `work/r3/stats/colour3.py` (variants), `work/r3/tests/vis_sets.py` (stress sets), '
  '`work/r3/stats/colour3_drive.py` (build + inference + row of `colour3_runs.tsv`), `colour3_quick.py` (quick.py unchanged, lab.run limited to 3 processes), '
  '`colour3_saturation.py` (iii, after referee E `reviews/E2r_saturated.py` and referee M `reviews/m2_saturation.py`), `colour3_deviation.py`; '
  'pipelines `colour3_pipeline.sh`, `colour3_pipeline2.sh`, `colour3_post_dev.sh`. The vis_green map and its decomposition are those of referee M '
  '(`reviews/m2_recolour_run.py`, variants B/C/D/A) and referee E (`reviews/E2_green_run.py`).\n')
W('## Definitions\n')
W('Every variant differs from `M.candidates` only in the colour coordinates fed to `orientation_field` and `line_field` (A2 also in the vote weights). '
  "'Th' is taken from `M.statistics`; V is rebuilt by a copy of the lines of `M.statistics` (orders 'sum'). Copy check (`colour3_copycheck.txt`):\n")
W('```\n' + open(os.path.join(TB, 'colour3_copycheck.txt')).read() + '```')
W('On all 217 dev frames the copy\'s delivered tables (variant D) equal those of cache `base` as sets of rows (only the row order of the stored table differs; '
  'the inference sorts them) and reproduce run ref3 exactly (93 / 64 / 141, differences 0 +- 0 below).\n')
W('- **A1**: pixels with a channel exactly 0 or 255 *in the array the function receives* are left out of the mean and covariance (delivered subsample `X[::9]`).')
W('- **A2**: A1, and w = 0 in both orders for every pixel with such a pixel within 2 px (5x5 square: Chebyshev distance <= 2, the support of the sigma_v = 1 derivative, as in referee M\'s `m2_saturation.py`).')
W('- **B1**: delivered whitening, then Y rescaled to norm min(|Y|, L), L = 14th largest |Y| of the frame: 13 pixels exceed it = pixels of the disc of radius 2 px (smallest radius of the grid).')
W('- **B2**: as B1 with L = 99.9% quantile of |Y| (a convention: 328 pixels of the frame exceed it).')
W('- **B3**: robust covariance: from the delivered mean/covariance of `X[::9]`, 3 times keep the subsample pixels with Mahalanobis distance below its 99% quantile and recompute; whiten with the result; no cap.')
W('- Stress sets (`vis_sets.py`): green_float (vis_green map in float64), green_round (rounded, not clipped), green_clip (clipped, not rounded), green_both (= r2 vis_green, asserted bitwise), jpeg40 (= r2 vis_jpeg), lowc (= r2 vis_lowc). Thermal image, boxes unchanged.')
W('- Inference: prior configuration of the reference run (`work/r3/cache/cfg_ref3.pkl`, `lab.run(cache_dict, cfg)`), threshold 0; counts AP missed / AT missed / answers on no box against the set\'s boxes (`lab.errors_set`).\n')
W('## (iii) Saturation in the frames as given (`colour3_saturation.txt`)\n')
W('```\n' + open(os.path.join(TB, 'colour3_saturation.txt')).read() + '```')
W('Referee E\'s 598/626 morning boxes is reproduced. A2 silences 14.7% of the votes of a morning frame on average (saturated pixels dilated by 2 px).\n')
# ------------------------------------------------------------------ dev
W('## (i) Dev frames\n')
W('Triple (AP missed / AT missed / answers on no box), per session; difference from ref3 with paired block-bootstrap sd (equal-cost sum at the threshold, and misses at 138 answers on no box).\n')
for kind, pre, lab_ in [('prior configuration of ref3 (cfg_ref3.pkl)', 'c3', 'c3'), ('priors re-estimated (quick.py, reference flags)', 'c3q', 'c3q')]:
    W('### %s\n' % kind)
    W('| variant | final | morning | noon | afternoon | morning AT missed | sensors only | sum diff +- sd | by session (m / n / a) | misses at 138: diff +- sd | reading (threshold; at 138) |')
    W('|---|---|---|---|---|---|---|---|---|---|---|')
    R0 = lab.load('ref3'); E0 = lab.errors(R0)
    for v in VARS:
        R = lab.load('%s_%s' % (pre, v)); E = lab.errors(R); Es = lab.errors(R, 'L_sensor'); b = lab.boot(E0, E); m = lab.boot_matched(R0, R)
        ses = [E[lab.SIDX == s].sum(0) for s in range(3)]
        W('| %s | %s | %s | %s | %s | %d | %s | %+d +- %.1f | %s | %+.1f +- %.1f | %s; %s |' % (NAME[v], lab.triple(E), *['%d/%d/%d' % tuple(x) for x in ses], ses[0][1], lab.triple(Es), b['D'][0], b['sd'][0],
          ' / '.join('%+d +- %.1f' % (b['by_session'][i], b['sd_session'][i]) for i in range(3)), m['D'], m['sd'], word(b['D'][0], b['sd'][0]), word(m['D'], m['sd'])))
        W('|  | AP %+d +- %.1f, AT %+d +- %.1f, no box %+d +- %.1f |  |  |  |  |  |  |  |  |  |' % (b['D'][1], b['sd'][1], b['D'][2], b['sd'][2], b['D'][3], b['sd'][3]))
    W('')
W('### Sites 110 (morning:10 metal AT), 106 (morning:6 plastic AT), 112 (morning:12 plastic AP) (`sitecurves.py`)\n')
W('| run | site | label | class | boxed views | missed views | med v state0 (visible) | med v state1 (thermal) | med L sensor | med L final |')
W('|---|---|---|---|---|---|---|---|---|---|')
for run in ['ref3'] + ['c3_%s' % v for v in VARS] + ['c3q_%s' % v for v in VARS]:
    fn = os.path.join(TB, 'colour3_sites_%s.txt' % run)
    for l in open(fn).read().splitlines()[1:]:
        W('| %s | %s |' % (run, ' | '.join(l.split('\t'))))
W('')
# ------------------------------------------------------------------ stress
W('## (ii) Stress sets\n')
W('AP missed / AT missed / answers on no box at threshold 0, configuration of ref3. The dev column is the same run (c3_<V>) on the same frames.\n')
W('### All 217 frames (delivered, A1, B1, B2)\n')
W('| variant | dev | ' + ' | '.join(SETS) + ' |'); W('|---' * (len(SETS) + 2) + '|')
for v in ['D', 'A1', 'B1', 'B2']: W('| %s | %s | ' % (NAME[v], cell('dev', v, '217')) + ' | '.join(cell(s, v, '217') for s in SETS) + ' |')
W('\n### Every third frame (FIDS[::3], 73 frames), all six\n')
W('| variant | dev | ' + ' | '.join(SETS) + ' |'); W('|---' * (len(SETS) + 2) + '|')
for v in VARS: W('| %s | %s | ' % (NAME[v], cell('dev', v, '73')) + ' | '.join(cell(s, v, '73') for s in SETS) + ' |')
W('\nShare of pixels with a channel at 0/255 / outside [0, 255] in the array the operator receives (mean over frames, %):\n')
W('| set | ' + ' | '.join(SETS) + ' |'); W('|---' * (len(SETS) + 1) + '|')
W('| rails / outside | ' + ' | '.join(('%.3f / %.3f' % (100 * float(rows[(s, 'rails', '217')][3]), 100 * float(rows[(s, 'rails', '217')][4]))) if (s, 'rails', '217') in rows else 'n/a' for s in SETS) + ' |')
W('\n### Variant minus delivered, same set and frames, paired block-bootstrap sd: equal-cost sum ; answers on no box ; AT missed\n')
W('| variant | ' + ' | '.join(SETS) + ' |'); W('|---' * (len(SETS) + 1) + '|')
for v in VARS[1:]:
    cells = []
    for s in SETS:
        ED = perframe(s, 'D'); EV = perframe(s, v)
        if ED is None or EV is None: cells.append('n/a'); continue
        if v in ('A2', 'B3'): sel = np.zeros(len(lab.FIDS), bool); sel[::3] = True; ED = ED * sel[:, None]
        b = lab.boot(ED, EV); cells.append('%+d +- %.1f ; %+d +- %.1f ; %+d +- %.1f%s' % (b['D'][0], b['sd'][0], b['D'][3], b['sd'][3], b['D'][2], b['sd'][2], '' if abs(b['D'][0]) <= 2 * b['sd'][0] else (' **(sum beyond 2 sd)**')))
    W('| %s%s | ' % (NAME[v], ' (73 frames)' if v in ('A2', 'B3') else '') + ' | '.join(cells) + ' |')
W('\nDelivered on each set minus delivered on the dev frames (same frames, 217): ' + '; '.join(
    (lambda b: '%s %+d +- %.1f (no box %+d +- %.1f)' % (s, b['D'][0], b['sd'][0], b['D'][3], b['sd'][3]))(lab.boot(lab.errors(lab.load('c3_D')), perframe(s, 'D'))) for s in SETS if perframe(s, 'D') is not None) + '.\n')
if os.path.exists(os.path.join(TB, 'colour3_deviation.txt')):
    W('### Largest whitened deviation per set (`colour3_deviation.txt`)\n'); W('```\n' + open(os.path.join(TB, 'colour3_deviation.txt')).read() + '```')
# ------------------------------------------------------------------ timing
W('## Timing\n')
tl = []
for fn in sorted(os.listdir(LG)):
    if fn.startswith('colour3_') and fn.endswith('.log'):
        for l in open(os.path.join(LG, fn)):
            if 'built in' in l or ' wall ' in l: tl.append('%s: %s' % (fn[8:-4], l.strip()))
W('Each build computes M.statistics once per frame (delivered V and Th) and the V field of each further variant (A2, B3 on every third frame for stress sets), 3 processes, on a shared machine (load 12-38). Inference from a cache: about 1 minute per variant (3 processes).\n')
W('```\n' + '\n'.join(tl) + '\n```\n')
READ = os.path.join(HERE, 'colour3_reading.md')
if os.path.exists(READ): W(open(READ).read())
open(os.path.join(TB, 'colour3_results.md'), 'w').write('\n'.join(out) + '\n'); print('written', len(out), 'lines')
