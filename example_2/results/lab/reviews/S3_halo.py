"""Reviewer S, round 3. Radial profile of the thermal scalar (lab's tau) around large views of some noon bodies:
is there a ring of the opposite sign just outside the rim (camera detail filter and/or thermal shadow)?
Views with box half-size >= 12 px; centre = box centre shifted by the offset (|t|<=8) that maximises |disc - far ring|;
profile in units of the box half-size r: mean tau in [0,.6], [.6,1], [1.1,1.5], [1.5,2], [2.5,3.5] minus the last (far)
ring, divided by the frame's robust sd of tau (1.4826 MAD)."""
import sys, numpy as np
D = '/lab'
sys.path.insert(0, D + '/work/r3/layout'); import layout_tools as lt
sys.path.insert(0, D + '/operators/final'); import model as M
def tau(lw):
    lw = lw.astype(np.float32); R, G, B = lw[..., 0], lw[..., 1], lw[..., 2]
    return R + G + B * np.clip((G - 160) / 60, 0, 1)
rings = [(0, .6), (.6, 1.0), (1.1, 1.5), (1.5, 2.0), (2.5, 3.5)]
sites = sys.argv[1:] or ['noon:10', 'noon:12', 'noon:13', 'noon:7', 'noon:8', 'noon:17', 'noon:15', 'noon:5', 'noon:6', 'afternoon:7', 'afternoon:12', 'morning:1', 'morning:6']
yy, xx = np.mgrid[0:512, 0:640]
for lab in sites:
    sess = lab.split(':')[0]; rows = []
    for fid in lt.frames_of_session(sess, True):
        bs = lt.box_sites(fid); t = np.load(f'{D}/data/{fid}/frame_target.npz', allow_pickle=True)
        for i, s in enumerate(bs):
            if s < 0 or lt.site_label(int(s)) != lab: continue
            y0, x0, y1, x1 = t['boxes'][i]; r = max(y1 - y0, x1 - x0) / 2 + .5
            if r < 12 or y0 < 3.6 * r or x0 < 3.6 * r or y1 > 511 - 3.6 * r or x1 > 639 - 3.6 * r: continue
            T = tau(np.load(f'{D}/data/{fid}/lwir.npy')); sd = 1.4826 * np.median(np.abs(T - np.median(T))) + 1e-6
            best = None
            for dy in range(-8, 9, 2):
                for dx in range(-8, 9, 2):
                    rho = np.hypot(yy - (y0 + y1) / 2 - dy, xx - (x0 + x1) / 2 - dx) / r
                    p = [T[(rho >= a) & (rho < b)].mean() for a, b in rings]
                    v = abs(p[0] + p[1] - 2 * p[4])
                    if best is None or v > best[0]: best = (v, p)
            p = np.array(best[1]); rows.append((p - p[4]) / sd)
    if rows:
        A = np.array(rows); med = np.median(A, 0)
        print(f'{lab:13s} n={len(A):2d}  core {med[0]:+.2f}  rim {med[1]:+.2f}  just outside {med[2]:+.2f}  1.5-2r {med[3]:+.2f}   | share of views with (just outside) of opposite sign to core: {np.mean(np.sign(A[:,2]) == -np.sign(A[:,0])):.2f}')
