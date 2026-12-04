# Derived from reviews/P1_map_s1_stats.py by referee P (copied unchanged except: output dir /lab/work/r2/layout/out -> work/r2/layout/out).
"""Stage 1c: statistics of the session maps: per-frame residuals, edge consistency, per-site stats,
unboxed-but-in-view sites, session-to-session registration, perspective check.
Outputs: /lab/work/r2/layout/out/frames.csv, sites.csv, sessions_reg.txt"""
import numpy as np, pickle, collections, itertools
from P1_map_lib import load_frames, apply, inv, compose, fit_sim, one2one, ransac_sim, SESS
OUT = '/lab/work/r2/layout/out'
F = load_frames()
R = pickle.load(open(f'{OUT}/pairs.pkl', 'rb'))
M = pickle.load(open(f'{OUT}/maps.pkl', 'rb'))
H_, W_ = 512, 640


def in_view(p, margin):
    return (p.real >= margin) & (p.real <= W_ - 1 - margin) & (p.imag >= margin) & (p.imag <= H_ - 1 - margin)


def homog_resid(z, w):
    """fit projective transform z->w (DLT, >=5 pts) and return residuals."""
    x, y = z.real, z.imag; u, v = w.real, w.imag
    A = []
    for a, b, c, d in zip(x, y, u, v):
        A.append([a, b, 1, 0, 0, 0, -c * a, -c * b, -c]); A.append([0, 0, 0, a, b, 1, -d * a, -d * b, -d])
    _, _, Vt = np.linalg.svd(np.array(A)); Hm = Vt[-1].reshape(3, 3)
    q = Hm @ np.stack([x, y, np.ones_like(x)]); q = q[:2] / q[2]
    return np.abs(q[0] + 1j * q[1] - w)


def affine_resid(z, w):
    X = np.stack([z.real, z.imag, np.ones(len(z))], 1)
    cu = np.linalg.lstsq(X, w.real, rcond=None)[0]; cv = np.linalg.lstsq(X, w.imag, rcond=None)[0]
    return np.abs(X @ cu + 1j * (X @ cv) - w)


rows = []; site_rows = []
allres_px = []; allres_at = []
persp = collections.defaultdict(list)
lines = []
for s in SESS:
    m = M[s]; sites = m['sites']; G = m['G']
    obs = collections.defaultdict(list)  # site -> list of (frame, box)
    vis = collections.Counter(); visnob = collections.Counter(); visnob_list = collections.defaultdict(list)
    vis_c = collections.Counter(); visnob_c = collections.Counter()
    for k in m['K']:
        f = F[k]
        if k not in G:
            rows.append(dict(frame=k, sess=s, nbox=len(f['z']), medAT=f['medAT'], registered=0, how=m['how'][k]))
            continue
        g = G[k]; a = m['assign'][k]; gi = inv(g)
        ok = a >= 0
        p_frame = apply(gi, sites[a[ok]])  # sites projected to frame
        res = np.abs(p_frame - f['z'][ok])
        allres_px += list(res); allres_at += list(res / f['medAT'])
        for bi in np.where(ok)[0]:
            obs[a[bi]].append((k, bi))
        P = apply(gi, sites)
        boxed = set(a[ok].tolist())
        for si in range(len(sites)):
            iv = in_view(P[si], 0.5 * f['medAT'])
            ivc = in_view(P[si], 0)
            if iv:
                vis[si] += 1
                if si not in boxed:
                    visnob[si] += 1; visnob_list[si].append(k)
            if ivc:
                vis_c[si] += 1
                if si not in boxed:
                    visnob_c[si] += 1
        nvis = int(sum(in_view(P, 0.5 * f['medAT'])))
        nb_unb = int(sum(in_view(P[si], 0.5 * f['medAT']) for si in range(len(sites)) if si not in boxed))
        # perspective check
        if ok.sum() >= 6:
            zz = f['z'][ok]; ww = sites[a[ok]]
            gs = fit_sim(zz, ww); rs = np.abs(apply(gs, zz) - ww) / abs(gs[0])
            ra = affine_resid(zz, ww) / abs(gs[0]); rh = homog_resid(zz, ww) / abs(gs[0])
            persp['n'].append(ok.sum()); persp['sim'].append(np.sqrt((rs ** 2).mean())); persp['aff'].append(np.sqrt((ra ** 2).mean())); persp['hom'].append(np.sqrt((rh ** 2).mean()))
        rows.append(dict(frame=k, sess=s, nbox=len(f['z']), medAT=f['medAT'], registered=1, how=m['how'][k],
                         scale_map2frame=1 / abs(g[0]), rot_deg=float(np.degrees(np.angle(1 / g[0]))),
                         n_matched=int(ok.sum()), n_unmatched_boxes=int((~ok).sum()),
                         res_med_px=float(np.median(res)) if len(res) else np.nan, res_p95_px=float(np.percentile(res, 95)) if len(res) else np.nan,
                         res_med_at=float(np.median(res) / f['medAT']) if len(res) else np.nan,
                         res_p95_at=float(np.percentile(res, 95) / f['medAT']) if len(res) else np.nan,
                         sites_in_view=nvis, sites_in_view_unboxed=nb_unb))
    # per site
    for si in range(len(sites)):
        o = obs[si]
        cls = collections.Counter(F[k]['cls'][b] for k, b in o)
        rel = np.array([F[k]['s'][b] / F[k]['medAT'] for k, b in o])
        site_rows.append(dict(sess=s, site=si, x=sites[si].real, y=sites[si].imag, n_frames=len(o),
                              classes=';'.join(f'{c}:{n}' for c, n in cls.most_common()),
                              majority=cls.most_common(1)[0][0], class_consistency=cls.most_common(1)[0][1] / len(o),
                              rel_size_mean=rel.mean(), rel_size_sd=rel.std(), in_view=vis[si], in_view_unboxed=visnob[si],
                              in_view_centre=vis_c[si], in_view_centre_unboxed=visnob_c[si],
                              unboxed_frames=' '.join(visnob_list[si])))
    # edge consistency
    good = bad = 0; badl = []
    for i, j in itertools.combinations(m['K'], 2):
        r = R[(i, j)]
        if r is None or not (r['n'] >= 4 and r['n'] - r['second'] >= 2) or i not in G or j not in G:
            continue
        Tg = compose(inv(G[j]), G[i])
        d = np.median(np.abs(apply(Tg, F[i]['z']) - apply(r['T'], F[i]['z']))) / F[j]['medAT']
        if d <= 0.35:
            good += 1
        else:
            bad += 1; badl.append((i, j, r['n'], r['second'], round(d, 2)))
    lines.append(f'{s}: accepted pairwise edges consistent with global map {good}, inconsistent {bad}: {badl[:15]}')

import csv
keys = list(rows[[r['registered'] for r in rows].index(1)].keys())
with open(f'{OUT}/frames.csv', 'w') as fh:
    w = csv.DictWriter(fh, keys); w.writeheader()
    for r in sorted(rows, key=lambda r: r['frame']):
        w.writerow(r)
with open(f'{OUT}/sites.csv', 'w') as fh:
    w = csv.DictWriter(fh, list(site_rows[0].keys())); w.writeheader()
    for r in site_rows:
        w.writerow({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
pickle.dump(dict(rows=rows, site_rows=site_rows), open(f'{OUT}/stats.pkl', 'wb'))

# ---- session to session
lines.append('\nSession map registration (sites A -> sites B, scale 0.67..1.5, tol 0.35 AT):')
for a, b in [('morning', 'noon'), ('morning', 'afternoon'), ('noon', 'afternoon')]:
    A = M[a]['sites']; B = M[b]['sites']
    r = ransac_sim(A, B, 0.35, 1 / 1.5, 1.5, min_pair=0.5)
    res = r['res']
    lines.append(f'{a}->{b}: nA={len(A)} nB={len(B)} inliers={r["n"]} second_distinct={r["second"]} scale={abs(r["T"][0]):.3f} '
                 f'rot={np.degrees(np.angle(r["T"][0])):.1f} resid med={np.median(res):.3f} max={res.max():.3f} AT')
    # class agreement of matched sites
    sa = [x for x in site_rows if x['sess'] == a]; sb = [x for x in site_rows if x['sess'] == b]
    agree = sum(sa[i]['majority'] == sb[j]['majority'] for i, j in r['m'])
    agree_t = sum(sa[i]['majority'][:2] == sb[j]['majority'][:2] for i, j in r['m'])
    lines.append(f'   matched sites with same majority class {agree}/{len(r["m"])}, same AP/AT {agree_t}/{len(r["m"])}')
    # looser tolerance
    for tol in [0.7, 1.0]:
        r2 = ransac_sim(A, B, tol, 1 / 1.5, 1.5, min_pair=0.5)
        lines.append(f'   tol {tol}: inliers={r2["n"]} second={r2["second"]} scale={abs(r2["T"][0]):.3f}')
    M[f'{a}->{b}'] = r

# ---- summary prints
rr = [r for r in rows if r['registered']]
lines.append(f'\nRegistered frames {len(rr)}/{len(rows)}')
for s in SESS:
    x = [r for r in rows if r['sess'] == s]
    lines.append(f'  {s}: {sum(r["registered"] for r in x)}/{len(x)} registered; sites {len(M[s]["sites"])}; '
                 f'sites seen in >=3 frames {sum(1 for q in site_rows if q["sess"]==s and q["n_frames"]>=3)}; singletons {sum(1 for q in site_rows if q["sess"]==s and q["n_frames"]==1)}')
    fr = [r for r in x if not r['registered']]
    lines.append('    not registered: ' + ', '.join(f"{r['frame']}({r['how']})" for r in fr))
allres_px = np.array(allres_px); allres_at = np.array(allres_at)
lines.append(f'Per-box residual of similarity fit (all matched boxes, n={len(allres_px)}): median {np.median(allres_px):.2f} px, p95 {np.percentile(allres_px,95):.2f} px; '
             f'median {np.median(allres_at):.3f} AT, p95 {np.percentile(allres_at,95):.3f} AT')
fm = np.array([r['res_med_px'] for r in rr]); fp = np.array([r['res_p95_px'] for r in rr])
fma = np.array([r['res_med_at'] for r in rr]); fpa = np.array([r['res_p95_at'] for r in rr])
lines.append(f'Per-frame median residual: median over frames {np.nanmedian(fm):.2f}px ({np.nanmedian(fma):.3f} AT), worst frame {np.nanmax(fm):.2f}px ({np.nanmax(fma):.3f} AT)')
lines.append(f'Per-frame p95 residual: median over frames {np.nanmedian(fp):.2f}px ({np.nanmedian(fpa):.3f} AT), worst {np.nanmax(fp):.2f}px ({np.nanmax(fpa):.3f} AT)')
lines.append(f'Unmatched boxes in registered frames: {sum(r["n_unmatched_boxes"] for r in rr)} of {sum(r["nbox"] for r in rr)}')
p = {k: np.array(v) for k, v in persp.items()}
lines.append(f'Perspective check ({len(p["n"])} frames with >=6 matched): RMS resid (frame px) similarity {np.median(p["sim"]):.3f}, affine {np.median(p["aff"]):.3f}, homography {np.median(p["hom"]):.3f} (medians over frames; dof 4/6/8)')
sr = site_rows
cc = np.array([q['class_consistency'] for q in sr if q['n_frames'] >= 3])
lines.append(f'Class consistency (sites seen >=3 frames, n={len(cc)}): fully consistent {np.mean(cc==1):.2f}, median majority share {np.median(cc):.2f}')
open(f'{OUT}/stats_summary.txt', 'w').write('\n'.join(lines))
print('\n'.join(lines))
