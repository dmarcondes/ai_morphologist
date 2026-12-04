"""Part 2: background candidates and objects by distance to the frame border, from the stored per-frame pickles of
run_w2 (writer, 'arc') and run_lab_final (lab, 'reflect'), all frames. Writes p2_tables.md in this directory."""
import os, sys, pickle
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOTR = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOTR, 'writer', 'scripts', 'lib')); from common import *; from labels import label
H, W = 512, 640; RUNS = [('run_w2', 'writer, arc'), ('run_lab_final', 'lab, reflect')]
RADII = np.round(2.0 * 1.25 ** np.arange(13), 2); BANDS = [(0, 3), (3, 6), (6, 9), (9, 13)]; UT = [4, 6, 8]
yy, xx = np.mgrid[0:H, 0:W]; DB = np.minimum(np.minimum(yy, H - 1 - yy), np.minimum(xx, W - 1 - xx))
def czone(db, r): return np.where(db <= r, 0, np.where(db <= 2 * r, 1, 2))
def strip(db): return np.where(db < 8, 0, np.where(db < 30, 1, 2))
ZA_FULL = np.array([[np.sum(czone(DB, r) == z) for z in range(3)] for r in RADII], float)   # per radius, whole frame

def boxdist_map(boxes):
    if len(boxes) == 0: return np.full((H, W), np.inf)
    dy = np.maximum(np.maximum(boxes[:, 0, None, None] - yy, yy - boxes[:, 2, None, None]), 0)
    dx = np.maximum(np.maximum(boxes[:, 1, None, None] - xx, xx - boxes[:, 3, None, None]), 0)
    return np.hypot(dy, dx).min(0)

nr = len(RADII); C = np.zeros((2, 2, nr, 3, len(UT)))     # run, statistic, radius index, zone, threshold
ZA_BG = np.zeros((nr, 3)); NC = np.zeros((2, 2, nr, 3))   # background area per radius/zone; all background candidates
OB = np.zeros((2, 3, 6), int)   # run, strip, [bg L_sensor>=0, bg score>=0, lab2 L_sensor>=0, lab2 score>=0, unmatched answers, all bg objects]
BB = np.zeros((2, 4), int)      # run: [border boxes, border boxes found (score>=0), answered objects within 2 px of a border box, all boxes]
SA = np.array([np.mean(strip(DB) == s) for s in range(3)])
bdm = {}
for f in FRAMES:
    boxes = targets(f)[0]; bm = boxdist_map(boxes); bdm[f] = bm; bgpix = bm > 6
    for ri, r in enumerate(RADII):
        z = czone(DB, r); ZA_BG[ri] += [np.sum(bgpix & (z == k)) for k in range(3)]
    bord = np.array([b[0] <= 2 or b[1] <= 2 or b[2] >= H - 1 - 2 or b[3] >= W - 1 - 2 for b in boxes], bool) if len(boxes) else np.zeros(0, bool)
    for ri_, (run, _) in enumerate(RUNS):
        d = pickle.load(open(os.path.join(ROOTR, 'writer', 'work', run, f + '.pkl'), 'rb'))
        T = d['T']; U = d['U']; y = T[:, 0]; x = T[:, 1]; r = T[:, 2]; st = T[:, 3].astype(int)
        far = np.ones(len(T), bool)
        if len(boxes): far = np.array([box_dist(boxes, a, b).min() > 6 for a, b in zip(y, x)])
        lab = np.zeros(len(T), int); ui = U[np.arange(len(T)), st]
        need = np.nonzero(far & (ui >= min(UT)))[0]
        if len(need): lab[need] = label(f, boxes, y[need], x[need])
        dbc = np.minimum(np.minimum(y, H - 1 - y), np.minimum(x, W - 1 - x)); zc = czone(dbc, r); rix = np.array([int(np.argmin(np.abs(RADII - v))) for v in r])
        for i in np.nonzero(far)[0]:
            NC[ri_, st[i], rix[i], zc[i]] += 1
            if lab[i] == 0:
                for ti, t in enumerate(UT):
                    if ui[i] >= t: C[ri_, st[i], rix[i], zc[i], ti] += 1
        m = d['mines']; Ls = d['L_sensor']
        if len(m) == 0: continue
        oy, ox, sc = m[:, 0], m[:, 1], m[:, 2]; dbo = np.minimum(np.minimum(oy, H - 1 - oy), np.minimum(ox, W - 1 - ox)); so = strip(dbo)
        dmin = np.array([box_dist(boxes, a, b).min() for a, b in zip(oy, ox)]) if len(boxes) else np.full(len(m), np.inf)
        lo = label(f, boxes, oy, ox); bgo = (dmin > 6) & (lo == 0); l2 = (dmin > 6) & (lo == 2)
        ans = sc >= 0; found, used, tgt = match(boxes, m[ans]) if len(boxes) else (np.zeros(0, bool), np.zeros(ans.sum(), bool), None)
        for s in range(3):
            q = so == s
            OB[ri_, s] += [np.sum(bgo & q & (Ls >= 0)), np.sum(bgo & q & ans), np.sum(l2 & q & (Ls >= 0)), np.sum(l2 & q & ans),
                          np.sum(~used & (so[ans] == s)), np.sum(bgo & q)]
        if len(boxes):
            nearb = np.array([box_dist(boxes[bord], a, b).min() <= 2 if bord.any() else False for a, b in zip(oy, ox)])
            BB[ri_] += [bord.sum(), (found & bord).sum(), np.sum(nearb & ans), len(boxes)]

nf = len(FRAMES); L = []
L.append('Frames: %d (all). Candidate area: whole-frame pixels of the zone for the candidate\'s own radius (exact, per radius), x %d frames; '
         'density per band = sum over the radii of the band of count(r, zone) / area(r, zone). Column "bg-area ratio" uses instead the frame '
         'pixels more than 6 px from every box (the same exclusion as the candidates). Column "mid-r ratio" uses the whole-frame area of the band\'s middle radius for all its candidates.' % (nf, nf))
for si, sn in enumerate(['V peaks (statistic 0), U[:,0]', 'Th peaks (statistic 1), U[:,1]']):
    L.append('\n**%s**\n' % sn)
    L.append('| run | band | U >= | n (db<=r) | n (r<db<=2r) | n (db>2r) | dens/Mpx db<=r | dens r<db<=2r | dens db>2r | ratio (db<=r)/(db>2r) | ratio (r,2r]/(db>2r) | bg-area ratio (db<=r)/(db>2r) | mid-r ratio (db<=r)/(db>2r) |')
    L.append('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
    for ri_, (run, rn) in enumerate(RUNS):
        for b, (a, bb) in enumerate(BANDS):
            for ti, t in enumerate(UT):
                c = C[ri_, si, a:bb, :, ti]; n = c.sum(0)
                dens = (c / (ZA_FULL[a:bb] * nf)).sum(0) * 1e6; dbg = (c / np.maximum(ZA_BG[a:bb], 1)).sum(0) * 1e6
                mid = (a + bb) // 2; dm = n / (ZA_FULL[mid] * nf) * 1e6
                rat = lambda v, i: '%.2f' % (v[i] / v[2]) if v[2] > 0 else 'n/a'
                L.append('| %s | %d | %d | %d | %d | %d | %.1f | %.1f | %.1f | %s | %s | %s | %s |' % (rn, b, t, n[0], n[1], n[2], dens[0], dens[1], dens[2], rat(dens, 0), rat(dens, 1), rat(dbg, 0), rat(dm, 0)))
L.append('\nAll background candidates (far from boxes, any evidence), share per zone, both runs (reference: is the peak density itself uniform?):\n')
L.append('| run | statistic | band | n db<=r | n r<db<=2r | n db>2r | density ratio (db<=r)/(db>2r) |'); L.append('|---|---|---|---|---|---|---|')
for ri_, (run, rn) in enumerate(RUNS):
    for si in range(2):
        for b, (a, bb) in enumerate(BANDS):
            c = NC[ri_, si, a:bb]; n = c.sum(0); dens = (c / (ZA_FULL[a:bb] * nf)).sum(0)
            L.append('| %s | %s | %d | %d | %d | %d | %.2f |' % (rn, 'V' if si == 0 else 'Th', b, n[0], n[1], n[2], dens[0] / dens[2]))
L.append('\n**Objects** (rows of `mines`; position = founder; strips by db of the object; area share of the strip in the frame: db<8 %.4f, 8<=db<30 %.4f, db>=30 %.4f)\n' % tuple(SA))
L.append('| run | strip | area share | bg objects (all) | bg L_sensor>=0 | bg score>=0 | label-2 L_sensor>=0 | label-2 score>=0 | answers (score>=0) matching no box |')
L.append('|---|---|---|---|---|---|---|---|---|')
for ri_, (run, rn) in enumerate(RUNS):
    for s, sn in enumerate(['db<8', '8<=db<30', 'db>=30']):
        o = OB[ri_, s]; L.append('| %s | %s | %.4f | %d | %d | %d | %d | %d | %d |' % (rn, sn, SA[s], o[5], o[0], o[1], o[2], o[3], o[4]))
L.append('\nBoxes touching the border (box within 2 px of the frame edge):\n')
L.append('| run | boxes (all) | border boxes | border boxes found (score>=0, PROBLEM.md matching) | answered objects within 2 px of a border box |'); L.append('|---|---|---|---|---|')
for ri_, (run, rn) in enumerate(RUNS): L.append('| %s | %d | %d | %d | %d |' % (rn, BB[ri_, 3], BB[ri_, 0], BB[ri_, 1], BB[ri_, 2]))
open(os.path.join(HERE, 'p2_tables.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
np.savez(os.path.join(HERE, 'p2_counts.npz'), C=C, NC=NC, ZA_FULL=ZA_FULL, ZA_BG=ZA_BG, OB=OB, BB=BB)
