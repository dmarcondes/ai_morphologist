"""E2 green: per frame, connected components (8-conn.) of pixels changed by the clip in vis_green; number of small
ones (<= 10 px) and Spearman correlation of that count (and of the clipped share) with the per-frame change of false
answers A - B and C - B. python3 -I reviews/E2_green_specks.py (lab root) -> /tmp/revE2/green/specks.tsv"""
import os, sys, importlib.util
import numpy as np
from scipy import ndimage as ndi
from scipy.stats import spearmanr
ROOT = os.getcwd()
def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m; spec.loader.exec_module(m); return m
rn = _load('e2g_run', os.path.join(ROOT, 'reviews/E2_green_run.py'))
pf = {}; L = open('/tmp/revE2/green/where_perframe.tsv').read().split('\n'); h = L[0].split('\t')
for l in L[1:]:
    if l: r = dict(zip(h, l.split('\t'))); pf[r['fid']] = r
rows = []
for fid in sorted(pf):
    rgb = np.load(os.path.join(ROOT, 'data', fid, 'rgb.npy')); y = rn.green_float(rgb)
    cm = ((y < -0.5) | (y >= 255.5)).any(-1); lab, n = ndi.label(cm, np.ones((3, 3)))
    sz = np.bincount(lab.ravel())[1:] if n else np.zeros(0, int)
    r = pf[fid]; rows.append((fid, r['session'], float(r['any_clip']), int((sz <= 10).sum()), int(n),
                              int(r['A_fa']) - int(r['B_fa']), int(r['C_fa']) - int(r['B_fa'])))
with open('/tmp/revE2/green/specks.tsv', 'w') as f:
    f.write('fid\tsession\tclip_share\tn_small_comp\tn_comp\tdFA_A_B\tdFA_C_B\n')
    for r in rows: f.write('\t'.join(map(str, r)) + '\n')
a = np.array([r[2:] for r in rows], float)
for nm, j in [('clip share', 0), ('n small clipped comps (<=10 px)', 1), ('n clipped comps', 2)]:
    print('%-32s vs dFA(A-B) rho=%.2f p=%.2g | vs dFA(C-B) rho=%.2f p=%.2g' % ((nm,) + tuple(spearmanr(a[:, j], a[:, 3])) + tuple(spearmanr(a[:, j], a[:, 4]))))
for s in ['morning', 'noon', 'afternoon']:
    b = np.array([r[2:] for r in rows if r[1] == s], float)
    print('%-9s frames with >=1 small comp: %d/%d, median n small %.0f; dFA(A-B) in frames with/without: %+d / %+d' % (
        s, (b[:, 1] > 0).sum(), len(b), np.median(b[:, 1]), b[b[:, 1] > 0, 3].sum(), b[b[:, 1] == 0, 3].sum()))
