# r2_errors.py <run dir> [opdir=work/r2/op_F] [grtag=x1] : every error of a run on the recent images, with what the operator's own logs say of it.
# False region: final score, the group (k objects, radius, expected mu), single-view score before the time rules, whether a pair lifted it,
#   the registration of the two exams (NFA, landmarks), the registered rule's counts, painted strokes and answers inside its disc.
# Missed target: every group of the image within 2 mm of the target (run with time rules off = INFO) and what removed it.
import sys, json, pickle, math, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, 'work/lab'); sys.path.insert(0, 'work/scripts')
from evalreg import targets
from r2_eval import load, answers, status, IM, WOMEN
R = load(sys.argv[1]); ans = answers(R)
OPDIR = sys.argv[2] if len(sys.argv) > 2 else 'work/r2/op_F'; GRTAG = sys.argv[3] if len(sys.argv) > 3 else 'x1'
import importlib.util
sys.path.insert(0, OPDIR); _sp = importlib.util.spec_from_file_location('r2_operator', f'{OPDIR}/operator.py'); op = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(op)
def single_groups(w, im, px):         # the single-image candidate groups of the image (operator.analyse on the cached grains), before time and pairs
    G = pickle.load(open(f'work/r2/gr_{GRTAG}/{w}.pkl', 'rb')); op.grains = lambda a, px=0.07: G[im]
    return op.analyse(np.load(f'data/{w}/{im}.npy'), px)['regions']
def near(L, cy, cx, tol=30): return [t for t in L if math.hypot(t[-3 if False else 0]-cy, t[1]-cx) <= tol]
for w in WOMEN:
    for im in IM[:2]:
        n, st = status(w, im, ans[(w, im)]); r = R[w]; px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        info = r['groups'].get(im, []); log = r['log'].get(im, {}); dis = r['dismissed'].get(im, [])
        reg = log.get('reg'); regtxt = 'no registration' if reg is None else 'registration NFA %.2g (%d landmarks, %.0f deg)' % (reg[0], reg[1], math.degrees(reg[2]))
        tg = np.load(f'data/{w}/{im}_target.npz'); mm = tg['mc_mask'] > 0
        mc = np.asarray(r[im]['mc']).reshape(-1, 3); mc = mc[mc[:, 2] >= r[im]['mc_threshold']]
        seen = set(); sg = None
        for (cy, cx, sc), s in sorted(zip(ans[(w, im)], st), key=lambda t: -t[0][2]):
            if s >= 0 and s not in seen: seen.add(s); continue
            if sg is None: sg = single_groups(w, im, px)
            g = min(sg, key=lambda t: math.hypot(t['cy']-cy, t['cx']-cx)) if sg else None
            txt = f'FALSE {w} {im} ({cy:.0f},{cx:.0f}) final {sc:.2f}'
            if s >= 0: txt += ' [second answer in a target already found]'
            if g is not None and math.hypot(g['cy']-cy, g['cx']-cx) <= 30:
                alone = g['score']-math.log10(2/op.E_SINGLE); g = (g['cy'], g['cx'], g['score'], g['k'], g['mu'], g['s'], g['r'])
                txt += ' | group k %d r %.1f mm s %.1f mu %.2f | single-image score %.2f, alone %.2f%s' % (g[3], g[6], g[5], g[4], g[2], alone, ' -> LIFTED BY A PAIR' if sc > alone+1e-6 else '')
            else: g = None; txt += ' | single new body (K10): ' + '; '.join('(%.0f,%.0f) %.2f mm2 score %.2f' % t[:4] for t in log.get('new', []) if math.hypot(t[0]-cy, t[1]-cx) <= 30)
            lg = [t for t in log.get('groups', []) if math.hypot(t[0]-cy, t[1]-cx) <= 30]
            if lg: t = lg[0]; txt += ' | registered rule: old %d new %d gone %d' % (t[4]['n_old'], t[4]['n_new'], t[4]['n_gone'])
            for d in dis: txt += " | (the frame rule '%s' removed the group (%.0f,%.0f) %.2f of this image)" % d
            rad = max(g[6] if g is not None else 2.0, 2.0)/px; yy, xx = np.ogrid[:mm.shape[0], :mm.shape[1]]
            disc = (yy-cy)**2+(xx-cx)**2 <= rad*rad; nst = ndi.label(mm & disc, structure=np.ones((3, 3)))[1]
            inside = mc[np.hypot(mc[:, 0]-cy, mc[:, 1]-cx) <= rad]
            dm = ndi.distance_transform_edt(~mm) if mm.any() else np.full(mm.shape, 1e9)
            onp = int((dm[np.clip(inside[:, 0].round().astype(int), 0, mm.shape[0]-1), np.clip(inside[:, 1].round().astype(int), 0, mm.shape[1]-1)] <= 4).sum())
            txt += f' | {regtxt} | in its disc: {nst} painted strokes, {len(inside)} answers ({onp} on paint) | border distance {min(cy, cx, mm.shape[0]-cy, mm.shape[1]-cx)*px:.0f} mm'
            print(txt)
        ntg, dts = targets(w, im)
        for j in range(ntg):
            if j in set(st): continue
            yx = dts[j].yx.astype(int); c = yx.mean(0); tm = np.zeros(mm.shape, bool); tm[yx[:, 0], yx[:, 1]] = True
            txt = f'MISS  {w} {im} target at ({c[0]:.0f},{c[1]:.0f}), {ndi.label(mm & tm, structure=np.ones((3, 3)))[1]} painted strokes | {regtxt}'
            cand = [t for t in info if dts[j][int(round(t[0])), int(round(t[1]))] <= 2.0]
            if not cand: txt += ' | no group of the image within 2 mm of the target'
            for t in cand:
                txt += ' | group (%.0f,%.0f) k %d r %.1f mm, score without the time rules %.2f' % (t[0], t[1], t[3], t[6], t[2])
                for d in dis:
                    if math.hypot(d[1]-t[0], d[2]-t[1]) <= 30: txt += f", removed by the frame rule '{d[0]}'"
                for l in log.get('groups', []):
                    if math.hypot(l[0]-t[0], l[1]-t[1]) <= 30: txt += ', registered rule: %s (old %d new %d gone %d)' % ('UNCHANGED -> removed' if l[3] else 'changed -> kept', l[4]['n_old'], l[4]['n_new'], l[4]['n_gone'])
            print(txt)
