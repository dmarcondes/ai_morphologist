"""descriptive: PCA of box centres (frames with >= 8 boxes) -> text + /tmp/p2/pattern/disp_<session>.png, perp_<session>.png"""
import sys; sys.path.insert(0, '/lab/reviews')
from P2_pattern_lib import *
import glob, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fids = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(ROOT + '/data/f*/frame_target.npz'))
R = {s: dict(ratio=[], perp=[], disp=[], lanes=[], perpw=[], along=[]) for s in ('morning', 'noon', 'afternoon')}
for fid in fids:
    b, c = load_target(fid)
    if len(b) < 8: continue
    C = np.column_stack([(b[:, 0] + b[:, 2]) / 2, (b[:, 1] + b[:, 3]) / 2])
    d = np.sqrt(((C[:, None] - C[None]) ** 2).sum(-1)); np.fill_diagonal(d, np.inf)
    d0 = np.median(d.min(1)); mu = C.mean(0)
    w, U = np.linalg.eigh(np.cov((C - mu).T)); u1 = U[:, 1]; u2 = U[:, 0]
    if u1[1] < 0: u1 = -u1
    u2 = np.array([-u1[1], u1[0]])
    r = R[session(fid)]; r['ratio'].append(np.sqrt(w[0] / w[1]))
    q = (C - mu) @ u2 / d0; r['perp'].extend(q.tolist()); r['perpw'].append(q.max() - q.min())
    r['along'].append(np.ptp((C - mu) @ u1 / d0))
    # lanes: clusters of perpendicular coordinate separated by gaps > 0.4 d0
    qs = np.sort(q); r['lanes'].append(1 + int((np.diff(qs) > 0.4).sum()))
    k = d.argmin(1)
    for i in range(len(C)):
        v = C[k[i]] - C[i]; a, p_ = v @ u1 / d0, v @ u2 / d0
        if a < 0 or (a == 0 and p_ < 0): a, p_ = -a, -p_        # fold the sign (v and -v are the same pair)
        r['disp'].append((a, p_))
for s, r in R.items():
    ratio = np.array(r['ratio']); perpq = np.array(r['perp']); D = np.array(r['disp'])
    print(f'== {s}: frames {len(ratio)}; sd2/sd1 quantiles 5/25/50/75/95: {np.round(np.percentile(ratio,[5,25,50,75,95]),2)}')
    print(f'   strip width (max-min perp, d0) quantiles: {np.round(np.percentile(r["perpw"],[5,25,50,75,95]),2)}; length along (d0): {np.round(np.percentile(r["along"],[5,25,50,75,95]),2)}')
    print(f'   lanes (gaps>0.4 d0 in perp coord) per frame: {np.bincount(r["lanes"]).tolist()}')
    h, e = np.histogram(perpq, bins=np.arange(-3, 3.01, 0.25))
    print('   perp coord histogram (bins of 0.25 d0 from -3):'); print('   ' + ' '.join(f'{x:3d}' for x in h))
    H2, xe, ye = np.histogram2d(D[:, 0], D[:, 1], bins=[np.arange(0, 2.01, 0.25), np.arange(-2, 2.01, 0.25)])
    print('   NN displacement (along rows 0..2 step .25, perp cols -2..2 step .25):')
    for i in range(H2.shape[0]): print(f'   a={xe[i]:.2f} ' + ' '.join(f'{int(x):3d}' for x in H2[i]))
    print(f'   |v|/d0 quantiles {np.round(np.percentile(np.hypot(*D.T),[5,25,50,75,95]),2)}; angle to axis (deg) quantiles {np.round(np.percentile(np.degrees(np.abs(np.arctan2(D[:,1],D[:,0]))),[5,25,50,75,95]),1)}')
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    ax[0].hist2d(D[:, 0], D[:, 1], bins=[np.arange(0, 2.01, 0.05), np.arange(-1.5, 1.51, 0.05)]); ax[0].set_aspect('equal')
    ax[0].set_xlabel('along principal axis / d0'); ax[0].set_ylabel('perpendicular / d0'); ax[0].set_title(f'NN displacement {s}')
    ax[1].hist(perpq, bins=np.arange(-3, 3.01, 0.1)); ax[1].set_xlabel('perp coord / d0'); ax[1].set_title('box perpendicular coord')
    fig.tight_layout(); fig.savefig(f'/tmp/p2/pattern/disp_{s}.png', dpi=90); plt.close(fig)
