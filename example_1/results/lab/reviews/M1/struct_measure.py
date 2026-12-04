# Reviewer M, round 1. struct_measure.py -> /tmp/reviewM/struct/regions.pkl
# For every answer region of /tmp/reviewM/out/base.json: members, OBJECTS (1), ALIGNMENT (2), ARMS (3), paint. Measures only.
# Members: the referee's definition (alive & S >= s & dskin >= 6 & distance to the centroid (cy, cx) <= r) is checked against
# the operator's own member list (groups.regions 'mem', recomputed from the cached grain table, as harness.py does);
# the measurements use the operator's member list (identical to the referee's set whenever the two agree).
import sys, os, json, pickle, importlib.util
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull
OP = '/tmp/reviewM/op'; LAB = '/lab'; CACHE = '/tmp/reviewM/cache'; OUT = '/tmp/reviewM/struct'
sys.path.insert(0, OP)
spec = importlib.util.spec_from_file_location('op_struct', os.path.join(OP, 'operator.py'))
op = importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
import particles
from detect import C
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; WOMEN = [f'w{i:02d}' for i in range(1, 39)]
rng = np.random.default_rng(12345); NMC = 20000

# ---------------------------------------------------------------- (2) alignment
def wl(P):
    """P (..., k, 2): strip width / length of the PCA line through the centroid."""
    Q = P - P.mean(-2, keepdims=True)
    sxx = (Q[..., 0]**2).mean(-1); syy = (Q[..., 1]**2).mean(-1); sxy = (Q[..., 0]*Q[..., 1]).mean(-1)
    th = 0.5*np.arctan2(2*sxy, sxx-syy)                                  # major axis direction
    u = np.stack([np.cos(th), np.sin(th)], -1)
    t = (Q*u[..., None, :]).sum(-1); d = Q[..., 0]*(-u[..., None, 1]) + Q[..., 1]*u[..., None, 0]
    return 2*np.abs(d).max(-1)/np.maximum(t.max(-1)-t.min(-1), 1e-12), d

def disc_pts(n, k):
    r = np.sqrt(rng.random((n, k))); a = 2*np.pi*rng.random((n, k))
    return np.stack([r*np.cos(a), r*np.sin(a)], -1)

NULL = {}; NULLF = {}
def null(k):
    if k not in NULL: NULL[k] = wl(disc_pts(NMC, k))[0]
    return NULL[k]

def null_fair(k):
    """k uniform points, the farthest from their PCA line removed, w/l of the k-1 others."""
    if k not in NULLF:
        P = disc_pts(NMC, k); _, d = wl(P); j = np.abs(d).argmax(-1)
        keep = np.ones((NMC, k), bool); keep[np.arange(NMC), j] = False
        NULLF[k] = wl(P[keep].reshape(NMC, k-1, 2))[0]
    return NULLF[k]

def alignment(Pmm):
    k = len(Pmm); r = dict()
    ratio, d = wl(Pmm); r['wl'] = float(ratio); r['p_line'] = float((null(k) <= ratio).mean())
    Q = Pmm - Pmm.mean(0); th = 0.5*np.arctan2(2*(Q[:, 0]*Q[:, 1]).mean(), (Q[:, 0]**2).mean()-(Q[:, 1]**2).mean())
    t = Q @ np.array([np.cos(th), np.sin(th)]); r['w_mm'] = float(2*np.abs(d).max()); r['l_mm'] = float(t.max()-t.min())
    if k >= 5:
        P2 = np.delete(Pmm, int(np.abs(d).argmax()), 0); ratio2 = float(wl(P2)[0])
        r['wl_drop1'] = ratio2; r['p_line_drop1'] = float((null(k-1) <= ratio2).mean())
        r['p_line_drop1_fair'] = float((null_fair(k) <= ratio2).mean())
    else:
        r['wl_drop1'] = r['p_line_drop1'] = r['p_line_drop1_fair'] = np.nan
    return r

# ---------------------------------------------------------------- (1) objects
def disc(rad_px):
    n = int(np.ceil(rad_px)); y, x = np.mgrid[-n:n+1, -n:n+1]; return y, x, (y*y+x*x) <= rad_px*rad_px

def feret(pix):
    """max Feret diameter (px) from the convex hull of the pixel squares' corners."""
    cor = (pix[:, None, :] + np.array([[-.5, -.5], [-.5, .5], [.5, -.5], [.5, .5]])[None]).reshape(-1, 2)
    cor = np.unique(cor, axis=0)
    try: h = cor[ConvexHull(cor).vertices]
    except Exception: h = cor
    dd = np.hypot(*(h[:, None, :]-h[None, :, :]).transpose(2, 0, 1)); return float(dd.max())

def objects(I, loc, px):
    """I smoothed crop, loc (k,2) int member positions in the crop. Returns per-member dicts + k_obj + components."""
    H, W = I.shape; y2, x2, d2 = disc(0.2/px); R5 = 5.0/px; y5, x5, d5 = disc(R5); n5 = y5.shape[0]//2
    # window boundary pixels: inside the disc but with an 8-neighbour outside it
    edge5 = d5 & ~ndi.binary_erosion(d5, np.ones((3, 3)), border_value=0)
    comps = []; mem = []
    for (yy, xx) in loc:
        ys = np.clip(yy+y2[d2], 0, H-1); xs = np.clip(xx+x2[d2], 0, W-1); vals = I[ys, xs]; j = int(vals.argmax())
        v = float(vals[j]); my, mx = int(ys[j]), int(xs[j])
        Y = yy+y5; X = xx+x5; inside = d5 & (Y >= 0) & (Y < H) & (X >= 0) & (X < W)
        win = np.full(d5.shape, -np.inf); win[inside] = I[Y[inside], X[inside]]
        b = float(np.percentile(win[inside], 20)); thr = (v+b)/2
        lab, _ = ndi.label(win >= thr, structure=np.ones((3, 3)))
        L = lab[my-yy+n5, mx-xx+n5]; cm = lab == L
        border = edge5 | (d5 & ~inside) | ~ndi.binary_erosion(inside, np.ones((3, 3)), border_value=0) & inside
        pix = np.argwhere(cm)
        mem.append(dict(v=v, b=b, eqd=float(np.sqrt(4*cm.sum()/np.pi))*px, feret=feret(pix)*px, open=bool((cm & border).any()),
                        area_px=int(cm.sum())))
        comps.append((yy-n5, xx-n5, cm))                                 # component in crop coords (offset, mask)
    k = len(loc); par = list(range(k))
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for i in range(k):
        oy, ox, cm = comps[i]
        for j in range(k):
            if i == j: continue
            yy, xx = loc[j][0]-oy, loc[j][1]-ox
            if 0 <= yy < cm.shape[0] and 0 <= xx < cm.shape[1] and cm[yy, xx]: par[find(i)] = find(j)
    kobj = len({find(i) for i in range(k)})
    return mem, kobj, comps

# ---------------------------------------------------------------- (3) arms
TH = np.deg2rad(np.arange(16)*22.5); DIST = np.round(np.arange(0.6, 2.5001, 0.1), 2)

def arms(J, locf, px):
    H, W = J.shape; out = []
    ra, rb = 0.6/px, 2.5/px; n = int(np.ceil(rb)); yy, xx = np.mgrid[-n:n+1, -n:n+1]; rr = np.hypot(yy, xx); ann = (rr >= ra) & (rr <= rb)
    for (y, x) in locf:
        top = float(ndi.map_coordinates(J, [[y], [x]], order=1)[0])
        Y = np.clip(int(y)+yy[ann], 0, H-1); X = np.clip(int(x)+xx[ann], 0, W-1); bg = float(np.percentile(J[Y, X], 20))
        py = y + np.sin(TH)[:, None]*DIST[None]/px; pxx = x + np.cos(TH)[:, None]*DIST[None]/px
        P = ndi.map_coordinates(J, [py.ravel(), pxx.ravel()], order=1, mode='nearest').reshape(16, -1)
        den = top-bg
        a = (np.median(P, 1)-bg)/den if den > 0 else np.full(16, np.nan)
        if den > 0:
            lm = (a > np.roll(a, 1)) & (a >= np.roll(a, -1)) & (a >= 0.35)
            idx = np.nonzero(lm)[0]; na = len(idx)
            opp = any(min(abs(TH[i]-TH[j]), 2*np.pi-abs(TH[i]-TH[j])) >= np.deg2rad(135) for i in idx for j in idx if i < j)
        else:
            idx = np.zeros(0, int); na = 0; opp = False
        cls = 'isolated' if na == 0 else 'end' if na == 1 else 'line' if (na == 2 and opp) else 'node'
        out.append(dict(top=top, bg=bg, a=a, n_arms=int(na), opposite=bool(opp), cls=cls, arm_dirs=(idx*22.5).tolist(), bad=den <= 0))
    return out

# ---------------------------------------------------------------- main
def main():
    base = json.load(open('/tmp/reviewM/out/base.json')); rows = []
    for w in WOMEN:
        for im in IM:
            regs = base['women'][w][im]['regs']
            if not regs: continue
            c = pickle.load(open(f'{CACHE}/{w}_{im}.pkl', 'rb')); o = c['o']; px = float(c['px'])
            S, alive, _ = particles.particles(o); S = particles.evidence(o, S)
            op.grains = lambda a, px=0.07, _c=c: (_c['o'], _c['geo'])
            an = op.analyse(None, px)
            a = np.load(f'{LAB}/data/{w}/{im}.npy'); tg = np.load(f'{LAB}/data/{w}/{im}_target.npz')
            rm = tg['region_mask']; mc = tg['mc_mask']; has_paint = bool(mc.any())
            dtr = ndi.distance_transform_edt(~rm)*px if (im.endswith('recent') and rm.any()) else None
            for (cy, cx, fin, sing, k, s, r) in regs:
                k = int(k)
                # referee's member definition
                dist = np.hypot(o[:, 0]-cy, o[:, 1]-cx)*px
                ref = np.nonzero(alive & (S >= s) & (o[:, C['dskin']] >= 6) & (dist <= r))[0]
                g = [g for g in an['regions'] if abs(g['cy']-cy) < 0.01 and abs(g['cx']-cx) < 0.01]
                opm = np.array(sorted(g[0]['mem'])) if g else None
                memb = opm if opm is not None else ref
                if im.endswith('prior'): cls = 'PRIOR'
                else: cls = 'TARGET' if (dtr is not None and dtr[int(round(cy)), int(round(cx))] <= 2.0) else 'FALSE'
                # crop
                hw = int(np.ceil((r+8.0)/px)); y0 = max(int(cy)-hw, 0); x0 = max(int(cx)-hw, 0)
                y1 = min(int(cy)+hw+1, a.shape[0]); x1 = min(int(cx)+hw+1, a.shape[1])
                raw = a[y0:y1, x0:x1].astype(np.float64)
                I1 = ndi.gaussian_filter(raw, 1.0); J = ndi.gaussian_filter(raw, 0.15/px)
                loc = np.c_[o[memb, 0]-y0, o[memb, 1]-x0].round().astype(int)
                mem1, kobj, comps = objects(I1, loc, px)
                arm = arms(J, np.c_[o[memb, 0]-y0, o[memb, 1]-x0].astype(float), px)
                Pmm = o[memb][:, :2]*px; al = alignment(Pmm)
                dmc = ndi.distance_transform_edt(~mc[y0:y1, x0:x1]) if has_paint else None
                near = [bool(dmc is not None and dmc[l[0], l[1]] <= 4) for l in loc]
                fe = np.array([m['feret'] for m in mem1]); cl = [m['cls'] for m in arm]
                row = dict(woman=w, image=im, cls=cls, cy=cy, cx=cx, final=fin, single=sing, k=k, s=s, r=r, px=px,
                           k_ref=len(ref), ref_eq_op=(opm is not None and set(ref.tolist()) == set(opm.tolist())), op_found=opm is not None,
                           k_used=len(memb), k_obj=kobj, kobj_frac=kobj/len(memb), feret_max=float(fe.max()), n_feret15=int((fe >= 1.5).sum()),
                           n_open=int(sum(m['open'] for m in mem1)), eqd_med=float(np.median([m['eqd'] for m in mem1])),
                           frac_node=cl.count('node')/len(cl), frac_line=cl.count('line')/len(cl), frac_isolated=cl.count('isolated')/len(cl),
                           frac_end=cl.count('end')/len(cl), n_arm_bad=int(sum(m['bad'] for m in arm)),
                           frac_paint=float(np.mean(near)), has_paint=has_paint, **al)
                det = dict(row=row, crop=(y0, x0), I1=I1.astype(np.float32), loc=loc, mem1=mem1, comps=comps, arm=arm, memb=memb)
                rows.append(det)
                print(w, im, cls, k, len(ref), row['ref_eq_op'], kobj, round(row['feret_max'], 2), round(al['p_line'], 4), cl, flush=True)
            del a, tg, rm, mc, dtr
    pickle.dump(rows, open(f'{OUT}/regions.pkl', 'wb'))

if __name__ == '__main__':
    main()
