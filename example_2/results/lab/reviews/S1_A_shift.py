"""S1-A5 control: is the coherent per-frame dipole a box/LWIR registration offset?
Per frame: shift s in [-6,6]^2 maximising sum_targets Kdisc(c+s)^2 (z units); then dipole recomputed at c+s.
usage: python reviews/S1_A_shift.py -> /tmp/S1/A_shift.pkl, summary printed"""
import sys, pickle, numpy as np
sys.path.insert(0, '/lab/reviews')
import S1_A_main as M
from S1_view import load
from S1_A_palette import tau_frame, variant
from scipy import fft as sfft
from multiprocessing import Pool


def one(fid):
    rgb, lw, boxes, cls, mines, thr = load(f'f{fid:04d}')
    tau = tau_frame(lw, variant(fid)); med = np.median(tau); z = (tau - med) / (1.4826 * np.median(np.abs(tau - med)))
    Mk = np.zeros((M.PH, M.PW)); Mk[:M.H, :M.Wd] = 1; Z = np.zeros_like(Mk); Z[:M.H, :M.Wd] = z
    FM, FZ = sfft.rfft2(Mk), sfft.rfft2(Z)
    tg = []
    for (y0, x0, y1, x1) in boxes:
        r = .5 * np.sqrt((y1 - y0 + 1) * (x1 - x0 + 1)); rk = M.RADII[np.argmin(np.abs(np.log(M.RADII / r)))]
        tg.append(((y0 + y1) / 2, (x0 + x1) / 2, rk))
    F = {}
    for rk in set(t[2] for t in tg):
        k = M.KER[rk]; mm = {}
        for n in ('d1', 'a1', 'd15'):
            mm[n] = M.conv(FZ, k[n]) / np.maximum(M.conv(FM, k[n]), 1e-6)
        nd = np.maximum(M.conv(FM, k['d15']), 1e-6)
        dx = -(M.conv(FZ, k['ux']) - mm['d15'] * M.conv(FM, k['ux'])) / nd
        dy = -(M.conv(FZ, k['uy']) - mm['d15'] * M.conv(FM, k['uy'])) / nd
        F[rk] = (mm['d1'] - mm['a1'], dx, dy)
    S = range(-6, 7); best = None; E = np.zeros((13, 13))
    for a, sy in enumerate(S):
        for b, sx in enumerate(S):
            e = 0
            for cy, cx, rk in tg:
                iy, ix = int(round(cy)) + sy, int(round(cx)) + sx
                if 0 <= iy < M.H and 0 <= ix < M.Wd: e += F[rk][0][iy, ix] ** 2
            E[a, b] = e
    a, b = np.unravel_index(np.argmax(E), E.shape); sy, sx = S[a], S[b]
    out = []
    for i, (cy, cx, rk) in enumerate(tg):
        iy, ix = int(round(cy)), int(round(cx)); jy, jx = min(max(iy + sy, 0), M.H - 1), min(max(ix + sx, 0), M.Wd - 1)
        out.append(dict(frame=fid, box=i, ang0=np.degrees(np.arctan2(-F[rk][2][iy, ix], F[rk][1][iy, ix])) % 360,
                        ang1=np.degrees(np.arctan2(-F[rk][2][jy, jx], F[rk][1][jy, jx])) % 360,
                        amp0=np.hypot(F[rk][1][iy, ix], F[rk][2][iy, ix]), amp1=np.hypot(F[rk][1][jy, jx], F[rk][2][jy, jx]),
                        kd=F[rk][0][jy, jx]))
    return fid, (sy, sx), E[6, 6], E.max(), out


if __name__ == '__main__':
    with Pool(10) as p: res = p.map(one, range(1, 218))
    pickle.dump(res, open('/tmp/S1/A_shift.pkl', 'wb'))
    frames, rows = pickle.load(open('/tmp/S1/A_out.pkl', 'rb'))
    pct = {(w['frame'], w['box']): w['dip_pct'] for w in rows}
    ses = lambda f: 'morning' if f <= 75 else ('noon' if f <= 158 else 'afternoon')
    rb = lambda a: (np.hypot(np.cos(np.radians(a)).mean(), np.sin(np.radians(a)).mean()),
                    np.degrees(np.arctan2(np.sin(np.radians(a)).mean(), np.cos(np.radians(a)).mean())) % 360)
    for s in ('morning', 'noon', 'afternoon'):
        R = [x for x in res if ses(x[0]) == s]
        sh = np.array([x[1] for x in R], float)
        print(s, 'best shift (dy,dx) median', np.median(sh, 0), 'IQR dy', np.percentile(sh[:, 0], [25, 75]), 'dx', np.percentile(sh[:, 1], [25, 75]),
              '|shift| median %.1f, energy gain median x%.2f' % (np.median(np.hypot(*sh.T)), np.median([x[3] / max(x[2], 1e-9) for x in R])))
        sang = np.degrees(np.arctan2(-sh[:, 0], sh[:, 1])) % 360
        print('  shift direction Rbar over frames (shift>=2px) %.2f mean %.0f deg' % rb(sang[np.hypot(*sh.T) >= 2]))
        R0, R1 = [], []
        for fid, (sy, sx), _, _, out in R:
            sel = [o for o in out if pct[(fid, o['box'])] > .9]
            if len(sel) < 4: continue
            R0.append(rb([o['ang0'] for o in sel])[0]); R1.append(rb([o['ang1'] for o in sel])[0])
        print('  frames n>=4 strong: %d  median Rbar at box centre %.2f -> at shifted centre %.2f; share>0.7 %.2f -> %.2f' % (
            len(R0), np.median(R0), np.median(R1), np.mean(np.array(R0) > .7), np.mean(np.array(R1) > .7)))
        a0 = np.array([o['amp0'] for x in R for o in x[4]]); a1 = np.array([o['amp1'] for x in R for o in x[4]])
        print('  dipole amplitude all targets median %.3f -> %.3f after shift' % (np.median(a0), np.median(a1)))
