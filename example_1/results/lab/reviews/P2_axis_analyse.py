"""Reviewer P, round 2 -- axis invariance study, step 2 (measurements 1 and 2, figures).
Reads only /tmp/p2/axis/cache (made by P2_axis_prep.py) and, for the figures, the raw images (memory-mapped).
Writes /tmp/p2/axis/{m1.json, m2.json, tables_*.md, prof_*.png}.  Run from the lab root: python3 -B reviews/P2_axis_analyse.py
"""
import os, json, glob
import numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve
from scipy.optimize import linear_sum_assignment

C = '/tmp/p2/axis/cache'; O = '/tmp/p2/axis'
DX = 0.1; NB = 4000; SIG = 0.3/DX            # grid 0.1 mm, 0 .. 400 mm from the chest border; smoothing sigma 0.3 mm
SH1 = int(round(15/DX)); SH2 = int(round(25/DX))
MISSED = {('w01', 'MLO'), ('w03', 'MLO'), ('w08', 'CC'), ('w09', 'CC'), ('w11', 'MLO')}
FOUND_FIG = ['w23', 'w15', 'w25', 'w31', 'w34']
VIEWS = {'CC': 'CC_recent', 'MLO': 'MLO_recent'}


def load(w, v):
    z = np.load(f'{C}/{w}_{VIEWS[v]}.npz')
    d = {k: z[k] for k in z.files if not k.startswith('c')}
    d['w'] = w; d['v'] = v; d['px'] = float(d['px']); d['side'] = int(d['side']); d['xnip'] = float(d['xnip'])
    d['W'] = int(d['shape'][1]); d['H'] = int(d['shape'][0])
    d['comps'] = []
    for k in range(int(z['ncomp'])):
        c = {kk: z[f'c{k}_{kk}'] for kk in ['box', 'comp', 'dil', 'area', 'cy', 'cx', 'op_hit']}
        c['cy'] = float(c['cy']); c['cx'] = float(c['cx']); c['op_hit'] = bool(c['op_hit'])
        d['comps'].append(c)
    f = d.pop('iflag').astype(bool); iy, ix, iv = d.pop('iy'), d.pop('ix'), d.pop('iv')
    d['I'] = (iy[f].astype(np.int64), ix[f].astype(np.int64), iv[f].astype(np.float64)*d['px']**2)
    d['Ilit'] = (iy, ix, (iv*np.float32(d['px']**2)).astype(np.float32))     # int16 / float32 to save memory
    py, pxx = d.pop('py'), d.pop('pxx')
    d['P'] = (py.astype(np.int64), pxx.astype(np.int64), np.full(len(py), d['px']**2))
    return d


def xch(d, col):
    """chest-frame coordinate (mm) of the centre of image column col."""
    return (np.asarray(col)+0.5)*d['px'] if d['side'] == 1 else (d['W']-np.asarray(col)-0.5)*d['px']


def inside(c, y, x, key='dil'):
    y0, y1, x0, x1 = c['box']; m = (y >= y0) & (y < y1) & (x >= x0) & (x < x1)
    out = np.zeros(len(y), bool); out[m] = c[key][y[m]-y0, x[m]-x0]
    return out


def colprof(d, cols, wts):
    """exact column-overlap resampling of a column mass function onto the 0.1 mm chest-frame grid, then Gaussian 0.3 mm."""
    m = np.bincount(cols, weights=wts, minlength=d['W']).astype(float)
    if d['side'] == -1: m = m[::-1]
    E = np.concatenate([[0], np.cumsum(m)]); pos = np.arange(d['W']+1)*d['px']
    p = np.diff(np.interp(np.arange(NB+1)*DX, pos, E))
    return ndi.gaussian_filter1d(p, SIG, mode='constant')


def region_prof(d, c, kind):
    y, x, wv = d[kind]; s = inside(c, y, x)
    return colprof(d, x[s], wv[s]), float(wv[s].sum()), (y[s], x[s], wv[s])


def ccor(p1, p2, lo, hi):
    """cosine NCC: r(s) = sum p1(x) p2(x+s) / |p1||p2| for integer bin shifts s in [lo, hi]. Returns shifts, r."""
    n1, n2 = np.linalg.norm(p1), np.linalg.norm(p2)
    full = fftconvolve(p2, p1[::-1], mode='full')       # index k <-> s = k-(N-1)
    s = np.arange(lo, hi+1); r = full[s+NB-1]/(n1*n2+1e-30)
    return s, r


def centroid(p): return float((np.arange(NB)*p).sum()/max(p.sum(), 1e-30))


def shift_to(p, sbins):
    q = np.zeros_like(p); sbins = int(sbins)
    if sbins >= 0: q[sbins:] = p[:NB-sbins]
    else: q[:NB+sbins] = p[-sbins:]
    return q


def best(p1, p2, lo, hi):
    s, r = ccor(p1, p2, lo, hi); i = int(np.argmax(r)); return float(r[i]), int(s[i])


def shape_rho(pc, pm, mirror=False, full=False):
    """shape-only: pm (optionally mirrored about its centroid) moved so its centroid is pc's, then max over +-15 mm."""
    q = pm[::-1].copy() if mirror else pm
    d0 = int(round(centroid(pc)-centroid(q))); q = shift_to(q, d0)
    r, sres = best(pc, q, -SH1, SH1)
    return (r, sres-d0) if full else r


def splat(t, wts):
    """linear splatting of points at coordinates t (mm) on the 0.1 mm grid (with offset so all fit), Gaussian 0.3 mm."""
    u = t/DX; i0 = np.floor(u).astype(int); f = u-i0
    p = np.zeros(NB+2); ok = (i0 >= 0) & (i0 < NB)
    np.add.at(p, i0[ok], wts[ok]*(1-f[ok])); np.add.at(p, i0[ok]+1, wts[ok]*f[ok])
    return ndi.gaussian_filter1d(p[:NB], SIG, mode='constant')


# ---------------------------------------------------------------------------------------------------- pairs
def build():
    ws = sorted({os.path.basename(f)[:3] for f in glob.glob(f'{C}/*_CC_recent.npz') if os.path.exists(f.replace('_CC_', '_MLO_'))})
    data = {w: {v: load(w, v) for v in VIEWS} for w in ws}
    pairs = []; notes = []
    for w in ws:
        cc, ml = data[w]['CC'], data[w]['MLO']
        uc = [cc['xnip']-float(xch(cc, c['cx'])) for c in cc['comps']]
        um = [ml['xnip']-float(xch(ml, c['cx'])) for c in ml['comps']]
        if not uc or not um:
            if uc or um: notes.append(f'{w}: regions CC={len(uc)} MLO={len(um)} -> no pair (only one view outlined)')
            continue
        if len(uc) == 1 and len(um) == 1:
            pairs.append((w, 0, 0, 'single')); continue
        Dm = np.abs(np.subtract.outer(uc, um)); ri, ci = linear_sum_assignment(Dm)
        alt = Dm.copy(); amb = []
        for i, j in zip(ri, ci):
            others = [Dm[i, jj] for jj in range(len(um)) if jj != j]
            amb.append(f'CC{i}(u={uc[i]:.1f})-MLO{j}(u={um[j]:.1f}) |du|={Dm[i, j]:.1f} mm, next best {min(others):.1f}' if others else '')
            pairs.append((w, int(i), int(j), 'assigned'))
        notes.append(f'{w}: {len(uc)} CC x {len(um)} MLO regions, paired by column distance from nipple (Hungarian on |du|): ' + '; '.join(amb))
    return data, pairs, notes


def main():
    data, pairs, notes = build()
    # global I/P conversion (only for the amplitude window of P templates): median over all regions of I mass / P mass
    ratios = []
    for w in data:
        for v in VIEWS:
            d = data[w][v]
            for c in d['comps']:
                mi = region_prof(d, c, 'I')[1]; mp = region_prof(d, c, 'P')[1]
                if mp > 0 and mi > 0: ratios.append(mi/mp)
    kIP = float(np.median(ratios))
    # ------------------------------------------------------------------------------------------ measurement 1
    prof = {}
    for (w, i, j, how) in pairs:
        for kind in ['I', 'P', 'Ilit']:
            prof[(w, i, j, kind)] = (region_prof(data[w]['CC'], data[w]['CC']['comps'][i], kind),
                                     region_prof(data[w]['MLO'], data[w]['MLO']['comps'][j], kind))
    # MLO profiles of every target region of every woman (for control b), CC profiles (null of part 2)
    allm = {kind: [(w, k, region_prof(data[w]['MLO'], c, kind)[0]) for w in data for k, c in enumerate(data[w]['MLO']['comps'])]
            for kind in ['I', 'P', 'Ilit']}
    M1 = []
    angs = np.arange(-40, 41, 10)
    for (w, i, j, how) in pairs:
        cc, ml = data[w]['CC'], data[w]['MLO']; c1, c2 = cc['comps'][i], ml['comps'][j]
        s0 = int(round((ml['xnip']-cc['xnip'])/DX))       # shift that keeps the distance from the nipple
        row = dict(w=w, ci=i, mj=j, how=how, op_cc=c1['op_hit'], op_mlo=c2['op_hit'],
                   u_cc=cc['xnip']-float(xch(cc, c1['cx'])), u_mlo=ml['xnip']-float(xch(ml, c2['cx'])),
                   x_cc=float(xch(cc, c1['cx'])), x_mlo=float(xch(ml, c2['cx'])), dnip=(ml['xnip']-cc['xnip']))
        for kind in ['I', 'P', 'Ilit']:
            (pc, mc_, ptc), (pm, mm_, ptm) = prof[(w, i, j, kind)]
            R = {}
            if pc.sum() <= 0 or pm.sum() <= 0:
                row[kind] = dict(empty=True, mass_cc=mc_, mass_mlo=mm_); continue
            R['rho'], sb = best(pc, pm, -SH1, SH1); R['shift_mm'] = sb*DX
            R['shift_nip_mm'] = (ml['xnip']-cc['xnip']) - sb*DX            # u_MLO - u_CC implied by the best shift
            R['edge'] = abs(sb) == SH1
            R['rho_nip'], sbn = best(pc, pm, s0-SH1, s0+SH1); R['shift_nipframe_mm'] = (sbn-s0)*DX
            R['rho_c'], sc = shape_rho(pc, pm, full=True); R['rho_mir'] = shape_rho(pc, pm, mirror=True)
            R['shift_c_mm'] = sc*DX; R['shift_c_nip_mm'] = (ml['xnip']-cc['xnip']) - sc*DX
            oth = [shape_rho(pc, p) for (ww, k, p) in allm[kind] if ww != w and p.sum() > 0]
            othpos = [best(pc, p, -SH1, SH1)[0] for (ww, k, p) in allm[kind] if ww != w and p.sum() > 0]
            R['n_oth'] = len(oth); R['oth_med'] = float(np.median(oth)); R['oth_max'] = float(np.max(oth))
            R['rank_c'] = 1+int(np.sum(np.array(oth) > R['rho_c']))
            R['othpos_med'] = float(np.median(othpos)); R['othpos_max'] = float(np.max(othpos))
            R['rank_pos'] = 1+int(np.sum(np.array(othpos) > R['rho']))
            R['oth_all'] = oth
            R['mass_cc'] = mc_; R['mass_mlo'] = mm_; R['ratio'] = mc_/mm_
            if kind in ('I', 'P'):
                # (c) rotated axis in the MLO image: t = x cos(a) + y sin(a), x chest-frame mm, y = row mm (a > 0 tilts towards larger rows)
                yC, xC, wC = ptc; yM, xM, wM = ptm
                pcs = splat(xch(cc, xC)+50, wC)
                ra = []
                for a in angs:
                    t = xch(ml, xM)*np.cos(np.deg2rad(a)) + yM*ml['px']*np.sin(np.deg2rad(a))
                    t = t - t.mean() + (xch(cc, xC)+50).mean()
                    ra.append(shape_rho(pcs, splat(t, wM)))
                R['rot'] = [float(x) for x in ra]; R['rot_best'] = int(angs[int(np.argmax(ra))])
            row[kind] = R
        for v, d, c in [('cc', cc, c1), ('mlo', ml, c2)]:
            st = d['strokes']; an = d['ans']
            row[f'strokes_{v}'] = int(inside(c, st[:, 0].astype(int), st[:, 1].astype(int), 'comp').sum()) if len(st) else 0
            row[f'ans_{v}'] = int(inside(c, an[:, 0].astype(int), an[:, 1].astype(int), 'comp').sum()) if len(an) else 0
            row[f'area_{v}_mm2'] = float(c['area'])*d['px']**2
            row[f'paintpx_{v}'] = int(inside(c, d['P'][0], d['P'][1], 'comp').sum())
        M1.append(row)
    # ------------------------------------------------------------------------------------------ measurement 2
    rng = np.random.default_rng(20261122)
    strips = {}
    def strip_matrix(d):
        key = (d['w'], d['v'])
        if key in strips: return strips[key]
        y, x, wv = d['I']; r = np.floor(y*d['px']/1.0).astype(int); ns = int(np.ceil(d['H']*d['px']))
        A = np.zeros((ns, d['W'])); np.add.at(A, (r, x), wv)
        if d['side'] == -1: A = A[:, ::-1]
        E = np.concatenate([np.zeros((ns, 1)), np.cumsum(A, 1)], 1); pos = np.arange(d['W']+1)*d['px']; g = np.arange(NB+1)*DX
        S = np.diff(np.stack([np.interp(g, pos, e) for e in E]), axis=1)
        rb = d['rows']; rr = (int(np.floor(rb[0]*d['px'])), int(np.ceil(rb[1]*d['px'])))
        strips[key] = (S.astype(np.float32), rr); return strips[key]

    def template(d, c, kind):
        p = region_prof(d, c, kind)[0]
        if kind == 'P': p = p*kIP
        cols = np.nonzero(c['dil'].any(0))[0]+c['box'][2]; xs = xch(d, cols)
        b0 = int(np.floor(xs.min()/DX)); b1 = int(np.ceil(xs.max()/DX))+1
        return p[b0:b1], b0, b1

    def search(dB, t, b0, b1, base, h, target=None):
        S, (r0, r1) = strip_matrix(dB)
        n = len(t); tc = t-t.mean(); tn = np.sqrt((tc**2).sum())
        if tn <= 0: return None
        starts = np.arange(r0, max(r1-h, r0)+1)
        cs = np.cumsum(np.vstack([np.zeros((1, NB)), S]), 0)
        Wp = cs[np.minimum(starts+h, len(S))] - cs[starts]
        Wp = ndi.gaussian_filter1d(Wp, SIG, axis=1, mode='constant')
        sh = np.arange(base-SH2, base+SH2+1)
        lo = b0+sh; ok = (lo >= 0) & (lo+n <= NB); sh = sh[ok]; lo = lo[ok]
        if len(sh) == 0: return dict(n=0, top=None, rank=None, out_of_grid=True)
        num = fftconvolve(Wp, tc[::-1][None, :], mode='valid', axes=1)[:, lo]       # sum tc * seg, seg starting at lo
        c1 = np.concatenate([np.zeros((len(Wp), 1)), np.cumsum(Wp, 1)], 1); c2 = np.concatenate([np.zeros((len(Wp), 1)), np.cumsum(Wp**2, 1)], 1)
        s1 = c1[:, lo+n]-c1[:, lo]; s2 = c2[:, lo+n]-c2[:, lo]
        var = s2 - s1**2/n
        valid = var > 1e-12*max(var.max(), 1e-30)
        ncc = np.where(valid, num/(tn*np.sqrt(np.maximum(var, 1e-300))), -np.inf)
        amp = num/(tn**2)
        lm = (ncc == ndi.maximum_filter(ncc, size=(3, 21), mode='constant', cval=-np.inf)) & valid & (ncc > 0)
        cand = lm & (amp >= 1/3) & (amp <= 3)
        ii, jj = np.nonzero(cand); order = np.argsort(-ncc[ii, jj]); ii, jj = ii[order], jj[order]
        res = dict(n=int(len(ii)))
        if len(ii) == 0: res.update(top=None, rank=None); return res
        # candidate box centre in pixels of B
        rowc = (starts[ii]+h/2)/dB['px']
        xc = (b0+sh[jj]+n/2)*DX
        colc = xc/dB['px']-0.5 if dB['side'] == 1 else dB['W']-xc/dB['px']-0.5
        res['top'] = float(ncc[ii[0], jj[0]]); res['top_rc'] = (float(rowc[0]), float(colc[0])); res['top_shift'] = float((sh[jj[0]]-base)*DX)
        res['top_amp'] = float(amp[ii[0], jj[0]])
        if target is not None:
            m = np.zeros(len(ii), bool); D_ = target['dil']; y0, y1, x0, x1 = target['box']
            ys, xs = np.nonzero(D_); by0, by1, bx0, bx1 = ys.min()+y0, ys.max()+y0, xs.min()+x0, xs.max()+x0
            m = (rowc >= by0) & (rowc <= by1) & (colc >= bx0) & (colc <= bx1)
            hit = np.nonzero(m)[0]
            res['rank'] = int(hit[0]+1) if len(hit) else None
            res['hit_ncc'] = float(ncc[ii[hit[0]], jj[hit[0]]]) if len(hit) else None
            res['top_is_hit'] = bool(m[0])
            res['n_hit'] = int(m.sum())
        return res

    M2 = []
    for (w, i, j, how) in pairs:
        for A_, B_, ia, ib in [('CC', 'MLO', i, j), ('MLO', 'CC', j, i)]:
            dA, dB = data[w][A_], data[w][B_]; cA, cB = dA['comps'][ia], dB['comps'][ib]
            pool = [(ww, k) for ww in data if ww != w for k in range(len(data[ww][A_]['comps']))]
            nul = [pool[q] for q in rng.choice(len(pool), 3, replace=False)]
            for kind in ['I', 'P']:
                t, b0, b1 = template(dA, cA, kind)
                for frame in ['nip', 'chest']:
                    base = int(round((dB['xnip']-dA['xnip'])/DX)) if frame == 'nip' else 0
                    for h in [5, 10, 20]:
                        r = search(dB, t, b0, b1, base, h, cB)
                        if r is None: continue
                        nv = []
                        for (ww, k) in nul:
                            dO = data[ww][A_]; to, o0, o1 = template(dO, dO['comps'][k], kind)
                            bo = int(round((dB['xnip']-dO['xnip'])/DX)) if frame == 'nip' else 0
                            ro = search(dB, to, o0, o1, bo, h)
                            nv.append(ro['top'] if ro and ro.get('top') is not None else None)
                        r.update(w=w, pair=f'{i}-{j}', A=A_, B=B_, kind=kind, frame=frame, h=h, null=nv, null_ids=[f'{a}{b}' for a, b in nul],
                                 missed=(w, B_) in MISSED)
                        M2.append(r)
    json.dump(dict(pairs=pairs, notes=notes, kIP=kIP, M1=M1), open(f'{O}/m1.json', 'w'), indent=1, default=float)
    json.dump(M2, open(f'{O}/m2.json', 'w'), indent=1, default=float)
    print('done', len(pairs), 'pairs', len(M2), 'searches')


if __name__ == '__main__':
    main()
