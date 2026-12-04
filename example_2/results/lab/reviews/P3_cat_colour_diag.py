"""Diagnostic for P3_cat_colour (N1/F1 and N1/F2, frame scale, leave one session out).
Compares S_cat at (a) the true box centres, unrefined, (b) the lab objects unrefined, (c) the stored refined values,
and lists which catalogue entries the non-mine objects match.  Needs /tmp/P3cat/feat (run P3_cat_colour.py extract first).
Run: python3 reviews/P3_cat_colour_diag.py   -> appends nothing; writes reviews/P3_cat_colour_diag.md
"""
import numpy as np, pickle, sys, collections
from multiprocessing import Pool
sys.path.insert(0, '/lab/reviews')
import P3_cat_colour as P

LAB = P.LAB; SESS = ['morning', 'noon', 'afternoon']
L = pickle.load(open(f'{LAB}/work/r3/layout/layouts.pkl', 'rb'))
sites = L['sites']; frames = sorted(L['frames'])


def kof(f):
    F = L['frames'][f]
    return float(F['scale']) if np.isfinite(F['scale']) else float(F['medAT_boxes'])


def views():
    V = {}
    for f in frames:
        z = np.load(f'{P.FEAT}/{f}.npz'); F = L['frames'][f]; k = kof(f)
        for i, sid in enumerate(F['box_sites']):
            if sid < 0: continue
            s, border = z['box'][i, :2]
            if border or s < 6: continue
            V.setdefault(int(sid), []).append((s / k, z['box'][i, 2:]))
    return V


def catalogue(V, C, fv):
    tr = [s for s in V if sites[s]['sess'] != C]
    def X(s): return np.array([P.feat_of(c, 'N1', fv, None) for _, c in V[s]])
    S = 0; N = 0
    for s in tr:
        x = X(s)
        if len(x) < 2: continue
        S = S + (x - x.mean(0)).T @ (x - x.mean(0)); N += len(x) - 1
    S = S / N; S = S + 1e-2 * np.trace(S) / len(S) * np.eye(len(S))
    cat = [s for s in tr if len(V[s]) >= 5]
    return cat, np.array([X(s).mean(0) for s in cat]), np.array([np.mean([r for r, _ in V[s]]) for s in cat]), np.linalg.inv(S)


def work(args):
    f, cats = args
    rgb = np.load(f'{LAB}/data/{f}/rgb.npy'); X1, mad = P.normalise(rgb); PX = P.prep(X1)
    z = np.load(f'{P.FEAT}/{f}.npz'); m = z['mines']; k = kof(f)
    yi = np.round(m[:, 0]).astype(int); xi = np.round(m[:, 1]).astype(int)
    tb = L['frames'][f]['boxes']
    cy = np.round((tb[:, 0] + tb[:, 2]) / 2).astype(int); cx = np.round((tb[:, 1] + tb[:, 3]) / 2).astype(int)
    out = {}
    js = sorted({int(P.qidx(r * k / 2)) for fv in cats for r in cats[fv][2]})
    maps = {j: P.mean_maps(PX, P.RGRID[j]) for j in js}
    for fv, (cat, mus, rels, Swi) in cats.items():
        bo = np.full(len(m), np.inf); bb = np.full(len(tb), np.inf); ao = np.zeros(len(m), int)
        for e in range(len(cat)):
            ci, cr = maps[int(P.qidx(rels[e] * k / 2))]
            for (yy, xx, best, isobj) in ((yi, xi, bo, True), (cy, cx, bb, False)):
                cc = np.concatenate([ci[yy, xx], cr[yy, xx]], -1)
                d = P.feat_of(cc, 'N1', fv, None) - mus[e]
                me = np.einsum('ni,ij,nj->n', d, Swi, d)
                u = me < best; best[u] = me[u]
                if isobj: ao[u] = e
        out[fv] = (-bo, -bb, ao)
    return f, out


def main():
    V = views()
    allcats = {C: {fv: catalogue(V, C, fv) for fv in ('F1', 'F2')} for C in SESS}
    jobs = [(f, allcats[L['frames'][f]['sess']]) for f in frames]
    with Pool(4) as p:
        R = dict(p.map(work, jobs))
    md = ['# P3 catalogue diagnostic (N1, frame scale, leave one session out)\n',
          'S_cat computed with NO centre refinement: (a) at the rounded centre of every target box, (b) at every lab object. '
          'Non-mine objects as in the main file (not in a box +2 px, not within 0.5k of a projected site). '
          'AUC = box-centre S_cat (or best in-box unrefined object) vs unrefined non-mine objects.\n']
    from P3_view import match  # noqa
    for fv in ('F1', 'F2'):
        md.append(f'\n## N1/{fv}\n')
        md.append('| held-out | AUC AT box centre | AUC AP box centre | AUC AT best in-box obj (unrefined) | AUC AP best in-box obj (unrefined) | missed boxes: centre rank<3 among non-mines | n missed |')
        md.append('|---|---|---|---|---|---|---|')
        ent = collections.Counter(); entb = collections.Counter()
        for SS in [[S] for S in SESS] + [SESS]:
            pc = {'at': [], 'ap': []}; po = {'at': [], 'ap': []}; neg = []; r3 = 0; nm_ = 0
            for f in frames:
                F = L['frames'][f]
                if F['sess'] not in SS: continue
                so, sb, ao = R[f][fv]
                m = np.load(f'{P.FEAT}/{f}.npz')['mines']; tb = F['boxes']; cls = [str(c) for c in F['classes']]; k = kof(f)
                inb = np.array([(m[:, 0] >= b[0] - 2) & (m[:, 0] <= b[2] + 2) & (m[:, 1] >= b[1] - 2) & (m[:, 1] <= b[3] + 2) for b in tb]).reshape(len(tb), len(m))
                boxed = inb.any(0); um = np.zeros(len(m), bool)
                if F['registered'] and F['G'] is not None:
                    a, c = F['G']
                    pts = [complex(*v['map_xy']) for v in sites.values() if v['sess'] == F['sess']]
                    zz = (np.array(pts) - c) / a
                    dd = np.hypot(m[:, 1][:, None] - zz.real[None], m[:, 0][:, None] - zz.imag[None]).min(1)
                    um = ~boxed & (dd <= 0.5 * k)
                nm = ~boxed & ~um; neg.extend(so[nm])
                ans = m[m[:, 2] >= 0]; fo, _ = match(tb, ans)
                for i, cl in enumerate(cls):
                    pc[cl[:2]].append(sb[i])
                    if inb[i].any(): po[cl[:2]].append(so[inb[i]].max())
                    if fo[i] < 0:
                        nm_ += 1; r3 += (so[nm] > sb[i]).sum() < 3
                if len(SS) == 1:
                    cat = allcats[F['sess']][fv][0]
                    for e in ao[nm]: ent[sites[cat[e]]['label']] += 1
            name = SS[0] if len(SS) == 1 else 'pooled'
            md.append(f'| {name} | {P.auc(pc["at"], neg):.3f} | {P.auc(pc["ap"], neg):.3f} | {P.auc(po["at"], neg):.3f} | {P.auc(po["ap"], neg):.3f} | {r3} | {nm_} |')
        tot = sum(ent.values())
        md.append(f'\nCatalogue entries matched by non-mine objects (unrefined, all held-out sessions, top 10 of {tot}): ' +
                  ', '.join(f'{k} {v/tot:.1%} (mu={np.round(next(allcats[C][fv][1][i] for C in SESS for i, s in enumerate(allcats[C][fv][0]) if sites[s]["label"]==k)[:3],2).tolist()})' for k, v in ent.most_common(10)))
    open(f'{LAB}/reviews/P3_cat_colour_diag.md', 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md))


if __name__ == '__main__':
    main()
