"""R9 fields check -> work/r3/tables/dome3_results.md (+ dome3_site110.tsv).
(1) the first 5 + 2 columns of cache 'dome' equal those of cache 'base' (rows sorted lexicographically), every frame.
(2) morning metal AT mine, site 110 (work/r3/layout/layout_tools.box_sites): for each boxed view, frame AT body radius
    R = (median sqrt(h w) of the frame's at_* boxes - 4) / 2 (h, w inclusive), k* = argmin_k |r_k - R|; the box's largest
    D = max of the raw concentricity D_k* inside box + 2 px (recomputed with dome3.concentricity); rank = 1 + number of
    entries of the cached list a_k* (local maxima of the frame, at most 400) above it, not counting maxima inside the
    box + 2 px themselves ('> 400' if the box value is below the 400th maximum and the list is full). Also the rank
    among the maxima on no box (> 2 px from every box). found = ref3 at its threshold.
(3) timing of D (aux dome_seconds, during the 3-process build) and alone (3 frames)."""
import os, sys, time
import numpy as np
_HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(_HERE)); sys.path.insert(0, _HERE)
import lab, evalmines
sys.path.insert(0, os.path.join(lab.ROOT, 'work/r3/layout')); import layout_tools as lt
import dome3
OUT = f'{lab.ROOT}/work/r3/tables'; P = lab.params(); radii = P['radii']
C = lab.load_cache('dome'); B = lab.load_cache('base'); TG = lab.targets(); A = lab.load('ref3')
# (1)
def srt(T): T = np.asarray(T, float); return T[np.lexsort(T.T[::-1])]
bad = []; nrows = 0
for f in lab.FIDS:
    a = srt(C['T'][f][:, :7]); b = srt(B['T'][f])
    nrows += len(a)
    if a.shape != b.shape or not np.array_equal(a, b): bad.append((f, a.shape, b.shape, float(np.abs(a - b).max()) if a.shape == b.shape else None))
ncol = {C['T'][f].shape[1] for f in lab.FIDS}
# (2)
def near(y, x, b, tol=2.0): return (y >= b[0] - tol) & (y <= b[2] + tol) & (x >= b[1] - tol) & (x <= b[3] + tol)
rows = []; tim = []
for f in lab.FIDS:
    if lab.session(f) != 'morning': continue
    bs = lt.box_sites(f); js = np.nonzero(bs == 110)[0]
    if not len(js): continue
    b, c = TG[f]; at = np.array([x.startswith('at') for x in c]); sz = np.sqrt((b[:, 2] - b[:, 0] + 1) * (b[:, 3] - b[:, 1] + 1))
    R = (np.median(sz[at]) - 4) / 2; k = int(np.argmin(np.abs(radii - R)))
    rgb = np.load(f'{lab.ROOT}/data/{f}/rgb.npy'); t = time.time(); D = dome3.concentricity(rgb, P); tim.append(time.time() - t)
    r = A[f]; tk = evalmines.count(np.column_stack([r['y'], r['x'], r['L']]), 0.0, b, c)['taken']
    v = C['aux'][f]['dome_lists'][k]; p = C['aux'][f]['dome_pos'][k].astype(float)
    onany = np.zeros(len(v), bool)
    for bb in b: onany |= near(p[:, 0], p[:, 1], bb)
    for j in js:
        bb = b[j].astype(int); y0, x0 = max(bb[0] - 2, 0), max(bb[1] - 2, 0)
        vb = float(D[k, y0:bb[2] + 3, x0:bb[3] + 3].max()); ins = near(p[:, 0], p[:, 1], b[j])
        n_above = int((v[~ins] > vb).sum()); full = len(v) >= P['peak_max'] and vb < v.min()
        rk = '>%d' % len(v) if full else str(1 + n_above)
        rk_nb = 1 + int((v[~onany] > vb).sum())
        rows.append(dict(frame=f, box=j, cls=c[j], size=sz[j], R=R, k=k, r_k=radii[k], D=vb, rank=rk, rank_num=(1e9 if full else 1 + n_above), rank_nobox=('>%d' % (~onany).sum()) if full else str(rk_nb), found=int(tk[j])))
cols = ['frame', 'box', 'cls', 'size', 'R', 'k', 'r_k', 'D', 'rank', 'rank_nobox', 'found']
with open(f'{OUT}/dome3_site110.tsv', 'w') as fh:
    fh.write('\t'.join(cols) + '\n')
    for r in rows: fh.write('\t'.join(('%.3f' % r[q]) if isinstance(r[q], (float, np.floating)) else str(r[q]) for q in cols) + '\n')
def med(L):
    x = np.sort([r['rank_num'] for r in L]); m = np.median(x); return ('>400' if m >= 1e9 else '%.1f' % m)
def cnt(L, n): return sum(r['rank_num'] <= n for r in L)
sec = np.array([C['aux'][f]['dome_seconds'] for f in lab.FIDS])
md = ['# R9 fields: the dome (concentricity) at every radius, cache `dome`', '',
      'Written by `work/r3/stats/dome3_report.py`. Module `work/r3/stats/dome3.py` (`cand` returns (T, names, aux)); built with',
      '`python3 work/r3/lab.py build dome 3 stats="work/r3/stats/dome3.py:cand"`.', '',
      '## Definition', '',
      '- D_k(x) = raw concentricity of referee P at radius r_k = 2 * 1.25^k (k = 0..12): share of the disc\'s variance (three rgb channels summed, rgb',
      '  presmoothed by a Gaussian of 0.7 px) explained by its radial mean profile (rings 1 px wide), noise floor eps = 2 grey levels; values in [0, 1].',
      '  Code copied verbatim from `work/r2/stats/visible2.py` (`concentricity`, `Conv64`), which adapted `reviews/P1_radial.py`; constants are referee P\'s.',
      '- T = delivered candidate table (`M.candidates`: y, x, r, statistic, band, V, Th) + 13 columns: column 7 + k = max of D_k within max(1, round(r_k/3)) px',
      '  of the candidate (square maximum filter, indexed at the candidate). r_k/3 = the reading tolerance of `peak_table` (registration of a few px). names = [V, Th].',
      '- aux[\'dome_lists\'][k] = values of the local maxima of D_k over the frame ((2h+1)^2 window, h = max(2, round(r_k/2))), strongest first, at most 400',
      '  (P[\'peak_max\']); aux[\'dome_pos\'][k] = their (y, x); aux[\'dome_seconds\'] = time of D. No constant was set on error counts.', '',
      '## Check against cache base', '',
      'Columns 0-6 of every frame\'s table equal those of `work/r3/cache/base.pkl` after sorting rows: %s (%d frames, %d rows; widths of dome tables: %s).' % (
          'yes, exactly' if not bad else 'NO, %d frames differ: %s' % (len(bad), bad[:5]), len(lab.FIDS), nrows, sorted(ncol)), '',
      '## Morning metal AT mine, site 110 (morning:10)', '',
      'Per boxed view: frame AT body radius R = (median sqrt(h w) of the frame\'s at_* boxes - 4)/2, k* = radius index nearest to R; box value = max of D_k* in box + 2 px;',
      'rank = 1 + number of the frame\'s list maxima a_k* above it (maxima inside the box itself not counted); rank on no box = same among the maxima > 2 px from every box.',
      'found = ref3 at its threshold. Per view: `work/r3/tables/dome3_site110.tsv`.', '',
      '| views | n | median rank | rank 1 | rank <= 5 | rank <= 10 | median D |', '|---|---|---|---|---|---|---|']
for name, L in [('all boxed views', rows), ('missed by ref3', [r for r in rows if not r['found']]), ('found by ref3', [r for r in rows if r['found']])]:
    if L: md.append('| %s | %d | %s | %d | %d | %d | %.3f |' % (name, len(L), med(L), cnt(L, 1), cnt(L, 5), cnt(L, 10), np.median([r['D'] for r in L])))
md += ['', 'Radius indices used (k*: number of views): ' + ', '.join('%d (r=%.2f): %d' % (k, radii[k], sum(r['k'] == k for r in rows)) for k in sorted({r['k'] for r in rows})), '',
       '| frame | box | size | R | k* | D | rank | rank on no box | found ref3 |', '|---|---|---|---|---|---|---|---|---|']
md += ['| %s | %d | %.1f | %.2f | %d | %.3f | %s | %s | %s |' % (r['frame'], r['box'], r['size'], r['R'], r['k'], r['D'], r['rank'], r['rank_nobox'], 'yes' if r['found'] else 'no') for r in rows]
md += ['', 'Referee P (REVIEW_P_2 section 1): the mine among the frame\'s five strongest maxima in 26 of 31 missed views (his definition: dome at the frame\'s AT scale,',
       'maxima with suppression at R; `reviews/P2_scale_fields.py`). Our window h = max(2, round(r_k/2)) is narrower than his, so our lists are denser (more maxima above a given value); his radius is an integer round(rho), ours the grid radius r_k*.', '',
       '## Timing', '', 'D (13 radii, all pixels): during the build (3 processes in parallel) median %.2f s per frame, mean %.2f, max %.2f; alone in one process (this script, %d frames): median %.2f s.' % (
           np.median(sec), sec.mean(), sec.max(), len(tim), np.median(tim)), '']
open(f'{OUT}/dome3_results.md', 'w').write('\n'.join(md) + '\n'); print('\n'.join(md))
