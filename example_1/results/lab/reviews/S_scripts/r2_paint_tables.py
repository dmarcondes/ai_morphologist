"""Reviewer S, round 2: paint (calcification stroke) tables T1-T5 from the stored organiser outputs (round_1, round_2).
Writes reviews/S_results/r2_paint_*.csv and r2_paint_tables.md.  Never loads the .npy images.
Usage: python -I reviews/S_scripts/r2_paint_tables.py   (intermediate pickle in /tmp/revS2_paint)"""
import sys, os, json, csv, pickle
sys.dont_write_bytecode = True
import numpy as np
from scipy import ndimage as ndi
from scipy.cluster.hierarchy import linkage, fcluster

LAB = '/lab'
RES = f'{LAB}/reviews/S_results'
TMP = '/tmp/revS2_paint'
RUNS = ['round_1', 'round_2']
WOMEN = [f'w{i:02d}' for i in range(1, 39)]
IMS = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
S8 = np.ones((3, 3), bool)
OFF = {r: [(dy, dx) for dy in range(-r, r+1) for dx in range(-r, r+1) if dy*dy+dx*dx <= r*r] for r in (1, 3, 4)}


def near_labels(sl, y, x, r):
    """set of stroke labels with a pixel within Euclidean distance r of (rounded) point (y, x)."""
    H, W = sl.shape; iy, ix = int(round(y)), int(round(x)); s = set()
    for dy, dx in OFF[r]:
        yy, xx = iy+dy, ix+dx
        if 0 <= yy < H and 0 <= xx < W and sl[yy, xx]: s.add(int(sl[yy, xx]))
    return s


def match(tl, nt, lab, sc, thr, px):
    """organiser matching (as reviews/S_scripts/match.py): returns found{target j: answer label k}, false [k], answered ks, centroids."""
    ks = [k for k in range(1, len(sc)+1) if sc[k-1] >= thr]
    acent = ndi.center_of_mass(np.ones_like(lab), lab, ks) if ks else []
    edts = [ndi.distance_transform_edt(tl != j) for j in range(1, nt+1)] if nt else []
    cand = []
    for i, k in enumerate(ks):
        if nt:
            iy, ix = int(round(acent[i][0])), int(round(acent[i][1]))
            d = [e[iy, ix]*px for e in edts]; j = int(np.argmin(d))
            if d[j] <= 2.0: cand.append((sc[k-1], i, j))
    found = {}; used = set()
    for s, i, j in sorted(cand, key=lambda z: -z[0]):
        if j in found: continue
        found[j] = ks[i]; used.add(i)
    false = [ks[i] for i in range(len(ks)) if i not in used]
    return found, false


def per_image(w, im):
    t = np.load(f'{LAB}/data/{w}/{im}_target.npz'); px = json.load(open(f'{LAB}/data/{w}/{im}.json'))['pixel_size_mm']
    sl, n = ndi.label(t['mc_mask'], structure=S8)
    area = np.bincount(sl.ravel(), minlength=n+1)[1:]
    cen = np.array(ndi.center_of_mass(np.ones_like(sl), sl, range(1, n+1))).reshape(-1, 2) if n else np.zeros((0, 2))
    dia = 2*np.sqrt(area/np.pi)*px
    rm = t['region_mask']; tl, nt = ndi.label(rm)
    ci = np.round(cen).astype(int)
    tgt_of = tl[ci[:, 0], ci[:, 1]] if n else np.zeros(0, int)          # target region containing the stroke centroid (0: none)
    D = dict(w=w, im=im, px=px, n=n, dia=dia, cen=cen, tgt=tgt_of, nt=nt, n_mcrows=len(t['mc']), runs={})
    if n:
        d, idx = ndi.distance_transform_edt(sl == 0, return_indices=True)
        near = np.where(d <= 4, sl[idx[0], idx[1]], 0); del d, idx
    D['tregions'] = []
    for j in range(1, nt+1):
        c = ndi.center_of_mass(tl == j); a = int((tl == j).sum())
        D['tregions'].append(dict(j=j, cy=c[0], cx=c[1], eqd=2*np.sqrt(a/np.pi)*px))
    for run in RUNS:
        o = np.load(f'{LAB}/organiser_runs/{run}/outputs/{w}/{im}.npz')
        mc = np.asarray(o['mc']).reshape(-1, 3); mc = mc[mc[:, 2] >= float(o['mc_threshold'])]
        lab = o['region_labels']; sc = np.asarray(o['region_scores']); thr = float(o['region_threshold'])
        R = {}
        for r in (1, 3):
            f = np.zeros(n+1, bool); onp = np.zeros(len(mc), bool)
            for i, (y, x, _) in enumerate(mc):
                s = near_labels(sl, y, x, r)
                if s: onp[i] = True; f[list(s)] = True
            R[f'found{r}'] = f[1:]; R[f'onpaint{r}'] = onp
        # lab's criterion (work/scripts/r2_eval.py): EDT <= 4 px to paint, credited only to the NEAREST stroke
        if n:
            yy = np.clip(np.round(mc[:, 0]).astype(int), 0, sl.shape[0]-1); xx = np.clip(np.round(mc[:, 1]).astype(int), 0, sl.shape[1]-1)
            st = near[yy, xx]
            f = np.zeros(n+1, bool); f[st[st > 0]] = True; R['foundlab'] = f[1:]
        else:
            R['foundlab'] = np.zeros(0, bool)
        H, W = lab.shape
        yy = np.clip(np.round(mc[:, 0]).astype(int), 0, H-1); xx = np.clip(np.round(mc[:, 1]).astype(int), 0, W-1)
        R['mc_tgt'] = tl[yy, xx]                       # target region of each answered calcification
        R['mc_lab'] = lab[yy, xx]                      # operator region label under each answered calcification
        R['n_mc'] = len(mc)
        nk = len(sc)
        rc = ndi.center_of_mass(np.ones_like(lab), lab, range(1, nk+1)) if nk else []
        R['regs'] = [(k, float(rc[k-1][0]), float(rc[k-1][1]), float(sc[k-1]), sc[k-1] >= thr) for k in range(1, nk+1)]
        R['thr'] = thr
        R['stroke_lab'] = lab[ci[:, 0], ci[:, 1]] if n else np.zeros(0, int)   # operator label under each stroke centroid
        if 'recent' in im:
            R['found'], R['false'] = match(tl, nt, lab, sc, thr, px)
        R['mc_xy'] = mc[:, :2]
        R['mc_score'] = mc[:, 2]
        D['runs'][run] = R
        del lab, o
    return D


def collect():
    os.makedirs(TMP, exist_ok=True); fn = f'{TMP}/per_image.pkl'
    if os.path.exists(fn): return pickle.load(open(fn, 'rb'))
    A = {}
    for w in WOMEN:
        fw = f'{TMP}/{w}.pkl'
        if os.path.exists(fw): A.update(pickle.load(open(fw, 'rb'))); continue
        B = {(w, im): per_image(w, im) for im in IMS}
        pickle.dump(B, open(fw, 'wb')); A.update(B)
        print(w, flush=True)
    pickle.dump(A, open(fn, 'wb')); return A


def wcsv(name, header, rows):
    with open(f'{RES}/r2_paint_{name}.csv', 'w', newline='') as f:
        c = csv.writer(f); c.writerow(header); c.writerows(rows)


def md(header, rows):
    s = '| ' + ' | '.join(header) + ' |\n|' + '---|'*len(header) + '\n'
    for r in rows: s += '| ' + ' | '.join(str(x) for x in r) + ' |\n'
    return s


def fmt(x, p=2):
    return '' if x is None else (f'{x:.{p}f}' if isinstance(x, (float, np.floating)) else str(x))


def main():
    A = collect(); out = []
    # ---------- checks
    out.append('# Reviewer S, round 2 -- paint (calcification strokes) vs. the operator\'s answers\n')
    out.append('Script: `reviews/S_scripts/r2_paint_tables.py` (stored organiser outputs `organiser_runs/round_{1,2}/outputs`, target files; no image pixels used).\n')
    out.append('## Definitions and how they differ from the lab\'s criterion\n')
    out.append('- Stroke = 8-connected component of `mc_mask`; diameter = 2*sqrt(pixel count/pi)*pixel_size_mm. '
               'Answered calcification = `mc` row with score >= `mc_threshold`; answered region = label k with `region_scores[k-1] >= region_threshold`.\n'
               '- **Found (this review)**: a stroke is found if an answered calcification (coordinates rounded) lies within Euclidean distance 3 px of any pixel of the stroke '
               '(disc dilation, r = 3; sensitivity column with r = 1). One calcification can find several strokes if they are within 3 px of it.\n'
               '- **Lab criterion** (`work/scripts/r2_eval.py`, `mcstats`): distance transform to the paint, threshold **4 px**, and each calcification is credited only to the '
               '**nearest** stroke (one stroke per answer). Diameter classes are the same formula. The lab ran it on its own pickled run (`eval_FINAL.txt`), not on the organiser outputs.\n'
               '- A stroke is "inside a target region" if its centroid pixel lies in `region_mask` (target regions = 4-connected components of `region_mask`, as in the organiser matching). '
               'Region matching reproduces the organiser\'s rule (answer centroid inside or within 2 mm of the nearest target; each target found once, by the highest score).\n'
               '- "On paint" for an answered calcification = within 3 px of a stroke.\n')
    bins4 = [0, 0.3, 1.0, 1.5, 99]
    lines = []
    for run in RUNS:
        for key, lbl in (('foundlab', 'lab criterion (4 px, nearest stroke)'), ('found3', 'review r=3 px'), ('found1', 'review r=1 px')):
            ns = np.zeros(4, int); nf = np.zeros(4, int)
            for D in A.values():
                if D['n'] == 0: continue
                cl = np.digitize(D['dia'], bins4)-1; f = D['runs'][run][key]
                for c in range(4): ns[c] += (cl == c).sum(); nf[c] += f[cl == c].sum()
            onp = sum(int(D['runs'][run]['onpaint3'].sum()) for D in A.values()); offp = sum(D['runs'][run]['n_mc'] for D in A.values())-onp
            lines.append(f'| {run} | {lbl} | {nf[0]}/{ns[0]} | {nf[1]}/{ns[1]} | {nf[2]}/{ns[2]} | {nf[3]}/{ns[3]} | ' + (f'{onp} / {offp}' if key == 'found3' else '') + ' |')
    out.append('## Check against the lab total (all 152 images)\n')
    out.append('Lab (`work/r2/eval_FINAL.txt`): `<0.3: 14/518 | 0.3-1: 324/536 | 1-1.5: 88/118 | >=1.5: 148/158 | answers on paint 648, away 658`.\n')
    out.append('| run | criterion | <0.3 | 0.3-1 | 1-1.5 | >=1.5 | answers on / off paint (3 px) |\n|---|---|---|---|---|---|---|\n' + '\n'.join(lines) + '\n')
    nstr = sum(D['n'] for D in A.values()); nrows = sum(D['n_mcrows'] for D in A.values())
    out.append(f'\nTotal strokes (8-connected components) {nstr}; rows in the target files\' `mc` arrays {nrows}.\n')
    # match check vs organiser csv
    for run in RUNS:
        rows = list(csv.DictReader(open(f'{LAB}/organiser_runs/{run}/errors_by_woman.csv'))); bad = 0
        for r in rows:
            w = r['woman']; nt = sum(A[(w, im)]['nt'] for im in IMS[:2])
            nm = sum(A[(w, im)]['nt']-len(A[(w, im)]['runs'][run]['found']) for im in IMS[:2])
            nf = sum(len(A[(w, im)]['runs'][run]['false']) for im in IMS[:2])
            if (nt, nm, nf) != (int(r['target_regions']), int(r['target_regions_not_found']), int(r['false_regions'])): bad += 1
        tot_m = sum(A[(w, im)]['nt']-len(A[(w, im)]['runs'][run]['found']) for w in WOMEN for im in IMS[:2])
        tot_f = sum(len(A[(w, im)]['runs'][run]['false']) for w in WOMEN for im in IMS[:2])
        out.append(f'- Region matching {run}: {tot_m} targets missed, {tot_f} false answer regions on recent images; women disagreeing with `errors_by_woman.csv`: {bad}.\n')

    # ---------- T1
    edges = [0, 0.2, 0.3, 0.5, 0.7, 1.0, 1.5, 2.5, 99]
    names = ['<0.2', '0.2-0.3', '0.3-0.5', '0.5-0.7', '0.7-1.0', '1.0-1.5', '1.5-2.5', '>=2.5']
    locs = ['recent, inside target region', 'recent, outside target regions', 'prior']
    T1 = []
    for loc in locs:
        for c, nm in enumerate(names):
            row = [loc, nm]; first = True
            for run in RUNS:
                n_ = 0; f3 = 0; f1 = 0
                for D in A.values():
                    if D['n'] == 0: continue
                    if loc == 'prior' and 'prior' not in D['im']: continue
                    if loc != 'prior' and 'recent' not in D['im']: continue
                    sel = (np.digitize(D['dia'], edges)-1 == c)
                    if loc.startswith('recent, inside'): sel &= D['tgt'] > 0
                    elif loc.startswith('recent, outside'): sel &= D['tgt'] == 0
                    n_ += sel.sum(); f3 += D['runs'][run]['found3'][sel].sum(); f1 += D['runs'][run]['found1'][sel].sum()
                if first: row.append(int(n_)); first = False
                row += [int(f3), fmt(f3/n_ if n_ else None), int(f1), fmt(f1/n_ if n_ else None)]
            T1.append(row)
    h1 = ['location', 'diameter mm', 'n strokes', 'r1 found (3px)', 'r1 frac', 'r1 found (1px)', 'r1 frac (1px)', 'r2 found (3px)', 'r2 frac', 'r2 found (1px)', 'r2 frac (1px)']
    wcsv('T1_found_by_diameter', h1, T1)
    out.append('\n## T1. Strokes found, by diameter class x location x run\n\nr1 = round_1, r2 = round_2. Found with the 3 px criterion; the 1 px columns show the sensitivity to the criterion.\n\n' + md(h1, T1))

    # ---------- T2
    T2 = []; h2 = ['woman', 'view', 'target', 'centroid row', 'centroid col', 'eq. diam mm', 'n strokes', 'stroke diam Q1', 'median', 'Q3', 'n strokes >=0.2mm',
                   'r1 strokes found', 'r2 strokes found', 'r1 answered mc in region', 'r1 of which on paint', 'r2 answered mc in region', 'r2 of which on paint',
                   'r1 region found', 'r1 score', 'r2 region found', 'r2 score']
    for w in WOMEN:
        for im in IMS[:2]:
            D = A[(w, im)]
            for tr in D['tregions']:
                j = tr['j']; sel = D['tgt'] == j; d = D['dia'][sel]
                q = np.percentile(d, [25, 50, 75]) if len(d) else [None]*3
                row = [w, im.split('_')[0], j, f"{tr['cy']:.0f}", f"{tr['cx']:.0f}", fmt(tr['eqd'], 1), int(sel.sum()), fmt(q[0]), fmt(q[1]), fmt(q[2]), int((d >= 0.2).sum())]
                row += [int(D['runs'][run]['found3'][sel].sum()) for run in RUNS]
                for run in RUNS:
                    R = D['runs'][run]; inn = R['mc_tgt'] == j
                    row += [int(inn.sum()), int((inn & R['onpaint3']).sum())]
                for run in RUNS:
                    R = D['runs'][run]; k = R['found'].get(j-1)
                    row += ['yes' if k else 'no', fmt(R['regs'][k-1][3]) if k else '']
                T2.append(row)
    wcsv('T2_target_regions', h2, T2)
    out.append(f'\n## T2. Target regions ({len(T2)})\n\nStrokes "inside" = centroid in the region. Answered calcifications inside = rounded position in the region; on paint = within 3 px of a stroke. '
               'Score = score of the answer region that finds the target (blank if missed).\n\n' + md(h2, T2))

    # ---------- T3
    T3 = []; h3 = ['woman', 'view', 'answer label', 'centroid row', 'centroid col', 'score', 'answered mc in region', 'of which on paint', 'strokes in region (centroid)', 'of which >=0.2mm']
    for w in WOMEN:
        for im in IMS[:2]:
            D = A[(w, im)]; R = D['runs']['round_2']
            for k in R['false']:
                _, cy, cx, s, _ = R['regs'][k-1]; inn = R['mc_lab'] == k; ss = R['stroke_lab'] == k
                T3.append([w, im.split('_')[0], k, f'{cy:.0f}', f'{cx:.0f}', fmt(s), int(inn.sum()), int((inn & R['onpaint3']).sum()), int(ss.sum()), int((ss & (D['dia'] >= 0.2)).sum())])
    wcsv('T3_false_regions_round2', h3, T3)
    out.append(f'\n## T3. Answered regions on recent images in round_2 that found no target ({len(T3)})\n\n' + md(h3, T3))

    # ---------- T4
    T4 = []; h4 = ['woman', 'view', 'centroid row', 'centroid col', 'n strokes', 'extent mm', 'median stroke diam mm', 'max stroke diam mm',
                   'r2 answered mc on these strokes', 'r2 answer region within 5 mm', 'r2 answer score', 'r2 sub-threshold region within 5 mm', 'r2 best sub-threshold score']
    for w in WOMEN:
        for im in IMS[:2]:
            D = A[(w, im)]; px = D['px']
            if D['n'] == 0: continue
            idx = np.where((D['tgt'] == 0) & (D['dia'] >= 0.2))[0]
            if len(idx) < 3: continue
            P = D['cen'][idx]*px
            cl = fcluster(linkage(P, 'single'), t=5.0, criterion='distance')
            R = D['runs']['round_2']
            for c in np.unique(cl):
                m = cl == c
                if m.sum() < 3: continue
                Q = P[m]; ext = float(np.max(np.sqrt(((Q[:, None]-Q[None])**2).sum(-1))))
                cen = D['cen'][idx[m]].mean(0)
                ans = []; sub = []
                for (k, cy, cx, s, a) in R['regs']:
                    dmin = np.min(np.sqrt(((Q-np.array([cy, cx])*px)**2).sum(1)))
                    if dmin <= 5.0: (ans if a else sub).append(s)
                nmc = int(R['found3'][idx[m]].sum())
                T4.append([w, im.split('_')[0], f'{cen[0]:.0f}', f'{cen[1]:.0f}', int(m.sum()), fmt(ext, 1), fmt(float(np.median(D['dia'][idx[m]]))), fmt(float(D['dia'][idx[m]].max())),
                           nmc, 'yes' if ans else 'no', fmt(max(ans)) if ans else '', 'yes' if sub else 'no', fmt(max(sub)) if sub else ''])
    wcsv('T4_benign_groups', h4, T4)
    na = sum(r[9] == 'yes' for r in T4); nsub = sum(r[9] == 'no' and r[11] == 'yes' for r in T4)
    nwom = len(set(r[0] for r in T4)); nwa = len(set(r[0] for r in T4 if r[9] == 'yes'))
    out.append(f'\n## T4. Painted groups outside target regions on recent images\n\nStrokes >= 0.2 mm with centroid outside every target region, single linkage on centroids at 5 mm; groups of >= 3 strokes. '
               f'"r2 answered mc on these strokes" = number of the group\'s strokes found (3 px) in round_2. Answer / sub-threshold region "within 5 mm" = centroid of the operator region within 5 mm of a stroke centroid of the group.\n\n'
               f'**{len(T4)} painted groups** (in {nwom} women); round_2 answers **{na}** of them with a region above threshold (in {nwa} women); '
               f'{nsub} more have only a below-threshold region nearby.\n\n' + md(h4, T4))

    # ---------- T5
    T5 = []; h5 = ['woman'] + [f'{im} strokes>=0.2' for im in IMS] + [f'{im} r2 mc on/off paint' for im in IMS]
    for w in WOMEN:
        row = [w] + [int((A[(w, im)]['dia'] >= 0.2).sum()) for im in IMS]
        for im in IMS:
            R = A[(w, im)]['runs']['round_2']; on = int(R['onpaint3'].sum()); row.append(f"{on}/{R['n_mc']-on}")
        T5.append(row)
    tot = ['total'] + [sum(r[i] for r in T5) for i in range(1, 5)]
    for i in range(5, 9):
        a = [list(map(int, r[i].split('/'))) for r in T5]; tot.append(f'{sum(x[0] for x in a)}/{sum(x[1] for x in a)}')
    T5.append(tot)
    wcsv('T5_per_woman', h5, T5)
    out.append('\n## T5. Per woman: strokes >= 0.2 mm and round_2 answered calcifications (on paint / off paint, 3 px)\n\n' + md(h5, T5))
    open(f'{RES}/r2_paint_tables.md', 'w').write(''.join(out))
    print(''.join(out[:12]))


if __name__ == '__main__':
    main()
