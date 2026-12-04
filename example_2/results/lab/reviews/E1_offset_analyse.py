"""E1_offset step 2: offset hypothesis. For each target (all sessions), each false answer of the final operator and
300 background places per session: zV = max of the visible band field in the box (+2 px), zT = max of the thermal
band field in the box enlarged to 1.5x its size, their distance d, the evidences BandLaw would give to zV, zT, and
L* = sum_k [ln a_k + (1-a_k) u_k*] + ln(pi_b/(1-pi_b)) with the frame's fitted a (V, Th) and pi.
Variant L*S adds the frame's spatial term ln aS + (1-aS) uS (uS by context_evidence at the place, objects from the
two-sensor posterior as in detect()). Reads /tmp/revE_offset/frames/<fid>.npz (E1_offset_run.py).
Writes /tmp/revE_offset/targets.csv, fa.csv, bg.csv."""
import os, sys, json, importlib.util, numpy as np, pandas as pd
LAB = '/lab'
spec = importlib.util.spec_from_file_location('revE_final_model', LAB + '/operators/final/model.py')
m = importlib.util.module_from_spec(spec); sys.modules['revE_final_model'] = m; spec.loader.exec_module(m)
P = m.PARAMS; R = P['radii']; EDGES = [R[a] for a, _ in P['bands']]; FR = '/tmp/revE_offset/frames/'
TH_ENL = float(os.environ.get('TH_ENL', 1.5))   # thermal window = box scaled by this factor about its centre

def band_of(r): return int(np.clip(np.digitize([r], EDGES)[0] - 1, 0, len(P['bands']) - 1))
def h_of(b): a, bb = P['bands'][b]; return max(1, int(round(R[(a + bb) // 2] / 3)))

def u_of(z, v, fit):
    """BandLaw.evidence for a given z (same rank / tail code)"""
    n = len(v); rank = n - np.searchsorted(v[::-1], z, side='left'); lnN = np.log(np.clip(rank, 1, n))
    if np.isfinite(fit[0]) and z > fit[0]: lnN = np.log(P['k0']) - (z - fit[0]) / fit[1]
    return float(max(np.log(n) - lnN, 0))

class Frame:
    def __init__(self, fid):
        s = np.load(FR + fid + '.npz'); self.s = s; self.fid = fid
        self.MV = s['MV']; self.MT = s['MT']; self.a = s['a'][:2]; self.pi = s['pi']; self.aS = float(s['aS'])
        self.c = s['cand']; self.U = s['U']; self.lo = s['lo']
        self.ob2 = m.objects(self.c, s['lo2'], P)            # objects that define the context in detect()
        self.H, self.W = self.MV.shape[1:]
    def win_max(self, M, y0, x0, y1, x1):
        y0 = max(0, int(np.floor(y0))); x0 = max(0, int(np.floor(x0))); y1 = min(self.H - 1, int(np.ceil(y1))); x1 = min(self.W - 1, int(np.ceil(x1)))
        sub = M[y0:y1 + 1, x0:x1 + 1]; k = np.unravel_index(np.argmax(sub), sub.shape)
        return float(sub[k]), y0 + k[0], x0 + k[1]
    def pair(self, box, r, cy, cx):
        """box = (y0,x0,y1,x1) inclusive; r = radius for the band; (cy, cx) place for the spatial evidence"""
        q = self.pair_b(box, r, cy, cx, band_of(r))
        for bb in range(len(P['bands'])): q['L_star_b%d' % bb] = self.pair_b(box, r, cy, cx, bb, False)['L_star']
        return q
    def pair_b(self, box, r, cy, cx, b, ctx=True):
        y0, x0, y1, x1 = box
        zV, yv, xv = self.win_max(self.MV[b], y0 - 2, x0 - 2, y1 + 2, x1 + 2)
        my, mx = (y0 + y1) / 2, (x0 + x1) / 2; hy, hx = (y1 - y0 + 1) / 2 * TH_ENL, (x1 - x0 + 1) / 2 * TH_ENL
        zT, yt, xt = self.win_max(self.MT[b], my - hy, mx - hx, my + hy, mx + hx)
        uV = u_of(zV, self.s['v_V_%d' % b], self.s['fit_V_%d' % b]); uT = u_of(zT, self.s['v_Th_%d' % b], self.s['fit_Th_%d' % b])
        L = float(np.sum(np.log(self.a) + (1 - self.a) * np.array([uV, uT])) + np.log(self.pi[b] / (1 - self.pi[b])))
        if not ctx: return dict(L_star=L)
        uS, ok = m.context_evidence(np.array([[cy, cx, r]]), self.ob2, (self.H, self.W), P)
        LS = L + (np.log(self.aS) + (1 - self.aS) * uS[0] if ok and np.isfinite(self.aS) else 0.0)
        d = float(np.hypot(yv - yt, xv - xt))
        return dict(band=b, h=h_of(b), zV=zV, yV=yv, xV=xv, zT=zT, yT=yt, xT=xt, d=d, ang=float(np.degrees(np.arctan2(-(yt - yv), xt - xv))),
                    uV_star=uV, uTh_star=uT, L_star=L, uS_place=float(uS[0]), L_star_S=float(LS),
                    a_V=self.a[0], a_Th=self.a[1], pi_b=float(self.pi[b]))
    def best_in(self, box):
        y0, x0, y1, x1 = box; c = self.c
        mm = (c[:, 0] >= y0 - 2) & (c[:, 0] <= y1 + 2) & (c[:, 1] >= x0 - 2) & (c[:, 1] <= x1 + 2)
        if not mm.any(): return dict(cand_r=0, uV_op=0, uTh_op=0, uS_op=0, L_op=-99)
        j = np.nonzero(mm)[0][np.argmax(self.lo[mm])]
        return dict(cand_r=c[j, 2], cand_y=c[j, 0], cand_x=c[j, 1], uV_op=self.U[j, 0], uTh_op=self.U[j, 1], uS_op=self.U[j, 2], L_op=self.lo[j])

if __name__ == '__main__':
    rng = np.random.default_rng(20261128)
    T = pd.read_csv(LAB + '/work/tables/targets_final3.tsv', sep='\t')
    E = pd.read_csv(LAB + '/work/tables/errors_final3.tsv', sep='\t')
    FA = E[E.kind == 'fa'].reset_index(drop=True)
    fids = sorted(T.frame.unique()); have = set(f[:-4] for f in os.listdir(FR))
    fids = [f for f in fids if f in have]
    sess = {f: json.load(open(LAB + '/data/%s/frame.json' % f))['time_of_day'] for f in fids}
    # background places: 300 per session, frames drawn at random; radius drawn from the session's AT (and AP) radii
    nbg = int(os.environ.get('NBG', 300)); bgplan = {}
    for se in ['morning', 'noon', 'afternoon']:
        fs = [f for f in fids if sess[f] == se]
        if not fs: continue
        rAT = T[(T.time == se) & T['class'].str.startswith('at')].radius_px.values; rAP = T[(T.time == se) & T['class'].str.startswith('ap')].radius_px.values
        for k in range(nbg):
            bgplan.setdefault(fs[rng.integers(len(fs))], []).append((se, k, float(rng.choice(rAT)), float(rng.choice(rAP))))
    trows, frows, brows = [], [], []
    for fid in fids:
        F = Frame(fid); t = np.load(LAB + '/data/%s/frame_target.npz' % fid, allow_pickle=True); B = t['boxes']; C = [str(x) for x in t['classes']]
        Tf = T[T.frame == fid].reset_index(drop=True); assert len(Tf) == len(B)
        for i, (bx, cl) in enumerate(zip(B, C)):
            row = Tf.iloc[i]; assert row['class'] == cl and row.y == (bx[0] + bx[2]) // 2 and row.x == (bx[1] + bx[3]) // 2
            q = dict(frame=fid, session=row.time, cls=cl, box_y0=bx[0], box_x0=bx[1], box_y1=bx[2], box_x1=bx[3], y=row.y, x=row.x,
                     radius_px=row.radius_px, border=row.border, found=row.found, uV_tab=row.u_V, uTh_tab=row.u_Th, L_tab=row.log_odds)
            q.update(F.pair(bx, row.radius_px, row.y, row.x)); q.update(F.best_in(bx)); trows.append(q)
        for _, row in FA[FA.frame == fid].iterrows():
            r = row.radius_px; bx = (row.y - r, row.x - r, row.y + r, row.x + r)
            q = dict(id=row['id'], frame=fid, session=row.time, y=row.y, x=row.x, radius_px=r, L_op=row.log_odds); q.update(F.pair(bx, r, row.y, row.x)); frows.append(q)
        for (se, k, rAT, rAP) in bgplan.get(fid, []):
            for _ in range(2000):
                y = rng.integers(0, F.H); x = rng.integers(0, F.W); hw = 1.5 * max(rAT, rAP) + 20
                if not ((y + hw >= B[:, 0]) & (y - hw <= B[:, 2]) & (x + hw >= B[:, 1]) & (x - hw <= B[:, 3])).any(): break
            for kind, r in (('AT', rAT), ('AP', rAP)):
                q = dict(session=se, k=k, frame=fid, y=y, x=x, rkind=kind, radius_px=r); q.update(F.pair((y - r, x - r, y + r, x + r), r, y, x)); brows.append(q)
        print(fid, flush=True)
    suf = os.environ.get('SUF', '')
    pd.DataFrame(trows).to_csv('/tmp/revE_offset/targets%s.csv' % suf, index=False)
    pd.DataFrame(frows).to_csv('/tmp/revE_offset/fa%s.csv' % suf, index=False)
    pd.DataFrame(brows).to_csv('/tmp/revE_offset/bg%s.csv' % suf, index=False)
