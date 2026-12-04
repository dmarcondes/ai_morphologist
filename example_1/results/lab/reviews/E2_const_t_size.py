# E2_const_t_size.py : review E2. FAC (k9_size.py, spread 0.60 of ln area of one body between exams): which bodies, and how many of the
# 70 matched pairs have their recent body inside a target region (the protocol excludes target regions of recent images from design
# material). Reads the lab's k9_size_b2.npy (and the review's re-run, if present). Run from the lab root. Writes nothing.
import numpy as np, os
TM = {}


def inreg(w, im, y, x):
    if (w, im) not in TM: TM[(w, im)] = np.load(f'data/{w}/{im}_target.npz')['region_mask'] > 0
    m = TM[(w, im)]; return bool(m[min(max(int(round(y)), 0), m.shape[0]-1), min(max(int(round(x)), 0), m.shape[1]-1)])


def spread(lr): return 1.4826*np.median(np.abs(lr-np.median(lr)))


for nm, path in (('lab k9_size_b2.npy', 'work/r2/k9_size_b2.npy'), ('review re-run (current code, own pairs)', '/tmp/reviewE2/const_t/out/k9_size_b2.npy')):
    if not os.path.exists(path): print(nm, 'absent'); continue
    X = np.load(path)
    tg = np.array([inreg('w%02d' % int(r[0]), ('MLO' if r[1] else 'CC')+'_recent', r[10], r[11]) for r in X])
    tw = np.array([any(np.load(f'data/w{int(r[0]):02d}/{v}_recent_target.npz')['region_mask'].any() for v in ('CC', 'MLO')) for r in X])
    lr = np.log(np.maximum(X[:, 2], 1e-9)/np.maximum(X[:, 3], 1e-9))
    print(f'{nm}: {len(X)} matched body pairs; recent body inside a target region: {tg.sum()}; pairs from women with targets: {tw.sum()}')
    for lab, s in (('all', np.ones(len(X), bool)), ('recent body outside target regions', ~tg), ('women without targets only', ~tw)):
        l = lr[s]; print(f'   {lab:36s} n {s.sum():3d} spread(ln body area) {spread(l):.3f}  |ln| q75 {np.quantile(np.abs(l), .75):.2f} q90 {np.quantile(np.abs(l), .9):.2f}'
                         f'  share |ln ratio| <= ln 3: {(np.abs(l) <= np.log(3)).mean():.2f}')
