"""Reviewer M round 2: the 153 misses and 138 false answers of the organiser's run by what the model's own numbers say
(/tmp/revM2/sheets/errors.tsv made by m2_sheets.py)."""
import csv, numpy as np
R = list(csv.DictReader(open('/tmp/revM2/sheets/errors.tsv'), delimiter='\t'))
def g(r, k):
    try: return float(r[k])
    except Exception: return np.nan
M = [r for r in R if r['id'].startswith('M')]; F = [r for r in R if r['id'].startswith('F')]; out = []
vV = np.array([g(r, 'max_vV_cand_in_box') for r in M]); vT = np.array([g(r, 'max_vTh_cand_in_box') for r in M]); Ls = np.array([g(r, 'L_sensor') for r in M]); L = np.array([g(r, 'L_final') for r in M])
hs = np.array([g(r, 'half_size') for r in M]); bd = np.array([r['touches_border'] == '1' for r in M]); cls = np.array([r['class'] for r in M]); ses = np.array([r['session'] for r in M])
out.append('MISSES n=%d: no object in the box %d; touching the border %d' % (len(M), np.isnan(Ls).sum(), bd.sum()))
out.append('  answered by the sensors (Ls >= 0) and removed by the spacing law: %d  (%s)' % ((Ls >= 0).sum(), ' '.join(r['id'] + ':' + r['frame'] + ':' + r['class'] for r, a in zip(M, Ls >= 0) if a)))
out.append('  within 1 nat of the threshold after the spacing law (-1 <= L < 0): %d ; within 0.5: %d' % (((L >= -1) & (L < 0)).sum(), ((L >= -0.5) & (L < 0)).sum()))
out.append('  strongest visible evidence of a candidate in the box: >= 9 nats: %d ; 7-9: %d ; 5-7: %d ; 3-5: %d ; < 3: %d' % ((vV >= 9).sum(), ((vV >= 7) & (vV < 9)).sum(), ((vV >= 5) & (vV < 7)).sum(), ((vV >= 3) & (vV < 5)).sum(), (vV < 3).sum()))
out.append('  strongest thermal evidence of a candidate in the box: >= 6 nats: %d ; 4-6: %d ; 2-4: %d ; 0-2: %d ; exactly 0: %d' % ((vT >= 6).sum(), ((vT >= 4) & (vT < 6)).sum(), ((vT >= 2) & (vT < 4)).sum(), ((vT > 0) & (vT < 2)).sum(), (vT == 0).sum()))
out.append('  thermal >= 4 somewhere in the box but the founder of the best object reads thermal < 2: %d' % ((vT >= 4) & (np.array([g(r, 'v_Th') for r in M]) < 2)).sum())
out.append('  visible >= 7 and thermal < 2 (strong dot, no thermal): %d, of which half-size < 5 px: %d' % (((vV >= 7) & (vT < 2)).sum(), ((vV >= 7) & (vT < 2) & (hs < 5)).sum()))
out.append('  thermal >= 4 and visible < 3 (thermal body, weak rim): %d (%s)' % (((vT >= 4) & (vV < 3)).sum(), ' '.join(r['id'] for r, a in zip(M, (vT >= 4) & (vV < 3)) if a)))
for s in ['morning', 'noon', 'afternoon']:
    for c in ['ap_metal', 'ap_plastic', 'at_metal', 'at_plastic']:
        m = (ses == s) & (cls == c)
        if m.sum(): out.append('  %-9s %-10s n=%3d  median half-size %.1f  median max vV %.1f  median max vTh %.1f  share vTh=0: %.2f  removed by spacing %d' % (s, c, m.sum(), np.median(hs[m]), np.nanmedian(vV[m]), np.nanmedian(vT[m]), (vT[m] == 0).mean(), (Ls[m] >= 0).sum()))
fv = np.array([g(r, 'v_V') for r in F]); ft = np.array([g(r, 'v_Th') for r in F]); fLs = np.array([g(r, 'L_sensor') for r in F]); fL = np.array([g(r, 'L_final') for r in F]); fr = np.array([g(r, 'r') for r in F]); cat = np.array([r['category'][:1] for r in F]); db = np.array([g(r, 'dist_border') for r in F])
out.append('FALSE ANSWERS n=%d' % len(F))
for c, nm in [('a', 'on a physical mine without a box (a, a0)'), ('b', 'on no site'), ('c', 'unregistered frame')]:
    m = cat == c
    out.append('  %-42s n=%3d : admitted by the spacing law (Ls<0) %d ; visible alone (vV>=6, vTh<2) %d ; thermal alone (vV<2, vTh>=6) %d ; both >= 4: %d ; r <= 3.2 px: %d ; r >= 11 px: %d ; within r of the border %d ; L < 1: %d'
               % (nm, m.sum(), (fLs[m] < 0).sum(), ((fv[m] >= 6) & (ft[m] < 2)).sum(), ((fv[m] < 2) & (ft[m] >= 6)).sum(), ((fv[m] >= 4) & (ft[m] >= 4)).sum(), (fr[m] <= 3.2).sum(), (fr[m] >= 11).sum(), (db[m] <= fr[m]).sum(), (fL[m] < 1).sum()))
open('/tmp/revM2/errtab.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
