"""What the operator does at the painted calcifications (strokes) and in the target regions.

    python3 writer/scripts/m_paint.py <runs_dir> <out_txt>
    e.g. python3 writer/scripts/m_paint.py writer/work/runs/lab writer/work/m_paint.txt

Definitions
- stroke: 8-connected component of mc_mask (data/wNN/<image>_target.npz); diameter = sqrt(4 area / pi) * pixel size (mm).
- object row: row of the run's mc (<runs_dir>/wNN/<image>.npz); answered calcification: mc score >= mc_threshold.
- "at a stroke": Euclidean distance from the row's (y, x) (rounded to the pixel) to the stroke's mask <= 6 px.
- a stroke is "inside" a target region when at least one of its pixels lies in that region (8-connected component of
  region_mask); "outside" otherwise. The number of strokes straddling a region border is printed.
- an object is inside a region when its rounded (y, x) pixel is in the region. Objects S, body row ib and single-image groups
  come from <runs_dir>/wNN/internals.pkl (columns y, x of o located through <runs_dir>/columns.json; o rows are in the same order as mc rows; checked).
- ">= 3 objects within one disc of radius 8 mm": some triple of objects with S >= -3 inside the region has a minimal enclosing
  circle of radius <= 8 mm (the disc itself need not lie inside the region).
- found / final score: writer/scripts/evaluate.py image_errors (answer region centroid inside or within 2 mm, each target found
  once by the highest-scoring answer region).
Sections (a)-(e) as in the task card H2. Deterministic, no randomness.
"""
import sys, os, json, glob, pickle, itertools, importlib.util
import numpy as np
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
spec = importlib.util.spec_from_file_location('evaluate_h2', os.path.join(HERE, 'evaluate.py'))
EV = importlib.util.module_from_spec(spec); spec.loader.exec_module(EV)

IMAGES = ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior')
RECENT = ('CC_recent', 'MLO_recent')
NEAR = 6.0
EDGES = [0, 0.2, 0.3, 0.5, 0.7, 1.0, 1.5, 2.5, np.inf]
CLS = ['<0.2', '0.2-0.3', '0.3-0.5', '0.5-0.7', '0.7-1', '1-1.5', '1.5-2.5', '>=2.5']
S3, S7 = -3.0, float(np.log(7))
EIGHT = np.ones((3, 3), bool)


def mec_le(P, R):
    """True if some 3 points of P (n x 2, mm) fit in a disc of radius R."""
    n = len(P)
    if n < 3: return False
    D = np.sqrt(((P[:, None, :]-P[None, :, :])**2).sum(-1))
    for i in range(n-2):
        for j in range(i+1, n-1):
            if D[i, j] > 2*R: continue
            ks = np.arange(j+1, n); ks = ks[(D[i, ks] <= 2*R) & (D[j, ks] <= 2*R)]
            if not len(ks): continue
            a = D[j, ks]; b = D[i, ks]; c = np.full(len(ks), D[i, j])
            sides = np.stack([a, b, c], 1); L = sides.max(1)
            obtuse = 2*L**2 >= (sides**2).sum(1)
            s = (a+b+c)/2; area = np.sqrt(np.maximum(s*(s-a)*(s-b)*(s-c), 0))
            with np.errstate(divide='ignore', invalid='ignore'):
                circ = np.where(area > 1e-12, a*b*c/(4*area), L/2)
            rad = np.where(obtuse, L/2, circ)
            if (rad <= R+1e-9).any(): return True
    return False


def main():
    runs, out_txt = os.path.abspath(sys.argv[1]), sys.argv[2]
    COLS = json.load(open(os.path.join(runs, 'columns.json')))['COLS']
    C = {c: i for i, c in enumerate(COLS)}; YX = [C['y'], C['x']]
    strokes = []      # dict(w, n, recent, inside, diam, any, ans)
    calc = []         # answered calcs: dict(recent, body, at)
    regions = []      # per target region
    women = []
    straddle = 0
    for d in sorted(glob.glob(os.path.join(ROOT, 'data', 'w*'))):
        w = os.path.basename(d)
        I = pickle.load(open(os.path.join(runs, w, 'internals.pkl'), 'rb'))
        winfo = dict(w=w, targets=0, answers=0, best_hit=None, best_any=None, best_grp_t=None, best_grp=None)
        for n in IMAGES:
            tz = np.load(os.path.join(d, n+'_target.npz'))
            px = json.load(open(os.path.join(d, n+'.json')))['pixel_size_mm']
            view = n.split('_')[0]; recent = n in RECENT
            z = np.load(os.path.join(runs, w, n+'.npz'))
            mc = z['mc']; thr = float(z['mc_threshold'])
            it = I.get(n)
            if it is not None and len(it['o']) == len(mc):
                assert np.allclose(it['o'][:, YX], mc[:, :2])
            mm, rm = tz['mc_mask'], tz['region_mask']
            H, W = mm.shape
            yy = np.clip(np.round(mc[:, 0]).astype(int), 0, H-1) if len(mc) else np.zeros(0, int)
            xx = np.clip(np.round(mc[:, 1]).astype(int), 0, W-1) if len(mc) else np.zeros(0, int)
            ansmask = mc[:, 2] >= thr if len(mc) else np.zeros(0, bool)
            sl, ns = ndi.label(mm, structure=EIGHT)
            tl, nt = ndi.label(rm, structure=EIGHT)
            # (c) answered calcs at any stroke
            if ns:
                dist_any = ndi.distance_transform_edt(~mm)
                at_any = dist_any[yy, xx] <= NEAR
            else:
                at_any = np.zeros(len(mc), bool)
            ib = it['ib'] if it is not None else np.full(len(mc), -1)
            for i in np.flatnonzero(ansmask):
                calc.append(dict(recent=recent, body=bool(ib[i] >= 0), at=bool(at_any[i])))
            # strokes
            stroke_region = {}
            for k, s in enumerate(ndi.find_objects(sl), start=1):
                m = sl[s] == k; area = int(m.sum()); diam = np.sqrt(4*area/np.pi)*px
                tlab = np.unique(tl[s][m]); tlab = tlab[tlab > 0]
                if len(tlab) and (tl[s][m] == 0).any(): straddle += 1
                y0, y1 = max(s[0].start-7, 0), min(s[0].stop+7, H)
                x0, x1 = max(s[1].start-7, 0), min(s[1].stop+7, W)
                sel = (yy >= y0) & (yy < y1) & (xx >= x0) & (xx < x1)
                n_any = n_ans = 0
                if sel.any():
                    loc = ndi.distance_transform_edt(sl[y0:y1, x0:x1] != k)
                    near = loc[yy[sel]-y0, xx[sel]-x0] <= NEAR
                    n_any = int(near.sum()); n_ans = int((near & ansmask[sel]).sum())
                strokes.append(dict(w=w, n=n, recent=recent, inside=bool(len(tlab)), diam=diam, any=n_any, ans=n_ans))
                for t in tlab: stroke_region.setdefault(int(t), []).append(diam)
            # target regions and answers
            if recent:
                rz = z['region_labels']; rs = z['region_scores']; rthr = float(z['region_threshold'])
                ntt, miss, fa, ans = EV.image_errors(rz, rs, rthr, rm, px)
                winfo['targets'] += ntt; winfo['answers'] += len(ans)
                for a in ans:
                    if winfo['best_any'] is None or a['score'] > winfo['best_any']: winfo['best_any'] = a['score']
                    if a['hit'] and (winfo['best_hit'] is None or a['score'] > winfo['best_hit']): winfo['best_hit'] = a['score']
                hit = {a['hit']: a['score'] for a in ans if a['hit']}
                S = it['S'] if it is not None else np.zeros(0)
                o = it['o'][:, YX] if it is not None else np.zeros((0, 2))
                grp = it['regions'] if it is not None else []
                for g in grp:
                    if winfo['best_grp'] is None or g['score'] > winfo['best_grp']: winfo['best_grp'] = g['score']
                if nt:
                    dist_t, (iy, ix) = ndi.distance_transform_edt(tl == 0, return_indices=True)
                oy = np.clip(np.round(o[:, 0]).astype(int), 0, H-1) if len(o) else np.zeros(0, int)
                ox = np.clip(np.round(o[:, 1]).astype(int), 0, W-1) if len(o) else np.zeros(0, int)
                olab = tl[oy, ox] if len(o) else np.zeros(0, int)
                for t in range(1, nt+1):
                    m = tl == t; cy, cx = ndi.center_of_mass(m); diam = np.sqrt(4*m.sum()/np.pi)*px
                    ds = stroke_region.get(t, [])
                    ins = olab == t
                    P = o[ins & (S >= S3), :2]*px
                    gbest = None
                    for g in grp:
                        gy = min(max(int(round(g['cy'])), 0), H-1); gx = min(max(int(round(g['cx'])), 0), W-1)
                        if int(tl[iy[gy, gx], ix[gy, gx]]) == t and dist_t[gy, gx]*px <= 2.0:
                            gbest = g['score'] if gbest is None else max(gbest, g['score'])
                    if gbest is not None and (winfo['best_grp_t'] is None or gbest > winfo['best_grp_t']): winfo['best_grp_t'] = gbest
                    regions.append(dict(w=w, view=view, cy=cy, cx=cx, diam=diam, ns=len(ds), ns3=sum(x >= 0.3 for x in ds),
                                        n3=int((ins & (S >= S3)).sum()), n7=int((ins & (S >= S7)).sum()),
                                        disc=mec_le(P, 8.0), grp=gbest, found=hit.get(t)))
        women.append(winfo)

    L = []; p = L.append
    p('m_paint: operator at painted calcifications (strokes) and in target regions; runs = ' + runs)
    p('at a stroke = within 6 px of its mask; answered = mc score >= mc_threshold; stroke inside a region = >= 1 pixel in it')
    p(f'strokes straddling a target region border (counted as inside): {straddle}')
    # (a)
    p(''); p('(a) recall by stroke diameter (mm). cells: N strokes / with any object row at stroke / with answered calc at stroke (share)')
    sets = [('recent in', lambda s: s['recent'] and s['inside']), ('recent out', lambda s: s['recent'] and not s['inside']),
            ('prior', lambda s: not s['recent']), ('all', lambda s: True)]
    p(f"{'class':>8} | " + ' | '.join(f'{nm:^26}' for nm, _ in sets))
    for ci in range(len(CLS)+1):
        lo, hi = (EDGES[ci], EDGES[ci+1]) if ci < len(CLS) else (0, np.inf)
        row = f"{(CLS[ci] if ci < len(CLS) else 'total'):>8} | "
        cells = []
        for nm, f in sets:
            ss = [s for s in strokes if f(s) and lo <= s['diam'] < hi]
            N = len(ss); a = sum(s['any'] > 0 for s in ss); b = sum(s['ans'] > 0 for s in ss)
            cells.append(f"{N:4d} {a:4d} ({a/N if N else 0:4.2f}) {b:4d} ({b/N if N else 0:4.2f})")
        p(row + ' | '.join(cells))
    # (b)
    p(''); p('(b) strokes with diameter >= 1.5 mm: number of answered calcifications at the stroke')
    p(f"{'set':>10} {'N':>4} {'0':>4} {'1':>4} {'>=2':>4}")
    for nm, f in sets:
        ss = [s for s in strokes if f(s) and s['diam'] >= 1.5]
        p(f"{nm:>10} {len(ss):4d} {sum(s['ans']==0 for s in ss):4d} {sum(s['ans']==1 for s in ss):4d} {sum(s['ans']>=2 for s in ss):4d}")
    # (c)
    p(''); p('(c) answered calcifications of all images: at a stroke (<= 6 px of paint) / not')
    p(f"{'subset':>22} {'N':>6} {'at':>6} {'not':>6} {'share at':>8}")
    subs = [('all', lambda c: True), ('recent', lambda c: c['recent']), ('prior', lambda c: not c['recent']),
            ('with body (ib>=0)', lambda c: c['body']), ('no body', lambda c: not c['body']),
            ('recent, with body', lambda c: c['recent'] and c['body']), ('recent, no body', lambda c: c['recent'] and not c['body']),
            ('prior, with body', lambda c: not c['recent'] and c['body']), ('prior, no body', lambda c: not c['recent'] and not c['body'])]
    for nm, f in subs:
        cc = [c for c in calc if f(c)]; a = sum(c['at'] for c in cc)
        p(f"{nm:>22} {len(cc):6d} {a:6d} {len(cc)-a:6d} {a/len(cc) if cc else 0:8.2f}")
    # (d)
    fm = lambda v: '-' if v is None else f'{v:6.2f}'
    p(''); p(f'(d) target regions (8-connected components of region_mask on recent images): {len(regions)}')
    p('ns = strokes inside, ns3 = of diameter >= 0.3 mm, n-3 / n7 = objects inside with S >= -3 / S >= ln 7, disc = >= 3 objects S >= -3')
    p('in a disc of radius 8 mm, grp = best score of a single-image group with centre inside or <= 2 mm, found = final score of the finding answer')
    p(f"{'woman':>5} {'view':>4} {'cy':>6} {'cx':>6} {'diam':>5} {'ns':>4} {'ns3':>4} {'n-3':>4} {'n7':>4} {'disc':>4} {'grp':>6} {'found':>6}")
    for r in regions:
        p(f"{r['w']:>5} {r['view']:>4} {r['cy']:6.0f} {r['cx']:6.0f} {r['diam']:5.1f} {r['ns']:4d} {r['ns3']:4d} {r['n3']:4d} {r['n7']:4d} "
          f"{'y' if r['disc'] else 'n':>4} {fm(r['grp']):>6} {fm(r['found']):>6}")
    R = regions; F = [r for r in R if r['found'] is not None]; NF = [r for r in R if r['found'] is None]
    p(f"summary: regions {len(R)}; found {len(F)}; not found {len(NF)}")
    for nm, sub in (('all', R), ('found', F), ('not found', NF)):
        p(f"  {nm:>9} (N={len(sub):2d}): ns>=1 {sum(r['ns']>=1 for r in sub)}, ns3>=1 {sum(r['ns3']>=1 for r in sub)}, "
          f"n7>=1 {sum(r['n7']>=1 for r in sub)}, n7>=3 {sum(r['n7']>=3 for r in sub)}, disc {sum(r['disc'] for r in sub)}, "
          f"group <= 2 mm {sum(r['grp'] is not None for r in sub)}")
    p(f"  not found but with a single-image group <= 2 mm: {sum(r['grp'] is not None for r in NF)}; "
      f"not found, disc yes, no group: {sum(r['disc'] and r['grp'] is None for r in NF)}")
    # (e)
    p(''); p('(e) women: score = best final score of an answer region that finds a target (women with targets) or of any answer')
    p('region (women without); "-" = none (only answered regions are saved, so no final score exists below the threshold 0).')
    p('grp = best single-image group score (-log10 NFA, internals, recent images): near a target (<= 2 mm) for women with targets,')
    p('any for women without. It is not the final score (time rules not applied).')
    for v in women: v['score'] = v['best_hit'] if v['targets'] else v['best_any']
    women.sort(key=lambda v: (v['score'] is None, -(v['score'] if v['score'] is not None else 0), v['w']))
    p(f"{'woman':>5} {'target':>6} {'n_ans':>5} {'score':>6} {'grp':>6}")
    for v in women:
        g = v['best_grp_t'] if v['targets'] else v['best_grp']
        p(f"{v['w']:>5} {'y' if v['targets'] else 'n':>6} {v['answers']:5d} {fm(v['score']):>6} {fm(g):>6}")
    wt = [v for v in women if v['targets']]; wn = [v for v in women if not v['targets']]
    p(f"women with target {len(wt)}: answered {sum(v['answers']>0 for v in wt)}, a target found {sum(v['best_hit'] is not None for v in wt)}; "
      f"women without {len(wn)}: answered {sum(v['answers']>0 for v in wn)}")
    with open(out_txt, 'w') as f: f.write('\n'.join(L)+'\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
