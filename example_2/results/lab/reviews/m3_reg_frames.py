"""Reviewer M round 3: per-frame replication of operators/final/model.py registration with intermediates.
  OMP_NUM_THREADS=1 python3 reviews/m3_reg_frames.py  -> /tmp/revM3/reg/frames.pkl"""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import sys, pickle, importlib.util, numpy as np, multiprocessing as mp
ROOT = '/lab'; os.chdir(ROOT)
sp = importlib.util.spec_from_file_location('final_model_m3', ROOT + '/operators/final/model.py'); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
sys.path.insert(0, ROOT + '/work/r3'); import labels
FIDS = ['f%04d' % i for i in range(1, 218)]
P = M.PARAMS

def job(f):
    d = 'data/%s/' % f; B = np.load(d + 'frame_target.npz')['boxes'].astype(float).reshape(-1, 4)
    fields = M.statistics(np.load(d + 'rgb.npy'), np.load(d + 'lwir.npy'), P)
    out = dict(fid=f, boxes=B)
    # ---- copy of registration
    rg = P['register']; smax = int(rg['smax']); V = fields['V']; F = fields['Th']; H, W = F.shape[1:]
    S = np.arange(-smax, smax + 1); dy, dx = np.meshgrid(S, S, indexing='ij'); dd = np.hypot(dy, dx); disc = dd <= smax
    Mb = [np.pad(F[a:b].max(0), smax, mode='constant', constant_values=0) for a, b in P['bands']]
    # oracle t* on the final Th (as in work/r3/stats/th3_shift_eval.py)
    R = P['radii']; tstar_own = None
    if len(B) >= 3:
        cy = np.round((B[:, 0] + B[:, 2]) / 2).astype(int); cx = np.round((B[:, 1] + B[:, 3]) / 2).astype(int)
        hs = 0.5 * np.sqrt((B[:, 2] - B[:, 0] + 1) * (B[:, 3] - B[:, 1] + 1)); Eo = np.zeros((2 * smax + 1,) * 2)
        for y, x, h in zip(cy, cx, hs):
            rs = np.nonzero((R >= h / 1.6) & (R <= h * 1.6))[0]
            if len(rs) == 0: rs = np.array([np.argmin(np.abs(np.log(R / h)))])
            Eo += np.pad(F[rs].max(0), smax, mode='constant')[y:y + 2 * smax + 1, x:x + 2 * smax + 1]
        Eo = np.where(disc, Eo, -np.inf); o = np.lexsort((dd.ravel(), -Eo.ravel()))[0]; a, b = np.unravel_index(o, Eo.shape); tstar_own = (int(S[a]), int(S[b]))
    out['tstar_own'] = tstar_own
    Tv = M.peak_table({'V': V}, P); out['n_vpeaks'] = len(Tv)
    out.update(t=(0, 0), n_obj=0, E=None, pts=np.zeros((0, 2), int), bands=np.zeros(0, int), codes=np.zeros(0, int), allobj=None)
    if len(Tv) < 5: out['reason'] = 'few peaks'; return out
    Tv = M.order_table(Tv, ['V'], P); Pv = dict(P, sensors=(('V',),), prior_a=P['prior_a'][:1], prior_q=P['prior_q'][:1], q_by_band=(False,))
    Lc, _ = M.mixture(M.evidences(Tv, ['V'], Pv)[0], Tv[:, 4].astype(int), Pv); ob, dec, _ = M.objects(Tv[:, :3], Lc, P['link'], Tv[:, 3]); sel = ob[:, 2] >= 0
    allb = Tv[dec, 4].astype(int)
    out['allobj'] = np.column_stack([ob, allb])
    pts = np.round(ob[sel, :2]).astype(int); bands = allb[sel]
    pts = np.column_stack([np.clip(pts[:, 0], 0, H - 1), np.clip(pts[:, 1], 0, W - 1)])
    out['n_obj'] = int(sel.sum()); out['pts'] = pts; out['bands'] = bands
    if len(pts): out['codes'] = labels.point_labels(f, pts[:, 0].astype(float), pts[:, 1].astype(float), B, 'r3')[0]
    E = np.zeros((2 * smax + 1, 2 * smax + 1))
    for (cy, cx), b in zip(pts, bands): E += Mb[b][cy:cy + 2 * smax + 1, cx:cx + 2 * smax + 1]
    E = np.where(disc, E, -np.inf); out['E'] = E
    if sel.sum() < rg['min_answers']: out['reason'] = 'few objects'; t = (0, 0)
    else:
        o = np.lexsort((dd.ravel(), -E.ravel()))[0]; ia, ib = np.unravel_index(o, E.shape); t = (int(S[ia]), int(S[ib])); out['reason'] = 'ok'
    out['t'] = t
    def read(pp, bb, s):   # max of Th over the band's radii at p + s (zero outside, as the padded maps)
        return np.array([Mb[b][y + smax + s[0], x + smax + s[1]] if abs(s[0]) <= smax and abs(s[1]) <= smax else np.nan for (y, x), b in zip(pp, bb)])
    shifts = {'that': t, 'zero': (0, 0), 'neg': (-t[0], -t[1])}
    # t* from the lab's cache is attached later; read at every integer shift in the box [-10,10]^2 is cheap: store per-object reading surface
    out['obj_read'] = np.array([Mb[b][y:y + 2 * smax + 1, x:x + 2 * smax + 1] for (y, x), b in zip(pts, bands)]) if len(pts) else np.zeros((0, 21, 21))
    # visible peaks of the frame: position, band; reading surfaces summarised by quantile 0.9 per band for every shift
    vp = Tv[:, :2].astype(int); vb = Tv[:, 4].astype(int); q90 = np.full((4, 2 * smax + 1, 2 * smax + 1), np.nan)
    for b in range(4):
        m = vb == b
        if m.sum() >= 5:
            stack = np.array([Mb[b][y:y + 2 * smax + 1, x:x + 2 * smax + 1] for y, x in vp[m]]); q90[b] = np.quantile(stack, 0.9, axis=0)
    out['q90'] = q90
    # ---- per box: the visible object in the box (highest log-odds pass-1 object), its own reading surface
    pb = []
    if len(B):
        bi = labels.box_index(ob[:, 0], ob[:, 1], B)
        for k, bx in enumerate(B):
            m = np.nonzero(bi == k)[0]
            if not len(m): pb.append(None); continue
            j = m[np.argmax(ob[m, 2])]; y, x = int(round(np.clip(ob[j, 0], 0, H - 1))), int(round(np.clip(ob[j, 1], 0, W - 1))); b = allb[j]
            e = np.where(disc, Mb[b][y:y + 2 * smax + 1, x:x + 2 * smax + 1], -np.inf); o = np.lexsort((dd.ravel(), -e.ravel()))[0]; ia, ib = np.unravel_index(o, e.shape)
            pb.append(dict(y=y, x=x, band=b, lo=float(ob[j, 2]), surf=e, best=(int(S[ia]), int(S[ib])), bmax=float(e[ia, ib])))
    out['perbox'] = pb
    return out

if __name__ == '__main__':
    with mp.get_context('fork').Pool(4) as p: R_ = p.map(job, FIDS, chunksize=2)
    D = {r['fid']: r for r in R_}
    O = pickle.load(open(ROOT + '/work/r3/cache/th3_shift_oracle.pkl', 'rb'))
    for f in FIDS: D[f]['tstar'] = O.get(f)
    pickle.dump(D, open('/tmp/revM3/reg/frames.pkl', 'wb')); print('done', len(D))
