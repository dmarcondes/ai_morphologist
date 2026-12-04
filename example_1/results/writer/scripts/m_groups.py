"""H5: the null model of the single-image groups (groups.py; MODEL_FROM_CODE.md section 1.8).

    python3 writer/scripts/m_groups.py <runs_dir> <out_txt> [<operator_dir>]
    (report: runs_dir = writer/work/runs/final, out_txt = writer/work/m_groups_final.txt; operator_dir default writer/operator.
     The lab's operator on the lab's run gave writer/work/m_groups.txt, with the same numbers.)

Reads <runs_dir>/wNN/internals.pkl (saved tables of the operator, run_one.py), <runs_dir>/columns.json (column names of o) and
data/wNN/<image>_target.npz. Only the columns y, x, dskin of o are used.
(a) Saved single-image groups ('regions', score = -log10 NFA) per image with score > 0, >= log10 4, >= 1, >= 2: mean +- s.e.
    over images and share of images with >= 1, for: recent / prior images of the women without target regions, prior images of the
    women with targets, recent images of the women with targets split into groups whose centre is inside a target region or within
    2 mm ('near') and the others ('away'). Null bound: eps per image (1, 0.25, 0.1, 0.01). For the groups not near a target:
    distribution of k, share of members within 6 px of mc_mask ('at paint'), share of groups with no member at paint.
(b) Pair correlation g(r) of the objects entering the group tests (S >= s, dskin >= D_ZONE as operator.analyse selects them, and
    inside the zone Z = geo['d'] >= D_ZONE at their place), more than 1 mm from paint and outside target regions, on the 76 prior
    images, s = -3, 0, ln 7. Per image: observed pairs per distance bin / expected pairs of the same number of points uniform on Z
    (expected from 20000 uniform points of Z, seed fixed); pooled as ratio of sums; s.e. by bootstrap over images (seed fixed).
    Local version (bins up to 8 mm): observed(bin) / [observed(< 20 mm) * p(bin) / p(< 20 mm)], p from the uniform points of Z.
(c) The operator's grouping (groups.regions of <operator_dir>, called as operator.analyse / replay.regroup call it) re-run on the prior images
    after removing the objects within 1 mm of paint; groups with NFA < 1 and NFA <= 1/4 per image. Then the same points (same
    number, same scores) relocated uniformly in Z, 5 relocations per image (seed fixed), with the same call of groups.regions.
"""
import sys, os, glob, json, pickle, math
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import replay                                          # load_operator (read only)

OPDIR = os.path.join(ROOT, 'writer', 'operator')
RECENT = ('CC_recent', 'MLO_recent'); PRIOR = ('CC_prior', 'MLO_prior')
LEV = (0.0, math.log10(4), 1.0, 2.0); LEVN = ('>0', '>=log4', '>=1', '>=2'); BOUND = (1.0, 0.25, 0.1, 0.01)
EDGES = np.array([0, 1, 2, 4, 8, 15, 25, 40], float); NB = len(EDGES)-1
MU = 20000; SEED = 12345; NREL = 5; NBOOT = 2000


def mse(x):
    x = np.asarray(x, float)
    return x.mean(), (x.std(ddof=1)/np.sqrt(len(x)) if len(x) > 1 else np.nan)


def uniform_zone(Z, q, n, rng):
    cy, cx = np.nonzero(Z); j = rng.integers(0, len(cy), n)
    return np.column_stack([(cy[j]+rng.random(n))*q, (cx[j]+rng.random(n))*q])


def cumpairs(P, radii):
    """ordered pairs (i != j) at distance <= each radius."""
    if len(P) < 2: return np.zeros(len(radii))
    t = cKDTree(P); return t.count_neighbors(t, radii).astype(float)-len(P)


def regroup(op, groups, C, o, S, geo, px):
    """the call of operator.analyse (as replay.regroup), with the column index C of the runs directory."""
    Z = geo['d'] >= op.D_ZONE; q = geo['q']; off = np.array(geo['off'], float)
    if len(o) == 0: return []
    g = (S >= op.S_GROUP) & (o[:, C['dskin']] >= op.D_ZONE)
    P = (o[g][:, :2]-off+0.5)*px
    return [-t['lp'] for t in groups.regions(P, S[g], Z, q, local=True, mu_max=op.MU_MAX)]


def lookup(arr, yx):
    y = np.clip(np.round(yx[:, 0]).astype(int), 0, arr.shape[0]-1); x = np.clip(np.round(yx[:, 1]).astype(int), 0, arr.shape[1]-1)
    return arr[y, x]


def main():
    runs, outf = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    opdir = os.path.abspath(sys.argv[3]) if len(sys.argv) > 3 else OPDIR
    cols = json.load(open(os.path.join(runs, 'columns.json')))
    C = {c: i for i, c in enumerate(cols['COLS'])}
    op = replay.load_operator(opdir)
    import groups
    DZ = op.D_ZONE
    L = []
    def pr(*a): L.append(' '.join(str(x) for x in a))
    women = sorted(os.path.basename(d) for d in glob.glob(os.path.join(runs, 'w*')))
    tg = {}; I = {}                                    # I[(w, n)]: per image tables + per object paint distance (px), in-target flag
    for w in women:
        z = pickle.load(open(os.path.join(runs, w, 'internals.pkl'), 'rb'))
        has = False
        for n in RECENT+PRIOR:
            if n not in z: continue
            r = z[n]; t = np.load(os.path.join(ROOT, 'data', w, n+'_target.npz')); px = float(z['px'][n])
            mc, rm = t['mc_mask'].astype(bool), t['region_mask'].astype(bool)
            o = r['o']; yx = o[:, :2] if len(o) else np.zeros((0, 2))
            dp = lookup(ndi.distance_transform_edt(~mc), yx) if mc.any() else np.full(len(yx), np.inf)
            inr = lookup(rm, yx) if len(yx) else np.zeros(0, bool)
            cen = np.array([[g['cy'], g['cx']] for g in r['regions']]).reshape(-1, 2)
            dtc = lookup(ndi.distance_transform_edt(~rm)*px, cen) if rm.any() else np.full(len(cen), np.inf)
            I[(w, n)] = dict(o=o, S=r['S'], geo=r['geo'], regions=r['regions'], px=px, dp=dp, inr=inr, dtc=dtc)
            if n in RECENT and rm.any(): has = True
            del mc, rm, t
        tg[w] = has
        del z
    wt = [w for w in women if tg[w]]; wn = [w for w in women if not tg[w]]
    pr(f'H5 null model of the groups. runs = {runs}; operator = {opdir}. women: {len(wt)} with target regions, {len(wn)} without.')

    # ---------------- (a)
    pr('\n(a) saved single-image groups per image: mean +- s.e. [share of images with >= 1]; null bound = eps per image')
    pr('    ' + ' | '.join(f'{nm} (bound {b:g})' for nm, b in zip(LEVN, BOUND)))
    sets = [('recent, women w/o targets', wn, RECENT, None), ('prior, women w/o targets', wn, PRIOR, None),
            ('prior, women w/ targets', wt, PRIOR, None), ('recent, women w/ targets: near target', wt, RECENT, True),
            ('recent, women w/ targets: away', wt, RECENT, False)]
    kinfo = []
    for lab, ws, names, near in sets:
        cnt = []; ks = []; ma = 0; mt = 0; nm0 = 0; ng = 0
        for w in ws:
            for n in names:
                if (w, n) not in I: continue
                im = I[(w, n)]; c = np.zeros(4)
                for gi, g in enumerate(im['regions']):
                    isnear = im['dtc'][gi] <= 2.0
                    if near is not None and isnear != near: continue
                    c += np.array([g['score'] > 0, g['score'] >= LEV[1], g['score'] >= LEV[2], g['score'] >= LEV[3]])
                    if not isnear:
                        ap = im['dp'][np.asarray(g['mem'], int)] <= 6
                        ks.append(int(g['k'])); ma += int(ap.sum()); mt += len(ap); ng += 1; nm0 += int(ap.sum() == 0)
                cnt.append(c)
        cnt = np.array(cnt); cells = []
        for j in range(4):
            m, s = mse(cnt[:, j]); cells.append(f'{m:.3f}+-{s:.3f} [{(cnt[:, j] > 0).mean():.2f}]')
        pr(f'  {lab} ({len(cnt)} images): ' + ' | '.join(cells))
        if near is not True: kinfo.append((lab, ks, ma, mt, nm0, ng))
    pr('  groups not near a target: k (3 / 4 / 5 / 6-9 / >=10), members at paint (<= 6 px of mc_mask), groups with no member at paint')
    for lab, ks, ma, mt, nm0, ng in kinfo:
        ks = np.array(ks, int)
        if ng == 0: pr(f'    {lab}: no group'); continue
        h = [(ks == 3).sum(), (ks == 4).sum(), (ks == 5).sum(), ((ks >= 6) & (ks <= 9)).sum(), (ks >= 10).sum()]
        pr(f'    {lab}: {ng} groups; k {"/".join(map(str, h))} (median {np.median(ks):g}); members at paint {ma}/{mt} = {ma/max(mt, 1):.2f};'
           f' no member at paint {nm0}/{ng} = {nm0/ng:.2f}')

    # ---------------- (b)
    pri = [(w, n) for w in women for n in PRIOR if (w, n) in I]
    pr(f'\n(b) pair correlation g(r), {len(pri)} prior images: objects with S >= s, dskin >= {DZ:g} mm and in Z (geo d >= {DZ:g}), > 1 mm from paint,')
    pr(f'    outside targets. global: obs pairs / pairs of as many points uniform on Z ({MU} uniform points/image); pooled ratio of sums;')
    pr('    local: obs(bin) / [obs(<20 mm) p(bin)/p(<20 mm)], p for uniform points on Z. (bootstrap s.e. over images)')
    ths = (('-3', -3.0), ('0', 0.0), ('ln7', math.log(7)))
    radii = np.concatenate([EDGES[1:], [20.0]])
    unif = {}
    for i, key in enumerate(pri):
        geo = I[key]['geo']; Z = geo['d'] >= DZ; q = geo['q']
        U = uniform_zone(Z, q, MU, np.random.default_rng(SEED+i)); cu = cumpairs(U, radii)/(MU*(MU-1.0))
        unif[key] = (np.diff(np.concatenate([[0], cu[:NB]])), cu[NB])      # p(bin), p(<20)
    boot = np.random.default_rng(SEED).integers(0, len(pri), (NBOOT, len(pri)))
    for lab, s in ths:
        obs = []; exp = []; expl = []; npts = 0; nout = 0
        for key in pri:
            im = I[key]; o, S, geo, px = im['o'], im['S'], im['geo'], im['px']
            Z = geo['d'] >= DZ; q = geo['q']; off = np.array(geo['off'], float)
            P = np.zeros((0, 2))
            if len(o):
                g = (S >= s) & (o[:, C['dskin']] >= DZ)
                P = (o[:, :2]-off+0.5)*px
                iy = np.clip((P[:, 0]/q).astype(int), 0, Z.shape[0]-1); ix = np.clip((P[:, 1]/q).astype(int), 0, Z.shape[1]-1)
                inz = Z[iy, ix]; nout += int((g & ~inz).sum())
                P = P[g & inz & (im['dp']*px > 1.0) & ~im['inr']]
            m = len(P); npts += m
            co = cumpairs(P, radii); ob = np.diff(np.concatenate([[0], co[:NB]]))
            pb, p20 = unif[key]
            obs.append(ob); exp.append(m*(m-1.0)*pb); expl.append(co[NB]*pb/p20)
        obs, exp, expl = map(np.array, (obs, exp, expl))
        g = obs.sum(0)/exp.sum(0); gb = obs[boot].sum(1)/exp[boot].sum(1)
        gl = obs.sum(0)/expl.sum(0); glb = obs[boot].sum(1)/expl[boot].sum(1)
        pr(f'  S >= {lab}: {npts} objects ({npts/len(pri):.1f}/image; {nout} more pass dskin but lie outside the grid zone: dropped); unordered pairs per bin '
           + '/'.join(f'{int(x/2)}' for x in obs.sum(0)))
        pr('    global: ' + '  '.join(f'{EDGES[b]:g}-{EDGES[b+1]:g}: {g[b]:.2f}({gb[:, b].std():.2f})' for b in range(NB)))
        pr('    local : ' + '  '.join(f'{EDGES[b]:g}-{EDGES[b+1]:g}: {gl[b]:.2f}({glb[:, b].std():.2f})' for b in range(4)))

    # ---------------- (c)
    pr(f'\n(c) operator grouping (groups.regions, call of operator.analyse) on the {len(pri)} prior images; groups per image: mean +- s.e. [share >= 1]')
    same = 0; base = []; real = []; rel = []
    for i, key in enumerate(pri):
        im = I[key]; o, S, geo, px = im['o'], im['S'], im['geo'], im['px']
        Z = geo['d'] >= DZ; q = geo['q']
        full = regroup(op, groups, C, o, S, geo, px)
        same += np.allclose(sorted(full), sorted(g['score'] for g in im['regions'])) if len(full) == len(im['regions']) else 0
        base.append([sum(x > 0 for x in full), sum(x >= LEV[1] for x in full)])
        keep = (im['dp']*px > 1.0) & ~im['inr'] if len(o) else np.zeros(0, bool)
        ok, Sk = o[keep], S[keep]
        rg = regroup(op, groups, C, ok, Sk, geo, px)
        real.append([sum(x > 0 for x in rg), sum(x >= LEV[1] for x in rg)])
        Sg = Sk[(Sk >= op.S_GROUP) & (ok[:, C['dskin']] >= DZ)] if len(ok) else np.zeros(0)
        rng = np.random.default_rng(SEED+1000+i)
        for k in range(NREL):
            P = uniform_zone(Z, q, len(Sg), rng)
            rq = [-t['lp'] for t in groups.regions(P, Sg, Z, q, local=True, mu_max=op.MU_MAX)] if len(Sg) else []
            rel.append([sum(x > 0 for x in rq), sum(x >= LEV[1] for x in rq)])
    pr(f'  check: regrouping all saved objects reproduces the saved group scores on {same}/{len(pri)} images')
    for lab, a in (('all objects (as saved)', base), ('objects > 1 mm from paint', real),
                   (f'same points relocated uniformly in Z ({NREL}/image, {len(rel)} runs)', rel)):
        a = np.array(a, float); c = []
        for j, nm in enumerate(('NFA<1', 'NFA<=1/4')):
            m, s = mse(a[:, j]); c.append(f'{nm}: {m:.3f}+-{s:.3f} [{(a[:, j] > 0).mean():.3f}]')
        pr(f'  {lab}: ' + ' | '.join(c))
    pr('  null bound (first pass of the greedy): E[number of tests with NFA <= eps] <= eps per image, hence share of images with >= 1 group <= eps (1 and 0.25)')
    open(outf, 'w').write('\n'.join(L)+'\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
