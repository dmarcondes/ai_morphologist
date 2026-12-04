"""Part 1: upper tail of the ring statistics at border pixels vs the interior, on background pixels, FRAMES[::3],
border forms 'arc' and 'reflect', radii index k in KS. Uses the writer's operator functions unchanged.
Output: p1_counts.npz (per-frame counts) in this directory."""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOTR = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOTR, 'writer', 'scripts', 'lib')); from common import *
from multiprocessing import Pool
OPDIR = os.path.join(ROOTR, 'writer', 'operator')
KS = [0, 2, 5, 8, 11]; FORMS = ['arc', 'reflect']; NZ = 5           # zones Z0 Z1 Z2 Z3 INT
THR = np.log(10) + np.array([1, 2, 3, 4, 6])
HB = np.linspace(0, 80, 8001)                                          # histogram edges for Th (step 0.01)

def zones(db, r):
    return [db <= 1, (db > 1) & (db <= r / 2), (db > r / 2) & (db <= r), (db > r) & (db <= 2 * r), db >= 2 * r + 2]

def one(f):
    M = load_model(OPDIR); P = M.PARAMS; u = load(f); rgb = u['rgb']; H, W = rgb.shape[:2]; radii = P['radii']; q0, q1 = P['q_tail']
    cv = M.Conv((H, W), int(2.5 * radii.max()) + 4); Y = M.whiten(rgb); ch = [Y[..., c] for c in range(3)]; T = M.thermal_scalar(u['lwir'])
    e1, e2 = M.orientation_field(ch, P['sigma_v'], P['w_cap']); l1, l2 = M.line_field(ch, P['sigma_v'], P['w_cap'])
    t1, t2 = M.orientation_field([T], P['sigma_t'], P['w_cap'])
    magv = np.hypot(e1 + l1, e2 + l2); magt = np.hypot(t1, t2)
    yy, xx = np.mgrid[0:H, 0:W]; db = np.minimum(np.minimum(yy, H - 1 - yy), np.minimum(xx, W - 1 - xx))
    inbox = np.zeros((H, W), bool)
    for b in u['boxes'].astype(int): inbox[max(b[0] - 30, 0):b[2] + 31, max(b[1] - 30, 0):b[3] + 31] = True
    bg = ~inbox
    FT = cv.fft(T); a0, a1 = P['annulus']; hw0, hw1 = P['ring_hw_t']
    nf, nk = len(FORMS), len(KS)
    cnt = np.zeros((nf, nk, NZ)); sA = np.zeros((2, nf, nk, NZ)); sA2 = np.zeros((2, nf, nk, NZ))   # [vis, th]
    exc = np.zeros((2, nf, nk, NZ, len(THR)))                     # [V, A_th term]
    hth = np.zeros((nf, nk, NZ, len(HB) - 1), np.int32); mag = np.zeros((2, nk, NZ))
    for fi, form in enumerate(FORMS):
        arc = form == 'arc'; pm = 'constant' if arc else 'reflect'
        FV = (cv.fft(e1 + l1, pm), cv.fft(e2 + l2, pm)); FA = (cv.fft(t1, pm), cv.fft(t2, pm))
        for ki, k in enumerate(KS):
            r = radii[k]
            Av = M.ring_alignment(cv, FV[0], FV[1], r, P['ring_hw'], arc); V = M.tail_logp(Av, q0, q1)
            At = M.ring_alignment(cv, FA[0], FA[1], r, max(hw0, hw1 * r), arc); Vt = M.tail_logp(At, q0, q1)
            con = np.abs(cv.corr(FT, ('d', r), lambda y, x, rr: rr <= r, True) - cv.corr(FT, ('a', r), lambda y, x, rr: (rr > a0 * r) & (rr <= a1 * r), True))
            Th = M.tail_logp(con, q0, q1) + Vt
            for zi, z in enumerate(zones(db, r)):
                m = z & bg; n = m.sum(); cnt[fi, ki, zi] = n
                if n == 0: continue
                for qi, A in enumerate((Av, At)):
                    a = A[m].astype(np.float64); sA[qi, fi, ki, zi] = a.sum(); sA2[qi, fi, ki, zi] = (a * a).sum()
                for qi, S in enumerate((V, Vt)):
                    exc[qi, fi, ki, zi] = (S[m][:, None] > THR[None]).sum(0)
                hth[fi, ki, zi] = np.histogram(np.clip(Th[m], 0, 79.999), bins=HB)[0]
                if fi == 0: mag[0, ki, zi] = magv[m].sum(); mag[1, ki, zi] = magt[m].sum()
    return cnt, sA, sA2, exc, hth, mag

if __name__ == '__main__':
    fr = FRAMES[::3]
    with Pool(2) as p: R = p.map(one, fr, chunksize=1)
    out = {nm: np.array([r[i] for r in R]) for i, nm in enumerate(['cnt', 'sA', 'sA2', 'exc', 'hth', 'mag'])}
    np.savez_compressed(os.path.join(HERE, 'p1_counts.npz'), frames=np.array(fr), KS=np.array(KS), THR=THR, HB=HB,
                        radii=load_model(OPDIR).PARAMS['radii'][KS], **out)
    print('done', len(fr))
