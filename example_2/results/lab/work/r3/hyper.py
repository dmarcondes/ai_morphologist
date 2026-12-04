"""Round-3 estimates of the parameters the model takes from the dev targets (kind E), as functions of a set of frames
(so that each can be estimated on two sessions and applied to the third). The population is the physical mines in
view: the sites of the (repaired) session layouts, boxed or not, in registered frames.
  prior of a, q per state (candidate mixture)   cand_priors(res, fids, which)
  candidates per mine c                         cand_per_mine(res, fids)
  prior of a, q and law of the number of candidates per band (object mixture)   obj_priors(res, fids, which)
  spacing laws                                  spacing_laws(res, fids, P)
Runs must be made with keep=True (candidates kept)."""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lab, labels
def _ml(u, um, iters=200):
    """zero-inflated Lehmann law by maximum likelihood: shows with probability q, then u - um ~ Exp(a)"""
    a = 0.2; q = 0.8; e = np.maximum(u - um, 0)
    for _ in range(iters):
        sh = np.where(u > 0, q * a * np.exp(np.clip((1 - a) * e + um, -60, 60)), 0.0); tau = sh / (sh + 1 - q)
        a = min(max(tau.sum() / max((tau * e).sum(), 1e-9), 1e-3), 1.0); q = min(max(tau.mean(), 0.02), 0.999)
    return a, q
def _moments(R, w):
    """across-frame law of (a, q): Gamma by moments for a, Beta by moments for q"""
    mu = np.average(R[:, 0], weights=w); sd = np.sqrt(np.average((R[:, 0] - mu) ** 2, weights=w)); pa = ((mu / sd) ** 2, mu / sd ** 2)
    mq = np.average(R[:, 1], weights=w); sq = np.sqrt(np.average((R[:, 1] - mq) ** 2, weights=w)); kk = max(mq * (1 - mq) / max(sq ** 2, 1e-6) - 1, 1.0)
    return pa, (1 + mq * kk, 1 + (1 - mq) * kk), (mu, sd, mq, sq)
def site_points(f, which):
    """the mines in view of a registered frame: list of (kind, box or (y, x, tol)); kind 'box' or 'site'"""
    lt = labels.layout(which); B = lab.targets()[f][0]; out = [('box', b) for b in B]
    if lt.registered(f):
        tol = 0.5 * lt.frame_at_size(f)
        for s in lt.sites_in_view(f):
            if not s['boxed']: out.append(('site', (s['y'], s['x'], tol)))
    return out
def _pick(kind, g, y, x, score):
    """index of the best point (largest score) inside the box (+-2 px) or within the tolerance of the site; -1 if none"""
    if kind == 'box': m = (y >= g[0] - 2) & (y <= g[2] + 2) & (x >= g[1] - 2) & (x <= g[3] + 2)
    else: m = np.hypot(y - g[0], x - g[1]) <= g[2]
    if not m.any(): return -1
    j = np.nonzero(m)[0]; return int(j[np.argmax(score[j])])
def cand_priors(res, fids, which='r3', G0=None):
    """G0: number of ordinary states; states beyond it (the dome at the frame's scale) are estimated on the mines whose
    candidate is of AT size only (radius index within one step of the frame's scale)"""
    lt = labels.layout(which); G = None; rows = []
    for f in fids:
        if not lt.registered(f): continue
        c = res[f]['cand']; um = res[f]['par']['um']; G = c['U'].shape[1]; pts = site_points(f, which)
        if len(pts) < 4: continue
        U = np.zeros((len(pts), G)); UM = np.zeros((len(pts), G)); sc = c['U'].sum(1); at = np.zeros(len(pts), bool); kh = res[f].get('khat')
        for i, (kind, g) in enumerate(pts):
            j = _pick(kind, g, c['y'], c['x'], sc)
            if j >= 0:
                U[i] = c['U'][j]; UM[i] = um[c['band'][j]]
                if kh is not None: at[i] = abs(int(np.rint(np.log(c['r'][j] / 2.0) / np.log(1.25))) - kh) <= 1
        row = [len(pts)]
        for g_ in range(G):
            m = at if (G0 is not None and g_ >= G0) else np.ones(len(pts), bool)
            row += list(_ml(U[m, g_], UM[m, g_])) if m.sum() >= 2 else [np.nan, np.nan]
        rows.append(row)
    R = np.array(rows, float); pa = []; pq = []; info = []
    for g_ in range(G):
        ok = np.isfinite(R[:, 1 + 2 * g_]); a_, q_, mom = _moments(R[ok][:, [1 + 2 * g_, 2 + 2 * g_]], R[ok, 0]); pa.append(a_); pq.append(q_); info.append(mom)
    return dict(prior_a=tuple(pa), prior_q=tuple(pq)), dict(frames=len(R), moments=info)
def cand_per_mine(res, fids):
    """c = (sum of the candidate posteriors) / (sum of the object posteriors, sensors only), pooled"""
    sc = so = 0.0
    for f in fids:
        r = res[f]; sc += (1 / (1 + np.exp(-np.clip(r['cand']['L'], -50, 50)))).sum(); so += (1 / (1 + np.exp(-np.clip(r['L_sensor'], -50, 50)))).sum()
    return sc / so
def obj_priors(res, fids, which='r3', nb=4):
    lt = labels.layout(which); rows = []; cn = np.zeros((nb, 7))
    edges = np.array([1.5, 2.5, 3.5, 4.5, 6.5, 9.5])
    for f in fids:
        if not lt.registered(f): continue
        r = res[f]; O = r['obj']; pts = site_points(f, which)
        if len(pts) < 4: continue
        z = np.zeros(len(pts))
        for i, (kind, g) in enumerate(pts):
            j = _pick(kind, g, r['y'], r['x'], O['z'])
            if j >= 0:
                z[i] = O['z'][j]
                if kind == 'box': cn[O['band'][j], np.searchsorted(edges, O['n'][j])] += 1
        a = 0.2; q = 0.8
        for _ in range(200):
            sh = q * a * np.exp(np.clip((1 - a) * z, -60, 60)); tau = np.where(z > 0, sh / (sh + 1 - q), 0.0)
            a = min(max(tau.sum() / max((tau * z).sum(), 1e-9), 1e-3), 1.0); q = min(max(tau.mean(), 0.02), 0.999)
        rows.append((len(pts), a, q))
    R = np.array(rows, float); pa, pq, mom = _moments(R[:, 1:], R[:, 0])
    nlaw = (cn + 0.5) / (cn.sum(1, keepdims=True) + 3.5)
    return dict(obj_prior_a=pa, obj_prior_q=pq, obj_nlaw=nlaw.tolist()), dict(frames=len(R), moments=mom, counts=cn)
def _ln2_fit(lr, iters=300):
    """two log-normal components by EM: core (m, s) and wide (m2, s2) with weight w"""
    m = np.median(lr); s = 1.4826 * np.median(np.abs(lr - m)) + 1e-3; m2 = m; s2 = 3 * s; w = 0.15
    for _ in range(iters):
        f1 = (1 - w) * np.exp(-0.5 * ((lr - m) / s) ** 2) / s; f2 = w * np.exp(-0.5 * ((lr - m2) / s2) ** 2) / s2; t = f2 / (f1 + f2 + 1e-300)
        w = float(np.clip(t.mean(), 1e-3, 0.9)); m = float(((1 - t) * lr).sum() / (1 - t).sum()); s = float(np.sqrt(((1 - t) * (lr - m) ** 2).sum() / (1 - t).sum()) + 1e-3)
        m2 = float((t * lr).sum() / t.sum()); s2 = float(max(np.sqrt((t * (lr - m2) ** 2).sum() / t.sum()), s))
    return m, s, m2, s2, w, t
def spacing_rows(res, fids, P):
    """for every box of the frames where the law applies: answered or not, rho (from the answering object, or from
    the best object of the box, or from the box centre) to the nearest main-group anchor outside the box, border class"""
    M = lab.model(); lp = P['layout3']; T = lab.targets(); rows = []; n_app = 0
    for f in fids:
        r = res[f]; Ls = r['L_sensor']; y = r['y']; x = r['x']; A0 = np.nonzero(Ls >= 0)[0]
        if len(A0) < lp['min_anchors']: continue
        pts = np.column_stack([y[A0], x[A0]]); mg = M._main_group(pts, lp)
        if mg is None: continue
        A = A0[mg]; nn = M._nn(pts[mg]); d0 = float(np.median(nn)); cv = nn.std() / nn.mean()
        if lp.get('gate') == 'bayes': pass          # every dev frame is a pattern: the laws are those of all frames with a main group
        elif lp.get('level') is not None and cv >= M.null_cv(int(mg.sum()), 2.0 * float(np.median(r['r'][A])), (512, 640), lp['level']): continue
        elif lp.get('level') is None and cv >= lp['cv_max']: continue
        n_app += 1
        for b in T[f][0]:
            inb = (y >= b[0] - 2) & (y <= b[2] + 2) & (x >= b[1] - 2) & (x <= b[3] + 2); ans = inb & (Ls >= 0)
            if ans.any(): j = np.nonzero(ans)[0][np.argmax(Ls[ans])]; py, px = y[j], x[j]
            elif inb.any(): j = np.nonzero(inb)[0][np.argmax(Ls[inb])]; py, px = y[j], x[j]
            else: py, px = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            out = A[~inb[A]]
            if len(out) == 0: continue
            rho = np.hypot(y[out] - py, x[out] - px).min() / d0; bd = min(py, px, 511 - py, 639 - px) / d0
            rows.append((lab.SE.index(lab.session(f)), bool(ans.any()), rho, int(np.searchsorted([0.5, 1.0], bd, side='right'))))
    return np.array(rows, float), n_app
def pattern_law(res, fids, P, split=6):
    """law of ln(cv of the nearest-neighbour distances of the main group of the sensors' answers) over the dev frames
    (all of them show the laid pattern), by size class of the main group: fewer than `split` anchors / at least"""
    M = lab.model(); lp = P['layout3']; v = [[], []]
    for f in fids:
        r = res[f]; Ls = r['L_sensor']; A0 = np.nonzero(Ls >= 0)[0]
        if len(A0) < lp['min_anchors']: continue
        pts = np.column_stack([r['y'][A0], r['x'][A0]]); mg = M._main_group(pts, lp)
        if mg is None: continue
        nn = M._nn(pts[mg]); v[0 if mg.sum() < split else 1].append(np.log(max(nn.std() / nn.mean(), 1e-3)))
    return dict(m=(float(np.mean(v[0])), float(np.mean(v[1]))), s=(float(np.std(v[0])), float(np.std(v[1]))), split=split), dict(n=(len(v[0]), len(v[1])))
def spacing_laws(res, fids, P):
    R, n_app = spacing_rows(res, fids, P); out = {}; info = dict(frames=n_app)
    for nm, sel in (('ans', R[:, 1] == 1), ('miss', R[:, 1] == 0)):
        lr = np.log(np.maximum(R[sel, 2], 1e-6)); m, s, m2, s2, w, t = _ln2_fit(lr); cls = R[sel, 3].astype(int)
        wc = [float((t[cls == c].sum() + 2 * w) / ((cls == c).sum() + 2)) for c in range(3)]
        out[nm] = dict(m=m, s=s, m2=m2, s2=s2, w=wc); info[nm] = dict(n=int(sel.sum()), w=w, by_class=[int((cls == c).sum()) for c in range(3)], q=np.percentile(R[sel, 2], [5, 25, 50, 75, 95, 100]).round(2).tolist())
    return out, info

def size_law(res, fids, J0=12):
    """g_j = share of the mines' candidates (best candidate of each box, chosen without a fit) whose radius index is
    k_hat + j, k_hat the frame's scale found by the first pass (res[f]['khat']); add-half smoothing"""
    c = np.zeros(2 * J0 + 1); T = lab.targets(); n = 0
    for f in fids:
        kh = res[f].get('khat')
        if kh is None: continue
        cd = res[f]['cand']; sc = cd['U'].sum(1); k = np.rint(np.log(cd['r'] / 2.0) / np.log(1.25)).astype(int)
        for b in T[f][0]:
            j = _pick('box', b, cd['y'], cd['x'], sc)
            if j >= 0: c[int(np.clip(k[j] - kh, -J0, J0)) + J0] += 1; n += 1
    return ((c + 0.5) / (c.sum() + 0.5 * len(c))).tolist(), dict(n=n, counts=c)
