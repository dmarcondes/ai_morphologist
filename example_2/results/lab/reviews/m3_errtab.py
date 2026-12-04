"""Reviewer M r3: counts over /tmp/revM3/errors.tsv (made by reviews/m3_sheets.py) -> /tmp/revM3/errtab.txt"""
import csv, numpy as np
R = list(csv.DictReader(open('/tmp/revM3/errors.tsv'), delimiter='\t'))
def f(r, k):
    try: return float(r[k])
    except Exception: return np.nan
M = [r for r in R if r['kind'] == 'miss']; F = [r for r in R if r['kind'] != 'miss']; out = []
out.append('misses %d, false answers %d' % (len(M), len(F)))
ls = np.array([f(r, 'L_sensor') for r in M]); lf = np.array([f(r, 'L_final') for r in M]); uv = np.array([f(r, 'max_Uvis_cand_in_box') for r in M]); ut = np.array([f(r, 'max_Uth_cand_in_box') for r in M])
uvo = np.array([f(r, 'U_visible') for r in M]); uto = np.array([f(r, 'U_thermal') for r in M]); hs = np.array([f(r, 'half_size') for r in M]); rr = np.array([f(r, 'obj_r') for r in M])
bd = np.array([r['touches_border'] == 'yes' for r in M]); ses = np.array([r['session'] for r in M]); site = np.array([r['site'] for r in M]); p1 = np.array([f(r, 'p_pattern') for r in M])
out.append('MISSES: answered by the sensors (L_sensor >= 0) and removed by the spacing law: %d  ids %s' % ((ls >= 0).sum(), [r['id'] for r, a in zip(M, ls >= 0) if a]))
out.append('  lowered by the law by more than 0.5 (L_final < L_sensor - 0.5): %d ; raised by more than 0.5 and still missed: %d' % ((lf < ls - 0.5).sum(), (lf > ls + 0.5).sum()))
out.append('  final within 1 nat of threshold: %d ; within 0.5: %d ; no object in box: %d' % ((lf > -1).sum(), (lf > -0.5).sum(), np.isnan(lf).sum()))
out.append('  object visible evidence >= 7 and thermal reading exactly 0: %d ; >= 8: %d ; >= 10: %d' % (((uvo >= 7) & (uto == 0)).sum(), ((uvo >= 8) & (uto == 0)).sum(), ((uvo >= 10) & (uto == 0)).sum()))
out.append('  object thermal reading exactly 0: %d of %d ; by session %s' % ((uto == 0).sum(), len(M), {s: '%d/%d' % (((uto == 0) & (ses == s)).sum(), (ses == s).sum()) for s in ['morning', 'noon', 'afternoon']}))
out.append('  object thermal evidence >= 5: %d (visible < 3 among them: %d)' % ((uto >= 5).sum(), ((uto >= 5) & (uvo < 3)).sum()))
out.append('  touching the border: %d ; frames without a main group (P1 NA): %d' % (bd.sum(), np.isnan(p1).sum()))
for s in ['morning:10', 'morning:12', 'morning:6', 'noon:15', 'noon:1', 'noon:0', 'noon:2']:
    m = site == s
    if m.sum(): out.append('  site %-11s n %2d | half-size median %.1f | object radius median %.1f (radius < 0.6 half-size in %d) | V median %.1f | Th median %.1f, exactly 0 in %d | L_sensor median %.1f' % (s, m.sum(), np.nanmedian(hs[m]), np.nanmedian(rr[m]), (rr[m] < 0.6 * hs[m]).sum(), np.nanmedian(uvo[m]), np.nanmedian(uto[m]), (uto[m] == 0).sum(), np.nanmedian(ls[m])))
code = np.array([int(r['label_code']) for r in F]); fls = np.array([f(r, 'L_sensor') for r in F]); flf = np.array([f(r, 'L_final') for r in F]); fv = np.array([f(r, 'U_visible') for r in F]); ft = np.array([f(r, 'U_thermal') for r in F])
nc = np.array([f(r, 'n_cand_obj') for r in F]); db = np.array([f(r, 'dist_border') for r in F]); fr = np.array([f(r, 'obj_r') if 'obj_r' in r else np.nan for r in F]); fp1 = np.array([f(r, 'p_pattern') for r in F])
for c, nm in ((0, 'on no site'), (1, 'on a mine without box'), (-1, 'unregistered')):
    m = code == c
    out.append('FALSE %-22s n %3d | admitted by the spacing law (L_sensor < 0): %2d | thermal-only (V < 1, Th >= 5): %2d | visible-only (Th = 0): %2d | more than 40 candidates: %d | within 5 px of the border: %d | radius >= 14.9: %d'
               % (nm, m.sum(), (m & (fls < 0)).sum(), (m & (fv < 1) & (ft >= 5)).sum(), (m & (ft == 0)).sum(), (m & (nc > 40)).sum(), (m & (db <= 5)).sum(), (m & (fr >= 14.8)).sum()))
m = code == 0; out.append('  on no site, by P1: NA %d, < 0.5 %d, >= 0.5 %d ; of those admitted by the law, P1 >= 0.9: %d' % ((m & np.isnan(fp1)).sum(), (m & (fp1 < 0.5)).sum(), (m & (fp1 >= 0.5)).sum(), (m & (fls < 0) & (fp1 >= 0.9)).sum()))
open('/tmp/revM3/errtab.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
