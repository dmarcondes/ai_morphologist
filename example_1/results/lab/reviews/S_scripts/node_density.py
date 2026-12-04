"""Node vs compact-body descriptors at the operator's answered points inside answer regions (recent images).
D1 'arms' (bright ridges leaving the point on circles 0.6/0.9/1.2 mm), D2 'density' (peak contrast, half-height body).
Read-only on the lab; writes /tmp/revS/node/{points.csv,node_density.md,examples.png}. 4 worker processes."""
import os, sys
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
sys.dont_write_bytecode = True
import json, csv
import numpy as np
from scipy import ndimage as ndi
from multiprocessing import Pool

LAB = '/lab'
OUT = '/tmp/revS/node'
S8 = np.ones((3, 3), bool)
RADII = (0.6, 0.9, 1.2)
NANG = 144
ANG = np.arange(NANG)*2*np.pi/NANG
TEXTURE = [('w34', 'CC'), ('w02', 'MLO'), ('w09', 'CC'), ('w17', 'MLO'), ('w10', 'MLO')]


def runs(mask):
    """maximal circular runs of True; returns list of (start, length). A full circle is one run."""
    n = len(mask)
    if not mask.any(): return []
    if mask.all(): return [(0, n)]
    k = int(np.argmin(mask))                     # start at a False sample, so no run wraps
    m = np.roll(mask, -k)
    d = np.diff(np.r_[0, m.astype(int), 0])
    st = np.nonzero(d == 1)[0]; en = np.nonzero(d == -1)[0]
    return [((s+k) % n, e-s) for s, e in zip(st, en)]


def describe(a, sm, y, x, px):
    """D1 and D2 at pixel (y, x). a raw float image, sm Gaussian sigma=1 px."""
    H, W = a.shape
    iy, ix = int(round(y)), int(round(x))
    R = int(np.ceil(2.5/px))+2
    y0, y1, x0, x1 = max(iy-R, 0), min(iy+R+1, H), max(ix-R, 0), min(ix+R+1, W)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    rr = np.hypot(yy-iy, xx-ix)*px
    ann = a[y0:y1, x0:x1][(rr >= 1.5) & (rr <= 2.5)]
    b = float(np.median(ann)); s = float(1.4826*np.median(np.abs(ann-b)))
    near = np.hypot(yy-iy, xx-ix) <= 2.0
    sw = sm[y0:y1, x0:x1]
    k = np.argmax(np.where(near, sw, -np.inf)); py, pxx = yy.ravel()[k], xx.ravel()[k]
    p = float(sw.ravel()[k])
    thr = max(b+0.35*(p-b), b+2*s)
    out = dict(b=b, s=s, p=p, thr=thr)
    counts, fracs, full, arcs = [], [], 0, []
    for r in RADII:
        rp = r/px
        Y = iy+rp*np.sin(ANG); X = ix+rp*np.cos(ANG)
        v = ndi.map_coordinates(sm, [Y, X], order=1, mode='nearest')
        m = v > thr
        rs = runs(m)
        if len(rs) == 1 and rs[0][1] == NANG: full += 1
        counts.append(len(rs)); fracs.append(float(m.mean())); arcs.append(rs)
    for r, c in zip(RADII, counts): out[f'arms_{r}'] = c
    out['arms'] = float(np.median(counts)); out['armfrac'] = float(np.mean(fracs)); out['n_full_ring'] = full
    out['c'] = (p-b)/s if s > 0 else np.nan
    # half-height body in a 3 mm window centred on the point
    h = int(round(1.5/px))
    wy0, wy1, wx0, wx1 = max(iy-h, 0), min(iy+h+1, H), max(ix-h, 0), min(ix+h+1, W)
    hm = sm[wy0:wy1, wx0:wx1] > b+(p-b)/2
    lab, _ = ndi.label(hm, structure=S8)
    L = lab[py-wy0, pxx-wx0]
    if L > 0 and p > b:
        comp = lab == L
        area = float(comp.sum())*px*px
        touch = bool(comp[0].any() or comp[-1].any() or comp[:, 0].any() or comp[:, -1].any())
    else:
        area, touch = px*px, False
    out['area_mm2'] = area; out['eqd_mm'] = 2*np.sqrt(area/np.pi); out['touch'] = int(touch)
    out['ratio'] = out['c']/out['eqd_mm']
    return out, arcs


def process(job):
    w, view = job
    dd = f'{LAB}/data/{w}'
    px = float(json.load(open(f'{dd}/{view}_recent.json'))['pixel_size_mm'])
    a = np.load(f'{dd}/{view}_recent.npy').astype(np.float32)
    t = np.load(f'{dd}/{view}_recent_target.npz')
    paint = t['mc_mask'].astype(bool); reg = t['region_mask'].astype(bool)
    o = np.load(f'{LAB}/organiser_runs/round_1/outputs/{w}/{view}_recent.npz')
    mc = o['mc'].reshape(-1, 3); mthr = float(o['mc_threshold'])
    RL = o['region_labels']; rsc = np.asarray(o['region_scores']).ravel(); rthr = float(o['region_threshold'])
    sm = ndi.gaussian_filter(a, 1.0)
    # polarity: painted strokes eqd >= 0.3 mm, mean inside minus median of a 5-10 px ring
    slab, ns = ndi.label(paint, structure=S8)
    pol = []
    tlab, nt = ndi.label(reg, structure=S8)
    strokes = []
    for k, sl in enumerate(ndi.find_objects(slab), 1):
        sub = slab[sl] == k; ys, xs = np.nonzero(sub); ys = ys+sl[0].start; xs = xs+sl[1].start
        eqd = 2*np.sqrt(len(ys)*px*px/np.pi)
        cy, cx = ys.mean(), xs.mean()
        if eqd >= 0.3:
            m = 12
            Y0, Y1, X0, X1 = max(sl[0].start-m, 0), min(sl[0].stop+m, a.shape[0]), max(sl[1].start-m, 0), min(sl[1].stop+m, a.shape[1])
            e = ndi.distance_transform_edt(slab[Y0:Y1, X0:X1] != k)
            ring = (e > 5) & (e <= 10) & ~paint[Y0:Y1, X0:X1]
            if ring.sum() >= 20:
                pol.append(float(a[ys, xs].mean()-np.median(a[Y0:Y1, X0:X1][ring])))
        if 0.2 <= eqd <= 1.0 and reg[int(round(cy)), int(round(cx))]:
            strokes.append((cy, cx, eqd, int(tlab[int(round(cy)), int(round(cx))])))
    pol = np.array(pol)
    # matching (user rule): centroid inside region_mask or within 2 mm of it
    dt = ndi.distance_transform_edt(~reg)*px if reg.any() else np.full(a.shape, np.inf)
    dpaint = ndi.distance_transform_edt(~paint) if paint.any() else np.full(a.shape, np.inf)
    regions = {}
    for j, sl in enumerate(ndi.find_objects(RL), 1):
        if sl is None or j-1 >= len(rsc) or rsc[j-1] < rthr: continue
        ys, xs = np.nonzero(RL[sl] == j)
        cy, cx = ys.mean()+sl[0].start, xs.mean()+sl[1].start
        icy, icx = int(round(cy)), int(round(cx))
        d = float(dt[icy, icx])
        tgt = 0
        if d <= 2.0:
            if reg[icy, icx]: tgt = int(tlab[icy, icx])
            else:   # nearest target pixel
                Y0, Y1, X0, X1 = max(icy-40, 0), icy+41, max(icx-40, 0), icx+41
                ty, tx = np.nonzero(tlab[Y0:Y1, X0:X1] > 0)
                q = np.argmin(np.hypot(ty+Y0-icy, tx+X0-icx)); tgt = int(tlab[ty[q]+Y0, tx[q]+X0])
        regions[j] = dict(w=w, view=view, region=j, score=float(rsc[j-1]), cy=cy, cx=cx, dist_target_mm=d,
                          found=int(d <= 2.0), target=tgt, area_mm2=len(ys)*px*px)
    rows, arcs_all = [], {}
    for i, (y, x, sc) in enumerate(mc):
        if sc < mthr: continue
        iy, ix = int(round(y)), int(round(x))
        j = int(RL[iy, ix])
        if j == 0 or j not in regions: continue
        dsc, arcs = describe(a, sm, y, x, px)
        rg = regions[j]
        rows.append(dict(kind='answer', w=w, view=view, y=float(y), x=float(x), mc_score=float(sc), region=j,
                         region_score=rg['score'], found=rg['found'], target=rg['target'],
                         on_paint=int(dpaint[iy, ix] <= 3), dist_paint_px=float(dpaint[iy, ix]), px=px, stroke_eqd=np.nan, **dsc))
        arcs_all[(w, view, 'answer', float(y), float(x))] = arcs
    for cy, cx, eqd, tg in strokes:
        dsc, arcs = describe(a, sm, cy, cx, px)
        j = int(RL[int(round(cy)), int(round(cx))])
        rows.append(dict(kind='stroke', w=w, view=view, y=float(cy), x=float(cx), mc_score=np.nan, region=j,
                         region_score=regions[j]['score'] if j in regions else np.nan,
                         found=regions[j]['found'] if j in regions else -1, target=tg, on_paint=1, dist_paint_px=0.0,
                         px=px, stroke_eqd=eqd, **dsc))
        arcs_all[(w, view, 'stroke', float(cy), float(cx))] = arcs
    targets = [dict(w=w, view=view, target=k, area_mm2=float((tlab == k).sum())*px*px) for k in range(1, nt+1)]
    print(w, view, len(rows), 'polarity: n', len(pol), 'frac>0', round(float((pol > 0).mean()), 3) if len(pol) else None, flush=True)
    return rows, list(regions.values()), targets, pol.tolist(), arcs_all


# ------------------------------------------------------------------ report
def q(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    if not len(v): return '-'
    a, b, c = np.percentile(v, (25, 50, 75))
    return f'{b:.2f} [{a:.2f}, {c:.2f}]'


def montage(sel, arcs_all):
    from PIL import Image, ImageDraw, ImageFont
    F = ImageFont.load_default(size=12)
    tiles = []
    for r in sel:
        w, view = r['w'], r['view']; px = r['px']
        a = np.load(f'{LAB}/data/{w}/{view}_recent.npy').astype(np.float32)
        h = int(round(2.0/px)); iy, ix = int(round(r['y'])), int(round(r['x']))
        cr = np.pad(a, h)[iy:iy+2*h+1, ix:ix+2*h+1]
        lo, hi = np.percentile(cr, (1, 99.9)); hi = max(hi, lo+1)
        g = np.clip((cr-lo)/(hi-lo)*255, 0, 255).astype(np.uint8)
        Z = 8; im = Image.fromarray(g).resize((g.shape[1]*Z, g.shape[0]*Z), Image.NEAREST).convert('RGB')
        dr = ImageDraw.Draw(im)
        c0 = (h+0.5)*Z
        arcs = arcs_all[(w, view, r['kind'], r['y'], r['x'])]
        for rad, rs in zip(RADII, arcs):
            R = rad/px*Z
            dr.ellipse([c0-R, c0-R, c0+R, c0+R], outline=(0, 200, 255), width=1)
            for s, n in rs:
                pts = [(c0+R*np.cos(ANG[(s+t) % NANG]), c0+R*np.sin(ANG[(s+t) % NANG])) for t in range(n)]
                if len(pts) == 1: pts = pts*2
                dr.line(pts, fill=(255, 40, 40), width=4)
        dr.ellipse([c0-3, c0-3, c0+3, c0+3], outline=(255, 255, 0))
        txt = (f"{r['group']} {w} {view} R{r['region']} ({r['_tag']})\narms {r['arms_0.6']}/{r['arms_0.9']}/{r['arms_1.2']} "
               f"c={r['c']:.1f} d={r['eqd_mm']:.2f}{' T' if r['touch'] else ''}")
        dr.multiline_text((4, 3), txt, fill=(255, 255, 255), font=F, stroke_width=1, stroke_fill=(0, 0, 0))
        tiles.append(im)
    T = max(t.width for t in tiles)
    can = Image.new('RGB', (6*T+5*4, 2*T+4), (255, 255, 255))
    for i, t in enumerate(tiles): can.paste(t, ((i % 6)*(T+4), (i//6)*(T+4)))
    can.save(f'{OUT}/examples.png')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    women = sorted(d for d in os.listdir(f'{LAB}/data') if d.startswith('w'))
    jobs = [(w, v) for w in women for v in ('CC', 'MLO')]
    with Pool(4) as pool: res = pool.map(process, jobs, chunksize=1)
    rows = [r for x in res for r in x[0]]; regions = [r for x in res for r in x[1]]
    targets = [t for x in res for t in x[2]]; pol = np.array([p for x in res for p in x[3]])
    arcs_all = {}
    for x in res: arcs_all.update(x[4])
    # texture regions: highest-scoring false region of each named image
    tex = set()
    for w, v in TEXTURE:
        fr = [r for r in regions if r['w'] == w and r['view'] == v and not r['found']]
        if fr: tex.add((w, v, max(fr, key=lambda r: r['score'])['region']))
        if len(fr) > 1: print('note: several false regions in', w, v, [(r['region'], round(r['score'], 2)) for r in fr])
    for r in rows:
        if r['kind'] == 'stroke': r['group'] = 'G0'
        elif r['on_paint']: r['group'] = 'G1' if r['found'] else 'G2'
        elif not r['found']: r['group'] = 'G3' if (r['w'], r['view'], r['region']) in tex else 'G4'
        else: r['group'] = 'G5'
        r['compact'] = int(r['arms'] <= 1 and not r['touch'])
    cols = ['group', 'kind', 'w', 'view', 'y', 'x', 'mc_score', 'region', 'region_score', 'found', 'target', 'on_paint',
            'dist_paint_px', 'stroke_eqd', 'px', 'b', 's', 'p', 'thr', 'arms_0.6', 'arms_0.9', 'arms_1.2', 'arms', 'armfrac',
            'n_full_ring', 'c', 'area_mm2', 'eqd_mm', 'touch', 'ratio', 'compact']
    with open(f'{OUT}/points.csv', 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); wr.writeheader(); wr.writerows(rows)
    with open(f'{OUT}/regions.json', 'w') as f: json.dump(dict(regions=regions, targets=targets, tex=sorted(tex)), f, default=float)
    # ---- tables
    L = []
    nf = sum(1 for r in regions if not r['found']); nfo = sum(1 for r in regions if r['found'])
    L.append(f'answer regions on recent images: {len(regions)} ({nfo} found-target by the 2 mm centroid rule, {nf} false); '
             f'target regions (8-connected): {len(targets)}. Polarity: {len(pol)} painted strokes >= 0.3 mm, mean minus ring '
             f'median > 0 in {np.mean(pol > 0):.1%} (median {np.median(pol):.0f} grey levels): calcium is bright, no inversion.\n')
    L.append('| group | n | arms | armfrac | c | eqd mm | ratio | touch | arms<=1 | compact |')
    L.append('|---|---|---|---|---|---|---|---|---|---|')
    for g in ['G0', 'G1', 'G2', 'G3', 'G4', 'G5']:
        R = [r for r in rows if r['group'] == g]
        if not R: L.append(f'| {g} | 0 |'); continue
        f_ = lambda k: [r[k] for r in R]
        L.append(f"| {g} | {len(R)} | {q(f_('arms'))} | {q(f_('armfrac'))} | {q(f_('c'))} | {q(f_('eqd_mm'))} | {q(f_('ratio'))} | "
                 f"{np.mean(f_('touch')):.2f} | {np.mean([x <= 1 for x in f_('arms')]):.2f} | {np.mean(f_('compact')):.2f} |")
    TAB_G = '\n'.join(L)
    # per region
    for rg in regions:
        P = [r for r in rows if r['kind'] == 'answer' and r['w'] == rg['w'] and r['view'] == rg['view'] and r['region'] == rg['region']]
        rg['n'] = len(P); rg['n_paint'] = sum(r['on_paint'] for r in P)
        rg['med_arms'] = float(np.median([r['arms'] for r in P])) if P else np.nan
        rg['med_c'] = float(np.median([r['c'] for r in P])) if P else np.nan
        rg['f_arms2'] = float(np.mean([r['arms'] >= 2 for r in P])) if P else np.nan
        rg['n_compact'] = sum(r['compact'] for r in P)
        rg['keep3'] = int(rg['n_compact'] >= min(3, rg['n']))
        rg['keep2'] = int(rg['n_compact'] >= min(2, rg['n']))
        rg['tex'] = int((rg['w'], rg['view'], rg['region']) in tex)
    L = ['| region | score | found (target) | n pts (on paint) | median arms | median c | frac arms>=2 | n compact | keep>=3 | keep>=2 |',
         '|---|---|---|---|---|---|---|---|---|---|']
    for rg in sorted(regions, key=lambda r: (r['found'], r['w'], r['view'], r['region'])):
        L.append(f"| {rg['w']} {rg['view']} R{rg['region']}{' (G3)' if rg['tex'] else ''} | {rg['score']:.2f} | "
                 f"{'T'+str(rg['target']) if rg['found'] else 'false'} | {rg['n']} ({rg['n_paint']}) | {rg['med_arms']:.1f} | "
                 f"{rg['med_c']:.1f} | {rg['f_arms2']:.2f} | {rg['n_compact']} | {rg['keep3']} | {rg['keep2']} |")
    TAB_R = '\n'.join(L)
    summ = []
    for key in ('keep3', 'keep2'):
        rf = sum(1 for r in regions if not r['found'] and not r[key]); rt = sum(1 for r in regions if r['found'] and not r[key])
        found_before = {(r['w'], r['view'], r['target']) for r in regions if r['found']}
        found_after = {(r['w'], r['view'], r['target']) for r in regions if r['found'] and r[key]}
        lost = sorted(found_before-found_after)
        wom_b = {r['w'] for r in regions if r['found']}; wom_a = {r['w'] for r in regions if r['found'] and r[key]}
        wom_any_a = {r['w'] for r in regions if r[key]}
        summ.append(dict(rule=key, removed_false=rf, removed_found=rt, lost_targets=lost, targets_found_before=len(found_before),
                         women_lost=sorted(wom_b-wom_any_a)))
    json.dump(summ, open(f'{OUT}/rule_summary.json', 'w'), default=str, indent=1)
    open(f'{OUT}/_tables.md', 'w').write(TAB_G+'\n\n'+TAB_R+'\n\n'+json.dumps(summ, default=str, indent=1))
    # ---- montage: 6 G3 (one per region first, by mc score), 6 G1 (spread across regions)
    def pick(g, n):
        R = sorted([r for r in rows if r['group'] == g], key=lambda r: -r['mc_score'])
        out, seen = [], set()
        for r in R:
            k = (r['w'], r['view'], r['region'])
            if k not in seen: out.append(r); seen.add(k)
            if len(out) == n: break
        for r in R:
            if len(out) == n: break
            if r not in out: out.append(r)
        for r in out: r['_tag'] = f"s={r['mc_score']:.1f}"
        return out
    montage(pick('G3', 6)+pick('G1', 6), arcs_all)
    print(TAB_G); print(TAB_R); print(json.dumps(summ, default=str, indent=1))
